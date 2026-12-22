# technical/ — Tài liệu và dữ liệu kỹ thuật

Cập nhật: 2026-12-22 10:30 (UTC+7). Chưa có tài liệu kỹ thuật chính thức nào: API, model, `btc` hay định dạng nhiệm vụ.

## 1. Image Docker `vnptaihackathon/track2-*` — INFERRED, chưa xác minh

Metadata đầy đủ ở `dockerhub_vnptaihackathon_metadata_2026-12-22.json`. Đánh giá và quy tắc sử dụng ở `../RELEASE_STATUS.md` §2.

Suy luận sơ bộ từ tên và kích thước. Độ tin cậy thấp–trung bình, cần Instruction xác nhận.

| Image | Kích thước nén | Vai trò có thể |
|---|---|---|
| `track2-env-base` | 547 MB | Image nền của container nhiệm vụ, nơi agent thao tác (có thể có `/app`) |
| `track2-biz-app` | 45 MB | Dịch vụ web nghiệp vụ, dùng cho nhóm nhiệm vụ "cập nhật dữ liệu trên ứng dụng web" |
| `track2-gui-desktop` | 537 MB | Môi trường desktop đồ hoạ, dùng cho nhóm nhiệm vụ GUI |
| `track2-gui-service` | 61 MB | Dịch vụ phụ trợ cho nhóm GUI |
| `track2-verifier-base` | 220 MB | Image nền của bộ chấm. **Không đọc nội dung** (thể lệ cấm đọc hay can thiệp bộ chấm) |

Hệ quả nếu suy luận đúng:

- Có nhiệm vụ GUI thật. Điểm yếu HANDOFF §5 mục 9 (GUI hoặc X server trên WSL2/Docker Desktop) trở thành rủi ro thực tế.
- Mọi image chỉ có bản linux/amd64. Máy hiện tại là x86-64 nên chạy được, nhưng cần bật Docker Desktop.
- Tổng dung lượng nén khoảng 1,4 GB, sau giải nén còn lớn hơn. Đĩa C: còn khoảng 140 GB nên đủ. RAM trống thấp là rủi ro khi chạy nhiều container cùng lúc.
- Tag `public-100` gợi ý có thể có tag riêng cho Private sau này. Không tìm cách truy cập tag hay image Private.

## 2. Mã client công khai của portal — INFERRED

Nguồn: các chunk JS mà trang `/login` của [S2] tải công khai (bản lưu ở `contest/snapshots/2026-12-22/portal_js/`). Chỉ đọc tĩnh. **Không gọi API nào.**

- API base: `https://api.idg.vnpt.vn`. Xác thực bằng `Authorization: Bearer <token>`. Lỗi 401 thì xoá cookie `access_token` và đăng xuất.
- Các endpoint hackathon xuất hiện trong mã:

  | Endpoint | Phương thức | Vai trò có thể |
  |---|---|---|
  | `/hackathon-leaderboard/v1/upload` | POST, FormData | Tải ZIP kết quả vòng 1 |
  | `/hackathon-leaderboard/v1/docker-submit` | GET, POST JSON | Xem và gửi Docker submission vòng 2 |
  | `/hackathon-leaderboard/v1/service-key` | GET | Lấy API key hoặc service key của đội |
  | `/hackathon-leaderboard/v1/leaderboard` | GET | Xem leaderboard |
  | `/hackathon-leaderboard/v1/history` | GET | Xem lịch sử nộp bài |
  | `/hackathon-leaderboard/v1/delete/{id}` | DELETE | Xoá bài nộp |

- Ngoài ra có `https://vnptai.io/api/exam` (GET theo `username`, POST với `video`, `commit`, `documents[]`, `link_old`). Có thể là luồng nộp proposal của Track 1.
- Có `/auth/oauth/token` và `/bill-service/project/v1/search`. Đây có thể là hạ tầng xác thực và dự án chung của VNPT (IDG), không riêng hackathon.
- Giới hạn của suy luận: mã có thể dùng lại từ mùa 2025, nên chức năng có trong mã chưa chắc đã bật cho Track 2 năm 2026.
- Ý nghĩa: API key có khả năng được cấp ngay trên portal (`service-key`), chứ không qua email. Gateway có thể nằm dưới `api.idg.vnpt.vn`. Điều này khớp với ghi nhận mùa 2025 (`docs/COMPETITION.md` §14).
