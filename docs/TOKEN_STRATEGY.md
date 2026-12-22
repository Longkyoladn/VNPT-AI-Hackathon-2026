# TOKEN_STRATEGY — Token và thời gian

> Cập nhật 2026-12-22, Phase 1.5. Phần 1–6: token của agent dự thi. Phần 7: token của Claude Code khi phát triển.
> Mã `[Rx]` ở `COMPETITIVE_RESEARCH.md` §10. Chưa gọi API nên **mọi con số token dưới đây là tính toán**, chưa phải số đo.

## 1. Token đi đâu

Mỗi lượt gọi model gửi lại toàn bộ lịch sử. Với phần nền `b` và mỗi bước thêm `a` token, `n` bước tốn:

> tổng đầu vào = n·b + a·n(n−1)/2

Giả định b = 4 nghìn (prompt, tool, đề). Đề dài trung vị 1.190 ký tự nên phần này nhỏ.

| Số bước | a = 1,2 nghìn | a = 1,8 nghìn | 100 đề × 3 lượt (a = 1,2 nghìn) |
|---|---|---|---|
| 10 | 94 nghìn | 121 nghìn | 28 triệu |
| 15 | 186 nghìn | 249 nghìn | 56 triệu |
| 25 | 460 nghìn | 640 nghìn | 138 triệu |
| 40 | 1,1 triệu | — | 329 triệu |

Áp vào số bước ước tính của từng đề trong `task_catalog.csv` (trung bình 24,5 bước, cũng là ước tính):

| Kịch bản | Trung bình mỗi đề | Một batch 100 đề | 100 đề × 3 lượt |
|---|---|---|---|
| Vòng lặp đơn, a = 0,8 nghìn | 379 nghìn | 38 triệu | 114 triệu |
| Vòng lặp đơn, a = 1,2 nghìn | 519 nghìn | 52 triệu | 156 triệu |
| Vòng lặp đơn, a = 1,8 nghìn | 730 nghìn | 73 triệu | 219 triệu |
| Gộp thao tác, còn 50% số bước, a = 1,8 nghìn | 202 nghìn | 20 triệu | 61 triệu |
| Gộp thao tác, còn 35% số bước, a = 1,8 nghìn | 106 nghìn | 11 triệu | 32 triệu |

**Kết luận.** Ước lượng 100 nghìn token mỗi đề ở Phase 1 chỉ đúng nếu agent làm xong trong khoảng 10 lượt gọi. **Giảm số lượt gọi là đòn bẩy lớn nhất**, lớn hơn mọi cách nén.

Mốc đối chiếu bên ngoài: đội thắng CAR-bench dùng 113 nghìn token mỗi lượt với trung vị 2 lời gọi model [R1]; Thinkingbox ghi nhận 12–41 nghìn token mỗi lời gọi [R14].

## 2. Các đòn bẩy, xếp theo lợi ích dự kiến

| # | Cách | Tác động | Rủi ro | Thử ở |
|---|---|---|---|---|
| 1 | Một lượt = một chương trình nhiều lệnh | Giảm n, tác động bình phương | Chương trình sai thì hỏng cả cụm | X9 |
| 2 | Kết quả dài ghi ra file, chỉ trả về đầu, cuối và số dòng | Giảm a | Model bỏ sót phần giữa; phải in đường dẫn file | X9 |
| 3 | Đọc ảnh ở lời gọi riêng, vòng chính chỉ nhận dữ liệu | Ảnh không bị gửi lại ở mọi bước sau | Vòng chính không tự nhìn lại; cho phép mở lại trang theo số | X10 |
| 4 | Ảnh ở cỡ gốc 96 DPI, không phóng to | Bớt 2,4 lần so với render 150 DPI | Chữ nhỏ có thể khó đọc hơn | X2 |
| 5 | JSON gọn: tên trường ngắn, bỏ trường trống, không lặp lại chữ của trang | Đầu ra có thể lớn hơn token ảnh | Schema quá gọn làm mất dấu hiệu hủy | X3 |
| 6 | Chụp màn hình khi cần, giữ một ảnh gần nhất | Giảm a ở 23 đề GUI | Bấm mù; bù bằng so ảnh | X7 |
| 7 | Suy luận thấp mặc định, cao chỉ khi viết luật và gỡ mâu thuẫn | Giảm đầu ra và độ trễ | Chọn sai chỗ cần nghĩ | X14 |
| 8 | Dừng ngay khi kiểm tra cuối đạt | Bớt bước thừa cuối đề | Kiểm tra cuối phải đủ chặt | X12 |
| 9 | Nén hoặc che lịch sử | Trái chiều, xem §4 | Mất dữ kiện, thêm bước | X13 |

**Việc không được gọi model:** đếm, cộng, lọc, sắp xếp, so khớp mã, đổi ngày, ghi file, kiểm tra JSON, tính hash, so ảnh.

## 3. Ảnh

- Token ảnh khoảng 1 token cho 1.024 điểm ảnh (tài liệu API). Trang scan trung vị 232 token ở cỡ gốc.
- Tài liệu dài nhất 133 trang: khoảng 29 nghìn token ảnh. Nếu mỗi trang sinh 150 token JSON thì thêm 20 nghìn token đầu ra. **Đầu ra mới là phần chậm**, nên phải chạy song song.
- Lô khởi điểm: 4 trang mỗi lời gọi. Số thật lấy từ X3; giới hạn song song và số ảnh mỗi lời gọi chưa biết (Q-A2b).
- Trộn nhiều ảnh trong một lời gọi có thể làm model lẫn trang. Mỗi bản ghi phải kèm số trang; harness kiểm tra đủ trang, không trùng.

## 4. Nén ngữ cảnh và cache

| Nếu đo được | Thì |
|---|---|
| Có cache, và BTC tính token cache rẻ hơn hoặc không tính | Lịch sử chỉ nối thêm; phần đầu cố định từng byte; **không** che kết quả cũ |
| Có cache nhưng BTC tính đủ | Cache chỉ giúp tốc độ; được phép che kết quả cũ theo cụm, không theo từng bước |
| Không có cache | Che kết quả cũ; giữ đề, luật, danh sách thay đổi, 5–6 bước cuối |

Trong mọi trường hợp: system prompt và khai báo tool không chứa giờ hay mã đề; phần thay đổi luôn nằm ở cuối. Chỉ nén khi vượt 40 nghìn token trên cửa sổ 64K; [R29] cho thấy nén sớm có thể làm giảm tỷ lệ thành công.

Cần hỏi BTC: token cache, token suy luận, token của lời gọi lỗi có tính vào điểm hiệu quả không; "mỗi nhiệm vụ hoàn thành" tính trên lượt hay trên đề (Q-C3).

## 5. Ngân sách một đề, giá trị khởi điểm

| Mốc | Giá trị | Hành động |
|---|---|---|
| Mục tiêu token | 150 nghìn | Vượt thì ghi nhãn để phân tích, không dừng |
| Trần mềm | 300 nghìn | Nhắc model chốt đầu ra |
| Lượt gọi vòng chính | 12 mục tiêu, 30 trần | Vượt 30 thì vào chế độ kết thúc |
| Thời gian | 420, 540, 570 giây | Giữ như Phase 1: nhắc, ngừng ghi mới, dừng |
| Lặp cùng lệnh, cùng kết quả | 3 lần | Báo cho model biết đang lặp |
| Cùng một lỗi | 3 lần | Buộc đổi cách |

Token chiếm 10% điểm, độ chính xác 70%, ổn định 20%. **Không bao giờ bỏ một bước kiểm tra trước khi ghi để tiết kiệm token.**

## 6. Phân bổ 150 triệu token, bản sửa

| Khoản | Phase 1 | Đề xuất mới | Ghi chú |
|---|---|---|---|
| Thí nghiệm thành phần, trang tự tạo | — | 4 | Loại giả thuyết sai trước |
| Thí nghiệm trên đề | 35–50 | 50 | Chi tiết ở `EXPERIMENT_MATRIX.md` |
| Batch public đầy đủ | 50, 5 lần | 45, **3 lần** | Tối đa 150 nghìn token mỗi đề |
| Gỡ lỗi, chạy lại | 25 | 20 | |
| Dự phòng | 25–40 | 31 | Chưa biết 3 lượt Private dùng quota nào (Q-A3) |

Điều kiện chạy batch đầy đủ đầu tiên: trung bình dưới 200 nghìn token mỗi đề trên tập dev. Nếu không đạt, 3 batch sẽ ăn vào phần dự phòng.

## 7. Token của Claude Code khi phát triển

| Quy tắc | Cách làm |
|---|---|
| Không đọc lại tài liệu đã xử lý | Bắt đầu phiên bằng `PROJECT.md`, cuối `work.log`, `HANDOFF.md`; tra `task_catalog.csv` bằng script |
| Paper, mã tham khảo | Tải về thư mục tạm, chỉ in tóm tắt, bảng và đoạn khớp từ khóa |
| Quỹ đạo chạy thử | Script tóm tắt một dòng mỗi đề: đạt hay không, số lượt, token, giây, lý do dừng. Chỉ mở quỹ đạo của đề hỏng, từ bước lỗi |
| Suy luận sâu | Chỉ cho quyết định kiến trúc, lỗi không tái hiện được, câu hỏi thể lệ |
| Subagent | Không dùng nếu chưa có việc độc lập rõ ràng |
| `work.log` | Kết quả và quyết định; không chép lại nội dung tài liệu |

Phase 1.5 tải 45 paper vào thư mục tạm (gần 4 triệu ký tự) và chỉ in các đoạn trích.
