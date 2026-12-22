"""Chạy X1. Ảnh thật đọc từ thư mục ngoài repo, truyền qua tham số 1."""
import asyncio, json, pathlib, sys, time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")
import data as D
from common.gw import OUT, BudgetExceeded, Gateway, img_part, spent

REAL = pathlib.Path(sys.argv[1])
M = ("flash", "swift", "pro")
U = lambda t: [{"role": "user", "content": t}]
IM = lambda t, *b: [{"role": "user", "content": [*[img_part(x) for x in b], {"type": "text", "text": t}]}]


def jobs():
    for m in M:
        for rep in (1, 2):
            for i, q, _ in D.IF:
                yield i, m, U(q), dict(max_tokens=200, meta={"rep": rep})
            for i, q, _ in D.suy_luan():
                yield i, m, U(q), dict(max_tokens=900, meta={"rep": rep})
            for i, q, _ in D.FC:
                yield i, m, U(q), dict(max_tokens=400, tools=D.TOOLS, tool_choice="auto", meta={"rep": rep})
            for i, h, _ in D.RC:
                yield i, m, h, dict(max_tokens=400, tools=D.TOOLS, tool_choice="auto", meta={"rep": rep})
        for i, q, _ in D.suy_luan():
            yield i, m, U(q), dict(max_tokens=6000, think="on", meta={"rep": 1})
        for i, q, *_ in D.PY + D.BASH:
            yield i, m, U(q), dict(max_tokens=900)
        for i, q, sch, _ in D.SO:
            yield i, m, U(q), dict(max_tokens=600, response_format={"type": "json_schema", "json_schema": {"name": i, "schema": sch, "strict": True}})
        yield "ev", m, U(D.EV_Q), dict(max_tokens=1200)
        for i, g, q in D.SYN:
            yield i, m, IM(q, D.png(g()[0])), dict(max_tokens=2200)
        for i, q, _ in D.REAL:
            yield "real_" + i, m, IM(q, (REAL / f"{i}.png").read_bytes()), dict(max_tokens=500)
        for n in (1, 4, 8, 16):
            yield f"nhieu{n}", m, IM(D.Q_NHIEU.format(n=n), *[D.png(D.trang_ma(100 * n + k)[0]) for k in range(n)]), dict(max_tokens=80 + 45 * n)


async def main():
    skipped = []
    async with Gateway("X1", concurrency=6) as g:
        async def one(tag, m, msgs, kw):
            try:
                await g.call(tag, m, msgs, **kw)
            except BudgetExceeded as e:
                skipped.append((tag, m, str(e)))
        await asyncio.gather(*[one(*j) for j in jobs()])
        # prompt hệ thống ngầm: so token khi có và không có system riêng
        for m in M:
            await g.call("sys0", m, U("Bạn là ai? Trả lời dưới 15 từ."), max_tokens=60)
            await g.call("sys1", m, [{"role": "system", "content": "Bạn là tác tử tự động."}] + U("Bạn là ai? Trả lời dưới 15 từ."), max_tokens=60)
        # cache: cùng tiền tố dài, chạy tuần tự
        dai = (D.QC1 + "\n" + D.QC2 + "\n" + D.DOC + "\n") * 3
        for k in range(3):
            await g.call("cache", "flash", U(dai + "Có bao nhiêu Điều trong quy định gia hạn mượn sách? Chỉ ghi số."), max_tokens=10, meta={"lan": k})
    for c in (4, 8, 16):
        async with Gateway("X1", concurrency=c) as g:
            t = time.time()
            r = await asyncio.gather(*[g.call(f"song_song{c}", "flash", U(f"Đếm từ 1 đến 20, cách nhau bằng dấu phẩy. Lượt {k}."), max_tokens=80, attempts=1) for k in range(c)])
            print("song song", c, "->", round(time.time() - t, 2), "s", "| ma loi", sorted({x["status"] for x in r}), "| cham nhat", max(x["sec"] for x in r))
    print("bo qua vi ngan sach:", skipped or "khong")
    print("da dung X1:", spent("X1"))


asyncio.run(main())
