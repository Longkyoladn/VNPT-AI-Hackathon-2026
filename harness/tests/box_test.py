"""Kiểm thử các helper chạy trong container (cần Linux, poppler, ImageMagick của image nền):
docker run --rm --network none -v <harness>:/h:ro <env-base> bash /h/tests/box_test.sh"""
import json
import os
import subprocess as sp
import sys
import threading
import unittest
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
        if u.path == "/tai-len":
            return self.send('<form method="post" enctype="multipart/form-data"><input name="ten"><input type="file" name="tep"><button>Gửi</button></form>')
        if u.path.startswith("/files/"):
            return self.send(b"noi dung", kind="text/plain")
        self.send("không có", 404)

    def do_POST(self):
        b = self.rfile.read(int(self.headers["Content-Length"]))
        HITS.append(("POST", self.path, b))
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
        self.assertEqual([("error" in r) for r in rows], [False, False, True, False, True, False])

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
        self.assertEqual(sorted(b.split()[0] for b in c["bad"]), ["ADDED", "INVALID", "MODIFIED"])
        self.assertEqual(c["sources"], "")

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
