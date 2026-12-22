"""In một tệp đầu ra của lệnh, cắt giữa khi quá dài; nếu Python báo lỗi trong script nháp thì in thêm mã quanh dòng lỗi."""
import os, re, sys
p, cap = sys.argv[1], int(sys.argv[2])
s = open(p, "rb").read().decode("utf-8", "replace").replace("\r\n", "\n")
if len(s) <= cap:
    sys.stdout.write(s)
else:
    a, b = int(cap * 0.62), int(cap * 0.33)
    sys.stdout.write(s[:a] + f"\n...[{len(s) - a - b} chars cut; full output in {p}]...\n" + s[-b:])
hit = [m for m in re.finditer(r'File "([^"]+\.py)", line (\d+)', s[-4000:]) if m[1].startswith(("/tmp/w/", "/app/")) or not m[1].startswith("/")]
if hit and re.search(r"^\w*(Error|Exception|Interrupt|Exit)\b", s[-3000:], re.M):
    f, n = hit[-1][1], int(hit[-1][2])
    f = next((x for x in (f, "/tmp/w/" + f, "/app/" + f) if os.path.isfile(x)), None)
    if f:
        L = open(f, encoding="utf-8", errors="replace").read().split("\n")
        print(f"\n[{f} around line {n}]\n" + "\n".join(f"{i + 1:4d}{'>' if i + 1 == n else ' '}{L[i][:220]}" for i in range(max(0, n - 7), min(len(L), n + 5))))
