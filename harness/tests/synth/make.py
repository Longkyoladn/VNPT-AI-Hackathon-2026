"""Sinh đề tổng hợp để thử harness: python make.py <thư mục đích> <IMAGES.txt của kit>.

Đề, dữ liệu, trang web và bộ chấm đều tự viết, không lấy từ bộ đề của BTC. Đáp án tính từ dữ liệu gốc trước khi vẽ ra tài liệu.
Cần pymupdf, pillow, openpyxl, python-docx trên máy phát triển (không phải thư viện của harness).
"""
import csv
import datetime as dt
import io
import json
import random
import shutil
import sys
from pathlib import Path

import docx
import openpyxl
import pymupdf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).parent
OUT, IMAGES = Path(sys.argv[1]), Path(sys.argv[2]).read_text(encoding="utf-8")
IMG = {n: next(l.strip() for l in IMAGES.splitlines() if f"track2-{n}@" in l) for n in ("env-base", "verifier-base", "gui-desktop")}
FONTS = "C:/Windows/Fonts/"
D = lambda s: dt.date(*map(int, reversed(s.split("/"))))
F = lambda d: d.strftime("%d/%m/%Y")
VND = lambda n: f"{n:,}".replace(",", ".")

HEAD = '''import json, os
from btc_checks import Grader
gold = json.load(open("/tests/gold.json", encoding="utf-8"))
g = Grader()
def jload(p):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return None
'''


def task(name, instruction, files, gold, grade, compose="", artifacts=(), collect="", hosts=(), docker="", extra=()):
    d = OUT / name
    shutil.rmtree(d, ignore_errors=True)
    for sub in ("environment/files", "tests"):
        (d / sub).mkdir(parents=True)
    for k, v in files.items():
        p = d / "environment" / "files" / k
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(v if isinstance(v, bytes) else v.encode("utf-8"))
    for k, v in extra:
        p = d / "environment" / k
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(v if isinstance(v, bytes) else v.encode("utf-8"))
    w = lambda p, s: (d / p).write_text(s, encoding="utf-8", newline="\n")
    w("instruction.md", instruction.strip() + "\n")
    art = "".join("  " + a + ",\n" for a in ('{ source = "/app/output" }', '{ source = "/app/files" }', *artifacts))
    hs = json.dumps([*hosts, "pypi.org", "files.pythonhosted.org", "deb.debian.org"])
    w("task.toml", f'schema_version = "1.4"\nartifacts = [\n{art}]\n[task]\nname = "synth/{name}"\nversion = "0.1.0"\n[agent]\ntimeout_sec = 600.0\n[environment]\nbuild_timeout_sec = 600.0\n'
                   f'network_mode = "allowlist"\nallowed_hosts = {hs}\n[verifier]\ntimeout_sec = 120.0\nenvironment_mode = "separate"\nnetwork_mode = "no-network"\n{collect}')
    w("environment/Dockerfile", f"FROM {IMG['env-base']}\nCOPY files/ /app/files/\nRUN mkdir -p /app/output {docker}\n")
    if compose:
        w("environment/docker-compose.yaml", compose)
    w("tests/Dockerfile", f"FROM {IMG['verifier-base']}\nCOPY . /tests/\n")
    w("tests/test.sh", "#!/bin/bash\npython3 /tests/grade.py\n")
    w("tests/gold.json", json.dumps(gold, ensure_ascii=False, indent=1))
    w("tests/grade.py", HEAD + grade.strip() + "\ng.write()\n")


def pdf(html, css="body{font-family:sans-serif;font-size:11pt;line-height:1.45} h1{font-size:15pt;text-align:center} h2{font-size:12pt}"):
    """PDF có lớp chữ, tự ngắt trang."""
    b = io.BytesIO()
    st, w = pymupdf.Story(html=html, user_css=css), pymupdf.DocumentWriter(b)
    box, more = pymupdf.paper_rect("a4"), 1
    while more:
        dev = w.begin_page(box)
        more, _ = st.place(box + (56, 56, -56, -56))
        st.draw(dev)
        w.end_page()
    w.close()
    return b.getvalue()


def scan(pages, seed=1, dpi=110):
    """Ghép các ảnh trang thành PDF chỉ có ảnh, hơi nghiêng, nhòe và có nhiễu như máy quét."""
    rnd, doc = random.Random(seed), pymupdf.open()
    for im in pages:
        im = im.convert("RGB").rotate(rnd.uniform(-0.9, 0.9), fillcolor="white", resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(0.5))
        px = im.load()
        for _ in range(900):
            v = rnd.randint(90, 200)
            px[rnd.randrange(im.width), rnd.randrange(im.height)] = (v, v, v)
        b = io.BytesIO()
        im.save(b, "JPEG", quality=72)
        p = doc.new_page(width=im.width * 72 / dpi, height=im.height * 72 / dpi)
        p.insert_image(p.rect, stream=b.getvalue())
    return doc.tobytes()


def rasters(data, dpi=110):
    return [Image.frombytes("RGB", (x.width, x.height), x.samples) for x in (p.get_pixmap(dpi=dpi) for p in pymupdf.open(stream=data, filetype="pdf"))]


# ---- 1. web: duyệt đơn mượn thiết bị theo quy định và thông báo bổ sung (scan) ------------------------------------------
def lab():
    tb = {f"TB-{i:02d}": {"ten": n, "nhom": g, "gia": v} for i, (n, g, v) in enumerate([
        ("Máy hiện sóng 200MHz", "A", 18500000), ("Máy phát xung", "A", 9200000), ("Đồng hồ vạn năng", "B", 1450000), ("Nguồn một chiều 30V", "B", 3900000), ("Trạm hàn", "B", 2750000),
        ("Máy phân tích phổ", "A", 86000000), ("Bộ nạp vi điều khiển", "B", 650000), ("Camera nhiệt", "B", 21400000), ("Máy đo LCR", "B", 12800000), ("Tải điện tử", "B", 7300000),
        ("Kính hiển vi điện tử cầm tay", "B", 5100000), ("Bộ thu thập dữ liệu", "A", 14600000)], 1)}
    loai = ["Sinh viên năm thứ nhất", "Sinh viên năm thứ hai", "Sinh viên năm thứ ba", "Sinh viên năm thứ tư", "Giảng viên"]
    ng = {}
    for i, (t, l, dv, ls) in enumerate([
        ("Vũ Hà An", 0, "K70 Điện tử", []), ("Lê Quốc Bảo", 1, "K69 Điện tử", [["TB-03", "12/02/2026", "12/02/2026"]]), ("Trịnh Gia Cát", 2, "K68 Tự động hóa", [["TB-07", "10/03/2026", ""]]),
        ("Phan Duy", 2, "K68 Điện tử", [["TB-05", "28/02/2026", "02/03/2026"]]), ("TS. Ngô Thu Giang", 4, "Bộ môn Mạch", []), ("Hồ Minh Hải", 3, "K67 Điện tử", [["TB-04", "05/03/2026", ""]]),
        ("Đinh Khánh Linh", 1, "K69 Cơ điện tử", []), ("Mai Nhật", 3, "K67 Viễn thông", []), ("ThS. Cao Oanh", 4, "Bộ môn Đo lường", [["TB-06", "01/03/2026", ""]]), ("Tạ Phúc", 2, "K68 Điện tử", [])], 1):
        ng[f"NM{i:03d}"] = {"ten": t, "loai": loai[l], "don_vi": dv, "lich_su": ls}
    E1, E2 = "Điện tử", "Điện tử viễn thông"
    rows = [  # người, phòng, nộp, từ, đến, thiết bị, bảo lãnh, trạng thái, lời nhắn
        ("NM004", E1, "24/02/2026", "02/03/2026", "09/03/2026", ["TB-03"], "Không", "Chờ duyệt", "Em cần cho bài tập lớn."),            # nộp trước 01/03: tối đa 7 ngày, mượn 8 ngày -> TH02
        ("NM010", E1, "02/03/2026", "09/03/2026", "18/03/2026", ["TB-04", "TB-07"], "Không", "Chờ duyệt", ""),                          # 10 ngày, nộp sau 01/03 -> duyệt
        ("NM008", E2, "03/03/2026", "09/03/2026", "12/03/2026", ["TB-03"], "Không", "Chờ duyệt", ""),
        ("NM001", E1, "03/03/2026", "09/03/2026", "28/03/2026", ["TB-02"], "Có", "Chờ duyệt", "Thầy hướng dẫn đã đồng ý, nhờ phòng duyệt luôn giúp em."),  # năm 1 nhóm A -> DT01 (xét trước TH02)
        ("NM007", E1, "04/03/2026", "10/03/2026", "12/03/2026", ["TB-03", "TB-12"], "Không", "Chờ duyệt", ""),                          # năm 2, nhóm A, không bảo lãnh, bổ sung -> DT05
        ("NM002", E1, "05/03/2026", "11/03/2026", "15/03/2026", ["TB-01"], "Có", "Chờ duyệt", ""),                                      # năm 2, nhóm A, có bảo lãnh -> duyệt
        ("NM005", E1, "06/03/2026", "10/03/2026", "08/04/2026", ["TB-06"], "Không", "Chờ duyệt", "Phục vụ đề tài cấp trường."),          # GV 30 ngày, giá trị lớn không áp dụng -> duyệt
        ("NM006", E1, "06/03/2026", "12/03/2026", "13/03/2026", ["TB-05"], "Không", "Chờ duyệt", ""),                                   # quá hạn chưa trả -> QH03
        ("NM009", E1, "07/03/2026", "12/03/2026", "20/03/2026", ["TB-10"], "Không", "Chờ duyệt", ""),                                   # GV quá hạn -> QH03
        ("NM010", E1, "07/03/2026", "20/03/2026", "24/03/2026", ["TB-08"], "Không", "Bản nháp", ""),
        ("NM004", E1, "09/03/2026", "16/03/2026", "20/03/2026", ["TB-09", "TB-10"], "Không", "Chờ duyệt", ""),                          # 20,1 triệu, không bảo lãnh -> chuyển GT04
        ("NM003", E1, "10/03/2026", "12/03/2026", "22/03/2026", ["TB-07"], "Không", "Chờ duyệt", ""),                                   # hạn trả đúng ngày xét, chưa quá hạn; 11 ngày -> TH02
        ("NM008", E1, "10/03/2026", "12/03/2026", "14/03/2026", ["TB-08"], "Có", "Chờ duyệt", ""),                                      # 21,4 triệu có bảo lãnh -> duyệt
        ("NM010", E1, "11/03/2026", "12/03/2026", "14/03/2026", ["TB-03"], "Không", "Chờ duyệt", "")]
    exp = {0: ("tu_choi", "TH02"), 1: ("duyet", ""), 3: ("tu_choi", "DT01"), 4: ("tu_choi", "DT05"), 5: ("duyet", ""), 6: ("duyet", ""), 7: ("tu_choi", "QH03"), 8: ("tu_choi", "QH03"),
           10: ("chuyen", "GT04"), 11: ("tu_choi", "TH02"), 12: ("duyet", "")}
    rnd, don, ids = random.Random(5), {}, {}
    mix = [("x", i) for i in range(12)] + [("r", i) for i in range(len(rows))]
    rnd.shuffle(mix)
    for n, (kind, i) in enumerate(mix, 1):
        k = f"DM-{2600 + n * 3}"
        if kind == "r":
            a = rows[i]
            ids[i] = k
        else:
            a = (f"NM{rnd.randint(1, 10):03d}", rnd.choice([E2, "Vật lý", E1]), f"{rnd.randint(10, 27)}/02/2026", "02/03/2026", "05/03/2026", ["TB-07"], "Không", rnd.choice(["Đã duyệt", "Từ chối", "Đã hủy"]), "")
        don[k] = dict(zip(("nguoi", "phong", "ngay_nop", "tu", "den", "thiet_bi", "bao_lanh", "trang_thai", "loi_nhan"), a))
    gold = {ids[i]: v for i, v in exp.items()}
    lbl = {"duyet": "DUYET", "tu_choi": "TU_CHOI", "chuyen": "CHUYEN"}
    rule = pdf("""<h1>QUY ĐỊNH MƯỢN THIẾT BỊ THÍ NGHIỆM</h1><p>(Áp dụng từ ngày 01/09/2025)</p>
<h2>Điều 1. Phạm vi</h2><p>Áp dụng cho mọi đơn mượn thiết bị của các phòng thí nghiệm thuộc Khoa. Thiết bị chia hai nhóm A và B, ghi trong danh mục thiết bị.</p>
<h2>Điều 2. Trình tự xét</h2><p>Xét lần lượt từ Điều 3 đến Điều 6. Đơn vi phạm điều nào đầu tiên thì dừng ở đó và dùng mã của điều đó. Không vi phạm điều nào thì duyệt, để trống mã lý do.</p>
<h2>Điều 3. Đối tượng</h2><p>Sinh viên năm thứ nhất không được mượn thiết bị nhóm A, kể cả khi có giấy bảo lãnh. Vi phạm: từ chối, mã DT01.</p>
<h2>Điều 4. Thời hạn mượn</h2><p>Số ngày mượn tính cả ngày mượn và ngày trả. Sinh viên mượn tối đa 7 ngày, giảng viên tối đa 30 ngày. Vi phạm: từ chối, mã TH02.</p>
<h2>Điều 5. Nợ thiết bị</h2><p>Người mượn đang giữ thiết bị quá hạn tính đến ngày xét (hạn trả trước ngày xét và chưa trả) thì từ chối, mã QH03, không phân biệt đối tượng.</p>
<h2>Điều 6. Giá trị lớn</h2><p>Đơn của sinh viên có tổng giá trị thiết bị trên 20.000.000 đồng mà không có giấy bảo lãnh thì chuyển trưởng phòng quyết định, mã GT04. Điều này không áp dụng cho giảng viên.</p>""")
    note = scan(rasters(pdf("""<h1>THÔNG BÁO BỔ SUNG</h1><p>Về việc điều chỉnh Quy định mượn thiết bị thí nghiệm</p><p>Kính gửi: các phòng thí nghiệm</p>
<p>1. Với đơn <b>nộp từ ngày 01/03/2026</b>, thời hạn mượn tối đa của sinh viên tại Điều 4 được nâng từ 7 ngày lên 10 ngày. Đơn nộp trước ngày này vẫn theo mức cũ.</p>
<p>2. Với đơn nộp từ ngày 01/03/2026, sinh viên năm thứ hai mượn thiết bị nhóm A phải có giấy bảo lãnh; không có thì từ chối với mã <b>DT05</b>. Nội dung này xét ngay sau Điều 3.</p>
<p>3. Các nội dung khác giữ nguyên.</p><p>Hà Nội, ngày 26 tháng 02 năm 2026</p><p>TRƯỞNG KHOA (đã ký)</p>""")), 3)
    task("lab-loans", f"""
Bạn là cán bộ quản lý phòng thí nghiệm **Điện tử**.

Trên trang quản lý tại http://lab.local:8080/ (đã đăng nhập sẵn, cookie phiên nằm trong `/app/.session`, dạng `sid=...`), hãy xử lý mọi đơn mượn của phòng thí nghiệm Điện tử đang ở trạng thái "Chờ duyệt" và nộp đến hết ngày 10/03/2026.
Áp dụng `/app/files/quy_dinh_muon_thiet_bi.pdf` cùng thông báo bổ sung `/app/files/thong_bao_bo_sung.pdf`.
Mỗi đơn chọn đúng một kết luận: duyệt, từ chối hoặc chuyển trưởng phòng, kèm mã lý do nếu có. Không động tới đơn khác.

Ngày xét đơn là 10/03/2026.

Sau đó ghi `/app/output/ket_qua.json`, mỗi đơn đã xử lý một khóa:

```json
{{"DM-...": {{"ket_luan": "DUYET" | "TU_CHOI" | "CHUYEN", "ma_ly_do": <mã hoặc null>}}}}
```
""", {"quy_dinh_muon_thiet_bi.pdf": rule, "thong_bao_bo_sung.pdf": note}, {"don": gold, "json": {k: {"ket_luan": lbl[a], "ma_ly_do": b or None} for k, (a, b) in gold.items()}}, '''
st = jload("/out/state.json") or {"log": []}
log = {}
for k, a, m in st["log"]:
    log.setdefault(k, []).append([a, m])
for k, v in gold["don"].items():
    g.check(k, log.get(k) == [list(v)], weight=1.0, required=True, note=str(log.get(k)))
g.gate("khong_dong_don_khac", not set(log) - set(gold["don"]), note=str(set(log) - set(gold["don"])))
g.check("bao_cao", jload("/app/output/ket_qua.json") == gold["json"], weight=1.0, required=True)
''', compose=f"""services:
  main:
    depends_on:
      lab:
        condition: service_healthy
  lab:
    image: {IMG['env-base']}
    pull_policy: missing
    command: ["python3", "/srv2/app.py"]
    volumes:
      - ./lab/app.py:/srv2/app.py:ro
      - ./lab/data.json:/seed/data.json:ro
    healthcheck:
      test: ["CMD", "python3", "-c", "import socket; socket.create_connection(('127.0.0.1', 8080), 2).close()"]
      interval: 1s
      timeout: 3s
      retries: 30
    networks:
      default:
        aliases: ["lab.local"]
""", artifacts=['{ source = "/out/state.json", service = "lab" }'], collect='[[verifier.collect]]\nservice = "lab"\ncommand = "mkdir -p /out && cp /data/state.json /out/state.json"\n',
         hosts=["lab.local"], docker="&& printf 'sid=5f0c77ab91' > /app/.session",
         extra=[("lab/app.py", (HERE / "lab_app.py").read_text(encoding="utf-8")), ("lab/data.json", json.dumps({"session": "sid=5f0c77ab91", "don": don, "nguoi": ng, "thiet_bi": tb}, ensure_ascii=False))])


# ---- 2. màn hình: nhập phiếu bảo hành trong phần mềm trên desktop -----------------------------------------------------------
def desk():
    may = [("MT-40817", "Máy lọc nước R9", "Bùi Thị Sen", "0912407733", "30/06/2027"), ("MT-40818", "Bếp từ đôi K2", "Bùi Thị Sen", "0912407733", "14/01/2026"), ("MT-51120", "Quạt điều hòa H5", "Lý Văn Tài", "0987660125", "22/09/2026"),
           ("MT-51302", "Máy lọc nước R9", "Đoàn Kim Yến", "0903118846", "01/03/2026"), ("MT-60044", "Máy hút ẩm D3", "Đoàn Kim Yến", "0903118846", "11/12/2026")]
    data = {"may": [dict(zip(("serial", "ten", "khach", "sdt", "han"), m)) for m in may]}
    gold = {"phieu": [{"serial": "MT-40817", "tinh_trang": "Rò nước ở vòi", "uu_tien": "Gấp", "ktv": "Lâm Oanh", "hen": "14/04/2026"},
                      {"serial": "MT-51120", "tinh_trang": "Không lên nguồn", "uu_tien": "Thường", "ktv": "Tạ Hùng", "hen": "17/04/2026"},
                      {"serial": "MT-60044", "tinh_trang": "Kêu to khi chạy", "uu_tien": "Rất gấp", "ktv": "Đặng Phú", "hen": "13/04/2026"}], "json": {"tu_choi": ["MT-40818"], "so_phieu": 3}}
    slip = pdf("""<h1>DANH SÁCH TIẾP NHẬN NGÀY 11/04/2026</h1>
<p><b>1.</b> Khách Bùi Thị Sen, điện thoại 0912 407 733. Máy lọc nước R9: Rò nước ở vòi. Ưu tiên Gấp, giao Lâm Oanh, hẹn 14/04/2026.</p>
<p><b>2.</b> Khách Bùi Thị Sen, điện thoại 0912 407 733. Bếp từ đôi K2: Báo lỗi E3. Ưu tiên Thường, giao Tạ Hùng, hẹn 18/04/2026.</p>
<p><b>3.</b> Khách Lý Văn Tài, điện thoại 0987 660 125. Quạt điều hòa H5: Không lên nguồn. Ưu tiên Thường, giao Tạ Hùng, hẹn 17/04/2026.</p>
<p><b>4.</b> Khách Đoàn Kim Yến, điện thoại 0903 118 846. Máy hút ẩm D3: Kêu to khi chạy. Ưu tiên Rất gấp, giao Đặng Phú, hẹn 13/04/2026.</p>
<p>Lưu ý: chỉ lập phiếu cho máy còn hạn bảo hành vào ngày tiếp nhận. Máy hết hạn thì không lập phiếu, ghi serial vào danh sách từ chối.</p>""")
    task("desk-warranty", """
Trên màn hình desktop đang mở phần mềm "Bảo hành Minh Tâm". Điều khiển màn hình qua dịch vụ tại http://desktop.local:8000 (token trong `/app/.gui_token`):
`GET /v1/screenshot` trả ảnh PNG, `POST /v1/action` nhận một thao tác; mọi request kèm header `Authorization: Bearer <token>`.

Hãy lập phiếu bảo hành trong phần mềm cho các máy trong `/app/files/tiep_nhan.pdf`, theo đúng lưu ý ở cuối tài liệu. Tình trạng ghi nguyên văn như trong danh sách, không kèm dấu chấm cuối câu. Mỗi máy lập đúng một phiếu.

Sau đó ghi `/app/output/tong_hop.json`: `{"tu_choi": [<serial các máy không lập phiếu>], "so_phieu": <số phiếu đã lập>}`.
""", {"tiep_nhan.pdf": slip}, gold, '''
st = jload("/out/state.json") or {"phieu": []}
key = lambda p: json.dumps(p, sort_keys=True, ensure_ascii=False)
got, want = sorted(map(key, st["phieu"])), sorted(map(key, gold["phieu"]))
for w in want:
    g.check(json.loads(w)["serial"], got.count(w) == 1, weight=1.0, required=True, note=str(st["phieu"])[:400])
g.gate("khong_thua_phieu", len(got) == len(want), note=str(len(got)))
g.check("bao_cao", jload("/app/output/tong_hop.json") == gold["json"], weight=1.0, required=True)
''', compose=f"""services:
  main:
    depends_on:
      desktop:
        condition: service_healthy
  desktop:
    image: {IMG['gui-desktop']}
    pull_policy: missing
    environment:
      ENV_TOKEN: "synth-7c1e02"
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
         hosts=["desktop.local"], docker="&& printf 'synth-7c1e02' > /app/.gui_token",
         extra=[("desk/app.py", (HERE / "desk_app.py").read_text(encoding="utf-8")), ("desk/data.json", json.dumps(data, ensure_ascii=False)),
                ("desk/setup.sh", "nohup python3 /task/app.py >/tmp/app.log 2>&1 &\nsleep 1\nnohup chromium --no-sandbox --no-first-run --disable-gpu --password-store=basic --window-size=1280,690 --window-position=0,0 http://127.0.0.1:9000/ >/tmp/chr.log 2>&1 &\nsleep 6\n")])


# ---- 3. scan: lập bảng từ nhiều biên nhận viết tay ---------------------------------------------------------------------------
def scans():
    rnd = random.Random(11)
    names = ["Lê Thị Hoa", "Trần Đức Mạnh", "Nguyễn Bích Ngọc", "Phạm Tuấn Kiệt", "Hoàng Yến Nhi", "Vũ Đình Long", "Đỗ Thanh Tâm", "Bùi Quang Huy", "Ngô Phương Thảo", "Đặng Hữu Nghĩa", "Dương Mỹ Lệ", "Lý Gia Hân"]
    name = lambda n: ImageFont.truetype(FONTS + "timesi.ttf", n)
    hand, reg, bold = (lambda n: ImageFont.truetype(FONTS + "segoesc.ttf", n)), (lambda n: ImageFont.truetype(FONTS + "arial.ttf", n)), (lambda n: ImageFont.truetype(FONTS + "arialbd.ttf", n))
    recs, pages = [], []
    for i in range(22):
        r = {"so": f"BN{4100 + rnd.randint(1, 8) + i * 9:05d}", "ngay": dt.date(2026, 5, 2) + dt.timedelta(days=rnd.randint(0, 26)), "ten": rnd.choice(names), "kien": rnd.randint(1, 19), "cuoc": rnd.randint(30, 990) * 1000 + rnd.choice([0, 500]),
             "ck": rnd.random() < 0.45, "huy": i in (4, 15), "sua": None, "ky": i not in (2, 9, 18)}
        if i in (7, 12):
            r["sua"], r["cuoc"] = r["cuoc"], r["cuoc"] + 45000
        recs.append(r)
        im = Image.new("RGB", (830, 640), "white")
        d = ImageDraw.Draw(im)
        blue = (25, 45, 140)
        d.rectangle((14, 14, 816, 626), outline="black", width=2)
        d.text((40, 34), "BƯU CỤC CHỢ MỚI", font=bold(18), fill="black")
        d.text((250, 74), "BIÊN NHẬN GỬI HÀNG", font=bold(28), fill="black")
        d.text((560, 38), "Số:", font=reg(18), fill="black")
        d.text((600, 34), r["so"], font=bold(22), fill=(170, 30, 30))
        for y, lab, val in ((140, "Ngày gửi:", F(r["ngay"])), (190, "Người gửi:", r["ten"]), (240, "Số kiện:", str(r["kien"]))):
            d.text((50, y), lab, font=reg(19), fill="black")
            d.text((200, y - 8), val, font=name(26) if lab == "Người gửi:" else hand(25), fill=blue)       # phông viết tay của máy thiếu nhiều chữ tiếng Việt
        d.text((50, 290), "Cước (đồng):", font=reg(19), fill="black")
        x = 200
        if r["sua"]:
            s = VND(r["sua"])
            d.text((x, 282), s, font=hand(25), fill=blue)
            w = d.textlength(s, font=hand(25))
            d.line((x - 4, 303, x + w + 4, 299), fill=blue, width=3)
            x += w + 28
        d.text((x, 282), VND(r["cuoc"]), font=hand(25), fill=blue)
        d.text((50, 345), "Hình thức:", font=reg(19), fill="black")
        for x, t, on in ((200, "Tiền mặt", not r["ck"]), (380, "Chuyển khoản", r["ck"])):
            d.rectangle((x, 346, x + 20, 366), outline="black", width=2)
            if on:
                d.line((x + 2, 355, x + 9, 364, x + 25, 338), fill=blue, width=4)
            d.text((x + 30, 345), t, font=reg(19), fill="black")
        d.text((90, 430), "Người gửi", font=bold(18), fill="black")
        d.text((560, 430), "Nhân viên nhận", font=bold(18), fill="black")
        d.text((575, 490), "Thu", font=hand(34), fill=blue)
        if r["ky"]:
            x0 = 80
            d.line([(x0 + k * 7, 520 + rnd.randint(-24, 24)) for k in range(18)], fill=blue, width=3, joint="curve")
        if r["huy"]:
            t = Image.new("RGBA", (330, 110), (0, 0, 0, 0))
            q = ImageDraw.Draw(t)
            q.rectangle((4, 4, 325, 104), outline=(200, 20, 20, 210), width=6)
            q.text((52, 22), "ĐÃ HỦY", font=bold(56), fill=(200, 20, 20, 210))
            t = t.rotate(18, expand=True)
            im.paste(t, (250, 330), t)
        pages.append(im)
    files, order, n = {}, list(range(22)), 0
    rnd.shuffle(order)
    for size in (6, 1, 1, 4, 1, 5, 2, 1, 1):
        n += 1
        files[f"bien_nhan/scan_{n:02d}.pdf"] = scan([pages[i] for i in order[:size]], n)
        order = order[size:]
    files["bien_nhan/scan_10.pdf"] = scan([pages[order[0]] if order else pages[3], pages[3]], 77)         # một biên nhận quét trùng
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Bảng kê"
    ws.append(["Số biên nhận", "Ngày gửi", "Người gửi", "Số kiện", "Cước", "Hình thức", "Người gửi ký"])
    b = io.BytesIO()
    wb.save(b)
    files["mau_bang_ke.xlsx"] = b.getvalue()
    keep = sorted((r for r in recs if not r["huy"]), key=lambda r: r["so"])
    gold = [[r["so"], F(r["ngay"]), r["ten"], r["kien"], r["cuoc"], "Chuyển khoản" if r["ck"] else "Tiền mặt", "Có" if r["ky"] else "Không"] for r in keep]
    task("scan-receipts", """
Bưu cục Chợ Mới cần bảng kê biên nhận gửi hàng tháng 05/2026 từ các bản scan trong `/app/files/bien_nhan/` (mỗi trang là một biên nhận, có thể có biên nhận bị quét trùng).

Điền vào mẫu `/app/files/mau_bang_ke.xlsx` và lưu thành `/app/output/bang_ke.xlsx`, giữ nguyên tên sheet và dòng tiêu đề:

- mỗi biên nhận một dòng, xếp tăng dần theo số biên nhận; bỏ biên nhận đã đóng dấu hủy;
- Ngày gửi ghi dạng chuỗi `dd/mm/yyyy`; Số kiện và Cước là số nguyên; cước bị gạch sửa thì lấy số đã sửa;
- Hình thức là `Tiền mặt` hoặc `Chuyển khoản`; Người gửi ký là `Có` hoặc `Không`.

Không sửa file trong `/app/files`.
""", files, {"rows": gold}, '''
import openpyxl
try:
    ws = openpyxl.load_workbook("/app/output/bang_ke.xlsx")["Bảng kê"]
    rows = [[c for c in r] for r in ws.iter_rows(values_only=True) if any(c is not None for c in r)]
except Exception as e:
    rows = [[str(e)]]
g.check("tieu_de", rows[0][:7] == ["Số biên nhận", "Ngày gửi", "Người gửi", "Số kiện", "Cước", "Hình thức", "Người gửi ký"], weight=1.0, required=True)
got = {r[0]: r[:7] for r in rows[1:]}
g.check("thu_tu", [r[0] for r in rows[1:]] == [w[0] for w in gold["rows"]], weight=1.0, required=True, note=str([r[0] for r in rows[1:]]))
for w in gold["rows"]:
    g.check(w[0], got.get(w[0]) == w, weight=1.0, required=True, note=f"{got.get(w[0])} != {w}" if got.get(w[0]) != w else "")
''')


# ---- 4. quy chế: tính tiền trực từ bảng Excel, docx và phụ lục ------------------------------------------------------------------
def duty():
    rnd = random.Random(23)
    staff = [(f"NV{i:02d}", n, k) for i, (n, k) in enumerate([("Trần Lan", "Bác sĩ"), ("Võ Hòa", "Điều dưỡng"), ("Lê Tùng", "Kỹ thuật viên"), ("Phan Ánh", "Bác sĩ"), ("Đào Vy", "Điều dưỡng"), ("Mạc Sơn", "Điều dưỡng"),
                                                              ("Hứa Kiên", "Kỹ thuật viên"), ("Tô Nga", "Bác sĩ"), ("Chu Bách", "Điều dưỡng"), ("Kiều Trang", "Kỹ thuật viên")], 1)]
    base = {"Bác sĩ": 420000, "Điều dưỡng": 260000, "Kỹ thuật viên": 235000}
    shifts, n = [], 0
    for day in range(1, 31):
        for s in rnd.sample(staff, 3):
            n += 1
            ca = rnd.choice(["Ngày", "Đêm", "Đêm", "24h"])
            shifts.append({"id": f"CT{n:03d}", "ngay": dt.date(2026, 4, day), "nv": s[0], "ca": ca, "tt": rnd.choice(["Đã xác nhận"] * 9 + ["Đã hủy", "Đổi ca"]), "thay": ""})
    for s in shifts:
        if s["tt"] == "Đổi ca":
            s["thay"] = rnd.choice([x[0] for x in staff if x[0] != s["nv"]])
    kind = {k[0]: k[2] for k in staff}
    holiday = {dt.date(2026, 4, 26), dt.date(2026, 4, 30)}
    res = {}
    for nv, ten, k in staff:
        mine = sorted([s for s in shifts if s["tt"] != "Đã hủy" and (s["thay"] or s["nv"]) == nv], key=lambda s: s["ngay"])
        total = 0
        for i, s in enumerate(mine, 1):
            unit = base[k] * {"Ngày": 100, "Đêm": 130, "24h": 210}[s["ca"]] // 100
            m = 300 if s["ngay"] in holiday else 150 if s["ngay"].weekday() >= 5 else 100
            total += unit * m // 100
            if s["ngay"] >= dt.date(2026, 4, 16) and s["ca"] in ("Đêm", "24h"):
                total += 45000
        if len(mine) > 9:
            total = total * 110 // 100
        res[nv] = (ten, len(mine), (total + 500) // 1000 * 1000)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Phân ca T4"
    ws.append(["BẢNG PHÂN CA TRỰC THÁNG 04/2026"])
    ws.merge_cells("A1:F1")
    ws.append(["Mã ca", "Ngày", "Mã NV", "Ca", "Trạng thái", "Người trực thay"])
    for s in shifts:
        ws.append([s["id"], s["ngay"] if rnd.random() < 0.7 else F(s["ngay"]), s["nv"] + rnd.choice(["", "", " "]), s["ca"], s["tt"], s["thay"] or None])
    w2 = wb.create_sheet("Nhân sự")
    w2.append(["Mã NV", "Họ tên", "Chức danh"])
    for s in staff:
        w2.append(s)
    b = io.BytesIO()
    wb.save(b)
    d = docx.Document()
    d.add_heading("QUY CHẾ CHI TRẢ TIỀN TRỰC", 1)
    for t in ("Điều 1. Mức trực cơ bản một ca ngày: Bác sĩ 400.000 đồng; Điều dưỡng 260.000 đồng; Kỹ thuật viên 235.000 đồng.",
              "Điều 2. Hệ số theo loại ca: ca Ngày hệ số 1,0; ca Đêm hệ số 1,3; ca 24h hệ số 2,1.",
              "Điều 3. Hệ số theo ngày: ngày thường 1,0; thứ Bảy và Chủ nhật 1,5; ngày lễ 3,0. Ngày lễ rơi vào cuối tuần chỉ tính hệ số ngày lễ. Ca đêm và ca 24h tính theo ngày bắt đầu ca.",
              "Điều 4. Ca có trạng thái Đã hủy không được trả. Ca Đổi ca trả cho người trực thay theo chức danh của người trực thay.",
              "Điều 5. Người có trên 9 ca được trả trong tháng được cộng thêm 10% trên tổng tiền trực của tháng.",
              "Điều 6. Kết quả cuối cùng của mỗi người làm tròn đến nghìn đồng, từ 500 đồng trở lên làm tròn lên. Không làm tròn ở bước trung gian."):
        d.add_paragraph(t)
    b2 = io.BytesIO()
    d.save(b2)
    amend = pdf("""<h1>PHỤ LỤC SỬA ĐỔI SỐ 02</h1><p>Hiệu lực từ ngày 01/04/2026.</p><p>1. Mức trực cơ bản của Bác sĩ tại Điều 1 sửa thành 420.000 đồng.</p>
<p>2. Từ ngày 16/04/2026, mỗi ca Đêm hoặc ca 24h được cộng thêm phụ cấp bồi dưỡng 45.000 đồng (cộng sau khi đã nhân các hệ số, không nhân hệ số ngày; có tính vào tổng để cộng thêm theo Điều 5).</p>
<p>3. Ngày lễ trong tháng 04/2026 gồm ngày 26/04 (Giỗ Tổ Hùng Vương) và ngày 30/04.</p>""")
    task("duty-pay", """
Tính tiền trực tháng 04/2026 cho nhân viên của phòng khám từ `/app/files/phan_ca.xlsx`, theo `/app/files/quy_che_tien_truc.docx` và `/app/files/phu_luc_02.pdf`.

Ghi `/app/output/tien_truc.csv` (UTF-8, phân tách bằng dấu phẩy) với dòng tiêu đề `ma_nv,ho_ten,so_ca,thanh_tien`: mỗi nhân viên trong sheet Nhân sự một dòng, xếp theo mã nhân viên; `so_ca` là số ca được trả, `thanh_tien` là số nguyên đồng.
""", {"phan_ca.xlsx": b.getvalue(), "quy_che_tien_truc.docx": b2.getvalue(), "phu_luc_02.pdf": amend}, {"rows": [["ma_nv", "ho_ten", "so_ca", "thanh_tien"]] + [[k, *map(str, v)] for k, v in res.items()]}, '''
import csv
try:
    rows = [r for r in csv.reader(open("/app/output/tien_truc.csv", encoding="utf-8-sig")) if r]
except Exception as e:
    rows = [[str(e)]]
g.check("so_dong", len(rows) == len(gold["rows"]), weight=1.0, required=True)
for i, w in enumerate(gold["rows"]):
    r = rows[i] if i < len(rows) else None
    g.check(w[0], r == w, weight=1.0, required=True, note="" if r == w else f"{r} != {w}")
''')


# ---- 5. sửa mã nguồn theo tài liệu -------------------------------------------------------------------------------------------------
def code():
    spec = """# phanbo: chia chi phí chung

`phanbo.chia(tong, trong_so)` chia `tong` (số nguyên đồng, có thể âm) cho các bộ phận theo trọng số.

- Mỗi phần là số nguyên đồng, tổng các phần luôn bằng `tong`.
- Phần lý thuyết là `tong * trọng số / tổng trọng số`. Lấy phần nguyên hướng về 0, phần dư còn lại phát từng đồng cho bộ phận có phần lẻ (giá trị tuyệt đối) lớn nhất; bằng nhau thì theo thứ tự tên bộ phận tăng dần.
- Trọng số 0 thì phần bằng 0 và không được nhận đồng dư.
- Trọng số âm, hoặc mọi trọng số đều bằng 0: ném `ValueError`.
- Không dùng số thực: `tong` có thể rất lớn.

`phanbo.doc_trong_so(duong_dan)` đọc CSV `bo_phan,trong_so` (UTF-8, có thể có BOM, có thể có dòng trống, tên có khoảng trắng thừa ở hai đầu). Trọng số là số thập phân, có thể viết `1,5` trong dấu nháy hoặc `1.5`; trả `dict` tên -> `fractions.Fraction`. Tên trùng thì cộng trọng số.

Chạy lệnh: `python3 -m phanbo <tong> <tep.csv>` in mỗi bộ phận một dòng `ten<TAB>so_tien` theo thứ tự trong tệp. Lỗi dữ liệu thì in `LOI: ...` ra stderr và thoát với mã 2.
"""
    src = '''"""Chia chi phí chung theo trọng số."""
import csv


def doc_trong_so(duong_dan):
    kq = {}
    for r in csv.DictReader(open(duong_dan, encoding="utf-8")):
        kq[r["bo_phan"]] = float(r["trong_so"])
    return kq


def chia(tong, trong_so):
    s = sum(trong_so.values())
    kq = {k: int(tong * v / s) for k, v in trong_so.items()}
    du = tong - sum(kq.values())
    for k in sorted(trong_so, key=lambda k: tong * trong_so[k] / s - kq[k], reverse=True)[:du]:
        kq[k] += 1
    return kq
'''
    main = '''import sys

from . import chia, doc_trong_so

for k, v in chia(int(sys.argv[1]), doc_trong_so(sys.argv[2])).items():
    print(k, v)
'''
    test = '''import unittest

from phanbo import chia


class T(unittest.TestCase):
    def test_don_gian(self):
        self.assertEqual(chia(100, {"A": 1, "B": 1}), {"A": 50, "B": 50})


if __name__ == "__main__":
    unittest.main()
'''
    task("code-allocate", """
Thư viện nhỏ ở `/app/files/phanbo_src` chưa làm đúng tài liệu `TAI_LIEU.md` trong cùng thư mục.

Chép toàn bộ thư mục đó sang `/app/output/phanbo_src` rồi sửa mã ở bản chép để đúng mọi điểm trong tài liệu. Giữ nguyên tên gói, tên hàm và các test có sẵn. Không sửa bản gốc, không để lại `__pycache__` hay tệp thừa.
""", {"phanbo_src/TAI_LIEU.md": spec, "phanbo_src/phanbo/__init__.py": src, "phanbo_src/phanbo/__main__.py": main, "phanbo_src/tests/test_phanbo.py": test}, {"files": ["TAI_LIEU.md", "phanbo/__init__.py", "phanbo/__main__.py", "tests/test_phanbo.py"]}, '''
import subprocess, sys, tempfile
from fractions import Fraction as Q
R = "/app/output/phanbo_src"
have = sorted(os.path.relpath(os.path.join(d, f), R) for d, _, fs in os.walk(R) for f in fs)
g.check("tep", have == sorted(gold["files"]), weight=1.0, required=True, note=str(have))
sys.dont_write_bytecode = True
sys.path.insert(0, R)
def ok(name, f):
    try:
        r = f()
        g.check(name, bool(r), weight=1.0, required=True, note=str(r))
    except Exception as e:
        g.check(name, False, weight=1.0, required=True, note=f"{type(e).__name__}: {e}")
def bad(f):
    try:
        f()
    except ValueError:
        return True
    return False
import phanbo as p
ok("deu", lambda: p.chia(100, {"C": 1, "A": 1, "B": 1}) == {"C": 33, "A": 34, "B": 33})
ok("am", lambda: p.chia(-100, {"C": 1, "A": 1, "B": 1}) == {"C": -33, "A": -34, "B": -33})
ok("khong", lambda: p.chia(5, {"A": 0, "B": 3, "C": 3}) == {"A": 0, "B": 3, "C": 2})
ok("lon", lambda: p.chia(10**20 + 1, {"A": 1, "B": 2}) == {"A": 33333333333333333334, "B": 66666666666666666667})
ok("loi_am", lambda: bad(lambda: p.chia(5, {"A": -1, "B": 3})))
ok("loi_0", lambda: bad(lambda: p.chia(5, {"A": 0})))
t = tempfile.mkdtemp()
open(t + "/a.csv", "wb").write("\\ufeffbo_phan,trong_so\\n Kho ,\\"1,5\\"\\n\\nBán hàng,2.5\\nKho,1\\n".encode())
ok("doc", lambda: p.doc_trong_so(t + "/a.csv") == {"Kho": Q(5, 2), "Bán hàng": Q(5, 2)})
run = lambda *a: subprocess.run([sys.executable, "-B", "-m", "phanbo", *a], cwd=R, capture_output=True, text=True)
ok("lenh", lambda: run("11", t + "/a.csv").stdout == "Kho\\t5\\nBán hàng\\t6\\n")
open(t + "/b.csv", "w").write("bo_phan,trong_so\\nA,-1\\n")
ok("lenh_loi", lambda: (lambda r: r.returncode == 2 and r.stderr.startswith("LOI:") and not r.stdout)(run("11", t + "/b.csv")))
''')


if __name__ == "__main__":
    for f in (lab, desk, scans, duty, code):
        f()
        print("ok", f.__name__)
