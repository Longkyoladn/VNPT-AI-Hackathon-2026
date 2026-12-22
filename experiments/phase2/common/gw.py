"""Client gateway VNPT cho thí nghiệm Phase 2.

- Trước mỗi lần gửi, ước lượng trên của đầu vào + max_tokens phải còn chỗ trong ngân sách. Hết chỗ thì từ chối gửi.
- Sổ tách usage đã xác nhận, phần ước lượng chưa chắc và số request bị từ chối (hàm stats). Chặn ngân sách dùng tổng hai loại đầu.
- Mỗi lúc một request, có khoảng nghỉ; 429 và lỗi máy chủ thì chờ có nhiễu, ưu tiên Retry-After; 3 lỗi liên tiếp thì ngắt.
- Không có retry ngầm: mỗi lần thử là một dòng trong sổ.
- Key đọc từ file cục bộ, không bao giờ in hay ghi ra kết quả.
"""
import asyncio, base64, json, math, pathlib, random, re, struct, sys, time

import httpx

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common.limiter import Breaker, CircuitOpen, Pacer, backoff, parse_retry_after

ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT = ROOT / "experiments" / "phase2" / "results"
LEDGER = OUT / "usage_ledger.jsonl"
BASE = "https://api.genai.vnpt.vn/llm/v1"
MODELS = {k: f"vnptai-hackathon-2026/v-{k}" for k in ("flash", "swift", "pro")}
CAPS = {"X1": 200_000, "X6": 450_000, "X5": 1_500_000, "RESERVE": 50_000}
TOTAL_CAP = 2_200_000
COOLDOWN = 120  # giây; vừa bị ngắt mạch thì tiến trình mới cũng chưa được gửi


class BudgetExceeded(RuntimeError):
    pass


def _key():
    d = json.loads((ROOT / "api-keys.json").read_text(encoding="utf-8-sig"))
    return d["llmVirtualKey"].strip()


def redact(s):
    s = str(s)
    try:
        return s.replace(_key(), "<KEY>")
    except FileNotFoundError:
        return s


def ledger_rows(path=None):
    path = path or LEDGER
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def _committed(rows, exp=None):
    """Số dùng để chặn ngân sách: đã xác nhận cộng phần chưa chắc."""
    return sum(r["charged"] for r in rows if exp is None or r["exp"] == exp)


def spent(exp=None):
    return _committed(ledger_rows(), exp)


def stats(exp=None, rows=None):
    """Tách ba loại, không trộn ước lượng vào usage thật."""
    R = [r for r in (ledger_rows() if rows is None else rows) if exp is None or r["exp"] == exp]
    return {"confirmed_usage": sum(r["charged"] for r in R if r["src"] == "usage"),
            "estimated_uncertain_usage": sum(r["charged"] for r in R if r["src"] != "usage"),
            "rejected_requests": sum(r["status"] == 429 for r in R),
            "requests": len(R), "successful_requests": sum(r["status"] == 200 for r in R)}


def _img_tokens(url):
    try:
        raw = base64.b64decode(url.split(",", 1)[1][:64])
        w, h = struct.unpack(">II", raw[16:24])
        return math.ceil(w * h / 1024) + 16
    except Exception:
        return 4000


def estimate_input(body):
    """Ước lượng trên: 1 token cho 2 ký tự chữ, cộng token ảnh theo kích thước PNG."""
    chars, img = 0, 0
    for m in body["messages"]:
        c = m.get("content")
        if isinstance(c, list):
            for p in c:
                if p["type"] == "text":
                    chars += len(p["text"])
                else:
                    img += _img_tokens(p["image_url"]["url"])
        elif c:
            chars += len(c)
        chars += len(json.dumps(m.get("tool_calls") or "", ensure_ascii=False))
    chars += len(json.dumps(body.get("tools") or "", ensure_ascii=False))
    chars += len(json.dumps(body.get("response_format") or "", ensure_ascii=False))
    return chars // 2 + img + 140  # gateway tự chèn khoảng 95-120 token vào mọi lời gọi


def img_part(png_bytes):
    return {"type": "image_url", "image_url": {"url": "data:image/png;base64," + base64.b64encode(png_bytes).decode()}}


def think_args(model, level):
    """level: off | on (flash, swift) | low | medium | xhigh (pro)."""
    if level in (None, "off"):
        return {} if model == "pro" else {"chat_template_kwargs": {"enable_thinking": False}}
    if model == "pro":
        return {"reasoning_effort": level if level != "on" else "medium"}
    return {"chat_template_kwargs": {"enable_thinking": True}}


class Gateway:
    """Gửi tuần tự từng request. transport, key, out_dir, clock, sleep chỉ thay khi thử bằng mock."""

    def __init__(self, exp, raw_name=None, *, transport=None, key=None, out_dir=None, clock=time.time, sleep=asyncio.sleep, pacer=None, breaker=None, rng=random):
        self.exp, self.clock, self.sleep, self.rng = exp, clock, sleep, rng
        out = pathlib.Path(out_dir) if out_dir else OUT
        out.mkdir(parents=True, exist_ok=True)
        self.ledger, self.raw = out / LEDGER.name, out / (raw_name or f"{exp}_raw.jsonl")
        rows = ledger_rows(self.ledger)
        tail = 0
        for r in reversed(rows):
            if r["status"] == 200 or r["ts"] < clock() - COOLDOWN:
                break
            tail += 1
        self.breaker = breaker or Breaker()
        if tail >= self.breaker.limit:
            raise CircuitOpen(f"{tail} loi lien tiep trong {COOLDOWN} giay qua, chua chay lai")
        self.pacer = pacer or Pacer(last=max((r["ts"] for r in rows), default=None))
        self.one = asyncio.Lock()  # chỉ một request trên đường
        self._spent_exp, self._spent_all = _committed(rows, exp), _committed(rows)
        self.http = httpx.AsyncClient(transport=transport, timeout=httpx.Timeout(150, connect=15), headers={"Authorization": f"Bearer {key or _key()}"})

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        await self.http.aclose()

    def _check_budget(self, n):
        if self._spent_exp + n > CAPS[self.exp] or self._spent_all + n > TOTAL_CAP:
            raise BudgetExceeded(f"{self.exp}: da tinh {self._spent_exp}, can {n}, tran {CAPS[self.exp]}")

    def _settle(self, row):
        self._spent_exp += row["charged"]
        self._spent_all += row["charged"]
        with self.ledger.open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    async def call(self, tag, model, messages, *, max_tokens=1024, think="off", temperature=0.0, attempts=3, timeout=150, meta=None, **kw):
        body = {"model": MODELS[model], "messages": messages, "max_tokens": max_tokens, "temperature": temperature,
                "stream": False, **think_args(model, think), **kw}
        inp = estimate_input(body)
        need = inp + max_tokens
        async with self.one:
            for k in range(1, attempts + 1):
                self.breaker.check()
                self._check_budget(need)
                await self.sleep(self.pacer.wait_for(self.clock()))
                t0 = self.clock()
                self.pacer.sent(t0)
                row = {"ts": round(t0, 2), "exp": self.exp, "tag": tag, "model": model, "think": think, "attempt": k}
                data, status, err, hd, after = None, None, "bi ngat giua chung", {}, None
                try:
                    r = await self.http.post(f"{BASE}/chat/completions", json=body, timeout=timeout)
                    status, err = r.status_code, None
                    hd = {h: redact(v)[:120] for h, v in r.headers.items() if re.search(r"limit|quota|retry|usage|cost|budget|remaining|reset", h, re.I)}
                    after = parse_retry_after(r.headers.get("retry-after"), self.clock())
                    try:
                        data = r.json()
                    except Exception:
                        err = redact(r.text[:400])
                    if status != 200:
                        err = redact(json.dumps(data, ensure_ascii=False)[:600] if data else err)
                except httpx.HTTPError as e:
                    err = f"{type(e).__name__}: {redact(e)[:200]}"
                finally:  # kể cả khi bị hủy giữa chừng vẫn phải có một dòng trong sổ
                    sec = round(self.clock() - t0, 2)
                    u = (data or {}).get("usage") if status == 200 else None
                    if u and u.get("total_tokens") is not None:
                        charged, src = u["total_tokens"], "usage"
                    elif status is not None and 400 <= status < 500:
                        charged, src = inp, "uoc_luong_4xx"
                    else:
                        charged, src = need, "uoc_luong_xau_nhat"
                    row |= {"status": status, "sec": sec, "charged": charged, "src": src, "usage": u, "err": err}
                    self._settle(row)
                ch = (data.get("choices") or [{}])[0] if status == 200 and data else {}
                msg = ch.get("message") or {}
                last = {"tag": tag, "exp": self.exp, "model": model, "think": think, "temperature": temperature, "attempt": k, "status": status,
                        "sec": sec, "err": err, "usage": u, "finish": ch.get("finish_reason"), "content": msg.get("content"),
                        "reasoning": msg.get("reasoning_content") or msg.get("reasoning"), "tool_calls": msg.get("tool_calls"), "headers": hd, "meta": meta or {}}
                with self.raw.open("a", encoding="utf-8", newline="\n") as f:
                    f.write(json.dumps(last, ensure_ascii=False) + "\n")
                if status == 200:
                    self.pacer.ok()
                    self.breaker.ok()
                    return last
                if status is not None and status not in (429, 500, 502, 503, 504):
                    return last  # lỗi do yêu cầu: gửi lại cũng vậy
                self.breaker.fail()
                if status == 429:
                    self.pacer.rejected()
                if k == attempts or (status == 500 and k == 2):  # 500 có thể do tham số sai, chỉ thử lại một lần
                    return last
                self.breaker.check()
                await self.sleep(backoff(k, after, rng=self.rng))


def parse_json(s):
    """Lấy khối JSON đầu tiên trong văn bản; trả (giá trị, có phải JSON thuần hay không)."""
    if s is None:
        return None, False
    t = s.strip()
    try:
        return json.loads(t), True
    except Exception:
        pass
    m = re.search(r"```(?:json)?\s*(.*?)```", t, re.S)
    for c in ([m[1]] if m else []) + [t[i:] for i in [min([x for x in (t.find("{"), t.find("[")) if x >= 0], default=-1)] if i >= 0]:
        try:
            return json.JSONDecoder().raw_decode(c.strip())[0], False
        except Exception:
            continue
    return None, False


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c, h = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)
