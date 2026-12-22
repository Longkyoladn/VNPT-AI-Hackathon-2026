# COMPETITION — Thể lệ Track 2 đã xác minh

> Nhãn: **CONFIRMED** (nguồn chính thức xác nhận) · **INFERRED** (suy luận) · **UNKNOWN** (chưa công bố hoặc chưa xác minh) · **CONFLICT** (nguồn mâu thuẫn).
>
> Nguồn chính [S1]: https://vnptai.io/sovereign-intelligence-now. Tải HTML trực tiếp và đọc văn bản trích xuất, truy cập 2026-12-20 (UTC+7).
> Portal [S2]: https://hackathon.vnptai.io/. Chỉ có form đăng nhập, không có nội dung công khai (truy cập 2026-12-20).
>
> Trích dẫn nguyên văn đặt trong ngoặc kép. Mọi mục CONFIRMED không ghi nguồn đều lấy từ [S1].
> Cần đọc lại [S1] vào ngày khai mạc 22/12/2026 vì nội dung có thể được cập nhật.

## 1. Thông tin chung — CONFIRMED

| Mục | Nội dung |
|---|---|
| Tên | VNPT AI Hackathon – "Sovereign Intelligence, NOW!" |
| Đơn vị tổ chức | Công ty Công nghệ thông tin VNPT (VNPT AI); ĐKKD 0108212803-002 |
| Hai track | Track 1 – The Dreamer (MVP từ ý tưởng); Track 2 – The Builder (harness cho AI Agent) |
| Đăng ký | Form ngay trên [S1], gửi tới `https://vnptai.io/sovereign-intelligence-now/register`. Đăng nhập tại [S2]. |
| Liên hệ | vnptai@vnpt.vn · 088 956 1166 · Tòa nhà VNPT, 57A Huỳnh Thúc Kháng, phường Láng, Hà Nội |
| Mạng xã hội | facebook.com/vnptai · tiktok.com/@vnpt.ai · linkedin.com/company/vnpt-ai |

[S1] không có link Discord hay Zalo, FAQ, PDF thể lệ, repository hoặc tài liệu API. UNKNOWN: các tài liệu này có thể được công bố ngày 22/12.

## 2. Đối tượng và đội thi — CONFIRMED

- Cá nhân hoặc tổ chức đều đăng ký được. Đội phải có ít nhất một thành viên "đang sinh sống, học tập hoặc làm việc tại Việt Nam". Mọi thành viên đủ 18 tuổi, không phân biệt quốc tịch.
- Đội tối đa 5 người, có một trưởng nhóm là đầu mối liên hệ chính thức.
- "Các đội không được thay đổi thành viên sau khi BTC xác nhận đăng ký." Form đăng ký còn yêu cầu cam kết không thay đổi thông tin đội, danh sách thành viên và hạng mục dự thi sau khi đăng ký thành công.

## 3. Mốc thời gian Track 2

| Ngày | Sự kiện (nguyên văn timeline) | Nhãn |
|---|---|---|
| 22/12/2026 | "Khai mạc/ Mở cổng nộp bài" | CONFIRMED |
| 30/12/2026 | "Đóng cổng đăng ký/ nộp bài" | CONFIRMED |
| 31/12/2026 | "Nhận Docker". Mục vòng 2 ghi: "Nhận Docker từ 00:00 tới hết 23:59 ngày 31/12/2026." | CONFIRMED |
| 01/01/2027 | "Chạy Private Test" | CONFIRMED |
| 04/01/2027 | "Công bố". BTC công bố kết quả Private Test và chọn Top 03. | CONFIRMED |
| 07/01/2027 | "Chung kết" | **CONFLICT**: tiêu đề mục chung kết Track 2 ghi "Đêm Chung Kết (30/12/2026)". |

Suy luận và điểm chưa rõ:

- INFERRED: vòng 1 kéo dài từ 22/12 đến 30/12/2026. Trang không ghi giờ kết thúc. Hạn nộp tài liệu là "trong vòng 24h kể từ khi kết thúc vòng 1", nên rơi vào khoảng ngày 31/12.
- INFERRED: thời gian phát triển thực tế khoảng 8–9 ngày kể từ lúc nhận tài nguyên.
- UNKNOWN: "thời hạn chốt bài (đóng băng phiên bản)" của vòng 2 là ngày 30/12 (đóng cổng) hay 23:59 ngày 31/12 (cửa sổ nhận Docker). Múi giờ không được ghi; tạm giả định UTC+7.

## 4. Đề bài Track 2 — CONFIRMED

- "Track 2 tập trung đánh giá năng lực xây dựng hệ thống AI Agent có khả năng tự chủ thực hiện các nhiệm vụ thực tế trên môi trường máy tính."
- Đội xây dựng "hệ thống điều phối AI Agent (Harness), sử dụng mô hình AI của VNPT AI kết hợp với các công cụ được cung cấp để phân tích yêu cầu, lập kế hoạch, thực hiện các thao tác và hoàn thành nhiệm vụ nhiều bước một cách tự động."
- Nhiệm vụ: "Mỗi nhiệm vụ được mô tả bằng tiếng Việt và thực hiện trong một môi trường Docker container riêng biệt." Môi trường "có thể bao gồm ứng dụng web, tệp dữ liệu, hình ảnh, tài liệu PDF hoặc giao diện đồ họa."
- Cơ chế thực thi: harness tự động thực hiện các thao tác "như chạy lệnh shell, đọc và xử lý tệp, phân tích hình ảnh, tương tác với ứng dụng web hoặc thao tác trên giao diện đồ họa."
- Kết quả: "Harness phải tạo ra và lưu kết quả trực tiếp trong môi trường thực thi".
- Cơ chế chấm: grader đánh giá "kết quả thực tế được tạo ra trong môi trường thực thi, chẳng hạn như tệp đầu ra tại thư mục /app/output hoặc dữ liệu đã được cập nhật trên ứng dụng web. Nội dung phản hồi hoặc thông báo hoàn thành nhiệm vụ do Harness tạo ra không được sử dụng làm căn cứ chấm điểm."

## 5. Quy định công nghệ và phạm vi — CONFIRMED

| Chủ đề | Nguyên văn |
|---|---|
| Mô hình | "mọi yêu cầu gọi mô hình phải đi qua gateway của BTC bằng API key của đội. Đội được lựa chọn và kết hợp các mô hình trong danh sách 3 mô hình VNPT AI do BTC cung cấp; không được sử dụng mô hình khác." |
| Thời gian | "mỗi lượt chạy một nhiệm vụ có tối đa 10 phút. Hết thời gian, bộ chấm đánh giá kết quả tại thời điểm dừng." |
| Mạng | "Container nhiệm vụ chỉ được kết nối đến các dịch vụ phục vụ nhiệm vụ và kho gói phần mềm được cho phép (pip, apt)." |
| Nộp bài | "vòng 1 được nộp kết quả tối đa 5 lần mỗi ngày. Vòng 2 được nộp gói harness dạng ZIP tối đa 3 lần trước thời hạn chốt bài (đóng băng phiên bản), với đầy đủ Docker image, mã nguồn và tài liệu theo hướng dẫn. BTC sử dụng bài nộp cuối cùng." |
| Xếp hạng | "thứ hạng chung cuộc và kết quả xét giải được chốt theo tổng điểm vòng 2. Nếu bằng điểm, đội nộp phiên bản cuối cùng sớm hơn được xếp trên." Phần thuyết trình và trình diễn ở chung kết "không tính điểm, không làm thay đổi thứ hạng." |

UNKNOWN: tên ba mô hình, địa chỉ gateway, giao thức API, quota.

## 6. Vòng 1 — "Test the limit" — CONFIRMED

- Tài nguyên: "bộ công cụ dòng lệnh (btc), bộ 100 nhiệm vụ công khai (Public Test Set) và các nhiệm vụ mẫu đi kèm bộ chấm điểm".
- Đội phát triển trên máy của mình, "không giới hạn số lần chạy thử".
- Nộp bài: "Mỗi đội được nộp tối đa 05 lần/ngày. Mỗi bài nộp phải là kết quả của một đợt thực thi đầy đủ 100 nhiệm vụ thuộc Public Test Set, trong đó mỗi nhiệm vụ chỉ được thực thi 01 lượt trong cùng đợt chạy."
- Quy trình: dùng `btc` để chạy harness trên 100 nhiệm vụ, dùng `btc` đóng gói kết quả thành một tệp ZIP theo cấu trúc BTC quy định, rồi tải ZIP lên Portal. ZIP chứa kết quả của 100 nhiệm vụ và "Báo cáo kỹ thuật (tối đa 5 trang) theo Instruction nhằm phục vụ việc kiểm tra khả năng tái lập kết quả từ Docker image và mã nguồn đã nộp."
- Kết quả hiển thị trên leaderboard. "Trong vòng 24h kể từ khi kết thúc vòng 1, các đội thi phải gửi đầy đủ tài liệu được BTC yêu cầu trong mục "Yêu cầu đầu ra". Các đội thi không gửi lại theo thời hạn sẽ tự động bị loại khỏi cuộc thi."
- Điểm: độ chính xác chiếm 100%, đo trên 100 nhiệm vụ công khai. "Điểm vòng 1 chỉ dùng để tham khảo, không tính vào kết quả xét giải."

INFERRED: nhiệm vụ mẫu có kèm grader để chạy cục bộ. 100 nhiệm vụ public có thể không kèm grader, khi đó điểm chỉ xem được trên leaderboard. Cần BTC xác nhận (Q-C5).
UNKNOWN: nội dung "Instruction" cho báo cáo; vòng 1 có phải nộp Docker image hay không.

## 7. Vòng 2 — "Beyond the limit" — CONFIRMED

Mục đích: "Đánh giá chính thức và xếp hạng chung cuộc trên bộ nhiệm vụ Private (gồm biến thể mới của các dạng nhiệm vụ public và các dạng nhiệm vụ hoàn toàn mới)."

| Tiêu chí | Trọng số | Định nghĩa nguyên văn |
|---|---|---|
| Độ chính xác | 70% | "mức độ hoàn thành đúng yêu cầu trên bộ đề ẩn." |
| Độ ổn định | 20% | "khả năng hoàn thành đúng cùng một nhiệm vụ qua cả 3 lượt chạy." |
| Hiệu quả sử dụng token | 10% | "mức tiết kiệm token cho mỗi nhiệm vụ hoàn thành. Token là đơn vị đo độ dài nội dung đầu vào và đầu ra của mô hình." |

UNKNOWN: công thức cụ thể của từng tiêu chí (chấm nhị phân hay có điểm thành phần; lấy trung bình 3 lượt hay một lượt; token so tương đối giữa các đội hay theo ngưỡng tuyệt đối); số lượng nhiệm vụ Private; tỷ lệ dạng nhiệm vụ mới.

## 8. Chung kết — CONFIRMED

- Công bố leaderboard final. Top 03 trình bày tổng quan giải pháp (logic xử lý), "showcase phương pháp dưới dạng tác vụ Computer Use" và hướng phát triển.
- Nội dung trình bày gồm kiến trúc harness, khả năng áp dụng cho nhiều nhiệm vụ và bài học rút ra. Không tính điểm.
- Công bố 03 suất thực tập tại VNPT, kèm cơ hội trở thành nhân sự chính thức.

## 9. Điều kiện loại trực tiếp — CONFIRMED

Track 2, nguyên văn: "sử dụng mô hình ngoài danh sách; truy cập mạng ngoài phạm vi cho phép; thay đổi giới hạn hoặc cấu hình chuẩn; đọc hay can thiệp bộ chấm; cài sẵn lời giải cho từng nhiệm vụ."

Ngoài ra:

- Không gửi đủ tài liệu trong 24h sau khi vòng 1 kết thúc thì tự động bị loại.
- Dùng công cụ gian lận ("gian lận kết quả test, gian lận mô hình, can thiệp hệ thống chấm điểm...") thì bị hủy tư cách tham gia và thu hồi giải thưởng.
- Mọi tranh chấp, khiếu nại do BTC quyết định cuối cùng.

## 10. Sở hữu trí tuệ, mã nguồn mở, ứng xử — CONFIRMED

- "Không được sao chép, sử dụng trái phép mã nguồn, tài nguyên, thư viện, mô hình hoặc ý tưởng từ bên thứ ba mà chưa có sự cho phép bằng văn bản."
- "Nếu có sử dụng phần mềm mã nguồn mở (open-source), thí sinh phải ghi rõ giấy phép sử dụng (license) và tuân thủ đúng điều khoản đi kèm."
- Đội giữ toàn quyền sở hữu trí tuệ. BTC và VNPT AI không sở hữu mã nguồn, nhưng được giới thiệu, truyền thông về sản phẩm và ưu tiên ký hợp tác (theo thỏa thuận riêng).
- Tuân thủ pháp luật Việt Nam. Dữ liệu người dùng thực phải được ẩn danh theo Nghị định 13/2023/NĐ-CP.
- UNKNOWN: trang không có điều khoản bảo mật tài liệu cuộc thi, cũng không có điều khoản về việc dùng hoặc khai báo công cụ AI hỗ trợ lập trình.
- Lưu ý khi đọc trang: cụm "công nghệ AI khác từ Big Tech, cộng đồng mã nguồn mở hoặc bên thứ ba" (tiêu chí 4, vòng 1) và cụm "công nghệ bổ trợ được BTC cho phép (nếu có)" (tiêu chí 1.1, vòng 2) đều thuộc bộ tiêu chí **Track 1**. Track 2 chịu ràng buộc "3 mô hình VNPT AI ... không được sử dụng mô hình khác".

## 11. Giải thưởng Track 2 — CONFIRMED

| Giải | Tiền mặt | Voucher VNPT AI | Voucher VNPT Cloud |
|---|---|---|---|
| Nhất | 150.000.000 VNĐ | 150.000.000 VNĐ | 60.000.000 VNĐ |
| Nhì | 100.000.000 VNĐ | 100.000.000 VNĐ | 40.000.000 VNĐ |
| Ba | 50.000.000 VNĐ | 50.000.000 VNĐ | 30.000.000 VNĐ |

Hai track có cơ cấu giải giống nhau. Track 2 có thêm 03 suất thực tập tại VNPT.

## 12. Chưa có trên nguồn chính thức — UNKNOWN

- Tên và năng lực ba mô hình; địa chỉ gateway; giao thức; quota và rate limit.
- Tool schema, tức "các công cụ được cung cấp".
- CLI `btc`; cách harness kết nối với task container; Docker base image; tài nguyên CPU/RAM khi chấm.
- Bộ nhiệm vụ mẫu và Public Test; Instruction cho báo cáo.
- Giờ cụ thể của các hạn chót; thời điểm chốt bài vòng 2.
- Công thức chấm chi tiết.

Các câu hỏi tương ứng nằm trong `OPEN_QUESTIONS.md`.

## 13. Suy luận có căn cứ — INFERRED

| # | Nhận định | Căn cứ | Độ tin cậy |
|---|---|---|---|
| I1 | Harness được nộp dưới dạng một Docker image riêng; BTC chạy image này với từng task container | "gói harness dạng ZIP ... với đầy đủ Docker image" | Trung bình–cao |
| I2 | Định dạng nhiệm vụ có thể gần Terminal-Bench/Harbor: đề bài + Docker environment + script kiểm tra, thư mục làm việc `/app` | Thuật ngữ "harness", grader chấm trạng thái, `/app/output` trùng quy ước Terminal-Bench | Thấp–trung bình |
| I3 | Private Test chạy bằng API key của đội, nên quota của đội phải đủ cho 3 lượt × N nhiệm vụ | "mọi yêu cầu gọi mô hình phải đi qua gateway của BTC bằng API key của đội" | Trung bình |
| I4 | Đầu ra dở dang lúc hết giờ vẫn được chấm, nên cần ghi kết quả sớm và ghi nguyên tử | "Hết thời gian, bộ chấm đánh giá kết quả tại thời điểm dừng." | Cao |
| I5 | Lời agent báo đã xong không có giá trị; chỉ trạng thái môi trường được tính | Nguyên văn ở §4 | Cao |
| I6 | Hiệu quả token chỉ tính trên các nhiệm vụ hoàn thành | "cho mỗi nhiệm vụ hoàn thành" | Trung bình |
| I7 | "Danh mục tài nguyên cung cấp" (eKYC, SmartVoice, SmartBot, SmartReader, vnSocial, SmartVision, SmartUX, robot giả lập, metadata camera) thuộc Track 1 | Mục này nằm trong nhóm tab tiêu chí của Track 1 | Trung bình–cao |
| I8 | Portal được dùng lại từ mùa 2025 | Tiêu đề trang [S2] là "VNPT AI - Hackathon Age of AInicorns" | Cao |

## 14. Mùa 2025 ("Age of AInicorns") — bối cảnh

Nguồn [S3]: https://vnptai.io/age-of-ainicorns, truy cập 2026-12-20. Các ý dưới đây CONFIRMED cho mùa 2025:

- Track 2 năm 2025 là bài toán khác: tối ưu pipeline LLM trả lời **trắc nghiệm** tiếng Việt về văn hóa, lịch sử, địa lý, chính trị. Các nhóm câu: bắt buộc không trả lời, bắt buộc trả lời đúng, đọc hiểu văn bản dài, toán và tư duy logic, đa lĩnh vực.
- Model và quota: `vnptai_hackathon_small` 1000 request/ngày, `vnptai_hackathon_large` 500 request/ngày, `vnptai_hackathon_embedding` 500 request/phút.
- Dev 100 câu, Public 400 câu, Private 2000 câu. Nộp tối đa 5 lần/ngày. Image trên Docker Hub; entry-point đọc `/data`, ghi `/output/pred.csv`. Hạn nộp tài liệu là 72h.
- Vòng 2 chấm độ chính xác, thời gian inference (TTFT, req/s) và tư duy tối ưu, sáng tạo. Chung kết ngày 29/12/2025.
- Cấm gọi external API (ChatGPT, Gemini, dịch vụ search) trong lúc inference.
- Kết quả: Nhất VNBrain2, Nhì The Flash, Ba Oversitting. Thông tin này lấy từ bài báo Đại biểu Nhân dân qua kết quả tìm kiếm, chưa mở bài gốc.

Bài học áp dụng cho 2026 (INFERRED):

- Quota từng được tính theo **số request mỗi ngày** và rất chặt (500 request/ngày cho model large). Nếu 2026 tương tự, một lượt chạy 100 nhiệm vụ agent, với khoảng 10–25 lời gọi mỗi nhiệm vụ, có thể vượt quota một ngày. Điều này ảnh hưởng trực tiếp tới chiến lược phát triển.
- Năm 2025 có hai model sinh văn bản (small, large) và một model embedding. Nếu 2026 lặp lại cấu trúc này, có thể **không có model vision**, dù đề bài nhắc tới "phân tích hình ảnh".
- README công khai của các đội 2025 cho thấy mỗi model có ba thông tin xác thực riêng (Authorization Bearer, token-id, token-key). Gateway có thể không tương thích chuẩn OpenAI, nên model adapter cần được tách riêng.
