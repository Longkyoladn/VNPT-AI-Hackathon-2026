# HANDOFF — Bàn giao Phase 0

> Cập nhật: 2026-12-20, sau phản biện độc lập của chủ repo. Viết cho người hoặc trợ lý kỹ thuật tiếp quản mà không cần đọc toàn bộ dự án.
> Trạng thái: Phase 0 đã hoàn tất, đã được phản biện, commit và push lên repo private. Chưa có mã harness. **Đang chờ tài nguyên chính thức của BTC** (dự kiến 22/12/2026).
> Không cần bảo vệ các đề xuất dưới đây. Nếu phản biện có căn cứ tốt hơn, cập nhật hướng đi và ghi lại trong `work.log`.

## 1. Thông tin đã xác minh

Chi tiết và trích dẫn nguyên văn ở `COMPETITION.md`.

- Track 2 yêu cầu xây harness điều phối AI Agent, dùng mô hình VNPT AI cùng các công cụ được cung cấp. Nhiệm vụ viết bằng tiếng Việt, mỗi nhiệm vụ chạy trong một Docker container. Môi trường có thể gồm web app, file dữ liệu, ảnh, PDF, GUI.
- Grader chấm trạng thái thật của môi trường (ví dụ `/app/output`, dữ liệu trên web app). Lời agent nói không được chấm.
- Chỉ được dùng 3 model VNPT AI, qua gateway của BTC, bằng key của đội. Mỗi lượt chạy một nhiệm vụ tối đa 10 phút; hết giờ thì chấm trạng thái tại thời điểm dừng. Mạng chỉ được tới dịch vụ của nhiệm vụ và kho pip/apt.
- Vòng 1: có `btc`, 100 nhiệm vụ public và các nhiệm vụ mẫu kèm grader. Nộp tối đa 5 lần/ngày, mỗi lần là một lượt đủ 100 nhiệm vụ. Bài nộp là ZIP kèm báo cáo tối đa 5 trang. Điểm vòng 1 chỉ để tham khảo. Phải gửi đủ tài liệu trong 24h sau khi vòng 1 kết thúc, trễ là bị loại.
- Vòng 2: chấm trên bộ Private (biến thể của dạng cũ và dạng mới). Trọng số: 70% độ chính xác, 20% độ ổn định (đúng cả 3 lượt), 10% hiệu quả token (tiết kiệm token trên mỗi nhiệm vụ hoàn thành). Nộp ZIP harness tối đa 3 lần, gồm Docker image, mã nguồn và tài liệu; BTC dùng bản cuối. Nếu bằng điểm, đội nộp bản cuối sớm hơn được xếp trên.
- Các hành vi bị loại: dùng model ngoài danh sách, truy cập mạng ngoài phạm vi, thay đổi giới hạn hoặc cấu hình chuẩn, đọc hay can thiệp grader, cài sẵn lời giải cho từng nhiệm vụ.
- Timeline: 22/12 khai mạc; 30/12 đóng cổng; 31/12 nhận Docker (00:00–23:59); 01/01 chạy Private; 04/01 công bố; chung kết 07/01/2027. Ngày chung kết bị CONFLICT với "30/12/2026" ở tiêu đề mục chung kết.
- Mùa 2025 là một bài toán khác (trắc nghiệm). Quota khi đó là 500 request/ngày cho model large.

## 2. Quyết định kỹ thuật đề xuất và lý do

| # | Đề xuất | Lý do chính |
|---|---|---|
| D1 | Ứng viên chính: single-loop hybrid agent, tức một vòng lặp ReAct tuyến tính, kèm probe xác định, checklist đầu ra, verifier xác định và budget manager. Chưa chốt; các phương án khác chưa bị loại (§2a) | `ARCHITECTURE.md` §3, §6.2; [B1, B6, P14, P7] |
| D2 | Hành động dạng shell hoặc Python (code action) là công cụ chính | [P3, G3]: ít bước hơn, tính toán chính xác |
| D3 | Verification dựa trên thực thi và kiểm tra xác định; LLM-judge chỉ là tín hiệu phụ | [P7, P8, B1] |
| D4 | Quản lý context: prefix ổn định, mask observation cũ, cắt phần giữa của output dài, todo ở cuối context | [P12, B3, B5, P11] |
| D5 | Ngân sách thời gian có mốc wrap-up mềm và mốc dừng cứng; ghi đầu ra sớm và nguyên tử. Mốc 540 s chỉ là giá trị khởi điểm | Thể lệ 10 phút và chấm lúc dừng; [B1]; `ARCHITECTURE.md` §3.5 |
| D6 | Bắt đầu với một model chính; routing là phương án giữ lại, thử khi benchmark ủng hộ | Tiêu chí đếm token chứ không đếm giá; giữ độ ổn định |
| D7 | Bảo mật công cụ: ưu tiên giới hạn công cụ và phạm vi truy cập theo quy định BTC; cấm quét filesystem; không gọi mạng ngoài; không tải gì lúc chạy; audit trace. Denylist chỉ là lớp phụ | Tránh các điều kiện loại trực tiếp; `ARCHITECTURE.md` §3.6 |
| D8 | Tự viết harness mỏng; không dùng framework lớn làm lõi | Kiểm soát token, mạng, kích thước image, license |
| D9 | Mọi phần phụ thuộc BTC nằm sau interface: `ModelAdapter`, `Executor`, `TaskIO` | Thông tin chưa công bố |
| D10 | Quy trình cải tiến: trace → phân loại lỗi → đổi một yếu tố → smoke → so cặp trên dev subset → holdout khi cần → full regression chỉ khi cần và đủ quota | [B1]; regression blindness [P14]; `EVALUATION.md` §3, §4.1 |
| D11 | Benchmark model theo tầng, ngân sách tăng dần theo quota và năng lực thực tế; không mặc định số lời gọi cố định cho mỗi model | Quota chưa biết (Q-A3); `EVALUATION.md` §6 |

## 2a. Quyết định của chủ repo sau phản biện độc lập (2026-12-20)

Các quyết định này đã chốt. Chúng ghi đè mọi nội dung cũ mâu thuẫn trong tài liệu.

| # | Quyết định | Đã phản ánh ở |
|---|---|---|
| R1 | Trợ lý được chủ động commit và push lên repo private sau mỗi milestone, sau khi kiểm tra thay đổi và bảo mật. Dùng Git identity hiện tại của chủ repo. Không thêm attribution của trợ lý AI. Không force-push, không xoá nhánh, không viết lại lịch sử. | `PROJECT.md` §3, §3a |
| R2 | Single-loop hybrid agent là ứng viên chính. Chưa loại tuyệt đối multi-agent, workflow xác định hay model routing khi chưa có benchmark. | `ARCHITECTURE.md` §2.3, §4, §6.2; `RESEARCH.md` §2.6 |
| R3 | Không mặc định 60 lời gọi mỗi model. Benchmark tăng dần theo quota và năng lực model thực tế. | `EVALUATION.md` §6 (D11) |
| R4 | Ngân sách 540 giây chỉ là giá trị khởi điểm, không phải cấu hình đã chốt. | `ARCHITECTURE.md` §3.5; `STRATEGY.md` §7 (D5) |
| R5 | Denylist không phải biện pháp bảo mật đầy đủ. Ưu tiên giới hạn công cụ và phạm vi truy cập theo quy định BTC. | `ARCHITECTURE.md` §3.6; `PROJECT.md` §4; `RESEARCH.md` §2.13 (D7) |
| R6 | Chỉ chạy full regression khi cần thiết và đủ quota. Dùng smoke test, dev subset và holdout phù hợp. | `EVALUATION.md` §4.1; `PROJECT.md` §7; `ROADMAP.md` (D10) |
| R7 | Ghi rõ giới hạn chuyển giao của kết quả nghiên cứu. Không lấy benchmark trên model frontier làm bằng chứng trực tiếp cho model VNPT. | `RESEARCH.md` §7 |
| R8 | Chưa cài Python mới, chưa chỉnh WSL, chưa cấp thêm RAM, chưa viết harness khi thiếu tài nguyên chính thức. | `PROJECT.md` §6, §8; `ROADMAP.md`; `EVALUATION.md` §8 |

## 3. Giả định chưa kiểm chứng

| # | Giả định | Nếu sai thì |
|---|---|---|
| A1 | Model VNPT đủ mạnh để chạy vòng lặp tool và code | Dồn nhiều việc hơn sang luồng xác định; chuyển sang workflow cố định theo pha |
| A2 | Gateway hỗ trợ tool calling native | Dùng giao thức văn bản |
| A3 | Có ít nhất một model nhận ảnh | Nhóm nhiệm vụ ảnh và GUI mất điểm; dùng accessibility tree; hỏi Q-E2 về OCR |
| A4 | Quota đủ cho vài lượt chạy full mỗi ngày | Phát triển trên subset; cắt bớt bước |
| A5 | Harness chạy được lệnh shell trong task container | Thay đổi phần `Executor` |
| A6 | 3 lượt Private độc lập; accuracy là trung bình; stability là tỷ lệ đúng cả 3 lượt | Chiến lược ưu tiên ổn định vẫn đúng, chỉ trọng số thay đổi |
| A7 | Token efficiency so tương đối giữa các đội và chỉ tính nhiệm vụ hoàn thành | Nếu là ngưỡng tuyệt đối, cần đặt mục tiêu token cụ thể |
| A8 | Định dạng nhiệm vụ gần Terminal-Bench/Harbor | Chỉ ảnh hưởng tốc độ dựng bộ eval |
| A9 | Các **nguyên tắc** harness engineering rút ra từ model frontier vẫn hữu ích với model VNPT. Các **con số** không được dùng làm bằng chứng (R7, `RESEARCH.md` §7) | Phải đo lại từng kỹ thuật; ưu tiên phương án ít phụ thuộc năng lực model |
| A10 | Playbook kỹ năng tổng quát không bị coi là "cài sẵn lời giải" | Bỏ playbook, chỉ giữ kiến thức trong công cụ |

## 4. Phương án đã loại hoặc chưa ưu tiên

Chi tiết và điều kiện xem lại ở `ARCHITECTURE.md` §6.

Loại hẳn:

- LLM cục bộ, fine-tune: bị cấm.
- Viết agent hoàn chỉnh trước khi có tài nguyên BTC: phải dựa trên đề tưởng tượng, rủi ro đi sai hướng.

Chưa ưu tiên, giữ lại chờ benchmark (R2):

- Multi-agent, sub-agent: token khoảng 15× trong bối cảnh research, nhiều kiểu thất bại, xung đột ngữ cảnh. Xem lại nếu có nhiệm vụ tài liệu dài hoặc nhiều tác vụ con độc lập.
- Workflow xác định theo pha: kém linh hoạt. Đây là phương án dự phòng chính nếu model yếu ở vòng lặp tool.
- Model routing: lợi ích chính chỉ là quota và độ trễ. Xem lại nếu model nhỏ đạt tương đương ở một vai.
- P-E-V đầy đủ với ba agent riêng: thêm lời gọi, lệch ngữ cảnh. Hiện giữ ý tưởng plan và verify nhưng chạy trong một luồng.
- Best-of-N rollouts: không rollback được trạng thái, token nhân lên, dễ vượt 10 phút.
- LangGraph, OpenHands, browser-use làm lõi: nặng, khó kiểm soát token và mạng. Hiện chỉ dùng làm tham khảo.
- RAG, vector DB: chưa thấy nhu cầu.

## 5. Điểm yếu cần phản biện độc lập

Chủ repo đã phản biện ngày 2026-12-20. Mỗi mục ghi kèm cách xử lý. Mục chưa xử lý xong vẫn mở cho các lần phản biện sau.

1. Phần lớn bằng chứng đến từ model frontier, tiếng Anh, tác vụ coding, và có thể không đúng với model VNPT. Có nên chuẩn bị song song một workflow cố định, ít tự chủ hơn, phòng khi model yếu?
   → Đã xử lý (R2, R7): ghi giới hạn chuyển giao ở `RESEARCH.md` §7; workflow theo pha là phương án dự phòng, dùng chung công cụ (`ARCHITECTURE.md` §2.3).
2. Mô hình điểm 70p+20p^3 giả định các lượt chạy độc lập. Nếu BTC chấm khác, việc ưu tiên độ ổn định có còn đúng không?
   → Còn mở, chờ Q-C1, Q-C2.
3. Có đang đánh giá thấp multi-agent không? Có loại nhiệm vụ nào (tài liệu rất dài, nhiều file) mà sub-agent với context sạch thực sự có lợi không?
   → Đã xử lý (R2): chưa loại; có điều kiện xem lại (`ARCHITECTURE.md` §6.2).
4. Tự viết harness hay dùng mini-swe-agent (MIT, khoảng 100 dòng lõi) làm nền: cách nào nhanh hơn? Đổi lại sẽ phụ thuộc vào litellm của nó.
   → Còn mở. Quyết định khi viết mã, sau khi có tài nguyên BTC.
5. Ngân sách thời gian 540 giây có quá bảo thủ, hay ngược lại là không đủ?
   → Đã xử lý (R4): chỉ là giá trị khởi điểm, hiệu chỉnh theo số liệu đo (`ARCHITECTURE.md` §3.5).
6. Denylist dựa trên quy ước của Terminal-Bench có thể hoàn toàn sai với môi trường của BTC.
   → Đã xử lý (R5): denylist chỉ là lớp phụ; ưu tiên giới hạn công cụ và phạm vi (`ARCHITECTURE.md` §3.6). Vẫn cần Q-E4.
7. Thứ tự ưu tiên công cụ file → web → GUI là phỏng đoán. Tỷ trọng thật chỉ biết khi có nhiệm vụ.
   → Còn mở, chờ bộ nhiệm vụ.
8. Giả định quota giống mùa 2025 có thể sai theo cả hai hướng.
   → Đã xử lý một phần (R3, R6): benchmark và regression theo tầng, tăng dần theo quota thật. Vẫn cần Q-A3.
9. Chưa có kế hoạch cho trường hợp `btc` chỉ chạy trên Linux và WSL2/Docker Desktop gặp vấn đề với GUI hoặc X server.
   → Còn mở.
10. Chưa biết có được dùng công cụ AI hỗ trợ lập trình không. Nếu không, quy trình làm việc phải thay đổi.
   → Còn mở, chờ Q-E3.

## 6. Tài liệu tham khảo quan trọng nhất

Danh sách đầy đủ ở `REFERENCES.md`.

- [S1] Trang thể lệ chính thức.
- [B1] LangChain: harness engineering trên Terminal-Bench 2.0.
- [P14] Agentic Harness Engineering: ablation từng thành phần, regression blindness.
- [P13] Terminal-Bench 2.0: định dạng task, phân loại lỗi.
- [B8] Harbor: định dạng task, dùng làm mẫu cho eval nội bộ.
- [P12] Observation masking so với summarization.
- [P2] SWE-agent (ACI) và [G3] mini-swe-agent.
- [P28] τ-bench: chỉ số pass^k.
- [B6] "Don't build multi-agents" và [B4] chi phí token của multi-agent.
- [P26] Các pattern chống prompt injection.
- [P18] OSWorld và [B7] OSWorld-Verified.

## 7. Việc làm ngay khi BTC công bố tài nguyên

Theo thứ tự. Chi tiết theo ngày ở `ROADMAP.md` mục D0.

1. Đọc lại [S1] và tìm các thay đổi. Lưu tài nguyên BTC vào `contest/` (không commit).
2. Đọc Instruction, tài liệu `btc` và tài liệu gateway. Trả lời những câu có thể trong `OPEN_QUESTIONS.md`, ghi CONFIRMED kèm nguồn.
3. Hỏi BTC các câu P0 còn mở, đặc biệt Q-A3 (quota), Q-B1 (harness chạy ở đâu), Q-D1 (hạn chốt), Q-E1, Q-E2, Q-E4 (ranh giới thể lệ).
4. Chạy `btc` với nhiệm vụ mẫu bằng agent rỗng, để hiểu vòng đời, đầu vào, đầu ra và vị trí grader. Không mở file grader.
5. Benchmark ba model theo tầng (`EVALUATION.md` §6). Đặt trần ngân sách theo quota thật trước khi chạy. Ghi lại kết quả.
6. Thống kê bộ nhiệm vụ: loại môi trường (file, web, GUI, ảnh, PDF), định dạng đầu ra. Điều chỉnh thứ tự xây công cụ theo đó.
7. Chọn tham số ở `ARCHITECTURE.md` §4, kể cả khả năng chuyển sang workflow theo pha. Xác định phạm vi công cụ theo Instruction (`ARCHITECTURE.md` §3.6). Viết `ModelAdapter`, `Executor` và vòng lặp tối thiểu; chạy end-to-end trên một nhiệm vụ mẫu.
8. Dựng `eval/`: runner có resume, biết quota, ghi trace JSONL, xuất bảng kết quả. Chốt smoke, dev và holdout.
9. Ghi `work.log`, cập nhật file này, commit và push theo `PROJECT.md` §3a.

## 8. Trạng thái repository và môi trường

- Repository: nhánh `main` theo dõi `origin/main` trên repo private. Commit đầu tiên `1ba0dfa` chứa tài liệu Phase 0. Commit tiếp theo chứa các cập nhật sau phản biện. Xem `git log` để biết SHA mới nhất.
- Quyền Git: trợ lý được commit và push sau mỗi milestone theo `PROJECT.md` §3a. Không force-push, không xoá nhánh, không viết lại lịch sử.
- Môi trường: không thay đổi kể từ lần kiểm tra ngày 2026-12-20. Docker Desktop chưa chạy ở lần kiểm tra gần nhất. RAM trống thấp. Chưa cài Python mới, chưa chỉnh WSL (R8). Chi tiết ở `PROJECT.md` §8.
- Việc tiếp theo: chờ tài nguyên chính thức của BTC, rồi làm theo §7.
