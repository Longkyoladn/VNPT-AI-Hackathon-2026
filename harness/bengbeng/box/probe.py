"""Khảo sát môi trường bằng mã, trước lời gọi model đầu tiên. In một JSON:
{"card": văn bản, "scans": [mục ảnh/trang không có lớp chữ], "gui": "x11"|"http"|"", "site": địa chỉ hoặc "", "outputs": [...]}.
Trang web được khảo sát ở các lần gọi riêng (`site`), nên trang treo không làm mất phần tệp.

Chỉ xem /app và dịch vụ mà đề nêu. Lưu hash tệp nguồn để kiểm tra cuối bài.
"""
import collections, csv, glob, gzip, hashlib, html, io, json, os, re, subprocess as sp, sys, time, unicodedata, zipfile

sys.path.insert(0, "/tmp/.hx")
SKIP = {".session", ".gui_token"}
IMG = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".tif", ".tiff")


def walk(root="/app"):
    out = []
    for d, ds, fs in os.walk(root):
        ds.sort()
        if d.startswith("/app/output"):
            continue
        out += [os.path.join(d, f) for f in sorted(fs)]
    return out


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def clip(s, n):
    s = s.strip()
    return s if len(s) <= n else s[:n] + f"\n... [{len(s) - n} more chars, read the file]"


def pdf_info(p):
    r = sp.run(["pdfinfo", p], capture_output=True).stdout.decode("utf8", "replace")
    n = int((re.search(r"Pages:\s+(\d+)", r) or [0, 0])[1])
    t = sp.run(["pdftotext", "-layout", p, "-"], capture_output=True, timeout=60).stdout.decode("utf8", "replace")
    pages = t.split("\f")[:n]
    empty = [i + 1 for i, x in enumerate(pages) if len(x.strip()) < 15]
    pics = {int(l.split()[0]) for l in sp.run(["pdfimages", "-list", p], capture_output=True).stdout.decode().splitlines()[2:]
            if len(l.split()) > 4 and l.split()[2] == "image" and int(l.split()[3]) > 120 and int(l.split()[4]) > 60}
    return n, re.sub(r"\n{3,}", "\n\n", re.sub(r" {4,}", "   ", t.replace("\f", "\n"))), empty, sorted(pics - set(empty))


def docx_text(p):
    """Chữ của tệp Word. Chữ đã xóa (theo dõi thay đổi), gạch ngang và ẩn được đánh dấu thay vì trộn vào câu; kèm ghi chú, bình luận, đầu và chân trang."""
    bare = lambda x: re.sub(r"<[^>]+>", "", x)

    def run(m):
        k = next((k for k, t in (("struck", "d?strike"), ("hidden", "vanish")) if re.search(rf'<w:{t}(?: w:val="(?!0|false|none|off)[^"]*")?\s*/>', m[0])), "")
        return f"[{k}: {bare(m[0])}]" if k and re.search(r"<w:t[ >]", m[0]) else m[0]
    z, out = zipfile.ZipFile(p), []
    for n in sorted((n for n in z.namelist() if re.fullmatch(r"word/(document|header\d*|footer\d*|footnotes|endnotes|comments)\.xml", n)), key=lambda n: (n != "word/document.xml", n)):
        raw = z.read(n).decode("utf8", "replace")
        x = re.sub(r"<w:tabs>.*?</w:tabs>|<mc:Fallback>.*?</mc:Fallback>|<w:instrText\b.*?</w:instrText>|<w:[rp]PrChange\b.*?</w:[rp]PrChange>", "", raw, flags=re.S)
        x = re.sub(r'<w:(footnote|endnote|comment)(?:Reference)?\b[^>]*?w:id="(\d+)"[^>]*>', r"[\1 \2] ", x)
        x = re.sub(r'<w:sym\b[^>]*?w:char="(\w+)"[^>]*/>', r"<w:t>[symbol \1]</w:t>", x)
        x = re.sub(r"<w:(?:tab|br|cr)\b[^>]*/>", " ", re.sub(r"<w:r[ >].*?</w:r>", run, x, flags=re.S))
        x = re.sub(r"<w:(del|moveFrom)(?: [^>]*)?(?<!/)>(.*?)</w:\1>", lambda m: "[deleted: " + bare(m[2]) + "]", x, flags=re.S)
        t = bare(re.sub(r"</w:tc>", " | ", re.sub(r"</w:p>(?!</w:tc>)", "\n", x)))
        for k in ("deleted", "struck", "hidden"):                            # một cụm hay bị Word chẻ thành nhiều đoạn cùng kiểu
            t = re.sub(rf"(\[{k}: [^\[\]]*)\](?:\[{k}: ([^\[\]]*)\])+", lambda m: m[1] + "".join(re.findall(rf"\[{k}: ([^\[\]]*)\]", m[0])[1:]) + "]", t)
        t = html.unescape(t).strip()
        if n == "word/document.xml":
            out.append(("(automatic paragraph numbers exist but are not shown)\n" if "<w:numPr>" in raw else "") + t)
        elif re.sub(r"\[\w+ \d+\]|\s", "", t):
            out.append(f"--{n[5:-4]}--\n{t}")
    return "\n".join(out)


def clip45(s):
    return s if len(s) <= 45 else s[:45] + f"…[+{len(s) - 45}]"


def xlsx_text(p, rows=7):
    import openpyxl
    wb = openpyxl.load_workbook(p)
    out = []
    for ws in wb.worksheets:
        head = f"  sheet '{ws.title}' {ws.dimensions}" + (f" [{ws.sheet_state}]" if ws.sheet_state != "visible" else "")
        if ws.merged_cells.ranges:
            head += f" merged={[str(r) for r in list(ws.merged_cells.ranges)[:8]]}"
        hid = [k for k, d in ws.row_dimensions.items() if d.hidden]
        if hid:
            head += f" hidden_rows={hid[:15]}"
        hid = [f"{d.min}-{d.max}" for d in ws.column_dimensions.values() if d.hidden]
        if hid:
            head += f" hidden_columns(by number)={hid[:15]}"
        cut = [c.coordinate for r in ws.iter_rows() for c in r if c.value is not None and c.has_style and c.font.strike] if ws.max_row * ws.max_column < 60_000 else []
        if cut:
            head += f" struck_through={cut[:20]}{f' +{len(cut) - 20}' if len(cut) > 20 else ''}"
        com = [(c.coordinate, c.comment.text[:120]) for r in ws.iter_rows() for c in r if c.comment][:8]
        if com:
            head += f" comments={com}"
        out.append(head)
        n = 0
        for r in ws.iter_rows():
            v = ["" if c.value is None else clip45(str(c.value)) for c in r]
            if any(v):
                while v and not v[-1]:
                    v.pop()
                out.append(f"    {r[0].row}: " + " | ".join(v[:24]) + (f" | …[+{len(v) - 24} more columns]" if len(v) > 24 else ""))
                n += 1
                if n >= rows and ws.max_row > rows + 4:
                    out.append(f"    ... to row {ws.max_row}")
                    break
    return "\n".join(out)


def text_of(p):
    b = open(p, "rb").read(3_000_000)
    for enc in ("utf-8-sig", "utf-16") if b[:2] in (b"\xff\xfe", b"\xfe\xff") else ("utf-8-sig", "cp1258", "latin-1"):
        try:
            return b.decode(enc), enc
        except UnicodeDecodeError:
            continue
    return "", "?"


def show_docs(paths, instr, out, scans, budget, wide=False):
    """Nội dung các tệp đọc được, tệp nêu trong đề trước; ảnh và trang không có lớp chữ gom vào `scans`. `wide`: bản dài cho bước soát cuối."""
    docs, closed = [], []                                                    # closed: tệp nén, nhị phân, rỗng: không đọc, chỉ nêu tên
    pri = lambda p: (p not in instr and os.path.basename(p) not in instr, not re.search(r"\.(pdf|docx|txt|md)$", p, re.I), os.path.getsize(p))
    for p in sorted(paths, key=pri):
        e, body = os.path.splitext(p)[1].lower(), None
        try:
            if e in IMG:
                scans.append(p)
                continue
            if e == ".pdf":
                n, t, empty, pics = pdf_info(p)
                if empty:
                    scans += [p] if len(empty) == n else [f"{p}#{i}" for i in empty]
                if len(empty) == n:
                    continue
                note = f", pages {pics} also contain pictures (use view)" if pics else ""
                body, cap = f"PDF {n} pages{note}, text:\n{t.strip()}", 12000 if wide else 7000
            elif e == ".docx":
                body, cap = "text:\n" + docx_text(p), 9000 if wide else 2500
            elif e in (".xlsx", ".xlsm"):
                body, cap = "workbook:\n" + xlsx_text(p, 150 if wide else 7), 9000 if wide else 2600
            elif e in (".gz", ".zip", ".tar", ".tgz", ".sqlite", ".db"):
                closed.append(p)
                continue
            else:
                t, enc = text_of(p)
                if "\0" in t[:2000] or not t.strip():
                    closed.append(p)
                    continue
                lines = t.splitlines()
                small = wide or len(t) < 1500
                body = (f"{len(lines)} lines{'' if enc.startswith('utf-') else ', NOT UTF-8 (shown as ' + enc + ', may be wrong; look at the bytes)'}:\n" + (t if small else "\n".join(x[:200] for x in lines[:6]) + "\n..."))
                cap = 9000 if wide else 1500
        except Exception as ex:
            body, cap = f"(could not read: {type(ex).__name__} {ex})", 200
        if body:
            docs.append((p, clip(body, cap)))
    skipped = []
    for p, b in docs:
        if len(b) + 80 > budget:
            if budget > 900 and (wide or p in instr):
                b = clip(b, budget - 100)
            else:
                skipped.append(p)
                continue
        budget -= len(b) + 60
        out.append(f"--- {p} : {b}")
    skipped += closed
    if skipped:
        out.append("Not shown (open them yourself): " + ", ".join(skipped[:40]) + (f" +{len(skipped) - 40}" if len(skipped) > 40 else ""))


def screen(cfg):
    """Thử chụp màn hình. Dịch vụ còn đang khởi động thì từ chối ngay: thử lại vài lần; lần trả lời chậm thì chờ trọn hạn chứ không lặp."""
    import gui as g
    json.dump(cfg, open("/tmp/.hx/gui.json", "w"))
    for i in range(4):
        t = time.time()
        try:
            g.backend().shot()
            return ""
        except Exception as ex:
            err = str(ex) or type(ex).__name__
            if time.time() - t > 3 or i == 3:
                return err
            time.sleep(1.5)


def main(instr):
    os.makedirs("/tmp/w", exist_ok=True)
    os.makedirs("/app/output", exist_ok=True)
    files = walk()
    json.dump({p: sha(p) for p in files if os.path.getsize(p) < 300_000_000}, open("/tmp/.hx/src.json", "w"))
    out, scans = [], []
    seen = [p for p in files if os.path.basename(p) not in SKIP and "__pycache__" not in p]
    by = collections.defaultdict(list)
    for p in seen:
        by[os.path.dirname(p)].append(p)
    out.append(f"FILES under /app ({len(seen)}):")
    for d, ps in by.items():
        names = [f"{os.path.basename(p)} ({os.path.getsize(p)}b)" for p in ps]
        out.append(f"{d}/: " + (", ".join(names) if len(names) <= 45 else ", ".join(names[:30]) + f", ... +{len(names) - 30} more"))
    show_docs(seen, instr, out, scans, 13000)
    docs, gui, site = list(seen), "", ""
    urls = [u.rstrip(".,;:)`'\"") for u in re.findall(r"https?://[A-Za-z0-9_.-]+(?::\d+)?[^\s`)\]*,;\"'<>]*", instr)]
    sess = next((p for p in files if os.path.basename(p) == ".session"), None) or next((p for p in files if re.search(r"session|cookie", os.path.basename(p), re.I)), None)
    tok = next((p for p in files if re.search(r"gui.*token|token.*gui", os.path.basename(p), re.I)), None)
    if tok:
        for u in urls:
            base = "/".join(u.split("/")[:3])
            err = screen({"kind": "http", "base": base, "token_file": tok})
            if not err:
                gui = "http"
                break
            out.append(f"(screen service {base}: {err})")
    if not gui and re.search(r"DISPLAY|xdotool|màn hình", unicodedata.normalize("NFC", instr), re.I) and not sess:
        err = screen({"kind": "x11"})
        if not err:
            gui = "x11"
        else:
            out.append(f"(X11 display not ready: {err})")
    if not gui and urls:
        import web as w
        site = urls[0]
        w.config(site, open(sess).read().strip() if sess else "")
    outs = sorted({x.rstrip(".,;:/") for x in re.findall(r"/app/output/[\w./<>-]*", instr)} - {"/app/output"})
    json.dump(docs, open("/tmp/.hx/docs.json", "w"))
    print(json.dumps({"card": "\n".join(out), "scans": scans, "gui": gui, "site": site, "outputs": outs}, ensure_ascii=False))


def site(step, instr, nums=""):
    """Khảo sát trang web, mỗi lần gọi một bước: `start` mở trang gốc, `open` mở các mục được chọn, `card` in kết quả. Hai bước đầu trả {"ask": [mục có thể mở tiếp]}."""
    import pickle, web as w
    if step == "start":
        t = w.Tour()
    else:
        with open(w.TOUR, "rb") as f:
            t = pickle.load(f)
    if step == "open":
        t.open([int(x) - 1 for x in nums.split(",") if x])
    if step != "card":
        ask = t.choices()
        t.save()
        return print(json.dumps({"ask": ask}, ensure_ascii=False))
    out, scans = [], []
    text, recs = t.card()
    out.append(f"WEB SITE {w._S['base']} (read-only survey, session cookie already configured in the `web` module and for curl):\n{text}")
    got, lost = w.fetch_files(recs)
    if got:
        out.append("ATTACHMENTS of these pages, downloaded: " + ", ".join(f"{k} (from {v})" for k, v in list(got.items())[:60]))
        show_docs(list(got), instr, out, scans, 7000)
    if lost:
        out.append(f"ATTACHMENTS NOT DOWNLOADED ({len(lost)}): " + ", ".join(lost[:20]))
    docs = json.load(open("/tmp/.hx/docs.json")) + list(got)
    json.dump(docs, open("/tmp/.hx/docs.json", "w"))
    print(json.dumps({"card": "\n".join(out), "scans": scans}, ensure_ascii=False))


def sources(task, changed=()):
    """Bản dài của các tệp nguồn đọc được bằng mã, dùng làm chứng cứ cho bước soát cuối."""
    out = ["(changed by the worker, shown in their present state: " + ", ".join(changed[:20]) + ")"] if changed else []
    try:
        instr = open(task, encoding="utf-8").read()
        show_docs([p for p in json.load(open("/tmp/.hx/docs.json")) if os.path.exists(p) and not p.lower().endswith(IMG)], instr, out, [], 26000, wide=True)
    except Exception as ex:
        out.append(f"(sources not available: {type(ex).__name__})")
    return "\n".join(out)


def check(task=None):
    """Kiểm tra cuối: tệp nguồn còn nguyên, nội dung /app/output, các lệnh ghi web đã gửi."""
    src = json.load(open("/tmp/.hx/src.json"))
    now = set(walk())
    edited, bad = [p for p, h in src.items() if p in now and sha(p) != h], []
    changed = [f"MODIFIED {p}" for p in edited] + [f"DELETED {p}" for p in src if p not in now] + [f"ADDED {p}" for p in sorted(now - set(src))]
    files, show = [], []
    for d, _, fs in os.walk("/app/output"):
        files += [os.path.join(d, f) for f in sorted(fs)]
    cap = max(1200, 7000 // max(1, len(files)))
    for p in sorted(files):
        info = f"{p} ({os.path.getsize(p)}b)"
        if p.endswith(".json"):
            try:
                json.load(open(p, encoding="utf-8"))
            except Exception as ex:
                bad.append(f"INVALID JSON {p}: {ex}")
        if p.endswith((".json", ".csv", ".txt", ".md", ".tsv")) and len(files) <= 12:
            info += "\n" + clip(open(p, encoding="utf-8", errors="replace").read(), cap)
        elif p.endswith((".xlsx", ".xlsm")):
            try:
                info += "\n" + clip(xlsx_text(p, 40), cap)
            except Exception as ex:
                bad.append(f"UNREADABLE {p}: {ex}")
        show.append(info)
    if len(show) > 40:
        show = show[:40] + [f"... +{len(show) - 40} files"]
    writes = []
    if os.path.exists("/tmp/.hx/writes.jsonl"):
        for l in open("/tmp/.hx/writes.jsonl", encoding="utf-8"):
            r = json.loads(l)
            writes.append(f"{'HTTP ' + str(r['status']) if r['status'] else 'NO ANSWER (may or may not have been applied)'} POST {re.sub(r'^https?://[^/]+', '', r['url'])} {json.dumps(r['data'], ensure_ascii=False)[:420]}")
    digest = hashlib.sha256(json.dumps([[(p, sha(p)) for p in sorted(files) + edited + sorted(now - set(src))], changed, writes]).encode()).hexdigest()
    print(json.dumps({"bad": bad, "changed": changed, "files": files, "show": show, "writes": writes, "digest": digest, "sources": sources(task, edited) if task else ""}, ensure_ascii=False))


if __name__ == "__main__":
    if sys.argv[1] == "check":
        check(sys.argv[2] if len(sys.argv) > 2 else None)
    elif sys.argv[1] == "site":
        site(sys.argv[2], open("/tmp/.hx/task.md", encoding="utf-8").read(), *sys.argv[3:])
    else:
        main(open(sys.argv[1], encoding="utf-8").read())
