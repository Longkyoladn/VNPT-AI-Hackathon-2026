# OPEN_QUESTIONS — Câu hỏi còn mở

> Cập nhật 2026-12-22. Mã câu hỏi giữ theo bản Phase 0 (`archive/phase0/OPEN_QUESTIONS.md`); mã N là câu mới.
> Kênh hỗ trợ kỹ thuật theo tài liệu API: vnptai@vnpt.vn, 088 956 1166.

## 1. Cần hỏi BTC ngay (P0)

| ID | Câu hỏi | Vì sao gấp | Giả định tạm |
|---|---|---|---|
| Q-D5, N1 | Gói vòng 2 cần Docker image dạng nào, khi harness của kit chạy trong tiến trình Harbor trên host chứ không trong container? Có mẫu Dockerfile hay entrypoint không? | Quyết định cách đóng gói; phát hiện muộn là mất bài | Image chứa Harbor, `track2` và gói harness |
| Q-A3 | Quota và giới hạn request mỗi phút khi BTC chạy Private: dùng key của đội hay key riêng? 150 triệu token có tính cho 3 lượt Private không? | Hết quota giữa chừng là 0 điểm | Key riêng, nhưng vẫn để dành quota |
| N-429 | Request bị 429 có trừ vào quota token không? Giới hạn mỗi phút của key là bao nhiêu, có áp dụng khi chấm Private không? Xem quota đã dùng ở đâu (tài liệu API chỉ nói cổng thông tin cuộc thi là nơi tải key)? | Đo được khoảng 9 request mỗi phút cho cả key; 4 task song song chỉ còn khoảng 22 lời gọi mỗi task | Chưa giả định; X1 đang dừng vì câu này |
| Q-C1 | Độ chính xác chấm nhị phân hay có điểm một phần? | Chiến lược khi sắp hết giờ | Nhị phân |
| Q-E1 | Playbook chung (ví dụ "đọc hết quy chế trước khi duyệt") có bị coi là cài sẵn lời giải không? Ranh giới ở đâu? | Nguy cơ bị loại | Quy tắc chung được phép; tri thức riêng của họ đề thì không |
| Q-E2 | Công cụ OCR như Tesseract cài qua apt trong container có bị coi là mô hình khác không? | Phương án dự phòng cho 40 task có ảnh | Bị cấm |
| Q-E3 | Được dùng công cụ AI hỗ trợ lập trình khi phát triển không, có phải khai báo không? | Tuân thủ | Khai báo trong báo cáo kỹ thuật |

## 2. Cần biết sớm (P1)

| ID | Câu hỏi | Giả định tạm |
|---|---|---|
| N2 | `setup()` có giới hạn riêng 360 giây. Được dùng để cài thư viện pip trong container không? | Được cài thư viện, không được xử lý đề |
| N3 | `action_log.jsonl` của task desktop dùng để làm gì? | Kiểm tra thao tác qua giao diện |
| N4 | Task web có được gọi thẳng HTTP không? Lời giải mẫu làm vậy nhưng không có quy định bằng chữ | Được |
| N5 | Task desktop có bắt buộc thao tác qua API màn hình không, nếu mạng cho phép đường khác? | Bắt buộc, không đi đường tắt |
| N6 | Lời gọi model phụ, chạy song song trong một bước, ghi vào `trajectory.json` thế nào cho hợp lệ? | Ghi từng lời gọi kèm id |
| N7 | Bộ nhớ và CPU của container là bao nhiêu khi BTC chấm? | Không giới hạn đặc biệt |
| Q-C2, Q-C3 | Công thức ổn định và công thức token. Token suy luận, token ảnh, token của lời gọi lỗi có tính không? | Tính hết |
| Q-A2b | Số request đồng thời tối đa, số ảnh tối đa mỗi request, có prompt cache không? | Đo ở E2 |
| Q-D1, Q-D3 | Giờ đóng cổng 30/12 và giờ chốt gói vòng 2 | Lấy mốc sớm hơn |
| Q-D2 | Chung kết 30/12/2026 hay 07/01/2027 (CONFLICT)? | 07/01/2027 |
| Q-E5 | Được lưu kit và PDF trong repo private, hay để ở repo công khai không? | Không |

## 3. Đã có câu trả lời

| ID | Trả lời | Nguồn |
|---|---|---|
| Q-A1 | V Flash 128K, V Swift 64K, V Pro 64K; cả ba nhận ảnh và gọi tool | PDF API |
| Q-A2 | Kiểu OpenAI Chat Completions, Bearer key | PDF API |
| Q-A3 (một phần) | 150 triệu token mỗi key, chung ba model | Kit `README.md:38` |
| Q-A4 | Có temperature, top_p, top_k, max_tokens; không thấy seed | PDF API |
| Q-A6 | Không có embedding | PDF API |
| Q-B1 | Harness chạy trên host trong Harbor, điều khiển container qua `environment` | Kit `README.md:63-79` |
| Q-B2 | Không có tool schema; đội tự định nghĩa | Kit |
| Q-B3 | Debian bookworm, Python 3.12.16, amd64 | Metadata image |
| Q-B4 | X11 dùng `xdotool` trên DISPLAY :99; desktop dùng HTTP API | Đề bài |
| Q-B6 | PyPI, Debian và host dịch vụ | `task.toml` |
| Q-B7 | 600 giây tính cho `run()`; dựng môi trường và `setup()` có giới hạn riêng | Mã Harbor (OBSERVED) |
| Q-B8 | Linux x86_64 hoặc Windows với WSL 3.0.5 | Kit `README.md:18` |
| Q-C5 | 100 task public không có grader; 6 task ví dụ có | Kit `README.md:12-13` |
| Q-D4 | `track2 submit pack` tạo `batch_<id>.zip` | Kit `README.md:105-111` |
| Q-E4 | Grader ở container riêng, không nằm trong container của agent | `task.toml` |

## 4. Việc của chủ repo

1. Cho phép nâng WSL từ 2.7.13 lên 3.0.5 (kit yêu cầu) và bật Docker Desktop.
2. Tải key ở portal, đặt vào `.env.team` trong thư mục kit. Không gửi key qua chat.
3. Cho phép dùng tối đa 0,2 triệu token cho E2.
4. Nhắc chủ repo `Longkyoladn/VNPT-AI-track-2`: repo đang công khai và chứa kit cùng PDF của BTC. Nên chuyển sang private cho tới khi BTC cho phép.
5. Gửi các câu hỏi P0 ở mục 1.
