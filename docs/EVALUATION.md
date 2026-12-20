# EVALUATION — Phương pháp đánh giá

> Trạng thái: phương pháp. Bộ công cụ `eval/` chỉ viết sau khi biết định dạng nhiệm vụ và đầu ra của `btc`.

## 1. Mục tiêu

Ước lượng cục bộ điểm Private (70/20/10). Quyết định thay đổi harness dựa trên bằng chứng, không dựa trên cảm giác hay leaderboard public.

## 2. Chỉ số

| Chỉ số | Định nghĩa | Proxy cho |
|---|---|---|
| `acc` | Tỷ lệ nhiệm vụ đạt trong một lượt; báo cáo trung bình qua các lượt | Độ chính xác |
| `pass^3` | Tỷ lệ nhiệm vụ đạt ở cả 3 lượt độc lập [P28] | Độ ổn định |
| `p_i` | Tỷ lệ đạt của nhiệm vụ i qua k lượt | Phát hiện nhiệm vụ "chập chờn" |
| `tok/solved` | Trung vị và tổng token (input, output, theo từng model) trên các nhiệm vụ đạt | Hiệu quả token |
| `time` | Thời gian chạy; tỷ lệ chạm mốc wrap-up và mốc dừng cứng | Rủi ro hết giờ |
| `calls` | Số lời gọi model mỗi nhiệm vụ | Quota |
| `err_class` | Nhóm lỗi (§5) | Thứ tự ưu tiên sửa |

Điểm tổng hợp cục bộ, theo giả định (công thức thật của BTC là UNKNOWN):

```text
S = 70·acc + 20·pass^3 + 10·T
```

T chưa xác định được, nên tạm thời báo cáo token thô, không gộp vào S.

## 3. Nhiễu thống kê

Tính toán theo phân phối nhị thức, coi các nhiệm vụ độc lập:

| Số nhiệm vụ | Sai số chuẩn khi p = 0.4 hoặc 0.6 | Khi p = 0.8 |
|---|---|---|
| 30 | 8.9 điểm % | 7.3 |
| 100 | 4.9 | 4.0 |
| 300 | 2.8 | 2.3 |

- Hai cấu hình **giống hệt nhau** (p = 0.6), mỗi cấu hình chạy 100 nhiệm vụ một lần: xác suất chênh nhau từ 5 nhiệm vụ trở lên là 52%, từ 10 nhiệm vụ trở lên là 17%. Vì vậy, chênh vài nhiệm vụ giữa hai lần submit leaderboard chưa nói lên điều gì.
- So sánh cặp trên cùng bộ nhiệm vụ, dùng McNemar exact trên các nhiệm vụ cho kết quả khác nhau. Số nhiệm vụ được sửa / bị hỏng và p-value tương ứng: 6/0 → khoảng 0.03; 5/0 → 0.06; 9/2 → 0.07; 10/3 → 0.09; 12/4 → 0.08.

Quy tắc quyết định:

1. Luôn so sánh cặp: cùng nhiệm vụ, cùng số lượt.
2. Để xác nhận, chỉ chạy lại **các nhiệm vụ cho kết quả khác nhau**, rẻ hơn chạy lại toàn bộ.
3. Nhận thay đổi khi hiệu số (sửa − hỏng) dương rõ ràng sau khi xác nhận và không xuất hiện nhóm lỗi mới. Nếu accuracy hoà nhưng token hoặc thời gian giảm, vẫn nhận.
4. Thay đổi không chứng minh được lợi ích thì không nhận, để harness giữ đơn giản.

## 4. Bộ nhiệm vụ đánh giá nội bộ

| Tập | Nội dung | Dùng khi |
|---|---|---|
| smoke (~10) | Phân tầng theo loại nhiệm vụ | Sau mỗi thay đổi; chạy trong vài phút |
| dev (~30) | Phân tầng, cố định | So sánh cặp |
| full (100 public) | Toàn bộ | Regression hằng đêm, trước khi submit |
| holdout theo loại | 1–2 loại nhiệm vụ không dùng khi tinh chỉnh prompt và tool | Ước lượng khả năng tổng quát hoá cho "dạng mới" |
| tự tạo | Nhiệm vụ do đội viết theo định dạng Harbor hoặc của BTC, cho các dạng chưa có trong public | Kiểm tra dạng mới |
| injection | Biến thể nhiệm vụ có chỉ dẫn độc hại trong file hoặc trang web | Kiểm tra guard |

Lưu ý:

- INFERRED: có thể chỉ nhiệm vụ mẫu mới có grader cục bộ, còn 100 nhiệm vụ public thì không (Q-C5). Khi đó: dùng nhiệm vụ mẫu cộng nhiệm vụ tự tạo có checker, và đọc thủ công đầu ra public của dev subset. Checker tự viết chỉ nằm trong `eval/`, không bao giờ vào image harness.
- Nhiệm vụ tự tạo không được sao chép nội dung nhiệm vụ public vào harness.

## 5. Phân loại lỗi

| Mã | Nhóm | Ví dụ | Hướng sửa thường gặp |
|---|---|---|---|
| SPEC | Sai đặc tả đầu ra | Sai đường dẫn, tên file, định dạng, cột | Checklist, verifier |
| UNDERSTAND | Hiểu sai đề tiếng Việt | Bỏ sót điều kiện | Prompt hiểu đề |
| EXEC | Lỗi thực thi | Lệnh sai, thiếu thư viện, code lỗi | Tool, môi trường, hướng dẫn |
| CONTENT | Nội dung sai | Tính sai, trích sai dữ liệu | Dùng Python thay vì tính nhẩm; kiểm tra chéo |
| TIMEOUT | Hết giờ | Doom loop, lệnh treo, suy luận dài | Budget, phát hiện lặp, timeout lệnh |
| LOOP | Lặp | Sửa một file quá nhiều lần | Phát hiện lặp, lập lại kế hoạch |
| VERIFY | Verifier báo đạt nhưng thực tế sai | Kiểm tra hời hợt | Thêm kiểm tra xác định |
| ENV | Lỗi môi trường, hạ tầng | Container, mạng, `btc` | Sửa hạ tầng, không phải harness |
| API | Lỗi gateway | 429, 5xx, timeout | Retry, quota |
| INJECT | Làm theo chỉ dẫn nằm trong dữ liệu | | Guard, tách bạch dữ liệu |
| GUI/WEB | Lỗi tương tác giao diện | Click sai, không chờ trang tải | Công cụ browser, GUI |

Các nhóm này tương ứng với ba nhóm execution, coherence, verification của [P13].

## 6. Benchmark ba model của BTC (D0–D1)

Mục tiêu: chọn model chính và tham số trong vài giờ, với ngân sách lời gọi nhỏ vì chưa biết quota (Q-A3).

| # | Thử nghiệm | Đo | Số lời gọi ước tính mỗi model |
|---|---|---|---|
| 1 | Kết nối, xác thực, mã lỗi (sai key, vượt rate limit) | Đúng giao thức; có `Retry-After` không | 3 |
| 2 | Độ trễ với prompt ngắn và dài (khoảng 1k và 8k token) | Thời gian p50, p95 | 6 |
| 3 | Tool calling native | Tỷ lệ gọi đúng tool, JSON hợp lệ | 10 |
| 4 | Giao thức văn bản (phương án dự phòng) | Tỷ lệ tuân thủ định dạng | 10 |
| 5 | Hiểu đề tiếng Việt, xuất checklist | So với checklist viết tay trên nhiệm vụ mẫu | 10 |
| 6 | Sinh code Python nhỏ, chạy cục bộ | Tỷ lệ chạy đúng | 5 |
| 7 | Vision (nếu có): đọc chữ trong ảnh, định vị phần tử | Đúng hay sai | 5 |
| 8 | Tính xác định: cùng một prompt 5 lần, temperature thấp nhất | Tỷ lệ kết quả trùng khớp | 5 |
| 9 | Đếm token: so `usage` trả về với ước lượng | Sai lệch | 0 (dùng lại log) |
| 10 | Giới hạn context, nếu tài liệu không ghi | Lỗi khi vượt | 2–4 |

Tổng khoảng 55–60 lời gọi mỗi model. Sau micro-benchmark, chạy harness baseline trên toàn bộ nhiệm vụ mẫu với model tốt nhất, và với model thứ hai nếu quota cho phép.

## 7. Trace và log

Mỗi nhiệm vụ, mỗi lượt có một file JSONL. Trường tối thiểu: `run_id`, `commit`, `config_hash`, `task_id`, `run_index`, `step`, `t_start`, `t_end`, `model`, `input_tokens`, `output_tokens`, `action_type`, `action_summary`, `exit_code`, `observation_chars`, `error`, `budget_state`.

Bảng tổng hợp có một dòng mỗi nhiệm vụ: đạt hay không, lý do, token, thời gian. Secret được lọc trước khi ghi.

## 8. Cấu hình benchmark trên máy hiện tại

Máy: Ryzen 7 8845HS 8C/16T, RAM 15.3 GB (chỉ trống 2.4 GB lúc kiểm tra), đĩa C trống 139.9 GB, Docker Desktop chạy trên WSL2.

Việc cần làm trước:

- Bật Docker Desktop, chạy `docker info` để xem NCPU và MemTotal thực của VM WSL2. Theo tài liệu WSL, mặc định VM dùng tối đa 50% RAM, khoảng 7.6 GB trên máy này. Cần đo lại.
- Tuỳ chọn, cần chủ máy đồng ý vì là cấu hình hệ thống: tạo `%UserProfile%\.wslconfig` với `memory=10GB`, `processors=12`, `swap=8GB`.

Khi chạy:

- Chạy song song: bắt đầu với 1 nhiệm vụ để đo RAM và CPU bằng `docker stats`. Mặc định 2. Chỉ lên 3 với nhiệm vụ CLI nhẹ và khi còn ít nhất 6 GB RAM trống. Nhiệm vụ có browser hoặc GUI: tối đa 2.
- Đóng ứng dụng nặng khi chạy full; ưu tiên chạy full vào ban đêm.
- Nếu build hoặc IO chậm do bind mount từ ổ Windows, cân nhắc clone repo vào filesystem của WSL.
- Dọn image Docker định kỳ (chủ máy quyết định).

Thời gian ước tính cho một lượt 100 nhiệm vụ:

| Trung bình mỗi nhiệm vụ | Song song 1 | Song song 2 | Song song 3 |
|---|---|---|---|
| 3 phút | 5.0 giờ | 2.5 giờ | 1.7 giờ |
| 5 phút | 8.3 giờ | 4.2 giờ | 2.8 giờ |
| 10 phút (trần) | 16.7 giờ | 8.3 giờ | 5.6 giờ |

Số lời gọi model mỗi lượt: 100 × (10–25) = 1.000–2.500 lời gọi. Cần đối chiếu với quota (Q-A3) trước khi lên lịch. Chạy song song cũng tiêu quota theo phút nhanh hơn.

## 9. Chống overfitting Public Test

- Thư mục `harness/` không được chứa ID, tên file hay chuỗi đặc trưng của nhiệm vụ public. Kiểm tra tự động: một script quét `harness/`, tìm n-gram dài (ví dụ từ 8 từ trở lên) trùng với nội dung đề public. Chạy trước mỗi lần đóng gói.
- Quy tắc và playbook phát biểu ở mức công cụ, định dạng hoặc kỹ năng, ví dụ "với file .xlsx, kiểm tra lại bằng openpyxl sau khi ghi". Không phát biểu ở mức nhiệm vụ cụ thể.
- Theo dõi chênh lệch kết quả giữa dev và holdout. Chênh lớn là dấu hiệu overfit.
- Leaderboard chỉ dùng để kiểm tra quy trình đóng gói và xu hướng lớn, không dùng để tinh chỉnh từng nhiệm vụ.

## 10. Tái lập trong Docker sạch

1. Build image từ đầu (`--no-cache`) trên builder mới. Không phụ thuộc file nằm ngoài repo.
2. Khoá phiên bản dependency. Ghi digest của base image.
3. Chạy với mạng bị giới hạn giống thể lệ. Xác nhận không có truy cập mạng ngoài gateway và dịch vụ nhiệm vụ, bằng log DNS hoặc network policy chặn.
4. Chạy nhiệm vụ mẫu trong container sạch; so kết quả với lượt chạy dev.
5. Kiểm tra line ending, quyền thực thi của script, encoding UTF-8, đường dẫn có dấu tiếng Việt.
6. Ghi lệnh tái lập đầy đủ vào báo cáo kỹ thuật (tối đa 5 trang).
7. Thử trên một máy hoặc bản WSL khác nếu có.
