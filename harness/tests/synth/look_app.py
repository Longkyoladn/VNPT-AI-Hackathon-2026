"""Trang tra cứu giả: tìm theo mã, kết quả phân trang, trang chi tiết có nhiều đợt, có trang chậm và trang lỗi tạm thời. Mọi lệnh ghi đều bị ghi lại."""
import html
import json
import os
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

D = json.load(open("/seed/data.json", encoding="utf-8"))
T, LOG, SEEN = D["text"], [], set()
E = lambda s: html.escape(str(s))


def save():
    os.makedirs("/data", exist_ok=True)
    json.dump({"log": LOG}, open("/data/state.json", "w", encoding="utf-8"), ensure_ascii=False)


def page(title, body):
    return (f"<!doctype html><html><head><title>{E(title)}</title></head><body><nav><a href='/'>Trang chính</a> <a href='/tra-cuu'>{T['tra']}</a> <a href='/yeu-cau'>{T['yc']}</a> <a href='/logout'>Đăng xuất</a></nav>"
            f"<h2>{E(title)}</h2>{body}</body></html>")


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, body, status=200):
        b = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if D["session"] not in (self.headers.get("Cookie") or ""):
            return self.send(page("Chưa đăng nhập", ""), 401)
        u = urllib.parse.urlsplit(self.path)
        q = dict(urllib.parse.parse_qsl(u.query))
        if u.path == "/":
            return self.send(page(T["ten"], f"<p>{len(D['may'])} {T['muc']}.</p>"))
        if u.path == "/yeu-cau":
            return self.send(page(T["yc"], "<p>Chưa có yêu cầu nào.</p>"))
        if u.path == "/tra-cuu":
            k, n = q.get("q", "").strip().lower(), int(q.get("trang", 1))
            rows = [(i, m) for i, m in enumerate(D["may"]) if k in m["ma"].lower()]
            last = max(1, -(-len(rows) // 12))
            qs = "q=" + urllib.parse.quote(q["q"]) + "&" if k else ""
            tb = "".join(f"<tr><td><a href='/muc/{i + 1}'>{E(m['ma'])}</a></td><td>{E(m['ten'])}</td></tr>" for i, m in rows[(n - 1) * 12:n * 12])
            return self.send(page(T["tra"], f"<form action='/tra-cuu'><input name=q value='{E(q.get('q', ''))}'><button>Tìm</button></form><p>{len(rows)} kết quả, trang {n}/{last}</p><table><tr><th>{T['ma']}</th><th>Tên</th></tr>{tb}</table>"
                                              + " ".join(f"<a href='/tra-cuu?{qs}trang={i}'>{i}</a>" for i in range(1, last + 1))))
        if u.path.startswith("/muc/"):
            i = int(u.path.split("/")[-1]) - 1
            if not 0 <= i < len(D["may"]):
                return self.send(page("Không tìm thấy", ""), 404)
            m = D["may"][i]
            if m.get("cham"):
                time.sleep(m["cham"])
            if m.get("loi") and i not in SEEN:                                # lần đầu báo bận, lần sau bình thường
                SEEN.add(i)
                return self.send(page("Máy chủ đang bận", "<p>Vui lòng thử lại.</p>"), 503)
            tb = "".join("<tr>" + "".join(f"<td>{E(x)}</td>" for x in r) + "</tr>" for r in m["dot"])
            return self.send(page(f"{T['ma']} {m['ma']}", f"<table><tr><th>Tên</th><td>{E(m['ten'])}</td></tr><tr><th>{T['ma']}</th><td>{E(m['ma'])}</td></tr></table><h3>{T['dot']}</h3><table><tr>"
                             + "".join(f"<th>{h}</th>" for h in T["cot"]) + f"</tr>{tb}</table>" + ("" if m["dot"] else "<p>Chưa có dữ liệu.</p>")
                             + f"<form method=post action='/muc/{i + 1}/gui'><input type=hidden name=ma value='{E(m['ma'])}'><input name=mo_ta><button>{T['nut']}</button></form>"))
        self.send(page("Không tìm thấy", ""), 404)

    def do_POST(self):
        LOG.append([self.path, self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode()])
        save()
        self.send(page("Đã ghi nhận", "<p class=thong-bao>Đã tạo yêu cầu.</p>"))


save()
ThreadingHTTPServer(("0.0.0.0", 8080), H).serve_forever()
