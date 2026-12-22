# official/ — Ảnh chụp nguồn chính thức

| File | Nguồn | Lúc chụp (UTC+7) | SHA256 của file text |
|---|---|---|---|
| `S1_sovereign-intelligence-now_2026-12-22.txt` | https://vnptai.io/sovereign-intelligence-now | 2026-12-22 10:14 | `b239acee603c7789fb567bb6f761674679ad06249a4491fc1376d2cc410b085e` |
| `S2_portal_login_2026-12-22.txt` | https://hackathon.vnptai.io/login | 2026-12-22 10:14 | `8c3197fc265d252fc12218fc33f2545d0d962d717baeddc6c5ba2f898f35013a` |

- Đây là văn bản trích từ HTML: bỏ `script`, `style`, `svg`; mỗi thẻ khối thành một dòng; gộp khoảng trắng. Trang công khai, nhưng chưa commit vì giai đoạn này không push lên `main`.
- HTML gốc, header (đã bỏ cookie) và JS của portal ở `contest/snapshots/2026-12-22/`, kèm `SHA256SUMS.txt`. HTML gốc của [S1] có SHA256 `7904b6480a06cee8c3a502a5a814dd056e301adf2443fdead56ebc8faf0b7a4d`. Lưu ý: HTML chứa token CSRF theo phiên, nên hash HTML thay đổi mỗi lần tải. **Hãy so hash của file text, không so hash HTML.**
- So với ngày 20/12: phần Track 2 của [S1] không đổi (`../RELEASE_STATUS.md` §4).
- Chưa có Instruction, đề thi hay tài liệu kỹ thuật chính thức nào để lưu.
