"""In trạng thái cuối của một lượt để người đọc tự kiểm: tệp đầu ra và các thay đổi dữ liệu mà Harbor thu được.

python harness/tools/state.py <thu muc luot> [...]
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "bengbeng" / "box" / "openpyxl.pyz"))


def show(p):
    if p.suffix == ".xlsx":
        import openpyxl
        wb = openpyxl.load_workbook(p)
        for ws in wb:
            print(f"  [{ws.title}] {ws.dimensions}")
            for r in list(ws.iter_rows(values_only=True))[:45]:
                print("   ", " | ".join("" if v is None else str(v) for v in r))
    elif p.suffix in (".json", ".csv", ".txt", ".md", ".yaml", ".yml", ".conf", ".ini"):
        print("  " + p.read_text(encoding="utf-8", errors="replace")[:3500].replace("\n", "\n  "))


for t in sys.argv[1:]:
    t = pathlib.Path(t)
    print("=" * 20, t.name)
    a = t / "artifacts"
    fs = sorted(p for p in (a / "app").rglob("*") if p.is_file()) if (a / "app").exists() else []
    for i, p in enumerate(fs[:60]):
        print("--", p.relative_to(a).as_posix(), p.stat().st_size)
        if i < 6:
            show(p)
    for d in a.rglob("db_diff.jsonl"):
        for l in d.read_text(encoding="utf-8").splitlines():
            r = json.loads(l)
            if "table" not in r:
                print("  DB", l[:600])
                continue
            new, old = r.get("row") or {}, r.get("old") or {}
            ch = {k: (f"{old.get(k)!r} -> {v!r}" if r["op"] == "update" else v) for k, v in new.items() if r["op"] != "update" or old.get(k) != v}
            key = {k: v for k, v in (new or old).items() if k in ("id", "ma", "code", "sku", "order_id", "so_phieu")}
            print("  DB", r["table"], r["op"], key if r["op"] == "update" else "", json.dumps(ch or old, ensure_ascii=False)[:700])
