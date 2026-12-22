# ROADMAP

> Các ngày lấy theo timeline CONFIRMED (`COMPETITION.md` §3). Thời điểm kết thúc vòng 1 và thời hạn chốt bài vòng 2 còn UNKNOWN. Điều chỉnh khi có câu trả lời.
> Mỗi giai đoạn có một **gate**: điều kiện phải đạt trước khi chuyển sang giai đoạn sau.
> Số lượt chạy trong các gate phụ thuộc quota (Q-A3). Full regression chỉ chạy khi cần và quota cho phép (`EVALUATION.md` §4.1).
> Chỉ bắt đầu viết harness khi đã có tài nguyên chính thức của BTC.

## Phase 0 — đến 21/12/2026: chuẩn bị

Đã xong:

- [x] Nghiên cứu, bộ tài liệu, kiểm tra môi trường.
- [x] Chủ repo đọc và phản biện độc lập (2026-12-20). Các quyết định được ghi trong `HANDOFF.md` §2a và `work.log`.
- [x] Commit và push tài liệu Phase 0 lên repo private (`1ba0dfa`), sau đó commit bản cập nhật theo phản biện.
- [x] Quyết định môi trường (2026-12-20): chưa cài Python mới, chưa chỉnh `.wslconfig`, chưa cấp thêm RAM. Xem lại khi có image và nhiệm vụ của BTC.
- [x] Soạn sẵn các câu hỏi P0 (`OPEN_QUESTIONS.md`, mục "Hỏi ngay ngày khai mạc").

Còn lại, do chủ repo thực hiện:

- [ ] Bật Docker Desktop, chạy `docker info`. Nếu đồng ý tải một image nhỏ, chạy thêm `docker run --rm hello-world`.
- [ ] Đăng ký hoặc kiểm tra tài khoản portal. Chuẩn bị chỗ lưu API key ngoài Git (`.env`).

Trạng thái: **đang chờ tài nguyên chính thức của BTC.**

## D0 — 22/12: khai mạc

Gate: hiểu đủ để chạy một nhiệm vụ mẫu bằng `btc` với harness tối thiểu.

1. Lưu tài nguyên vào `contest/`. Đọc Instruction. Cập nhật `COMPETITION.md` và `OPEN_QUESTIONS.md`.
2. Hỏi BTC các câu P0.
3. Chạy `btc` với nhiệm vụ mẫu bằng một agent không làm gì, để hiểu vòng đời, định dạng đầu vào và đầu ra, vị trí grader.
4. Benchmark ba model theo tầng (`EVALUATION.md` §6): tầng 0 cho cả ba model, tầng 1 cho các ứng viên. Ngân sách đặt theo quota thật.
5. Chọn tham số kiến trúc theo kết quả (`ARCHITECTURE.md` §4), kể cả khả năng chuyển sang workflow theo pha nếu model yếu ở vòng lặp tool. Viết model adapter, executor và vòng lặp tối thiểu (shell, file, python, finish).

## D1 — 23/12: baseline end-to-end

Gate: chạy được toàn bộ nhiệm vụ mẫu và dev subset, có trace và bảng kết quả.

- Budget manager, trace JSONL, retry gateway, giới hạn phạm vi công cụ (`ARCHITECTURE.md` §3.6).
- Chốt smoke, dev và holdout (`EVALUATION.md` §4).
- Submit lần đầu để kiểm tra quy trình đóng gói ZIP, nếu quota cho phép một lượt đủ 100 nhiệm vụ. Nếu không, hoãn tới khi harness ổn định hơn.
- Khung báo cáo kỹ thuật.

## D2–D4 — 24 đến 26/12: cải tiến theo lỗi

Gate mỗi ngày: kết quả dev subset (so cặp), bảng phân loại lỗi, danh sách thay đổi đã nhận và đã loại. Chạy full chỉ khi có thay đổi lớn và quota cho phép.

- Probe môi trường và environment card; checklist đầu ra và verifier xác định.
- Quản lý context: masking, cắt observation, todo.
- Công cụ chuyên biệt theo tỷ trọng lỗi: file, PDF, bảng tính trước; web sau; GUI cuối.
- Phát hiện lặp; hiệu chỉnh ngân sách thời gian từ giá trị khởi điểm theo dữ liệu đo được.
- Nếu benchmark cho thấy cần: thử các phương án đang giữ lại (sub-agent, routing, workflow theo pha) bằng so cặp (`ARCHITECTURE.md` §6.2).

## D5–D6 — 27 đến 28/12: ổn định, token, tổng quát hoá

Gate: có số liệu pass^3 trên dev subset, tok/solved, kết quả trên holdout và nhiệm vụ tự tạo.

- Chạy 3 lượt trên dev subset, xử lý các nhiệm vụ chập chờn.
- Giảm token ở những chỗ lãng phí.
- Test injection; audit mạng; build Docker sạch.

## D7 — 29/12: đóng băng tính năng

Gate: image build sạch, chạy được nhiệm vụ mẫu với mạng bị giới hạn, đạt checklist `EVALUATION.md` §10. Có một lượt full regression nếu quota cho phép. Nếu không, ghi rõ trong báo cáo nội bộ.

- Chỉ sửa lỗi.
- Hoàn thiện báo cáo.

## D8 — 30/12: nộp bài

- Lần submit vòng 1 cuối cùng.
- Nộp gói vòng 2 bản v1, nếu cổng đã mở và Q-D1 cho phép.

## D9 — 31/12: cửa sổ nhận Docker (00:00–23:59)

- Chỉ nộp v2 hoặc v3 khi có cải thiện đã xác nhận, hoặc cần sửa lỗi nghiêm trọng.
- Gửi đủ tài liệu trong vòng 24h sau khi vòng 1 kết thúc.

## 01 đến 07/01/2027

- 01/01: BTC chạy Private. 04/01: công bố Top 03.
- Nếu vào Top 03: chuẩn bị phần trình bày (kiến trúc harness, khả năng áp dụng cho nhiều nhiệm vụ, bài học) và demo một tác vụ Computer Use. Xác nhận ngày chung kết (Q-D2).
