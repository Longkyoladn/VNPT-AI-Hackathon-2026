# EXPERIMENT_MATRIX — Ma trận thí nghiệm

> Cập nhật 2026-12-22, Phase 1.5. **Chưa chạy thí nghiệm nào.** Mọi mục từ tầng 1 trở đi cần người dùng cho phép dùng quota.
> Thay phần E3–E9 của `EXPERIMENT_PLAN.md`; E0, E1, E2, tập task, holdout và milestone ở đó vẫn dùng.
> Mã `[Rx]` ở `COMPETITIVE_RESEARCH.md` §10; `KT-A`, `A+` ở `ARCHITECTURE_CANDIDATES.md`.

## 1. Đo được chênh lệch nhỏ đến đâu

100 đề public không có grader. Chạy ba lượt mỗi đề, chênh lệch tối thiểu giữa hai bản để thấy được (2 sai số chuẩn, giả định phương sai trong từng đề 0,12):

| Tập | Số đề × lượt | Chênh lệch nhỏ nhất thấy được |
|---|---|---|
| Smoke | 8 × 3 | 20 điểm |
| Dev | 20 × 3 | 13 điểm |
| Tất cả trừ holdout | 82 × 3 | 6 điểm |

[R27] cũng kết luận vài lượt chạy không phân hạng được agent. Vì vậy:

1. **Đo thành phần trước, đo cả đề sau.** Một bộ 300 trường tự tạo có sai số khoảng 2,5 điểm, rẻ hơn chạy đề hàng chục lần.
2. Ở mức đề, quyết định bằng **số đo cơ chế**: số lượt gọi, token, số lần hết giờ, số lỗi ghi. Tỷ lệ đạt chỉ dùng để phát hiện thụt lùi lớn.
3. Mỗi thí nghiệm đổi đúng một thứ, ghi ngưỡng giữ hoặc bỏ **trước khi chạy**.
4. Chạy xen kẽ hai bản trong cùng khoảng thời gian, để tải của gateway không làm lệch kết quả.

## 2. Tầng 0 — Không tốn token

| ID | Câu hỏi | Cách làm | Giữ hoặc bỏ |
|---|---|---|---|
| X0.1 (E0) | Môi trường chạy được không? | `track2 doctor`, chạy lời giải mẫu 6 đề ví dụ | Phải 6/6 mới đi tiếp |
| X0.2 (E1) | Điểm nhị phân hay từng phần? | Agent giả ghi thiếu một phần | Quyết định cách xử lý lúc sắp hết giờ |
| X0.3 | Kiểm tra cuối bắt được bao nhiêu lỗi? | Tạo 20 đầu ra hỏng cho đề ví dụ: thiếu khóa, dư dòng, sửa nguồn, sai kiểu | Bắt từ 80%, không báo nhầm trên lời giải đúng |
| X0.4 | Lấy ảnh gốc từ PDF nhanh hơn render bao nhiêu? | `pdfimages` và `pdftoppm` trên tài liệu 133 trang | Chọn cách dưới 10 giây, không sai thứ tự hay chiều trang |
| X0.5 | GUI: gõ tiếng Việt, độ trễ, so ảnh có đáng tin không? | Kịch bản cố định trên hai nền, không gọi model | Gõ đúng 100% chuỗi có dấu; so ảnh phân biệt được có đổi và không đổi |

X0.1 cần WSL và Docker, đang chờ người dùng.

## 3. Tầng 1 — Thành phần, dữ liệu tự tạo có đáp án

Trang thử do ta tự sinh: chữ in tiếng Việt, 96 DPI, có ô tích, chữ ký, con dấu, dòng gạch hủy. Không dùng nội dung đề, không vào gói harness.

| ID | Câu hỏi | Giả thuyết | So sánh | Đo | Ngưỡng | Triệu token |
|---|---|---|---|---|---|---|
| X1 (E2) | Model và gateway làm được gì? | — | P1–P8 trong `API_ANALYSIS.md` | Song song tối đa, token cache, độ trễ, số ảnh | Ghi số đo | 0,2 |
| X2 | Phóng to có giúp không? | Không giúp chữ thường; có thể giúp ô tích | Cỡ gốc, phóng đôi, cắt vùng; 3 model | % trường đúng theo loại dấu | Phóng to phải hơn ≥3 điểm mới dùng | 0,5 |
| X3 | Bao nhiêu trang mỗi lời gọi? | Trên 4–8 trang thì sai tăng | 1, 2, 4, 8, 16 trang | % đúng, trang bị bỏ, giây mỗi trang | Lô lớn nhất còn trong 1 điểm so với lô 1 | 0,5 |
| X4 | Cách nào bắt được lỗi đọc? | Đọc lại cùng cách bắt ít nhất | Cùng prompt, đổi model, đổi cách hỏi, kiểm tra số học | % lỗi bị phát hiện, % báo nhầm | Bắt ≥60% lỗi, báo nhầm ≤10% | 0,4 |
| X5 | `rules.py` có ổn định hơn không? | Có, và đúng ít nhất bằng | Model tự kết luận và model viết luật; 10 quy chế tự viết, 5 lượt | Đúng cả 5 lượt; số luật sai | Đúng cả 5 lượt hơn ≥10 điểm | 1,5 |
| X6 | Giao thức tool nào ít lỗi? | Không rõ, nguồn trái chiều | Native, JSON văn bản, chương trình; 50 lời gọi, có và không có temperature 0 | % sai định dạng, % sai tham số | Chọn cách ít lỗi nhất; trên 5% là không dùng | 0,45 |
| X7 | Model bấm trúng không? | Kém ở ô nhỏ | 100 đích ở 1280×800 và 1280×720; có và không có lưới tọa độ | % trúng, sai lệch px | Dưới 90% thì bắt buộc cắt và phóng vùng trước khi bấm | 0,3 |

Tổng khoảng 3,9 triệu. **Nên làm X1, X6, X5 trước**: ba kết quả này đủ để loại một hoặc hai kiến trúc.

## 4. Tầng 2 — Trên đề, ablation từng cơ chế

| ID | Câu hỏi | Bản so sánh | Tập | Đo chính | Ngưỡng giữ | Triệu token |
|---|---|---|---|---|---|---|
| X8 (E3) | Lõi tối giản hơn B0 bao nhiêu? | B0, KT-A | 6 ví dụ; B0 1 lượt, KT-A 3 lượt | Đạt, token, lý do hỏng | KT-A không thua B0 | 10 |
| X9 | Chương trình có bớt lượt gọi không? | KT-A, +chương trình | Smoke, 2 lượt | Số lượt gọi, token | Giảm ≥30% lượt gọi, không thêm đề hỏng | 4 |
| X10 (E4) | `read_pages` có đáng không? | có, không | 4 đề nhiều scan, 2 lượt | Hết giờ, trường đúng | Hết giờ giảm, token không tăng | 5 |
| X11 | `rules.py` có giúp cả đề không? | có, không | 8 đề có luật thuộc 6 nhóm, 3 lượt | Ba lượt cho cùng đầu ra; số quyết định sai | Trùng đầu ra tăng ≥20 điểm | 10 |
| X12 (E6) | Cổng ghi chặn được gì? | Ghi nhật ký trong X11 | như X11 | Lần chặn đúng, chặn nhầm | Chặn nhầm ≤1 trên 20 lần | 0 |
| X13 | Có cần nén không? | Tắt; che ở 40K; che ở 24K | Mô phỏng từ quỹ đạo có sẵn, rồi 8 đề xác nhận | Token có và không tính cache, số bước | Giảm ≥20% token, không thêm bước | 3 |
| X14 (E7) | Một model hay nhiều model? | Một model; đọc bằng Flash, luật bằng Pro | Smoke, 2 cấu hình, 2 lượt | Đạt, token, giây | Hai vai phải hơn rõ mới dùng | 6,5 |

## 5. Tầng 3 — Ổn định và tổng quát hóa

| ID | Câu hỏi | Tập | Đo | Triệu token |
|---|---|---|---|---|
| X16 (E8) | Ổn định đến đâu? | Dev 20 đề, 3 lượt | Đúng cả 3 lượt; đề đúng 1–2 lượt được phân tích trước | 9 |
| X17 (E9) | Có quá khớp không? | Holdout 18 đề của 6 họ, **một lần** trước khi đóng băng, và 3–5 đề tự tạo | Chênh với dev | 2,7 |

Holdout theo họ, vì biến thể cùng họ quá giống nhau. Holdout chỉ sạch với việc tinh chỉnh: đề của các họ này đã được đọc khi phân tích.

X15 (temperature 0 hay mặc định) đã gộp vào X6. Tầng 2 và 3 khoảng 50 triệu, giả định 150–400 nghìn token mỗi lượt. X8 đắt hơn mức 3–4 triệu ghi ở Phase 1.

## 6. Thứ tự và điểm dừng

```
X0.1 → X1 → X6, X5, X3 (song song) → chọn hướng
     → X8 → X9 → X10 → X11 + X12 → X16 → batch public lần 1
     → sửa theo lỗi → X14, X13 nếu còn quota → X17 → đóng băng
```

| Điểm dừng | Hành động |
|---|---|
| X1 cho thấy một model không nhìn được bảng có ô tích | Bỏ model đó khỏi vai đọc, không chạy X2–X4 cho nó |
| X5 không thấy lợi | Bỏ X11, dành 10 triệu token cho X16 |
| X8: KT-A dưới 2/6 đề | Dừng thêm tính năng; đọc từng quỹ đạo trước |
| Đã dùng 60 triệu token mà chưa có batch public nào | Chạy batch ngay với bản tốt nhất |
| Còn 3 ngày trước hạn vòng 2 | Đóng băng tính năng, chỉ sửa lỗi |

## 7. Chấm đề không có grader

Với đề public, ba nguồn thay grader, xếp theo độ tin cậy: checker tự viết cho đề dev từ yêu cầu ghi trong đề; ba lượt có ra cùng đầu ra không (chỉ đo ổn định, không đo đúng); điểm batch trên cổng. **Không** dùng LLM chấm làm số liệu quyết định.

Checker nằm trong `eval/`, không vào gói harness. Checker tự viết có thể sai cùng chỗ với agent, vì cùng một người đọc đề.
