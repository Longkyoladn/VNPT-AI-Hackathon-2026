"""Kiểm thử các helper chạy trong container (cần Linux, poppler, ImageMagick của image nền):
docker run --rm --network none -v <harness>:/h:ro <env-base> bash /h/tests/box_test.sh"""
import base64
import contextlib
import io
import json
import os
import subprocess as sp
import sys
import threading
import time
import unittest
import unittest.mock
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path[:0] = ["/tmp/.hx", "/tmp/.hx/openpyxl.pyz"]
import web  # noqa: E402

HITS = []


class Site(BaseHTTPRequestHandler):
    """Trang quản trị nhỏ: danh sách phân trang, trang chi tiết, biểu mẫu, tải tệp lên, phiên đổi sau khi ghi."""

    def log_message(self, *a):
        pass

    def send(self, body, status=200, kind="text/html; charset=utf-8", **h):
        b = body if isinstance(body, bytes) else body.encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(b)))
        for k, v in h.items():
            self.send_header(k.replace("_", "-"), v)
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        u = urllib.parse.urlsplit(self.path)
        q = dict(urllib.parse.parse_qsl(u.query))
        HITS.append(("GET", self.path, self.headers.get("Cookie")))
        if "session=" not in (self.headers.get("Cookie") or ""):
            return self.send("cấm", 401)
        if u.path == "/admin":
            return self.send('<html><title>Trang chủ</title><nav><a href="/admin">Đầu</a><a href="/phieu">Phiếu</a><a href="/dang-xuat">Thoát</a></nav><p>Xin chào</p></html>')
        if u.path == "/phieu":
            p = int(q.get("page", 1))
            rows = "".join(f'<tr><td><a href="/phieu/{i}">P-{i:03d}</a><td>{i * 1000}</tr>' for i in range((p - 1) * 10 + 1, min(p * 10, 25) + 1))
            nav = "".join(f'<a href="/phieu?page={n}">{n}</a>' for n in (1, 2, 3))
            return self.send(f"<nav><a href='/admin'>Đầu</a></nav><table><tr><th>Mã</th><th>Tiền</th></tr>{rows}</table>{nav}")
        if u.path.startswith("/kho/"):
            i = u.path.split("/")[-1]
            return self.send(f"<div class=menu><a href='/admin'>Đầu</a><a href='/kho'>Kho</a></div><table><tr><th>Tên hàng</th><td>Hàng {i}</td></tr><tr><th>Loại</th><td>A</td></tr></table>")
        if u.path.startswith("/phieu/"):
            i = u.path.split("/")[-1]
            return self.send(f'<h1>P-{int(i):03d}</h1><dl><dt>Người lập</dt><dd>Nguyễn {i}</dd></dl><a href="/files/{i}.txt">Tệp</a>'
                             f'<form method="post" action="/phieu/{i}/duyet"><input type="hidden" name="csrf" value="z{i}"><textarea name="ghi_chu">cũ</textarea>'
                             '<select name="muc"><option value="1">Thấp</option><option value="2" selected>Cao</option></select>'
                             '<input type="checkbox" name="gap" value="co" checked><button name="nut" value="duyet">Duyệt</button><button name="nut" value="tu_choi">Từ chối</button></form>')
        if u.path == "/nhieu":
            return self.send('<form method="post" action="/nhieu/luu"><select name="nhom" multiple><option value="a" selected>A<option value="b">B<option value="c" selected>C</select><select name="trong" multiple><option value="z">Z</select>'
                             '<button>Lưu</button><button formaction="/nhieu/khoa">Khóa</button></form>')
        if u.path == "/hanh-dong":
            return self.send('<table><tr><th>Mã</th><th></th></tr>' + "".join(f'<tr><td>D-{i}</td><td><a href="/don/{i}/duyet">Duyệt</a> <a href="/phieu/{i}">Xem</a></td></tr>' for i in (1, 2))
                             + '</table><a href="/don/9/duyet">Duyệt nhanh</a><a href="/phe-duyet">Danh sách</a>')
        if u.path == "/phe-duyet":
            return self.send("<p>danh sách phê duyệt</p>")
        if u.path == "/hai-bang":
            p = int(q.get("page", 1))
            rows = "".join(f"<tr><td>X-{i}</td></tr>" for i in ((1, 2, 3, 4) if p == 1 else (5,)))
            return self.send(f"<table><tr><th>Mã</th></tr>{rows}</table><table><tr><th>Ghi chú</th></tr><tr><td>a</td></tr><tr><td>b</td></tr></table><a href='/hai-bang?page=2'>2</a>")
        if u.path == "/tai-len":
            return self.send('<form method="post" enctype="multipart/form-data"><input name="ten"><input type="file" name="tep"><button>Gửi</button></form>')
        if u.path.startswith("/files/"):
            return self.send(b"noi dung", kind="text/plain")
        self.send("không có", 404)

    def do_POST(self):
        b = self.rfile.read(int(self.headers["Content-Length"]))
        HITS.append(("POST", self.path, b))
        if self.path == "/api/luu":
            return self.send("", 307, Location="/api/luu/")
        if self.path == "/api/luu/":
            return self.send('{"ok": true}', kind="application/json")
        if self.path == "/api/ngoai":
            return self.send("", 308, Location=f"http://localhost:{self.server.server_port}/api/luu/")
        if self.path == "/api/mot-phan":
            return self.send('{"ok": false, "saved": 2, "failed": 1}', kind="application/json")
        if self.path == "/api/mat":
            self.connection.close()
            return
        if self.path.endswith("/loi"):
            return self.send("<p class='error'>Sai trạng thái</p>", 422)
        self.send("", 303, Location="/admin", Set_Cookie="session=moi; Path=/")


class WebTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), Site)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    def setUp(self):
        HITS.clear()
        if os.path.exists(web.LEDGER):
            os.remove(web.LEDGER)
        web.config(f"http://127.0.0.1:{self.srv.server_port}/admin", "session=cu")

    def test_crawl_all_pages_and_details(self):
        rows = web.crawl("/phieu")
        self.assertEqual([r["Mã"] for r in rows], [f"P-{i:03d}" for i in range(1, 26)])
        d = web.details(rows[:3])
        self.assertEqual(d[2]["fields"]["Người lập"], "Nguyễn 3")
        self.assertEqual(d[0]["files"], ["/files/1.txt"])

    def test_vertical_table_and_repeated_menu(self):
        d = web.details([f"/kho/{i}" for i in range(4)])
        self.assertEqual(d[3]["fields"], {"Tên hàng": "Hàng 3", "Loại": "A"})
        self.assertNotIn("/admin", d[0]["text"])
        self.assertIn("Loại", d[0]["text"])

    def test_tour_is_read_only_and_never_logs_out(self):
        text, recs = web.site_map()
        self.assertEqual(len(recs), 25)
        self.assertFalse([h for h in HITS if h[0] == "POST" or "dang-xuat" in h[1]])

    def test_submit_sends_all_fields_once(self):
        f = web.get("/phieu/4").forms[0]
        with self.assertRaises(ValueError):
            web.submit(f, {"ghi_chu": "x"})                          # hai nút, phải chọn
        with self.assertRaises(ValueError):
            web.submit(f, {"khong_co": 1}, button="Duyệt")
        dry = web.submit(f, {"ghi_chu": "đồng ý"}, button="Duyệt", dry=True)
        self.assertFalse([h for h in HITS if h[0] == "POST"])
        self.assertIn(("csrf", "z4"), dry["fields"])
        web.submit(f, {"ghi_chu": "đồng ý", "muc": "Thấp"}, button="Duyệt")
        sent = dict(urllib.parse.parse_qsl([h for h in HITS if h[0] == "POST"][0][2].decode()))
        self.assertEqual(sent, {"csrf": "z4", "ghi_chu": "đồng ý", "muc": "1", "gap": "co", "nut": "duyet"})
        with self.assertRaises(RuntimeError):
            web.submit(f, {"ghi_chu": "đồng ý", "muc": "Thấp"}, button="Duyệt")
        self.assertEqual(sum(h[0] == "POST" for h in HITS), 1)

    def test_new_cookie_is_kept_and_not_sent_elsewhere(self):
        web.submit(web.get("/phieu/5").forms[0], button="Duyệt")
        self.assertEqual(HITS[-1][2], "session=moi")                 # trang sau chuyển hướng đã dùng phiên mới
        web.get("/phieu")
        self.assertEqual(HITS[-1][2], "session=moi")
        web.get(f"http://localhost:{self.srv.server_port}/phieu")
        self.assertIsNone(HITS[-1][2])

    def test_rejected_write_is_reported(self):
        f = web.get("/phieu/6").forms[0]
        f.action = f.action.replace("duyet", "loi")
        self.assertEqual(web.submit(f, button="Duyệt").status, 422)
        self.assertEqual(json.loads(open(web.LEDGER, encoding="utf-8").read())["status"], 422)

    def posts(self):
        return [h for h in HITS if h[0] == "POST"]

    def test_redirected_write_is_delivered_inside_the_site_only(self):
        p = web.post_json("/api/luu", {"a": 1})
        self.assertEqual((p.status, p.json), (200, {"ok": True}))
        self.assertEqual([(x[1], x[2]) for x in self.posts()], [("/api/luu", b'{"a": 1}'), ("/api/luu/", b'{"a": 1}')])
        HITS.clear()
        p = web.post_json("/api/ngoai", {"a": 2})
        self.assertEqual(p.status, 308)
        self.assertEqual([x[1] for x in self.posts()], ["/api/ngoai"])
        self.assertEqual(json.loads(open(web.LEDGER, encoding="utf-8").read().splitlines()[-1])["status"], 308)
        web.post_json("/api/ngoai", {"a": 2})                        # chưa giao được thì không bị coi là đã ghi

    def test_lost_answer_blocks_a_blind_second_write(self):
        with self.assertRaises(Exception):
            web.post_json("/api/mat", {"a": 1})
        with self.assertRaisesRegex(RuntimeError, "may have been applied"):
            web.post_json("/api/mat", {"a": 1})
        self.assertEqual(len(self.posts()), 1)
        self.assertIsNone(json.loads(open(web.LEDGER, encoding="utf-8").read())["status"])

    def test_partial_success_is_shown_and_not_sent_again(self):
        code = "from web import *\npost_json('/api/mot-phan', {'a': 1})\nprint('{}')"
        r = sp.run(["python3", "-c", code], capture_output=True, text=True, env=os.environ | {"PYTHONPATH": "/tmp/.hx"})
        self.assertEqual(r.stdout, "{}\n")                           # câu trả lời ra stderr, không lẫn vào tệp kết quả của script
        self.assertIn('"failed": 1', r.stderr)
        with self.assertRaisesRegex(RuntimeError, "failed"):
            web.post_json("/api/mot-phan", {"a": 1})

    def test_multiple_select_and_button_with_its_own_target(self):
        f = web.get("/nhieu").forms[0]
        self.assertEqual(f.fields, {"nhom": ["a", "c"]})
        with self.assertRaises(ValueError):
            web.submit(f)                                            # hai nút gửi tới hai nơi, phải chọn
        web.submit(f, button="Khóa")
        self.assertEqual(self.posts()[-1][1:], ("/nhieu/khoa", b"nhom=a&nhom=c"))
        web.submit(f, {"nhom": ["B", "c"], "trong": "Z"}, button="Lưu")
        self.assertEqual(self.posts()[-1][1:], ("/nhieu/luu", b"nhom=b&nhom=c&trong=z"))
        with self.assertRaises(ValueError):
            web.submit(f, {"nhom": ["khong"]}, button="Lưu")

    def test_tour_does_not_open_action_links(self):
        web.config(f"http://127.0.0.1:{self.srv.server_port}/hanh-dong", "session=cu")
        text, recs = web.site_map()
        self.assertFalse([h for h in HITS if h[1].endswith("/duyet")])
        self.assertTrue([h for h in HITS if h[1] == "/phe-duyet"])
        self.assertEqual([r["path"] for r in recs], ["/phieu/1", "/phieu/2"])

    def test_crawl_follows_the_same_table(self):
        self.assertEqual([r["Mã"] for r in web.crawl("/hai-bang")], ["X-1", "X-2", "X-3", "X-4", "X-5"])

    def test_upload(self):
        open("/tmp/w/hồ sơ.txt", "w", encoding="utf-8").write("nội dung tệp")
        web.submit(web.get("/tai-len").forms[0], {"ten": "a", "tep": "/tmp/w/hồ sơ.txt"})
        b = [h for h in HITS if h[0] == "POST"][0][2].decode()
        self.assertIn('name="tep"; filename="hồ sơ.txt"', b)
        self.assertIn("nội dung tệp", b)


def pdf(n):
    """PDF nhỏ nhất có n trang chữ."""
    text = b"BT /F1 40 Tf 60 700 Td (Trang) Tj ET"
    obj = [b"<</Type/Catalog/Pages 2 0 R>>", b"<</Type/Pages/Count %d/Kids[%s]>>" % (n, b" ".join(b"%d 0 R" % (5 + i) for i in range(n))),
           b"<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>", b"<</Length %d>>stream\n%s\nendstream" % (len(text), text)]
    obj += [b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 595 842]/Resources<</Font<</F1 3 0 R>>>>/Contents 4 0 R>>"] * n
    out, pos = b"%PDF-1.4\n", []
    for i, o in enumerate(obj, 1):
        pos.append(len(out))
        out += b"%d 0 obj%s endobj\n" % (i, o)
    at = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(obj) + 1) + b"".join(b"%010d 00000 n \n" % p for p in pos)
    return out + b"trailer<</Size %d/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF" % (len(obj) + 1, at)


class ToolsTest(unittest.TestCase):
    def sh(self, *a):
        r = sp.run([str(x) for x in a], capture_output=True, text=True)
        return r.stdout + r.stderr, r.returncode

    def test_edit(self):
        open("/tmp/w/e.py", "w").write("a = 1\nb = 2\n")
        spec = lambda *e: json.dump({"path": "/tmp/w/e.py", "edits": [{"old": o, "new": n} for o, n in e]}, open("/tmp/w/e.json", "w"))
        spec(("a = 1", "a = 3"))
        self.assertEqual(self.sh("python3", "/tmp/.hx/edit.py", "/tmp/w/e.json")[1], 0)
        spec(("a = 3", "a = 4"), ("không có", "x"))
        self.assertEqual(self.sh("python3", "/tmp/.hx/edit.py", "/tmp/w/e.json")[1], 1)
        self.assertEqual(open("/tmp/w/e.py").read(), "a = 3\nb = 2\n")     # hỏng một đoạn thì không ghi gì

    def test_clip_keeps_head_tail_and_code_near_error(self):
        open("/tmp/w/x.py", "w").write("\n" * 5 + "print('a' * 20000)\nraise ValueError('hong')\n")
        self.sh("bash", "-c", "python3 /tmp/w/x.py > /tmp/w/x.txt 2>&1")
        s, _ = self.sh("python3", "/tmp/.hx/clip.py", "/tmp/w/x.txt", 3000)
        self.assertLess(len(s), 4500)
        self.assertIn("ValueError: hong", s)
        self.assertIn("raise ValueError", s)

    def test_pages(self):
        sp.run(["convert", "-size", "1240x1754", "xc:white", "-pointsize", "60", "-draw", "text 100,200 'ABC'", "/tmp/w/p1.png"], check=True)
        open("/tmp/w/p.pdf", "wb").write(pdf(2))
        json.dump(["/tmp/w/p.pdf", "/tmp/w/p.pdf#9", "/tmp/w/p1.png", "/tmp/w/khong.png", {"path": "/tmp/w/p1.png", "crop": [0, 0, 500, 200]}], open("/tmp/w/i.json", "w"))
        rows = [json.loads(x) for x in self.sh("python3", "/tmp/.hx/pages.py", "/tmp/w/i.json")[0].splitlines()]
        self.assertEqual(len(rows[0]["expect"]), 6)
        self.assertEqual([("error" in r) for r in rows[1:]], [False, False, True, False, True, False])

    def test_one_bad_page_does_not_lose_the_others(self):
        import pages
        with unittest.mock.patch.object(pages, "draw", side_effect=lambda j: 1 / 0 if j[1] == 2 else {"label": pages.label_of(j)}):
            open("/tmp/w/q.pdf", "wb").write(pdf(3))
            rows = list(pages.render(["/tmp/w/q.pdf"]))
        self.assertEqual([r.get("error", "ok")[:4] for r in rows[1:]], ["ok", "Zero", "ok"])

    def test_screen_coordinates(self):
        """Tọa độ ngoài thang: không thao tác nào chạy. Bấm trượt: có ảnh quanh điểm bấm. Phóng to và lưới vẽ trên bản sao."""
        import gui
        png = sp.run(["convert", "-size", "1280x720", "xc:white", "-fill", "blue", "-draw", "rectangle 640,360 700,380", "png:-"], capture_output=True).stdout
        did = []

        class Fake:
            name = "x"
            shot = staticmethod(lambda: png)
            click = staticmethod(lambda x, y, button=1, n=1: did.append((x, y)))

        def go(*acts):
            did.clear()
            out = io.StringIO()
            with unittest.mock.patch.object(gui, "backend", Fake), unittest.mock.patch.object(gui.time, "sleep"), contextlib.redirect_stdout(out):
                gui.main(list(acts))
            return [json.loads(x) for x in out.getvalue().splitlines()]
        r = go({"type": "click", "x": 100, "y": 100}, {"type": "click", "x": 1180, "y": 360})
        self.assertEqual(did, [])
        self.assertIn("x=922, y=500", r[0]["log"])
        self.assertIn("No action of this list", r[0]["log"])
        self.assertIn("FAILED", go({"type": "click", "x": -3, "y": 5})[0]["log"])
        r = go({"type": "click", "x": 0, "y": 0}, {"type": "click", "x": 1000, "y": 1000})
        self.assertEqual(did, [(0, 0), (1279, 719)])
        self.assertEqual([x.get("shot", "log")[:4] for x in r], ["log", "what", "fina"])
        r = go({"type": "click", "x": 5, "y": 5}, {"type": "wait", "seconds": 1}, {"type": "shot"})
        self.assertEqual([x.get("shot", "log")[:4] for x in r], ["log", "what", "fina"])      # thêm shot ở cuối vẫn phải thấy điểm bấm trượt
        r = go({"type": "shot", "box": [500, 500, 547, 528]}, {"type": "shot", "grid": True}, {"type": "shot", "box": [5, 5, 4, 9]})
        self.assertEqual((r[0]["w"], r[0]["h"]), (240, 80))
        blue = sp.run(["convert", "png:-", "-resize", "1x1!", "-format", "%[pixel:p{0,0}]", "info:"], input=base64.b64decode(r[0]["b64"]), capture_output=True).stdout.decode()
        self.assertRegex(blue, r"\(\s*[0-9.]+,\s*[0-9.]+,\s*2[0-9.]+")        # vùng phóng to đúng là ô màu xanh
        self.assertIn("grid", r[1]["shot"])
        self.assertIn("box must be", r[2]["log"])
        self.assertEqual(r[-1]["shot"], "final")

    def test_select_takes_the_nth_option_whatever_is_chosen_now(self):
        """Màn hình X11 thật với danh sách thả xuống của Tk: chọn theo thứ tự, không theo chỗ danh sách hiện ra."""
        import gui
        app = ("import tkinter as tk; from tkinter import ttk\nr = tk.Tk(); r.geometry('400x200+100+100'); c = ttk.Combobox(r, values=['một', 'hai', 'ba', 'bốn'], state='readonly'); c.set('ba'); c.place(x=20, y=20, width=200)\n"
               "c.bind('<<ComboboxSelected>>', lambda e: open('/tmp/w/chon', 'a').write(c.get() + '\\n')); open('/tmp/w/san_sang', 'w').close(); r.mainloop()")
        env = {**os.environ, "DISPLAY": ":57"}
        run = [sp.Popen(["Xvfb", ":57", "-screen", "0", "1000x500x24"], stderr=sp.DEVNULL)]
        time.sleep(0.8)
        run.append(sp.Popen([sys.executable, "-c", app], env=env))
        try:
            for _ in range(50):
                if os.path.exists("/tmp/w/san_sang"):
                    break
                time.sleep(0.1)
            time.sleep(0.3)
            json.dump({"kind": "x11"}, open(gui.CFG, "w"))
            r = sp.run([sys.executable, "/tmp/.hx/gui.py", "/dev/stdin"], input=json.dumps([{"type": "select", "x": 200, "y": 260, "nth": n} for n in (4, 1, 2)] + [{"type": "select", "x": 200, "y": 260, "nth": 0}]),
                               env=env, capture_output=True, text=True)
            self.assertEqual(open("/tmp/w/chon", encoding="utf-8").read().split(), ["bốn", "một", "hai"], r.stdout[:300] + r.stderr[-300:])
            self.assertIn("1-based", r.stdout)
        finally:
            for x in reversed(run):
                x.kill()

    def test_screen_service_that_starts_late(self):
        import gui
        import probe
        n = []

        class Late:
            @staticmethod
            def shot():
                n.append(1)
                if len(n) < 3:
                    raise ConnectionRefusedError("từ chối")
        with unittest.mock.patch.object(gui, "backend", Late), unittest.mock.patch.object(probe.time, "sleep"):
            self.assertEqual(probe.screen({"kind": "x11"}), "")
            self.assertEqual(len(n), 3)
        with unittest.mock.patch.object(gui, "backend", side_effect=OSError("hỏng")), unittest.mock.patch.object(probe.time, "sleep"):
            self.assertIn("hỏng", probe.screen({"kind": "x11"}))

    def test_probe_and_check(self):
        import openpyxl
        os.makedirs("/app/files", exist_ok=True)
        wb = openpyxl.Workbook()
        wb.active.append(["Mã", "Số"])
        wb.create_sheet("Ẩn").sheet_state = "hidden"
        wb.save("/app/files/a.xlsx")
        open("/app/files/b.csv", "wb").write("mã,tên\n1,Đỗ\n".encode("utf-8-sig"))
        open("/tmp/.hx/task.md", "w", encoding="utf-8").write("Đọc /app/files/a.xlsx rồi ghi /app/output/kq.json")
        d = json.loads(self.sh("python3", "/tmp/.hx/probe.py", "/tmp/.hx/task.md")[0])
        self.assertIn("hidden", d["card"])
        self.assertIn("Đỗ", d["card"])
        self.assertEqual((d["gui"], d["web"], d["outputs"]), ("", False, ["/app/output/kq.json"]))
        open("/app/output/kq.json", "w").write("{hỏng")
        open("/app/files/b.csv", "a").write("x")
        open("/app/files/moi.txt", "w").write("x")
        c = json.loads(self.sh("python3", "/tmp/.hx/probe.py", "check")[0])
        self.assertEqual([b.split()[0] for b in c["bad"]], ["INVALID"])                     # hỏng là lỗi; đổi tệp nguồn là sự kiện, đúng sai tùy đề
        self.assertEqual(sorted(b.split()[0] for b in c["changed"]), ["ADDED", "MODIFIED"])
        self.assertEqual(c["sources"], "")
        again = json.loads(self.sh("python3", "/tmp/.hx/probe.py", "check")[0])
        open("/app/files/b.csv", "a").write("y")
        later = json.loads(self.sh("python3", "/tmp/.hx/probe.py", "check", "/tmp/.hx/task.md")[0])
        self.assertEqual(c["digest"], again["digest"])
        self.assertNotEqual(c["digest"], later["digest"])                                    # sửa tiếp trong tệp đã đổi cũng là trạng thái mới
        self.assertIn("changed by the worker, shown in their present state: /app/files/b.csv", later["sources"])

    def test_check_gives_long_extracts_to_the_auditor(self):
        os.makedirs("/app/files", exist_ok=True)
        open("/app/files/dai.csv", "w", encoding="utf-8").write("ma,ten\n" + "".join(f"KH-{i:03d},Tên số {i}\n" for i in range(200)))
        open("/tmp/.hx/task.md", "w", encoding="utf-8").write("Đọc /app/files/dai.csv")
        d = json.loads(self.sh("python3", "/tmp/.hx/probe.py", "/tmp/.hx/task.md")[0])
        self.assertNotIn("KH-150", d["card"])
        c = json.loads(self.sh("python3", "/tmp/.hx/probe.py", "check", "/tmp/.hx/task.md")[0])
        self.assertIn("KH-150", c["sources"])
        self.assertLess(len(c["sources"]), 28000)


if __name__ == "__main__":
    unittest.main()
