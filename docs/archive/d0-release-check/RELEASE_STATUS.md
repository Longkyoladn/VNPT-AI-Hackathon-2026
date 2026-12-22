# RELEASE_STATUS — Tình trạng phát hành đề Track 2

> Lần kiểm tra: 2026-12-22, 10:14–10:30 (UTC+7), ngày khai mạc. Người kiểm tra: trợ lý kỹ thuật.
> Nhãn bằng chứng theo `PROJECT.md` §5. Chi tiết từng nguồn ở `SOURCES.md`.

## 1. Kết luận: **UNVERIFIED**

Chưa đủ bằng chứng để kết luận đề đã phát hành hay chưa.

- **Không nguồn chính thức công khai nào có tài nguyên Track 2.** Trang thể lệ [S1], trang tin và trang sự kiện của VNPT AI, GitHub và Hugging Face của VNPT AI đều chưa có đề, Public Test, `btc`, Instruction hay tài liệu API. Kết quả tìm kiếm cũng không có bài nào đăng ngày 21–22/12.
- **BTC chưa thông báo rằng đề chưa phát hành**, nên chưa đủ điều kiện xếp NOT RELEASED.
- **Kênh có khả năng cao nhất là portal** https://hackathon.vnptai.io/ (INFERRED, §3). Portal yêu cầu đăng nhập. Phiên này không có công cụ trình duyệt và không có tài khoản, nên **chưa xem được nội dung sau đăng nhập**. Đây là bước kiểm tra quyết định còn thiếu.
- **Facebook và LinkedIn của VNPT AI chặn truy cập tự động** (Facebook trả HTTP 400, LinkedIn lỗi TLS). Hai kênh này chưa được kiểm tra.
- **Có dấu hiệu mạnh là BTC đã chuẩn bị tài nguyên**: Docker Hub có namespace `vnptaihackathon` ("VNPT AI Hackathon"), tạo ngày 18/12/2026, chứa 5 image `track2-*` cùng tag `public-100` (§2). **Chưa nguồn chính thức nào trỏ tới namespace này**, nên chưa xác minh được đây là của BTC.
- Thời điểm kiểm tra là sáng ngày khai mạc, còn thể lệ không ghi giờ mở cổng. Chưa thấy tài nguyên vào lúc này không có nghĩa là chưa phát hành.

## 2. Phát hiện mới: image Docker `vnptaihackathon/track2-*`

Nguồn: Docker Hub API công khai. Chỉ đọc metadata, **không pull, không tải manifest, config hay layer, không chạy**. Dữ liệu gốc ở `technical/dockerhub_vnptaihackathon_metadata_2026-12-22.json`.

| Image | Tag | Đẩy lên lúc (UTC) | Kích thước nén | Nền tảng | Lượt pull |
|---|---|---|---|---|---|
| `track2-env-base` | `public-100` | 2026-12-18 09:10 | 547 MB | linux/amd64 | 30 |
| `track2-biz-app` | `public-100` | 2026-12-18 20:09 | 45 MB | linux/amd64 | 61 |
| `track2-gui-desktop` | `public-100` | 2026-12-18 09:11 | 537 MB | linux/amd64 | 45 |
| `track2-gui-service` | `public-100` | 2026-12-18 20:09 | 61 MB | linux/amd64 | 72 |
| `track2-verifier-base` | `public-100` | 2026-12-18 20:09 | 220 MB | linux/amd64 | 64 |

Đánh giá:

- Tài khoản Docker Hub là loại `User`, không phải tổ chức đã xác minh. Tạo lúc 2026-12-18 08:09 UTC. Không có mô tả.
- Tên image khớp với mô tả trong [S1]: môi trường có "ứng dụng web" (`biz-app`), "giao diện đồ họa" (`gui-desktop`, `gui-service`) và "bộ chấm" (`verifier-base`). Tag `public-100` khớp với "bộ 100 nhiệm vụ công khai".
- **INFERRED, độ tin cậy trung bình**: đây là image môi trường cho Public Test do BTC đẩy lên trước ngày khai mạc. **Chưa xác minh**: bất kỳ ai cũng đặt được tên tài khoản như vậy.
- Không tìm thấy namespace tương tự nào khác (đã thử 7 biến thể). Không có repo GitHub nào nhắc tới namespace này.

Quy tắc trước khi dùng:

1. Chỉ pull sau khi Instruction hoặc portal của BTC trỏ tới đúng namespace này. Khi pull, ghim theo digest đã ghi trong file JSON.
2. Kiểm tra trước khi chạy: `docker image inspect`, xem lịch sử layer, user, entrypoint, cổng mở và biến môi trường. Không chạy với `--privileged` hay mount thư mục của máy.
3. **Không mở hay đọc nội dung `track2-verifier-base`** ngoài phạm vi Instruction cho phép. Thể lệ loại đội "đọc hay can thiệp bộ chấm" (CONFIRMED [S1]). Harness không bao giờ được truy cập image hay container này.

## 3. Checklist tài nguyên bắt buộc

| # | Tài nguyên | Trạng thái | Căn cứ và ghi chú |
|---|---|---|---|
| 1 | Đề thi chính thức Track 2 | **Chưa thấy** đặc tả kỹ thuật | [S1] chỉ có mô tả chung. Nội dung Track 2 không đổi so với 20/12. |
| 2 | Bộ 100 nhiệm vụ Public Test | **Chưa thấy** | [S1] xác nhận sẽ cấp. Có image tag `public-100` nhưng chưa xác minh (§2). |
| 3 | CLI `btc` | **Chưa thấy** | Không có trên GitHub, Docker Hub hay PyPI. Gói `btc` trên PyPI là công cụ bitcoin, không liên quan. |
| 4 | Sample tasks và sample graders | **Chưa thấy** | [S1] xác nhận sẽ cấp "nhiệm vụ mẫu đi kèm bộ chấm điểm". |
| 5 | Instruction cho thí sinh | **Chưa thấy** | |
| 6 | Starter kit hoặc baseline harness | **Chưa thấy** | [S1] không hứa cung cấp starter kit. |
| 7 | Docker images và cấu hình môi trường | **Có dấu hiệu, chưa xác minh** | §2. Chưa có file cấu hình hay compose. |
| 8 | Tài liệu API, model và giới hạn | **Chưa thấy** | Mã client của portal có hàm lấy `service-key` (INFERRED: nơi lấy API key; `technical/README.md` §2). |
| 9 | Timeout, token, chi phí, tài nguyên tính toán | **Một phần, đã biết từ trước** | 10 phút một lượt (CONFIRMED [S1]). Quota, token, CPU và RAM: UNKNOWN. |
| 10 | Định dạng submission ZIP | **Chưa thấy** | [S1]: dùng `btc` để đóng gói. Portal có hàm upload (INFERRED). |
| 11 | Quy tắc chấm và leaderboard | **Một phần, đã biết từ trước** | Vòng 1: độ chính xác 100%. Vòng 2: 70/20/10 (CONFIRMED [S1]). Chưa có công thức. Portal có leaderboard và lịch sử nộp (INFERRED). |
| 12 | Quy định dùng công cụ AI bên ngoài | **Chưa thấy** | Q-E3 vẫn mở. |

## 4. Thay đổi so với nghiên cứu ngày 2026-12-20 (`docs/COMPETITION.md`)

| Mục | 20/12 | 22/12 | Nhãn |
|---|---|---|---|
| Nội dung Track 2 trên [S1] | Như `COMPETITION.md` §3–§11 | **Không đổi**: timeline, quy định công nghệ, vòng 1, vòng 2, tiêu chí, điều kiện loại, giải thưởng | CONFIRMED |
| Mâu thuẫn ngày chung kết | 30/12 hay 07/01/2027 | **Vẫn còn**: tiêu đề "Đêm Chung Kết (30/12/2026)", timeline ghi 07/01/2027 | CONFLICT |
| Tiêu đề portal [S2] | "VNPT AI - Hackathon Age of AInicorns" | "**VNPT AI - Sovereign Intelligence Now**". `/` chuyển hướng 307 sang `/login`; form gồm email và mật khẩu | CONFIRMED. Suy luận I8 ("portal dùng lại từ 2025") đã lỗi thời |
| Chức năng portal | Không rõ | Mã client công khai có: upload kết quả, gửi và xem Docker submission, lấy service key, leaderboard, lịch sử, xoá bài nộp. API base `api.idg.vnpt.vn` | INFERRED, trung bình |
| Image môi trường | Không có | `vnptaihackathon/track2-*:public-100` (§2) | INFERRED, chưa xác minh |
| Sự kiện phát động | Không ghi nhận | Phát động tại PTIT TP.HCM, 08:30–10:30 ngày 17/12/2026. Hạn "16h00 ngày 16/12" chỉ là hạn đăng ký dự buổi phát động, **không phải** hạn đăng ký cuộc thi (cổng đăng ký đóng 30/12 theo [S1]) | CONFIRMED [A1] |

Đề xuất sửa `docs/COMPETITION.md` khi chủ repo cho phép: cập nhật I8 và §1 về portal, thêm sự kiện 17/12, thêm hàng "image Docker" ở §12 kèm nhãn INFERRED.

## 5. Việc cần làm tiếp

Chủ repo:

1. Đăng nhập portal https://hackathon.vnptai.io/login. Kiểm tra: thông báo, tài liệu, link tải `btc`, Public Test, nhiệm vụ mẫu, API key hoặc service key, Instruction, mẫu báo cáo.
2. Nếu có tài nguyên: tải vào `contest/` (đã bị ignore). Không đưa API key vào chat hay file được Git theo dõi. Báo lại để trợ lý kiểm tra an toàn, lập danh mục và phân tích.
3. Xem Facebook https://www.facebook.com/vnptai và LinkedIn https://www.linkedin.com/company/vnpt-ai trên trình duyệt đã đăng nhập: tìm bài ngày 21–22/12, link livestream khai mạc, nhóm Discord hoặc Zalo.
4. Kiểm tra email của trưởng nhóm, kể cả thư mục spam: BTC có thể gửi tài khoản portal hoặc hướng dẫn qua email.

Câu hỏi gửi BTC (bổ sung vào `docs/OPEN_QUESTIONS.md` khi được phép sửa docs):

- Namespace Docker Hub `vnptaihackathon` có phải của BTC không? Có được pull các image `track2-*:public-100` trước khi có Instruction không?
- Giờ mở cổng và giờ phát tài nguyên Track 2 ngày 22/12.
- Các câu P0 cũ: Q-A3 (quota), Q-B1 (harness chạy ở đâu), Q-D1 (hạn chốt), Q-E1, Q-E2, Q-E3, Q-E4.

Kiểm tra lại nhanh (không trùng việc đã làm). Tải lại [S1], trích văn bản như `official/README.md` mô tả, rồi so SHA256 với `official/S1_sovereign-intelligence-now_2026-12-22.txt`. Sau đó gọi lại Docker Hub API cho namespace `vnptaihackathon` để xem có tag hay image mới không.
