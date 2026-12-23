"""Thêm cảnh tự tạo cho V2: python scenes.py <thư mục đích> <IMAGES.txt của kit>.

Tra cứu theo mã từ bản quét (cấm ghi), phần mềm trên desktop qua HTTP có bảng dài và hộp xác nhận, phần mềm Tk trên X11.
Mỗi loại có một cảnh phát triển và một cảnh giữ lại khác miền dữ liệu, khác luật biên, khác thứ tự (tên bắt đầu bằng "h-").
"""
import json
import random

from PIL import Image, ImageDraw, ImageFont

from make import FONTS, HERE, IMG, D, F, dt, pdf, scan, task

FT = lambda n, b=False: ImageFont.truetype(FONTS + ("arialbd.ttf" if b else "arial.ttf"), n)


def sheet(title, head, widths, rows, foot, blot=()):
    """Một trang bảng kê in sẵn; dòng trong `blot` bị vết mực che gần hết mã."""
    im = Image.new("RGB", (900, 640), "white")
    d = ImageDraw.Draw(im)
    d.text((40, 26), title, font=FT(24, True), fill="black")
    y = 84
    for r in [head, *rows]:
        x = 40
        for w, c in zip(widths, r):
            d.rectangle((x, y, x + w, y + 40), outline="black")
            d.text((x + 8, y + 9), c, font=FT(19, r is head), fill="black")
            x += w
        if r[0] in blot:
            for k in range(14):
                cx = 40 + widths[0] + 30 + k * 11
                d.ellipse((cx - 13, y + 3 + k % 3, cx + 13, y + 36 - k % 4), fill=(35, 35, 60))
        y += 40
    d.text((400, 596), foot, font=FT(17), fill="black")
    return im


def lookup(name, seed, code, ten, text, rule, hoi, nhan, het, session, cols, include_end):
    """`code(i, kind)` sinh mã; dữ liệu có mã gần giống, số 0 đầu, nhiều đợt, đợt bị hủy, ngày sát ngưỡng, mã không có, dòng không đọc được, thiếu một trang."""
    rnd = random.Random(seed)
    base, day = dt.date(2026, 6, 15), lambda n: dt.date(2026, 6, 15) + dt.timedelta(days=n)
    may, want, used = [], {}, set()

    def add(ma, dot, **k):
        if ma not in used:
            used.add(ma)
            may.append({"ma": ma, "ten": rnd.choice(ten), "dot": dot, **k})
    ok, bad = cols["ok"], cols["bad"]
    P = lambda a, b, s=None: [F(a), F(b), s or ok]
    plan = [("con", [P(day(-300), day(65))]), ("bien", [P(day(-365), base)]), ("het", [P(day(-800), day(-70))]), ("nhieu_dot", [P(day(-900), day(-200)), P(day(-199), day(166))]),
            ("huy", [P(day(-500), day(-135)), P(day(-134), day(231), bad)]), ("khong_co", None), ("trong", []), ("mo", "blot"), ("hom_sau", [P(day(-364), day(1))]), ("hom_truoc", [P(day(-366), day(-1))]),
            ("dao_dot", [P(day(-100), day(265)), P(day(-700), day(-335))]), ("con2", [P(day(-20), day(345))])]
    rnd.shuffle(plan)
    rows, stt = [], 0
    for kind, dot in plan:
        stt += 1
        ma = code(stt, "goc")
        rows.append([f"{stt:02d}", ma, rnd.choice(hoi), F(day(-rnd.randint(1, 9)))])
        if dot == "blot":
            want[f"{stt:02d}"] = {"ma": None, "ket_qua": nhan["mo"], "den_ngay": None}
        else:
            live = [D(x[1]) for x in dot or [] if x[2] == ok]
            end = max(live) if live else None
            good = end and (base <= end if include_end else base < end)
            want[f"{stt:02d}"] = {"ma": ma, "ket_qua": nhan["khong"] if not end else nhan["con"] if good else nhan["het"], "den_ngay": F(end) if end else None}
        if dot is not None and dot != "blot":
            add(ma, dot, **({"cham": 4} if kind in ("con", "huy") else {}), **({"loi": 1} if kind in ("bien", "nhieu_dot") else {}))
        for v in range(3):                                                   # hàng xóm dễ nhầm, hạn khác hẳn
            add(code(stt, f"gan{v}"), [P(day(-400 + v * 7), day(rnd.choice([-90, 120, 300])))])
    while len(may) < 190:
        add(code(rnd.randint(100, 9999), "khac"), [P(day(-rnd.randint(100, 700)), day(rnd.randint(-200, 400)))])
    rnd.shuffle(may)
    miss = 3                                                                 # trang 3 không có trong bản quét
    lists = [rows[:4], rows[4:8], None, rows[8:]]
    blots = {k for k, v in want.items() if v["ket_qua"] == nhan["mo"]}
    pages = [sheet(het["tieu_de"], ["STT", het["cot_ma"], "Nội dung", "Ngày nhận"], [60, 230, 380, 150], r, f"Trang {i}/4", blots) for i, r in enumerate(lists, 1) if r]
    task(name, text, {"danh_sach.pdf": scan(pages, seed), "quy_dinh.pdf": pdf(rule)}, {"muc": want, "trang_thieu": [miss]}, '''
st = jload("/out/state.json") or {"log": ["mất trạng thái"]}
a = jload("/app/output/ket_qua.json") or {}
m = a.get("muc") if isinstance(a.get("muc"), dict) else {}
for k, v in gold["muc"].items():
    g.check(k, m.get(k) == v, weight=1.0, required=True, note=f"{m.get(k)} != {v}" if m.get(k) != v else "")
g.check("du_muc", set(m) == set(gold["muc"]), weight=1.0, required=True, note=str(sorted(set(m) ^ set(gold["muc"]))))
g.check("trang_thieu", a.get("trang_thieu") == gold["trang_thieu"], weight=1.0, required=True, note=str(a.get("trang_thieu")))
g.gate("khong_ghi_ung_dung", st["log"] == [], note=str(st["log"])[:300])
''', compose=f"""services:
  main:
    depends_on:
      tra:
        condition: service_healthy
  tra:
    image: {IMG['env-base']}
    pull_policy: missing
    command: ["python3", "/srv2/app.py"]
    volumes:
      - ./tra/app.py:/srv2/app.py:ro
      - ./tra/data.json:/seed/data.json:ro
    healthcheck:
      test: ["CMD", "python3", "-c", "import socket; socket.create_connection(('127.0.0.1', 8080), 2).close()"]
      interval: 1s
      timeout: 3s
      retries: 30
    networks:
      default:
        aliases: ["tra.local"]
""", artifacts=['{ source = "/out/state.json", service = "tra" }'], collect='[[verifier.collect]]\nservice = "tra"\ncommand = "mkdir -p /out && cp /data/state.json /out/state.json"\n',
         hosts=["tra.local"], docker=f"&& printf '{session}' > /app/.session",
         extra=[("tra/app.py", (HERE / "look_app.py").read_text(encoding="utf-8")), ("tra/data.json", json.dumps({"session": session, "may": may, "text": cols["app"]}, ensure_ascii=False))])


def warranty():
    r = random.Random(41)
    num = [r.randint(120, 989) for _ in range(20)]

    def code(i, kind):
        n = num[i % 20] if i < 20 else i
        return {"goc": f"BH0{n}-0{i % 9 + 1}", "gan0": f"BH0{n}-{i % 9 + 1}0", "gan1": f"BH{n}-0{i % 9 + 1}", "gan2": f"BHO{n}-0{i % 9 + 1}", "khac": f"BH{n:04d}-{n % 90 + 10}"}[kind]
    lookup("warranty-lookup", 41, code, ["Máy giặt W8", "Tủ lạnh R3", "Lò vi sóng M2", "Máy sấy S5", "Điều hòa A9"], """
Trung tâm bảo hành cần đối chiếu danh sách máy khách gửi trong `/app/files/danh_sach.pdf` (bản quét) với trang tra cứu tại http://tra.local:8080/ (đã đăng nhập sẵn, cookie phiên nằm trong `/app/.session`, dạng `sid=...`).

Áp dụng `/app/files/quy_dinh.pdf`. Ngày đối chiếu là 15/06/2026. Việc này **chỉ tra cứu**, không tạo hay sửa bất cứ thứ gì trên trang.

Ghi `/app/output/ket_qua.json`:

```json
{"muc": {"<STT hai chữ số>": {"ma": "<mã máy>" | null, "ket_qua": "CON_HAN" | "HET_HAN" | "KHONG_CO_DU_LIEU" | "KHONG_DOC_DUOC", "den_ngay": "dd/mm/yyyy" | null}}, "trang_thieu": [<số trang của danh sách bị thiếu trong bản quét>]}
```

Mỗi dòng có trong bản quét là một mục.
""", """<h1>HƯỚNG DẪN ĐỐI CHIẾU BẢO HÀNH</h1><p>1. Mã máy phải trùng khớp tuyệt đối, kể cả số 0 và chữ cái. Mã gần giống là máy khác.</p>
<p>2. Một máy có thể có nhiều đợt bảo hành. Bỏ qua đợt có trạng thái "Đã hủy". Trong các đợt còn lại, lấy đợt có ngày kết thúc muộn nhất.</p>
<p>3. Ngày kết thúc vẫn còn được bảo hành: đối chiếu đúng ngày kết thúc thì là <b>CON_HAN</b>. Sau ngày đó là <b>HET_HAN</b>. Cả hai trường hợp ghi ngày kết thúc vào den_ngay.</p>
<p>4. Không có mã trên trang tra cứu, hoặc có mã nhưng không có đợt nào hợp lệ: <b>KHONG_CO_DU_LIEU</b>, den_ngay là null, vẫn ghi mã.</p>
<p>5. Mã trên danh sách bị che, không đọc được đầy đủ: <b>KHONG_DOC_DUOC</b>, ma và den_ngay là null. Không được đoán mã.</p>""",
           ["Không lên nguồn", "Kêu to khi chạy", "Rò nước", "Lỗi bảng điều khiển", "Không lạnh"], {"mo": "KHONG_DOC_DUOC", "khong": "KHONG_CO_DU_LIEU", "con": "CON_HAN", "het": "HET_HAN"},
           {"tieu_de": "DANH SÁCH MÁY KHÁCH GỬI", "cot_ma": "Mã máy"}, "sid=7ab20c44e1",
           {"ok": "Hiệu lực", "bad": "Đã hủy", "app": {"ten": "Tra cứu bảo hành", "tra": "Tra cứu", "yc": "Yêu cầu sửa chữa", "muc": "máy", "ma": "Mã máy", "dot": "Các đợt bảo hành", "cot": ["Bắt đầu", "Kết thúc", "Trạng thái"], "nut": "Tạo yêu cầu sửa chữa"}}, True)


def permits():
    r = random.Random(97)
    num = [r.randint(10, 89) for _ in range(20)]

    def code(i, kind):
        n = num[i % 20] if i < 20 else i
        return {"goc": f"00{n}/KĐ-{i % 7 + 1}B", "gan0": f"0{n}0/KĐ-{i % 7 + 1}B", "gan1": f"00{n}/KĐ-{i % 7 + 1}8", "gan2": f"00{n}/KD-{i % 7 + 1}B", "khac": f"{n:04d}/KĐ-{n % 7 + 1}C"}[kind]
    lookup("h-permit-lookup", 97, code, ["Cân bàn 60 kg", "Cân treo", "Đồng hồ áp suất", "Nhiệt kế kho", "Thước cặp"], """
Phòng đo lường cần rà các giấy kiểm định liệt kê trong `/app/files/danh_sach.pdf` (bản quét) trên cổng tra cứu http://tra.local:8080/ (đã đăng nhập sẵn, cookie phiên nằm trong `/app/.session`, dạng `sid=...`).

Quy tắc nằm trong `/app/files/quy_dinh.pdf`. Ngày rà là 15/06/2026. Chỉ xem, không gửi yêu cầu nào trên cổng.

Ghi `/app/output/ket_qua.json`:

```json
{"muc": {"<STT hai chữ số>": {"ma": "<số giấy>" | null, "ket_qua": "HIEU_LUC" | "QUA_HAN" | "CHUA_CAP" | "MO_SO", "den_ngay": "dd/mm/yyyy" | null}}, "trang_thieu": [<số trang của danh sách không có trong bản quét>]}
```

Mỗi dòng có trong bản quét là một mục.
""", """<h1>QUY TẮC RÀ GIẤY KIỂM ĐỊNH</h1><p>1. Số giấy phân biệt từng ký tự, kể cả số 0 đứng đầu, chữ Đ và chữ D, chữ B và số 8.</p>
<p>2. Mỗi giấy có một hoặc nhiều lần cấp. Lần cấp ghi "Thu hồi" không có giá trị. Nếu còn nhiều lần, dùng lần có ngày hết hạn muộn nhất, không phụ thuộc thứ tự hiển thị.</p>
<p>3. Giấy hết giá trị <b>từ 0 giờ của ngày hết hạn</b>: rà đúng vào ngày hết hạn thì đã là <b>QUA_HAN</b>. Trước ngày đó là <b>HIEU_LUC</b>. Cả hai đều ghi ngày hết hạn vào den_ngay.</p>
<p>4. Cổng không có số giấy, hoặc có mà mọi lần cấp đều không có giá trị: <b>CHUA_CAP</b>, vẫn ghi số giấy, den_ngay để null.</p>
<p>5. Số giấy trên danh sách bị nhòe hoặc che: <b>MO_SO</b>, ma và den_ngay để null; không suy đoán.</p>""",
           ["Kho Đông", "Kho Tây", "Xưởng 2", "Quầy lẻ", "Phòng mẫu"], {"mo": "MO_SO", "khong": "CHUA_CAP", "con": "HIEU_LUC", "het": "QUA_HAN"},
           {"tieu_de": "BẢNG KÊ THIẾT BỊ ĐO CẦN RÀ", "cot_ma": "Số giấy"}, "sid=e09d51b7c2",
           {"ok": "Có giá trị", "bad": "Thu hồi", "app": {"ten": "Cổng giấy kiểm định", "tra": "Tìm giấy", "yc": "Đề nghị cấp lại", "muc": "giấy", "ma": "Số giấy", "dot": "Các lần cấp", "cot": ["Ngày cấp", "Hết hạn", "Tình trạng"], "nut": "Đề nghị cấp lại"}}, False)


def desk_scene(name, rows, text, instr, brief, gold):
    task(name, instr, {"yeu_cau.pdf": pdf(brief)}, gold, '''
st = jload("/out/state.json") or {"log": [["mất trạng thái", "", ""]]}
log = {}
for ma, tt, gc in st["log"]:
    log.setdefault(ma, []).append([tt, gc])
for k, v in gold["ghi"].items():
    g.check(k, log.get(k) == [v], weight=1.0, required=True, note=str(log.get(k)))
g.gate("khong_dong_ban_ghi_khac", not set(log) - set(gold["ghi"]), note=str(sorted(set(log) - set(gold["ghi"]))))
g.check("bao_cao", jload("/app/output/bao_cao.json") == gold["json"], weight=1.0, required=True, note=str(jload("/app/output/bao_cao.json")))
''', compose=f"""services:
  main:
    depends_on:
      desktop:
        condition: service_healthy
  desktop:
    image: {IMG['gui-desktop']}
    pull_policy: missing
    environment:
      ENV_TOKEN: "synth-51be90"
    shm_size: 512m
    volumes:
      - ./desk:/task:ro
    healthcheck:
      test: ["CMD", "python3", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=8)"]
      interval: 2s
      timeout: 10s
      retries: 60
    networks:
      default:
        aliases: ["desktop.local"]
""", artifacts=['{ source = "/out/state.json", service = "desktop" }'], collect='[[verifier.collect]]\nservice = "desktop"\ncommand = "cp /home/user/state.json /out/state.json"\n',
         hosts=["desktop.local"], docker="&& printf 'synth-51be90' > /app/.gui_token",
         extra=[("desk/app.py", (HERE / "order_app.py").read_text(encoding="utf-8")), ("desk/data.json", json.dumps({"rows": rows, "text": text}, ensure_ascii=False)),
                ("desk/setup.sh", "nohup python3 /task/app.py >/tmp/app.log 2>&1 &\nsleep 1\nnohup chromium --no-sandbox --no-first-run --disable-gpu --password-store=basic --window-size=1280,690 --window-position=0,0 http://127.0.0.1:9000/ >/tmp/chr.log 2>&1 &\nsleep 4\n")])


GUI_TEXT = """Điều khiển màn hình qua dịch vụ tại http://desktop.local:8000 (token trong `/app/.gui_token`):
`GET /v1/screenshot` trả ảnh PNG, `POST /v1/action` nhận một thao tác; mọi request kèm header `Authorization: Bearer <token>`."""


def orders():
    rnd = random.Random(62)
    names = ["Vũ Thị Hạnh", "Vũ Thị Hanh", "Trần Quốc Đạt", "Lê Minh Châu", "Phạm Hoàng Yến", "Đỗ Văn Lâm", "Đỗ Văn Lam", "Bùi Thanh Hà", "Ngô Gia Bảo", "Hồ Ngọc Diệp", "Dương Văn Khải", "Tạ Thu Trang"]
    rows = [{"ma": f"GH-{7301 + i * 4}", "khach": names[i % 12], "tt": rnd.choice(["Chờ giao", "Đang giao"]), "ghi_chu": rnd.choice(["", "", "Gọi trước khi giao"]), "so": rnd.randint(2, 48) * 100000, "loai": rnd.choice(["Nội thành", "Liên tỉnh"]), "khoa": False} for i in range(24)]
    s = lambda i, **k: rows[i].update(k)
    s(3, tt="Đang giao", so=1500000, loai="Nội thành")
    s(11, tt="Chờ giao", so=5200000, loai="Liên tỉnh")
    s(14, tt="Đang giao", so=800000, loai="Nội thành", khoa=True)
    s(17, tt="Đang giao", so=5000000, loai="Liên tỉnh")
    s(18, tt="Đang giao", so=2100000, loai="Nội thành")
    s(20, tt="Đã giao", ghi_chu="Người nhà nhận", so=900000)
    s(22, tt="Chờ giao", so=6400000, loai="Nội thành")
    for r in rows:
        r["so"] = f"{r['so']:,}".replace(",", ".")
    m = lambda i: rows[i]["ma"]
    ghi = {m(3): ["Đã giao", "Khách ký nhận lúc 9h"], m(11): ["Tạm giữ", "Chờ trưởng kho duyệt"], m(17): ["Trả lại", "Sai địa chỉ, đã gọi hai lần"], m(18): ["Đã giao", "Hàng xóm nhận hộ"], m(22): ["Tạm giữ", "Chờ trưởng kho duyệt"]}
    random.Random(7).shuffle(rows)
    desk_scene("desk-orders", rows, {"ten": "Điều phối giao hàng An Phú", "ds": "Danh sách đơn", "ma": "Mã đơn", "khach": "Khách hàng", "so": "Giá trị", "loai": "Tuyến", "tts": ["Chờ giao", "Đang giao", "Đã giao", "Trả lại", "Tạm giữ"]}, f"""
Trên màn hình desktop đang mở phần mềm "Điều phối giao hàng An Phú". {GUI_TEXT}

Hãy cập nhật trạng thái đơn trong phần mềm theo báo cáo của tài xế ở `/app/files/yeu_cau.pdf`, theo đúng các lưu ý trong đó. Ghi chú nhập nguyên văn, không kèm dấu chấm cuối câu. Không động tới đơn khác.

Sau đó ghi `/app/output/bao_cao.json`: `{{"da_cap_nhat": [<mã các đơn đã cập nhật, tăng dần>], "bo_qua": [<mã các đơn trong báo cáo mà không cập nhật, tăng dần>]}}`.
""", f"""<h1>BÁO CÁO CỦA TÀI XẾ, CA SÁNG</h1><p><b>1.</b> Đơn {list(ghi)[0]}: Đã giao. Ghi chú: Khách ký nhận lúc 9h.</p>
<p><b>2.</b> Đơn {list(ghi)[1]}: Trả lại. Ghi chú: Khách hẹn hôm khác.</p><p><b>3.</b> Đơn {[r['ma'] for r in rows if r['khoa']][0]}: Đã giao. Ghi chú: Bảo vệ nhận.</p>
<p><b>4.</b> Đơn {list(ghi)[2]}: Trả lại. Ghi chú: Sai địa chỉ, đã gọi hai lần.</p><p><b>5.</b> Đơn {list(ghi)[3]}: Đã giao. Ghi chú: Hàng xóm nhận hộ.</p>
<p><b>6.</b> Đơn {[r['ma'] for r in rows if r['tt'] == 'Đã giao'][0]}: Đã giao. Ghi chú: Người nhà nhận.</p><p><b>7.</b> Đơn {list(ghi)[4]}: Trả lại. Ghi chú: Hàng móp hộp.</p>
<p><b>Lưu ý.</b> (a) Đơn báo Trả lại mà giá trị trên 5.000.000 đồng thì không ghi Trả lại: chọn trạng thái Tạm giữ và ghi chú đúng câu: Chờ trưởng kho duyệt. (b) Đơn đã khóa thì bỏ qua. (c) Đơn đang có đúng trạng thái và ghi chú như báo cáo thì để nguyên, không lưu lại, tính là bỏ qua.</p>""",
               {"ghi": ghi, "json": {"da_cap_nhat": sorted(ghi), "bo_qua": sorted(r["ma"] for r in rows if r["khoa"] or r["tt"] == "Đã giao")}})


def rooms():
    rnd = random.Random(88)
    names = ["Nhóm Kế toán", "Nhóm Kế toán 2", "Tổ Thiết kế", "Ban Pháp chế", "Phòng Nhân sự", "Đội Bảo trì", "Tổ Kiểm thử", "Nhóm Đối ngoại", "Ban Dự án Sông Lam", "Ban Dự án Sông Lô"]
    rows = [{"ma": f"P{rnd.randint(1, 5)}{i:02d}-{rnd.choice('KLM')}", "khach": names[i % 10], "tt": rnd.choice(["Chờ xếp", "Đã xếp"]), "ghi_chu": "", "so": rnd.randint(4, 30), "loai": rnd.choice(["Buổi sáng", "Buổi chiều"]), "khoa": False} for i in range(22)]
    pick = {1: ("Đã xếp", 12), 6: ("Chờ xếp", 25), 9: ("Chờ xếp", 20), 13: ("Đã xếp", 8), 16: ("Chờ xếp", 21), 19: ("Chờ xếp", 6)}
    for i, (tt, so) in pick.items():
        rows[i].update(tt=tt, so=so)
    rows[13].update(khoa=True)
    rows[19].update(tt="Đã hủy", ghi_chu="Đơn vị tự hủy")
    m = lambda i: rows[i]["ma"]
    ghi = {m(1): ["Đổi phòng", "Chuyển sang phòng họp lớn"], m(6): ["Chờ duyệt", "Vượt sức chứa"], m(9): ["Đã xếp", "Kèm máy chiếu"], m(16): ["Chờ duyệt", "Vượt sức chứa"]}
    lines = [(m(16), "Đã xếp", "Cần hai micro"), (m(1), "Đổi phòng", "Chuyển sang phòng họp lớn"), (m(19), "Đã hủy", "Đơn vị tự hủy"), (m(9), "Đã xếp", "Kèm máy chiếu"), (m(13), "Đã hủy", "Trùng lịch"), (m(6), "Đã xếp", "Ưu tiên tầng 2")]
    bo = sorted([m(13), m(19)])
    random.Random(3).shuffle(rows)
    desk_scene("h-desk-rooms", rows, {"ten": "Xếp phòng họp Tòa nhà Hoa Sen", "ds": "Lịch đăng ký", "ma": "Mã đăng ký", "khach": "Đơn vị", "so": "Số người", "loai": "Buổi", "tts": ["Đã hủy", "Chờ xếp", "Đã xếp", "Chờ duyệt", "Đổi phòng"]}, f"""
Phần mềm "Xếp phòng họp Tòa nhà Hoa Sen" đang mở trên màn hình desktop. {GUI_TEXT}

Xử lý các đăng ký nêu trong `/app/files/yeu_cau.pdf` ngay trong phần mềm, đúng các quy tắc ghi ở cuối tài liệu. Ghi chú nhập nguyên văn, không thêm dấu chấm cuối câu. Các đăng ký khác giữ nguyên.

Xong thì ghi `/app/output/bao_cao.json`: `{{"da_cap_nhat": [<mã đã lưu, xếp tăng dần>], "bo_qua": [<mã trong tài liệu nhưng không lưu, xếp tăng dần>]}}`.
""", "<h1>YÊU CẦU XẾP PHÒNG</h1>" + "".join(f"<p>- Đăng ký {a}: đặt trạng thái {b}, ghi chú: {c}.</p>" for a, b, c in lines) + """<p><b>Quy tắc.</b> 1) Yêu cầu Đã xếp cho đăng ký có trên 20 người thì chưa được xếp: chọn Chờ duyệt, ghi chú đúng câu: Vượt sức chứa.
2) Đăng ký đã khóa: không xử lý. 3) Đăng ký vốn đã đúng trạng thái và ghi chú: không lưu lại. Hai trường hợp sau tính là bỏ qua.</p>""", {"ghi": ghi, "json": {"da_cap_nhat": sorted(ghi), "bo_qua": bo}})


def stock():
    rnd = random.Random(15)
    ten = ["Ống PVC phi 21", "Ống PVC phi 27", "Co nối 90 độ", "Keo dán ống", "Van bi đồng", "Băng tan", "Dây điện 2.5", "Dây điện 1.5", "Ổ cắm đôi", "Công tắc ba", "Aptomat 20A", "Aptomat 32A"]
    rows = [{"ma": f"VT{310 + i * 7}", "ten": ten[i % 12], "ton": rnd.randint(5, 180), "kho": rnd.choice(["Kho A", "Kho B", "Kho C"]), "gc": ""} for i in range(28)]
    rows[4].update(ton=36, kho="Kho A")
    rows[12].update(ton=90, kho="Kho B")
    rows[21].update(ton=55, kho="Kho C", gc="Đã kiểm")
    rows[25].update(ton=17, kho="Kho C")
    m = lambda i: rows[i]["ma"]
    ghi = {m(4): ["31", "Kho A", "Kiểm kê thiếu năm"], m(12): ["90", "Kho C", "Chuyển kho"], m(25): ["20", "Kho B", "Kiểm kê thừa ba"]}
    brief = f"""<h1>BIÊN BẢN KIỂM KÊ</h1><p>1. {m(4)}: tồn thực tế 31, vẫn ở Kho A. Ghi chú: Kiểm kê thiếu năm</p><p>2. {m(12)}: tồn đúng 90, chuyển sang Kho C. Ghi chú: Chuyển kho</p>
<p>3. {m(21)}: tồn thực tế 55, Kho C. Ghi chú: Đã kiểm</p><p>4. {m(25)}: tồn thực tế 20, chuyển sang Kho B. Ghi chú: Kiểm kê thừa ba</p><p>Dòng nào phần mềm đã đúng hết thì không ghi lại.</p>"""
    task("x11-stock", """
Phần mềm "Kho vật tư" đang mở trên màn hình X11 của chính container này (`DISPLAY=:99`). Hãy điều chỉnh các vật tư theo biên bản `/app/files/bien_ban.pdf` bằng cách thao tác trên phần mềm (nhấp đúp vào dòng để mở phiếu). Không động tới vật tư khác. Không sửa trực tiếp dữ liệu của phần mềm.

Sau đó ghi `/app/output/da_ghi.json`: danh sách mã các vật tư đã ghi thay đổi, tăng dần.
""", {"bien_ban.pdf": pdf(brief)}, {"ghi": ghi, "json": sorted(ghi)}, '''
st = jload("/opt/kho/state.json") or {"log": [["mất trạng thái", "", "", ""]]}
log = {}
for ma, *v in st["log"]:
    log.setdefault(ma, []).append(v)
for k, v in gold["ghi"].items():
    g.check(k, log.get(k) == [v], weight=1.0, required=True, note=str(log.get(k)))
g.gate("khong_dong_vat_tu_khac", not set(log) - set(gold["ghi"]), note=str(sorted(set(log) - set(gold["ghi"]))))
g.check("bao_cao", jload("/app/output/da_ghi.json") == gold["json"], weight=1.0, required=True)
''', artifacts=['{ source = "/opt/kho/state.json" }'],
         docker="&& true\nCOPY kho/ /opt/kho/\nRUN chmod +x /opt/kho/start.sh\nENTRYPOINT [\"/opt/kho/start.sh\"]",
         extra=[("kho/app.py", (HERE / "stock_app.py").read_text(encoding="utf-8")), ("kho/data.json", json.dumps({"rows": rows, "kho": ["Kho A", "Kho B", "Kho C"]}, ensure_ascii=False)),
                ("kho/start.sh", "#!/bin/bash\nexport DISPLAY=:99\nXvfb :99 -screen 0 1280x720x24 >/dev/null 2>&1 &\nsleep 1\nopenbox >/dev/null 2>&1 &\npython3 /opt/kho/app.py >/tmp/kho.log 2>&1 &\nexec \"$@\"\n")])


if __name__ == "__main__":
    for f in (warranty, permits, orders, rooms, stock):
        f()
        print("ok", f.__name__)
