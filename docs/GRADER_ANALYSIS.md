# GRADER_ANALYSIS — Bộ chấm công khai kiểm tra gì

> Cập nhật 2026-12-22. Chỉ phân tích grader của **6 task ví dụ** mà BTC phát kèm (`data/extracted/kit/tasks/examples/*/tests/`). Mục đích: hiểu hợp đồng đầu ra. 100 task public không có grader và chúng tôi không tìm cách lấy.
> Không mở image `verifier-base`, không đọc thư viện `btc_checks` bên trong. Chưa chạy grader nào (Docker chưa bật).

## 1. Cơ chế

| Bước | Quan sát | Nguồn |
|---|---|---|
| Thu bằng chứng | Harbor chép artifact khai trong `task.toml`: 92/100 task public có `/app/output`; 73/100 chạy thêm một lệnh xuất thay đổi database của dịch vụ | `task.toml` |
| Chạy | Container riêng, không mạng, giới hạn 120 giây (92 task) hoặc 180 giây (8 task) | `task.toml` `[verifier]` |
| Chấm | `test.sh` chạy `grade.py`, ghi `/logs/verifier/reward.json` | `tests/test.sh` |
| Lời agent nói | Không được đọc | [S1] |

8 task không có `/app/output` là nhóm d4 làm trên app "Xem chứng từ": điểm lấy từ form đã lưu.

11 task desktop có thu thêm `action_log.jsonl`. Nội dung và cách dùng khi chấm: UNKNOWN. Giả thuyết: BTC kiểm tra harness có thật sự thao tác qua giao diện.

## 2. Hai loại kiểm tra

- **`check`**: tiêu chí kết quả. Có trọng số và cờ `required`. Trong 6 grader mẫu, mọi `check` đều `required=True`.
- **`gate`**: điều kiện chặn. Dùng cho tác dụng phụ, file nguồn bị sửa, dòng thừa.

Cách gộp thành điểm cuối nằm trong thư viện chưa đọc. Hai dấu hiệu trái chiều:

- Có điểm lẻ: d3 cho điểm từng dòng theo tỷ lệ cột đúng (`grade.py:29,44`), d6 chia 0,7 dữ liệu và 0,3 báo cáo (`grade.py:47-48`).
- Mọi tiêu chí đều `required`, gợi ý trượt một tiêu chí là trượt cả bài.

**HYPOTHESIS:** điểm gần như nhị phân. Cách kiểm tra hợp lệ: chạy grader mẫu trên một lời giải cố ý thiếu một phần rồi xem `reward.json`. Trước khi có kết quả, thiết kế theo giả định xấu: sai một chi tiết là mất cả task.

## 3. Từng grader mẫu

| Task ví dụ | Kiểm tra chính | Điều kiện chặn |
|---|---|---|
| `d1.tra-cuu-doanh-so.s0001` | Bốn câu trả lời, so theo đúng kiểu dữ liệu; có câu mà đáp án đúng là "không đủ dữ liệu" | Database không đổi; file quy ước còn nguyên từng byte |
| `d2.tra-nhieu-ma.s0004` | So từng ô với đáp án, sai số 1e-6; công thức được LibreOffice tính lại | Không thêm sheet |
| `d3.chuyen-du-lieu-cu.s0004` | Đúng tiêu đề; từng dòng theo khóa; báo cáo dòng bị loại | Không dòng thừa; dữ liệu gốc và mẫu nhập còn nguyên |
| `d4.tong-tien-hoa-don.s0008` | Tổng tiền, ngày, tổng số lượng | Không dòng thừa hay lặp |
| `d5.xep-lich-phong-van.s0001` | Lịch từng ứng viên; mỗi ứng viên đúng một thư, đúng người nhận, trả lời đúng thư mới nhất, đúng dòng nhãn; báo cáo khớp | Lịch không chồng; database chỉ đổi trong phạm vi cho phép; tổng số thư không vượt số ứng viên; lịch gốc còn nguyên |
| `d6.huy-doi-don.s0002` | Mỗi yêu cầu: dữ liệu 0,7 và báo cáo 0,3; yêu cầu bị từ chối thì báo cáo chiếm toàn bộ | Mọi thay đổi database ngoài danh sách cho phép đều bị chặn |

## 4. Hợp đồng đầu ra rút ra được

1. **Đúng kết quả chưa đủ, phải không có tác dụng phụ.** Một phiếu bấm nhầm, một thư thừa, một ghi chú thêm vào ticket đều có thể làm trượt gate.
2. **Không ghi file thừa, dòng thừa, sheet thừa** trong `/app/output`. File tạm để ở `/tmp`.
3. **Không sửa file nguồn.** 30 task public thu cả `/app/files` làm artifact; nhóm d3 thu cả thư mục nguồn, log, backup, config.
4. **Kiểu dữ liệu quan trọng**: số là số, chuỗi giữ số 0 đầu, `null` khác chuỗi "null".
5. **Thư trả lời là dữ liệu có cấu trúc**: đúng `to`, đúng `in_reply_to`, dòng nhãn đúng chính tả tiếng Việt có dấu.
6. **Báo cáo và hành động phải khớp nhau.** `answer.json` nói từ chối thì trạng thái trên web cũng phải là từ chối.
7. **"Không đủ dữ liệu" là đáp án hợp lệ** khi đề cho phép. Harness không được ép model luôn trả một con số.
8. **Hết giờ vẫn được chấm** ([HB] `single_step.py`, `error_policy.py`: `AgentTimeoutError` có `should_grade=True`), nên ghi sớm có giá trị với task dạng file. Với task có thao tác không đảo ngược, làm dở có thể tệ như làm sai.

## 5. Lỗi gây mất điểm, xếp theo khả năng gặp

| Lỗi | Nhóm dễ gặp | Cách chặn trong harness |
|---|---|---|
| Đọc thiếu một quy định trong quy chế, nhất là thứ tự ưu tiên mã lý do | d1, d5, d6 | Rút checklist quy tắc trước khi quyết định; đối chiếu lại ở bước cuối |
| Đọc bảng PDF bằng `pdftotext` bị lệch cột | d1, d5, d6 | Dùng `-layout` và nhìn ảnh trang khi có bảng |
| Đọc sai ✓/✗, gạch ngang, con dấu | d3, d5 | Trích theo schema có trường "hiệu lực"; đọc lần hai với ô nghi ngờ |
| Thao tác khi chưa đọc xong mọi nguồn | d2 GUI, d5 | Tách pha đọc và pha ghi |
| Gửi trùng thư hoặc tạo trùng đơn sau khi thử lại | d1, d5 | Kiểm tra trạng thái trước khi gửi lại; không tự thử lại lệnh ghi |
| Sót bản ghi ở trang sau | mọi nhóm web và GUI | Kiểm tra số đếm và phân trang |
| Đụng dữ liệu ngoài phạm vi | d1, d5, d6 | Danh sách đối tượng được phép sửa, lập trước pha ghi |
| Sai kiểu hoặc sai tên trường trong `answer.json` | mọi nhóm | Kiểm tra theo mẫu JSON trong đề |

## 6. Ranh giới tuân thủ

Harness không đọc `tests/`, không dò `/logs/verifier`, không chứa đáp án của task nào. Checker tự viết để phát triển chỉ nằm trong `eval/` và không đi vào gói nộp.
