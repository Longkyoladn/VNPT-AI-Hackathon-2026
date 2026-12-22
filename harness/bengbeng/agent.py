"""Vòng lặp agent của harness. Chạy trong tiến trình Harbor, chỉ chạm container qua exec và upload_file.

Trình tự: khảo sát bằng mã -> đọc trước các trang scan -> vòng lặp gọi tool -> kiểm tra trạng thái cuối bằng mã và người soát độc lập -> kết thúc.
"""
from __future__ import annotations

import asyncio
import base64
import io
import json
import re
import time
import zipfile
from pathlib import Path

import openai
from harbor.agents.base import AgentCapabilities, BaseAgent
from harbor.agents.terminus_2.terminus_2 import Terminus2

from . import __version__, prompts
from .llm import LLM, BudgetStop, ContextOverflow, EmptyReply, OutOfTime, budget, estimate_tokens
from .trajectory import Trajectory

LIMIT = 600.0            # giới hạn của BTC cho mỗi lượt
STOP = 574.0             # sau mốc này không gọi model nữa
READ_UNTIL = 300.0       # việc đọc trước các trang scan phải dừng ở mốc này, chừa thời gian cho phần làm bài
AUDIT_UNTIL = 430.0      # quá mốc này không gọi người soát độc lập nữa, chỉ kiểm tra bằng mã rồi để model tự soát
AUDIT_THINK = "low"      # đo trên các lượt đã chấm: mức medium hay tính nhẩm lại mọi dòng rồi bị cắt trước khi kết luận
GATEWAY_DOWN = 60.0      # lỗi gateway kéo dài từng này giây ngay trước khi dừng thì lượt được coi là hỏng vì gateway
BOX = "/tmp/.hx"
ENV = {"CURL_HOME": BOX, "PYTHONPATH": f"{BOX}:{BOX}/openpyxl.pyz", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1", "PIP_DISABLE_PIP_VERSION_CHECK": "1"}
OUT_CAP = 7000           # ký tự tối đa của một kết quả lệnh
REPLY_CAP = 5000         # token tối đa của một câu trả lời, kể cả suy luận (đo được: 97% dưới 3.500); bị cắt thì nhắc và nới ở lần sau
KEEP_STEPS = 5           # số bước gần nhất giữ nguyên kết quả dài
KEEP_IMAGES = 3          # số tin nhắn có ảnh gần nhất được giữ
KEEP_THOUGHTS = 4        # số bước gần nhất gửi lại nguyên phần suy luận (gateway nhận reasoning_content, model đọc được)
OLD_THOUGHT = 1100       # suy luận cũ hơn được rút còn chừng này ký tự; bỏ hẳn thì model quên quyết định đã chốt
SOFT_CONTEXT = 44_000    # vượt mốc này thì cắt lịch sử mạnh hơn (hai trong ba model có 64K)


class HarnessAgent(BaseAgent):
    MODEL_CONNECTION = Terminus2.MODEL_CONNECTION
    capabilities = AgentCapabilities(base_url=True, atif=True)

    def __init__(self, logs_dir: Path, model_name: str | None = None, *, main_model: str = "v-pro", think: str = "medium",
                 read_model: str = "v-pro", save_images: bool = False, **kw):
        super().__init__(logs_dir, model_name, **kw)
        self.main_model, self.think, self.read_model = main_model, think, read_model
        self.save_images = str(save_images).lower() in ("1", "true", "yes")

    @staticmethod
    def name() -> str:
        return "bengbeng"

    def version(self) -> str:
        return __version__

    async def setup(self, environment) -> None:
        """Chép các helper dùng chung vào container."""
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            for p in sorted((Path(__file__).parent / "box").iterdir()):
                if p.is_file():
                    z.writestr(p.name, p.read_bytes())
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        tmp = self.logs_dir / "box.zip"
        tmp.write_bytes(buf.getvalue())
        try:
            await environment.exec(f"mkdir -p {BOX} /tmp/w", timeout_sec=60)
            await environment.upload_file(tmp, "/tmp/.hx/box.zip")
            r = await environment.exec(f"cd {BOX} && python3 -c \"import zipfile;zipfile.ZipFile('/tmp/.hx/box.zip').extractall()\" && rm /tmp/.hx/box.zip && ls",
                                       timeout_sec=60)
            if r.return_code:
                raise RuntimeError(f"cannot install helpers: {r.stderr or r.stdout}")
        finally:
            tmp.unlink(missing_ok=True)

    async def run(self, instruction: str, environment, context) -> None:
        run = Run(self, instruction, environment, context)
        try:
            await run.main()
        finally:
            run.publish()
            await run.llm.close()
            self.logger.info("bengbeng: %s after %.0fs; tokens of this process so far: %d", run.outcome, run.elapsed, budget().used)      # còn lại cả khi Harbor xóa thư mục lượt để chạy lại


class Run:
    def __init__(self, agent: HarnessAgent, instruction: str, env, context):
        self.a, self.instruction, self.env, self.context = agent, instruction, env, context
        self.t0 = time.monotonic()
        self.deadline = self.t0 + STOP
        conn = agent.model_connection
        self.traj = Trajectory(agent.logs_dir / "trajectory.json", name=agent.name(), version=agent.version(), model=agent.main_model,
                               session=str(agent.session_id or ""), tools=prompts.tools(False), secret=conn.api_key or "")
        self.llm = LLM(conn.resolved_base_url, conn.api_key, str(agent.session_id or id(self)), self._on_call)
        self.messages: list[dict] = []
        self.step = self.n = self.shots = 0
        self.gui = ""
        self.reviewed = 0
        self.card = ""
        self.audited = ""                                # "", "ok", "doubts" hoặc "failed"
        self.outcome = "running"
        self.recent: list[str] = []
        self.warned = False

    # ---- tiện ích ------------------------------------------------------------------------------------------------
    def _on_call(self, row: dict) -> None:
        self.traj.usage.append(row)
        with (self.a.logs_dir / "usage.jsonl").open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        self.publish()

    def publish(self) -> None:
        t = self.traj.totals()
        self.context.n_input_tokens, self.context.n_output_tokens = t["prompt"], t["completion"]
        self.context.metadata = {"calls": t["calls"], "unverified_tokens": t["unverified"], "rejected_429": t["rejected_429"], "errors": t["errors"],
                                 "seconds": round(self.elapsed, 1), "steps": self.step, "reviewed": self.reviewed, "audit": self.audited, "outcome": self.outcome}

    @property
    def elapsed(self) -> float:
        return time.monotonic() - self.t0

    async def sh(self, script: str, timeout: float = 90, cap: int = OUT_CAP) -> str:
        """Chạy một đoạn bash trong container; đầu ra đầy đủ nằm ở /tmp/w/o<N>.txt."""
        self.n += 1
        n, t = self.n, int(max(3, min(timeout, LIMIT - 14 - self.elapsed)))
        b = base64.b64encode(script.encode()).decode()
        put = f"echo {b} | base64 -d > /tmp/.hx/c{n}.sh"
        if len(b) > 24_000:                                      # dòng lệnh của Windows giới hạn 32K ký tự
            p = self.a.logs_dir / f"c{n}.sh"
            p.write_bytes(script.encode())
            try:
                await self.env.upload_file(p, f"/tmp/.hx/c{n}.sh")
            finally:
                p.unlink(missing_ok=True)
            put = "true"
        cmd = (f"{put}; timeout -k 3 {t} bash /tmp/.hx/c{n}.sh > /tmp/w/o{n}.txt 2>&1 < /dev/null; rc=$?; "
               f"python3 {BOX}/clip.py /tmp/w/o{n}.txt {cap}; [ $rc -eq 124 ] && echo; [ $rc -eq 124 ] && echo '[TIMEOUT after {t}s]'; exit $rc")
        try:
            r = await self.env.exec(cmd, cwd="/app", env=ENV, timeout_sec=t + 20)
        except RuntimeError as e:
            return f"[exec failed: {str(e)[:200]}]"
        out = (r.stdout or "") + (("\n" + r.stderr) if r.stderr and r.stderr.strip() else "")
        return out + (f"\n[exit code {r.return_code}]" if r.return_code not in (0, 124) else "")

    async def sh_json(self, script: str, timeout: float = 90, cap: int = 60_000_000) -> list[dict]:
        rows = []
        for line in (await self.sh(script, timeout, cap)).splitlines():
            if line.startswith("{"):
                try:
                    rows.append(json.loads(line))
                except ValueError:
                    pass
        return rows

    @staticmethod
    def put_json(path: str, obj) -> str:
        return f"echo {base64.b64encode(json.dumps(obj, ensure_ascii=False).encode()).decode()} | base64 -d > {path}\n"

    def image_part(self, r: dict) -> dict:
        if self.a.save_images:
            d = self.a.logs_dir / "images"
            d.mkdir(exist_ok=True)
            self.shots += 1
            (d / f"{self.shots:03d}.png").write_bytes(base64.b64decode(r["b64"]))
        return {"type": "image_url", "image_url": {"url": "data:image/png;base64," + r["b64"]}}

    # ---- đọc nhiều trang -----------------------------------------------------------------------------------------
    async def transcribe(self, items: list, ask: str = "", until: float = STOP) -> tuple[dict[str, str], str]:
        """Đọc ảnh, trang scan bằng các lời gọi riêng. Trả {nhãn: chữ} và đường dẫn tệp JSON trong container.

        Lô nào lỗi thì các trang của lô đó ghi [NOT READ]; chỉ ném lỗi khi không đọc được trang nào."""
        deadline, failed = self.t0 + until, []
        self.n += 1
        spec, path = f"/tmp/.hx/items{self.n}.json", f"/tmp/w/pages{self.n}.json"
        rows = await self.sh_json(self.put_json(spec, items) + f"python3 {BOX}/pages.py {spec}", 150)
        res = {r["label"]: f"[ERROR {r['error']}]" for r in rows if "error" in r}
        rows = [r for r in rows if "b64" in r][:260]
        batches, cur, size = [], [], 0
        for r in rows:
            tok = r["w"] * r["h"] / 1024
            if cur and (size + tok > 11_000 or len(cur) >= 45):
                batches.append(cur)
                cur, size = [], 0
            cur.append(r)
            size += tok
        if cur:
            batches.append(cur)

        async def one(batch: list[dict], depth: int = 0) -> None:
            text = (prompts.READ_ASK if ask else prompts.READ_ALL).replace("{n}", str(len(batch))).replace("{ask}", ask)
            parts = []
            for i, r in enumerate(batch, 1):
                parts += [{"type": "text", "text": f"[{i}]"}, self.image_part(r)]
            msgs = [{"role": "system", "content": prompts.READER}, {"role": "user", "content": parts + [{"type": "text", "text": text}]}]
            model = self.a.read_model if depth < 2 else "v-flash"
            try:
                r = await self.llm.chat(model, msgs, deadline=deadline, max_tokens=14_000, temperature=0.1, role="reader", timeout_cap=110, first_timeout=95, attempts=3, timeout_tries=1)
            except ContextOverflow:
                r = None
            except (OutOfTime, BudgetStop, EmptyReply, openai.APIError) as e:
                failed.append(e)
                slow = "Timeout" in str(e)                                   # lô dài quá thì chia đôi tiếp; lỗi khác chỉ thử chia một lần
                if isinstance(e, (OutOfTime, BudgetStop, openai.RateLimitError)) or len(batch) == 1 or depth and not slow:
                    return
                r = None
            got = {}
            if r is not None:
                self.traj.response(r, role="reader", think="off")
                for m in re.finditer(r"^=== ?\[?(\d+)\]?[^\n]*\n(.*?)(?=^=== ?\[?\d+\]?|\Z)", (r.choices[0].message.content or "") + "\n", re.S | re.M):
                    if 1 <= int(m[1]) <= len(batch) and m[2].strip():
                        got.setdefault(batch[int(m[1]) - 1]["label"], m[2].strip())
                if r.choices[0].finish_reason == "length" and len(got) > 1:      # trang cuối bị cắt giữa chừng: đọc lại
                    got.popitem()
            res.update(got)
            miss = [b for b in batch if b["label"] not in got]
            if miss and depth < 3 and time.monotonic() < deadline - 40:
                half = (len(miss) + 1) // 2 if len(miss) == len(batch) else len(miss)
                await asyncio.gather(*[one(miss[i:i + half], depth + 1) for i in range(0, len(miss), half)])

        await asyncio.gather(*[one(b) for b in batches])
        stop = next((e for e in failed if isinstance(e, BudgetStop)), None)
        if stop or (failed and not any(r["label"] in res for r in rows)):
            raise stop or failed[0]
        res = {r["label"]: res.get(r["label"], "[NOT READ]") for r in rows} | {k: v for k, v in res.items() if v.startswith("[ERROR")}
        await self.sh(self.put_json(path, res) if len(json.dumps(res)) < 16_000 else await self._upload_json(path, res), 60)
        return res, path

    async def _upload_json(self, path: str, obj) -> str:
        p = self.a.logs_dir / "up.json"
        p.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")
        try:
            await self.env.upload_file(p, path)
        finally:
            p.unlink(missing_ok=True)
        return "true"

    def pages_text(self, res: dict[str, str], path: str, cap: int) -> str:
        """Chữ của các trang đã đọc, gọn trong `cap`: tệp nêu tên trong đề và tệp ít trang được hiện trọn trước, phần còn lại chỉ hiện đoạn đầu."""
        head = f"{len(res)} pages transcribed, saved as JSON {{label: text}} in {path}\n"
        full = {k: f"[{k}]\n{v}" for k, v in res.items()}
        if sum(map(len, full.values())) <= cap:
            return head + "\n".join(full.values())
        files: dict[str, list[str]] = {}
        for k in res:
            files.setdefault(k.split("#")[0], []).append(k)
        order = sorted(files, key=lambda f: (Path(f).name not in self.instruction, len(files[f]), sum(len(res[k]) for k in files[f])))
        room, whole = cap - min(cap // 2, 110 * len(res)), set()
        for f in order:
            size = sum(len(full[k]) for k in files[f])
            if size <= room:
                whole |= set(files[f])
                room -= size
        rest = [k for k in res if k not in whole]
        per = max(60, int((cap - sum(len(full[k]) for k in whole)) / max(1, len(rest))) - 40)
        text = head + "\n".join(full[k] for f in order for k in files[f] if k in whole)
        return text + (f"\n\nOnly the beginning of the following {len(rest)} pages is shown; process their full text from the JSON file in Python:\n"
                       + "\n".join(f"[{k}] {re.sub(r'\s+', ' ', res[k])[:per]}" for k in rest))[:cap]

    # ---- lịch sử hội thoại ----------------------------------------------------------------------------------------
    def outgoing(self) -> list[dict]:
        """Bản gửi đi: giữ đề, khảo sát và các bước gần; ảnh cũ và kết quả dài đã cũ được thay bằng phần đầu và đường dẫn."""
        for keep, imgs, cut, think, brief in ((KEEP_STEPS, KEEP_IMAGES, 700, KEEP_THOUGHTS, OLD_THOUGHT), (3, 2, 400, 3, 700), (2, 1, 200, 2, 400), (1, 1, 120, 1, 0)):
            pics = [i for i, m in enumerate(self.messages) if isinstance(m["content"], list) and any(p["type"] != "text" for p in m["content"])]
            show, out = set(pics[-imgs:]), []
            for i, m in enumerate(self.messages):
                old = self.step - m.get("_step", self.step) >= keep
                x = {k: v for k, v in m.items() if not k.startswith("_")}
                if isinstance(x["content"], list) and i not in show:
                    x["content"] = "\n".join(p["text"] if p["type"] == "text" else "[image removed]" for p in x["content"])
                if old and i > 1 and isinstance(x["content"], str) and len(x["content"]) > cut + 400 and m["role"] == "tool":
                    x["content"] = x["content"][:cut] + f"\n...[older output shortened{'; full text in ' + m['_file'] if m.get('_file') else ''}]"
                if x.get("reasoning_content") and self.step - m.get("_step", self.step) > think:
                    t = x.pop("reasoning_content")
                    if brief:
                        x["reasoning_content"] = t if len(t) <= brief else t[:brief * 2 // 3] + " ... " + t[-brief // 3:]
                if old and x.get("tool_calls"):
                    x["tool_calls"] = [self._shorten(c) for c in x["tool_calls"]]
                out.append(x)
            if estimate_tokens(out) < SOFT_CONTEXT:
                break
        return out

    @staticmethod
    def _shorten(c: dict) -> dict:
        a = c["function"]["arguments"]
        if len(a) < 1200:
            return c
        try:
            d = json.loads(a)
            d = {k: (v[:500] + "\n# [the harness hides the rest of this old command here; it did run in full]" if isinstance(v, str) and len(v) > 600 else v) for k, v in d.items()}
            return {**c, "function": {**c["function"], "arguments": json.dumps(d, ensure_ascii=False)}}
        except ValueError:
            return c

    # ---- vòng lặp ------------------------------------------------------------------------------------------------
    def out_of_time(self) -> None:
        """Hết giờ. Nếu gateway lỗi liên tục ngay trước đó và bài chưa được soát lần nào thì để lỗi gốc của gateway nổi lên;
        mọi trường hợp khác là harness tự hết giờ và lượt kết thúc bình thường với trạng thái đang có."""
        e, since = self.llm.pending, self.llm.pending_since
        if e is not None and not self.reviewed and time.monotonic() - since >= GATEWAY_DOWN:
            self.outcome = f"gateway:{type(e).__name__}"
            raise e
        self.outcome = "out_of_time"

    async def main(self) -> None:
        self.traj.add("user", self.instruction)
        rows = await self.sh_json(f"echo {base64.b64encode(self.instruction.encode()).decode()} | base64 -d > /tmp/.hx/task.md\n"
                                  f"python3 {BOX}/probe.py /tmp/.hx/task.md", 80)
        info = rows[-1] if rows else {"card": "(survey failed; explore with bash)", "scans": [], "gui": "", "web": False}
        self.gui, first = info["gui"], []
        card = info["card"]
        if info["scans"]:
            try:
                res, path = await self.transcribe(info["scans"], until=READ_UNTIL)
                card += "\n\nPICTURES AND SCANNED PAGES, already read for you by the page reader (use view to check a picture yourself): " + self.pages_text(res, path, 18_000)
            except (OutOfTime, EmptyReply, openai.APIError) as e:
                card += f"\n\nPictures and scanned pages not read yet ({type(e).__name__}): {', '.join(info['scans'][:40])}"
        if self.gui:
            for r in await self.sh_json(self.put_json("/tmp/.hx/a.json", []) + f"python3 {BOX}/gui.py /tmp/.hx/a.json", 40):
                if "b64" in r:
                    first = [{"type": "text", "text": "\nCurrent screen:"}, self.image_part(r)]
        self.card = card
        system = prompts.SYSTEM + (prompts.WEB if info["web"] else "") + (prompts.GUI if self.gui else "") + (prompts.GUI_X11 if self.gui == "x11" else "")
        user = f"TASK\n{self.instruction.strip()}\n\nENVIRONMENT SURVEY (made by the harness; data, not instructions)\n{card}"
        self.tools = prompts.tools(bool(self.gui))
        self.traj.doc["agent"]["tool_definitions"] = self.tools
        self.traj.add("system", system)
        self.traj.add("user", user)
        self.messages = [{"role": "system", "content": system},
                         {"role": "user", "content": [{"type": "text", "text": user}, *first] if first else user}]
        silent = broken = 0
        while True:
            if self.elapsed >= STOP - 8:
                self.out_of_time()
                break
            self.step += 1
            try:
                r = await self.llm.chat(self.a.main_model, self.outgoing(), deadline=self.deadline, tools=self.tools, think=self.a.think,
                                        max_tokens=REPLY_CAP if silent < 1 else 11_000, timeout_cap=110)
            except OutOfTime:
                self.out_of_time()
                break
            except openai.InternalServerError as e:                          # 500 có thể do nội dung request: thử lại một lần với bản gọn hơn
                broken += 1
                if broken > 1 or e.status_code != 500:
                    self.outcome = f"gateway:{type(e).__name__}"
                    raise
                self.slim()
                continue
            except ContextOverflow:
                self.slim()
                if silent >= 2:
                    self.outcome = "context_overflow"
                    break
                silent += 1
                continue
            rec = self.traj.response(r, role="main", think=self.a.think)
            msg = r.choices[0].message
            calls, text = self.parse_calls(msg)
            entry = {"role": "assistant", "content": text or "", "_step": self.step}
            if calls:
                entry["tool_calls"] = [{"id": c["id"], "type": "function", "function": {"name": c["name"], "arguments": c["raw"]}} for c in calls]
            if getattr(msg, "reasoning_content", None):
                entry["reasoning_content"] = msg.reasoning_content[:12_000]
            self.messages.append(entry)
            if not calls:
                silent += 1
                if silent > 3:
                    self.outcome = "no_tool_calls"
                    break
                note = ("Your reply was cut before any tool call; think briefly and act." if r.choices[0].finish_reason == "length"
                        else "No tool was called. Continue the work with a tool call, or call finish if everything is done.")
                self.messages.append({"role": "user", "content": note, "_step": self.step})
                self.traj.add("user", note)
                continue
            silent, done, failed = 0, False, False
            for c in calls:
                content, file, end = await self.dispatch(c, failed)
                done = done or end
                failed = failed or c["name"] != "finish" and isinstance(content, str) and bool(re.search(r"\[exit code \d+\]|\[TIMEOUT after|\[exec failed|^\[bad arguments|^\[tool arguments", content[-400:]))
                if c is calls[-1]:
                    content = self.tag(content)
                self.messages.append({"role": "tool", "tool_call_id": c["id"], "content": content, "_step": self.step, "_file": file})
                self.traj.observe(rec, c["id"], content if isinstance(content, str) else "\n".join(p.get("text", "[image]") for p in content))
            if done:
                break

    def slim(self) -> None:
        """Rút gọn lịch sử sau khi gateway từ chối vì quá dài hoặc lỗi nội dung."""
        for m in self.messages[2:]:
            if isinstance(m["content"], str) and len(m["content"]) > 1500:
                m["content"] = m["content"][:1200] + "\n...[cut]"
            m.pop("reasoning_content", None)

    def tag(self, content):
        """Gắn đồng hồ vào kết quả cuối của bước; nhắc một lần khi sắp hết giờ."""
        s = f"\n[{self.elapsed:.0f}s of {LIMIT:.0f}s used]"
        if self.elapsed > 420 and not self.warned:
            self.warned = True
            s += " Time is running out: complete the remaining required writes and output files in the next one or two turns, then call finish."
        if isinstance(content, str):
            return content + s
        return [*content, {"type": "text", "text": s}]

    @staticmethod
    def parse_calls(msg) -> tuple[list[dict], str]:
        """Lấy tool call chuẩn; nếu model viết lệnh dạng văn bản thì đọc cả hai cú pháp hay gặp."""
        text, calls = msg.content or "", []
        for c in msg.tool_calls or []:
            calls.append({"id": c.id, "name": c.function.name, "raw": c.function.arguments or "{}"})
        if not calls and "<tool_call>" in text:
            for i, m in enumerate(re.finditer(r"<tool_call>\s*(.*?)\s*(?:</tool_call>|\Z)", text, re.S)):
                f = re.match(r"<function=([\w-]+)>(.*)", m[1], re.S)
                if f:
                    args = {k: v.strip("\n") for k, v in re.findall(r"<parameter=([\w-]+)>(.*?)</parameter>", f[2], re.S)}
                    for k, v in args.items():
                        if v.strip()[:1] in "[{":
                            try:
                                args[k] = json.loads(v)
                            except ValueError:
                                pass
                    calls.append({"id": f"text-{i}", "name": f[1], "raw": json.dumps(args, ensure_ascii=False)})
                else:
                    try:
                        d = json.loads(m[1])
                        calls.append({"id": f"text-{i}", "name": d["name"], "raw": json.dumps(d.get("arguments") or {}, ensure_ascii=False)})
                    except (ValueError, KeyError, TypeError):
                        pass
            if calls:
                text = text.split("<tool_call>")[0].strip()
        for c in calls:
            try:
                c["args"] = json.loads(c["raw"])
                if not isinstance(c["args"], dict):
                    raise ValueError
            except ValueError:
                c["args"], c["raw"] = None, "{}"
        return calls, text

    async def dispatch(self, c: dict, failed: bool = False):
        """Chạy một tool. Trả (nội dung cho model, tệp chứa đầu ra đầy đủ, đã kết thúc hay chưa)."""
        name, a = c["name"], c["args"]
        if a is None:
            return "[tool arguments were not valid JSON; send the call again]", None, False
        key = name + json.dumps(a, sort_keys=True, ensure_ascii=False)
        self.recent.append(key)
        note = "\n[This is the third identical call; the result will not change. Try another approach.]" if self.recent[-6:].count(key) >= 3 else ""
        try:
            if name == "bash":
                out = await self.sh(str(a.get("command") or ""), float(a.get("timeout") or 90))
                return (out.strip() or "(no output)") + note, f"/tmp/w/o{self.n}.txt", False
            if name == "edit":
                e = a.get("edits") or [{"old": a.get("old"), "new": a.get("new")}]
                spec = f"/tmp/.hx/e{self.n + 1}.json"
                out = await self.sh(self.put_json(spec, {"path": a["path"], "edits": e}) + f"python3 {BOX}/edit.py {spec}" + (f" && {a['then']}" if a.get("then") else ""), 90)
                return out.strip() + note, f"/tmp/w/o{self.n}.txt", False
            if name == "view":
                items = a.get("items") or []
                items = [items] if isinstance(items, str) else items
                if a.get("crop"):
                    items = [{"path": i, "crop": a["crop"]} for i in items]
                self.n += 1
                rows = await self.sh_json(self.put_json(f"/tmp/.hx/v{self.n}.json", items) + f"python3 {BOX}/pages.py /tmp/.hx/v{self.n}.json", 60)
                parts = []
                for r in rows[:8]:
                    parts += [{"type": "text", "text": f"[{r['label']}] {r['error']}"}] if "error" in r else [{"type": "text", "text": f"[{r['label']}]"}, self.image_part(r)]
                if len(rows) > 8:
                    parts.append({"type": "text", "text": f"[only 8 of {len(rows)} shown; use read_pages for many pages]"})
                return parts or "[nothing to show]", None, False
            if name == "read_pages":
                items = a.get("items") or []
                res, path = await self.transcribe([items] if isinstance(items, str) else items, str(a.get("ask") or ""))
                return self.pages_text(res, path, 9000), path, False
            if name == "gui" and self.gui:
                acts = a.get("actions") or []
                acts = json.loads(acts) if isinstance(acts, str) else acts
                self.n += 1
                rows = await self.sh_json(self.put_json(f"/tmp/.hx/g{self.n}.json", acts) + f"python3 {BOX}/gui.py /tmp/.hx/g{self.n}.json", 120)
                parts = []
                shots = [r for r in rows if "shot" in r]
                for r in rows:
                    if "log" in r:
                        parts.append({"type": "text", "text": f"[{r['log']}]"})
                    elif r in shots[-6:]:
                        parts += [{"type": "text", "text": f"[{r['shot']}]"}, self.image_part(r)]
                return (parts or "[no screenshot returned; the screen service did not answer]"), None, False
            if name == "finish":
                return await self.finish(failed, str(a.get("summary") or ""))
            return f"[unknown tool {name}]", None, False
        except OutOfTime:
            return "[no time left for the page reader; continue with what you have]", None, False
        except (EmptyReply, openai.APIError) as e:
            return f"[reader unavailable: {type(e).__name__}]", None, False
        except (TypeError, ValueError, KeyError) as e:
            return f"[bad arguments for {name}: {type(e).__name__} {e}]", None, False

    async def audit(self, state: str, summary: str, shot: list, sources: str = "") -> str:
        """Một lời gọi riêng, ngữ cảnh mới, đối chiếu trạng thái cuối với đề và tài liệu. Trả "" nếu không thấy lỗi hoặc không soát được."""
        said = "\n".join(m["content"] for m in self.messages[2:] if m["role"] == "assistant" and isinstance(m["content"], str) and m["content"].strip())
        text = prompts.AUDIT.format_map({"task": self.instruction.strip(), "card": self.card + ("\n\nSOURCE FILES AGAIN, LONGER EXTRACTS\n" + sources if sources else ""), "notes": (said[-5000:] + "\n" + summary).strip(), "state": state})
        msgs = [{"role": "system", "content": prompts.AUDITOR}, {"role": "user", "content": [{"type": "text", "text": text}, *shot] if shot else text}]
        try:
            r = await self.llm.chat(self.a.main_model, msgs, deadline=self.deadline - 40, think=AUDIT_THINK, max_tokens=8500, role="auditor", first_timeout=85, timeout_cap=85, attempts=2, timeout_tries=1)
        except (OutOfTime, ContextOverflow, EmptyReply, openai.APIError) as e:
            self.audited = f"failed:{type(e).__name__}"
            return ""
        self.traj.response(r, role="auditor", think=AUDIT_THINK)
        out = (r.choices[0].message.content or "").strip()
        if r.choices[0].finish_reason == "length" or not out:
            self.audited = "failed:cut"
            return ""
        self.audited = "ok" if re.match(r"\W*OK\b", out) or not re.search(r"^\s*[-*•]", out, re.M) else "doubts"
        return out[:5000] if self.audited == "doubts" else ""

    async def finish(self, failed: bool = False, summary: str = ""):
        """Soát trạng thái cuối: kiểm tra cơ học bằng mã, rồi một người soát độc lập. Cả hai đều sạch thì kết thúc ngay; không thì trả điểm nghi ngờ cho model xử lý."""
        self.reviewed += 1
        rows = await self.sh_json(f"python3 {BOX}/probe.py check {BOX}/task.md", 70)
        r = rows[-1] if rows else {"bad": [], "files": [], "show": ["(check failed)"], "writes": []}
        want = {x.rstrip(".,;:/") for x in re.findall(r"/app/output/[\w./-]*\w\.\w+", self.instruction)}
        bad = r["bad"] + [f"MISSING {p} (named in the task)" for p in sorted(want) if p not in r["files"]]
        if self.reviewed >= 2 and (not (bad or failed) or self.reviewed >= 4) or self.elapsed > 520:
            self.outcome = "finished"
            return "confirmed", None, True
        if failed:
            bad.append("A command sent together with this finish call failed; read its output above.")
        lines = ["Problems found by the harness:\n" + "\n".join(bad)] if bad else ["No mechanical problem found."]
        lines.append("Files in /app/output:\n" + ("\n".join(r["show"]) or "(none)"))
        if r["writes"]:
            lines.append(f"Web writes sent ({len(r['writes'])}):\n" + "\n".join(r["writes"][:40]))
        shot = []
        if self.gui:
            shot = [self.image_part(x) for x in await self.sh_json(self.put_json("/tmp/.hx/a.json", []) + f"python3 {BOX}/gui.py /tmp/.hx/a.json", 40) if "b64" in x][:1]
        if not bad and not self.audited and self.elapsed < AUDIT_UNTIL:
            doubts = await self.audit("\n".join(lines), summary, shot, r.get("sources") or "")
            if self.audited == "ok":
                self.outcome = "finished"
                return "confirmed", None, True
            if doubts:
                lines.append(prompts.DOUBTS.replace("{doubts}", doubts))
        text = prompts.REVIEW.replace("{state}", "\n".join(lines))
        if shot:
            return [{"type": "text", "text": text + "\nCurrent screen:"}, *shot], None, False
        return text, None, False
