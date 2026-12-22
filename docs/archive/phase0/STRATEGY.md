# STRATEGY — Chiến lược thi đấu

> Không dự đoán thành tích. Các phân tích định lượng dưới đây dựa trên giả định được ghi rõ. Công thức chấm thật là UNKNOWN (Q-C1 đến Q-C3).

## 1. Phân tích hàm điểm

### 1.1 Mô hình giả định

Giả định A (INFERRED):

- Mỗi nhiệm vụ i có xác suất thành công p_i ở mỗi lượt, và 3 lượt độc lập với nhau.
- Accuracy là tỷ lệ đạt trung bình.
- Stability là tỷ lệ nhiệm vụ đạt cả 3 lượt, có kỳ vọng bằng p_i^3.

Khi mọi nhiệm vụ có cùng p, phần điểm từ hai tiêu chí đầu là 70·p + 20·p^3:

| p | 70p | 20p^3 | Tổng (trên 90) |
|---|---|---|---|
| 0.5 | 35.0 | 2.5 | 37.5 |
| 0.6 | 42.0 | 4.3 | 46.3 |
| 0.8 | 56.0 | 10.2 | 66.2 |
| 0.9 | 63.0 | 14.6 | 77.6 |
| 1.0 | 70.0 | 20.0 | 90.0 |

### 1.2 Hệ quả

1. **Tính nhất quán đáng giá bằng vài điểm accuracy.** Cùng accuracy trung bình 0.8:
   - Harness "chập chờn", mọi nhiệm vụ có p = 0.8: 56 + 10.2 = 66.2 điểm.
   - Harness "xác định", 80% nhiệm vụ luôn đạt và 20% luôn trượt: 56 + 16 = 72.0 điểm.

   Chênh lệch 5.8 điểm chỉ đến từ độ nhất quán.
2. **Ưu tiên biến nhiệm vụ chập chờn thành nhiệm vụ luôn đạt.** Một nhiệm vụ có p = 0.7 chỉ đóng góp 0.34 vào stability. Tìm nguyên nhân gốc (đường đi ngẫu nhiên, thiếu kiểm tra, phụ thuộc thời gian) thay vì thêm retry mù.
3. **Token chỉ chiếm 10% và có thể chỉ tính trên nhiệm vụ hoàn thành (I6).** Trên 100 nhiệm vụ, mỗi nhiệm vụ đạt thêm đáng khoảng 0.7 điểm accuracy và tới 0.2 điểm stability. Không đánh đổi accuracy lấy token. Cắt token ở chỗ lãng phí trước: observation dài, ảnh gửi lặp lại, lời gọi phụ không cần thiết.
4. **Khi bằng điểm, đội nộp bản cuối sớm hơn được xếp trên.** Không nộp lại vào phút cuối chỉ vì một cải thiện nhỏ chưa chắc chắn.

## 2. Tổng quát hoá cho nhiệm vụ chưa gặp

- Khám phá môi trường lúc chạy bằng probe, thay vì giả định cấu trúc có sẵn.
- Công cụ tổng quát, mô tả theo năng lực (đọc PDF, sửa bảng tính, thao tác web), không theo loại nhiệm vụ.
- Prompt nêu nguyên tắc (đọc kỹ yêu cầu đầu ra, kiểm tra bằng thực thi), không chứa ví dụ cụ thể từ nhiệm vụ public. Nếu cần ví dụ, dùng ví dụ tự viết và đa dạng, tránh few-shot đồng dạng [B5].
- Đánh giá trên holdout theo loại và trên nhiệm vụ tự tạo (`EVALUATION.md` §4).
- [P14]: phần cấu trúc (tool, middleware, bộ nhớ) chuyển giao giữa các nhiệm vụ và model tốt hơn chiến lược viết bằng văn xuôi trong prompt. Kết quả này đo trên model frontier; với model VNPT phải kiểm chứng lại (`RESEARCH.md` §7).

## 3. Giảm hallucination

- Mọi dữ kiện lấy từ observation (đọc file, chạy lệnh), không lấy từ trí nhớ của model.
- Tính toán, đếm, sắp xếp, lọc, xử lý ngày tháng: làm bằng Python.
- Trích dữ liệu: dùng parser (CSV, Excel, PDF, HTML) trước, LLM sau.
- Trước khi kết luận, đọc lại đầu ra đã ghi.
- Tiếng Việt: chuẩn hoá Unicode NFC khi so khớp chuỗi. Giữ đúng định dạng số và ngày theo yêu cầu của đề (dd/mm/yyyy, dấu thập phân), không tự ý "sửa". Mọi file ghi ra dùng UTF-8.
- Không bịa đường dẫn hay tên cột: kiểm tra tồn tại trước khi dùng.

## 4. Dùng Python và công cụ xác định thay LLM

| Việc | Công cụ xác định | LLM chỉ dùng để |
|---|---|---|
| Liệt kê, nhận dạng file | `ls`, `file`, kích thước, phần mở rộng | — |
| Đọc CSV, Excel | pandas, openpyxl | Chọn cột theo ngữ nghĩa |
| Đọc PDF | pypdf, pdfplumber | Hiểu nội dung |
| Tính toán, thống kê | Python | Viết code |
| Chuyển định dạng, ghi file | Thư viện chuẩn | — |
| Kiểm tra định dạng đầu ra | Parse lại, so schema | — |
| Ngày giờ, múi giờ | datetime, zoneinfo | — |
| Trích theo mẫu | re | Đề xuất pattern |
| Trạng thái web app | Gọi HTTP/API hoặc đọc lại UI | — |

LLM dùng cho: hiểu đề, lập kế hoạch, viết code, quyết định về ngữ nghĩa, xử lý tình huống ngoại lệ.

## 5. Xác minh kết quả thực tế

- Lập checklist từ đề trước khi làm.
- Sau khi làm, kiểm tra xác định: file tồn tại, parse được, đúng schema, giá trị hợp lệ, không rỗng.
- Với web app: đọc lại trạng thái sau mỗi thao tác quan trọng.
- So kết quả với đề, không so với kế hoạch của chính agent.
- Verifier dùng LLM chỉ là tín hiệu phụ; độ đồng thuận với đánh giá chuẩn khoảng 74–93% [P8].

## 6. Phục hồi sau lỗi thực thi

- Lỗi gateway: retry có backoff và jitter, tôn trọng `Retry-After`, bỏ qua khi không đủ thời gian. Chuyển sang model dự phòng sau N lỗi liên tiếp.
- Lỗi công cụ: trả lỗi ngắn gọn cho model. Đây là phản hồi từ bên ngoài, có ích cho việc tự sửa.
- Lặp: sau N lần sửa cùng một file hoặc gặp cùng một lỗi, chèn yêu cầu đổi cách tiếp cận.
- Thao tác không idempotent (gửi form, ghi database): kiểm tra trạng thái trước khi thử lại, tránh tạo bản ghi trùng.
- Exception trong harness: bắt ở vòng ngoài cùng. Dù lỗi gì vẫn chạy kiểm tra cuối và ghi trace.

## 7. Quản lý thời gian 10 phút

- Ngân sách khởi điểm ở `ARCHITECTURE.md` §3.5. Đây là giá trị khởi điểm, chưa chốt; hiệu chỉnh theo độ trễ gateway và phân bố thời gian đo được.
- Chèn thời gian còn lại vào context, vì agent ước lượng thời gian kém [B1].
- Ghi đầu ra ngay khi có phương án khả dĩ, ghi nguyên tử, rồi mới cải thiện.
- Đặt timeout cho từng lệnh. Lệnh dài chạy nền và kiểm tra định kỳ.
- Không dùng mức suy luận cao nhất cho mọi bước. [B1]: toàn bộ ở mức xhigh đạt 53.9% do timeout, so với 63.6% ở mức high. Nếu model có reasoning mode, dùng mức cao cho plan và verify, mức vừa cho thực thi ("reasoning sandwich"). Cần đo lại.

## 8. Độ ổn định

- Dùng temperature thấp nhất được phép, và seed nếu gateway hỗ trợ (Q-A4).
- Harness không có yếu tố ngẫu nhiên: thứ tự tool cố định, serialize JSON xác định, sắp xếp danh sách file.
- Ưu tiên đường đi xác định (code, parser) hơn tương tác tự do.
- Đo pass^3 cục bộ trên dev subset. Danh sách nhiệm vụ chập chờn là backlog ưu tiên.
- Chỉ retry lỗi tạm thời (mạng, 5xx), không retry để "thử vận may" về nội dung.
- Ba lượt chạy Private đi qua gateway thật. Độ trễ và lỗi 429 lúc cao điểm, khi có thể nhiều đội cùng chạy, có thể khác lúc phát triển. Cần timeout an toàn và backoff.

## 9. Hiệu quả token

- System prompt ngắn, mô tả tool ngắn, ít tool.
- Dùng environment card thay cho việc để model tự `ls` nhiều lần [B1].
- Mask observation cũ, cắt phần giữa của output dài, đọc file theo trang [P12].
- Ảnh chỉ gửi khi cần, thu nhỏ hoặc crop, không gửi lại.
- Một hành động code có thể làm nhiều việc cùng lúc [P3].
- Dừng ngay khi verifier đạt, không gọi LLM "kiểm tra lại cho chắc".
- Giữ prefix ổn định nếu gateway có cache. Chưa rõ cache có làm giảm số token theo cách BTC đếm hay không (Q-A5).
- [P13]: số token và số bước không tương quan với thành công, nên cắt bước thừa ít rủi ro.

## 10. Public Test, leaderboard và nộp bài

- Leaderboard vòng 1 chỉ để tham khảo. Dùng để xác nhận quy trình `btc` và đóng gói ZIP chạy đúng, và để thấy xu hướng lớn.
- Mỗi lần submit là một lượt đủ 100 nhiệm vụ, mỗi nhiệm vụ một lượt, mất nhiều giờ. Thực tế chỉ được 1–2 lần mỗi ngày. Lên lịch chạy ban đêm.
- Không tối ưu theo biến động nhỏ của leaderboard. Chênh lệch ±5 nhiệm vụ là nhiễu bình thường (`EVALUATION.md` §3).
- Vòng 2 có 3 lần nộp:
  - v1 nộp sớm làm bản an toàn, ngay khi qua checklist tái lập.
  - v2 nộp khi có cải thiện đã được xác nhận.
  - v3 để dành cho sửa lỗi nghiêm trọng.

  Mỗi bản phải qua `EVALUATION.md` §10.
- Chuẩn bị khung báo cáo kỹ thuật 5 trang từ sớm, vì hạn nộp tài liệu chỉ 24h và trễ hạn là bị loại.

## 11. Rủi ro lớn nhất

| # | Rủi ro | Mức | Giảm thiểu |
|---|---|---|---|
| R1 | Quota hoặc rate limit không đủ cho phát triển và cho lượt chạy Private (dùng key của đội) | Cao | Hỏi Q-A3 ngay; benchmark model theo tầng (`EVALUATION.md` §6); phát triển trên smoke và dev subset; full regression chỉ khi cần (`EVALUATION.md` §4.1); đo số lời gọi mỗi nhiệm vụ; runner biết quota và có resume |
| R2 | Model yếu ở tool calling, viết code, tiếng Việt hoặc vision | Cao | Benchmark theo tầng ở D0; giao thức văn bản dự phòng; dồn việc sang công cụ xác định; chuyển sang workflow xác định theo pha nếu cần (`ARCHITECTURE.md` §2.3) |
| R3 | Chưa rõ cách harness kết nối task container, dẫn tới tích hợp muộn | Cao | Interface `Executor` trừu tượng; chạy end-to-end với nhiệm vụ mẫu ở D0–D1 |
| R4 | Vô tình đọc file grader và bị loại | Hậu quả rất cao | Giới hạn công cụ và phạm vi truy cập theo quy định BTC; cấm lệnh quét filesystem; audit trace; denylist chỉ là lớp phụ (`ARCHITECTURE.md` §3.6); hỏi Q-E4 |
| R5 | Truy cập mạng ngoài phạm vi (tải browser, telemetry của thư viện, pip từ mirror khác) | Hậu quả rất cao | Đóng gói sẵn; audit dependency; chạy thử với mạng bị chặn |
| R6 | Vượt 10 phút mà chưa có đầu ra | Trung bình | Budget manager; ghi đầu ra sớm; timeout lệnh |
| R7 | Mơ hồ về thời hạn chốt bài, dẫn tới lỡ hạn nộp | Trung bình | Hỏi Q-D1; nộp v1 sớm |
| R8 | Overfit public | Trung bình | Holdout theo loại; kiểm tra n-gram; playbook tổng quát |
| R9 | Prompt injection trong dữ liệu nhiệm vụ | Trung bình | Guard ở tầng công cụ; tách bạch dữ liệu; test injection |
| R10 | Lỗi khi chuyển từ Windows sang Linux (CRLF, quyền thực thi, đường dẫn) | Trung bình | `.gitattributes`; build và test trong container |
| R11 | RAM 15 GB giới hạn số tác vụ song song, vòng lặp phát triển chậm | Trung bình | Dùng subset; chạy đêm; song song 2 |
| R12 | Trễ hạn 24h nộp tài liệu vòng 1 và bị loại | Ít khả năng xảy ra, hậu quả cao | Có khung báo cáo từ D1, cập nhật dần |
| R13 | Vi phạm license khi mượn mã | Thấp | Ghi license từng dependency; không chép mã từ repo không có license |
| R14 | Playbook bị coi là "cài sẵn lời giải" | Trung bình | Hỏi Q-E1; giữ playbook ở mức kỹ năng tổng quát |
| R15 | Nhân lực: đội ít người thì khối lượng 8 ngày rất lớn | UNKNOWN | Ưu tiên theo ROADMAP; cắt bớt phần GUI nếu tỷ trọng thấp |
