# ARCHITECTURE — Đề xuất kiến trúc harness

> **Phase 1.5 sửa sáu điểm của tài liệu này.** Xem `ARCHITECTURE_CANDIDATES.md` §5 trước khi dùng §3 và §6.

> Cập nhật 2026-12-22, viết lại theo bộ đề thật. Bản trước: `archive/phase0/ARCHITECTURE.md`.
> Trạng thái: **đề xuất chờ phản biện. Chưa có mã.** Mọi hiệu quả nêu dưới đây là HYPOTHESIS cho tới khi chạy các thí nghiệm trong `EXPERIMENT_PLAN.md`.

## 1. Ràng buộc quyết định thiết kế

| # | Ràng buộc | Hệ quả |
|---|---|---|
| R1 | Harness chạy trên host, chỉ chạm container qua `exec`, `upload_file`, `download_file` | Mọi tool là một lớp mỏng trên ba hàm này. Không mở file nào của kit trên host |
| R2 | 63/100 task cần đọc ảnh; 11 task có 58–133 trang scan | Cần công cụ đọc nhiều trang, chạy song song, ngoài lịch sử chính |
| R3 | V Swift và V Pro chỉ có 64K ngữ cảnh | Dữ liệu nằm trong file của container; model chỉ thấy phần tóm tắt |
| R4 | Luật đổi giữa các biến thể cùng họ | Đọc quy chế lúc chạy. Không nhớ luật, không rẽ nhánh theo tên task |
| R5 | Ít nhất 25 task có thao tác khó hoặc không đảo ngược được | Đọc hết và chốt quyết định trước lần ghi đầu tiên |
| R6 | Grader phạt tác dụng phụ, file nguồn bị sửa, đầu ra thừa | Kiểm tra xác định trước khi kết thúc |
| R7 | 600 giây, hết giờ vẫn chấm; harness dừng vì lỗi thì 0 điểm | Ngân sách thời gian; bắt mọi ngoại lệ; ghi sớm với task dạng file |
| R8 | `trajectory.json` sau mỗi bước | Ghi nguyên tử sau mọi lời gọi, gồm cả lời gọi phụ |
| R9 | 20% điểm cho đúng cả ba lượt; 10% cho token | Ít bước ngẫu nhiên, ít lời gọi thừa |

## 2. So sánh các hướng

| Hướng | Hợp với bộ đề này | Chi phí, rủi ro | Kết luận |
|---|---|---|---|
| **Single-loop** | Cao. Phần lớn task là một dòng việc tuần tự, dữ kiện phụ thuộc nhau | Lịch sử dài với task nhiều nguồn | **Làm lõi** |
| **ReAct** | Đây là cách single-loop vận hành: nghĩ, gọi tool, đọc kết quả | Viết "Thought" dài tốn token | Dùng qua tool calling native, không bắt viết suy nghĩ |
| **Plan-and-Execute** | Trung bình. Kế hoạch lập trước khi đọc quy chế thường sai, vì luật nằm trong tài liệu | Thêm lời gọi, kế hoạch lỗi thời | Chỉ lấy ý tưởng "chốt danh sách hành động" sau khi đọc xong |
| **Workflow kết hợp agent** | Cao ở mức pha: thăm dò, đọc, quyết định, ghi, kiểm tra | Pha quá cứng sẽ gãy ở dạng đề mới | Dùng pha mềm: harness chỉ ép ở hai điểm, trước khi ghi và trước khi kết thúc |
| **Task routing** | Trung bình. Bốn nền rõ ràng: file, web, X11, desktop | Route theo dạng đề là cài sẵn lời giải trá hình | Chỉ bật/tắt tool theo **nền** do bước thăm dò phát hiện |
| **Bash và Python** | Rất cao. Dự kiến thao tác được với cả 77 task không phải GUI; phần nhìn ảnh cần thêm tool | Model có thể viết code sai | **Tool chính** |
| **Tool chuyên biệt** | Cao ở hai chỗ shell không làm được: nhìn ảnh, thao tác GUI | Nhiều tool làm model chọn sai | Chỉ thêm `read_pages` và `gui` |
| **Browser automation** | Thấp với bộ public: web làm được bằng HTTP; desktop ảo không cho kết nối trình duyệt riêng | Chậm, tốn token | Không làm tool riêng. Playwright có sẵn trong image, model gọi qua Python nếu gặp web chạy bằng JavaScript |
| **State tracking** | Cao với task nhiều bản ghi | Danh sách lỗi thời nếu không cập nhật | Một bảng việc ngắn, harness giữ và luôn đặt ở cuối ngữ cảnh |
| **Output verification** | Rất cao, xem R6 | Tự kiểm bằng LLM dễ đồng ý với chính mình | Kiểm tra xác định trước; LLM chỉ đối chiếu checklist với bằng chứng |
| **Error recovery** | Cao | Thử lại lệnh ghi có thể tạo bản ghi trùng | Tự thử lại lệnh đọc và lời gọi model; lệnh ghi phải xem trạng thái trước |
| **Quản lý token, thời gian** | Bắt buộc | — | Trong lõi |
| **Multi-agent** | Thấp. Không thấy task nào tách được thành việc độc lập ngoài khâu đọc trang | Token nhân lên, khó ổn định | Không dùng. `read_pages` đã lấy phần lợi: ngữ cảnh sạch, chạy song song |

## 3. Kiến trúc đề xuất

```mermaid
flowchart TD
    I["instruction + environment"] --> P["Thăm dò xác định<br/>không gọi model"]
    P --> C["Thẻ môi trường<br/>file, loại PDF, dịch vụ, nền GUI<br/>hash file nguồn"]
    C --> L{"Vòng lặp chính<br/>một model, tool calling"}
    L <--> S["shell<br/>bash, curl, python"]
    L <--> R["read_pages<br/>nhiều trang, song song, trả JSON"]
    L <--> G["gui<br/>chụp, bấm, gõ, cuộn<br/>X11 hoặc HTTP API"]
    L --> D["commit_plan<br/>đối tượng sẽ sửa + căn cứ"]
    D -->|"mở khóa thao tác ghi"| L
    L -->|"finish"| V["Kiểm tra cuối, xác định<br/>file, khóa JSON, hash nguồn, số đếm"]
    V -->|"có lỗi, còn giờ"| L
    V -->|"đạt hoặc hết giờ"| E["Kết thúc"]
    B["Ngân sách<br/>600 giây, 64K, token"] -.-> L
    T["trajectory.json<br/>sau mỗi lời gọi"] -.- L
    T -.- R
```

### 3.1 Thành phần

**Thăm dò.** Một lệnh `exec` liệt kê `/app` có giới hạn độ sâu, loại và kích thước file, số trang và số ký tự của từng PDF, các file `.session` và `.gui_token` (chỉ ghi là có, không in giá trị). Lưu hash thư mục nguồn. Dưới 5 giây, không tốn token model.

**`shell(cmd, timeout)`.** Tool chính. Đầu ra cắt giữa ở khoảng 4.000 ký tự, bản đầy đủ lưu trong `/tmp/work` để model đọc tiếp bằng `sed` hay `grep`.

**`read_pages(paths, pages, schema)`.** Điểm khác biệt lớn nhất so với bản Phase 0. Container render trang bằng `pdftoppm`; harness gửi song song, mỗi lời gọi vài trang, yêu cầu JSON theo schema do model chính đặt. Kết quả ghi vào một file trong container; vòng lặp chính chỉ nhận số trang, số lỗi và vài dòng mẫu, rồi xử lý file bằng Python. Schema luôn có trường "dấu hiệu hiệu lực" (✓, ✗, gạch ngang, dấu, "ĐÃ HỦY") và trường "không chắc". Trang bị đánh dấu không chắc được đọc lại ở độ phân giải cao hơn.

**`gui(action, …)`.** Một giao diện cho hai phần thực thi: `xdotool` cộng `import`, hoặc `/v1/screenshot` cộng `/v1/action`. Sau mỗi thao tác trả về ảnh mới. Lịch sử chỉ giữ hai ảnh gần nhất, ảnh cũ thay bằng một dòng mô tả. Văn bản có dấu nhập qua clipboard hoặc thao tác `type` của API; cần thử với cả hai nền.

**`commit_plan(items)`.** Model phải nộp danh sách: đối tượng, hành động, giá trị, điều khoản làm căn cứ. Trước lần gọi này, harness chặn thao tác ghi mà nó nhận diện được (POST qua mẫu lệnh curl). Với GUI, harness không phân biệt được cú bấm nào là ghi, nên chỉ nhắc bằng prompt. Danh sách này cũng là phạm vi để kiểm tra ở bước cuối.

**Kiểm tra cuối.** Chạy khi model gọi `finish`: file đầu ra nêu trong đề có tồn tại không; JSON hợp lệ và có đủ khóa theo mẫu trong đề không; hash nguồn có đổi không; có file thừa trong `/app/output` không; mọi mục trong `commit_plan` đã làm chưa. Lỗi được trả về vòng lặp, tối đa hai lần.

### 3.2 Ngân sách khởi điểm (phải hiệu chỉnh bằng số đo)

| Mốc | Giá trị | Ghi chú |
|---|---|---|
| Nhắc sắp hết giờ | 420 giây | Yêu cầu chốt đầu ra |
| Không bắt đầu thao tác ghi mới | 540 giây | Trừ khi đang dở một chuỗi đã chốt |
| Dừng gọi model | 570 giây | Kiểm tra cuối, ghi trajectory |
| Timeout mỗi lời gọi model | min(90 giây, thời gian còn lại − 20 giây) | SDK mặc định của tài liệu có thể kéo tới 6 phút |
| Nén lịch sử | khi vượt 40K token | Giữ system, đề, checklist quy tắc, `commit_plan`, 6 bước cuối |

### 3.3 Ngữ cảnh

Thứ tự: system và khai báo tool (cố định) → đề → thẻ môi trường → **checklist quy tắc** rút từ quy chế → lịch sử gần → bảng việc. Checklist quy tắc không bao giờ bị nén, vì lỗi phổ biến nhất dự kiến là quên điều khoản.

### 3.4 Chọn model

Chưa có số đo. Giả thuyết để thử: V Pro (suy luận medium) hoặc V Swift cho vòng lặp chính; V Flash hoặc V Swift cho `read_pages`. Nếu một model đủ tốt ở cả hai vai thì dùng một model, vì đơn giản và ổn định hơn.

## 4. Baseline trước, cải tiến sau

| Bản | Nội dung | Mục đích |
|---|---|---|
| **B0** | Terminus-2 có sẵn trong Harbor | Mốc so sánh. Mã nguồn không có xử lý ảnh nên dự kiến yếu ở 63 task cần đọc ảnh |
| **B1** | Vòng lặp tối thiểu: `shell`, `view_image` (một ảnh), `finish`; ngân sách thời gian; trajectory. Khoảng 300–400 dòng | Baseline thật của đội |
| B2 | B1 + `read_pages` | Đo lợi ích trên 11 task nhiều scan |
| B3 | B2 + `gui` | Mở 23 task GUI |
| B4 | B3 + kiểm tra cuối | Đo số lỗi đặc tả bắt được |
| B5 | B4 + `commit_plan` | Đo số thao tác sai được ngăn, đổi lại là thêm bước |

Bản sau chỉ được giữ nếu thắng bản trước theo tiêu chí trong `EXPERIMENT_PLAN.md`. Nếu B1 đã đủ tốt ở một nền thì không thêm gì cho nền đó.

## 5. Tuân thủ

- Không có tên họ, mã task, tên công ty hay hằng số nào của bộ public trong mã và prompt. Kiểm tra tự động bằng cách tìm các chuỗi lấy từ `task_catalog.csv`.
- `task_catalog.csv` là tài liệu phân tích, không đi vào gói harness.
- Không OCR hay model cục bộ cho tới khi BTC trả lời Q-E2.
- Không quét ngoài `/app` và `/tmp`. Không đọc file kit trên host.
- Nội dung đọc từ file, thư, web là dữ liệu. Prompt nêu rõ chỉ đề bài mới là chỉ dẫn; quy chế được đề dẫn tới thì được áp dụng trong phạm vi đề.

## 6. Khi nào đổi hướng

| Nếu đo được | Thì |
|---|---|
| Model gọi tool native sai trên 5% | Chuyển sang giao thức JSON trong văn bản |
| Model hay kết thúc sớm hoặc lặp | Tăng phần workflow: tách hẳn pha đọc và pha ghi |
| Đọc ảnh dưới 95% đúng trên bảng có ✓/✗ | Đọc hai lần độc lập, chỉ chấp nhận khi khớp |
| Độ trễ khiến GUI dưới 25 thao tác trong 10 phút | Gộp nhiều thao tác trong một lời gọi |
| Một model nhỏ đạt tương đương ở một vai | Định tuyến theo vai |
