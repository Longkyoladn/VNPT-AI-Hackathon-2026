"""Thay chính xác các đoạn trong một tệp: edit.py <json {path, edits: [{old, new}]}>. Không khớp đúng một lần thì không ghi gì và chỉ ra đoạn gần giống."""
import difflib, json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
p = d["path"]
s = open(p, encoding="utf-8").read()
for i, e in enumerate(d["edits"], 1):
    n = s.count(e["old"])
    if n != 1 and not e.get("all"):
        print(f"edit {i} NOT applied, nothing saved: old text found {n} times in {p}")
        if not n:
            L, first = s.split("\n"), next((x for x in e["old"].split("\n") if x.strip()), "")
            near = difflib.get_close_matches(first, L, 1, 0.4)
            k = L.index(near[0]) if near else 0
            print("closest place:\n" + "\n".join(f"{j + 1:4d} {L[j]}" for j in range(max(0, k - 3), min(len(L), k + 8))))
        sys.exit(1)
    s = s.replace(e["old"], e["new"])
open(p, "w", encoding="utf-8").write(s)
print(f"{len(d['edits'])} edit(s) saved in {p}")
if p.endswith(".py"):
    try:
        compile(s, p, "exec")
    except SyntaxError as ex:
        L = s.split("\n")
        print(f"but the file has a syntax error at line {ex.lineno}: {ex.msg}\n" + "\n".join(f"{j + 1:4d} {L[j]}" for j in range(max(0, ex.lineno - 5), min(len(L), ex.lineno + 3))))
        sys.exit(1)
