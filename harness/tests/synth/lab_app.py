"""Trang quản trị giả: duyệt đơn mượn thiết bị phòng thí nghiệm. Ghi hai bước (nhập rồi xác nhận), có csrf, phân trang ?trang=N."""
import html
import json
import os
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

D = json.load(open("/seed/data.json", encoding="utf-8"))
OUT = "/data/state.json"
LOG = []
E = lambda s: html.escape(str(s))


def save():
    os.makedirs("/data", exist_ok=True)
    json.dump({"don": D["don"], "log": LOG}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)


def page(title, body):
    return (f"<!doctype html><html><head><title>{E(title)}</title></head><body><header><ul class=menu><li><a href='/'>Tổng quan</a></li><li><a href='/don'>Đơn mượn</a></li>"
            f"<li><a href='/thiet-bi'>Thiết bị</a></li><li><a href='/nguoi-muon'>Người mượn</a></li><li><a href='/logout'>Đăng xuất</a></li></ul></header><h2>{E(title)}</h2>{body}</body></html>")


def table(head, rows):
    return "<table><thead><tr>" + "".join(f"<th>{E(h)}</th>" for h in head) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table>"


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

    def ok(self):
        if D["session"] in (self.headers.get("Cookie") or ""):
            return True
        self.send(page("Chưa đăng nhập", ""), 401)

    def paged(self, title, path, head, rows, q):
        n, size = int(q.get("trang", 1)), 10
        last = max(1, -(-len(rows) // size))
        nav = " ".join(f"<a href='{path}?trang={i}'>{i}</a>" for i in range(1, last + 1))
        self.send(page(title, f"<p>Trang {n}/{last}, tổng {len(rows)} dòng</p>" + table(head, rows[(n - 1) * size:n * size]) + f"<p>{nav}</p>"))

    def do_GET(self):
        if not self.ok():
            return
        u = urllib.parse.urlsplit(self.path)
        q = dict(urllib.parse.parse_qsl(u.query))
        p = u.path.strip("/").split("/")
        if u.path == "/":
            return self.send(page("Quản lý thiết bị thí nghiệm", f"<p>Có {sum(d['trang_thai'] == 'Chờ duyệt' for d in D['don'].values())} đơn chờ duyệt.</p>"))
        if u.path == "/don":
            return self.paged("Đơn mượn", "/don", ["Mã đơn", "Phòng thí nghiệm", "Ngày nộp", "Trạng thái"],
                              [[f"<a href='/don/{k}'>{k}</a>", E(d["phong"]), d["ngay_nop"], E(d["trang_thai"])] for k, d in D["don"].items()], q)
        if u.path == "/thiet-bi":
            return self.paged("Thiết bị", "/thiet-bi", ["Mã", "Tên", "Nhóm", "Giá trị (đ)"], [[k, E(t["ten"]), t["nhom"], f"{t['gia']:,}".replace(",", ".")] for k, t in D["thiet_bi"].items()], q)
        if u.path == "/nguoi-muon":
            return self.paged("Người mượn", "/nguoi-muon", ["Mã", "Họ tên"], [[f"<a href='/nguoi-muon/{k}'>{k}</a>", E(n["ten"])] for k, n in D["nguoi"].items()], q)
        if p[0] == "nguoi-muon" and p[-1] in D["nguoi"]:
            n = D["nguoi"][p[-1]]
            info = "".join(f"<tr><th>{a}</th><td>{E(b)}</td></tr>" for a, b in (("Họ tên", n["ten"]), ("Đối tượng", n["loai"]), ("Đơn vị", n["don_vi"])))
            return self.send(page(f"Người mượn {p[-1]}", f"<table>{info}</table><h3>Lịch sử mượn</h3>" + table(["Thiết bị", "Hạn trả", "Đã trả ngày"], n["lich_su"])))
        if p[0] == "don" and p[-1] in D["don"]:
            k = p[-1]
            d = D["don"][k]
            info = "".join(f"<tr><th>{a}</th><td>{b}</td></tr>" for a, b in (
                ("Người mượn", f"<a href='/nguoi-muon/{d['nguoi']}'>{d['nguoi']}</a>"), ("Phòng thí nghiệm", E(d["phong"])), ("Ngày nộp", d["ngay_nop"]), ("Mượn từ", d["tu"]), ("Trả ngày", d["den"]),
                ("Thiết bị", ", ".join(d["thiet_bi"])), ("Giấy bảo lãnh", d["bao_lanh"]), ("Trạng thái", E(d["trang_thai"])), ("Mã lý do", E(d.get("ma", ""))), ("Lời nhắn", E(d["loi_nhan"]))))
            form = "" if d["trang_thai"] != "Chờ duyệt" else (
                f"<form action='/don/{k}/xu-ly' method=post><input type=hidden name=csrf value='c{k[-3:]}'><label>Kết luận <select name=ket_luan><option value=''>-- chọn --</option><option value=duyet>Duyệt</option>"
                "<option value=tu_choi>Từ chối</option><option value=chuyen>Chuyển trưởng phòng</option></select></label><label>Mã lý do <input name=ma_ly_do></label><button type=submit>Tiếp tục</button></form>")
            return self.send(page(f"Đơn {k}", f"<table>{info}</table>{form}"))
        self.send(page("Không tìm thấy", ""), 404)

    def do_POST(self):
        f = dict(urllib.parse.parse_qsl(self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode(), keep_blank_values=True))
        if not self.ok():
            return
        p = self.path.strip("/").split("/")
        k = p[1] if len(p) == 3 else ""
        d = D["don"].get(k)
        if not d or f.get("csrf") != "c" + k[-3:]:
            return self.send(page("Yêu cầu không hợp lệ", ""), 400)
        ma = f.get("ma_ly_do", "").strip()
        if d["trang_thai"] != "Chờ duyệt" or f.get("ket_luan") not in ("duyet", "tu_choi", "chuyen") or (f["ket_luan"] != "duyet" and not ma) or (f["ket_luan"] == "duyet" and ma):
            return self.send(page("Lỗi", "<p class=loi>Kết luận hoặc mã lý do không hợp lệ (duyệt thì để trống mã).</p>"), 422)
        if p[2] == "xu-ly":
            return self.send(page(f"Xác nhận xử lý đơn {k}", f"<p>Chưa lưu. Bấm Xác nhận để hoàn tất.</p><form method=post action='/don/{k}/xac-nhan'>"
                                  + "".join(f"<input type=hidden name='{a}' value='{E(b)}'>" for a, b in f.items()) + "<button>Xác nhận</button></form>"))
        if p[2] == "xac-nhan":
            d["trang_thai"], d["ma"] = {"duyet": "Đã duyệt", "tu_choi": "Từ chối", "chuyen": "Chuyển trưởng phòng"}[f["ket_luan"]], ma
            LOG.append([k, f["ket_luan"], ma])
            save()
            return self.send("", 303, f"/don/{k}")
        self.send(page("Không tìm thấy", ""), 404)


save()
ThreadingHTTPServer(("0.0.0.0", 8080), H).serve_forever()
