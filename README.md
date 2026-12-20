# VNPT AI Hackathon 2026 — Track 2: The Builder

Repository làm việc cho Track 2 – The Builder của VNPT AI Hackathon 2026 ("Sovereign Intelligence, NOW!").

Đề bài Track 2: xây dựng harness điều phối AI Agent. Harness dùng mô hình do VNPT AI cung cấp để tự động hoàn thành các nhiệm vụ nhiều bước, mô tả bằng tiếng Việt. Mỗi nhiệm vụ chạy trong một Docker container riêng. Bộ chấm đánh giá trạng thái thực tế của môi trường, ví dụ tệp trong `/app/output` hoặc dữ liệu trên web app. Câu trả lời của agent không được chấm.

## Trạng thái

Phase 0 (nghiên cứu và chuẩn bị) đã hoàn tất và đã được phản biện. Chưa có mã harness. Đang chờ tài nguyên chính thức của BTC.

BTC chưa công bố ba model, gateway API, tool schema, CLI `btc`, Docker environment và bộ nhiệm vụ. Các tài nguyên này dự kiến có khi khai mạc ngày 22/12/2026.

## Bắt đầu đọc từ đâu

1. `PROJECT.md`: quy tắc làm việc và các ràng buộc thể lệ ảnh hưởng tới mã.
2. `work.log`: nhật ký các phiên.
3. `docs/HANDOFF.md`: tóm tắt để tiếp quản nhanh.

## Tài liệu

| File | Nội dung |
|---|---|
| `docs/COMPETITION.md` | Thể lệ Track 2 đã xác minh, gắn nhãn CONFIRMED/INFERRED/UNKNOWN/CONFLICT |
| `docs/RESEARCH.md` | Agent harness, computer use, context, verification, prompt injection |
| `docs/ARCHITECTURE.md` | So sánh kiến trúc, kiến trúc ứng viên, các điểm quyết định |
| `docs/EVALUATION.md` | Phương pháp đo, thống kê, benchmark model, tái lập Docker |
| `docs/STRATEGY.md` | Chiến lược theo tiêu chí 70/20/10 và các rủi ro |
| `docs/OPEN_QUESTIONS.md` | Câu hỏi chờ BTC trả lời |
| `docs/ROADMAP.md` | Kế hoạch theo ngày |
| `docs/REFERENCES.md` | Nguồn, ngày truy cập, giấy phép |
| `docs/HANDOFF.md` | Bàn giao, giả định và các điểm cần phản biện |

## Bảo mật

Không commit API key, token hay tài liệu nội bộ của cuộc thi. Tài liệu của BTC đặt trong `contest/`. Thư mục này bị `.gitignore` loại trừ cho tới khi xác minh được quyền lưu trữ.
