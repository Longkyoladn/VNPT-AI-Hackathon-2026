# SOURCES — Nguồn đã kiểm tra

> Thời điểm là giờ UTC+7, ngày 2026-12-22, trừ khi ghi khác.
> Độ tin cậy: **Cao** = nguồn chính thức của BTC hoặc VNPT AI. **Trung bình** = đơn vị đối tác, hoặc dữ liệu kỹ thuật khớp với nguồn chính thức nhưng chưa được BTC xác nhận. **Thấp** = bên thứ ba hoặc tóm tắt của công cụ tìm kiếm.
> Bản HTML gốc và SHA256 lưu ở `contest/snapshots/2026-12-22/` (bị ignore, không commit). Bản văn bản trích xuất lưu trong `research/official/`.

## 1. Nguồn chính thức

| ID | URL | Lúc kiểm tra | Cách kiểm tra | Kết quả | Tin cậy | Nội dung đã xác minh |
|---|---|---|---|---|---|---|
| S1 | https://vnptai.io/sovereign-intelligence-now | 10:14 | Tải HTML trực tiếp, trích văn bản, liệt kê link | 200, 324.123 byte | Cao | Nội dung Track 2 trùng với `docs/COMPETITION.md`. Không có link tài liệu, Discord, Zalo, GitHub, Drive hay PDF. Script của trang không chứa URL ẩn. Link ra ngoài: portal, Facebook, TikTok, LinkedIn, form đăng ký. |
| S1-en, S1-vi | https://vnptai.io/en/sovereign-intelligence-now, `/vi/...` | 10:17 | Tải HTML | 404 | Cao | Không có bản theo ngôn ngữ. Chỉ dùng URL gốc. |
| S2 | https://hackathon.vnptai.io/ | 10:14 | Tải HTML và các chunk JS công khai của trang đăng nhập | 307 sang `/login`, rồi 200 | Cao | Tiêu đề "VNPT AI - Sovereign Intelligence Now". Form email và mật khẩu. Ứng dụng Next.js sau Cloudflare. Nội dung sau đăng nhập: **chưa kiểm tra**. Phân tích mã client ở `technical/README.md` §2. |
| N1 | https://vnptai.io/vi/news | 10:17 | Tải HTML | 200 | Cao | Không có bài nào về Hackathon 2026. Bài mới nhất trong danh sách đề ngày 28-08-2026. |
| N2 | https://vnptai.io/vi/sukien | 10:18 | Tải HTML | 200 | Cao | Không có sự kiện Hackathon 2026. Sự kiện mới nhất: VNPT AI Tech Updates 2026 (01/12/2026). Các bài Hackathon chỉ thuộc mùa 2025. |
| N3 | https://vnptai.io/vi/sukien/vnptai-hackathon-2025-age-of-ainicorns-chinh-thuc-khoi-dong | 10:19 | Tải HTML | 200 | Cao | Bài khai mạc mùa 2025 đăng đúng ngày khai mạc (05/12/2025). Không nói cách phát tài nguyên. Tiền lệ: bài khai mạc 2026 có thể xuất hiện muộn hơn trong ngày. |
| SOC1 | https://www.facebook.com/vnptai | 10:21 | curl | 400, trang chặn | Cao (nếu đọc được) | **Chưa kiểm tra được.** Cần trình duyệt đã đăng nhập. |
| SOC2 | https://www.linkedin.com/company/vnpt-ai | 10:21 | curl | Lỗi bắt tay TLS | Cao (nếu đọc được) | **Chưa kiểm tra được.** |
| SOC3 | https://www.tiktok.com/@vnpt.ai | 10:21 | curl | 200, 1,4 KB (khung JS rỗng) | Cao (nếu đọc được) | Không đọc được nội dung. |
| GH1 | GitHub `VNPT-AI-Official` (blog vnptai.github.io), `vnptai`, `vnptai-io`, `VNPT-AI-Ops`, `vnptldg-ai` | 10:16 | `gh api` | 200 | Cao/Trung bình | Không có repo hackathon. `VNPT-AI-Official` chỉ chứa repo nghiên cứu (repo mới nhất cập nhật 08/12). `vnptai-io` chỉ có ví dụ SmartVoice STT (12/2025). |
| HF1 | Hugging Face org `VNPT-AI`; tìm `vnpt`, `vnptai`, `sovereign-intelligence` | 10:16 | API công khai | 200 | Cao/Thấp | Org `VNPT-AI` chỉ có dataset ThyroidXL. Không có model hay dataset của hackathon 2026. |

## 2. Docker Hub và kho gói

| ID | URL | Lúc kiểm tra | Kết quả | Tin cậy | Nội dung đã xác minh |
|---|---|---|---|---|---|
| DH1 | https://hub.docker.com/u/vnptaihackathon | 10:24–10:30 | 5 repo công khai | **Trung bình**: tên khớp [S1] nhưng BTC chưa trỏ tới | Tài khoản `User`, full name "VNPT AI Hackathon", tạo 2026-12-18 08:09 UTC. Có 5 image `track2-{env-base, biz-app, gui-desktop, gui-service, verifier-base}`, tag duy nhất `public-100`, linux/amd64, đẩy lên ngày 18/12. Chỉ đọc metadata. Xem `RELEASE_STATUS.md` §2 và `technical/dockerhub_vnptaihackathon_metadata_2026-12-22.json`. |
| DH2 | Docker Hub: thử `vnptai`, `vnpt`, `vnpt-ai`, `vnpthackathon`, `vnptai-hackathon`, `vnpt-ai-hackathon`, `vnptaihackathon2026`, `vnptaibtc`, `sovereignintelligence`, `vnptaiofficial`, `vnptai2026` | 10:24–10:27 | Đều 0 repo | — | Không có namespace nào khác. |
| PY1 | PyPI: `btc-cli`, `vnpt-btc`, `vnptai`, `vnpt-ai`, `vnpt-hackathon`, `btc` | 10:24 | 404, riêng `btc` là 200 | — | Gói `btc` là công cụ bitcoin của bên thứ ba, không liên quan. Không có gói `btc` của BTC. |

## 3. Thông báo của đơn vị đối tác

| ID | URL | Lúc kiểm tra | Tin cậy | Nội dung đã xác minh |
|---|---|---|---|---|
| A1 | https://fit.ptithcm.edu.vn/2026/12/vnpt-ai-hackathon-2026-sovereign-intelligence-now-khoi-dong-san-choi-cong-nghe-ai-quy-mo-lon-tai-tai-ptit-hcm.html | 10:17 | Trung bình–cao (Khoa CNTT2, PTIT TP.HCM) | Đăng 15/12/2026. Buổi "Phát động VNPT AI Hackathon 2026 – Sovereign Intelligence, NOW" diễn ra 08:30–10:30 ngày 17/12/2026 tại Hội trường A, 97 Man Thiện. Hạn 16:00 ngày 16/12 là hạn **đăng ký dự buổi phát động**. Mô tả The Builder: "Xây dựng và tối ưu các hệ thống AI Agent có khả năng tự chủ thực hiện những nhiệm vụ phức tạp thông qua nhiều bước xử lý". Không có thông tin kỹ thuật. |

## 4. Tìm kiếm web (tóm tắt của công cụ tìm kiếm, tin cậy thấp)

Truy vấn đã chạy, gồm 10 truy vấn tiếng Việt và tiếng Anh:

- "VNPT AI Hackathon 2026 Track 2 The Builder khai mạc đề thi"
- "\"Sovereign Intelligence, NOW\" VNPT AI hackathon"
- "VNPT AI Hackathon 2026 khai mạc 22/12"
- "VNPT AI hackathon 2026 harness agent \"btc\" public test 100 nhiệm vụ"
- "github vnpt ai hackathon 2026 track 2 builder harness"
- "facebook.com/vnptai Sovereign Intelligence hackathon"
- "\"VNPT AI Hackathon 2026\""
- "\"Sovereign Intelligence\" VNPT hackathon Track 2 \"The Builder\" 2026 agent harness Docker"
- "VNPT AI hackathon \"Sovereign Intelligence\" khai mạc thí sinh nhận đề Track 2 tháng 12 2026"
- "linkedin VNPT AI \"Sovereign Intelligence, NOW\" hackathon"

Kết quả:

- Không có bài nào ngày 21–22/12 về khai mạc hay phát đề. Nguồn 2026 duy nhất liên quan trực tiếp là [A1].
- Dễ nhầm với các cuộc thi khác: "VNPT Hackathon 2026" là cuộc thi nội bộ của VNPT-IT, đã kết thúc. Ngoài ra còn Vietnamese Student HackAIthon 2026 (VNPT AI bảo trợ chuyên môn), VAIC 2026 và Vietnam AI Open Hackathon. Không dùng các nguồn này cho Track 2.
- Một bản tóm tắt tìm kiếm ghi sai "hạn đăng ký 16/12/2026" cho cả cuộc thi. Đây thực ra là hạn dự buổi phát động [A1].

## 5. Repo cộng đồng (chỉ để đánh giá tình trạng phát hành, không dùng mã)

| Repo | Tạo lúc | Nhận xét |
|---|---|---|
| `LocMixi2-5/VeriExec---VNPTAI` | 2026-12-21 | Harness của một đội khác, viết trước khi có tài nguyên. `.env.example` ghi sẽ "populate exact values from ... portal on 22/12/2026". Đây chỉ là kỳ vọng của đội đó, không phải bằng chứng. Không chứa tài nguyên của BTC. |
| `Platypus27-coder/vnpt-ai-challenge`, `ItzMeVHuangg/VNPT--AI-Hackathon` | 20–21/12/2026 | Repo rỗng. |
| `caubenq9999/VNPT_AI` | 20/12/2026 | Bài Track 1 (Đề 06), không liên quan. |

Không repo cộng đồng nào chứa `btc`, Public Test hay Instruction. Không tải hay sao chép gì từ các repo này.
