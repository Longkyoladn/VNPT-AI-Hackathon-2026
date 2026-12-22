"""Giữ nhịp, 429, retry, phân loại lỗi, ngân sách. Dùng gateway giả và đồng hồ giả."""
import asyncio
import os
import time
import unittest
from unittest import mock

import openai

from bengbeng import llm
from tests.gateway import Gateway, error, reply

MSG = [{"role": "user", "content": "xin chào"}]


class FakeTime:
    def __init__(self):
        self.t = 1000.0

    def clock(self):
        return self.t

    async def sleep(self, s):
        self.t += max(s, 0.001)
        await asyncio.sleep(0)


class LimiterTest(unittest.TestCase):
    def make(self, rpm=8):
        f = FakeTime()
        return f, llm.Limiter(rpm, clock=f.clock, wall=f.clock, sleep=f.sleep)

    def test_never_exceeds_window(self):
        f, lim = self.make(8)

        async def task(name):
            for _ in range(15):
                await lim.acquire(name, 1e9)
                stamps.append(f.t)
        stamps = []

        async def all_():
            await asyncio.gather(*[task(f"t{i}") for i in range(4)])
        asyncio.run(all_())
        self.assertEqual(len(stamps), 60)
        for t in stamps:
            self.assertLessEqual(sum(1 for x in stamps if t - 60 < x <= t), 8)

    def test_no_burst(self):
        f, lim = self.make(8)
        stamps = []

        async def one():
            await lim.acquire("t", 1e9)
            stamps.append(f.t)

        async def all_():
            await asyncio.gather(*[one() for _ in range(8)])
        asyncio.run(all_())
        self.assertTrue(all(b - a >= llm.Limiter.GAP - 1e-6 for a, b in zip(stamps, stamps[1:])))

    def test_fair_between_tasks(self):
        """Nhiệm vụ gửi dồn dập không làm nhiệm vụ khác chết đói."""
        f, lim = self.make(8)
        order = []

        async def greedy():
            await asyncio.gather(*[one("A") for _ in range(24)])

        async def one(n):
            await lim.acquire(n, 1e9)
            order.append(n)

        async def polite():
            for _ in range(3):
                await one("B")

        async def all_():
            await asyncio.gather(greedy(), polite())
        asyncio.run(all_())
        self.assertLess(max(i for i, n in enumerate(order) if n == "B"), 14)

    def test_deadline_raises_out_of_time(self):
        f, lim = self.make(1)

        async def go():
            await lim.acquire("a", f.t + 100)
            with self.assertRaises(llm.OutOfTime):
                await lim.acquire("a", f.t + 30)
            self.assertEqual(lim.queue, [])
        asyncio.run(go())

    def test_rejection_pauses_everyone_and_slows_then_recovers(self):
        f, lim = self.make(8)
        lim.rejected(None)
        self.assertGreater(lim.pause_until, f.t)
        self.assertEqual(lim.rpm, 7)
        first = lim.pause_until
        lim.rejected(None)                                    # cùng một đợt: không phạt hai lần
        self.assertEqual((lim.rpm, lim.pause_until), (7, first))
        f.t = first + 1
        lim.rejected(20.0)
        self.assertGreaterEqual(lim.pause_until - f.t, 20 + 30)
        for _ in range(20):
            f.t = lim.pause_until + 1
            lim.rejected(5.0)
        self.assertEqual(lim.rpm, llm.Limiter.FLOOR)
        for _ in range(llm.Limiter.RECOVER * 10):
            lim.ok()
        self.assertEqual(lim.rpm, 8)

    def test_retry_after_is_respected(self):
        f, lim = self.make(8)
        lim.rejected(37.0)
        self.assertGreaterEqual(lim.pause_until - f.t, 37)

    def test_circuit_breaker(self):
        f, lim = self.make(8)
        for _ in range(6):
            lim.failed()
        self.assertGreaterEqual(lim.pause_until - f.t, 45)


class ChatTest(unittest.TestCase):
    def setUp(self):
        self.env = mock.patch.dict(os.environ, {"VNPTAI_MODELS": "mock/v-flash,mock/v-swift,mock/v-pro"})
        self.env.start()
        llm._limiter, llm._budget = llm.Limiter(1000, window=1), llm.Budget(0)
        llm._limiter.GAP = 0
        self.quick = [mock.patch.object(llm.Limiter, "rejected", lambda s, r: setattr(s, "seen", r)),
                      mock.patch.object(llm.LLM, "_backoff", staticmethod(lambda n, d: asyncio.sleep(0)))]
        for q in self.quick:
            q.start()

    def tearDown(self):
        for q in self.quick:
            q.stop()
        self.env.stop()
        self.gw.close()
        llm._limiter = llm._budget = None

    def call(self, script, seconds=30, **kw):
        self.gw, self.rows = Gateway(script), []

        async def go():
            c = self.c = llm.LLM(self.gw.url, "k", "t", self.rows.append)
            try:
                return await c.chat("v-pro", MSG, deadline=time.monotonic() + seconds, **kw)
            finally:
                await c.close()
        return asyncio.run(go())

    def test_ok_and_request_shape(self):
        self.call([reply("a")], think="medium")
        b = self.gw.bodies[0]
        self.assertEqual((b["model"], b["stream"], b["reasoning_effort"]), ("mock/v-pro", False, "medium"))
        self.assertEqual((self.rows[0]["status"], self.rows[0]["prompt"], self.rows[0]["completion"]), (200, 100, 10))
        self.assertEqual(llm.budget().used, 110)
        self.assertEqual(llm.budget().held, 0)

    def test_429_then_ok(self):
        r = self.call([error(429, headers={"Retry-After": "3"}), reply("a")])
        self.assertEqual(r.choices[0].message.content, "a")
        self.assertEqual([x["status"] for x in self.rows], [429, 200])
        self.assertEqual(llm._limiter.seen, 3.0)
        self.assertGreater(self.rows[0]["unverified_tokens"], 0)
        self.assertIsNone(self.c.pending)

    def test_429_forever_surfaces_as_rate_limit(self):
        with self.assertRaises(openai.RateLimitError) as e:
            self.call([error(429)])
        self.assertEqual(type(e.exception).__name__, "RateLimitError")
        self.assertEqual(len(self.gw.bodies), llm.LLM.MAX_429)

    def test_503_surfaces_as_internal_server_error_after_retries(self):
        with self.assertRaises(openai.InternalServerError) as e:
            self.call([error(503)])
        self.assertEqual(type(e.exception).__name__, "InternalServerError")
        self.assertEqual(len(self.gw.bodies), llm.LLM.MAX_OTHER)

    def test_500_only_two_tries(self):
        with self.assertRaises(openai.InternalServerError):
            self.call([error(500)])
        self.assertEqual(len(self.gw.bodies), 2)

    def test_dropped_connection_has_the_exact_retryable_name(self):
        with self.assertRaises(openai.APIConnectionError) as e:
            self.call(["drop"])
        self.assertEqual(type(e.exception).__name__, "APIConnectionError")

    def test_slow_gateway_is_not_reported_as_api_timeout_error(self):
        with self.assertRaises(openai.APIConnectionError) as e:
            self.call([("slow", 6.5, reply("x"))], timeout_cap=5, attempts=1)
        self.assertEqual(type(e.exception).__name__, "APIConnectionError")

    def test_harness_deadline_is_out_of_time_not_gateway_error(self):
        with self.assertRaises(llm.OutOfTime):
            self.call([reply("a")], seconds=4)
        self.assertEqual(len(self.gw.bodies), 0)

    def test_context_overflow_and_bad_request(self):
        with self.assertRaises(llm.ContextOverflow):
            self.call([error(400, "maximum context length exceeded")])
        self.gw.close()
        with self.assertRaises(openai.BadRequestError):
            self.call([error(400, "invalid role")])
        self.assertEqual(self.rows[0]["unverified_tokens"], 0)

    def test_wrong_key_is_not_retried(self):
        with self.assertRaises(openai.AuthenticationError):
            self.call([error(401)])
        self.assertEqual(len(self.gw.bodies), 1)

    def test_missing_usage_is_counted_as_unverified(self):
        self.call([reply("a", usage=False)])
        self.assertGreater(self.rows[0]["unverified_tokens"], 0)
        self.assertGreater(llm.budget().used, 0)

    def test_empty_choices_is_retried(self):
        r = self.call([reply("a") | {"choices": []}, reply("b")])
        self.assertEqual(r.choices[0].message.content, "b")

    def test_budget_stops_before_sending(self):
        llm._budget = llm.Budget(3000)
        with self.assertRaises(llm.BudgetStop):
            self.call([reply("a")], max_tokens=4096)
        self.assertEqual(len(self.gw.bodies), 0)
        self.assertEqual(llm.budget().held, 0)


if __name__ == "__main__":
    unittest.main()
