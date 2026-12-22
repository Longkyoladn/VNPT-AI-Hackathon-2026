"""Chạy mã do model sinh, có kiểm tra tĩnh trước.

Python: chỉ cho import một danh sách thư viện thuần tính toán; cấm open, exec, eval, thuộc tính __dunder__.
Bash: chỉ cho một danh sách lệnh lọc văn bản, chạy trong thư mục tạm.
Đây là hàng rào cho mã do model của BTC sinh trong thí nghiệm, không phải sandbox chống tấn công.
"""
import ast, json, os, pathlib, re, shutil, subprocess, sys, tempfile

OK_IMPORT = {"json", "csv", "re", "math", "datetime", "collections", "itertools", "decimal", "functools", "operator",
             "typing", "calendar", "unicodedata", "string", "statistics", "dataclasses", "enum", "fractions", "io", "copy", "bisect"}
BAD_NAME = {"open", "exec", "eval", "compile", "__import__", "input", "globals", "locals", "vars", "breakpoint", "getattr", "setattr", "delattr"}
OK_CMD = {"awk", "sed", "grep", "sort", "uniq", "cut", "head", "tail", "wc", "cat", "echo", "printf", "tr", "paste", "join", "column", "true"}


def extract_code(text, lang="python"):
    if not text:
        return ""
    b = re.findall(r"```(?:%s|py|sh|bash)?[ \t]*\n(.*?)```" % lang, text, re.S)
    return (max(b, key=len) if b else text).strip()


def check_python(code):
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return f"SyntaxError: {e.msg} (dong {e.lineno})"
    for n in ast.walk(tree):
        mods = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module or ""] if isinstance(n, ast.ImportFrom) else []
        for m in mods:
            if m.split(".")[0] not in OK_IMPORT:
                return f"CAM import {m}"
        if isinstance(n, ast.Name) and n.id in BAD_NAME:
            return f"CAM ten {n.id}"
        if isinstance(n, ast.Attribute) and n.attr.startswith("__"):
            return f"CAM thuoc tinh {n.attr}"
    return None


HARNESS = """
import json as _j, sys as _s
_s.stdout.reconfigure(encoding="utf-8"); _s.stdin.reconfigure(encoding="utf-8")
_d = _j.loads(_s.stdin.read()); _o = []
for _a in _d["calls"]:
    try: _o.append({"ok": True, "v": globals()[_d["fn"]](*_a)})
    except Exception as _e: _o.append({"ok": False, "e": type(_e).__name__ + ": " + str(_e)[:200]})
print("\\n@@KQ@@" + _j.dumps(_o, ensure_ascii=False, default=str))
"""


def run_python(code, fn, calls, timeout=10):
    """Gọi fn(*args) cho từng bộ tham số. Trả (danh sách kết quả, lỗi chung)."""
    bad = check_python(code)
    if bad:
        return None, bad
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "gen.py"
        p.write_text(code + "\n" + HARNESS, encoding="utf-8")
        try:
            r = subprocess.run([sys.executable, "-I", str(p)], input=json.dumps({"fn": fn, "calls": calls}, ensure_ascii=False).encode(),
                               capture_output=True, timeout=timeout, cwd=d, env={"SYSTEMROOT": os.environ.get("SYSTEMROOT", "")})
        except subprocess.TimeoutExpired:
            return None, "TIMEOUT"
    out = r.stdout.decode("utf-8", "replace")
    if "@@KQ@@" not in out:
        return None, "LOI CHAY: " + r.stderr.decode("utf-8", "replace").strip()[-400:]
    return json.loads(out.rsplit("@@KQ@@", 1)[1]), None


def run_bash(code, files, timeout=10):
    body = re.sub(r"'[^']*'|\"[^\"]*\"", " S ", code)
    if re.search(r"system\s*\(|getline|`|\$\(|/dev/|\.\./|(^|[\s>])/", body) or re.search(r"system\s*\(|getline", code):
        return None, "CAM cu phap"
    for seg in re.split(r"[|;\n]|&&|\|\|", body):
        w = seg.strip().split()
        while w and re.match(r"^\w+=", w[0]):
            w.pop(0)
        if w and not w[0].startswith("#") and w[0] not in OK_CMD:
            return None, f"CAM lenh {w[0]}"
    bash = r"C:\Program Files\Git\bin\bash.exe" if os.name == "nt" else shutil.which("bash")
    with tempfile.TemporaryDirectory() as d:
        for k, v in files.items():
            (pathlib.Path(d) / k).write_text(v, encoding="utf-8", newline="\n")
        try:
            r = subprocess.run([bash, "--noprofile", "--norc", "-c", code], capture_output=True, timeout=timeout, cwd=d)
        except subprocess.TimeoutExpired:
            return None, "TIMEOUT"
    return r.stdout.decode("utf-8", "replace"), (r.stderr.decode("utf-8", "replace")[-300:] or None)
