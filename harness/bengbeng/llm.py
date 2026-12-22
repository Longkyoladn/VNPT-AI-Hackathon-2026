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
import heapq
import itertools
import json
import os
import random
import time
from collections import deque
from datetime import datetime, timezone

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

    Khi có 429, cả tiến trình cùng dừng tới hết cửa sổ hiện tại (giãn dần nếu còn bị chặn) và hạ nhịp một bậc; nhịp chỉ
    tăng lại sau một chuỗi thành công. Nhiệm vụ gửi ít trong phút vừa rồi được đi trước.
    """

    FLOOR = 6                 # đo 326 request: tỉ lệ 429 không tăng theo số request của chính harness trong khoảng 0–8/phút, nên hạ sâu hơn chỉ mất thời gian
    GAP = 0.8                 # giây tối thiểu giữa hai lần gửi, để không dồn nhiều request vào cùng một lúc
    RECOVER = 12              # số lời gọi thành công liên tiếp trước khi tăng lại một bậc

    def __init__(self, rpm: int = 8, window: float = 62.0, clock=time.monotonic, wall=time.time, sleep=asyncio.sleep):
        self.top, self.rpm, self.window = rpm, rpm, window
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
            while True:
                now = self.clock()
                self._trim(now)
                ready = max(self.pause_until, self.sent[-1][0] + self.GAP if self.sent else 0.0)
                if len(self.sent) >= self.rpm:
                    ready = max(ready, self.sent[len(self.sent) - self.rpm][0] + self.window)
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
        if self.streak >= self.RECOVER and self.rpm < self.top:
            self.rpm, self.streak = self.rpm + 1, 0

    def rejected(self, retry_after: float | None) -> None:
        now, wall = self.clock(), self.wall()
        if now < self.pause_until:                                           # nhiều 429 của cùng một đợt chỉ tính một lần
            return
        self.rejects += 1
        self.failures += 1
        self.streak = 0
        self.rpm = max(self.FLOOR, self.rpm - 1)
        wait = retry_after if retry_after is not None else 60 - wall % 60    # chưa rõ cách đếm: chờ tới phút kế tiếp
        if self.rejects > 1:
            wait += 30 * min(self.rejects - 1, 4)
        self.pause_until = now + wait + random.uniform(1.0, 3.0)

    def failed(self) -> None:
        self.failures += 1
        self.streak = 0
        if self.failures >= 6:                                               # ngắt mạch: gateway đang hỏng
            self.pause_until = max(self.pause_until, self.clock() + 45)
            self.failures = 3


class Budget:
    """Trần token của cả tiến trình (0 = không đặt). Giữ chỗ trước khi gửi, quyết toán bằng usage của gateway khi có."""

    def __init__(self, cap: int = 0):
        self.cap, self.used, self.held = cap, 0, 0

    def hold(self, n: int) -> None:
        if self.cap and self.used + self.held + n > self.cap:
            raise BudgetStop(f"token cap {self.cap} reached: used {self.used}, in flight {self.held}, next request {n}")
        self.held += n

    def settle(self, held: int, used: int) -> None:
        self.held -= held
        self.used += used


_limiter: Limiter | None = None
_budget: Budget | None = None


def limiter() -> Limiter:
    global _limiter
    if _limiter is None:
        _limiter = Limiter(rpm=int(os.environ.get("HARNESS_RPM", "8")))
    return _limiter


def budget() -> Budget:
    global _budget
    if _budget is None:
        _budget = Budget(int(os.environ.get("HARNESS_TOKEN_CAP", "0")))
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


class LLM:
    """Client của một nhiệm vụ. `on_call` nhận một dict cho mỗi lần gửi, kể cả lần lỗi."""

    MAX_429 = 6               # số lần bị 429 tối đa của một lời gọi
    MAX_OTHER = 4             # số lần thử tối đa với lỗi gateway khác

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
                   role: str = "main", attempts: int | None = None, timeout_cap: float = 120.0,
                   first_timeout: float = 70.0, timeout_tries: int | None = None):
        """`first_timeout`: lần gửi đầu chỉ chờ chừng này giây. Đo thực tế 97% câu trả lời về trong 35 giây; chờ lâu hơn thường là model suy luận
        lòng vòng hoặc request bị treo, nên lần gửi lại sau khi quá giờ dùng nhiệt độ cao hơn."""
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
        rejected = other = attempt = 0
        while True:
            attempt += 1
            await lim.acquire(self.task, deadline - 5)
            hold = guess + max_tokens
            bud.hold(hold)
            spent = 0
            t0 = time.monotonic()
            row = {"ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"), "role": role, "model": name, "think": think,
                   "attempt": attempt, "rpm": lim.rpm, "est": guess}
            try:
                r = await self.client.chat.completions.create(**body, timeout=max(5.0, min(timeout_cap if attempt > 1 else min(first_timeout, timeout_cap), deadline - t0)))
                u = r.usage
                spent = (u.prompt_tokens + u.completion_tokens) if u else guess
                if not r.choices or r.choices[0].message is None:
                    raise EmptyReply("response without choices")
            except openai.APIStatusError as e:
                code = e.status_code
                spent = 0 if code in (400, 401, 403, 404) else guess        # 429, 5xx: gateway không nói có trừ quota không
                head = {k: v for k, v in e.response.headers.items() if "retry" in k.lower() or "ratelimit" in k.lower()}
                self.on_call(row | {"status": code, "error": str(e)[:300], "sec": round(time.monotonic() - t0, 2),
                                    "unverified_tokens": spent, **({"headers": head} if head else {})})
                if code == 429:
                    self._fail(e)
                    rejected += 1
                    after = head.get("retry-after") or head.get("Retry-After") or ""
                    lim.rejected(float(after) if after.replace(".", "", 1).isdigit() else None)
                    if rejected >= (attempts or self.MAX_429):
                        raise
                elif code == 400 and any(k in str(e).lower() for k in ("context", "too long", "maximum", "length", "ngữ cảnh")):
                    raise ContextOverflow(str(e)[:300]) from e
                elif code >= 500:
                    self._fail(e)
                    other += 1
                    lim.failed()
                    if other >= (attempts or (2 if code == 500 else self.MAX_OTHER)):      # 500 có thể do tham số: để nơi gọi sửa request
                        raise
                    await self._backoff(other, deadline)
                else:
                    raise
            except EmptyReply as e:
                self.on_call(row | {"status": None, "error": f"EmptyReply: {e}", "sec": round(time.monotonic() - t0, 2), "unverified_tokens": spent})
                other += 1
                lim.failed()
                if other >= (attempts or self.MAX_OTHER):
                    raise
            except openai.APIConnectionError as e:                           # gồm cả APITimeoutError
                spent = guess
                self.on_call(row | {"status": None, "error": f"{type(e).__name__}: {e}"[:300], "sec": round(time.monotonic() - t0, 2),
                                    "unverified_tokens": spent})
                err = e if type(e) is openai.APIConnectionError else openai.APIConnectionError(message=f"{type(e).__name__}: {e}", request=e.request)
                self._fail(err)
                other += 1
                lim.failed()
                slow = isinstance(e, openai.APITimeoutError)
                if other >= (timeout_tries if slow and timeout_tries else attempts or self.MAX_OTHER):
                    raise err from e
                if slow:
                    body["temperature"] = min(1.0, body["temperature"] + 0.3)
                await self._backoff(other, deadline)
            else:
                self.pending = None
                lim.ok()
                self.on_call(row | {"status": 200, "id": r.id, "sec": round(time.monotonic() - t0, 2), "finish": r.choices[0].finish_reason,
                                    "prompt": u.prompt_tokens if u else None, "completion": u.completion_tokens if u else None,
                                    "unverified_tokens": 0 if u else guess})
                return r
            finally:
                bud.settle(hold, spent)

    @staticmethod
    async def _backoff(n: int, deadline: float) -> None:
        await asyncio.sleep(max(0.0, min(random.uniform(1, 3) * 2 ** (n - 1), deadline - time.monotonic() - 6)))
