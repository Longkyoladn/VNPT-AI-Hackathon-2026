"""Sổ token bền: python tools/ledger.py <tệp sổ> show | reserve <số token> <ghi chú> | settle <mã phiếu> <thư mục job> [tệp log]

`reserve`/`settle` dùng cho lượt chạy bằng bản harness cũ chưa biết ghi sổ: giữ trọn trần của job trước khi chạy, quyết toán bằng usage.jsonl sau khi xong.
"""
import json, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
sys.stdout.reconfigure(encoding="utf-8")


def spent(job):
    sure = unsure = 0
    for f in pathlib.Path(job).glob("*/agent/usage.jsonl"):
        for line in f.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            sure += (r.get("prompt") or 0) + (r.get("completion") or 0)
            unsure += r.get("unverified_tokens") or 0
    return sure, unsure


if __name__ == "__main__":
    from bengbeng.llm import Ledger
    led = Ledger(sys.argv[1], 0)
    what = sys.argv[2]
    if what == "reserve":
        print(led.hold(int(sys.argv[3]), sys.argv[4])[0])
    elif what == "settle":
        sure, unsure = spent(sys.argv[4])
        if len(sys.argv) > 5:                                                # lượt bị Harbor xóa để chạy lại không còn usage.jsonl: lấy tổng của tiến trình trong log, phần chênh tính vào chưa rõ
            total = [int(x) for x in re.findall(r"tokens of this process so far: (\d+)", pathlib.Path(sys.argv[5]).read_text(encoding="utf-8", errors="replace"))]
            unsure += max(0, max(total, default=0) - sure - unsure)
        led.settle((int(sys.argv[3]), 0), sure, unsure)
    c, u, h = led.totals()
    if what != "reserve":
        print(f"xác nhận {c:,} | chưa rõ {u:,} | đang giữ {h:,} | tổng {c + u + h:,}")
        if len(sys.argv) > 3 and what == "show":
            with led._db() as db:
                for r in db.execute("SELECT substr(note, 1, instr(note || ':', ':') - 1) k, COUNT(*), SUM(confirmed), SUM(unsure), SUM(held) FROM calls GROUP BY k ORDER BY MIN(id)"):
                    print("  ", *r)
