"""Lời gọi model qua gateway của BTC: một bộ giữ nhịp và một ngân sách token chung cho cả tiến trình, retry có giới hạn, sổ usage.

SDK openai được đặt max_retries=0, nên đây là nơi duy nhất quyết định gửi lại.

Phân loại lỗi (README của kit: Harbor chỉ chạy lại lượt khi lỗi nổi lên đúng một trong bốn tên ServiceUnavailableError,
InternalServerError, APIConnectionError, RateLimitError):
- 429, 5xx, mất kết nối, quá thời gian chờ là lỗi của gateway. Khi chưa có lời gọi nào thành công sau đó, lỗi được giữ ở
  `LLM.pending`; vòng lặp dùng nó để biết lượt dừng vì gateway hay vì harness tự hết giờ.
- APITimeoutError của SDK là lớp con của APIConnectionError nhưng Harbor so đúng tên lớp, nên được chuyển về APIConnectionError.
- Hết giờ do chính harness (xếp hàng, làm chậm) là OutOfTime, không bao giờ được đổi thành lỗi gateway.
"""
from __future__ import annotations

import asyncio
import contextlib
import heapq
import itertools
import json
import os
import random
import re
import sqlite3
import time
from collections import deque
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

import httpx
import openai


class OutOfTime(Exception):
    """Không còn đủ thời gian của nhiệm vụ để gọi model."""


class BudgetStop(Exception):
    """Chạm trần token đặt trước; không gửi thêm request nào."""


class EmptyReply(Exception):
    """Gateway trả 200 nhưng không có câu trả lời nào, sau khi đã thử lại."""


class ContextOverflow(Exception):
    """Đầu vào vượt ngữ cảnh của model."""


class Limiter:
    """Không quá `rpm` request trong mọi cửa sổ `window` giây, tính chung mọi nhiệm vụ của tiến trình.

    Gateway đếm theo phút đồng hồ (đo 1.505 request của V1: 78 lần 429 đều đơn lẻ, đều rơi vào giây 22-58 và gửi lại đầu
    phút sau là được). Vì vậy một lần 429 chỉ làm cả tiến trình dừng tới đầu phút sau; bị chặn hai lần liền mới hạ nhịp.
    Nhịp chỉ được nới từng bậc khi chính nó đang bắt các nhiệm vụ phải chờ và cả một quãng dài không có 429; bị chặn lúc
    đang nới thì lùi về và đợi lâu gấp đôi trước khi thử lại. Nhiệm vụ gửi ít trong phút vừa rồi được đi trước.
    """

    FLOOR = 6                 # đo 326 request: tỉ lệ 429 không tăng theo số request của chính harness trong khoảng 0–8/phút, nên hạ sâu hơn chỉ mất thời gian
    GAP = 0.8                 # giây tối thiểu giữa hai lần gửi, để không dồn nhiều request vào cùng một lúc
    RECOVER = 12              # số lời gọi thành công liên tiếp trước khi tăng lại một bậc
    CLEAN = 150.0             # giây không có 429 trước khi được nới trên mức gốc

    def __init__(self, rpm: int = 8, window: float = 62.0, clock=time.monotonic, wall=time.time, sleep=asyncio.sleep, ceiling: int | None = None):
        self.top, self.rpm, self.window = rpm, rpm, window
        self.ceiling = max(rpm, ceiling or rpm)
        self.hold, self.quiet_from, self.bound = self.CLEAN, None, 0       # quãng phải sạch trước lần nới kế tiếp; mốc bắt đầu tính; số request phải chờ vì nhịp
        self.clock, self.wall, self.sleep = clock, wall, sleep
        self.sent: deque[tuple[float, str]] = deque()
        self.queue: list[list] = []
        self.seq = itertools.count()
        self.pause_until = 0.0
        self.rejects = 0          # số 429 liên tiếp
        self.failures = 0         # số lỗi liên tiếp mọi loại
        self.streak = 0           # số lời gọi thành công liên tiếp

    def _trim(self, now: float) -> None:
        while self.sent and self.sent[0][0] <= now - self.window:
            self.sent.popleft()

    async def acquire(self, task: str, deadline: float) -> None:
        now = self.clock()
        self._trim(now)
        waiting = sum(1 for e in self.queue if e[3] == task)
        me = [sum(1 for _, t in self.sent if t == task) + waiting, deadline, next(self.seq), task]
        heapq.heappush(self.queue, me)
        try:
            waited = False
            while True:
                now = self.clock()
                self._trim(now)
                if self.quiet_from is None:
                    self.quiet_from = now
                ready = max(self.pause_until, self.sent[-1][0] + self.GAP if self.sent else 0.0)
                if len(self.sent) >= self.rpm:
                    ready = max(ready, self.sent[len(self.sent) - self.rpm][0] + self.window)
                    if not waited and now >= self.pause_until:
                        waited, self.bound = True, self.bound + 1
                if now >= deadline or ready >= deadline:
                    raise OutOfTime()
                if ready <= now and self.queue[0] is me:
                    self.sent.append((now, task))
                    return
                await self.sleep(min(max(ready - now, 0.03), 0.4))
        finally:
            self.queue.remove(me)
            heapq.heapify(self.queue)

    def ok(self) -> None:
        self.rejects = self.failures = 0
        self.streak += 1
        now = self.clock()
        if self.streak >= self.RECOVER and self.rpm < self.top:
            self.rpm, self.streak = self.rpm + 1, 0
        elif self.top <= self.rpm < self.ceiling and self.bound >= 3 and self.quiet_from is not None and now - self.quiet_from >= self.hold:
            self.rpm, self.quiet_from, self.bound = self.rpm + 1, now, 0

    def rejected(self, retry_after: float | None) -> None:
        now, wall = self.clock(), self.wall()
        if now < self.pause_until:                                           # nhiều 429 của cùng một đợt chỉ tính một lần
            return
        self.rejects += 1
        self.failures += 1
        self.streak = 0
        if self.rpm > self.top:                                              # bị chặn lúc đang nới: lùi một bậc, lần sau đợi lâu gấp đôi
            self.rpm, self.hold = self.rpm - 1, min(self.hold * 2, 1200.0)
        elif self.rejects > 1:
            self.rpm = max(self.FLOOR, self.rpm - 1)
        self.quiet_from, self.bound = now, 0
        wait = 60 - wall % 60 + 60 * min(max(0, self.rejects - 2), 3)        # đầu phút sau; từ lần thứ ba liên tiếp thì bỏ thêm trọn phút
        if retry_after is not None:
            wait = retry_after + 30 * min(self.rejects - 1, 4)
        self.pause_until = now + wait + random.uniform(1.0, 3.0)

    def failed(self) -> None:
        self.failures += 1
        self.streak = 0
        if self.failures >= 6:                                               # ngắt mạch: gateway đang hỏng
            self.pause_until = max(self.pause_until, self.clock() + 45)
            self.failures = 3


class Budget:
    """Trần token (0 = không đặt). Giữ chỗ trước khi gửi, quyết toán khi có kết quả. Bản này nằm trong bộ nhớ của tiến trình."""

    def __init__(self, cap: int = 0):
        self.cap, self.used, self.held = cap, 0, 0

    def hold(self, n: int, note: str = ""):
        """Giữ `n` token và trả về phiếu; ném BudgetStop nếu không còn chỗ. Không giữ được thì không được gửi request."""
        if self.cap and self.used + self.held + n > self.cap:
            raise BudgetStop(f"token cap {self.cap} reached: used {self.used}, in flight {self.held}, next request {n}")
        self.held += n
        return n

    def settle(self, ticket, confirmed: int, unsure: int = 0) -> None:
        self.held -= ticket
        self.used += confirmed + unsure


class Ledger(Budget):
    """Như Budget nhưng bền: một tệp SQLite dùng chung cho mọi tiến trình và mọi lần chạy lại.

    Đã chi = số gateway xác nhận + ước tính của request không rõ có bị tính không + khoản giữ của request chưa có kết quả.
    Tiến trình chết giữa chừng thì khoản giữ ở lại vĩnh viễn, tức là coi như đã tốn trọn.
    """

    SUM = "SELECT COALESCE(SUM(confirmed),0), COALESCE(SUM(unsure),0), COALESCE(SUM(held),0) FROM calls"

    def __init__(self, path: str, cap: int):
        super().__init__(cap)
        self.path = path
        with self._db() as db:
            db.execute("CREATE TABLE IF NOT EXISTS calls (id INTEGER PRIMARY KEY, ts TEXT, pid INTEGER, note TEXT, held INTEGER, confirmed INTEGER DEFAULT 0, unsure INTEGER DEFAULT 0)")

    @contextlib.contextmanager
    def _db(self):
        db = sqlite3.connect(self.path, timeout=20, isolation_level=None)
        try:
            db.execute("BEGIN IMMEDIATE")                                    # khóa ghi giữa các tiến trình cho tới COMMIT
            yield db
            db.execute("COMMIT")
        finally:
            db.close()                                                       # chưa COMMIT thì tự hủy

    def totals(self) -> tuple[int, int, int]:
        with self._db() as db:
            return db.execute(self.SUM).fetchone()

    def hold(self, n: int, note: str = ""):
        try:
            with self._db() as db:
                c, u, h = db.execute(self.SUM).fetchone()
                if self.cap and c + u + h + n > self.cap:
                    raise BudgetStop(f"token cap {self.cap} reached: confirmed {c}, unsure {u}, in flight {h}, next request {n}")
                t = db.execute("INSERT INTO calls (ts, pid, note, held) VALUES (?,?,?,?)",
                               (datetime.now(timezone.utc).isoformat(timespec="milliseconds"), os.getpid(), note, n)).lastrowid
        except sqlite3.Error as e:
            raise BudgetStop(f"token ledger not writable: {e}") from e
        self.held += n
        return t, n

    def settle(self, ticket, confirmed: int, unsure: int = 0) -> None:
        t, n = ticket
        super().settle(n, confirmed, unsure)
        try:
            with self._db() as db:
                db.execute("UPDATE calls SET held=0, confirmed=?, unsure=? WHERE id=?", (confirmed, unsure, t))
        except sqlite3.Error:                                                # không ghi được thì khoản giữ ở lại: thừa chứ không thiếu
            pass


_limiter: Limiter | None = None
_budget: Budget | None = None
_speeds: deque[float] = deque(maxlen=12)                                     # token ra mỗi giây của các câu trả lời gần nhất trong tiến trình


def patience(tokens: int, low: float, high: float) -> float:
    """Số giây đáng chờ một câu trả lời dài cỡ `tokens` trước khi coi là treo, theo tốc độ sinh chữ đo được gần đây (có đêm gateway chậm gấp đôi)."""
    speed = sorted(_speeds)[len(_speeds) // 2] if len(_speeds) >= 4 else 100.0
    return max(low, min(high, 8 + tokens / speed))


def limiter() -> Limiter:
    global _limiter
    if _limiter is None:
        _limiter = Limiter(rpm=int(os.environ.get("HARNESS_RPM", "8")), ceiling=int(os.environ.get("HARNESS_RPM_MAX", "14")))
    return _limiter


def budget() -> Budget:
    global _budget
    if _budget is None:
        path, cap = os.environ.get("HARNESS_LEDGER"), int(os.environ.get("HARNESS_TOKEN_CAP", "0"))
        _budget = Ledger(path, cap) if path else Budget(cap)
    return _budget


def model_names() -> dict[str, str]:
    """{'v-pro': '<tên đầy đủ>', ...} lấy từ VNPTAI_MODELS, không viết cứng tên."""
    names = [n.strip() for n in os.environ.get("VNPTAI_MODELS", "").split(",") if n.strip()]
    return {n.split("/")[-1]: n for n in names}


def estimate_tokens(messages: list, tools: list | None = None) -> int:
    chars = img = 0
    for m in messages:
        c = m.get("content")
        for p in c if isinstance(c, list) else [{"type": "text", "text": c or ""}]:
            if p["type"] == "text":
                chars += len(p["text"])
            else:
                img += 1000
        chars += len(m.get("reasoning_content") or "")
        if m.get("tool_calls"):
            chars += len(json.dumps(m["tool_calls"], ensure_ascii=False))
    chars += len(json.dumps(tools or "", ensure_ascii=False))
    return int(chars / 2.8) + img + 120


def retry_after(headers) -> float | None:
    """Số giây gateway bảo chờ, dạng số hoặc dạng ngày giờ; None nếu không nói."""
    v = (headers.get("retry-after") or "").strip()
    try:
        return max(0.0, float(v))
    except ValueError:
        pass
    try:
        return max(0.0, parsedate_to_datetime(v).timestamp() - time.time())
    except (TypeError, ValueError):
        return None


class LLM:
    """Client của một nhiệm vụ. `on_call` nhận một dict cho mỗi lần gửi, kể cả lần lỗi."""

    MAX_429 = 6               # số lần bị 429 tối đa của một lời gọi
    MAX_OTHER = 4             # số lần thử tối đa khi request treo hoặc câu trả lời rỗng
    MAX_DOWN = 14             # mất kết nối, 502-504: chờ gateway sống lại gần tới hết giờ của lượt, thay vì bỏ lượt sau vài giây
    NO_QUOTA = re.compile(r"quota|credit|budget|billing|insufficient|hết hạn mức", re.I)     # 429 vì hết token: gửi lại vô ích

    def __init__(self, base_url: str, api_key: str, task: str, on_call=None):
        self.client = openai.AsyncOpenAI(base_url=base_url, api_key=api_key, max_retries=0, timeout=120)
        self.task, self.on_call = task, on_call or (lambda row: None)
        self.models = model_names()
        self.pending: openai.APIError | None = None      # lỗi gateway gần nhất chưa được một lời gọi thành công nào xóa
        self.pending_since = 0.0                         # lúc chuỗi lỗi đó bắt đầu

    def _fail(self, e: openai.APIError) -> None:
        if self.pending is None:
            self.pending_since = time.monotonic()
        self.pending = e

    async def close(self) -> None:
        await self.client.close()

    def resolve(self, short: str) -> str:
        return self.models.get(short) or next(iter(self.models.values()))

    async def chat(self, model: str, messages: list, *, deadline: float, tools: list | None = None, think: str = "off",
                   max_tokens: int = 4096, temperature: float | None = None, tool_choice: str | None = None,
                   role: str = "main", attempts: int | None = None,
                   hang_cuts: tuple = (70.0, 110.0), timeout_tries: int | None = None):
        """`hang_cuts`: số giây chờ ở lần gửi thứ nhất, thứ hai... tính theo số lần đã treo, không tính các lần 429; hết danh sách thì dùng số cuối.
        Đo V1: câu trả lời tốt chậm nhất mất 42 giây, request quá mốc là treo và gửi lại thường được ngay; nhiệt độ được nâng để tránh lặp suy luận
        lòng vòng. `attempts`, `timeout_tries` chỉ giới hạn lỗi và treo, không giới hạn số lần bị 429."""
        name = self.resolve(model)
        body: dict = {"model": name, "messages": messages, "max_tokens": max_tokens, "stream": False}
        body["temperature"] = temperature if temperature is not None else (0.6 if think != "off" else 0.2)
        if "pro" in name.split("/")[-1]:
            if think != "off":
                body["reasoning_effort"] = think if think in ("low", "medium", "xhigh") else "medium"
        else:
            body["extra_body"] = {"chat_template_kwargs": {"enable_thinking": think != "off"}}
        if tools:
            body["tools"] = tools
            body["tool_choice"] = tool_choice or "auto"
        lim, bud = limiter(), budget()
        guess = estimate_tokens(messages, tools)
        rejected = other = attempt = hangs = 0
        while True:
            attempt += 1
            asked = time.monotonic()
            await lim.acquire(self.task, deadline - 5)
            ticket, sure, unsure = bud.hold(guess + max_tokens, f"{self.task}:{role}"), 0, 0
            t0 = time.monotonic()
            row = {"ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"), "role": role, "model": name, "think": think,
                   "attempt": attempt, "rpm": lim.rpm, "est": guess, "wait": round(t0 - asked, 2)}
            try:
                cut = max(5.0, min(hang_cuts[min(hangs, len(hang_cuts) - 1)], deadline - t0))
                r = await asyncio.wait_for(self.client.chat.completions.create(**body, timeout=httpx.Timeout(cut, connect=min(cut, 10.0))), cut + 3)      # timeout của SDK tính từng lần đọc; đây là trần của cả lời gọi
                u = r.usage
                sure, unsure = (u.prompt_tokens + u.completion_tokens, 0) if u else (0, guess)
                if not r.choices or r.choices[0].message is None:
                    raise EmptyReply("response without choices")
            except openai.APIStatusError as e:
                code = e.status_code
                unsure = 0 if code in (400, 401, 403, 404) else guess       # 429, 5xx: gateway không nói có trừ quota không
                head = {k: v for k, v in e.response.headers.items() if "retry" in k.lower() or "ratelimit" in k.lower()}
                self.on_call(row | {"status": code, "error": str(e)[:300], "sec": round(time.monotonic() - t0, 2),
                                    "unverified_tokens": unsure, **({"headers": head} if head else {})})
                if code == 429:
                    self._fail(e)
                    rejected += 1
                    lim.rejected(retry_after(e.response.headers))
                    if rejected >= (2 if self.NO_QUOTA.search(str(e)) else self.MAX_429):
                        raise
                elif code == 400 and any(k in str(e).lower() for k in ("context", "too long", "maximum", "length", "ngữ cảnh")):
                    raise ContextOverflow(str(e)[:300]) from e
                elif code >= 500:
                    self._fail(e)
                    other += 1
                    lim.failed()
                    if other >= (attempts or (2 if code == 500 else self.MAX_DOWN)):       # 500 có thể do tham số: để nơi gọi sửa request
                        raise
                    await self._backoff(other, deadline)
                else:
                    raise
            except EmptyReply as e:
                self.on_call(row | {"status": None, "error": f"EmptyReply: {e}", "sec": round(time.monotonic() - t0, 2), "unverified_tokens": unsure})
                other += 1
                lim.failed()
                if other >= (attempts or self.MAX_OTHER):
                    raise
            except (openai.APIConnectionError, asyncio.TimeoutError) as e:   # gồm cả APITimeoutError
                if not isinstance(e, openai.APIConnectionError):
                    e = openai.APITimeoutError(request=httpx.Request("POST", str(self.client.base_url)))
                unsure = guess
                self.on_call(row | {"status": None, "error": f"{type(e).__name__}: {e}"[:300], "sec": round(time.monotonic() - t0, 2),
                                    "unverified_tokens": unsure})
                err = e if type(e) is openai.APIConnectionError else openai.APIConnectionError(message=f"{type(e).__name__}: {e}", request=e.request)
                self._fail(err)
                other += 1
                lim.failed()
                slow = isinstance(e, openai.APITimeoutError) and not isinstance(e.__cause__, httpx.ConnectTimeout)      # không nối được máy chủ là mất mạng, không phải treo
                hangs += slow
                if other >= (timeout_tries if slow and timeout_tries else attempts or (self.MAX_OTHER if slow else self.MAX_DOWN)):
                    raise err from e
                if slow:                                                     # đã chờ đủ lâu: gửi lại ngay
                    body["temperature"] = min(1.0, body["temperature"] + 0.3)
                else:
                    await self._backoff(other, deadline)
            except asyncio.CancelledError:                                   # Harbor ngắt lượt khi đang chờ: request đã gửi, coi như đã tốn
                unsure = guess
                self.on_call(row | {"status": None, "error": "Cancelled", "sec": round(time.monotonic() - t0, 2), "unverified_tokens": unsure})
                raise
            else:
                self.pending = None
                lim.ok()
                if u and u.completion_tokens >= 150:
                    _speeds.append(u.completion_tokens / max(0.5, time.monotonic() - t0 - 1.5))
                self.on_call(row | {"status": 200, "id": r.id, "sec": round(time.monotonic() - t0, 2), "finish": r.choices[0].finish_reason,
                                    "prompt": u.prompt_tokens if u else None, "completion": u.completion_tokens if u else None,
                                    "unverified_tokens": 0 if u else guess})
                return r
            finally:
                bud.settle(ticket, sure, unsure)

    @staticmethod
    async def _backoff(n: int, deadline: float) -> None:
        await asyncio.sleep(max(0.0, min(random.uniform(1, 3) * 2 ** (n - 1), random.uniform(20, 30), deadline - time.monotonic() - 6)))
