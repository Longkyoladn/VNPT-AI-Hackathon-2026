# PROJECT — Hướng dẫn làm việc chung

Áp dụng cho mọi phiên phát triển, dù người làm là thành viên đội hay trợ lý kỹ thuật.

## 1. Mục tiêu

Tối đa hoá điểm Private Test của Track 2. Trọng số: độ chính xác 70%, độ ổn định 20% (đúng ở cả 3 lượt chạy), hiệu quả token 10%.

Đây là dự án thi đấu, không phải sản phẩm trình diễn. Mỗi thay đổi phải trả lời được hai câu: nó tăng điểm tiêu chí nào, và đo bằng cách nào.

## 2. Bắt đầu và kết thúc một phiên

Bắt đầu:

1. Đọc `PROJECT.md` (file này).
2. Đọc phần cuối `work.log`.
3. Đọc `docs/HANDOFF.md`.
4. Chỉ mở thêm file trong `docs/` khi việc đang làm cần đến. Không quét toàn bộ repository.

Kết thúc: ghi một mục vào `work.log`. Nếu trạng thái dự án thay đổi đáng kể, cập nhật `docs/HANDOFF.md`. Nếu vừa xong một milestone, commit và push theo §3a.

## 3. Quy tắc bắt buộc

- Chỉ làm việc trong workspace này. Không thay đổi cấu hình hệ thống hoặc các dự án khác.
- Không cài dependency nặng, không tải LLM cục bộ, không dùng API trả phí khi chưa được chủ repo cho phép.
- Được chủ động commit và push lên repository private hiện tại sau khi hoàn thành mỗi milestone, với điều kiện đã kiểm tra thay đổi và bảo mật theo §3a. Quyền này do chủ repo cấp ngày 2026-12-20.
- Không force-push, không xoá nhánh, không viết lại lịch sử: không amend hay rebase commit đã push, không `reset --hard` trên nhánh đã push.
- Dùng Git identity hiện tại của chủ repo. Không thay đổi Git identity.
- Không đưa tên trợ lý hay công cụ AI, hoặc các dòng `Co-authored-by`, `Generated-by`, vào commit, README, banner hay metadata dự án.
- Không lưu API key, token hay thông tin xác thực vào Git. Không in secret ra log hoặc trace.
- Không công khai tài liệu nội bộ cuộc thi khi chưa xác minh quyền sử dụng. Tài liệu của BTC đặt trong `contest/` (bị ignore).
- Không sao chép lời giải, không can thiệp grader, không làm bất cứ việc gì vi phạm thể lệ.
- Nếu BTC yêu cầu khai báo công cụ AI hỗ trợ phát triển, khai báo đầy đủ trong báo cáo kỹ thuật. Câu hỏi này đang chờ BTC trả lời (Q-E3).

## 3a. Commit và push

Milestone là một đơn vị công việc hoàn chỉnh, có thể kiểm tra được. Ví dụ: một bộ tài liệu được cập nhật, một thành phần harness chạy được kèm kết quả đo, một lượt benchmark đã ghi lại. Không commit trạng thái dở dang chỉ để "lưu tiến độ".

Trước khi commit:

1. `git status` và `git diff`: chỉ có các thay đổi thuộc milestone. Không có file rác, file lớn hay file nhị phân ngoài dự kiến.
2. Quét secret: API key, token, mật khẩu, khoá riêng, file `.env`. Không có nội dung nào từ `contest/`, `runs/` hay trace.
3. Quét dữ liệu cá nhân không cần thiết: email, số điện thoại, đường dẫn máy cá nhân.
4. Không có attribution của trợ lý AI trong file hay trong message.
5. Line ending LF cho file chạy trong Linux/Docker.

Commit và push:

- Message theo dạng `<loại>: <mô tả ngắn>`, ví dụ `docs: ...`, `feat: ...`, `fix: ...`, `eval: ...`. Không có dòng attribution.
- Push thường lên `origin main` (hoặc nhánh đang làm). Không dùng `--force` hay `--force-with-lease`.
- Sau khi push: so SHA cục bộ với `git ls-remote origin`. Ghi SHA vào `work.log`.
- Nếu push bị từ chối vì remote có commit mới: dừng lại, fetch và báo chủ repo. Không tự rebase hay ghi đè.

## 4. Ràng buộc thể lệ chuyển thành quy tắc kỹ thuật

Nguồn: `docs/COMPETITION.md` §5 và §9 (CONFIRMED).

| Thể lệ | Quy tắc trong mã |
|---|---|
| Chỉ dùng 3 model VNPT AI, qua gateway BTC, bằng key của đội | Mọi lời gọi model đi qua một adapter duy nhất. Image không chứa SDK hay model nào khác. OCR hoặc ML cục bộ chỉ được thêm khi Q-E2 có câu trả lời. |
| Mạng chỉ tới dịch vụ của nhiệm vụ và kho pip/apt | Không có công cụ web search hay tải nội dung từ internet. Không tải tài nguyên lúc chạy (ví dụ `playwright install`). Tắt telemetry của thư viện. |
| Không thay đổi giới hạn hoặc cấu hình chuẩn | Không sửa timeout, ulimit, tài nguyên container hay cấu hình `btc`. |
| Không đọc hay can thiệp bộ chấm | Ưu tiên giới hạn công cụ và phạm vi truy cập theo quy định BTC: dùng tool BTC cung cấp nếu có; công cụ file chỉ làm việc trong các thư mục được phép. Không chạy lệnh quét toàn filesystem (`find /`, `grep -r /`, `ls -R /`). Denylist đường dẫn chỉ là lớp phụ, không phải biện pháp đầy đủ (`docs/ARCHITECTURE.md` §3.6). |
| Không cài sẵn lời giải cho từng nhiệm vụ | Không có nhánh code theo ID, tên hay chuỗi đặc trưng của nhiệm vụ. Có kiểm tra tự động (`docs/EVALUATION.md` §9). |
| Tối đa 10 phút một lượt, chấm trạng thái lúc dừng | Có budget manager. Ghi đầu ra sớm và ghi nguyên tử (ghi file tạm rồi rename). |
| Mã nguồn mở phải ghi rõ license | Mọi dependency và đoạn mã mượn được ghi vào `docs/REFERENCES.md` §F. Với repo không có license, chỉ đọc ý tưởng, không chép mã. |

## 5. Nhãn bằng chứng

Mọi nhận định quan trọng về cuộc thi phải mang một trong bốn nhãn:

- **CONFIRMED**: nguồn chính thức xác nhận. Ghi URL và ngày truy cập.
- **INFERRED**: suy ra từ dữ liệu hiện có. Ghi căn cứ và mức độ tin cậy.
- **UNKNOWN**: chưa công bố hoặc chưa xác minh.
- **CONFLICT**: các nguồn mâu thuẫn nhau. Ghi cả hai phía.

Không viết thông tin chưa truy cập được nguồn như thể đã xác minh.

## 6. Quy ước kỹ thuật

Đây là đề xuất. Chốt sau khi có tài nguyên của BTC.

- Python: dùng đúng phiên bản trong image của BTC. Quyết định ngày 2026-12-20: chưa cài Python mới; chờ image của BTC rồi mới chọn. Python 3.14 mặc định của máy có thể lệch với container.
- Dependency: khoá phiên bản bằng `uv.lock`. Mỗi dependency mới phải ghi license và lý do.
- Line ending: LF cho mọi file chạy trong Linux/Docker, được ép bởi `.gitattributes`. Máy đang đặt `core.autocrlf=true`.
- Cấu hình qua biến môi trường. `.env` bị ignore. Chỉ commit `.env.example`, chứa tên biến, không chứa giá trị.
- Không hardcode cấu trúc task, tên model hay định dạng grader trước khi BTC công bố.
- Mỗi lượt benchmark lưu: commit hash, file cấu hình, model, thời gian, kết quả từng nhiệm vụ, số token. Lưu trong `runs/` (bị ignore).

## 7. Quy trình thay đổi harness

1. Ghi giả thuyết: thay đổi gì, kỳ vọng sửa nhóm lỗi nào, có thể làm hỏng gì.
2. Mỗi lần chỉ thay một yếu tố.
3. Chạy smoke test, sau đó so sánh cặp trên dev subset. Kiểm tra holdout khi thay đổi có thể ảnh hưởng khả năng tổng quát hoá (`docs/EVALUATION.md` §3–§4).
4. Chỉ chạy full regression khi cần thiết và quota cho phép (`docs/EVALUATION.md` §4.1). Ví dụ: trước khi nộp một bản quan trọng, hoặc sau thay đổi ảnh hưởng nhiều nhóm nhiệm vụ.
5. Ghi vào `work.log`: số nhiệm vụ sửa được, số nhiệm vụ bị hỏng, token, thời gian, số lời gọi đã dùng.

## 8. Môi trường máy

Kiểm tra ngày 2026-12-20, không cài đặt hay nâng cấp gì.

| Thành phần | Trạng thái |
|---|---|
| OS | Windows 11 Pro 10.0.26100 |
| CPU / RAM | Ryzen 7 8845HS 8C/16T; RAM 15.3 GB, trống 2.4 GB lúc kiểm tra |
| GPU | RTX 4060 Laptop, Radeon 780M. Không dùng cho harness vì không được dùng model ngoài danh sách. |
| Đĩa | C: trống 139.9 GB |
| Git | 2.54.0.windows.1; `core.autocrlf=true`; `init.defaultBranch=master` (repo đang dùng `main`) |
| Python | 3.14.3 (mặc định), 3.13 (qua launcher `py`) |
| uv / Node / gh | 0.10.9 / v24.14.0 / 2.106.1 |
| Docker CLI / Compose | 29.7.2 / v5.5.1. Daemon **không chạy** vì Docker Desktop chưa khởi động. |
| WSL | WSL2, distro `Ubuntu` (mặc định) và `docker-desktop`, cả hai đang dừng. Không có `.wslconfig`. Quyết định ngày 2026-12-20: chưa chỉnh WSL, chưa cấp thêm RAM. |
| Repository | Nhánh `main` theo dõi `origin/main` trên repo private GitHub. Commit đầu tiên `1ba0dfa` (tài liệu Phase 0). Lịch sử đầy đủ xem `git log`. |

Lệnh kiểm tra lại (không phá huỷ):

```bash
git --version; python --version; py -0p; uv --version
docker --version; docker compose version; docker info
wsl --status; wsl -l -v
git status --short --branch; git remote -v
```

Cấu hình benchmark đề xuất cho máy này nằm ở `docs/EVALUATION.md` §8.

## 9. Bản đồ thư mục

```text
README.md, PROJECT.md, work.log
docs/       tài liệu (xem README.md)
contest/    tài liệu, công cụ, nhiệm vụ của BTC — bị ignore
runs/       kết quả benchmark và trace — bị ignore
harness/    mã harness (chưa tạo, chờ tài nguyên BTC)
eval/       công cụ đánh giá (chưa tạo)
```
