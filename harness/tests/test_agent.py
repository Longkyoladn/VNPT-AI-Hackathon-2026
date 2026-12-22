"""Cả vòng lặp agent với gateway giả và container giả: kết thúc, soát bài, hết giờ, lỗi gateway, trajectory, nhiều lượt cùng lúc."""
import asyncio
import base64
import json
import os
import re
import tempfile
import time
import types
import unittest
from pathlib import Path
from unittest import mock

import openai

from bengbeng import agent, llm
from tests.gateway import Gateway, error, reply

KEY = "sk-kiem-thu-0123456789"
FINISH = ("finish", {"summary": "xong"})


class Box:
    """Container giả: giải mã script harness gửi vào rồi trả đầu ra định sẵn."""

    def __init__(self, card=None, check=None, bash=None):
        self.card = card or {"card": "khảo sát", "scans": [], "gui": "", "web": False}
        self.check = check or {"bad": [], "files": ["/app/output/a.json"], "show": ["/app/output/a.json (2b)\n{}"], "writes": []}
        self.bash, self.scripts = bash or (lambda s: ("ok", 0)), []

    async def upload_file(self, src, dst):
        assert Path(src).is_file()

    async def exec(self, cmd, **kw):
        m = re.match(r"echo (\S+) \| base64 -d > /tmp/\.hx/c\d+\.sh", cmd)
        if not m:
            return types.SimpleNamespace(stdout="", stderr="", return_code=0)
        s = base64.b64decode(m[1]).decode()
        self.scripts.append(s)
        out, rc = self.answer(s)
        out = await out if asyncio.iscoroutine(out) else out
        return types.SimpleNamespace(stdout=out, stderr="", return_code=rc)

    def answer(self, s):
        if "probe.py check" in s:
            return json.dumps(self.check, ensure_ascii=False), 0
        if "probe.py" in s:
            return json.dumps(self.card, ensure_ascii=False), 0
        if "pages.py" in s:
            items = json.loads(base64.b64decode(re.match(r"echo (\S+)", s)[1]))
            return "\n".join(json.dumps({"label": str(i), "w": 1000, "h": 1200, "b64": "QUJD"}) for i in items), 0
        return self.bash(s)


def auditing(script, verdict="OK"):
    """Bọc kịch bản: lời gọi của người soát nhận `verdict`, các lời gọi khác đi theo kịch bản."""
    it = iter(script)
    last = [None]

    def f(body):
        if "independent examiner" in body["messages"][0]["content"]:
            return reply(verdict) if isinstance(verdict, str) else verdict
        last[0] = next(it, last[0])
        return last[0](body) if callable(last[0]) else last[0]
    return [f]


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ps = [mock.patch.dict(os.environ, {"VNPTAI_MODELS": "mock/v-flash,mock/v-swift,mock/v-pro"}),
                   mock.patch.object(llm.LLM, "_backoff", staticmethod(lambda n, d: asyncio.sleep(0)))]
        for p in self.ps:
            p.start()
        llm._limiter, llm._budget = llm.Limiter(1000, window=1), llm.Budget(0)
        llm._limiter.GAP = 0

    def tearDown(self):
        for p in self.ps:
            p.stop()
        llm._limiter = llm._budget = None
        self.tmp.cleanup()

    async def one(self, gw, box, name="t1", task="Ghi /app/output/a.json"):
        logs = Path(self.tmp.name) / name
        a = agent.HarnessAgent.__new__(agent.HarnessAgent)
        a.logger = __import__("logging").getLogger("t")
        a.logs_dir, a.main_model, a.think, a.read_model, a.save_images = logs, "v-pro", "medium", "v-pro", False
        logs.mkdir()
        ctx = types.SimpleNamespace(n_input_tokens=0, n_output_tokens=0, metadata={})
        conn = types.SimpleNamespace(resolved_base_url=gw.url, api_key=KEY)
        with mock.patch.object(agent.HarnessAgent, "model_connection", conn, create=True), mock.patch.object(agent.HarnessAgent, "session_id", name, create=True):
            try:
                await a.run(task, box, ctx)
                err = None
            except Exception as e:
                err = e
        traj = json.loads((logs / "trajectory.json").read_text(encoding="utf-8"))
        return types.SimpleNamespace(err=err, ctx=ctx, traj=traj, logs=logs, raw=(logs / "trajectory.json").read_text(encoding="utf-8"))

    def run_one(self, script, box=None, verdict="OK", **kw):
        self.gw = Gateway(auditing(script, verdict))
        try:
            return asyncio.run(self.one(self.gw, box or Box(), **kw))
        finally:
            self.gw.close()


class LoopTest(Base):
    def test_happy_path(self):
        box = Box()
        r = self.run_one([reply("làm", [("bash", {"command": "echo 1"})], reasoning="nghĩ"), reply("", [FINISH])], box)
        self.assertIsNone(r.err)
        self.assertEqual((r.ctx.metadata["outcome"], r.ctx.metadata["audit"], r.ctx.metadata["reviewed"]), ("finished", "ok", 1))
        self.assertIn("echo 1", box.scripts)
        self.assertEqual((r.ctx.n_input_tokens, r.ctx.n_output_tokens, r.ctx.metadata["calls"]), (300, 30, 3))
        steps = [s for s in r.traj["steps"] if s["source"] == "agent"]
        self.assertEqual(len(steps), 3)
        self.assertTrue(all(s["extra"]["response_id"] for s in steps))
        self.assertEqual([s["step_id"] for s in r.traj["steps"]], list(range(1, len(r.traj["steps"]) + 1)))

    def test_trajectory_matches_harbor_schema(self):
        from harbor.models.trajectories import Trajectory as Model
        r = self.run_one([reply("", [("bash", {"command": "x"})]), reply("", [FINISH])])
        Model.model_validate(r.traj)

    def test_every_tool_call_gets_exactly_one_answer(self):
        self.run_one([reply("", [("bash", {"command": "a"}), ("khong_co", {}), ("bash", "{hỏng")]), reply("", [FINISH])])
        msgs = self.gw.bodies[1]["messages"]
        ids = [c["id"] for m in msgs for c in m.get("tool_calls") or []]
        self.assertEqual(sorted(ids), sorted(m["tool_call_id"] for m in msgs if m["role"] == "tool"))
        self.assertEqual(sum(m["role"] == "system" for m in msgs), 1)

    def test_tool_call_written_as_text(self):
        box = Box()
        txt = "<tool_call><function=bash><parameter=command>echo từ văn bản</parameter></function></tool_call>"
        r = self.run_one([reply(txt), reply("", [FINISH])], box)
        self.assertIn("echo từ văn bản", box.scripts)
        self.assertIsNone(r.err)

    def test_finish_is_refused_while_output_is_missing(self):
        r = self.run_one([reply("", [FINISH])], Box(check={"bad": [], "files": [], "show": [], "writes": []}))
        self.assertEqual(r.ctx.metadata["reviewed"], 4)
        self.assertIn("MISSING /app/output/a.json", r.raw)

    def test_finish_not_confirmed_when_the_command_beside_it_failed(self):
        n = []

        def bash(s):
            n.append(s)
            return ("Traceback", 1) if len(n) == 1 else ("ok", 0)
        r = self.run_one(verdict="- a: is 1, should be 2, because x", script=[reply("", [FINISH]), reply("", [("bash", {"command": "sửa"}), FINISH]), reply("", [("bash", {"command": "sửa lại"}), FINISH])], box=Box(bash=bash))
        self.assertEqual(r.ctx.metadata["reviewed"], 3)
        self.assertEqual(r.ctx.metadata["outcome"], "finished")

    def test_doubts_go_back_to_the_model_once(self):
        r = self.run_one([reply("", [FINISH]), reply("", [("bash", {"command": "tính lại"})]), reply("", [FINISH])], verdict="- KH-1: is 5, should be 6, because Điều 2")
        self.assertEqual((r.ctx.metadata["outcome"], r.ctx.metadata["audit"], r.ctx.metadata["reviewed"]), ("finished", "doubts", 2))
        self.assertIn("KH-1: is 5, should be 6", self.gw.bodies[2]["messages"][-1]["content"])
        self.assertEqual(sum("independent examiner" in b["messages"][0]["content"] for b in self.gw.bodies), 1)

    def test_auditor_failure_falls_back_to_self_review(self):
        r = self.run_one([reply("", [FINISH])], verdict=error(400, "hỏng"))
        self.assertIsNone(r.err)
        self.assertEqual((r.ctx.metadata["outcome"], r.ctx.metadata["reviewed"]), ("finished", 2))
        self.assertTrue(r.ctx.metadata["audit"].startswith("failed"))

    def test_auditor_sees_sources_not_the_conversation(self):
        self.run_one([reply("ghi chú", [("bash", {"command": "lệnh riêng"})]), reply("", [FINISH])])
        b = json.dumps(self.gw.bodies[-1], ensure_ascii=False)
        self.assertIn("khảo sát", b)
        self.assertIn("ghi chú", b)
        self.assertNotIn("lệnh riêng", b)

    def test_silent_model_stops(self):
        r = self.run_one([reply("không làm gì")])
        self.assertIsNone(r.err)
        self.assertEqual(r.ctx.metadata["outcome"], "no_tool_calls")

    def test_key_never_reaches_the_log(self):
        r = self.run_one([reply(f"khóa là {KEY}", [FINISH])])
        for p in r.logs.rglob("*"):
            if p.is_file():
                self.assertNotIn(KEY, p.read_text(encoding="utf-8", errors="replace"), p.name)


class FailureTest(Base):
    def test_permanent_429_surfaces_for_harbor_to_retry(self):
        with mock.patch.object(llm.Limiter, "rejected", lambda s, r: None):
            r = self.run_one([error(429)])
        self.assertEqual(type(r.err).__name__, "RateLimitError")
        self.assertEqual(r.ctx.metadata["rejected_429"], llm.LLM.MAX_429)

    def test_long_429_pause_until_deadline_surfaces_as_rate_limit(self):
        """Gateway chặn cho tới hết giờ: nguyên nhân là 429, không phải harness."""
        with mock.patch.object(agent, "STOP", 12.0), mock.patch.object(agent, "GATEWAY_DOWN", 0.0):
            r = self.run_one([error(429, headers={"Retry-After": "300"})])
        self.assertEqual(type(r.err).__name__, "RateLimitError")

    def test_own_timeout_is_never_labelled_as_gateway_error(self):
        async def slow(_):
            await asyncio.sleep(3)
            return "ok"
        with mock.patch.object(agent, "STOP", 12.0):
            r = self.run_one([reply("", [("bash", {"command": "chậm"})])], Box(bash=lambda s: (slow(s), 0)))
        self.assertIsNone(r.err)
        self.assertEqual(r.ctx.metadata["outcome"], "out_of_time")

    def test_late_429_does_not_throw_away_reviewed_work(self):
        with mock.patch.object(agent, "STOP", 12.0), mock.patch.object(agent, "GATEWAY_DOWN", 0.0):
            r = self.run_one([reply("", [FINISH]), error(429, headers={"Retry-After": "300"})], verdict="- a: is 1, should be 2, because x")
        self.assertIsNone(r.err)
        self.assertEqual(r.ctx.metadata["outcome"], "out_of_time")

    def test_budget_stop_sends_nothing(self):
        llm._budget = llm.Budget(1000)
        r = self.run_one([reply("", [FINISH])])
        self.assertEqual(type(r.err).__name__, "BudgetStop")
        self.assertEqual(self.gw.bodies, [])

    def test_reader_failure_keeps_other_pages(self):
        def read(body):
            if body.get("tools"):
                return reply("", [FINISH])
            n = sum(p["type"] == "image_url" for p in body["messages"][1]["content"])
            return error(400, "bad picture") if n > 5 else reply("\n".join(f"=== [{i + 1}]\ntrang {i + 1}" for i in range(n)))
        items = [f"/app/files/{i}.png" for i in range(12)]
        r = self.run_one([read], Box(card={"card": "x", "scans": items, "gui": "", "web": False}))
        self.assertIsNone(r.err)
        self.assertIn("trang 1", r.raw)

    def test_page_cut_by_length_is_read_again(self):
        def read(body):
            if body.get("tools"):
                return reply("", [FINISH])
            n = sum(p["type"] == "image_url" for p in body["messages"][1]["content"])
            if n == 4:
                return reply("=== [1]\nđủ một\n=== [2]\nđủ hai\n=== [3]\ncụt lủn", finish="length")
            return reply("\n".join(f"=== [{i + 1}]\nđọc lại {i + 1}" for i in range(n)))
        items = [f"/app/files/{i}.png" for i in range(4)]
        r = self.run_one([read], Box(card={"card": "x", "scans": items, "gui": "", "web": False}))
        self.assertIn("đủ hai", r.raw)
        self.assertIn("đọc lại 2", r.raw)
        self.assertNotIn("cụt lủn", next(s["message"] for s in r.traj["steps"] if "TASK" in s["message"]))

    def test_reader_down_is_reported_to_the_model(self):
        def f(body):
            return reply("", [FINISH]) if body.get("tools") else error(503)
        self.ps.append(mock.patch.object(llm.Limiter, "failed", lambda s: None))
        self.ps[-1].start()
        r = self.run_one([f], Box(card={"card": "x", "scans": ["/app/files/1.png"], "gui": "", "web": False}))
        self.assertIsNone(r.err)
        self.assertIn("not read yet", r.raw)


class ParallelTest(Base):
    def test_four_runs_share_pace_and_do_not_mix(self):
        sent = []

        class Recorded(llm.Limiter):
            async def acquire(self, task, deadline):
                await super().acquire(task, deadline)
                sent.append(self.clock())
        llm._limiter = Recorded(6, window=2)
        llm._limiter.GAP = 0

        def f(body):
            s = body["messages"][1]["content"]
            who = re.search(r"NHIỆM VỤ (\d)", s)[1]
            other = [x for x in re.findall(r"NHIỆM VỤ (\d)", json.dumps(body, ensure_ascii=False)) if x != who]
            return reply(f"lẫn {other}" if other else f"đúng {who}", [FINISH])
        gw = Gateway(auditing([f]))

        async def go():
            return await asyncio.gather(*[self.one(gw, Box(), f"t{i}", f"NHIỆM VỤ {i} /app/output/a.json") for i in range(4)])
        rs = asyncio.run(go())
        gw.close()
        for i, r in enumerate(rs):
            self.assertIsNone(r.err)
            self.assertIn(f"đúng {i}", r.raw)
            self.assertNotIn("lẫn", r.raw)
        self.assertEqual(len(sent), len(gw.times))
        for t in sent:
            self.assertLessEqual(sum(1 for x in sent if t - 1.98 < x <= t), 6)


class HistoryTest(Base):
    def test_old_decisions_survive_in_short_form(self):
        first = "Máy số 7 hết hạn, không lập phiếu. " + "z" * 5000
        r = self.run_one([reply("", [("bash", {"command": "0"})], reasoning=first)] + [reply("", [("bash", {"command": f"{i}"})], reasoning="y") for i in range(9)] + [reply("", [FINISH])])
        self.assertIsNone(r.err)
        kept = [b for b in self.gw.bodies if b.get("tools")][-1]["messages"][2]["reasoning_content"]
        self.assertIn("Máy số 7 hết hạn", kept)
        self.assertLess(len(kept), agent.OLD_THOUGHT + 20)

    def test_long_history_stays_small_and_keeps_the_task(self):
        big = "x" * 6500
        r = self.run_one([reply("", [("bash", {"command": f"in {i}"})], reasoning="y" * 3000) for i in range(25)] + [reply("", [FINISH])], Box(bash=lambda s: (big, 0)))
        self.assertIsNone(r.err)
        last = [b for b in self.gw.bodies if b.get("tools")][-1]["messages"]
        self.assertLess(llm.estimate_tokens(last), agent.SOFT_CONTEXT)
        self.assertIn("Ghi /app/output/a.json", last[1]["content"])


if __name__ == "__main__":
    unittest.main()
