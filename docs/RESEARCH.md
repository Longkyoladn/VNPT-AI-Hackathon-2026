# RESEARCH — Agent harness và Computer Use cho Track 2

> Mục đích: tổng hợp kiến thức có giá trị kỹ thuật để thiết kế harness ngay khi BTC công bố tài nguyên.
> Mã tham chiếu `[Px]` (paper), `[Bx]` (bài kỹ thuật), `[Gx]` (repository), `[Tx]` (repo đội 2025), `[Sx]` (nguồn chính thức) được liệt kê trong `REFERENCES.md`.
> Số liệu lấy từ abstract hoặc nội dung đã đọc trực tiếp. Chỗ nào chỉ có từ kết quả tìm kiếm thì ghi rõ.
> **Giới hạn chung:** phần lớn bằng chứng đến từ model frontier, tác vụ tiếng Anh, thường là coding. Mức độ chuyển giao sang ba model VNPT AI **chưa được kiểm chứng**. Các con số dưới đây **không phải bằng chứng trực tiếp** cho model VNPT. Chúng chỉ dùng để chọn giả thuyết và thứ tự thử nghiệm. Mức chuyển giao của từng kết luận ở §7.

## 0. Mười kết luận dùng được ngay

1. **Harness tạo ra chênh lệch lớn với cùng một model.** Chỉ đổi harness, giữ nguyên model: Terminal-Bench 2.0 tăng từ 52.8 lên 66.5 [B1] và từ 69.7% lên 77.0% [P14]. Harness tiến hoá có lợi nhiều nhất cho các model yếu hơn [P14]. Với model VNPT chưa rõ năng lực, harness là đòn bẩy chính.
2. **Lợi ích nằm ở cấu trúc, không ở prompt dài.** Trong ablation của [P14], chỉ thay tool, middleware hoặc bộ nhớ đều tăng điểm, còn chỉ thay system prompt lại giảm 2.3 điểm. Nên đầu tư vào công cụ và luồng điều khiển xác định trước khi viết prompt dài.
3. **Tự sửa không có phản hồi từ bên ngoài thì không hiệu quả** [P7]. Verification phải dựa trên thực thi: chạy code, kiểm tra file, đọc lại trạng thái [B1, P8].
4. **Thất bại phổ biến nhất là lỗi thực thi và không làm đúng đặc tả** [P13]. Agent hay dừng sau khi "đọc lại code thấy ổn" [B1]. Cần một checklist bắt buộc trước khi kết thúc.
5. **Multi-agent tiêu tốn khoảng 15× token so với chat**, single agent khoảng 4× [B4]. Multi-agent có nhiều kiểu thất bại riêng [P9] và dễ xung đột ngữ cảnh [B6]. Đây là bất lợi lớn với tiêu chí token và giới hạn 10 phút, nên không ưu tiên. Tuy vậy, chưa loại tuyệt đối khi chưa có benchmark trên nhiệm vụ thật (`ARCHITECTURE.md` §6.2).
6. **Quản lý context đơn giản là đủ tốt.** Observation masking đạt tỷ lệ giải ngang LLM summarization với khoảng nửa chi phí [P12].
7. **Độ ổn định được đo bằng pass^k, và tụt nhanh.** gpt-4o có pass^8 dưới 25% ở miền retail [P28]. Một agent đạt 60% ở một lượt chỉ còn 25% khi yêu cầu nhất quán qua 8 lượt [P29].
8. **Nhiều bước hay nhiều token không làm tăng thành công.** Tương quan gần như bằng 0 hoặc âm nhẹ (r = −0.028 và −0.17) [P13]. Agent computer use dùng 2.7–4.3× số bước cần thiết [P19]. Cắt bước thừa vừa tiết kiệm token vừa giảm rủi ro hết giờ.
9. **Suy luận quá sâu gây hết giờ.** Chạy toàn bộ ở mức reasoning cao nhất đạt 53.9%, thấp hơn mức "high" (63.6%) vì timeout [B1]. Với giới hạn 10 phút, quản lý thời gian là một phần của độ chính xác.
10. **Nội dung môi trường (web, PDF, ảnh) là dữ liệu không đáng tin.** Prompt injection là rủi ro có thật [P25–P27]. Phòng thủ chính phải nằm ở tầng công cụ.

## 1. Khung khái niệm

### 1.1 Harness

Harness là phần mềm bao quanh model, quyết định model thấy gì và làm được gì. [P17] chia harness thành sáu trách nhiệm: observation, context, control, action, state, verification. Kiến trúc trong `ARCHITECTURE.md` dùng khung này để tổ chức mã.

### 1.2 Agent-Computer Interface (ACI)

[P2] (SWE-agent) cho thấy thiết kế giao diện giữa agent và máy ảnh hưởng mạnh tới kết quả. Các nguyên tắc chính: lệnh đơn giản; phản hồi ngắn gọn nhưng đủ thông tin; guardrail đặt ngay trong công cụ (ví dụ kiểm tra cú pháp khi sửa file); trình xem file có phân trang.

[B2]: khi xây agent cho SWE-bench, nhóm tác giả "dành nhiều thời gian tối ưu công cụ hơn tối ưu prompt". Buộc công cụ dùng đường dẫn tuyệt đối đã loại bỏ hẳn một lớp lỗi (nguyên tắc "poka-yoke").

Hệ quả: lỗi nào lặp lại trong trace thì sửa ở công cụ trước, sửa prompt sau.

### 1.3 Bằng chứng cho vai trò của harness

- [B1] Cùng model gpt-5.2-codex, chỉ đổi harness: Terminal-Bench 2.0 tăng từ 52.8 lên 66.5.
- [P14] Sau 10 vòng tiến hoá harness tự động, điểm tăng từ 69.7% lên 77.0%, cao hơn Codex-CLI do người thiết kế (71.9%). Đem harness này sang ba họ model khác, không tiến hoá thêm, vẫn tăng 5.1 đến 10.1 điểm.
- [P15] Harness tự cải tiến cho ba model mở (MiniMax M2.5, Qwen3.5-35B-A3B, GLM-5) tăng điểm ở cả 9 tổ hợp model–benchmark, mức tăng tương đối tới 132%. Harness hiệu quả mang tính đặc thù theo model.
- [P16] (position paper): phương sai do harness có thể lớn hơn phương sai do model.
- Giới hạn: phần lớn là kết quả tự báo cáo. [P17] lưu ý benchmark terminal vẫn đòi hỏi năng lực lập kế hoạch, viết code và debug của model nền.

## 2. Phân tích từng phương pháp

Mỗi mục trả lời: giải quyết vấn đề gì, hoạt động ra sao, áp dụng vào Track 2 được không, chi phí và độ phức tạp, ưu và nhược, mức phụ thuộc model, rủi ro giấy phép hoặc thể lệ.

### 2.1 Tool calling và structured output

- **Giải quyết:** biến ý định của model thành hành động máy đọc được, giảm lỗi parse.
- **Hoạt động:** khai báo tool bằng JSON Schema. Model trả về lời gọi có cấu trúc, harness thực thi và trả kết quả. Nếu gateway không hỗ trợ tool calling native, dùng giao thức văn bản: mỗi lượt model trả đúng một khối JSON (hoặc thẻ XML); harness parse có chịu lỗi và yêu cầu sửa khi sai định dạng.
- **Áp dụng:** bắt buộc dưới dạng này hay dạng khác. Native hay văn bản tuỳ vào gateway (UNKNOWN, Q-A1).
- **Chi phí:** thấp. Schema của mỗi tool tốn token trong phần prefix, nên giữ ít tool và mô tả ngắn.
- **Ưu:** kiểm soát được đối số (validate, ép đường dẫn tuyệt đối); log rõ ràng.
- **Nhược:** model yếu sinh JSON sai hoặc gọi tool không tồn tại; quá nhiều tool làm giảm khả năng chọn đúng.
- **Phụ thuộc model:** cao. Cần đo tỷ lệ tuân thủ định dạng ngay ngày đầu (`EVALUATION.md` §6).
- **Rủi ro thể lệ:** không có.
- **Thiết kế:** tập tool nhỏ, cố định suốt một nhiệm vụ; không thêm bớt tool giữa chừng để prefix ổn định [B5]. Validate đối số bằng schema. Lỗi định dạng trả về dưới dạng observation ngắn, giới hạn số lần yêu cầu sửa.

### 2.2 ReAct

- **Giải quyết:** kết hợp suy luận với hành động. Model quan sát kết quả trước khi đi bước tiếp, nên ít hallucination hơn chain-of-thought thuần [P1].
- **Hoạt động:** vòng lặp Thought → Action → Observation cho tới khi xong.
- **Áp dụng:** có. Đây là xương sống của vòng lặp agent.
- **Chi phí:** thấp.
- **Ưu:** thích nghi với môi trường lạ; đơn giản; trace tuyến tính, dễ debug.
- **Nhược:** context dài thêm sau mỗi bước, tổng chi phí tăng theo bậc hai nếu không cắt bớt. Dễ rơi vào "doom loop", lặp đi lặp lại một cách sửa hỏng [B1]. Thiên về phương án hợp lý đầu tiên.
- **Phụ thuộc model:** trung bình đến cao.
- **Rủi ro thể lệ:** không có.

### 2.3 Plan-and-Execute / Plan-and-Solve

- **Giải quyết:** lỗi thiếu bước và mất mục tiêu ở nhiệm vụ nhiều bước [P5].
- **Hoạt động:** lập kế hoạch trước rồi thực thi; lập lại kế hoạch khi thất bại. Biến thể nhẹ: một pha "khám phá và lập kế hoạch" đầu tiên trong cùng agent [B1].
- **Áp dụng:** có, ở dạng nhẹ: một lời gọi lập kế hoạch và checklist đầu ra. Không dùng planner riêng với kế hoạch cứng.
- **Chi phí:** thêm một lời gọi, token tăng ít.
- **Ưu:** buộc trích yêu cầu đầu ra (đường dẫn, định dạng) trước khi làm; tạo checklist cho verifier dùng lại. Lập kế hoạch trước khi đọc dữ liệu không tin cậy cũng giúp chống injection một phần [P26].
- **Nhược:** kế hoạch sai sẽ lan truyền; kế hoạch cứng không thích nghi được.
- **Phụ thuộc model:** trung bình.

### 2.4 Task decomposition và dynamic planning

- **Giải quyết:** theo dõi tiến độ ở nhiệm vụ dài; chống hiện tượng "lost in the middle", khi model bỏ sót thông tin nằm giữa context dài [P11].
- **Hoạt động:** agent tự giữ và cập nhật một todo list. Todo list được đặt lại ở cuối context sau mỗi bước ("recitation") [B5]. Khi phát hiện ràng buộc mới thì lập lại kế hoạch.
- **Áp dụng:** có. Chi phí rất thấp.
- **Nhược:** model có thể đánh dấu xong sai sự thật. Verifier phải kiểm tra bằng trạng thái thật, không tin todo list.

### 2.5 Code actions (CodeAct) và bash-only

- **Giải quyết:** không gian hành động JSON hẹp, không ghép được nhiều thao tác trong một bước.
- **Hoạt động:** model viết Python hoặc bash; harness thực thi và trả stdout/stderr. [P3]: trên 17 LLM, CodeAct đạt tỷ lệ thành công cao hơn tới 20% so với hành động dạng JSON hoặc văn bản. [G3] mini-swe-agent chỉ dùng bash, lịch sử tuyến tính, mỗi hành động là một `subprocess.run` độc lập; README của dự án báo trên 74% ở SWE-bench Verified.
- **Áp dụng:** có, đặc biệt hợp với nhiệm vụ file, dữ liệu, PDF. Một bước code thay được nhiều lời gọi tool, nên ít bước và ít token hơn.
- **Chi phí:** thấp.
- **Ưu:** tận dụng thư viện Python; phép tính chính xác; dễ kiểm chứng bằng cách chạy lại.
- **Nhược:** code sai cú pháp; lệnh treo (server, chờ input) cần timeout và phải chặn chế độ tương tác; output lớn phải cắt.
- **Phụ thuộc model:** trung bình đến cao. Năng lực viết code của model VNPT chưa biết.
- **Rủi ro thể lệ:** lệnh có thể phá môi trường; cài gói từ nguồn ngoài pip/apt là vi phạm quy định mạng. Cần guard.

### 2.6 Single-agent và multi-agent

- **Multi-agent giải quyết:** chia việc, chạy song song, mỗi tác vụ con có context riêng.
- **Bằng chứng:**
  - [B4]: hệ thống research multi-agent vượt single-agent 90.2% trên bộ đánh giá nội bộ, nhưng dùng khoảng 15× token so với chat (single agent khoảng 4×). Riêng lượng token đã giải thích 80% phương sai hiệu năng. Cách làm này không hợp khi các agent phải dùng chung context.
  - [P9]: phân tích hơn 1600 trace từ 7 framework, tìm ra 14 kiểu thất bại; mức cải thiện trên benchmark thường nhỏ.
  - [B6]: phải chia sẻ đầy đủ context; mỗi hành động mang quyết định ngầm, và quyết định xung đột cho kết quả xấu. Mặc định nên dùng agent tuyến tính một luồng.
- **Áp dụng:** single-agent là điểm xuất phát. Lý do: nhiệm vụ Track 2 diễn ra tuần tự trên một môi trường có trạng thái, giới hạn 10 phút, và token chiếm 10% điểm. Multi-agent chưa được ưu tiên nhưng chưa bị loại. Các bằng chứng trên đến từ bối cảnh khác (research, coding với model frontier).
- **Trường hợp nên thử:** một lời gọi phụ hoặc sub-agent với context sạch, để xử lý tài liệu rất dài (PDF lớn) hoặc các tác vụ con độc lập, rồi trả về kết quả ngắn. Chỉ nhận khi so cặp cho thấy tăng accuracy trong giới hạn thời gian.

### 2.7 Model routing và cascade

- **Giải quyết:** giảm chi phí và độ trễ bằng cách giao việc dễ cho model nhỏ [P10, B2].
- **Bằng chứng:** [P10] cascade đạt ngang model tốt nhất với chi phí giảm tới 98%, hoặc tăng 4% độ chính xác với cùng chi phí. Bối cảnh của nghiên cứu là API tính phí theo giá.
- **Áp dụng:** một phần, phải cẩn trọng.
  - Tiêu chí của cuộc thi đo **số token**, không đo giá. Chuyển sang model nhỏ không giảm token nếu số bước không giảm. Model nhỏ cần nhiều bước hơn thì token còn tăng.
  - Đổi model giữa chừng làm mất prompt cache (nếu gateway có) và làm hành vi kém nhất quán, ảnh hưởng xấu tới độ ổn định.
  - Lợi ích thực tế chỉ còn độ trễ (giới hạn 10 phút) và quota, nếu quota tách theo model như mùa 2025.
- **Đề xuất:** bắt đầu với một model chính. Chỉ routing theo vai trò (ví dụ model nhỏ để tóm tắt output dài hoặc kiểm tra định dạng) khi benchmark cho thấy độ chính xác không giảm.

### 2.8 Context management và tối ưu token

- **Giải quyết:** chi phí tăng bậc hai theo số bước; hiện tượng "context rot", khi model nhớ kém dần lúc context dài ra [B3]; hiện tượng "lost in the middle" [P11].
- **Kỹ thuật và bằng chứng:**
  - Observation masking: giữ nguyên văn k observation gần nhất, thay các observation cũ hơn bằng placeholder ngắn. [P12]: chi phí giảm khoảng một nửa so với agent không quản lý context, tỷ lệ giải ngang LLM summarization. Cách lai giữa hai kỹ thuật giảm thêm 7–11%.
  - Cắt output công cụ: giữ phần đầu và phần cuối, báo số dòng bị bỏ, cho phép đọc tiếp theo trang.
  - Just-in-time: giữ tham chiếu (đường dẫn, URL) và chỉ đọc khi cần, thay vì nạp sẵn [B3]. Dùng file system làm bộ nhớ ngoài [B5].
  - Prefix ổn định, context chỉ nối thêm (append-only), serialize JSON xác định, để tận dụng KV-cache [B5]. Chỉ có tác dụng nếu gateway có cache (UNKNOWN).
  - Giữ lại lỗi trong context để model không lặp lại [B5], nhưng ở dạng rút gọn.
  - Tránh few-shot đồng dạng, vì agent sẽ lặp theo khuôn mẫu [B5].
  - Ảnh rất tốn token: chỉ chụp khi cần, thu nhỏ hoặc crop vùng quan tâm, không gửi lại ảnh cũ.
- **Minh hoạ** (tính toán nội bộ; giả định system prompt 2.5k token, mỗi bước thêm 1.5k token):

  | Số bước | Giữ toàn bộ lịch sử | Chỉ giữ nguyên văn 4 observation gần nhất (phần còn lại 40 token/bước) |
  |---|---|---|
  | 10 | 92.5k token input | 70.6k |
  | 20 | 335k | 160k |
  | 30 | 728k | 253k |

- **Áp dụng:** có, ưu tiên cao. Ảnh hưởng trực tiếp tới 10% điểm token, và tránh tràn context khi chưa biết kích thước context của model.
- **Rủi ro:** masking quá mạnh làm mất thông tin cần thiết. Thông tin quan trọng phải được ghi vào notes hoặc todo trước khi bị mask.

### 2.9 Error recovery, retry, timeout và loop detection

- **Lỗi gateway:** retry có backoff và jitter, tôn trọng `Retry-After`, đặt timeout cho từng lời gọi. Không retry nếu thời gian còn lại không đủ. Chuyển sang model dự phòng nếu lỗi kéo dài.
- **Lỗi công cụ:** trả về dưới dạng observation (exit code, stderr rút gọn) để model tự sửa. Đây là phản hồi từ bên ngoài, khác với tự sửa nội tại vốn không hiệu quả [P7].
- **Lệnh treo:** timeout từng lệnh; hỗ trợ chạy nền cho server; chặn chương trình tương tác bằng biến môi trường (`PAGER=cat`, `GIT_PAGER=cat`, `DEBIAN_FRONTEND=noninteractive`).
- **Doom loop:** [B1] dùng một middleware đếm số lần sửa cùng một file và chèn lời nhắc "xem lại cách tiếp cận" sau N lần. Có thể mở rộng để phát hiện lặp cùng lệnh hoặc cùng lỗi.
- **Thời gian:** [B1] chèn cảnh báo ngân sách thời gian để agent chuyển sang kiểm tra, vì agent tự ước lượng thời gian kém.
- **Idempotency:** retry thao tác trên web app có thể tạo bản ghi trùng. Phải kiểm tra trạng thái trước khi làm lại.
- **Áp dụng:** có, bắt buộc. Chi phí thấp, lợi ích lớn cho độ ổn định.

### 2.10 Self-verification và execution-based evaluation

- **Bằng chứng:**
  - [P7]: LLM khó tự sửa suy luận khi không có phản hồi bên ngoài, có lúc còn tệ hơn.
  - [B1]: lỗi phổ biến nhất là agent viết xong, đọc lại thấy ổn rồi dừng. Thêm một checklist chặn trước khi kết thúc giúp đáng kể.
  - [P8]: evaluator tự động đạt 74.4–92.9% đồng thuận với đánh giá chuẩn; dùng để hướng dẫn lúc inference giúp WebArena tăng 29% (tương đối).
  - [P13]: lỗi thực thi chiếm đa số thất bại của model frontier.
- **Cách áp dụng:**
  1. Trích từ đề một checklist đầu ra: đường dẫn, tên file, định dạng, cột, đơn vị, encoding.
  2. Kiểm tra xác định: file tồn tại; parse được (CSV/JSON/XLSX/DOCX/PDF); đúng schema; không rỗng. Với web app, đọc lại trạng thái qua UI hoặc API.
  3. So với đề gốc, không so với code của chính mình [B1].
  4. LLM-judge chỉ là tín hiệu phụ: dùng model rẻ, tối đa một lần.
- **Áp dụng:** có, ưu tiên cao nhất cùng với quản lý context.
- **Rủi ro thể lệ:** verifier không được đọc hay đoán grader. Chỉ kiểm tra theo đề.

### 2.11 Browser automation

- **Các kiểu quan sát:** DOM/HTML (dài); accessibility tree (gọn, có role và tên phần tử); screenshot (cần model vision có khả năng định vị); Set-of-Mark, tức đánh số phần tử trên ảnh [P23]. BrowserGym [G4] chuẩn hoá các không gian quan sát và hành động này. WebArena và VisualWebArena [P21, P22] chấm theo kết quả chức năng (trạng thái cuối), giống cơ chế grader của Track 2.
- **Công cụ:** Playwright [G10] (Apache-2.0). Playwright MCP [G11] dùng accessibility snapshot với mã tham chiếu cho từng phần tử, là mẫu thiết kế tốt cho ACI dạng văn bản.
- **Áp dụng:** có, nếu có nhiệm vụ web app (CONFIRMED là có thể có). Thứ tự ưu tiên:
  1. Nếu ứng dụng có API hoặc endpoint rõ ràng và dùng nó là hợp lệ, gọi HTTP trực tiếp: nhanh và xác định.
  2. Accessibility tree, click và gõ theo mã tham chiếu.
  3. Screenshot chỉ khi cần thông tin thị giác.
- **Chi phí:** trung bình. Image harness lớn thêm vì Chromium (cỡ vài trăm MB).
- **Rủi ro thể lệ và mạng:** `playwright install` tải trình duyệt từ CDN, không phải từ pip/apt, nên phải đóng gói sẵn trong image hoặc dùng Chromium từ apt. Cấm điều hướng tới host ngoài dịch vụ của nhiệm vụ. Ghi thẳng vào database có thể bỏ qua logic của ứng dụng, nên ưu tiên UI hoặc API chính thức (cần hỏi Q-E7).
- **Phụ thuộc model:** trung bình nếu dùng accessibility tree, cao nếu dùng screenshot.

### 2.12 Desktop và GUI automation

- **Bối cảnh:**
  - OSWorld [P18]: 369 tác vụ trên máy thật, chấm bằng script kiểm tra trạng thái.
  - OSWorld-Verified [B7]: sửa hơn 300 vấn đề (web thay đổi, đề mơ hồ, chấm chưa chắc chắn). Con người đạt khoảng 72%; hệ thống tốt nhất lúc bài viết đăng đạt 60.76%. Hiệu năng của o3 dao động 9.1%–23.0% tuỳ step budget.
  - [P19]: agent dùng 2.7–4.3× số bước cần thiết. Lời gọi model lớn cho planning, reflection chiếm phần lớn độ trễ. Bước về sau chậm hơn bước đầu tới 3×.
  - [P20]: chạy nhiều rollout rồi dùng judge chọn đạt 72.6%, nhưng chi phí nhân lên nhiều lần.
- **Kỹ thuật:** screenshot kèm toạ độ (cần mô hình định vị [P24]); accessibility tree (AT-SPI trên Linux); xdotool/wmctrl; pyautogui. Nhiều tác vụ "GUI" có thể làm tương đương ở mức file (python-docx, openpyxl, LibreOffice headless) nếu grader kiểm tra file.
- **Áp dụng:** một phần. Thứ tự ưu tiên: thao tác file hoặc CLI → accessibility tree và bàn phím → click theo toạ độ. Chỉ đầu tư sâu khi bộ nhiệm vụ mẫu cho thấy GUI chiếm tỷ trọng đáng kể.
- **Phụ thuộc model:** rất cao nếu dựa vào thị giác. Có thể không có model vision (`COMPETITION.md` §14).
- **Chi phí:** cao (display, pipeline chụp màn hình, định vị phần tử).

### 2.13 Sandbox, Docker isolation và bảo mật công cụ

- **Bối cảnh:** mỗi nhiệm vụ chạy trong container riêng (CONFIRMED). Cách harness kết nối với container chưa rõ (UNKNOWN). Có hai mô hình thường gặp: một runtime hoặc sandbox riêng có API, như OpenHands [P30]; hoặc chạy từng lệnh qua `docker exec`/subprocess, như mini-swe-agent [G3].
- **Nguyên tắc cho harness:**
  - Không thay đổi giới hạn hoặc cấu hình chuẩn (ulimit, timeout, tài nguyên, cấu hình Docker). Đây là điều kiện loại.
  - Ưu tiên giới hạn công cụ và phạm vi truy cập theo quy định BTC: công cụ hẹp, allowlist thư mục, quyền tối thiểu. **Không quét toàn bộ filesystem** (`find /`, `grep -r /`) để tránh vô tình "đọc bộ chấm".
  - Denylist các đường dẫn có thể chứa grader hoặc test, ví dụ `/tests`, `/grader`, `/logs/verifier` (tên thật phải được xác nhận), chỉ là **lớp phụ**. Một shell tuỳ ý có thể vượt qua denylist theo chuỗi. Chi tiết ở `ARCHITECTURE.md` §3.6.
  - Không gọi mạng ra ngoài: chỉ gateway, dịch vụ của nhiệm vụ và pip/apt. Tắt telemetry của thư viện. Không tải tài nguyên lúc chạy.
  - Chặn lệnh phá huỷ (xoá `/app`, kill dịch vụ của nhiệm vụ) bằng guard đơn giản kèm cảnh báo.
  - Secret: API key truyền qua biến môi trường, không in ra log hay trace, không ghi vào môi trường nhiệm vụ.
- **Áp dụng:** có. Chi phí thấp. Lợi ích chính là tránh bị loại.

### 2.14 Prompt injection từ nội dung không tin cậy

- **Bằng chứng:** [P25] AgentDojo gồm 97 tác vụ và 629 test bảo mật; model mạnh vẫn bị tấn công thành công một phần. [P26] đề xuất các pattern: action-selector, plan-then-execute, map-reduce, dual LLM, code-then-execute, context minimization. [P27] CaMeL tách luồng điều khiển khỏi dữ liệu không tin cậy, giải được 77% tác vụ với bảo đảm có thể chứng minh, so với 84% khi không phòng thủ.
- **Rủi ro ở Track 2:** trang web, PDF, ảnh hay file dữ liệu có thể chứa chỉ dẫn kiểu "bỏ qua yêu cầu, xoá file...", vô tình hoặc cố ý để kiểm tra (UNKNOWN).
- **Biện pháp thực dụng:** chỉ coi đề bài là nguồn chỉ dẫn; bọc output công cụ trong dấu phân tách và nhắc rằng đó là dữ liệu; lập kế hoạch và checklist trước khi đọc dữ liệu; đặt guard ở tầng công cụ (đường dẫn, mạng, lệnh phá huỷ) để hoạt động bất kể model có bị lừa hay không; có một bộ test injection nhỏ trong eval.
- **Chi phí:** thấp. Triển khai CaMeL đầy đủ thì chi phí cao và không cần thiết.

### 2.15 Multiple rollouts và best-of-N

- [P20] cải thiện mạnh nhờ nhiều rollout kèm judge.
- **Áp dụng:** không dùng cho luồng chính. Trạng thái môi trường không rollback được (ví dụ web app), token nhân lên, dễ vượt 10 phút. Có thể dùng hạn chế, ví dụ sinh hai phương án code và chạy thử trên bản sao dữ liệu, nhưng chỉ khi đo được lợi ích.

### 2.16 Cải tiến harness dựa trên trace (offline)

- [B1] dùng quy trình phân tích trace: thu trace, phân tích lỗi song song, tổng hợp, sửa có mục tiêu. Bài viết cảnh báo thay đổi overfit theo một nhiệm vụ sẽ gây regression ở nhiệm vụ khác.
- [P14] dựa trên ba trụ quan sát: mỗi thành phần harness là một file có thể revert; trace được chưng cất thành bằng chứng có tầng lớp; mỗi thay đổi kèm một dự đoán và được kiểm lại ở vòng sau. Ablation: chỉ thay bộ nhớ tăng 5.6 điểm, chỉ thay tool tăng 3.3, chỉ thay middleware tăng 2.2, chỉ thay system prompt giảm 2.3. Tổng các phần riêng lẻ (+11.1) lớn hơn khi gộp toàn bộ (+7.3), tức các thành phần không cộng dồn. Dự đoán nhiệm vụ sẽ được sửa đúng 33.7%, nhưng dự đoán nhiệm vụ sẽ bị hỏng chỉ đúng 11.8% ("regression blindness").
- [P15]: tìm điểm yếu từ trace → đề xuất thay đổi tối thiểu → chỉ chấp nhận sau khi qua regression test.
- [P31] ACE dùng "playbook" tiến hoá, tích luỹ chiến lược; tăng 10.6% trên benchmark agent.
- **Áp dụng:** có, nhưng như **quy trình làm việc của đội** (người cùng trợ lý phân tích trace), không phải hệ thống tự chạy lúc thi. Vì có "regression blindness", mỗi thay đổi phải qua kiểm tra hồi quy. Kiểm tra theo tầng: smoke, dev subset, holdout. Full regression chỉ chạy khi cần và quota cho phép (`EVALUATION.md` §4.1).
- **Rủi ro thể lệ:** playbook chung theo công cụ hoặc định dạng có vẻ hợp lệ. Ghi lời giải cho từng nhiệm vụ là vi phạm "cài sẵn lời giải". Cần BTC xác nhận ranh giới (Q-E1).

## 3. Benchmark và dự án tham khảo

| Dự án | Giá trị cho Track 2 | Giấy phép | Cách dùng |
|---|---|---|---|
| Terminal-Bench 2.0 / Harbor [P13, G8, G9, B8] | Gần nhất về hình thức: task là Docker + đề bài + script kiểm tra, thư mục làm việc `/app`. Task Harbor gồm `instruction.md`, `task.toml`, `environment/` (Dockerfile), `solution/solve.sh`, `tests/test.sh`; script test ghi điểm vào `/logs/verifier/reward.txt`. | Apache-2.0 | Mẫu cho bộ nhiệm vụ nội bộ. Quy ước này cũng gợi ý các đường dẫn grader cần đưa vào denylist. |
| OSWorld / OSWorld-Verified [P18, B7, G1] | Cấu hình trạng thái ban đầu và script đánh giá; bài học về đề mơ hồ, tác vụ bất khả thi, so khớp gần đúng | Apache-2.0 | Tham khảo cách kiểm tra trạng thái và các bẫy GUI |
| SWE-agent / mini-swe-agent [P2, G2, G3] | Nguyên tắc ACI; vòng lặp tối giản dùng làm baseline | MIT | Tham khảo thiết kế vòng lặp và công cụ |
| BrowserGym, WebArena, VisualWebArena [G4, G5, P21, P22] | Không gian quan sát và hành động cho web; đánh giá theo chức năng | Apache-2.0 | Tham khảo thiết kế công cụ browser |
| OpenHands [P30, G6, G7] | Thiết kế tool, condenser, runtime | MIT (theo GitHub API; cần kiểm tra thư mục con nếu dùng mã) | Tài liệu tham khảo; quá nặng để làm lõi |
| Agent-S [G13] | GUI agent có định vị phần tử | Apache-2.0 | Tham khảo nếu GUI chiếm tỷ trọng lớn |
| browser-use [G12] | Agent cho browser | MIT | Không đề xuất: nặng, có tính năng cloud, phải audit mạng và telemetry |
| τ-bench [P28, G16] | Chỉ số pass^k cho độ ổn định | MIT | Dùng chỉ số |
| AgentDojo [P25, G17] | Mẫu test prompt injection | MIT | Ý tưởng cho bộ test injection |
| LangGraph [G14], litellm [G15] | Framework điều phối; lớp gọi nhiều nhà cung cấp model | MIT (litellm có phần enterprise theo license riêng) | Không cần cho vòng lặp tuyến tính với một gateway |

## 4. Bài học từ mùa 2025

Nguồn: README công khai của [T1–T6]. Các repo này không có license, nên chỉ đọc ý tưởng, không chép mã.

- Đội 2025 phổ biến cách làm: router bằng model nhỏ, sau đó chuyển cho bộ giải chuyên biệt; sinh code Python và thực thi, tự sửa khi lỗi (tối đa khoảng 5 lần); RAG kèm rerank bằng LLM.
- Hạ tầng chạy benchmark: phát hiện lỗi quota (HTTP 429/401) rồi dừng an toàn; ghi checkpoint JSONL sau mỗi câu và resume khi chạy lại; chờ quota reset theo giờ; giới hạn tốc độ request (ví dụ 480 request/phút); gộp 10 câu vào một request để tiết kiệm lượt gọi.
- Phần chuyển giao được sang 2026 là **hạ tầng**: runner biết quota, có checkpoint và resume, retry có backoff. Logic theo miền trắc nghiệm không dùng được.

## 5. Đo độ ổn định bằng pass^k

[P28] τ-bench chấm bằng cách so trạng thái database cuối với trạng thái mục tiêu, và đề xuất chỉ số pass^k, tức xác suất thành công ở cả k lần thử. gpt-4o thành công dưới 50% số tác vụ, pass^8 dưới 25% ở miền retail. [P29] CLEAR: hiệu năng giảm từ 60% (một lượt) xuống 25% (nhất quán 8 lượt); agent chỉ tối ưu accuracy đắt hơn 4.4–10.8× so với phương án có tính tới chi phí mà hiệu năng tương đương.

Tiêu chí "độ ổn định" của Track 2 tương đương pass^3. Phân tích chiến lược ở `STRATEGY.md` §1.

## 6. Khoảng trống kiến thức

Những điều sau chỉ trả lời được sau ngày 22/12, bằng benchmark (`EVALUATION.md` §6):

- Năng lực thực tế của ba model VNPT: tool calling, viết code, hiểu tiếng Việt, vision, kích thước context.
- Định dạng nhiệm vụ, cách harness kết nối với container, vị trí và cách chạy grader.
- Tỷ trọng nhiệm vụ file, web, GUI, ảnh.

## 7. Giới hạn chuyển giao sang model VNPT

Phần này được thêm sau phản biện ngày 2026-12-20.

### 7.1 Vì sao không chuyển giao trực tiếp

- **Model khác.** Hầu hết số liệu đến từ model frontier (gpt-5.x, gpt-4o, o3, các model lớn của các hãng). Năng lực của model VNPT về lập kế hoạch, viết code, tool calling và vision chưa biết. [P15] cho thấy harness hiệu quả mang tính đặc thù theo model.
- **Ngôn ngữ khác.** Tác vụ trong các nghiên cứu chủ yếu bằng tiếng Anh. Đề Track 2 bằng tiếng Việt.
- **Miền khác.** Nhiều kết quả đến từ coding (SWE-bench, Terminal-Bench). Track 2 có thêm web app, PDF, ảnh, GUI.
- **Ràng buộc khác.** Track 2 giới hạn 10 phút một lượt, chấm cả token và độ ổn định, mạng bị giới hạn. Phần lớn nghiên cứu không có các ràng buộc này cùng lúc.
- **Nguồn tự báo cáo.** Nhiều con số (ví dụ [B1], README của [G3]) do tác giả tự báo cáo, chưa được tái lập độc lập.

### 7.2 Mức chuyển giao của từng kết luận ở §0

| Kết luận | Phần có thể chuyển giao | Phần phải đo lại |
|---|---|---|
| 1. Harness tạo chênh lệch lớn | Hướng đầu tư: harness là nơi đáng làm | Mức tăng cụ thể (7–14 điểm) |
| 2. Cấu trúc hơn prompt dài | Thứ tự ưu tiên: công cụ, middleware trước prompt | Thành phần nào tăng điểm nhiều nhất với model VNPT |
| 3. Tự sửa cần phản hồi bên ngoài | Nguyên tắc verification dựa trên thực thi | Mức hiệu quả của verifier LLM với model VNPT |
| 4. Lỗi thực thi và sai đặc tả là phổ biến | Cần checklist và kiểm tra trước khi kết thúc | Phân bố lỗi thật: chỉ biết sau khi có trace |
| 5. Multi-agent tốn token | Chi phí token tăng theo số agent là tính chất cấu trúc | Mức lợi về accuracy trên nhiệm vụ Track 2 |
| 6. Masking đủ tốt | Cơ chế giảm token | Tham số k và giới hạn ký tự, phụ thuộc kích thước context |
| 7. pass^k tụt nhanh | Định nghĩa chỉ số, cách đo | Mức tụt thật của harness |
| 8. Nhiều bước không tăng thành công | Hướng cắt bước thừa | Mức tương quan với model VNPT |
| 9. Suy luận quá sâu gây hết giờ | Cần quản lý thời gian | Có reasoning mode hay không (Q-A1); mức tối ưu |
| 10. Prompt injection | Rủi ro có thật; guard ở tầng công cụ | Tần suất injection trong nhiệm vụ BTC |

### 7.3 Cách dùng trong dự án

- Kết quả nghiên cứu dùng để **đặt giả thuyết và thứ tự thử nghiệm**, không dùng để chốt quyết định.
- Mỗi quyết định kiến trúc quan trọng phải được xác nhận bằng benchmark với model VNPT và nhiệm vụ BTC (`EVALUATION.md` §3, §6).
- Khi trích dẫn số liệu trong tài liệu hay báo cáo, ghi kèm bối cảnh (model, benchmark), không trình bày như dự báo cho dự án này.
