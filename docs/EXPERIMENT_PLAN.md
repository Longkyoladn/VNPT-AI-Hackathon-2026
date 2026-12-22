# EXPERIMENT_PLAN — Kế hoạch thí nghiệm và milestone

> **E3–E9 và phân bổ token (§4) đã được thay** bằng `EXPERIMENT_MATRIX.md` và `TOKEN_STRATEGY.md` §6. E0–E2, tập task (§2) và milestone (§5) còn hiệu lực.

> Cập nhật 2026-12-22. Chưa thí nghiệm nào được chạy. Phương pháp thống kê chi tiết: `archive/phase0/EVALUATION.md` §3.

## 1. Hạn chế phải chấp nhận

- **100 task public không có grader.** Chỉ 6 task ví dụ cho điểm tại chỗ. Điểm của bộ public chỉ có sau khi nộp nguyên một batch.
- Batch đầy đủ tốn khoảng 10 triệu token nếu trung bình 100.000 token mỗi task. 150 triệu token không đủ để nộp 5 lần mỗi ngày trong 8 ngày.
- Cỡ mẫu nhỏ: trên 100 task, hai bản giống hệt nhau vẫn có thể chênh 5 điểm hoặc hơn trong khoảng một nửa số lần đo. Không kết luận từ chênh lệch vài task.

Cách bù: tự viết checker cho một số task dev, đặt trong `eval/`, không bao giờ vào gói harness.

## 2. Tập task

| Tập | Task | Dùng khi |
|---|---|---|
| Ví dụ | 6 task có grader | Kiểm tra pipeline, hồi quy nhanh |
| Smoke, 8 task | d2.tach-thanh-dong.s0100 · d3.phan-tich-nhat-ky.s0106 · d4.hoa-don-viet-tay.s0100 · d1.cap-nhat-gia-hang-loat.s0100 · d6.hoan-tien.s0100 · d4.xem-hop-dong.s0100 · d6.duyet-nghi-phep.s0102 · d3.khoi-phuc-sao-luu.s0105 | Sau mỗi thay đổi. Phủ đủ bốn nền và một task nhiều scan |
| Dev, khoảng 20 task | Smoke + 12 task chọn sau khi có lỗi thật | So sánh từng cặp phiên bản |
| Holdout, 18 task của 6 họ | d1.dieu-chinh-ton-kho · d2.duyet-thanh-toan-ncc · d3.ra-soat-du-lieu-ca-nhan · d4.doi-chieu-nhap-kho · d5.ho-so-du-thau · d6.han-muc-cong-no | Không dùng để chỉnh prompt hay tool. Ước lượng khả năng với dạng mới |
| Đề tự tạo | 3–5 task trên cùng nền web, thư, X11 nhưng nghiệp vụ khác | Mô phỏng "dạng hoàn toàn mới" của Private |

Holdout chỉ sạch với việc tinh chỉnh. Khi phân tích, đề của các họ này đã được đọc.

## 3. Thí nghiệm

| # | Câu hỏi | Cách làm | Tiêu chí quyết định | Token ước tính |
|---|---|---|---|---|
| E0 | Môi trường chạy được không? | `track2 doctor`; chạy lời giải mẫu 6 task ví dụ | 6/6 đạt 1.0; ghi RAM và thời gian dựng | 0 |
| E1 | Điểm có nhị phân không? | Agent giả ghi đáp án thiếu một phần trên d3 và d6 ví dụ, xem `reward.json` | Biết cách gộp `required` và trọng số | 0 |
| E2 | Ba model làm được gì? | P1–P8 trong `API_ANALYSIS.md` §6 | Chọn model cho hai vai, mức song song, giao thức tool | <0,2 triệu |
| E3 | Baseline tối thiểu hơn Terminus-2 bao nhiêu? | B0 và B1 trên 6 task ví dụ, 3 lượt mỗi task | B1 ≥ B0 ở task không ảnh, hơn rõ ở task có ảnh | 3–4 triệu |
| E4 | `read_pages` có đáng không? | B1 và B2 trên 4 task nhiều scan, chấm bằng checker tự viết | Tăng số task đạt, hoặc cùng số task nhưng giảm ≥30% token và không hết giờ | 3–5 triệu |
| E5 | Công cụ GUI đủ nhanh không? | B3 trên 3 task X11 và 3 task desktop | ≥4/6 đạt; trung vị dưới 450 giây; gõ đúng tiếng Việt có dấu | 3–6 triệu |
| E6 | Kiểm tra cuối và `commit_plan` có ích không? | Bật/tắt từng cái trên tập dev | Sửa được nhiều task hơn số task làm hỏng; token tăng dưới 10% | 8–12 triệu |
| E7 | Chọn model và mức suy luận | V Pro, V Swift, V Flash ở vòng lặp chính, cùng tập dev | Số task đạt trước, token sau | 6–10 triệu |
| E8 | Ổn định đến đâu? | Tập dev, 3 lượt | Tỷ lệ đạt cả 3 lượt; danh sách task chập chờn | 6 triệu |
| E9 | Tổng quát hóa? | Holdout và đề tự tạo, một lần trước khi đóng băng | Không thấp hơn dev quá 15 điểm phần trăm | 3 triệu |

## 4. Phân bổ 150 triệu token

| Khoản | Triệu token |
|---|---|
| E0–E9 | 35–50 |
| 5 batch public đầy đủ | 50 |
| Gỡ lỗi, chạy lại | 25 |
| Dự phòng, gồm trường hợp BTC đổi hạn mức | 25–40 |

Dừng và xem lại nếu chi phí thực của B1 vượt 200.000 token mỗi task.

Thời gian máy: xấu nhất 100 × 10 phút / 4 lượt song song ≈ 4 giờ 10 phút cho một batch. Máy hiện có 15,3 GB RAM và chỉ trống khoảng 1,5 GB lúc kiểm tra, nên `-n 4` có thể không khả thi (đo ở E0).

## 5. Milestone

| Mốc | Ngày | Nội dung | Nghiệm thu |
|---|---|---|---|
| M0 | 22–23/12 | Phản biện báo cáo; chủ repo cho phép nâng WSL, bật Docker, cấp key; gửi câu hỏi P0 cho BTC | Có quyết định bằng văn bản trong `work.log` |
| M1 | 23/12 | E0, E1, E2 | 6/6 lời giải mẫu đạt 1.0; bảng số đo ba model |
| M2 | 24/12 | B1 chạy trọn vẹn; E3; nộp batch đầu tiên để thử đường nộp bài | Batch được nhận; mọi lượt có trajectory hợp lệ |
| M3 | 25–26/12 | B2, B3; E4, E5; dựng thử Docker image cho vòng 2 | Bốn nền đều có task đạt |
| M4 | 27–28/12 | B4, B5; phân loại lỗi; E6, E7 | Mỗi thay đổi được giữ có số liệu đi kèm |
| M5 | 29/12 | E8, E9; đóng băng; báo cáo kỹ thuật ≤5 trang | Tái lập được từ máy sạch |
| M6 | 30–31/12 | Batch cuối; nộp gói vòng 2 trước hạn, giữ lại một lượt nộp dự phòng | Cổng xác nhận đã nhận |

Thứ tự ưu tiên khi thiếu thời gian: đường nộp bài → web và file bằng shell → `read_pages` → GUI → kiểm tra cuối → tối ưu token. GUI đứng sau `read_pages` vì 40 task không GUI cần đọc ảnh, so với 23 task GUI.

## 6. Ghi nhận mỗi lượt chạy

Commit, cấu hình, model, task, đạt hay không, token vào/ra, số lời gọi, thời gian, nhóm lỗi. Nhóm lỗi dùng: SPEC (sai đặc tả), READ (đọc sai ảnh hoặc bảng), RULE (áp sai quy chế), SIDE (tác dụng phụ), TIMEOUT, TOOL, API, ENV. Kết quả lưu trong `runs/` (bị ignore); bảng tổng hợp vào `work.log`.
