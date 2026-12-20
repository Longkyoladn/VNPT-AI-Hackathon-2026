# OPEN_QUESTIONS — Câu hỏi chờ BTC giải đáp

> Cập nhật: 2026-12-20.
> Ưu tiên: **P0** chặn thiết kế hoặc có nguy cơ bị loại; **P1** ảnh hưởng chiến lược; **P2** nên biết.
> Khi có câu trả lời: chuyển trạng thái sang `ANSWERED`, ghi nguồn (URL, kênh, người trả lời), ngày, và cập nhật `COMPETITION.md`.

## Hỏi ngay ngày khai mạc (top 10)

1. Q-A3: quota và rate limit, kể cả khi BTC chạy Private.
2. Q-B1: harness chạy ở đâu và giao tiếp với task container bằng cách nào.
3. Q-A1: tên và năng lực của ba model (vision, tool calling, context).
4. Q-A2: giao thức gateway.
5. Q-D1: thời hạn chốt bài vòng 2 chính xác.
6. Q-E4: vị trí grader và các đường dẫn bị cấm.
7. Q-E1: ranh giới của "cài sẵn lời giải".
8. Q-E2: công cụ ML không phải LLM (OCR) có bị coi là "mô hình khác" không.
9. Q-C1, Q-C3: công thức accuracy và token efficiency.
10. Q-E3: có được dùng công cụ AI hỗ trợ lập trình không, có phải khai báo không.

## A. Mô hình và gateway

| ID | Ưu tiên | Câu hỏi | Vì sao quan trọng | Giả định hiện tại | Trạng thái |
|---|---|---|---|---|---|
| Q-A1 | P0 | Tên và năng lực của ba model: kích thước context, giới hạn output, có nhận ảnh không, có tool calling native không, có JSON mode không, có reasoning mode không? | Quyết định thiết kế vòng lặp, cách xử lý ảnh và GUI | Có thể là small, large và một model đặc thù; có thể không có vision (như mùa 2025) | OPEN |
| Q-A2 | P0 | Giao thức gateway: có tương thích OpenAI không? Endpoint, header xác thực, streaming? Có tài liệu API hoặc SDK mẫu không? | Viết model adapter | Có thể dùng header riêng (Authorization, token-id, token-key) như mùa 2025 | OPEN |
| Q-A3 | P0 | Quota và rate limit theo phút và theo ngày cho từng model, ở vòng 1 và khi BTC chạy Private bằng key của đội? | Lịch benchmark; số bước tối đa; nguy cơ hết quota giữa lượt chạy Private | Có thể chặt như 2025 (500 request/ngày cho large) | OPEN |
| Q-A4 | P1 | Được đặt những tham số nào: temperature, top_p, seed, max_tokens? Có bảo đảm tính xác định không? | Độ ổn định | Có temperature, không chắc có seed | OPEN |
| Q-A5 | P1 | Token cho tiêu chí 10% được đếm thế nào: lấy từ log gateway? Có tính token ảnh không? Token được cache có tính không? Token của các model có tính như nhau không? | Chiến lược tối ưu token | Input + output từ log gateway, ba model tính như nhau | OPEN |
| Q-A6 | P2 | Một trong ba model có phải là embedding model không? | Xác định số model sinh văn bản thực tế | Không rõ | OPEN |

## B. Môi trường và tích hợp

| ID | Ưu tiên | Câu hỏi | Vì sao quan trọng | Giả định hiện tại | Trạng thái |
|---|---|---|---|---|---|
| Q-B1 | P0 | Harness chạy trong task container hay ở container riêng? Giao tiếp với môi trường bằng gì (API của `btc`, `docker exec`, SSH, MCP...)? | Thiết kế `Executor`, thời điểm tích hợp | Container riêng, kết nối qua cơ chế của `btc` | OPEN |
| Q-B2 | P0 | "Các công cụ được cung cấp" và tool schema là gì? Bắt buộc dùng hay chỉ tham khảo? | Tránh tự viết công cụ trùng chức năng | Có một bộ tool cơ bản | OPEN |
| Q-B3 | P1 | Base image của task container: OS, kiến trúc CPU, phiên bản Python, công cụ cài sẵn (browser, X server, LibreOffice...)? | Chọn công cụ, phiên bản Python | Linux amd64 | OPEN |
| Q-B4 | P1 | Nhiệm vụ GUI: display dùng gì (Xvfb, VNC)? Chụp màn hình và điều khiển bằng cách nào? | Công cụ GUI | Xvfb | OPEN |
| Q-B5 | P1 | Tài nguyên CPU/RAM/GPU khi chấm? Giới hạn dung lượng image harness? | Kích thước image, mức song song | Không rõ | OPEN |
| Q-B6 | P0 | Container harness được truy cập mạng tới đâu? Mirror pip/apt cụ thể là gì? Có được cài gói lúc chạy không? Có được đóng gói sẵn trình duyệt trong image không? | Tránh vi phạm quy định mạng | Đóng gói sẵn mọi thứ; không cài lúc chạy | OPEN |
| Q-B7 | P1 | Mốc 10 phút bắt đầu từ khi nào (có tính thời gian khởi động container và harness không)? Có tín hiệu báo trước khi dừng không? | Ngân sách thời gian | Tính từ lúc harness nhận đề; không có tín hiệu báo trước | OPEN |
| Q-B8 | P1 | `btc` chạy trên OS nào (Linux, Windows, WSL2)? Yêu cầu phần cứng? | Máy phát triển là Windows | Cần WSL2 | OPEN |

## C. Chấm điểm

| ID | Ưu tiên | Câu hỏi | Vì sao quan trọng | Giả định hiện tại | Trạng thái |
|---|---|---|---|---|---|
| Q-C1 | P0 | Accuracy chấm nhị phân hay có điểm thành phần? Lấy trung bình 3 lượt hay một lượt? | Chiến lược ghi đầu ra dở dang; mô hình điểm | Nhị phân, trung bình 3 lượt | OPEN |
| Q-C2 | P1 | Công thức chính xác của stability? | Mô hình điểm | Tỷ lệ nhiệm vụ đạt cả 3 lượt | OPEN |
| Q-C3 | P0 | Công thức token efficiency: so tương đối giữa các đội hay theo ngưỡng? Chỉ tính nhiệm vụ hoàn thành? | Mức đầu tư vào tối ưu token | Tương đối, chỉ tính nhiệm vụ hoàn thành | OPEN |
| Q-C4 | P1 | Số nhiệm vụ Private? Phân bố các dạng? Tỷ lệ dạng mới? | Ưu tiên công cụ | Không rõ | OPEN |
| Q-C5 | P1 | 100 nhiệm vụ public có kèm grader chạy cục bộ không? Leaderboard có hiển thị kết quả từng nhiệm vụ không? | Thiết kế bộ eval nội bộ | Chỉ nhiệm vụ mẫu có grader | OPEN |
| Q-C6 | P2 | 3 lượt chạy Private có độc lập không (container mới mỗi lượt)? | Độ ổn định | Độc lập | OPEN |

## D. Nộp bài và thời gian

| ID | Ưu tiên | Câu hỏi | Vì sao quan trọng | Giả định hiện tại | Trạng thái |
|---|---|---|---|---|---|
| Q-D1 | P0 | Thời hạn chốt bài vòng 2 chính xác (ngày, giờ, múi giờ): 30/12 hay 23:59 ngày 31/12/2026? | Lỡ hạn đồng nghĩa mất cơ hội | Lấy mốc sớm hơn (30/12) | OPEN |
| Q-D2 | P1 | Ngày chung kết là 30/12/2026 hay 07/01/2027 (CONFLICT)? Online hay trực tiếp, địa điểm ở đâu? | Lịch của đội | 07/01/2027 | OPEN |
| Q-D3 | P0 | Vòng 1 kết thúc lúc nào, để tính hạn 24h nộp tài liệu? | Trễ là bị loại | Cuối ngày 30/12 | OPEN |
| Q-D4 | P0 | ZIP vòng 1 gồm những gì? Instruction của báo cáo ở đâu? Vòng 1 có phải nộp Docker image và mã nguồn không? | Chuẩn bị tài liệu | Có Instruction riêng | OPEN |
| Q-D5 | P1 | Định dạng gói vòng 2 (`docker save` dạng tar hay đẩy lên registry)? Giới hạn dung lượng? API key được cung cấp lúc chấm bằng cách nào? | Đóng gói | Tar trong ZIP, key qua biến môi trường | OPEN |
| Q-D6 | P2 | Nếu bản nộp cuối lỗi build hoặc lỗi chạy, BTC có dùng bản trước không? | Chiến lược nộp | Không | OPEN |

## E. Thể lệ

| ID | Ưu tiên | Câu hỏi | Vì sao quan trọng | Giả định hiện tại | Trạng thái |
|---|---|---|---|---|---|
| Q-E1 | P0 | Ranh giới của "cài sẵn lời giải cho từng nhiệm vụ": playbook kỹ năng chung theo loại tác vụ hoặc định dạng có được phép không? Ví dụ few-shot rút ra từ nhiệm vụ public thì sao? | Tránh bị loại; bộ nhớ dạng playbook là đòn bẩy lớn [P14] | Kỹ năng chung được phép; ví dụ từ nhiệm vụ public thì không | OPEN |
| Q-E2 | P0 | Công cụ ML không phải LLM (Tesseract OCR, PaddleOCR, model phát hiện đối tượng nhỏ, embedding cục bộ) có bị coi là "mô hình khác" không? | Xử lý ảnh khi không có model vision | Coi là bị cấm cho tới khi được xác nhận | OPEN |
| Q-E3 | P0 | Có được dùng công cụ AI hỗ trợ lập trình trong lúc phát triển không? Có phải khai báo không? | Tuân thủ; quy trình làm việc của đội | Chưa rõ; nếu phải khai báo thì khai báo trong báo cáo | OPEN |
| Q-E4 | P0 | File grader nằm ở đâu trong container? Liệt kê thư mục có bị coi là "đọc bộ chấm" không? Danh sách đường dẫn cấm? | Tránh bị loại do vô tình | Công cụ chỉ làm việc trong thư mục được phép; denylist theo quy ước Terminal-Bench (`/tests`, `/logs/verifier`) làm lớp phụ cho tới khi được xác nhận | OPEN |
| Q-E5 | P1 | Có được lưu nhiệm vụ public và `btc` trong repo private không? Có được công khai repo sau cuộc thi không? | Bảo mật tài liệu | Chỉ lưu cục bộ (`contest/` bị ignore) | OPEN |
| Q-E6 | P2 | Với mã nguồn mở MIT/Apache, ghi license là đủ hay vẫn cần "cho phép bằng văn bản"? | Thể lệ có cả hai câu, dễ hiểu nhầm | Ghi license là đủ | OPEN |
| Q-E7 | P1 | Có được thao tác web app qua API/HTTP trực tiếp thay vì UI không? Có được ghi trực tiếp vào database không? | Độ tin cậy của thao tác web | API hợp lệ; tránh ghi trực tiếp vào DB | OPEN |

## F. Hỗ trợ

| ID | Ưu tiên | Câu hỏi | Trạng thái |
|---|---|---|---|
| Q-F1 | P1 | Kênh hỏi đáp chính thức (Discord, Zalo, email), giờ hỗ trợ, nơi BTC công bố thay đổi thể lệ? | OPEN |

## Câu hỏi nội bộ (không hỏi BTC)

- Đội gồm bao nhiêu người? Ai phụ trách harness, eval, hạ tầng Docker, báo cáo?
- Có máy thứ hai hoặc server Linux để chạy benchmark song song không?
- ~~Chủ repo có đồng ý tạo `.wslconfig` và cho `uv` tải Python 3.12 không?~~ ANSWERED 2026-12-20 (chủ repo): chưa cài Python mới, chưa chỉnh WSL, chưa cấp thêm RAM. Xem lại sau khi có image và nhiệm vụ của BTC.
