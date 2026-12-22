"""X1.0: kết nối, trường usage, mức suy luận. Chạy trước mọi thứ khác, tốn dưới 5.000 token."""
import asyncio, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.stdout.reconfigure(encoding="utf-8")
from common.gw import BASE, Gateway, redact, spent


async def main():
    async with Gateway("X1", concurrency=3) as g:
        r = await g.http.get(f"{BASE}/models")
        print("GET /models", r.status_code, redact(r.text)[:500])
        q = [{"role": "user", "content": "Trả lời đúng một số: 17 + 25 bằng bao nhiêu?"}]
        jobs = [g.call("smoke", m, q, max_tokens=64 if t == "off" else 1024, think=t, attempts=1)
                for m, t in (("flash", "off"), ("swift", "off"), ("pro", "off"), ("flash", "on"), ("swift", "on"), ("pro", "low"))]
        for x in await asyncio.gather(*jobs):
            print(x["model"], x["think"], x["status"], x["sec"], "s |", repr(x["content"])[:60], "| suy luan", len(x["reasoning"] or ""), "ky tu |", x["finish"], x["usage"], x["err"] or "")
    print("da dung X1:", spent("X1"))


asyncio.run(main())
