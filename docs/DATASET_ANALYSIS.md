# DATASET_ANALYSIS — 100 nhiệm vụ public

> Cập nhật 2026-12-22. Hồ sơ từng nhiệm vụ nằm ở `task_catalog.csv` (100 dòng, 21 cột, UTF-8 có BOM để mở bằng Excel).
> Đường dẫn nhiệm vụ: `data/extracted/kit/tasks/public/<task_id>/`. Không trích nguyên văn đề vì chưa có quyền phân phối.

## 1. Cách làm và giới hạn

- Đã đọc `instruction.md` của đủ 100 task và phần chữ của mọi PDF có lớp chữ. Đã nhìn trực tiếp 9 ảnh mẫu thuộc 9 loại chứng từ, **không** nhìn hết 936 trang scan và 136 ảnh PNG.
- **Đếm bằng script:** môi trường, số ảnh, số PDF scan, số trang, timeout, host. PDF được coi là scan khi gần như không có ký tự trích được. Không có PDF nào ở vùng mập mờ: 270 PDF dưới 5 ký tự mỗi trang, 126 PDF trên 100.
- **Đánh giá thủ công (HYPOTHESIS):** `so_buoc_uoc_tinh`, `do_phuc_tap`, `truong_hop_that_bai`. Chưa chạy agent nào nên chưa có số đo thật.
- 106/106 thư mục task khớp `CHECKSUMS.json` sau khi giải nén.

## 2. Con số tổng quan

| | Số lượng |
|---|---|
| Nhiệm vụ | 100, thuộc **37 họ** trong 6 nhóm d1–d6 |
| Task ví dụ có grader | 6, thuộc 6 họ khác, **không trùng** họ nào của bộ public |
| Môi trường chỉ file | 38 |
| Web nghiệp vụ qua HTTP | 39 |
| GUI | 23: 12 app X11 trong container, 11 desktop ảo qua HTTP API |
| Cần đọc ảnh | **63**: 23 GUI và 40 task có ảnh hoặc bản scan |
| PDF | 396, trong đó 270 là scan với 936 trang, dồn vào 17 task |
| Ảnh PNG | 136, lớn nhất khoảng 1.072 token |
| Độ dài đề | 552 đến 2.872 ký tự, trung vị 1.190 |

BTC không đặt tên hay mô tả cho sáu nhóm. Tên ở bảng dưới là cách gọi của chúng tôi, rút từ nội dung.

## 3. Sáu nhóm

| Nhóm | Bản chất | Task | Họ | File / Web / GUI | Cần đọc ảnh | Rất cao / Cao / TB / Thấp |
|---|---|---|---|---|---|---|
| d1 | Nghiệp vụ kho, giá, phiếu chi trên phần mềm quản trị | 17 | 4 | 0 / 14 / 3 | 11 | 0 / 13 / 4 / 0 |
| d2 | Bảng tính và xét duyệt theo quy tắc | 17 | 8 | 13 / 0 / 4 | 4 | 0 / 9 / 8 / 0 |
| d3 | Vận hành hệ thống file: dọn, khôi phục, log, cấu hình | 17 | 5 | 17 / 0 / 0 | 15 | 7 / 5 / 5 / 0 |
| d4 | Đọc chứng từ và nhập liệu | 16 | 9 | 8 / 0 / 8 | 15 | 0 / 0 / 13 / 3 |
| d5 | Quy trình nhiều ứng dụng, có thư đi thư lại | 16 | 6 | 0 / 12 / 4 | 14 | 11 / 3 / 2 / 0 |
| d6 | Xét duyệt yêu cầu theo quy chế | 17 | 5 | 0 / 13 / 4 | 4 | 2 / 10 / 5 / 0 |
| **Tổng** | | **100** | **37** | **38 / 39 / 23** | **63** | **20 / 40 / 37 / 3** |

Thang độ phức tạp: **Rất cao** = từ 50 trang scan trở lên, hoặc quy trình nhiều màn hình hay nhiều nguồn có thao tác khó đảo ngược. **Cao** = phải kết hợp từ ba nguồn hoặc có thứ tự ưu tiên lý do. **Trung bình** = một quy chế, ít bản ghi. **Thấp** = một nguồn, quy tắc cơ học.

## 4. 37 họ

| Họ | Số task | Phải làm gì | Bẫy chính |
|---|---|---|---|
| d1.cap-nhat-gia-hang-loat | 4 | Sửa giá nhập, giá bán theo thông báo NCC | Xét khuyến mãi theo ngày hiệu lực; tính biên lợi nhuận rồi làm tròn |
| d1.dieu-chinh-ton-kho | 5 | Lập phiếu điều chỉnh từ biên bản kiểm kê | Phải lùi tồn về ngày chốt; phiếu lập sai chỉ bù được, không sửa được |
| d1.duyet-phieu-chi-gui | 3 | Duyệt phiếu chi trên desktop ảo | Chữ ký, con dấu trên ảnh; mỗi biến thể một bộ quy chế |
| d1.nhap-kho-theo-giao-hang | 5 | Lập phiếu nhập từ phiếu giao | Số viết tay; không nhập vượt phần còn phải giao |
| d2.bang-cong-luong | 2 | Tính lương từ chấm công | Thuế lũy tiến, thứ tự làm tròn |
| d2.cong-theo-thang | 2 | Tổng hợp chi theo kỳ | Kỳ chốt ngày 25; phiếu hủy chỉ ghi ở ghi chú |
| d2.dien-gia-tri | 2 | Sửa bảng điểm theo chuỗi việc | Việc sau dựa trên kết quả việc trước; ô gộp |
| d2.duyet-chi-quy | 2 | Duyệt phiếu chi trên app X11 | Số dư quỹ trừ dần theo thứ tự nộp; xử lý rồi không sửa được |
| d2.duyet-don-nghi-phep | 2 | Duyệt đơn nghỉ trên app X11 | Đối chiếu bảng trực; xử lý rồi không sửa được |
| d2.duyet-thanh-toan-ncc | 3 | Xét 12 đề nghị thanh toán | Thư sau thay thư trước; ủy quyền có hạn mức và thời hạn |
| d2.max-theo-nhom | 2 | Doanh thu lớn nhất theo chi nhánh | Dữ liệu nhập tay, điều chỉnh, sáp nhập, tỷ giá |
| d2.tach-thanh-dong | 2 | Tách ô nhiều đơn thành từng dòng | Đơn hủy viết bằng lời |
| d3.don-thu-muc-chung | 4 | Giữ bản hợp lệ mới nhất | Tên file sai lệch nội dung |
| d3.khoi-phuc-sao-luu | 3 | Khôi phục từ chuỗi gói | Gói hỏng làm đứt chuỗi; quyền file nằm trong ảnh |
| d3.phan-tich-nhat-ky | 4 | Đếm lỗi theo giờ Việt Nam | Múi giờ; tên dịch vụ nằm trong ảnh |
| d3.ra-soat-du-lieu-ca-nhan | 3 | Tách tệp có dữ liệu cá nhân | Số bị gạch ngang; mã trùng định dạng CCCD |
| d3.sua-cau-hinh | 3 | Áp phiếu thay đổi cấu hình | Thẩm quyền; đồng bộ nhiều tệp |
| d4.doi-chieu-nhap-kho | 2 | Tính tiền phải trả trong app X11 | Tính theo số nhận đạt |
| d4.hoa-don-viet-tay | 3 | Nhập phiếu thu viết tay | Số bằng chữ ưu tiên; phiếu trùng |
| d4.tim-hoa-don | 1 | Tìm một hóa đơn trong 8 ảnh | Cửa hàng tên gần giống |
| d4.tong-theo-cua-hang | 1 | Cộng tiền theo cửa hàng từ 7 ảnh | Tạm tính và thanh toán |
| d4.tra-danh-sach | 1 | Lọc bảng trong PDF có lớp chữ | Đầu ra không có tiêu đề |
| d4.trich-cong-van | 2 | Trích ba trường từ PDF scan | Số công văn được nhắc khác số của công văn này |
| d4.xem-bao-cao | 2 | Điền chỉ tiêu từ báo cáo trong app X11 | Đúng năm, đúng chỉ tiêu |
| d4.xem-hop-dong | 2 | Điền lương từ hợp đồng trong app X11 | Thông tin nằm ở nhiều điều khoản |
| d4.xem-tim-hoa-don | 2 | Tìm hóa đơn trong app X11 | Gõ tiếng Việt có dấu vào form |
| d5.cap-nhat-thong-tin-khach | 2 | Xét đổi thông tin, trả lời khách, qua desktop | Đóng ticket rồi không mở lại; thư đủ nhãn |
| d5.chon-nha-cung-cap | 2 | Chọn NCC từ báo giá đính kèm, qua desktop | Tối ưu tổng chi phí, không phải đơn giá |
| d5.doi-chieu-ba-ben | 3 | Khớp đơn mua, hóa đơn, phiếu kho | Dòng "ĐÃ HỦY"; bốn mã lỗi có thứ tự |
| d5.don-hang-b2b | 3 | Tạo đơn từ thư khách | Bảng giá mới thay bảng cũ |
| d5.ho-so-du-thau | 3 | Gom hồ sơ thầu | Phụ lục ảnh đính chính thư mời |
| d5.tra-cuu-bao-hanh | 3 | Tính hạn bảo hành, trả lời | Cộng tháng theo lịch; gộp khoảng sửa chữa |
| d6.ap-dung-ma-giam-gia | 4 | Xét mã giảm giá cho 3–5 yêu cầu | Bảy mã lý do có thứ tự |
| d6.cong-tac-phi | 4 | Duyệt công tác phí một phòng | Chức danh theo hồ sơ; bốn cách tính hạn nộp |
| d6.duyet-nghi-phep | 2 | Duyệt đơn nghỉ qua desktop | Quy tắc thâm niên chỉ có ở một biến thể |
| d6.han-muc-cong-no | 2 | Xét đơn bán chịu qua desktop | Cộng dồn theo giờ đặt; ngoại lệ hạng Vàng |
| d6.hoan-tien | 5 | Xử lý một yêu cầu hoàn tiền | Ngày làm việc hay ngày lịch |

## 5. Năm phát hiện quan trọng

**5.1. Biến thể cùng họ có luật khác nhau.** Đã so quy chế PDF giữa các biến thể:

| Họ | Khác nhau |
|---|---|
| d1.duyet-phieu-chi-gui | Hạn mức 15, 10, 20 triệu. s0105 không có điều khoản chữ ký; s0116 thêm chữ ký Giám đốc |
| d6.cong-tac-phi | Hạn nộp 10 ngày lịch, 5 ngày lịch, 10 ngày làm việc, 7 ngày làm việc |
| d6.hoan-tien | 7 ngày làm việc, 10 ngày làm việc, 10 ngày lịch kể cả ngày giao |
| d6.han-muc-cong-no | Cho quá hạn 15 ngày; hoặc không cho quá hạn nhưng có ngoại lệ hạng Vàng và đơn trả trước |
| d6.duyet-nghi-phep | 14 ngày phép kèm thâm niên và báo trước; hoặc 12 ngày, không có hai điều đó |

Harness nhớ luật theo tên họ sẽ sai ở bộ Private, và còn vi phạm quy định "cài sẵn lời giải". Năng lực cần có là đọc quy chế ngay lúc chạy.

**5.2. Thị giác là năng lực cốt lõi, không phải phụ trợ.** 63/100 task cần nó. Trong 11 task nặng nhất có 906 trang scan, mỗi trang rất ít chữ (trung vị 232 token). Khó ở số lượng và ở dấu hiệu nhỏ (✓/✗, "ĐÃ HỦY", gạch ngang), không khó ở độ phân giải. Riêng nhóm phiếu thu viết tay là khó vì nét chữ.

**5.3. Trong bộ public, web không cần trình duyệt.** 39 task web cho sẵn cookie ở `/app/.session`; lời giải mẫu của BTC gửi thẳng form POST bằng curl. Giao diện lại đổi giữa các task: 4 kiểu giao diện và 4 đường dẫn gốc. Khám phá form bằng HTTP rẻ hơn điều khiển trình duyệt, nhưng không được viết cứng selector hay URL.

**5.4. GUI có hai cơ chế khác nhau.** 12 task điều khiển bằng `xdotool` trên màn hình 1280×800 trong container; 11 task gọi API chụp màn hình và gửi thao tác tới `gui.local:8000`, màn hình 1280×720. Công cụ GUI cần một giao diện chung cho hai phần thực thi.

**5.5. Phần khó nhất là tuân thủ đặc tả, không phải thao tác.** Tính toán hầu hết đơn giản khi đã có đủ dữ kiện. Task hỏng vì bỏ sót một điều khoản, sai thứ tự ưu tiên, hoặc bấm trước khi đọc xong. 25 task có thao tác đã xác định là không hoặc khó đảo ngược (phiếu, ticket, thư); 29 task khác chưa rõ, nên coi là không đảo ngược được.

## 6. Dạng khó nhất

| Hạng | Dạng | Task | Vì sao |
|---|---|---|---|
| 1 | Quy trình d5 qua desktop | 4 | Nhiều màn hình, đọc PDF qua ảnh chụp, gõ thư tiếng Việt có dấu, gửi rồi không thu lại được, giới hạn 10 phút |
| 2 | Task từ 50 trang scan | 11 | Đọc tuần tự sẽ hết giờ hoặc tràn 64K; sót một phiếu là sai |
| 3 | Đối chiếu ba bên | 3 | Ba nguồn khác định dạng, thứ tự mã lỗi, thư từ chối, bút toán |
| 4 | Hạn mức công nợ qua desktop | 2 | Phải mở nhiều màn hình và cộng dồn theo thứ tự thời gian |
| 5 | Duyệt trên app X11 không sửa lại được | 4 | Một lần bấm nhầm là hỏng cả task |

## 7. Dự đoán cho bộ Private

- Số hiệu biến thể nhảy cóc (s0100, s0101, s0103, s0117, s0125…), gợi ý có bộ sinh đề và bộ Private lấy các số khác (HYPOTHESIS).
- Sáu họ ví dụ không nằm trong bộ public, nên BTC có ít nhất 43 họ. "Dạng hoàn toàn mới" vì thế nhiều khả năng vẫn dùng cùng các nền: web nghiệp vụ, hộp thư, desktop ảo, app X11, file (HYPOTHESIS). Công cụ theo **nền** có giá trị lâu hơn công cụ theo **dạng đề**.

## 8. Nguồn gốc dữ liệu

Tải lúc 2026-12-22 13:34 (UTC+7) từ nhánh `main` của `github.com/Longkyoladn/VNPT-AI-track-2`, commit `df566fd985ea018b8f1055a6f39a99687f7e1780`. Hash blob Git của cả hai file khớp với cây trên GitHub.

| File | Byte | SHA-256 |
|---|---|---|
| `vnptai-track2-kit-public-100.zip` | 38.687.671 | `325980dc8ddaaf4cbecec05763d5c6d982659174d1bac2d5c204ed1e8bf34b9a` |
| `VNPT-AI-Hackathon-2026_LLM-API-Integration_v1.0.pdf` | 351.186 | `bbc0b4ba3db6257a6c76287c275dff2f5142f7f3d3f91578502c8e93acdc56e5` |

Kiểm tra trước khi giải nén: 1.393 file, không path traversal, không symlink, không mã hóa, không tỉ lệ nén bất thường. PDF không có JavaScript, lệnh khởi chạy hay file nhúng. Bản gốc ở `data/raw/`, bản giải nén ở `data/extracted/kit/`. Cả hai bị ignore.
