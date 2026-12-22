"""Chấm X1 từ file thô, không gọi API. Mỗi mục trả (số trường đúng, tổng số trường)."""
import collections, json, pathlib, sys

import jsonschema

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")
import data as D
from common.gw import OUT, parse_json, wilson
from common.sandbox import extract_code, run_bash, run_python

rows = [json.loads(l) for l in (OUT / "X1_raw.jsonl").read_text(encoding="utf-8").splitlines()]
rows = [r for r in rows if r["tag"] != "smoke"]
seen = {}
for r in sorted(rows, key=lambda r: r["status"] == 200):  # ưu tiên lần thành công
    seen[(r["tag"], r["model"], r["think"], json.dumps(r["meta"], sort_keys=True), r["tag"].startswith("song") and id(r))] = r
rows = list(seen.values())
hong = [r for r in rows if r["status"] != 200]
rows = [r for r in rows if r["status"] == 200]
print("loi goi khong co ket qua (loi gateway, khong cham):", len(hong))
SL = {i: k for i, _, k in D.suy_luan()}
norm = lambda v: " ".join(str(v).split()).casefold() if v is not None else None
err = collections.defaultdict(list)


def calls(r):
    o = []
    for t in r["tool_calls"] or []:
        try:
            o.append((t["function"]["name"], json.loads(t["function"]["arguments"])))
        except Exception:
            o.append((t["function"]["name"], "JSON HONG"))
    return o


def score(r):
    t, c = r["tag"], r["content"]
    who = f"{r['model']}/{r['think']}"
    def cmp(pairs):
        for name, got, want in pairs:
            if got != want:
                err[t].append(f"{who} {name}: doc {got!r}, dung {want!r}")
        return sum(g == w for _, g, w in pairs), len(pairs)
    if t.startswith("if"):
        ok = next(f for i, _, f in D.IF if i == t)(c or "")
        if not ok: err[t].append(f"{who}: {c!r}"[:160])
        return "Làm theo hướng dẫn", int(ok), 1
    if t in SL:
        o, _ = parse_json(c)
        o = o if isinstance(o, dict) else {}
        return "Quy chế, ngoại lệ" + (" (bật suy luận)" if r["think"] == "on" else ""), *cmp([(k, o.get(k) if not isinstance(v, int) else (int(o[k]) if str(o.get(k, "")).lstrip("-").replace(".0", "").isdigit() or isinstance(o.get(k), (int, float)) else o.get(k)), v) for k, v in SL[t].items()])
    if t.startswith("py"):
        _, _, fn, args, want = next(x for x in D.PY if x[0] == t)
        got, e = run_python(extract_code(c), fn, args)
        if e: err[t].append(f"{who}: {e}")
        return "Viết Python (phép thử)", *cmp([(str(a)[:60], (g["v"] if g["ok"] else g["e"]), w) for a, g, w in zip(args, got or [{"ok": 0, "e": e}] * len(want), want)])
    if t.startswith("sh"):
        _, _, files, want = next(x for x in D.BASH if x[0] == t)
        got, e = run_bash(extract_code(c, "bash"), files)
        ok = (got or "").strip() == want
        if not ok: err[t].append(f"{who}: {e or got!r} | {extract_code(c, 'bash')[:160]!r}")
        return "Viết Bash", int(ok), 1
    if t.startswith("so") and t[2:].isdigit():
        _, _, sch, f = next(x for x in D.SO if x[0] == t)
        try:
            o = json.loads(c); jsonschema.validate(o, sch); ks = [True] + f(o)
        except Exception as e:
            err[t].append(f"{who}: {type(e).__name__}: {str(e)[:120]}"); ks = [False] * (6 if t == "so1" else 3)
        if not all(ks): err[t].append(f"{who}: {ks} {c!r}"[:260])
        return "Structured output", sum(ks), len(ks)
    if t.startswith("fc") or t.startswith("rc"):
        want = next(x for x in D.FC if x[0] == t)[2] if t[0] == "f" else [next(x for x in D.RC if x[0] == t)[2]]
        k = lambda L: sorted(json.dumps(x, ensure_ascii=False, sort_keys=True) for x in L)
        ok = k(calls(r)) == k(want)
        if not ok: err[t].append(f"{who}: goi {calls(r)} | chu {str(c)[:90]!r}")
        return "Function calling" if t[0] == "f" else "Phục hồi sau lỗi tool", int(ok), 1
    if t == "ev":
        o, _ = parse_json(c)
        o = o if isinstance(o, dict) else {}
        P = []
        for k, v in D.EV:
            x = o.get(k) or {}
            g, q = x.get("gia_tri"), x.get("trich")
            P.append((k, (g is None) if v is None else (norm(v) in (norm(g) or "")), True))
            if v is not None: P.append((k + ".trich", bool(q) and norm(q) in norm(D.DOC) and norm(v) in norm(q), True))
        return "Trích có bằng chứng", *cmp(P)
    if t.startswith("syn_bang"):
        truth = next(g for n, g, _ in D.SYN if n == t)()[1]
        o, _ = parse_json(c)
        by = {x.get("stt"): x for x in o if isinstance(x, dict)} if isinstance(o, list) else {}
        out = []
        for lab, f in (("Ảnh tổng hợp: chữ và số", ("ma", "sl", "gia")), ("Ảnh tổng hợp: ô tích, chéo, trống", ("o",)), ("Ảnh tổng hợp: dòng gạch ngang", ("gach",))):
            out.append((lab, *cmp([(f"dong {i}.{k}", by.get(i, {}).get(k), w[k]) for i, w in enumerate(truth, 1) for k in f])))
        return out
    if t.startswith("syn_phieu"):
        w = next(g for n, g, _ in D.SYN if n == t)()[1]
        o, _ = parse_json(c)
        o = o if isinstance(o, dict) else {}
        G = lambda k: o.get(k) if isinstance(o.get(k), dict) else {}
        return [("Ảnh tổng hợp: ô tích, chéo, trống", *cmp([(k, G("o").get(k), v) for k, v in w["o"].items()])),
                ("Ảnh tổng hợp: số bị gạch và số sửa", *cmp([(k, o.get(k), w[k]) for k in ("so_tien_hieu_luc", "so_tien_bi_gach")])),
                ("Ảnh tổng hợp: chữ ký, con dấu", *cmp([(k, G("ky").get(k), v) for k, v in w["ky"].items()] + [("dau", norm(o.get("dau")), norm(w["dau"]))]))]
    if t.startswith("real_"):
        w = next(x for x in D.REAL if x[0] == t[5:])[2]
        o, _ = parse_json(c)
        o = o if isinstance(o, dict) else {}
        P = [(k, norm(o.get(k)), norm(v)) for k, v in w.items()]
        return "Ảnh thật: viết tay, dấu, chữ ký" if t == "real_r5" else "Ảnh thật: trang scan in", *cmp(P)
    if t.startswith("nhieu"):
        n = int(t[5:])
        o, _ = parse_json(c)
        o = o if isinstance(o, list) else []
        w = [D.trang_ma(100 * n + k)[1] for k in range(n)]
        return f"Nhiều ảnh một lời gọi: {n:2d} trang", *cmp([(f"trang {i + 1}.{k}", o[i].get(k) if i < len(o) and isinstance(o[i], dict) else None, w[i][k]) for i in range(n) for k in ("ma", "o")])
    return None


T = collections.defaultdict(lambda: [0, 0])
for r in rows:
    s = score(r)
    for lab, a, b in ([] if s is None else [s] if isinstance(s, tuple) else s):
        T[(lab, r["model"])][0] += a; T[(lab, r["model"])][1] += b
labs = list(dict.fromkeys(k[0] for k in T))
res = {}
print(f"{'':44s}" + "".join(f"{m:>26s}" for m in ("flash", "swift", "pro")))
for l in labs:
    line = f"{l:44s}"
    for m in ("flash", "swift", "pro"):
        a, b = T[(l, m)]; lo, hi = wilson(a, b)
        res.setdefault(l, {})[m] = {"dung": a, "tong": b, "ci95": [round(100 * lo, 1), round(100 * hi, 1)]}
        line += f"{a:4d}/{b:<4d}{100 * a / b if b else 0:4.0f}% [{100 * lo:3.0f}-{100 * hi:3.0f}]"
    print(line)
# trễ, token, tính lặp lại ở temperature 0
print("\nToc do va token (loi goi thanh cong):")
perf = {}
for m in ("flash", "swift", "pro"):
    for th in ("off", "on"):
        R = [r for r in rows if r["model"] == m and r["think"] == th and r["status"] == 200 and not r["tag"].startswith("song")]
        if not R: continue
        s = sorted(r["sec"] for r in R); out = sum(r["usage"]["completion_tokens"] for r in R); rs = sum((r["usage"].get("completion_tokens_details") or {}).get("reasoning_tokens") or 0 for r in R)
        perf[f"{m}/{th}"] = {"n": len(R), "giay_trung_vi": s[len(s) // 2], "giay_max": s[-1], "token_vao": sum(r["usage"]["prompt_tokens"] for r in R), "token_ra": out, "token_suy_luan": rs, "token_ra_moi_giay": round(out / sum(s), 1)}
        print(f"  {m}/{th}", perf[f"{m}/{th}"])
same = collections.defaultdict(lambda: [0, 0])
g = collections.defaultdict(dict)
for r in rows:
    if r["meta"].get("rep") and r["think"] == "off": g[(r["tag"], r["model"])][r["meta"]["rep"]] = json.dumps([r["content"], [t["function"] for t in r["tool_calls"] or []]], ensure_ascii=False)
for (t, m), v in g.items():
    if len(v) == 2: same[m][0] += v[1] == v[2]; same[m][1] += 1
print("  giong het nhau khi lap lai o temperature 0:", dict(same))
print("  he thong ngam (token vao):", {(r["tag"], r["model"]): (r["usage"]["prompt_tokens"], (r["content"] or "")[:60]) for r in rows if r["tag"].startswith("sys")})
print("  cache:", [(r["meta"], r["sec"], r["usage"]["prompt_tokens"], r["usage"].get("prompt_tokens_details")) for r in rows if r["tag"] == "cache"])
bad = [(r["tag"], r["model"], r["status"], r["finish"], (r["err"] or "")[:120]) for r in rows if r["status"] != 200 or r["finish"] == "length"]
print("  loi hoac bi cat:", bad or "khong")
json.dump({"nang_luc": res, "toc_do": perf, "lap_lai_giong_het": dict(same), "loi": {k: v for k, v in err.items() if not k.startswith("real_")}}, open(OUT / "X1_score.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\nLOI CHI TIET")
for k, v in err.items():
    print(k, len(v)); [print("   ", x[:230]) for x in v[:9]]
