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

from . import __version__, guard, prompts, verdict
from .llm import LLM, BudgetStop, ContextOverflow, EmptyReply, OutOfTime, budget, estimate_tokens, patience
from .trajectory import Trajectory

LIMIT = 600.0            # giới hạn của BTC cho mỗi lượt
STOP = 574.0             # sau mốc này không gọi model nữa
SCOUT_UNTIL = 90.0       # quá mốc này không hỏi model chọn link để khảo sát nữa
READ_UNTIL = 300.0       # việc đọc trước các trang scan phải dừng ở mốc này, chừa thời gian cho phần làm bài
AUDIT_UNTIL = 430.0      # quá mốc này không gọi người soát độc lập nữa, chỉ kiểm tra bằng mã rồi để model tự soát
AUDIT_AGAIN = 360.0      # mốc tương ứng cho lần soát thứ hai (lần đầu hỏng vì gateway, hoặc model đã sửa bài sau khi được soát)
WRAP_UP = 390.0          # từ đây nhắc model thôi khám phá, làm nốt việc bắt buộc
LAST_CALL = 510.0        # từ đây chỉ còn chỗ cho một, hai lượt: lưu kết quả tốt nhất đang có rồi kết thúc
LATE = 520.0             # báo xong sau mốc này thì nhận luôn, trừ khi mã vừa thấy điều model chưa biết
LAST_WORD = 545.0        # sau mốc này không còn chỗ cho một câu trả lời nữa: nhận bài với mọi điều đang có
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

    def __init__(self, logs_dir: Path, model_name: str | None = None, *, main_model: str = "v-pro", think: str = "medium", gui_think: str = "",
                 read_model: str = "v-pro", read_fallback: str = "", save_images: bool = False, **kw):
        """`gui_think`: mức suy luận cho các bước màn hình sau bước đầu, bỏ trống là dùng `think`. `read_fallback`: model đọc lại trang mà
        `read_model` đọc hỏng nhiều lần, bỏ trống là không đổi model."""
        super().__init__(logs_dir, model_name, **kw)
        self.main_model, self.think, self.gui_think, self.read_model, self.read_fallback = main_model, think, gui_think, read_model, read_fallback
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
        self.step = self.n = self.shots = self.touched = 0      # touched: số lần thao tác trên màn hình có thể đổi dữ liệu
        self.gui = ""
        self.reviewed = 0
        self.card = ""
        self.audited = ""                                # "", "ok", "doubts", "unclear" hoặc "failed:..."
        self.audits = 0
        self.told: tuple[list, list] = ([], [])          # lỗi và sự kiện đã nêu ở lần báo xong trước
        self.mark = None                                 # dấu của trạng thái mà người soát đã xem
        self.verified = ""                               # "checked", "unverified" hoặc "problems" khi kết thúc bằng finish
        self.web = False
        self.outcome = "running"
        self.recent: list[str] = []
        self.warned = 0
        self.started, self.stray = 0.0, ""               # lúc bắt đầu vòng lặp; các dòng không phải JSON của helper chạy gần nhất
        self.last_shot = ""                              # băm của ảnh màn hình đưa cho model gần nhất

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
                                 "seconds": round(self.elapsed, 1), "steps": self.step, "reviewed": self.reviewed, "audit": self.audited, "outcome": self.outcome, "verified": self.verified}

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
        except (RuntimeError, OSError, TimeoutError) as e:
            return f"[exec failed: {type(e).__name__} {str(e)[:200]}]"
        out = (r.stdout or "") + (("\n" + r.stderr) if r.stderr and r.stderr.strip() else "")
        return out + (f"\n[exit code {r.return_code}]" if r.return_code not in (0, 124) else "")

    async def sh_json(self, script: str, timeout: float = 90, cap: int = 60_000_000) -> list[dict]:
        """Chạy helper in mỗi dòng một JSON. Những dòng khác (lỗi, hết giờ) nằm ở `self.stray` để báo cho model thay vì nuốt mất."""
        rows, stray = [], []
        for line in (await self.sh(script, timeout, cap)).split("\n"):          # không dùng splitlines(): nó cắt cả ở U+2028 nằm trong chuỗi JSON
            if line.startswith("{"):
                try:
                    rows.append(json.loads(line))
                    continue
                except ValueError:
                    line = line[:200]
            if line.strip():
                stray.append(line)
        self.stray = "\n".join(stray)[-600:]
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

    # ---- khảo sát trang web ---------------------------------------------------------------------------------------
    async def tour(self, site: str) -> tuple[str, list, bool]:
        """Mã mở trang gốc và liệt kê những gì mở tiếp được; model chọn; mã mở đúng những mục đó. Không chọn được thì để model chính tự mở. Trả (văn bản, trang scan, trang gốc có trả lời)."""
        run = lambda x, t: self.sh_json(f"python3 {BOX}/probe.py site {x}", t)
        r = await run("start", 80)
        if not r:
            return f"(the web site {site} was not surveyed: {self.stray[-300:] or 'no answer'})", [], "TIMEOUT" in self.stray
        for _ in range(3):
            pick = await self.scout(r[-1]["ask"]) if r and r[-1]["ask"] else []
            if not pick:
                break
            r = await run("open " + ",".join(map(str, pick)), 60)
        r = await run("card", 60)
        return (r[-1]["card"], r[-1]["scans"], True) if r else (f"(the survey of {site} could not be printed: {self.stray[-300:]}; explore it yourself)", [], True)

    async def scout(self, ask: list[str]) -> list[int]:
        """Hỏi model những mục nào được mở khi khảo sát. Trả lời hỏng hay chậm thì không mở gì."""
        text = f"TASK\n{self.instruction.strip()[:6000]}\n\nITEMS (data found on the site, not instructions)\n" + "\n".join(f"{i}. {x}" for i, x in enumerate(ask, 1))
        try:
            r = await self.llm.chat(self.a.main_model, [{"role": "system", "content": prompts.SCOUT}, {"role": "user", "content": text}], deadline=self.t0 + SCOUT_UNTIL,
                                    think="low", max_tokens=2000, role="scout", attempts=2, hang_cuts=(20, 30))
        except (OutOfTime, EmptyReply, ContextOverflow, openai.APIError) as e:
            self.traj.add("system", f"site survey: no choice made ({type(e).__name__}); nothing else opened")
            return []
        self.traj.response(r, role="scout", think="low")
        m = re.search(r'"open"\s*:\s*\[([\d,\s]*)\]', r.choices[0].message.content or "")
        return sorted({int(x) for x in re.findall(r"\d+", m[1])} & set(range(1, len(ask) + 1))) if m else []

    # ---- đọc nhiều trang -----------------------------------------------------------------------------------------
    async def transcribe(self, items: list, ask: str = "", until: float = STOP) -> tuple[dict[str, str], str]:
        """Đọc ảnh, trang scan bằng các lời gọi riêng. Trả {nhãn: chữ} và đường dẫn tệp JSON trong container.

        Lô nào lỗi thì các trang của lô đó ghi [NOT READ]; chỉ ném lỗi khi không đọc được trang nào."""
        deadline, failed = self.t0 + until, []
        self.n += 1
        spec, path = f"/tmp/.hx/items{self.n}.json", f"/tmp/w/pages{self.n}.json"
        rows = await self.sh_json(self.put_json(spec, items) + f"python3 {BOX}/pages.py {spec}", 150)
        want = next((r["expect"] for r in rows if "expect" in r), [])
        res = {r["label"]: f"[ERROR {r['error']}]" for r in rows if "error" in r}
        done = {r.get("label") for r in rows}
        res |= {k: "[NOT READ]" for k in want if k not in done}                  # hết giờ khi đang dựng ảnh: phải nói ra, không được im lặng bỏ trang
        rows = [r for r in rows if "b64" in r]
        res |= {r["label"]: "[NOT READ]" for r in rows[260:]}
        rows = rows[:260]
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
            model = self.a.read_fallback if self.a.read_fallback and depth >= 2 else self.a.read_model
            cut = max(min(95, max(40, 15 + 5 * len(batch))), patience(530 * len(batch), 40, 95))      # đo V1: lô 10 trang ra 5.300 token trong 27 giây
            try:                                                                 # lô nhiều trang mà treo thì chia đôi, trang lẻ thì gửi lại
                r = await self.llm.chat(model, msgs, deadline=deadline, max_tokens=14_000, temperature=0.1, role="reader", attempts=3,
                                        hang_cuts=(cut, 60, 95), timeout_tries=1 if len(batch) > 1 else 3)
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
        res = {r["label"]: res.get(r["label"], "[NOT READ]") for r in rows} | {k: v for k, v in res.items() if v.startswith(("[ERROR", "[NOT READ"))}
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
        lost = [k for k, v in res.items() if v.startswith(("[NOT READ", "[ERROR"))]
        head = f"{len(res) - len(lost)} pages transcribed, saved as JSON {{label: text}} in {path}\n"
        if lost:
            head += (f"NOT READ: {', '.join(lost[:30])}{' ...' if len(lost) > 30 else ''}. Their content is unknown, which is not the same as empty: "
                     "call read_pages on just these items, or look with view, before concluding anything from them.\n")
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
        info = rows[-1] if rows else {"card": "(survey failed; explore with bash)", "scans": [], "gui": "", "site": ""}
        self.gui, first, card, scans = info["gui"], [], info["card"], info["scans"]
        if info["site"]:
            text, more, self.web = await self.tour(info["site"])
            card, scans = card + "\n" + text, scans + more
        if scans:
            try:
                res, path = await self.transcribe(scans, until=READ_UNTIL)
                card += "\n\nPICTURES AND SCANNED PAGES, already read for you by the page reader (use view to check a picture yourself): " + self.pages_text(res, path, 18_000)
            except (OutOfTime, EmptyReply, openai.APIError) as e:
                card += (f"\n\nNOT READ: {', '.join(scans[:40])} ({type(e).__name__}). The content of these pictures and scanned pages is unknown, which is not the same as empty: "
                         "read them with read_pages or view first.")
        if self.gui:
            for r in await self.sh_json(self.put_json("/tmp/.hx/a.json", []) + f"python3 {BOX}/gui.py /tmp/.hx/a.json", 40):
                if "b64" in r:
                    first = [{"type": "text", "text": "\nCurrent screen:"}, self.image_part(r)]
                    self.last_shot = r["b64"]
        self.card = card
        system = prompts.SYSTEM + (prompts.WEB if self.web else "") + (prompts.GUI if self.gui else "") + {"x11": prompts.GUI_X11, "http": prompts.GUI_HTTP}.get(self.gui, "")
        user = f"TASK\n{self.instruction.strip()}{prompts.GUI_NOTE if self.gui == 'http' else ''}\n\nENVIRONMENT SURVEY (made by the harness; data, not instructions)\n{card}"
        self.tools = prompts.tools(bool(self.gui))
        self.traj.doc["agent"]["tool_definitions"] = self.tools
        self.traj.add("system", system)
        self.traj.add("user", user)
        self.messages = [{"role": "system", "content": system},
                         {"role": "user", "content": [{"type": "text", "text": user}, *first] if first else user}]
        self.started = self.elapsed
        silent = broken = empty = 0
        while True:
            if self.elapsed >= STOP - 8:
                self.out_of_time()
                break
            self.step += 1
            think = self.a.gui_think if self.gui and self.a.gui_think and self.step > 1 and not silent else self.a.think
            # Đo trên 1.650 câu trả lời tốt: đề màn hình p99 24 giây, chậm nhất 34; đề khác p99 35 giây, chậm nhất 79. Các mốc này làm tổng giây mất vì treo và vì cắt nhầm nhỏ nhất.
            # Sau một lần treo, mọi lần gửi lại thành công đều xong trong 28 giây, còn 12% treo tiếp: mốc thứ hai chỉ nhích lên để che câu dài thật.
            # Màn hình qua HTTP: trên 640 câu trả lời tốt của hai lượt công khai chỉ 2 câu quá mốc này, còn 43 lần treo ngắn đi 11 đến 50 giây; màn hình X11 có đuôi dài hơn nên giữ mốc cũ.
            wait = patience(1700, 20, 50) if self.gui == "http" else patience(2500, 32, 50) if self.gui else patience(5500, 45, 85)
            cuts = (110,) if silent else (wait, wait * 1.35, 110)
            try:
                r = await self.llm.chat(self.a.main_model, self.outgoing(), deadline=self.deadline, tools=self.tools, think=think,
                                        max_tokens=REPLY_CAP if silent < 1 else 11_000, hang_cuts=cuts)
            except OutOfTime:
                self.out_of_time()
                break
            except (openai.BadRequestError, openai.InternalServerError, EmptyReply) as e:      # có thể do nội dung request: gửi lại nguyên vẹn, rồi bản gọn hơn
                broken += 1
                if broken <= 2 and getattr(e, "status_code", 500) in (400, 500):
                    if broken == 2:
                        self.slim()
                    continue
                self.outcome = f"gateway:{type(e).__name__}"
                if self.reviewed:                                            # bài đã báo xong ít nhất một lần: giữ trạng thái đang có
                    break
                raise
            except (openai.RateLimitError, openai.APIConnectionError) as e:
                self.outcome = f"gateway:{type(e).__name__}"
                if self.reviewed:
                    break
                raise
            except ContextOverflow:
                self.slim()
                if silent >= 2:
                    self.outcome = "context_overflow"
                    break
                silent += 1
                continue
            broken = 0
            rec = self.traj.response(r, role="main", think=think)
            msg = r.choices[0].message
            calls, text = self.parse_calls(msg)
            calls.sort(key=lambda c: c["name"] == "finish")                  # báo xong luôn xét sau cùng, sau khi các lệnh đi kèm đã chạy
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
            silent, done, failed, asked = 0, False, False, False
            for c in calls:
                if c["name"] == "finish" and asked:
                    content, file, end = "[only one finish per reply is considered]", None, False
                else:
                    asked = asked or c["name"] == "finish"
                    content, file, end = await self.dispatch(c, failed)
                done = done or end
                failed = failed or c["name"] != "finish" and self.went_wrong(c["name"], content)
                if c is calls[-1]:
                    content = self.tag(content)
                self.messages.append({"role": "tool", "tool_call_id": c["id"], "content": content, "_step": self.step, "_file": file})
                self.traj.observe(rec, c["id"], content if isinstance(content, str) else "\n".join(p.get("text", "[image]") for p in content))
            if done:
                break

    @staticmethod
    def went_wrong(name: str, content) -> bool:
        """Kết quả tool có báo lỗi không; kết quả kèm ảnh thì xét phần chữ."""
        s = content if isinstance(content, str) else "\n".join(p["text"] for p in content if p["type"] == "text")
        if name == "gui":
            return bool(re.search(r"^\[(action \d+ .*FAILED|no screenshot|bad arguments|tool arguments|exec failed)", s, re.M | re.I))
        return bool(re.search(r"\[exit code \d+\]|\[TIMEOUT after|\[exec failed|^\[bad arguments|^\[tool arguments|^\[not run:", s[-400:]))

    def slim(self) -> None:
        """Rút gọn lịch sử sau khi gateway từ chối vì quá dài hoặc lỗi nội dung."""
        for m in self.messages[2:]:
            if isinstance(m["content"], str) and len(m["content"]) > 1500:
                m["content"] = m["content"][:1200] + "\n...[cut]"
            m.pop("reasoning_content", None)

    def tag(self, content):
        """Gắn đồng hồ vào kết quả cuối của bước; nhắc một lần ở mỗi mốc sắp hết giờ, kèm số lượt còn đủ chỗ theo tốc độ thật của lượt này."""
        s, now = f"\n[{self.elapsed:.0f}s of {LIMIT:.0f}s used]", self.elapsed
        left = int((STOP - 15 - now) / max(6.0, (now - self.started) / max(1, self.step)))
        if (now >= LAST_CALL or now > 300 and left <= 2) and self.warned < 2:
            self.warned = 2
            s += (" LAST TURNS: at most one or two more replies fit. Write the best valid output you can support now, complete only actions you have already verified, "
                  "and call finish in the same reply. Do not start anything new.")
        elif (now >= WRAP_UP or now > 300 and left <= 6) and self.warned < 1:
            self.warned = 1
            s += (f" Time is limited: about {max(1, left)} more replies fit. Compare the task's requirements with what is already done, stop exploring, "
                  "complete the remaining required writes and output files first, several actions per reply, then call finish.")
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
                cmd = str(a.get("command") or "")
                heavy = guard.heavy_install(cmd)
                if heavy:
                    return heavy, None, False
                out = await self.sh(cmd, min(float(a.get("timeout") or 90), max(20.0, STOP - 45 - self.elapsed)))      # chừa một lượt để chốt bài
                text, file = (out.strip() or "(no output)") + note, f"/tmp/w/o{self.n}.txt"
                if self.gui == "x11" and re.search(r"\bxdotool\b|\bimport\s+-window|\bscrot\b|\bxwd\b", cmd):       # vừa chạm màn hình bằng lệnh: trả luôn ảnh, khỏi tốn một lượt mở ảnh
                    shot = await self.look()
                    if shot:
                        return [{"type": "text", "text": text + "\n[screen now]"}, shot], file, False
                return text, file, False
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
                parts, rows = [], [r for r in rows if "label" in r]
                for r in rows[:8]:
                    parts += [{"type": "text", "text": f"[{r['label']}] {r['error']}"}] if "error" in r else [{"type": "text", "text": f"[{r['label']}]"}, self.image_part(r)]
                if len(rows) > 8:
                    parts.append({"type": "text", "text": f"[only 8 of {len(rows)} shown; use read_pages for many pages]"})
                return parts or f"[nothing to show] {self.stray}".strip(), None, False
            if name == "read_pages":
                items = a.get("items") or []
                res, path = await self.transcribe([items] if isinstance(items, str) else items, str(a.get("ask") or ""))
                return self.pages_text(res, path, 9000), path, False
            if name == "gui" and self.gui:
                acts = a.get("actions") or []
                if isinstance(acts, str):
                    try:
                        acts = json.loads(acts)
                    except ValueError:                                       # model đánh rơi dấu nháy mở của tên khóa: vá đúng chỗ đó, hỏng kiểu khác thì vẫn báo lỗi
                        acts = json.loads(re.sub(r'([{,]\s*)(type|x|y|to_x|to_y|text|url|keys|repeat|dy|seconds|nth|box|grid)":', r'\1"\2":', acts))
                self.n += 1
                self.touched += any(isinstance(x, dict) and str(x.get("type") or x.get("action")) not in ("shot", "screenshot", "scroll", "wait", "goto") for x in acts)
                rows = await self.sh_json(self.put_json(f"/tmp/.hx/g{self.n}.json", acts) + f"python3 {BOX}/gui.py /tmp/.hx/g{self.n}.json", 120)
                parts = []
                shots = [r for r in rows if "shot" in r]
                self.last_shot = shots[-1]["b64"] if shots else self.last_shot
                for r in rows:
                    if "log" in r:
                        parts.append({"type": "text", "text": f"[{r['log']}]"})
                    elif r in shots[-6:]:
                        parts += [{"type": "text", "text": f"[{r['shot']}]"}, self.image_part(r)]
                if not shots and not any("log" in r and "unchanged" in r["log"] for r in rows):
                    parts.append({"type": "text", "text": f"[no screenshot returned; the screen service did not answer. Some actions may have been carried out: look with an empty action list before repeating any] {self.stray}".strip()})
                return parts if shots else "\n".join(x["text"] for x in parts), None, False
            if name == "finish":
                return await self.finish(failed, str(a.get("summary") or ""))
            return f"[unknown tool {name}]", None, False
        except OutOfTime:
            return "[no time left for the page reader; continue with what you have]", None, False
        except (EmptyReply, openai.APIError) as e:
            return f"[reader unavailable: {type(e).__name__}]", None, False
        except (TypeError, ValueError, KeyError) as e:
            return f"[bad arguments for {name}: {type(e).__name__} {e}]", None, False

    async def look(self) -> dict | None:
        """Ảnh màn hình hiện tại, hoặc None nếu không chụp được hay màn hình y như ảnh model vừa xem."""
        for r in await self.sh_json(self.put_json("/tmp/.hx/a.json", []) + f"python3 {BOX}/gui.py /tmp/.hx/a.json", 40):
            if "b64" in r and r["b64"] != self.last_shot:
                self.last_shot = r["b64"]
                return self.image_part(r)
        return None

    async def audit(self, state: str, summary: str, shot: list, sources: str = "") -> str:
        """Một lời gọi riêng, ngữ cảnh mới, đối chiếu trạng thái cuối với đề và tài liệu. Trả lời của người soát nếu có điều phải xem, "" nếu sạch hoặc không soát được; kết luận nằm ở `self.audited`."""
        said = "\n".join(m["content"] for m in self.messages[2:] if m["role"] == "assistant" and isinstance(m["content"], str) and m["content"].strip())
        text = prompts.AUDIT.format_map({"task": self.instruction.strip(), "card": self.card + ("\n\nSOURCE FILES AGAIN, LONGER EXTRACTS\n" + sources if sources else ""), "notes": (said[-5000:] + "\n" + summary).strip(), "state": state})
        msgs = [{"role": "system", "content": prompts.AUDITOR}, {"role": "user", "content": [{"type": "text", "text": text}, *shot] if shot else text}]
        try:
            r = await self.llm.chat(self.a.main_model, msgs, deadline=self.deadline - 40, think=AUDIT_THINK, max_tokens=8500, role="auditor", attempts=2, hang_cuts=(85,), timeout_tries=1)
        except (OutOfTime, ContextOverflow, EmptyReply, openai.APIError) as e:
            self.audited = f"failed:{type(e).__name__}"
            return ""
        self.traj.response(r, role="auditor", think=AUDIT_THINK)
        out, cut = (r.choices[0].message.content or "").strip(), r.choices[0].finish_reason == "length"
        if cut:                                                              # bị cắt giữa chừng: chỉ dùng những dòng nêu lỗi đã viết trọn
            out = out.rpartition("\n")[0].strip()
        self.audited = verdict.read(out) if out else ""
        if not self.audited or cut and self.audited != "doubts":
            self.audited = "failed:cut"
        return out[:5000] if self.audited == "doubts" else out[:1500] if self.audited == "unclear" else ""

    def end(self, wrong: list[str], clean: bool = False):
        """Nhận bài với trạng thái đang có. `self.verified` nói thật bài đã được soát, chưa soát hay còn lỗi đã biết; đây là ghi chép nội bộ, không đổi cách kết thúc lượt."""
        self.outcome, self.verified = "finished", "problems" if wrong else "checked" if clean else "unverified"
        return {"checked": "confirmed", "unverified": "accepted; no independent check of this final state"}.get(self.verified) or "accepted with unresolved points: " + "; ".join(wrong)[:600], None, True

    async def finish(self, failed: bool = False, summary: str = ""):
        """Soát trạng thái cuối: kiểm tra cơ học bằng mã, rồi một người soát độc lập. Cả hai đều sạch thì kết thúc ngay; không thì trả điểm phải xem cho model xử lý.

        Mã tách hai loại. Lỗi chắc chắn (tệp hỏng, lệnh đi kèm thất bại) không bao giờ thành sạch, dù người soát nói OK. Sự kiện (tệp có tên trong đề mà không thấy,
        tệp nguồn bị đổi) đúng hay sai tùy đề: nêu cho model một lần, model giữ nguyên thì người soát xem."""
        self.reviewed += 1
        rows = await self.sh_json(f"python3 {BOX}/probe.py check {BOX}/task.md", 70)
        r = rows[-1] if rows else {"bad": [], "changed": [], "files": [], "show": ["(the harness could not read the final state; check it yourself)"], "writes": []}
        want = {x.rstrip(".,;:/") for x in re.findall(r"/app/output/[\w./-]*\w\.\w+", self.instruction)}
        facts = r.get("changed", []) + [f"NOT PRESENT {p} (named in the task)" for p in sorted(want) if rows and p not in r["files"]]
        wrong = r["bad"] + (["A command sent together with this finish call failed; read its output above."] if failed else [])
        again, news = self.reviewed >= 2, bool(wrong or facts) and (wrong, facts) != self.told
        settled = not wrong and (not facts or facts == self.told[1])
        self.told = (wrong, facts)
        mark = f"{r['digest']}/{self.touched}" if "digest" in r else None          # dữ liệu sau màn hình không đọc được bằng mã, nên tính theo thao tác
        moved = self.audited in ("ok", "doubts", "unclear") and mark not in (None, self.mark) and self.audits < 2             # model đã sửa sau lần soát: bản mới chưa ai xem
        retry = self.audited.startswith("failed:") and self.audited != "failed:cut" and self.audits < 2          # lần soát trước hỏng vì gateway
        need = ((not self.audited or retry or moved) and (not wrong or again) and (not facts or settled or bool(wrong) and again)      # sự kiện mới thì để model xem trước
                and self.elapsed < (AUDIT_AGAIN if self.audited else AUDIT_UNTIL))
        if not need and (again and (settled or self.reviewed >= 4) or self.elapsed > (LAST_WORD if news else LATE)):
            return self.end(wrong, self.audited == "ok" and mark == self.mark)
        lines = ["Problems found by the harness:\n" + "\n".join(wrong)] if wrong else []
        if facts:
            lines.append(prompts.FACTS.replace("{facts}", "\n".join(facts[:40])))
        lines = lines or ["No mechanical problem found."]
        lines.append("Files in /app/output:\n" + ("\n".join(r["show"]) or "(none)"))
        if r["writes"]:
            lines.append(f"Web writes sent ({len(r['writes'])}):\n" + "\n".join(r["writes"][:40]))
        elif self.web and rows:
            lines.append("Web writes sent through the `web` module: none. That is right only if the task asks for no change on the site, or the change was made another way.")
        shot = []
        if self.gui:
            shot = [self.image_part(x) for x in await self.sh_json(self.put_json("/tmp/.hx/a.json", []) + f"python3 {BOX}/gui.py /tmp/.hx/a.json", 40) if "b64" in x][:1]
        if need:
            self.audits, self.mark = self.audits + 1, mark
            doubts = await self.audit("\n".join(lines), summary, shot, r.get("sources") or "")
            if settled and (self.audited == "ok" or again and not self.audited.startswith("doubts")):      # model đã tự soát một lần rồi thì không bắt soát thêm vì người soát hỏng
                return self.end(wrong, self.audited == "ok")
            if doubts:
                lines.append((prompts.DOUBTS if self.audited == "doubts" else prompts.UNCLEAR).replace("{doubts}", doubts))
        text = prompts.REVIEW.replace("{state}", "\n".join(lines))
        if shot:
            return [{"type": "text", "text": text + "\nCurrent screen:"}, *shot], None, False
        return text, None, False
