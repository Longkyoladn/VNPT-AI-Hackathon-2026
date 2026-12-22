# ARCHITECTURE_CANDIDATES — Ba kiến trúc ứng viên

> Cập nhật 2026-12-22, Phase 1.5. **Chưa chốt kiến trúc.** Chưa có số đo nào trên model VNPT.
> Mã `[Rx]` ở `COMPETITIVE_RESEARCH.md` §10. Mã `Xn` là thí nghiệm trong `EXPERIMENT_MATRIX.md`.
> `ARCHITECTURE.md` là đề xuất của Phase 1; §5 dưới đây liệt kê chỗ phải sửa.

## 1. Khác nhau ở đâu

Ba phương án khác nhau ở câu hỏi "ai quyết định bước tiếp theo".

| | KT-A: Vòng lặp tối giản | KT-B: Đường ống có pha | KT-C: Harness thích ứng |
|---|---|---|---|
| Ai điều khiển | Model, từng bước | **Mã của harness**; model chỉ điền vào từng ô | Model viết chương trình; harness chặn, định tuyến, nén |
| Đơn vị hành động | Một lệnh hoặc một ảnh | Một pha | Một chương trình gồm nhiều thao tác |
| Ngữ cảnh | Lịch sử nối dài | Mỗi pha một ngữ cảnh mới, sạch | Lịch sử ngắn, dữ liệu nằm trong file |
| Model | Một | Một hoặc hai, gán cứng theo pha | Định tuyến theo loại việc và độ khó |
| Xác minh | Model tự làm nếu nhớ | Bắt buộc, do mã làm | Theo rủi ro: chỉ trước khi ghi và ở ô nghi ngờ |

## 2. Mô tả

### KT-A — Vòng lặp tối giản

```
đề → [model → shell | view_image → kết quả]* → finish
```

Ba tool, một model, ngân sách thời gian, lưu quỹ đạo sau mỗi bước. Khoảng 300–400 dòng, theo khung mini-swe-agent. Trùng với bản B1 của Phase 1.

- **Mạnh:** không giả định gì về dạng đề; lỗi dễ đọc từ quỹ đạo; làm xong nhanh.
- **Yếu:** token tăng theo bình phương số bước; đọc 100 trang từng ảnh một chắc chắn hết giờ; luật do model nhớ trong đầu nên ba lượt dễ ra ba kết quả.

### KT-B — Đường ống có pha

```
kiểm kê → đọc hết theo lô → bảng dữ kiện → rules.py → chạy luật → danh sách thay đổi → ghi → đọc lại, so
```

Harness gọi model ở bốn chỗ: chọn schema đọc, đọc trang, viết `rules.py`, ánh xạ thay đổi thành lệnh ghi. Mỗi pha có đầu ra bắt buộc và tối đa hai lần sửa. Đề GUI cần một vòng lặp con cho pha đọc và ghi.

- **Mạnh:** token tuyến tính, dễ dự đoán; ổn định nhất theo [R1], [R2]; mỗi pha kiểm thử riêng được.
- **Yếu:** thứ tự pha là một giả định. Đề phải thao tác mới lộ dữ kiện, hoặc luật trỏ sang tài liệu khác, sẽ gãy. Có ít nhất 6 họ đề không xuất hiện trong bộ public, nên không biết tỷ lệ gãy ở Private. Pha ghi cho GUI thực chất vẫn là agent.
- **Rủi ro thể lệ:** pha chung thì ổn; nếu dần thêm nhánh "nếu là đề duyệt chi thì…" sẽ thành cài sẵn lời giải.

### KT-C — Harness thích ứng

```
thăm dò → vòng lặp chương trình ⇄ thư viện trong container (read_pages, gui, ledger, http)
          ├ định tuyến: đọc ảnh / viết luật / việc thường
          ├ quản lý ngữ cảnh: file ngoài, nén khi gần đầy, đồng hồ
          └ cổng: trước khi ghi, trước khi kết thúc, ô nghi ngờ đọc lại bằng model khác
```

- **Mạnh:** trần cao nhất nếu mọi phần hoạt động; xử lý được dạng lạ vì model vẫn cầm lái.
- **Yếu:** nhiều phần tương tác, khó biết phần nào gây lỗi; định tuyến sai làm tăng biến thiên giữa ba lượt; [R5] cho thấy cơ chế dẫn dắt làm hại model yếu, mà năng lực model VNPT chưa biết; 8 ngày là quá ít để hiệu chỉnh mọi ngưỡng.

## 3. So sánh

Đây là **phán đoán có lý do (HYPOTHESIS)**, chưa phải số đo. Token tính theo `TOKEN_STRATEGY.md` §1.

| Tiêu chí | KT-A | KT-B | KT-C |
|---|---|---|---|
| Độ chính xác dự kiến | Trung bình ở đề file ngắn; thấp ở nhiều trang và GUI dài | Cao ở dạng "đọc, áp luật, ghi"; thấp ở dạng lệch khuôn | Cao nhất trên lý thuyết; phụ thuộc hiệu chỉnh |
| Ổn định 3 lượt | Thấp | **Cao nhất** | Trung bình; cao nếu luật chạy bằng mã |
| Token mỗi đề | 380–730 nghìn | 60–150 nghìn với đề không GUI | 110–200 nghìn |
| Thời gian | Rủi ro hết giờ ở đề trên 25 bước | Dễ dự đoán nhất | Tốt nếu chương trình gộp được nhiều thao tác |
| Độ phức tạp | Thấp, khoảng 1 ngày | Trung bình, 3–4 ngày | Cao, trên 6 ngày kèm hiệu chỉnh |
| Dễ gỡ lỗi | **Cao** | Cao, lỗi khoanh theo pha | Thấp |
| Tổng quát hóa | **Cao** | Thấp nhất | Cao |
| Rủi ro thể lệ | **Thấp nhất** | Trung bình, dễ trượt sang viết theo họ đề | Thấp |

Thời gian triển khai là phán đoán theo độ lớn công việc, chưa kiểm chứng.

## 4. Đề xuất: KT-A, rồi thêm từng cơ chế khi có số đo

**Không chọn nguyên KT-B hay KT-C.** Bắt đầu bằng KT-A, sau đó thử từng cơ chế một. Gọi đích đến là **A+**:

| Bước | Thêm | Lấy từ | Vì sao trước |
|---|---|---|---|
| 1 | Một lượt = một chương trình; đầu ra dài ghi file | C | Đánh vào nguồn token lớn nhất: số bước |
| 2 | `read_pages`: lô nhỏ, song song, ghi file kèm số trang | B | Không có thì 11 đề nhiều scan gần như chắc hết giờ |
| 3 | `rules.py` viết lúc chạy, có điều khoản, có chạy thử | B | 77 đề có luật; tác động trực tiếp lên ổn định |
| 4 | Cổng ghi: xem trạng thái, đối chiếu danh sách, ghi, đọc lại | B, C | Lỗi ở bước ghi không sửa được |
| 5 | `gui` chạy từ chương trình, chụp khi cần, so ảnh | C | 23 đề, tốn bước nhất |

Model vẫn cầm lái. Bước 3 và 4 là **tool và cổng**, không phải trình tự bắt buộc: đề không có luật thì không dùng.

**Để lại sau cùng, chỉ thêm khi X13, X14 thắng rõ:** định tuyến nhiều model cho vòng chính, nén lịch sử, đọc lại bằng model thứ hai.

**Khi nào đổi quyết định**

| Đo được | Chuyển sang |
|---|---|
| Model VNPT hay lạc bước, dừng sớm, nhưng viết được `rules.py` | Nghiêng về KT-B cho phần không phải GUI |
| Model viết chương trình sai trên 20% số lượt | Giữ lệnh đơn của KT-A, bỏ bước 1 |
| `rules.py` không hơn để model tự kết luận (X5) | Bỏ bước 3, giữ checklist luật bằng chữ |
| KT-A đã đạt trên 80% đề dev với dưới 150 nghìn token | Dừng thêm cơ chế, dồn sức cho ổn định |

## 5. Phải sửa gì trong đề xuất Phase 1

| `ARCHITECTURE.md` viết | Vấn đề | Đề xuất |
|---|---|---|
| Trang "không chắc" được đọc lại ở độ phân giải cao hơn (§3.1) | Scan gốc chỉ 96 DPI; độ chắc chắn do model khai là tín hiệu yếu [R7], [R8] | Cắt vùng, hoặc đổi model. Cổng dùng kiểm tra số học và mã trùng, không dùng lời tự khai |
| Đọc dưới 95% thì đọc hai lần độc lập, chỉ nhận khi khớp (§6) | Đọc lại cùng cách không bắt được lỗi hệ thống [R7] | Hai lần đọc phải khác cấu trúc |
| `gui` trả ảnh mới sau **mỗi** thao tác (§3.1) | Tốn token và thời gian [R10] | Chụp khi cần; so ảnh bằng mã |
| `commit_plan` do model tự liệt kê (§3.1) | Danh sách vẫn là lời LLM | Danh sách sinh ra từ `rules.py` khi đề có luật |
| Nén lịch sử khi vượt 40 nghìn token (§3.2) | Đúng hướng, nhưng tác động phụ thuộc model và giá cache [R15], [R29] | Giữ mốc 40 nghìn làm điểm xuất phát, thử tắt hẳn ở X13 |
| Checklist quy tắc bằng chữ (§3.3) | Prompt không đóng được khoảng cách ổn định [R2] | Checklist chuyển thành `rules.py`, giữ bản chữ để truy vết |

Những phần còn đúng: một agent, không multi-agent, không định tuyến theo họ đề, kiểm tra cuối bằng mã, B0 rồi B1 làm mốc.

## 6. Hai chỗ thiết kế dễ sai

**`rules.py` sai một cách nhất quán.** Luật viết bằng mã làm kết quả ổn định, kể cả khi sai. Ba lượt cùng sai vẫn là 0 điểm. Vì vậy phải có: trích điều khoản cho từng luật; in số bản ghi mỗi luật tác động; báo luật không tác động bản ghi nào hoặc tác động tất cả; so vài bản ghi bằng cách đọc trực tiếp.

**Cổng ghi chặn nhầm.** [R4] ghi nhận luật sinh tự động có thể chặn 95,9% thao tác hợp lệ. Cổng của ta chỉ được **cảnh báo và yêu cầu xem lại một lần**, không chặn vĩnh viễn. Với GUI, harness không nhận ra được cú bấm nào là ghi, nên cổng chỉ là lời nhắc; hạn chế này chưa có cách giải.
