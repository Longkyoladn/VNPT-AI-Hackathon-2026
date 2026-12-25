import json
from unittest import IsolatedAsyncioTestCase, TestCase, mock

from bengbeng import agent, control, llm
from tests.gateway import reply
from tests.test_agent import Base, Box, FINISH


class ControllerTest(TestCase):
    def test_identity_and_no_cross_task_ban(self):
        mem = control.Memory()
        for reason in ("environment", "unknown", "tool", "gateway", "context"):
            for _ in range(5):
                self.assertFalse(mem.failed("v-flash", "one", reason))
        mem.failed("v-flash", "one", "syntax")
        mem.failed("v-flash", "two", "syntax")
        self.assertEqual(mem.pick(), "v-flash")
        mem.progress("one")
        self.assertFalse(mem.failed("v-flash", "one", "syntax"))
        self.assertTrue(mem.failed("v-flash", "one", "syntax"))
        self.assertEqual(mem.pick(), "v-swift")
        self.assertEqual(control.Memory().pick(), "v-flash")

    def test_quota_rollover_and_shared_rpm(self):
        q = llm.TeamQuota()
        old = q.reserve("v-pro", 53000, 59)
        self.assertIsNone(q.reserve("v-pro", 400, 59))
        self.assertTrue(q.reserve("v-swift", 400, 59))
        for _ in range(18):
            self.assertTrue(q.reserve("v-flash", 1, 59))
        self.assertIsNone(q.reserve("v-flash", 1, 59))
        q.reserve("v-pro", 1000, 60)
        q.settle(old, 900)
        self.assertEqual(q.used["v-pro"], 1000)
        self.assertEqual(q.total["v-pro"], 1900)

    def test_cache_keys(self):
        page = {"label": "doc#2", "b64": "QQ=="}
        key = control.Memory.page_key
        self.assertNotEqual(key(page, ""), key(page, "amount"))
        self.assertNotEqual(key(page, ""), key(page | {"b64": "Qg=="}, ""))

    def test_fact_requires_evidence(self):
        mem = control.Memory()
        with self.assertRaises(ValueError):
            mem.checkpoint([{"id": "A", "condition": "x", "description": "y"}])
        self.assertEqual(mem.facts, {})


class IntegrationTest(Base):
    def run31(self, script, box=None):
        with mock.patch.object(agent, "HarnessAgent", agent.V31Agent):
            r = self.run_one(script, box)
        self.assertIsNone(r.err)
        return r

    def test_single_reader_request(self):
        box = Box(card={"card": "", "scans": ["same.png"], "gui": "", "site": ""})
        r = self.run31([reply("=== [1]\n123"), reply("", [("read_pages", {"items": ["same.png"]})]),
                        reply("", [FINISH])], box)
        self.assertEqual(r.ctx.metadata["v31"]["cached_pages"], 1)
        self.assertEqual([x["model"] for x in self.gw.bodies], ["mock/v-flash"] + ["mock/v-pro"] * 3)

    def test_draft_escalation_and_no_execution(self):
        facts = [{"id": "A", "condition": "x", "description": "y", "source": "doc#2"}]
        box = Box()
        r = self.run31([reply("", [("checkpoint", {"facts": facts, "draft": "calculate"})]),
                        reply("if :"), reply("if :"), reply("print(12345)"), reply("", [FINISH])], box)
        self.assertEqual(r.ctx.metadata["v31"]["banned"], ["v-flash"])
        self.assertEqual([x["model"].split("/")[-1] for x in self.gw.bodies],
                         ["v-pro", "v-flash", "v-flash", "v-swift", "v-pro", "v-pro"])
        self.assertNotIn("tools", self.gw.bodies[1])
        self.assertNotIn("print(12345)", "\n".join(box.scripts))
        self.assertIn("doc#2", json.dumps(self.gw.bodies[3]))
        self.assertNotIn("doc#2", json.dumps(self.gw.bodies[-1]))

    def test_scout_uses_swift(self):
        box = Box(card={"card": "", "scans": [], "gui": "", "site": "http://x/"})
        box.pages = lambda w: json.dumps({"ask": ["read"]} if w[0] == "start" else {"card": "web", "scans": []})
        self.run31([reply('{"open": []}'), reply("", [FINISH])], box)
        self.assertEqual(self.gw.bodies[0]["model"], "mock/v-swift")

    def test_unknown_write_not_replayed(self):
        box = Box(bash=lambda s: ("[TIMEOUT after 10s]", 124))
        write = reply("", [("bash", {"command": "python3 update.py"})])
        r = self.run31([write, write, reply("", [FINISH])], box)
        self.assertEqual(box.scripts.count("python3 update.py"), 1)
        self.assertIn("uncertain outcome", r.raw)

    def test_pro_five_repairs(self):
        box = Box(bash=lambda _: ("Traceback (most recent call last):\nSyntaxError: bad code", 1))
        r = self.run31([reply("", [("bash", {"command": "python3 fix.py"})])], box)
        self.assertEqual(len(self.gw.bodies), 6)
        self.assertEqual(r.ctx.metadata["outcome"], "repair_limit")

class LimitTest(IsolatedAsyncioTestCase):
    async def test_full_pro_bucket_does_not_prevent_swift(self):
        limiter = llm.Limiter(clock=lambda: 10, wall=lambda: 10)
        limiter.GAP = 0
        await limiter.acquire("a", 60, ("v-pro", 53000))
        with self.assertRaisesRegex(llm.OutOfTime, "model_quota"):
            await limiter.acquire("b", 50, ("v-pro", 5000))
        ticket = await limiter.acquire("b", 50, ("v-swift", 5000))
        self.assertEqual(ticket[2], "v-swift")
        self.assertFalse(limiter.queue)
