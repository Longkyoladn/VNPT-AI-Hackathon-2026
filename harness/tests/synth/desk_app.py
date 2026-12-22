"""Phần mềm giả chạy trong Chromium trên desktop: tra khách theo số điện thoại, lập phiếu bảo hành. Trạng thái ghi ở ~/state.json."""
import html
import json
import os
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

D = json.load(open("/task/data.json", encoding="utf-8"))
OUT = os.path.expanduser("~/state.json")
S = {"phieu": [], "log": []}
E = lambda s: html.escape(str(s))
CSS = "<style>body{font:17px Arial;margin:0}header{background:#245;color:#fff;padding:12px 20px}main{padding:16px 24px}input,select{font:17px Arial;padding:6px;margin:4px 0 12px;width:340px;display:block}button{font:17px Arial;padding:8px 22px}td,th{border:1px solid #999;padding:6px 14px}table{border-collapse:collapse}a{color:#04c}</style>"


def save():
    json.dump(S, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)


def page(body):
    return f"<!doctype html><meta charset=utf-8><title>Bảo hành Minh Tâm</title>{CSS}<header>Phần mềm bảo hành Minh Tâm &nbsp; <a style='color:#fff' href='/'>Tra khách</a> &nbsp; <a style='color:#fff' href='/phieu'>Phiếu đã lập</a></header><main>{body}</main>"


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, body, status=200, loc=None):
        b = body.encode()
        self.send_response(status)
        if loc:
            self.send_header("Location", loc)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        u = urllib.parse.urlsplit(self.path)
        q = dict(urllib.parse.parse_qsl(u.query))
        if u.path == "/":
            r = ""
            if q.get("sdt"):
                k = "".join(c for c in q["sdt"] if c.isdigit())
                rows = [m for m in D["may"] if m["sdt"] == k]
                r = "<table><tr><th>Serial</th><th>Máy</th><th>Khách</th><th>Hết hạn BH</th><th></th></tr>" + "".join(
                    f"<tr><td>{m['serial']}</td><td>{E(m['ten'])}</td><td>{E(m['khach'])}</td><td>{m['han']}</td><td><a href='/lap?serial={m['serial']}'>Lập phiếu</a></td></tr>" for m in rows) + "</table>" if rows else "<p>Không có khách này.</p>"
            return self.send(page(f"<h3>Tra khách theo số điện thoại</h3><form><input name=sdt autofocus placeholder='Số điện thoại' value='{E(q.get('sdt', ''))}'><button>Tìm</button></form><br>{r}"))
        if u.path == "/lap":
            m = next((m for m in D["may"] if m["serial"] == q.get("serial")), None)
            if m:
                o = lambda *x: "".join(f"<option>{E(i)}</option>" for i in x)
                return self.send(page(f"<h3>Lập phiếu cho {m['serial']} ({E(m['ten'])})</h3><form method=post action=/luu><input type=hidden name=serial value='{m['serial']}'>Tình trạng<input name=tinh_trang>Mức ưu tiên<select name=uu_tien>"
                                      f"{o('Thường', 'Gấp', 'Rất gấp')}</select>Kỹ thuật viên<select name=ktv>{o('Chưa phân công', 'Đặng Phú', 'Lâm Oanh', 'Tạ Hùng')}</select>Ngày hẹn trả (dd/mm/yyyy)<input name=hen><button>Lưu phiếu</button></form>"))
        if u.path == "/phieu":
            return self.send(page("<h3>Phiếu đã lập</h3><table>" + "".join("<tr>" + "".join(f"<td>{E(v)}</td>" for v in p.values()) + "</tr>" for p in S["phieu"]) + "</table>"))
        self.send(page("Không tìm thấy"), 404)

    def do_POST(self):
        f = dict(urllib.parse.parse_qsl(self.rfile.read(int(self.headers["Content-Length"])).decode(), keep_blank_values=True))
        S["phieu"].append({k: f.get(k, "").strip() for k in ("serial", "tinh_trang", "uu_tien", "ktv", "hen")})
        save()
        self.send("", 303, "/phieu")


save()
ThreadingHTTPServer(("127.0.0.1", 9000), H).serve_forever()
