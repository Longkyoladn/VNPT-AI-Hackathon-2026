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
- Không công khai tài liệu nội bộ cuộc thi khi chưa xác minh quyền sử dụng. Tài liệu của BTC đặt trong `data/` và `contest/` (bị ignore). Không sửa file trong `data/extracted/kit/tasks/`: task bị sửa được 0 điểm.
- Không sao chép lời giải, không can thiệp grader, không làm bất cứ việc gì vi phạm thể lệ.
- Nếu BTC yêu cầu khai báo công cụ AI hỗ trợ phát triển, khai báo đầy đủ trong báo cáo kỹ thuật. Câu hỏi này đang chờ BTC trả lời (Q-E3).

## 3a. Commit và push

Milestone là một đơn vị công việc hoàn chỉnh, có thể kiểm tra được. Ví dụ: một bộ tài liệu được cập nhật, một thành phần harness chạy được kèm kết quả đo, một lượt benchmark đã ghi lại. Không commit trạng thái dở dang chỉ để "lưu tiến độ".

Trước khi commit:

1. `git status` và `git diff`: chỉ có các thay đổi thuộc milestone. Không có file rác, file lớn hay file nhị phân ngoài dự kiến.
2. Quét secret: API key, token, mật khẩu, khoá riêng, file `.env`. Không có nội dung nào từ `data/`, `contest/`, `runs/` hay trace.
3. Quét dữ liệu cá nhân không cần thiết: email, số điện thoại, đường dẫn máy cá nhân.
4. Không có attribution của trợ lý AI trong file hay trong message.
5. Line ending LF cho file chạy trong Linux/Docker.

Commit và push:

- Message theo dạng `<loại>: <mô tả ngắn>`, ví dụ `docs: ...`, `feat: ...`, `fix: ...`, `eval: ...`. Không có dòng attribution.
- Push thường lên `origin main` (hoặc nhánh đang làm). Không dùng `--force` hay `--force-with-lease`.
- Sau khi push: so SHA cục bộ với `git ls-remote origin`. Ghi SHA vào `work.log`.
- Nếu push bị từ chối vì remote có commit mới: dừng lại, fetch và báo chủ repo. Không tự rebase hay ghi đè.

## 4. Ràng buộc thể lệ chuyển thành quy tắc kỹ thuật

Nguồn: `docs/COMPETITION.md` §2 và §6.

| Thể lệ | Quy tắc trong mã |
|---|---|
| Chỉ dùng 3 model VNPT AI, qua gateway BTC, bằng key của đội | Mọi lời gọi model đi qua một adapter duy nhất. Image không chứa SDK hay model nào khác. OCR hoặc ML cục bộ chỉ được thêm khi Q-E2 có câu trả lời. |
| Mạng chỉ tới dịch vụ của nhiệm vụ và kho pip/apt | Không có công cụ web search hay tải nội dung từ internet. Không tải tài nguyên lúc chạy (ví dụ `playwright install`). Tắt telemetry của thư viện. |
| Không thay đổi giới hạn hoặc cấu hình chuẩn | Không sửa timeout, ulimit, tài nguyên container, `track2.json` hay thư mục job. |
| Không đọc hay can thiệp bộ chấm | Harness chạy trên host, nơi có toàn bộ kit: không mở file nào ngoài mã của chính nó và `logs_dir`. Trong container chỉ làm việc ở `/app` và `/tmp`. Không chạy lệnh quét toàn filesystem (`find /`, `grep -r /`, `ls -R /`). |
| Không cài sẵn lời giải cho từng nhiệm vụ | Không có nhánh code hay prompt theo ID, tên họ hay chuỗi đặc trưng của nhiệm vụ. `docs/task_catalog.csv` không đi vào gói harness (`docs/ARCHITECTURE.md` §5). |
| Tối đa 10 phút một lượt, chấm trạng thái lúc dừng | Có budget manager. Ghi đầu ra sớm và ghi nguyên tử (ghi file tạm rồi rename). `trajectory.json` ghi sau mỗi bước. |
| Mã nguồn mở phải ghi rõ license | Mọi dependency và đoạn mã mượn được ghi vào `docs/archive/phase0/REFERENCES.md` §F cho tới khi có file license riêng của harness. Với repo không có license, chỉ đọc ý tưởng, không chép mã. |

## 5. Nhãn bằng chứng

Mọi nhận định quan trọng về cuộc thi phải mang một nhãn:

- **CONFIRMED**: nguồn chính thức xác nhận. Ghi URL và ngày truy cập.
- **INFERRED**: suy ra từ dữ liệu hiện có. Ghi căn cứ và mức độ tin cậy.
- **OBSERVED**: thấy trực tiếp trong kit hoặc mã nguồn, BTC không viết thành quy định.
- **HYPOTHESIS**: giả thuyết cần đo.
- **UNKNOWN**: chưa công bố hoặc chưa xác minh.
- **CONFLICT**: các nguồn mâu thuẫn nhau. Ghi cả hai phía.

Không viết thông tin chưa truy cập được nguồn như thể đã xác minh.

## 6. Quy ước kỹ thuật

Đây là đề xuất. Chốt khi bắt đầu viết harness.

- Python: harness chạy trên host, cần ≥3.12 vì Harbor 0.27.0. Container của BTC dùng 3.12.16. Dùng môi trường ảo riêng, không cài vào Python hệ thống.
- Dependency: khoá phiên bản bằng `uv.lock`. Mỗi dependency mới phải ghi license và lý do.
- Line ending: LF cho mọi file chạy trong Linux/Docker, được ép bởi `.gitattributes`. Máy đang đặt `core.autocrlf=true`.
- Cấu hình qua biến môi trường. `.env` bị ignore. Chỉ commit `.env.example`, chứa tên biến, không chứa giá trị.
- Tên model lấy từ `VNPTAI_MODELS`, không viết cứng.
- Mỗi lượt benchmark lưu: commit hash, file cấu hình, model, thời gian, kết quả từng nhiệm vụ, số token. Lưu trong `runs/` (bị ignore).

## 7. Quy trình thay đổi harness

1. Ghi giả thuyết: thay đổi gì, kỳ vọng sửa nhóm lỗi nào, có thể làm hỏng gì.
2. Mỗi lần chỉ thay một yếu tố.
3. Chạy smoke test, sau đó so sánh cặp trên dev subset. Kiểm tra holdout khi thay đổi có thể ảnh hưởng khả năng tổng quát hoá (`docs/EXPERIMENT_PLAN.md` §2).
4. Chỉ chạy full regression khi cần thiết và quota cho phép (`docs/EXPERIMENT_PLAN.md` §4). Ví dụ: trước khi nộp một bản quan trọng, hoặc sau thay đổi ảnh hưởng nhiều nhóm nhiệm vụ.
5. Ghi vào `work.log`: số nhiệm vụ sửa được, số nhiệm vụ bị hỏng, token, thời gian, số lời gọi đã dùng.

## 8. Môi trường máy

Kiểm tra lại ngày 2026-12-22, không cài đặt hay nâng cấp gì. Kit yêu cầu: RAM từ 8 GB, đĩa trống từ 30 GB, Python ≥3.12, WSL 3.0.5.

| Thành phần | Trạng thái |
|---|---|
| OS | Windows 11 Pro 10.0.26100 |
| CPU / RAM | Ryzen 7 8845HS 8C/16T; RAM 15.3 GB, trống khoảng 1.5 GB lúc kiểm tra. Đủ mức tối thiểu của kit, nhưng chạy song song nhiều task có thể thiếu |
| GPU | RTX 4060 Laptop, Radeon 780M. Không dùng cho harness vì không được dùng model ngoài danh sách. |
| Đĩa | C: trống 132.3 GB. Đủ |
| Git | 2.54.0.windows.1; `core.autocrlf=true`; `init.defaultBranch=master` (repo đang dùng `main`) |
| Python | 3.14.3 (mặc định), 3.13 (qua launcher `py`) |
| uv / Node / gh | 0.10.9 / v24.14.0 / 2.106.1 |
| Docker CLI / Compose | 29.7.2 / v5.5.1. Daemon **không chạy** vì Docker Desktop chưa khởi động. |
| WSL | WSL2, distro `Ubuntu` (mặc định) và `docker-desktop`, cả hai đang dừng. Bản **2.7.13, thấp hơn 3.0.5 mà kit yêu cầu**; nâng cấp cần chủ repo cho phép. Ubuntu 26.04.1, Python 3.14.4, thấy 7,4 GB RAM. Không có `.wslconfig`. |
| Repository | Nhánh `main` theo dõi `origin/main` trên repo private GitHub. Lịch sử xem `git log`. |

Lệnh kiểm tra lại (không phá huỷ):

```bash
git --version; python --version; py -0p; uv --version
docker --version; docker compose version; docker info
wsl --status; wsl -l -v
git status --short --branch; git remote -v
```

`track2` và Harbor 0.27.0 cài trong môi trường ảo riêng của kit (cập nhật 2026-12-23). Cách cài: kit `README.md`.

## 9. Bản đồ thư mục

```text
README.md, PROJECT.md, work.log
docs/            tài liệu hiện hành (xem README.md)
docs/archive/    tài liệu cũ, không cập nhật
data/raw/        ZIP và PDF gốc của BTC, không sửa — bị ignore
data/extracted/  bản giải nén, không sửa — bị ignore
contest/         bản chụp trang BTC — bị ignore
runs/            kết quả benchmark và trace — bị ignore
harness/         mã harness, kiểm thử, công cụ
results/         kết quả từng bản nộp, chỉ số liệu tổng hợp
experiments/     thí nghiệm gọi model ban đầu
```
