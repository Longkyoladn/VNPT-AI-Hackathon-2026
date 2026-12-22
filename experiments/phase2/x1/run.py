"""Chạy X1. Ảnh thật đọc từ thư mục ngoài repo, truyền qua tham số 1."""
import asyncio, json, pathlib, sys, time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")
import data as D
from common.gw import OUT, BudgetExceeded, CircuitOpen, Gateway, img_part, stats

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


def da_co():
    """Các lời gọi đã có kết quả 200, để chạy tiếp mà không gửi lại."""
    f = OUT / "X1_raw.jsonl"
    R = [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines()] if f.exists() else []
    return {(r["tag"], r["model"], r["think"], json.dumps(r["meta"], sort_keys=True)) for r in R if r["status"] == 200}


async def main():
    skipped, xong = [], da_co()
    async with Gateway("X1") as g:
        async def one(tag, m, msgs, kw):
            try:
                await g.call(tag, m, msgs, **kw)
            except BudgetExceeded as e:
                skipped.append((tag, m, str(e)))
        con = [j for j in jobs() if (j[0], j[1], j[3].get("think", "off"), json.dumps(j[3].get("meta", {}), sort_keys=True)) not in xong]
        if "--chi" in sys.argv:  # chỉ chạy một mục, dùng khi thử nhịp
            con = [j for j in con if j[0] == sys.argv[sys.argv.index("--chi") + 1]]
        print("con lai:", len(con), "loi goi")
        if "--dem" in sys.argv:
            return
        for k, j in enumerate(con):
            try:
                await one(*j)
            except CircuitOpen as e:
                print("NGAT MACH:", e, "| chua chay:", len(con) - k)
                break
            if skipped:  # hết ngân sách: dừng hẳn, không chọn mục nhỏ hơn để chạy lấn
                break
    print("bo qua vi ngan sach:", skipped or "khong")
    print("X1:", stats("X1"))


asyncio.run(main())
