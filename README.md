# VNPT AI Hackathon 2026 — Track 2: The Builder

Repository làm việc cho Track 2 – The Builder của VNPT AI Hackathon 2026 ("Sovereign Intelligence, NOW!").

Đề bài: xây dựng harness điều phối AI Agent. Harness dùng mô hình của VNPT AI để tự hoàn thành nhiệm vụ nhiều bước viết bằng tiếng Việt, mỗi nhiệm vụ trong một môi trường Docker riêng. Bộ chấm xét trạng thái thật của môi trường, không xét lời agent nói.

## Trạng thái

Phase 1 (nghiên cứu bộ đề) đã xong ngày 22/12/2026, đang chờ phản biện. **Chưa có mã harness, chưa có kết quả đo.**

- Bộ public: 100 nhiệm vụ, 37 họ. 38 nhiệm vụ chỉ có file, 39 web, 23 giao diện đồ họa. 63 nhiệm vụ cần đọc ảnh.
- Harness là một lớp Python chạy trong Harbor 0.27.0, gọi ba model V Flash, V Swift, V Pro.

## Bắt đầu đọc từ đâu

1. `docs/HANDOFF.md`: tóm tắt, điểm yếu, câu hỏi phản biện.
2. `PROJECT.md`: quy tắc làm việc.
3. Phần cuối `work.log`: việc gần nhất.

## Tài liệu

| File | Nội dung |
|---|---|
| `docs/HOC_VA_HIEU_TRACK2.md` | Giáo trình cho người mới: 15 chủ đề, 19 bài ngắn |
| `docs/COMPETITION.md` | Cuộc thi vận hành thế nào, hợp đồng kỹ thuật, nộp bài, tính điểm |
| `docs/DATASET_ANALYSIS.md` | Phân tích 100 nhiệm vụ, nguồn gốc dữ liệu |
| `docs/task_catalog.csv` | Hồ sơ từng nhiệm vụ để lọc và thống kê |
| `docs/API_ANALYSIS.md` | Gateway, ba model, lỗi, phép thử cần chạy |
| `docs/GRADER_ANALYSIS.md` | Sáu grader mẫu kiểm tra gì |
| `docs/ARCHITECTURE.md` | So sánh kiến trúc và đề xuất |
| `docs/EXPERIMENT_PLAN.md` | Tập task, milestone |
| `docs/COMPETITIVE_RESEARCH.md` | Phase 1.5: kỹ thuật agent, bằng chứng, đối chiếu thể lệ |
| `docs/ARCHITECTURE_CANDIDATES.md` | Phase 1.5: ba kiến trúc ứng viên, chỗ phải sửa của Phase 1 |
| `docs/EXPERIMENT_MATRIX.md` | Phase 1.5: ma trận thí nghiệm, ngưỡng giữ hoặc bỏ |
| `docs/TOKEN_STRATEGY.md` | Phase 1.5: mô hình token, phân bổ 150 triệu |
| `docs/OPEN_QUESTIONS.md` | Câu hỏi cho BTC và việc của chủ repo |
| `docs/archive/` | Tài liệu cũ |

## Dữ liệu và bảo mật

Kit và tài liệu của BTC chỉ lưu cục bộ trong `data/` và `contest/`, cả hai bị `.gitignore` loại trừ vì chưa có quyền phân phối. Không commit API key. `docs/task_catalog.csv` là tài liệu phân tích, không được đưa vào gói harness.
