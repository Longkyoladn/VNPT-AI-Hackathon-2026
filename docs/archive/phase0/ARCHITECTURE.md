# ARCHITECTURE — Kiến trúc ứng viên cho harness Track 2

> Trạng thái: **đề xuất, chưa chốt.** Chỉ chốt sau khi biết ba model, gateway API, tool schema, nhiệm vụ mẫu, Docker environment, CLI `btc` và Instruction (`OPEN_QUESTIONS.md` nhóm A, B).
> Nguyên tắc: phải sửa được nhanh khi các thông tin trên xuất hiện. Mọi phần phụ thuộc BTC nằm sau một interface mỏng.
> Sau phản biện ngày 2026-12-20: single-loop hybrid agent là **ứng viên chính**, chưa phải lựa chọn cuối. Multi-agent, workflow xác định theo pha và model routing **chưa bị loại tuyệt đối**. Mỗi phương án có điều kiện xem lại dựa trên benchmark với model và nhiệm vụ thật (§6).

## 1. Ràng buộc thiết kế

| # | Ràng buộc | Nhãn | Hệ quả thiết kế |
|---|---|---|---|
| C1 | Grader chấm trạng thái môi trường, không chấm lời agent | CONFIRMED | Mọi kết quả phải được ghi vào môi trường. Lời "đã xong" vô giá trị. Verifier kiểm tra trạng thái thật. |
| C2 | Tối đa 10 phút một lượt; chấm trạng thái lúc dừng | CONFIRMED | Budget manager; ghi đầu ra sớm và nguyên tử. |
| C3 | Chỉ ba model, qua gateway, bằng key của đội | CONFIRMED | Một model adapter duy nhất. |
| C4 | Mạng chỉ tới dịch vụ của nhiệm vụ và pip/apt | CONFIRMED | Không web search; đóng gói sẵn mọi thứ; tắt telemetry. |
| C5 | Cấm đọc hay can thiệp grader; cấm cài sẵn lời giải | CONFIRMED | Giới hạn công cụ và phạm vi truy cập (§3.6); không quét filesystem; không có nhánh code theo ID nhiệm vụ. |
| C6 | Private có dạng nhiệm vụ mới | CONFIRMED | Công cụ và chiến lược tổng quát; khám phá môi trường lúc chạy. |
| C7 | Ổn định nghĩa là đúng cả 3 lượt | CONFIRMED | Giảm ngẫu nhiên; tăng số bước xác định. |
| C8 | Token tính cả input lẫn output | CONFIRMED | Context tối giản; cắt observation; ít lời gọi phụ. |
| C9 | Khoảng 8–9 ngày phát triển | INFERRED | Kiến trúc đơn giản nhất chạy được end-to-end ngay ngày đầu. |
| C10 | Năng lực model chưa biết; có thể không có vision hoặc tool calling native | UNKNOWN | Adapter hỗ trợ cả tool calling native lẫn giao thức văn bản; ưu tiên đường đi không cần vision. |

## 2. So sánh bốn hướng

### 2.1 Mô tả

1. **Single-agent với tool calling:** một model, một vòng lặp ReAct, tự chọn tool cho tới khi xong.
2. **Planner–Executor–Verifier (P-E-V):** ba vai tách biệt là lập kế hoạch, thực thi và kiểm tra. Có thể là ba prompt hoặc ba model.
3. **Hybrid agent với công cụ chuyên biệt:** phần việc xác định do Python đảm nhận (probe môi trường, parse file, kiểm tra định dạng). LLM chỉ làm phần cần hiểu và quyết định. Công cụ chuyên biệt (PDF, bảng tính, browser, GUI) có giao diện gọn.
4. **Multi-agent orchestration:** một orchestrator giao việc cho nhiều agent con chuyên trách.

### 2.2 Đánh giá

| Tiêu chí | 1. Single-agent | 2. P-E-V | 3. Hybrid | 4. Multi-agent |
|---|---|---|---|---|
| Tiềm năng độ chính xác | Trung bình–cao, phụ thuộc model | Trung bình–cao; verifier bắt được lỗi đặc tả | Cao với nhiệm vụ có cấu trúc (file, dữ liệu, form) | Không rõ; mức cải thiện thường nhỏ [P9] |
| Độ ổn định | Trung bình: đường đi tự do | Trung bình–cao | Cao: nhiều bước xác định | Thấp: nhiều điểm phân kỳ, quyết định xung đột [B6] |
| Token | Tăng nhanh theo số bước nếu không quản lý context | Thêm 1–3 lời gọi mỗi nhiệm vụ | Thấp: phần xác định không tốn token | Cao: khoảng 15× chat [B4] |
| Rủi ro vượt 10 phút | Trung bình | Trung bình | Thấp | Cao |
| Công sức trong 8 ngày | Thấp | Trung bình | Trung bình, tăng theo số công cụ | Cao |
| Phụ thuộc năng lực model | Cao | Trung bình | Thấp–trung bình | Cao (điều phối, giao tiếp giữa agent) |
| Debug, phân tích lỗi | Dễ: lịch sử tuyến tính | Khá | Khá | Khó |
| Rủi ro thể lệ | Thấp | Thấp | Phải giữ công cụ ở mức tổng quát (C5) | Thấp |

### 2.3 Kết luận

Bảng trên dựa chủ yếu vào bằng chứng trên model frontier (xem `RESEARCH.md` §7). Đây là đánh giá định tính để chọn điểm xuất phát, không phải kết luận cuối.

- Hướng 4 chưa được ưu tiên cho luồng chính, vì tốn token và khó ổn định. Vẫn giữ lại để thử khi có loại nhiệm vụ phù hợp (§6).
- Hướng 2 ở dạng đầy đủ, với ba agent riêng, tốn lời gọi và dễ lệch ngữ cảnh giữa các vai.
- Có thêm một phương án thứ năm: **workflow xác định theo pha**, kiểu Agentless [P4]. Các pha cố định (hiểu đề → thu thập dữ liệu → thực hiện → kiểm tra), mỗi pha một hoặc vài lời gọi, không có vòng lặp tự chủ. Đây là phương án dự phòng chính nếu model VNPT yếu ở vòng lặp tool (giả định A1 trong `HANDOFF.md`).

Đề xuất: **lõi theo hướng 1, phần bao quanh theo hướng 3, và lấy hai pha "plan" và "verify" của hướng 2 nhưng chạy trong cùng một luồng.** Thiết kế sao cho chuyển được sang workflow theo pha mà không phải viết lại công cụ, probe, verifier hay budget manager: các thành phần này dùng chung, chỉ phần điều khiển thay đổi.

## 3. Kiến trúc ứng viên: single-loop hybrid agent

### 3.1 Lý do

- Lịch sử tuyến tính một luồng dễ debug và không xung đột ngữ cảnh [B6, G3].
- Trong các nghiên cứu harness, lợi ích lớn nhất đến từ công cụ, middleware và bộ nhớ, không từ prompt dài [P14]. Kiến trúc này dồn công sức vào đúng các phần đó.
- Verification dựa trên thực thi và kiểm tra xác định nhắm vào lỗi phổ biến nhất: tưởng đã xong nhưng sai đặc tả [B1, P7, P13].
- Phần xác định (probe, kiểm tra định dạng) không tốn token và không ngẫu nhiên, nên có lợi cho cả tiêu chí token lẫn độ ổn định.
- Có thể chạy end-to-end ngay ngày đầu với bộ tool tối thiểu (shell, file, python), rồi bổ sung công cụ theo lỗi quan sát được.

### 3.2 Sơ đồ

```mermaid
flowchart TD
    T["Đề bài tiếng Việt + task container"] --> P["Probe môi trường<br/>(xác định, 0 token)"]
    P --> C["Environment card + checklist đầu ra"]
    C --> L{"Vòng lặp agent<br/>(một model chính)"}
    L -->|hành động| TL["Tool layer (ACI)<br/>shell · python · file · browser · GUI · ảnh"]
    TL -->|observation đã cắt gọn| CM["Context manager<br/>prefix ổn định · masking · todo"]
    CM --> L
    L -->|finish hoặc hết ngân sách| V["Verifier<br/>kiểm tra xác định, sau đó LLM nếu cần"]
    V -->|còn lỗi và còn thời gian| L
    V -->|đạt hoặc hết giờ| E["Kết thúc: đầu ra đã nằm trong môi trường"]
    B["Budget manager<br/>thời gian · số bước · token"] -.-> L
    G["Guard<br/>phạm vi công cụ · đường dẫn · mạng · lệnh phá huỷ"] -.-> TL
    M["Model adapter<br/>gateway BTC · retry · đếm token"] -.-> L
    TR["Trace JSONL"] -.- L
```

### 3.3 Thành phần

| Thành phần | Trách nhiệm | Xác định hay LLM | Ghi chú |
|---|---|---|---|
| Task intake | Đọc đề và metadata, khởi động đồng hồ | Xác định | Định dạng đầu vào phụ thuộc `btc` |
| Probe môi trường | Liệt kê thư mục làm việc được phép (giới hạn độ sâu, không ra ngoài phạm vi), loại và kích thước file; dịch vụ và cổng đang mở, URL trong đề; có display hay không; công cụ có sẵn (python, chromium, libreoffice...) | Xác định | Kết quả là một "environment card" ngắn, mục tiêu dưới 1k token |
| Contract extractor | Trích từ đề: đường dẫn, tên file, định dạng, cột, đơn vị... thành checklist | Một lời gọi LLM, kèm regex | Checklist được verifier dùng lại |
| Agent loop | ReAct, mỗi lượt một hành động | LLM | Prompt ngắn. Prompt tiếng Việt hay tiếng Anh: thử A/B ngày đầu. |
| Tool layer (ACI) | `shell`, `python`, `read_file` (phân trang), `write_file`/`edit_file` (đường dẫn tuyệt đối), `view_image`, `browser_*`, `gui_*`, `finish` | Xác định | Bật tool theo kết quả probe, nhưng danh sách cố định suốt nhiệm vụ |
| Context manager | Prefix ổn định; mask observation cũ; cắt đầu–cuối; todo ở cuối context | Xác định | Tham số: k, giới hạn ký tự |
| Budget manager | Đồng hồ, số bước, token; chèn cảnh báo; buộc wrap-up | Xác định | Xem §3.5 |
| Verifier | Kiểm tra xác định theo checklist; tuỳ chọn một lời gọi LLM so đề với trạng thái | Xác định, LLM nếu cần | Không được dò grader |
| Recovery | Retry gateway, xử lý lỗi tool, phát hiện lặp, model dự phòng | Xác định | |
| Guard | Giới hạn phạm vi công cụ; chặn lệnh quét filesystem và lệnh phá huỷ; chính sách mạng; denylist làm lớp phụ | Xác định | Xem §3.6 |
| Model adapter | Gọi gateway; tool calling native hoặc giao thức văn bản; đếm token; timeout | Xác định | Chỉ viết khi có tài liệu API |
| Trace | JSONL từng bước: lời gọi, token vào/ra, độ trễ, hành động, exit code, lỗi | Xác định | Lọc secret trước khi ghi |

### 3.4 Luồng xử lý một nhiệm vụ

1. Nhận đề và thông tin môi trường; khởi động đồng hồ.
2. Probe trong khoảng 10 giây, tạo environment card.
3. Lời gọi đầu tiên: hiểu đề, xuất checklist đầu ra (structured) và một kế hoạch ngắn.
4. Vòng lặp: mỗi lượt một lời gọi model, một hành động, một observation đã cắt gọn; cập nhật todo.
5. Khi model gọi `finish` hoặc chạm mốc wrap-up, verifier chạy kiểm tra xác định theo checklist. Nếu còn lỗi và còn thời gian, trả lỗi về vòng lặp (tối đa N lần).
6. Ở mốc dừng cứng: không gọi model nữa; bảo đảm phiên bản đầu ra hợp lệ nhất đang nằm đúng chỗ; ghi trace.

### 3.5 Ngân sách thời gian khởi điểm

**Đây là giá trị khởi điểm, không phải cấu hình đã chốt.** Các con số nằm trong `config.py` và được hiệu chỉnh theo:

- Q-B7: 10 phút có tính cả thời gian khởi động hay không.
- Độ trễ thực của gateway (p50, p95), đo ở benchmark tầng 1 (`EVALUATION.md` §6).
- Phân bố thời gian hoàn thành trên nhiệm vụ mẫu và dev subset: bao nhiêu nhiệm vụ cần trên 7 phút, bao nhiêu nhiệm vụ chạm mốc dừng cứng.

Mốc dừng cứng 540 s có thể dời muộn hơn nếu thời gian khởi động không bị tính và độ trễ gateway ổn định, hoặc sớm hơn nếu ngược lại.

| Mốc | Thời điểm | Hành động |
|---|---|---|
| Probe | 0–10 s | Xác định, không gọi model |
| Plan và checklist | trước 60 s | Một lời gọi |
| Thực thi | tới 420 s | Vòng lặp chính |
| Wrap-up mềm | 420 s | Chèn cảnh báo, chuyển sang kiểm tra |
| Verify và sửa | 420–510 s | Kiểm tra xác định, sửa có giới hạn |
| Dừng cứng | 540 s | Không gọi model nữa; kiểm tra cuối; ghi trace |
| Dự phòng | 60 s | Khởi động container, sai lệch đồng hồ |

Mỗi lời gọi model có timeout riêng (khởi điểm 60–90 s). Không gửi lời gọi mới nếu thời gian còn lại ít hơn độ trễ ước tính.

### 3.6 Bảo mật công cụ và phạm vi truy cập

Denylist **không phải biện pháp đầy đủ**:

- Một công cụ shell hay Python có thể truy cập bất kỳ đường dẫn nào. Lệnh có thể dựng đường dẫn động, dùng symlink hoặc glob, nên chặn theo chuỗi không bắt hết được.
- Vị trí grader thật chưa biết (Q-E4). Danh sách theo quy ước Terminal-Bench có thể sai hoàn toàn.

Thứ tự ưu tiên, từ mạnh đến yếu:

1. **Phạm vi do BTC quy định.** Nếu BTC cung cấp tool schema hoặc sandbox (Q-B2), dùng đúng công cụ đó và không mở rộng thêm. Làm theo mọi quy định về thư mục, mạng và quyền mà Instruction nêu.
2. **Công cụ hẹp theo nguyên tắc quyền tối thiểu.** Công cụ file (`read_file`, `write_file`, `edit_file`) chỉ chấp nhận đường dẫn nằm trong danh sách thư mục được phép (allowlist). Danh sách này lấy từ đề và Instruction, ví dụ thư mục làm việc và thư mục đầu ra. Đường dẫn được chuẩn hoá và resolve symlink trước khi kiểm tra. Browser tool chỉ điều hướng tới host của nhiệm vụ.
3. **Shell và Python có ràng buộc.** Thư mục làm việc cố định, timeout cho từng lệnh, biến môi trường sạch (không chứa API key), chặn chương trình tương tác. Chỉ bật shell nếu cần cho loại nhiệm vụ. Nếu công cụ chuyên biệt đủ dùng thì ưu tiên chúng.
4. **Chặn mẫu lệnh nguy hiểm.** Chặn quét toàn filesystem, lệnh phá huỷ, và đường dẫn trong denylist. Lớp này chỉ bắt được lỗi vô ý phổ biến.
5. **Audit sau mỗi lượt.** Quét trace tìm đường dẫn hoặc host ngoài phạm vi. Mọi vi phạm được coi là bug nghiêm trọng, phải sửa trước khi nộp.

Không tự thay đổi cấu hình container hay giới hạn hệ thống để "tăng bảo mật", ví dụ đổi user, mount hay iptables. Việc đó có thể vi phạm quy định "không thay đổi cấu hình chuẩn", trừ khi BTC cho phép rõ ràng.

## 4. Điểm quyết định chờ thông tin BTC

| Nếu | Thì |
|---|---|
| Gateway không có tool calling native | Giao thức văn bản: mỗi lượt một khối JSON; parser chịu lỗi; tối đa 2 lần yêu cầu sửa định dạng |
| Không có model vision | Với ảnh: đọc metadata; chỉ dùng OCR nếu Q-E2 cho phép. GUI dùng accessibility tree và bàn phím. Chấp nhận có thể mất điểm ở nhóm nhiệm vụ ảnh. |
| Có model vision | `view_image` với ảnh thu nhỏ hoặc crop; screenshot cho GUI; cân nhắc Set-of-Mark |
| Context nhỏ (32k trở xuống) | Masking với k = 2–3; cắt observation còn 2–4k ký tự; tóm tắt PDF bằng lời gọi riêng có context sạch |
| Quota ngày chặt | Phát triển trên subset; giảm số bước; bỏ lời gọi LLM để verify; ưu tiên kiểm tra xác định |
| Quota tách theo model | Giao vai phụ cho model nhỏ để chia tải |
| Harness chạy trong task container | Tool thực thi bằng subprocess cục bộ |
| Harness chạy ở container riêng | Tool thực thi qua cơ chế BTC cung cấp (`docker exec`, API của `btc`...), sau interface `Executor` |
| BTC cung cấp sẵn tool schema | Ánh xạ tool của BTC vào tool layer, không tự viết công cụ trùng chức năng |
| Nhiều nhiệm vụ web | Đầu tư công cụ browser (Playwright, accessibility snapshot) và kiểm tra trạng thái sau mỗi thao tác |
| Nhiều nhiệm vụ GUI | Đầu tư display, chụp màn hình, xdotool; đánh giá model vision kỹ hơn |
| Gateway có prompt cache | Giữ prefix ổn định từng byte; serialize xác định |
| Model yếu ở vòng lặp tool (tỷ lệ gọi đúng tool thấp, hay lặp, hay dừng sớm) | Chuyển phần điều khiển sang workflow xác định theo pha (§2.3); giữ nguyên công cụ, probe, verifier |
| Có nhiệm vụ với tài liệu rất dài hoặc nhiều tác vụ con độc lập | Thử lời gọi phụ hoặc sub-agent có context sạch, so cặp với luồng đơn (§6) |
| Một model nhỏ đạt chất lượng tương đương ở một vai cụ thể, và quota hoặc độ trễ là nút thắt | Thử routing theo vai (tóm tắt output, kiểm tra định dạng), so cặp cả accuracy lẫn pass^3 |

## 5. Framework và dependency

Đề xuất tự viết harness mỏng, ước lượng 1.5–3k dòng Python, lấy ý tưởng từ mini-swe-agent, SWE-agent và OpenHands.

Lý do:

- Kiểm soát từng token đưa vào context.
- Không có lời gọi mạng ngầm.
- Image nhỏ.
- Dễ trace.
- Giấy phép rõ ràng.

Dependency dự kiến, chỉ thêm khi cần và xác minh license lúc thêm:

- HTTP client (httpx hoặc requests).
- Xử lý file: pypdf hoặc pdfplumber, openpyxl, pandas, python-docx, pillow.
- Playwright cho web, chỉ khi có nhiệm vụ web, với browser đóng gói sẵn.
- pydantic cho schema (tuỳ chọn).

## 6. Phương án chưa chọn và điều kiện xem lại

### 6.1 Loại hẳn

| Phương án | Lý do |
|---|---|
| LLM cục bộ, fine-tune | Cấm dùng model ngoài danh sách (CONFIRMED) |
| Viết agent hoàn chỉnh trước khi có tài nguyên BTC | Phải dựa trên đề tưởng tượng, dễ đi sai hướng |

### 6.2 Chưa ưu tiên, giữ lại chờ benchmark

Lý do chưa chọn chủ yếu dựa trên bằng chứng từ model frontier và bối cảnh khác (`RESEARCH.md` §7). Mỗi phương án được xem lại khi điều kiện tương ứng xuất hiện. Cách xem lại: so cặp với kiến trúc chính trên cùng bộ nhiệm vụ (`EVALUATION.md` §3).

| Phương án | Lý do chưa chọn | Điều kiện xem lại |
|---|---|---|
| Multi-agent, sub-agent | Token khoảng 15× trong bối cảnh research [B4]; nhiều kiểu thất bại [P9]; xung đột ngữ cảnh [B6] | Có loại nhiệm vụ với tài liệu rất dài, hoặc nhiều tác vụ con độc lập, mà context sạch giúp tăng accuracy trong giới hạn 10 phút |
| Workflow xác định theo pha | Kém linh hoạt với nhiệm vụ đa dạng và dạng mới | Model yếu ở vòng lặp tool, hoặc bộ nhiệm vụ đồng dạng cao |
| Model routing, đa model theo bước | Tiêu chí đo token chứ không đo giá; đổi model có thể làm hành vi kém nhất quán | Benchmark cho thấy model nhỏ đạt tương đương ở một vai, và quota hoặc độ trễ là nút thắt |
| P-E-V đầy đủ với các agent riêng | Thêm lời gọi, lệch ngữ cảnh giữa các vai | Verifier trong luồng bỏ sót nhiều lỗi, và một verifier riêng có context sạch bắt được thêm lỗi |
| Best-of-N rollouts | Không rollback được trạng thái; token nhân lên; dễ vượt 10 phút | Bước sinh code chạy được trên bản sao dữ liệu, và đo được lợi ích |
| LangGraph làm lõi | Vòng lặp tuyến tính không cần graph engine; thêm abstraction và dependency | Cần luồng điều khiển phức tạp (nhiều nhánh, nhiều pha) |
| OpenHands làm lõi | Runtime và sandbox riêng chồng lên container của BTC; image lớn; khó kiểm soát token | Cơ chế tích hợp của BTC trùng với runtime của OpenHands |
| browser-use | Nặng, có tính năng cloud; phải audit mạng và telemetry | Playwright trực tiếp không đủ cho nhiệm vụ web thật |
| litellm | Không cần khi chỉ có một gateway; một phần mã theo license enterprise; cần kiểm tra truy cập mạng lúc import | Gateway có nhiều giao thức khác nhau cho từng model |
| RAG, vector DB | Chưa thấy nhu cầu tra cứu tri thức; thêm token | Nhiệm vụ cần tra cứu trong tài liệu lớn. Chỉ làm nếu thể lệ cho phép embedding (Q-A6, Q-E2) |

## 7. Cấu trúc mã dự kiến (chưa tạo)

```text
harness/
  config.py      tham số: mốc thời gian, giới hạn bước, model id...
  models/        adapter gateway (chỉ viết khi có tài liệu API)
  executor.py    chạy lệnh trong môi trường nhiệm vụ (phụ thuộc Q-B1)
  loop.py        vòng lặp agent
  tools/         shell, python, files, browser, gui, image
  context.py     prefix, masking, cắt observation, todo
  probe.py       probe môi trường
  verify.py      kiểm tra xác định, LLM nếu cần
  guard.py       phạm vi công cụ, chính sách lệnh và mạng, denylist (lớp phụ)
  budget.py      thời gian, số bước, token
  trace.py       ghi JSONL
eval/            runner benchmark, thống kê, phân loại lỗi
```
