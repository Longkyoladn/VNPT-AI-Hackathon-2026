"""Kiểm tra client bằng gateway giả trong bộ nhớ: không mạng, không key thật, không ghi vào sổ thật.

Chạy: python -m unittest experiments/phase2/common/test_gw.py
"""
import asyncio, email.utils, pathlib, random, sys, tempfile, unittest

import httpx

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common import gw
from common.limiter import CircuitOpen, backoff, parse_retry_after

MSG = [{"role": "user", "content": "xin chào"}]


class Fake:
    """Đồng hồ giả và gateway giả. script: danh sách mã trả về theo thứ tự; hết thì theo cửa sổ RPM."""

    def __init__(self, rpm=9, script=(), headers=None, t=1_000_000.0):
        self.t, self.rpm, self.script, self.headers, self.hits, self.live, self.peak, self.win = t, rpm, list(script), headers or {}, [], 0, 0, {}

    def clock(self):
        return self.t

    async def sleep(self, s):
        self.t += max(0, s)
        await asyncio.sleep(0)

    async def handler(self, req):
        assert req.headers["authorization"] == "Bearer key-gia"
        self.live += 1
        self.peak = max(self.peak, self.live)
        await asyncio.sleep(0)
        self.t += 0.4
        self.live -= 1
        self.hits.append(self.t)
        s = self.script.pop(0) if self.script else None
        if s == "timeout":
            raise httpx.ReadTimeout("het gio")
        if s is None:
            w = int(self.t // 60)
            self.win[w] = self.win.get(w, 0) + 1
            s = 200 if self.win[w] <= self.rpm else 429
        if s == 200:
            return httpx.Response(200, json={"choices": [{"message": {"content": "ok"}, "finish_reason": "stop"}], "usage": {"prompt_tokens": 90, "completion_tokens": 10, "total_tokens": 100}})
        return httpx.Response(s, headers=self.headers, json={"error": {"code": str(s), "message": "loi gia"}})


class T(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.real = gw.LEDGER.read_bytes() if gw.LEDGER.exists() else b""

    def tearDown(self):
        self.assertEqual(self.real, gw.LEDGER.read_bytes() if gw.LEDGER.exists() else b"", "so that bi dung toi")

    def g(self, f, exp="X1"):
        return gw.Gateway(exp, transport=httpx.MockTransport(f.handler), key="key-gia", out_dir=self.tmp.name, clock=f.clock, sleep=f.sleep, rng=random.Random(1))

    def st(self, exp=None):
        return gw.stats(exp, gw.ledger_rows(pathlib.Path(self.tmp.name) / gw.LEDGER.name))

    async def test_dung_nhip_khong_bi_429(self):
        f = Fake(rpm=9)
        async with self.g(f) as g:
            R = [await g.call("a", "flash", MSG) for _ in range(150)]
        self.assertTrue(all(r["status"] == 200 for r in R))
        self.assertEqual(self.st(), {"confirmed_usage": 15000, "estimated_uncertain_usage": 0, "rejected_requests": 0, "requests": 150, "successful_requests": 150})

    async def test_gui_song_song_van_tung_request_mot(self):
        f = Fake()
        async with self.g(f) as g:
            await asyncio.gather(*[g.call("a", "flash", MSG) for _ in range(20)])
        self.assertEqual((f.peak, len(f.hits)), (1, 20))
        self.assertGreaterEqual(min(b - a for a, b in zip(f.hits, f.hits[1:])), 6.9)

    async def test_gioi_han_thap_hon_du_kien_thi_tu_gian(self):
        f = Fake(rpm=4)
        async with self.g(f) as g:
            R = [await g.call("a", "flash", MSG) for _ in range(40)]
        self.assertTrue(all(r["status"] == 200 for r in R))
        self.assertLessEqual(self.st()["rejected_requests"], 5)

    async def test_uu_tien_retry_after(self):
        f = Fake(script=[429, 200], headers={"Retry-After": "33"})
        async with self.g(f) as g:
            r = await g.call("a", "flash", MSG)
        self.assertEqual(r["status"], 200)
        self.assertGreaterEqual(f.hits[1] - f.hits[0], 33)

    def test_doc_retry_after(self):
        self.assertEqual(parse_retry_after("12", 0), 12)
        self.assertAlmostEqual(parse_retry_after(email.utils.formatdate(1030, usegmt=True), 1000), 30)
        self.assertIsNone(parse_retry_after("hong", 0))
        self.assertIsNone(parse_retry_after(None, 0))

    def test_backoff_tang_co_nhieu_co_tran(self):
        r = random.Random(0)
        for k, top in ((1, 8), (2, 16), (3, 32), (9, 90)):
            v = [backoff(k, rng=r) for _ in range(200)]
            self.assertTrue(all(top / 2 <= x <= top for x in v))
            self.assertGreater(len(set(v)), 100)

    async def test_429_lien_tiep_thi_ngat(self):
        f = Fake(rpm=0)
        async with self.g(f) as g:
            R = await asyncio.gather(*[g.call("a", "flash", MSG) for _ in range(50)], return_exceptions=True)
        self.assertEqual(len(f.hits), 3, "chi duoc gui 3 lan roi dung")
        self.assertEqual(sum(isinstance(r, CircuitOpen) for r in R), 49)
        s = self.st()
        self.assertEqual((s["confirmed_usage"], s["rejected_requests"]), (0, 3))
        self.assertGreater(s["estimated_uncertain_usage"], 0)
        with self.assertRaises(CircuitOpen):  # tiến trình mới ngay sau đó cũng không được gửi
            self.g(f)
        f.t += gw.COOLDOWN + 1
        async with self.g(f):
            pass

    async def test_503_thoang_qua_thi_hoi_phuc(self):
        f = Fake(script=[503, 503, 200, 200])
        async with self.g(f) as g:
            self.assertEqual((await g.call("a", "flash", MSG))["status"], 200)
            self.assertEqual(g.breaker.fails, 0)

    async def test_400_khong_gui_lai_500_gui_lai_mot_lan(self):
        f = Fake(script=[400, 500, 500, 200])
        async with self.g(f) as g:
            self.assertEqual((await g.call("a", "flash", MSG))["status"], 400)
            self.assertEqual(len(f.hits), 1)
            self.assertEqual((await g.call("a", "flash", MSG))["status"], 500)
            self.assertEqual(len(f.hits), 3)

    async def test_het_gio_tinh_xau_nhat_va_khong_vao_usage_that(self):
        f = Fake(script=["timeout", 200])
        async with self.g(f) as g:
            await g.call("a", "flash", MSG, max_tokens=500)
        s = self.st()
        self.assertEqual(s["confirmed_usage"], 100)
        self.assertGreaterEqual(s["estimated_uncertain_usage"], 500)

    async def test_het_ngan_sach_thi_khong_gui(self):
        f = Fake()
        async with self.g(f) as g:
            g._spent_exp = gw.CAPS["X1"] - 500
            with self.assertRaises(gw.BudgetExceeded):
                await g.call("a", "flash", MSG, max_tokens=600)
            self.assertEqual(len(f.hits), 0)
            self.assertEqual((await g.call("a", "flash", MSG, max_tokens=50))["status"], 200)

    async def test_huy_giua_chung_van_ghi_so(self):
        f = Fake()

        async def treo(req):
            f.hits.append(f.t)
            await asyncio.Event().wait()
        g = gw.Gateway("X1", transport=httpx.MockTransport(treo), key="key-gia", out_dir=self.tmp.name, clock=f.clock, sleep=f.sleep)
        t = asyncio.create_task(g.call("a", "flash", MSG))
        while not f.hits:
            await asyncio.sleep(0)
        t.cancel()
        with self.assertRaises(asyncio.CancelledError):
            await t
        await g.http.aclose()
        self.assertEqual((self.st()["requests"], self.st()["confirmed_usage"]), (1, 0))
        self.assertGreater(self.st()["estimated_uncertain_usage"], 1000)


if __name__ == "__main__":
    unittest.main()
