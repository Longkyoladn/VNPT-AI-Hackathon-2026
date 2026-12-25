"""Regression cases from the V3 review. Local gateway and fake desktop only."""
import json
from pathlib import Path
from unittest import mock

from bengbeng import agent, llm
from bengbeng.box import gui, probe
from tests.gateway import error, reply
from tests.test_agent import Base, Box, FINISH


class ReviewTest(Base):
    def test_failed_page_save_keeps_text_without_claiming_a_file(self):
        box = Box(card={"card": "", "scans": ["a.png"], "gui": "", "site": ""},
                  bash=lambda _: ("No space left on device", 1))
        r = self.run_one([reply("=== [1]\nsource value 123"), reply("", [FINISH])], box)
        self.assertIsNone(r.err)
        survey = self.gw.bodies[1]["messages"][1]["content"]
        self.assertIn("source value 123", survey)
        self.assertIn("JSON save failed", survey)
        self.assertNotIn("saved as JSON", survey)

    def test_nonfinite_output_is_not_valid_json(self):
        root = Path(self.tmp.name)
        (root / "bad.JSON").write_text('{"value": NaN}')
        (root / "ok.json").write_text('{"value": "NaN"}')
        with mock.patch.object(probe, "walk", return_value=[]), \
             mock.patch.object(probe.os, "walk", return_value=[(str(root), [], ["bad.JSON", "ok.json"])]), \
             mock.patch("builtins.print") as log:
            probe.check()
        bad = json.loads(log.call_args.args[0])["bad"]
        self.assertEqual(len(bad), 1)
        self.assertIn("bad.JSON", bad[0])

    def test_gateway_pause_is_distinct_from_local_rate_limit(self):
        with mock.patch.object(agent, "STOP", 25):
            r = self.run_one([error(429, headers={"Retry-After": "120"})])
            self.assertIn("gateway_pause", r.ctx.metadata["stop_reason"])
            llm._limiter = llm.Limiter(1, window=120)
            r = self.run_one([reply("", [("bash", {"command": "pwd"})])], name="local")
            self.assertIn("local_rate_limit", r.ctx.metadata["stop_reason"])

    def test_cut_single_page(self):
        box = Box(card={"card": "", "scans": ["a.png"], "gui": "", "site": ""})
        r = self.run_one([reply("=== [1]\npartial", finish="length"),
                          reply("=== [1]\ncomplete"), reply("", [FINISH])], box)
        self.assertIsNone(r.err)
        survey = next(b for b in self.gw.bodies if b.get("tools"))["messages"][1]["content"]
        self.assertTrue("complete" in survey and "partial" not in survey)

    def test_repeated_cut_is_unknown_after_one_retry(self):
        box = Box(card={"card": "", "scans": ["a.png"], "gui": "", "site": ""})
        cut = reply("=== [1]\npartial", finish="length")
        r = self.run_one([cut, cut, reply("", [FINISH])], box)
        self.assertIsNone(r.err)
        self.assertIn("NOT READ: a.png", self.gw.bodies[2]["messages"][1]["content"])

    def test_overflow_reduces_image_request_and_reply_budget(self):
        r = self.run_one([reply("", [("view", {"items": ["a.png", "b.png", "c.png"]})]),
                          error(400, "maximum context length exceeded"), reply("", [FINISH])])
        self.assertIsNone(r.err)
        first, retry = self.gw.bodies[1:3]
        self.assertLess(llm.estimate_tokens(retry["messages"]), llm.estimate_tokens(first["messages"]))
        self.assertLessEqual(retry["max_tokens"], first["max_tokens"])
        self.assertIn("image_url", json.dumps(retry["messages"]))

    def test_stale_clipboard_is_never_pasted(self):
        desktop = gui.X11.__new__(gui.X11)
        with mock.patch.object(gui.sp, "Popen"), mock.patch.object(gui.sp, "run") as run, \
             mock.patch.object(gui.time, "sleep"), mock.patch.object(desktop, "key") as key:
            run.return_value.stdout = b"old"
            with self.assertRaises(RuntimeError):
                desktop.type("Việt")
            key.assert_not_called()

    def test_no_exec_after_hard_limit(self):
        box = Box()
        with mock.patch.object(agent, "LIMIT", 0):
            r = self.run_one([reply("", [FINISH])], box)
        self.assertFalse(box.scripts)

    def test_retry_refreshes_clock_after_429(self):
        now = [470.]
        def reject(body):
            now[0] = 535.
            return error(429)
        with mock.patch.object(agent.Run, "elapsed", property(lambda _: now[0])), \
             mock.patch.object(llm.Limiter, "rejected", lambda *_: None):
            r = self.run_one([reply("", [("bash", {"command": "pwd"})]), reject, reply("", [FINISH])])
        self.assertIsNone(r.err)
        self.assertIn("535s", json.dumps(self.gw.bodies[2]["messages"][-1]))
