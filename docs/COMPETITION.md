# COMPETITION — Track 2 vận hành thế nào

> Cập nhật 2026-12-22, sau khi có kit `public-100` và tài liệu API v1.0. Thay cho bản Phase 0 (`archive/phase0/COMPETITION.md`).

## Nguồn và nhãn

| Ký hiệu | Nguồn | Vị trí cục bộ (không lên Git) |
|---|---|---|
| [S1] | Trang thể lệ vnptai.io, bản chụp 2026-12-22 | `contest/snapshots/2026-12-22/text/S1_*.txt` |
| [KIT] | Kit `public-100` | `data/extracted/kit/` |
| [API] | PDF "LLM API Integration v1.0", 21/12/2026 | `data/raw/*.pdf`, bản text `data/extracted/api.txt` |
| [HB] | Mã nguồn Harbor v0.27.0 (Apache-2.0), kit ghim đúng bản này | github.com/harbor-framework/harbor, tag `v0.27.0` |

Bốn loại nhận định: **CONFIRMED** (tài liệu BTC ghi rõ) · **OBSERVED** (thấy trực tiếp trong kit hoặc mã Harbor, BTC không viết thành quy định) · **HYPOTHESIS** (cần đo) · **UNKNOWN** (BTC chưa công bố).

## 1. Một nhiệm vụ chạy như thế nào

1. `track2 run` hoặc `track2 batch run` gọi Harbor. Harbor dựng container `main` của task, kèm container dịch vụ nếu có (web nghiệp vụ, desktop ảo).
2. Harbor tạo đối tượng harness **ngay trong tiến trình Python trên máy host**, gọi `setup()` rồi `run(instruction, environment, context)`. `instruction` là đề tiếng Việt.
3. Harness gọi model qua gateway và điều khiển container bằng `environment.exec`, `upload_file`, `download_file`.
4. Harness kết thúc hoặc hết 600 giây. Harbor thu artifact (`/app/output`, file nguồn cần kiểm tra nguyên vẹn, bản xuất thay đổi database) rồi tắt môi trường.
5. Grader chạy trong **container riêng, không có mạng**, chỉ thấy artifact. Task public không kèm grader: BTC chấm sau khi nộp.

Bằng chứng: bước 2–3 [KIT] `README.md:63-79`; bước 4–5 [HB] `trial/single_step.py`, [KIT] `task.toml` mục `[verifier]`.

## 2. Hợp đồng kỹ thuật

| Chủ đề | Nội dung | Loại | Nguồn |
|---|---|---|---|
| Harness là gì | Lớp Python kế thừa `BaseAgent` của Harbor, khai `MODEL_CONNECTION` và `AgentCapabilities(base_url=True)`, truyền bằng `--agent-import-path goi.agent:Lop` | CONFIRMED | [KIT] `README.md:63-79` |
| Được phép dùng | Chỉ ba hàm của `environment`, `self.model_connection`, biến `VNPTAI_MODELS`, `self.logs_dir` | CONFIRMED | `README.md:78` |
| Bị cấm | Đọc file trên máy host, gọi `docker`, gọi mạng khác ngoài gateway | CONFIRMED | `README.md:78` |
| Nhật ký bắt buộc | `trajectory.json` trong `logs_dir`, ghi sau **mỗi** bước, có nội dung model trả lời và id response. Thiếu file thì lượt không hợp lệ | CONFIRMED | `README.md:79` |
| Thời gian | 600 giây mỗi lượt; hết giờ thì chấm trạng thái lúc dừng | CONFIRMED | [S1]; `task.toml` `[agent]` của đủ 100 task |
| `setup()` | Có giới hạn riêng 360 giây, không trừ vào 600 giây | OBSERVED | [HB] `agents/base.py`, `trial/trial.py` |
| Mạng container | pypi.org, files.pythonhosted.org, deb.debian.org và host dịch vụ của task | CONFIRMED | `task.toml` `allowed_hosts` |
| CPU, RAM container | Không khai trong `task.toml` | UNKNOWN | — |
| Tool schema | BTC không phát tool. Đội tự định nghĩa tool trên nền `environment.exec` | OBSERVED | [KIT] không có schema nào |
| Python | ≥3.12 cho harness; container dùng 3.12.16 | CONFIRMED / OBSERVED | `pyproject.toml`; cấu hình image |

Container `main` có sẵn: tmux, curl, jq, poppler-utils, LibreOffice (calc, writer), ImageMagick, Playwright 1.65.2 với Chromium, Xvfb, xdotool. Không thấy openpyxl, pandas, Pillow hay công cụ OCR trong lịch sử build (OBSERVED, đọc metadata image, chưa pull). Lời giải mẫu tự `pip install openpyxl`.

## 3. Hạn mức

| Giới hạn | Giá trị | Loại | Nguồn |
|---|---|---|---|
| Token | 150 triệu mỗi key, chung ba model; BTC có thể đổi | CONFIRMED | [KIT] `README.md:38` |
| Request mỗi phút, số request đồng thời | Chỉ nói "gửi quá nhanh" thì 429 | UNKNOWN | [API] dòng 439 |
| Nộp vòng 1 | 5 lần/ngày theo giờ Việt Nam | CONFIRMED | `README.md:116` |
| Dung lượng gói vòng 1 | 200 MB | CONFIRMED | `README.md:111`, `track2/pack.py` |
| Nộp vòng 2 | 3 lần, dùng bản cuối | CONFIRMED | [S1] |
| Quota khi BTC chạy Private | — | UNKNOWN | — |

## 4. Nộp bài

**Vòng 1.** Chạy đủ 100 task trong một batch, mỗi task một lượt, rồi `track2 submit pack` để tạo `batch_<id>.zip`. Lệnh từ chối gói nếu key nằm trong file, nếu một task có hai lượt, hoặc nếu vượt 200 MB. Lượt trên task đã bị sửa hoặc ghép từ batch khác được 0 điểm. Mỗi mã batch chỉ dùng một lần. Leaderboard giữ batch cao nhất. Kèm báo cáo kỹ thuật tối đa 5 trang; tài liệu phải gửi đủ trong 24 giờ sau khi vòng 1 kết thúc, trễ là bị loại. [KIT] `README.md:81-125`; [S1].

**Vòng 2.** ZIP gồm Docker image, mã nguồn, tài liệu. Cấu trúc Docker image cho harness **chưa được mô tả ở đâu**: kit chỉ nói về harness chạy trong tiến trình Harbor (UNKNOWN, câu hỏi P0).

**Chạy lại.** Harbor chạy lại tối đa hai lần, chỉ khi ngoại lệ đúng tên `ServiceUnavailableError`, `InternalServerError`, `APIConnectionError`, `RateLimitError`. Hết giờ hoặc lỗi harness thì không (`README.md:95-96`). `APITimeoutError` của SDK openai không có trong danh sách, nên harness phải tự xử lý timeout (HYPOTHESIS, suy từ cách Harbor so tên lớp).

## 5. Tính điểm

| Vòng | Cách tính | Loại |
|---|---|---|
| 1 | 100% độ chính xác trên 100 task public, một lượt; không quyết định giải | CONFIRMED [S1] |
| 2 | 70% độ chính xác, 20% ổn định (đúng cả ba lượt), 10% hiệu quả token trên mỗi nhiệm vụ hoàn thành | CONFIRMED [S1] |
| 2 | Bộ Private gồm biến thể mới của dạng public **và** dạng hoàn toàn mới | CONFIRMED [S1] |
| 2 | Bằng điểm thì đội nộp bản cuối sớm hơn xếp trên | CONFIRMED [S1] |
| 2 | Độ chính xác có tính điểm một phần hay không; công thức token | UNKNOWN |

## 6. Hành vi bị loại

Theo [S1]: dùng model ngoài danh sách; truy cập mạng ngoài phạm vi; thay đổi giới hạn hoặc cấu hình chuẩn; đọc hay can thiệp bộ chấm; cài sẵn lời giải cho từng nhiệm vụ. Kit bổ sung: không sửa `track2.json`, `tasks/` hay thư mục job (`README.md:124-125`).

Hệ quả riêng của kit này: harness chạy trên host, nơi có toàn bộ `tasks/`, gồm dữ liệu khởi tạo database của task. Đọc các file đó từ harness là vi phạm `README.md:78`. Quy tắc trong mã: harness không mở đường dẫn nào ngoài mã của chính nó và `logs_dir`.

## 7. Lịch

22/12 mở · 30/12 đóng cổng · 31/12 nhận Docker (00:00–23:59) · 01/01 BTC chạy Private · 04/01 công bố · 07/01/2027 chung kết. **CONFLICT:** tiêu đề mục chung kết trên [S1] ghi 30/12/2026.

[S1] gọi công cụ dòng lệnh là `btc`; kit thật dùng `track2`. Theo kit.

## 8. Quyền sử dụng tài nguyên

Không tìm thấy điều khoản cho phép phân phối lại kit hay PDF. [S1] cấm sao chép, sử dụng mã nguồn và tài nguyên khi chưa có cho phép bằng văn bản. Vì vậy kit và PDF chỉ nằm trong `data/` (bị ignore). Tài liệu trong repo chỉ tóm tắt bằng lời của đội.
