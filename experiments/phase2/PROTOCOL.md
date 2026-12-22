# Giao thức thí nghiệm Phase 2

Mỗi phần được commit **trước khi chạy**. Đổi giao thức sau khi thấy kết quả thì ghi thành phiên bản mới ở cuối file, không sửa phần cũ.

## Quy tắc chung

- Token lấy từ `usage` của gateway, ghi từng lần thử vào `results/usage_ledger.jsonl`. Lời gọi không có usage tính theo mức xấu nhất.
- Trần: X1 200.000, X6 450.000, X5 1.500.000, dự phòng 50.000; tổng 2.200.000. Client từ chối gửi khi vượt.
- Chấm bằng mã. Không dùng LLM chấm.
- Temperature 0 trừ khi ghi khác. Không dùng prompt hệ thống riêng trừ khi ghi khác.
- Khoảng tin cậy Wilson 95%. Các trường trong cùng một ảnh hay một lời gọi không độc lập, nên khoảng thật rộng hơn.

## X1, phiên bản 1

- **Câu hỏi:** ba model làm được gì, model nào hợp vai nào.
- **Giả thuyết:** (a) cả ba đọc được chữ in; (b) ô tích và dòng gạch là điểm yếu; (c) bật suy luận tăng độ đúng ở quy chế có ngoại lệ; (d) V Pro không hơn ở việc chép dữ liệu.
- **Biến kiểm soát:** cùng câu hỏi, dữ liệu, temperature, max_tokens, cách chấm cho cả ba model.
- **Dữ liệu:** `x1/data.py`. Tự soạn, trừ 5 trang ảnh thật của đề công khai không thuộc holdout. Nhãn ảnh thật gán bằng mắt trước khi gọi model; ảnh không đưa vào repo.
- **Lặp:** hướng dẫn, quy chế, function calling, phục hồi lỗi chạy 2 lần để đo tính lặp lại; phần còn lại 1 lần.
- **Metric:** tỷ lệ trường đúng, giây, token vào, ra, suy luận.
- **Không kết luận** model hơn kém khi khoảng tin cậy chồng nhau.

## X1, phiên bản 1.1 (sửa cách chạy, không sửa câu hỏi, nhãn hay cách chấm)

- Lượt chạy đầu gửi 6 request song song và bị gateway chặn: 302 lần 429, 18 lời gọi thành công. Tài liệu BTC không ghi mức giới hạn.
- Từ đây client gửi tối đa 8 request mỗi 60 giây. Chỉ chạy lại mục chưa có kết quả.
- Bộ chấm bỏ qua lời gọi lỗi gateway thay vì tính là model sai.
- Bỏ phép thử 8 và 16 request song song, vì giới hạn đã lộ ra ở lượt đầu.

## X1, phiên bản 1.2 (thay cách gửi của 1.1, không đổi câu hỏi, nhãn, cách chấm)

- Gửi tuần tự, cách nhau từ 7 giây, retry tối đa 3 lần, ngắt khi 3 lỗi liên tiếp. Chi tiết: `docs/API_ANALYSIS.md` §7.
- Sổ báo ba số riêng: `confirmed_usage`, `estimated_uncertain_usage`, `rejected_requests`. Các dòng cũ không sửa.
- Ước lượng đầu vào cộng 140 token thay vì 60, vì gateway tự chèn khoảng 100 token.
- Giữ kết quả đã thành công, chỉ chạy mục còn thiếu.
- **X1 đang dừng.** Đã xác nhận 11.956 token, chưa chắc 187.764 token, trần 200.000. Chờ người dùng quyết định.
