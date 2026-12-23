"""Phần mềm giả trong Chromium: bảng dài phải cuộn, nút giống hệt nhau, hộp xác nhận, lưu chậm. Trạng thái ghi ở ~/state.json."""
import html
import json
import os
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

D = json.load(open("/task/data.json", encoding="utf-8"))
T, R, LOG = D["text"], D["rows"], []
E = lambda s: html.escape(str(s))
CSS = ("<style>body{font:15px Arial;margin:0}header{background:#533;color:#fff;padding:10px 18px;position:sticky;top:0}main{padding:14px 20px}input,select{font:15px Arial;padding:5px;margin:3px 0 11px;width:360px;display:block}"
       "button,.b{font:15px Arial;padding:6px 18px;background:#eee;border:1px solid #888;color:#000;text-decoration:none;display:inline-block}td,th{border:1px solid #aaa;padding:7px 12px}table{border-collapse:collapse}"
       "#m{display:none;position:fixed;inset:0;background:#0008}#m div{background:#fff;width:420px;margin:200px auto;padding:22px}</style>")
JS = ("<script>function hoi(){document.getElementById('m').style.display='block'}function thoi(){document.getElementById('m').style.display='none'}"
      "function gui(b){b.disabled=true;b.textContent='Đang lưu...';document.getElementById('f').submit()}</script>")


def save():
    json.dump({"rows": R, "log": LOG}, open(os.path.expanduser("~/state.json"), "w", encoding="utf-8"), ensure_ascii=False)


def page(body):
    return f"<!doctype html><meta charset=utf-8><title>{T['ten']}</title>{CSS}{JS}<header>{T['ten']} &nbsp; <a style='color:#fff' href='/'>{T['ds']}</a></header><main>{body}</main>"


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
        p = urllib.parse.urlsplit(self.path).path
        if p == "/":
            tb = "".join(f"<tr><td>{E(r['ma'])}</td><td>{E(r['khach'])}</td><td>{E(r['tt'])}</td><td>{E(r['ghi_chu'])}</td><td><a class=b href='/mo/{i}'>Mở</a></td></tr>" for i, r in enumerate(R))
            return self.send(page(f"<table><tr><th>{T['ma']}</th><th>{T['khach']}</th><th>Trạng thái</th><th>Ghi chú</th><th></th></tr>{tb}</table>"))
        if p.startswith("/mo/"):
            i = int(p.split("/")[-1])
            r = R[i]
            info = f"<h3>{T['ma']} {E(r['ma'])}, {E(r['khach'])}</h3><p>{T['so']}: <b>{r['so']}</b> &nbsp; {T['loai']}: <b>{E(r['loai'])}</b></p>"
            if r["khoa"]:
                return self.send(page(info + f"<p>Trạng thái: {E(r['tt'])}. Ghi chú: {E(r['ghi_chu'])}</p><p><i>Bản ghi đã khóa, không sửa được.</i></p>"))
            o = "".join(f"<option{' selected' if s == r['tt'] else ''}>{E(s)}</option>" for s in T["tts"])
            return self.send(page(info + f"<form id=f method=post action='/luu/{i}'>Trạng thái<select name=tt>{o}</select>Ghi chú<input name=ghi_chu value='{E(r['ghi_chu'])}'></form><button onclick='hoi()'>Lưu</button> <a class=b href='/'>Đóng</a>"
                                  f"<div id=m><div>Lưu thay đổi cho {E(r['ma'])}? Sau khi lưu bản ghi sẽ bị khóa.<br><br><button onclick='thoi()'>Không</button> <button onclick='gui(this)'>Có</button></div></div>"))
        self.send(page("Không tìm thấy"), 404)

    def do_POST(self):
        i = int(self.path.split("/")[-1])
        f = dict(urllib.parse.parse_qsl(self.rfile.read(int(self.headers["Content-Length"])).decode(), keep_blank_values=True))
        time.sleep(1.6)
        if not R[i]["khoa"]:
            R[i].update(tt=f.get("tt", ""), ghi_chu=f.get("ghi_chu", "").strip(), khoa=True)
            LOG.append([R[i]["ma"], R[i]["tt"], R[i]["ghi_chu"]])
            save()
        self.send("", 303, f"/mo/{i}")


save()
ThreadingHTTPServer(("127.0.0.1", 9000), H).serve_forever()
