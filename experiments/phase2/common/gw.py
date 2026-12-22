"""Client gateway VNPT cho thí nghiệm Phase 2.

- Mỗi lời gọi phải GIỮ CHỖ token trước (ước lượng trên của đầu vào + max_tokens). Hết chỗ thì từ chối gửi.
- Sau lời gọi, ghi usage thật vào sổ. Lời gọi lỗi hoặc hết giờ không có usage thì tính theo mức giữ chỗ xấu nhất.
- Không có retry ngầm: mỗi lần thử là một dòng trong sổ.
- Key đọc từ file cục bộ, không bao giờ in hay ghi ra kết quả.
"""
import asyncio, base64, json, math, pathlib, re, struct, time

import httpx

ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT = ROOT / "experiments" / "phase2" / "results"
LEDGER = OUT / "usage_ledger.jsonl"
BASE = "https://api.genai.vnpt.vn/llm/v1"
MODELS = {k: f"vnptai-hackathon-2026/v-{k}" for k in ("flash", "swift", "pro")}
CAPS = {"X1": 200_000, "X6": 450_000, "X5": 1_500_000, "RESERVE": 50_000}
TOTAL_CAP = 2_200_000


class BudgetExceeded(RuntimeError):
    pass


def _key():
    d = json.loads((ROOT / "api-keys.json").read_text(encoding="utf-8-sig"))
    return d["llmVirtualKey"].strip()


def redact(s):
    return str(s).replace(_key(), "<KEY>")


def ledger_rows():
    if not LEDGER.exists():
        return []
    return [json.loads(x) for x in LEDGER.read_text(encoding="utf-8").splitlines() if x.strip()]


def spent(exp=None):
    return sum(r["charged"] for r in ledger_rows() if exp is None or r["exp"] == exp)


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
    return chars // 2 + img + 60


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
    def __init__(self, exp, concurrency=4, raw_name=None):
        self.exp, self.sem = exp, asyncio.Semaphore(concurrency)
        self.inflight = 0
        self.lock = asyncio.Lock()
        OUT.mkdir(parents=True, exist_ok=True)
        self.raw = OUT / (raw_name or f"{exp}_raw.jsonl")
        self._spent_exp, self._spent_all = spent(exp), spent()
        self.http = httpx.AsyncClient(timeout=httpx.Timeout(150, connect=15), headers={"Authorization": f"Bearer {_key()}"})

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        await self.http.aclose()

    async def _reserve(self, n):
        async with self.lock:
            if self._spent_exp + self.inflight + n > CAPS[self.exp] or self._spent_all + self.inflight + n > TOTAL_CAP:
                raise BudgetExceeded(f"{self.exp}: da dung {self._spent_exp}, dang bay {self.inflight}, can {n}, tran {CAPS[self.exp]}")
            self.inflight += n

    async def _settle(self, reserved, row):
        async with self.lock:
            self.inflight -= reserved
            self._spent_exp += row["charged"]
            self._spent_all += row["charged"]
            with LEDGER.open("a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")

    async def call(self, tag, model, messages, *, max_tokens=1024, think="off", temperature=0.0, attempts=2, timeout=150, meta=None, **kw):
        body = {"model": MODELS[model], "messages": messages, "max_tokens": max_tokens, "temperature": temperature,
                "stream": False, **think_args(model, think), **kw}
        need = estimate_input(body) + max_tokens
        last = None
        for k in range(1, attempts + 1):
            async with self.sem:
                await self._reserve(need)
                t0 = time.time()
                row = {"ts": round(t0, 2), "exp": self.exp, "tag": tag, "model": model, "think": think, "attempt": k}
                data, status, err = None, None, None
                try:
                    r = await self.http.post(f"{BASE}/chat/completions", json=body, timeout=timeout)
                    status = r.status_code
                    try:
                        data = r.json()
                    except Exception:
                        err = redact(r.text[:400])
                    if status != 200:
                        err = redact(json.dumps(data, ensure_ascii=False)[:600] if data else err)
                except Exception as e:
                    err = f"{type(e).__name__}: {redact(e)[:200]}"
                sec = round(time.time() - t0, 2)
                u = (data or {}).get("usage") if status == 200 else None
                if u and u.get("total_tokens") is not None:
                    charged, src = u["total_tokens"], "usage"
                elif status is not None and 400 <= status < 500:
                    charged, src = estimate_input(body), "uoc_luong_4xx"
                else:
                    charged, src = need, "uoc_luong_xau_nhat"
                row |= {"status": status, "sec": sec, "charged": charged, "src": src, "usage": u, "err": err}
                await self._settle(need, row)
            ch = (data.get("choices") or [{}])[0] if status == 200 and data else {}
            msg = ch.get("message") or {}
            last = {"tag": tag, "exp": self.exp, "model": model, "think": think, "temperature": temperature, "attempt": k, "status": status,
                    "sec": sec, "err": err, "usage": u, "finish": ch.get("finish_reason"), "content": msg.get("content"),
                    "reasoning": msg.get("reasoning_content") or msg.get("reasoning"), "tool_calls": msg.get("tool_calls"), "meta": meta or {}}
            with self.raw.open("a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(last, ensure_ascii=False) + "\n")
            if status == 200:
                return last
            if status is not None and status not in (429, 500, 502, 503, 504):
                return last
            await asyncio.sleep(2 * k)
        return last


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
