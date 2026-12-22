# API_ANALYSIS — Gateway và ba model VNPT

> Cập nhật 2026-12-22. CONFIRMED nghĩa là "tài liệu ghi như vậy". Số đo thật từ Phase 2 mang nhãn OBSERVED, tập trung ở §7.
> Nguồn: [API] = PDF v1.0 ngày 21/12/2026, số dòng theo `data/extracted/api.txt`. [KIT] = `data/extracted/kit/`.

## 1. Ba model

| | V Flash | V Swift | V Pro |
|---|---|---|---|
| Tên gọi API | `vnptai-hackathon-2026/v-flash` | `vnptai-hackathon-2026/v-swift` | `vnptai-hackathon-2026/v-pro` |
| BTC khuyên dùng cho | Lập trình, tác vụ đơn giản | Phần lớn tác vụ | Tác vụ phức tạp, chuỗi thao tác dài |
| Ngữ cảnh | **128K** | 64K | 64K |
| Suy luận | Bật/tắt bằng `chat_template_kwargs.enable_thinking` | Như V Flash | `reasoning_effort` = low, medium, xhigh; bỏ trống là tắt |
| Ảnh, gọi tool | Có, có | Có, có | Có, có |

Nguồn: [API] dòng 45–68, 225–272. Ngữ cảnh gồm cả tin nhắn, ảnh, khai báo tool, phần suy luận và câu trả lời. V Pro không nhận `minimal`, `high`, `max`.

Điểm dễ nhầm: model mạnh nhất lại có ngữ cảnh nhỏ hơn. Harness dùng V Pro hoặc V Swift phải sống trong 64K.

## 2. Bảng năng lực gateway

| Hạng mục | Nội dung | Trạng thái |
|---|---|---|
| Endpoint | `POST https://api.genai.vnpt.vn/llm/v1/chat/completions` | CONFIRMED |
| Danh sách model | `GET <base>/models` | OBSERVED: `track2 doctor` gọi (`track2/cli.py:405`); PDF không mô tả |
| Xác thực | `Authorization: Bearer <key>`; key tải ở portal | CONFIRMED |
| Tương thích SDK | OpenAI Chat Completions; ví dụ dùng `openai` Python, khuyên `AsyncOpenAI` | CONFIRMED |
| Responses API, embeddings, Files | Không nhắc tới | UNKNOWN, coi như không có |
| Request chính | `messages` (một tin system, ở đầu), `max_tokens`, `temperature`, `top_p`, `top_k`, các penalty, `stop`, `n`, `response_format`, `tools`, `tool_choice`, `parallel_tool_calls`, `stream`, `logprobs` | CONFIRMED, dòng 80–125 |
| `seed` | Không có trong bảng tham số | UNKNOWN |
| Response | `id`, `message.content`, `message.reasoning_content`, `message.tool_calls`, `finish_reason`, `usage` | CONFIRMED, dòng 135–150 |
| Structured output | `response_format` nhận `json_object` và `json_schema` | CONFIRMED; độ tuân thủ schema chưa đo |
| Tool calling | `tool_choice` = auto, required, hoặc chỉ định tên; mặc định cho gọi song song | CONFIRMED |
| Streaming | Có, kèm `stream_options.include_usage`; kit khuyên `stream: false` | CONFIRMED |
| Ảnh | Base64 trong tin user hoặc tool, không đặt ở system; khoảng 1 token cho 1.024 điểm ảnh | CONFIRMED, dòng 295–305 |
| Số ảnh, kích thước ảnh tối đa mỗi request | — | UNKNOWN |
| Quota | 150 triệu token mỗi key, chung ba model | CONFIRMED [KIT] `README.md:38` |
| RPM | Khoảng 9 request mỗi phút cho cả key, chung ba model | OBSERVED, 2 lần chạm ngưỡng; xem §7 |
| TPM, số request đồng thời | — | UNKNOWN |
| Prompt caching, cách tính token cache | — | UNKNOWN |
| Timeout, retry khuyến nghị | `timeout=120`, `max_retries=2`; xấu nhất khoảng 6 phút cho một lời gọi | CONFIRMED, dòng 203–205, 506–510 |
| Độ trễ thực tế | — | UNKNOWN |

## 3. Lỗi và cách xử lý dự kiến

| HTTP | Mã | Nguyên nhân theo tài liệu | Xử lý trong harness |
|---|---|---|---|
| 400 | `policy_service_error` | Key hoặc tên model sai hay thiếu | Dừng, không thử lại |
| 400 | `IDG-00000418` | Key hoặc model không tồn tại | Dừng |
| 400 | `bad_request` | Vượt ngữ cảnh | Nén lịch sử rồi gọi lại một lần |
| 400 | `invalid_request` | Thiếu trường | Lỗi mã harness, phải sửa |
| 403 | `IDG-00000403` | Sai đường dẫn hoặc quyền | Dừng |
| 429 | `IDG_00000429` | Hết quota hoặc gửi quá nhanh | Giữ nhịp chung cả tiến trình, chờ có nhiễu, ngắt mạch; xem §7 |
| 500 | `http_500`, `internal_error` | Có thể do tham số sai | Đọc message trước, thử lại một lần |
| 503 | — | Quá tải | Chờ rồi thử lại trong ngân sách thời gian |

Nguồn: [API] dòng 403–445.

## 4. Bẫy được tài liệu báo trước

1. Ở `auto`, model có thể viết lệnh dưới dạng văn bản thay vì `tool_calls`, nhất là V Flash (dòng 372). Bước nào chắc chắn cần tool thì đặt `required`.
2. `arguments` có thể không phải JSON hợp lệ. Phải bắt lỗi, trả lỗi về dưới dạng tin tool để model sửa.
3. Mỗi `tool_call_id` cần đúng một tin tool, và phải giữ nguyên tin assistant có `tool_calls` (dòng 378). Cắt lịch sử sai chỗ sẽ gây lỗi 400.
4. Bật suy luận mà `max_tokens` thấp: `content` rỗng, `finish_reason=length`. Tài liệu khuyên từ 8.192 trở lên (dòng 272). Với ngữ cảnh 64K, đó là 12,5% dành sẵn cho mỗi lời gọi.
5. SDK mặc định thử lại hai lần, mỗi lần 120 giây. Một lời gọi treo có thể ăn 6 trong 10 phút. Timeout phải tính theo thời gian còn lại.
6. Nhiệm vụ mà harness dừng vì lỗi thì được 0 điểm (dòng 513–514), dù mã Harbor vẫn chạy verifier sau một số ngoại lệ.

## 5. Ước lượng chi phí

Phép tính từ số liệu đã biết, chưa có đo đạc:

| Mức dùng trung bình mỗi task | Một batch 100 task | Số batch trong 150 triệu token |
|---|---|---|
| 50.000 | 5 triệu | 30 |
| 100.000 | 10 triệu | 15 |
| 200.000 | 20 triệu | 7 |

Token ảnh không phải nút thắt khi mỗi ảnh chỉ đọc một lần. Đo trên 936 ảnh nhúng trong các PDF scan của kit, theo công thức 1 token cho 1.024 điểm ảnh: trung vị 232 token mỗi trang, lớn nhất 1.960 (ảnh 1.191×1.685). 11 task nhiều scan nhất tốn khoảng 12.000–30.000 token ảnh cho một lượt đọc; task 133 trang (`d3.sua-cau-hinh.s0101`) khoảng 30.000.

Vấn đề là lịch sử hội thoại. Giữ 30.000 token ảnh trong một vòng lặp 20 bước nghĩa là gửi lại khoảng 600.000 token và chiếm gần nửa ngữ cảnh 64K. Đọc bằng lời gọi riêng rồi chỉ giữ kết quả trích thì tốn một lần.

## 6. Việc cần đo khi có key và được phép (dưới 200.000 token)

| # | Phép thử | Quyết định phụ thuộc |
|---|---|---|
| P1 | Mỗi model một lời gọi văn bản; `GET /models` | Kết nối, trường `usage`, độ trễ |
| P2 | Tool calling `auto` và `required`, 5 lần mỗi model | Dùng tool native hay giao thức văn bản |
| P3 | Đọc 6 ảnh tự tạo: bảng có ✓/✗, chữ gạch ngang, chữ viết tay, con dấu, ảnh màn hình | Model nào đọc ảnh |
| P4 | Một request có 1, 4, 8 ảnh | Số trang gộp mỗi lời gọi |
| P5 | 2, 4, 8 request đồng thời | Mức song song, ngưỡng 429 |
| P6 | `json_schema` với schema lồng nhau | Cách trích dữ liệu từ ảnh |
| P7 | Lặp cùng prompt dài hai lần, xem `usage` | Có cache hay không |
| P8 | Suy luận tắt, medium, xhigh trên cùng một câu hỏi quy chế | Mặc định suy luận |

Ảnh thử phải do đội tự tạo, không dùng ảnh của task public, để tránh tinh chỉnh theo đề.

## 7. Sự cố 429 ngày 2026-12-22 và bài học cho harness

**Chuyện gì xảy ra.** Lượt chạy đầu của X1 gửi 6 request song song, retry sau 2 giây. Kết quả: 18 request thành công, 302 request bị 429 trong 28 giây.

**Đo được (OBSERVED):**

| Điều | Số đo | Độ chắc |
|---|---|---|
| Giới hạn tốc độ | 9 request được nhận, sau đó 429 cho tới đầu phút đồng hồ kế tiếp | Thấy ở 2 phút liên tiếp, cả hai đều đúng 9 |
| Phạm vi | Chung cả key: ở phút thứ hai, 9 request gồm cả ba model | 1 phút |
| Nội dung lỗi | `code IDG_00000429`, `Rate limit exceeded`, `PolicyViolationError`, trả về sau khoảng 0,05 giây | 302 lần |
| Header quota, `Retry-After` | Phản hồi 200 không có. Header của phản hồi 429 chưa được lưu ở lượt đầu | Client mới có lưu |
| `usage` | Có đủ ở mọi phản hồi 200; không có ở 429 | 28 và 302 lần |
| Token chèn ngầm | Câu hỏi vài từ vẫn tốn 102-107 token đầu vào | 3 model |

**Chưa biết (UNKNOWN):** request bị 429 có bị trừ quota hay không. Tài liệu không nói, header không cho biết. Chỉ số liệu quota phía BTC mới trả lời được.

**Lỗi của phía mình:**

1. Chạy song song trước khi biết giới hạn tốc độ.
2. Retry sau 2 giây trong khi cửa sổ chặn dài tới một phút, nên retry chỉ tạo thêm 429.
3. Không có ngắt mạch: 292 request bị chặn trong cùng một phút mà vẫn gửi tiếp.
4. Sổ trộn ước lượng với usage thật thành một con số.

**Đã sửa** trong `experiments/phase2/common/limiter.py` và `gw.py`:

- Mỗi lúc một request, cách nhau 8 giây; bị 429 thì giãn gấp đôi, 10 lần thành công liền thì rút 10%, không dưới 7 giây.
- Chờ tăng dần có nhiễu; có `Retry-After` thì theo `Retry-After`.
- Tối đa 3 lần thử. 3 lỗi liên tiếp thì ngắt cả lượt chạy, tiến trình mới cũng phải đợi 120 giây.
- Sổ tách `confirmed_usage`, `estimated_uncertain_usage`, `rejected_requests`. Trần ngân sách so với tổng hai số đầu.

Kiểm tra: 12 phép thử với gateway giả đều đạt. Sau đó 3 request thật, 3 lần 200, không có 429. Ba request là quá ít để nói nhịp này ổn định lâu dài.

**Hệ quả cho harness thi đấu** (tính toán từ mức 9 request mỗi phút, chưa đo trong Harbor):

| Số task song song | Số lời gọi model tối đa cho mỗi task trong 600 giây |
|---|---|
| 1 | 90 |
| 2 (mặc định của kit) | 45 |
| 4 (ví dụ trong README kit) | 22 |

Nếu mức này cũng áp dụng khi chấm thì số lời gọi là tài nguyên khan hiếm ngang với token:

- Bộ giữ nhịp phải dùng chung cho mọi task trong tiến trình, không phải mỗi task một bộ.
- Tắt retry ngầm của SDK openai (`max_retries=0`) để chỉ có một nơi quyết định gửi lại.
- Thời gian chờ phải trừ vào 600 giây của task; gần hết giờ thì ghi kết quả đang có thay vì chờ tiếp.
- Khi ngắt mạch, để `RateLimitError` nổi lên đúng tên lớp để Harbor chạy lại lượt đó.
- Gộp nhiều việc vào một lời gọi (nhiều ảnh, nhiều lệnh) có thêm lý do ngoài token. X6 cần đo điều này.
