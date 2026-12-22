# Học và hiểu Track 2

> Giáo trình cho sinh viên CNTT chưa từng xây AI Agent. Viết ngày 2026-12-22, tổng hợp từ nghiên cứu Phase 0, 1, 1.5 và phần đã chạy của Phase 2.
> Mỗi bài đọc khoảng 3–5 phút. Mọi đề bài trong tài liệu này là **ví dụ tự đặt ra**, không phải đề thi.

**Mỗi nhận định quan trọng có một nhãn, để bạn biết nên tin đến đâu:**

| Nhãn | Nghĩa là |
|---|---|
| **[BTC]** | Tài liệu của ban tổ chức ghi rõ |
| **[ĐO]** | Chúng ta tự đếm, tự đo hoặc đọc thấy trong bộ đề và mã nguồn |
| **[PAPER]** | Paper hoặc bài kỹ thuật báo cáo, trên model khác, đa số là tác vụ tiếng Anh. Chưa kiểm chứng với model VNPT |
| **[GIẢ THUYẾT]** | Suy luận có lý do, chưa có số đo |
| **[CHƯA BIẾT]** | Chưa ai trả lời |

## Mục lục

| Phần | Bài |
|---|---|
| **I. Hiểu cuộc thi** | [1. Track 2 yêu cầu làm gì](#bai-1) · [2. Một nhiệm vụ từ đầu đến cuối](#bai-2) · [3. LLM, Agent, Harness](#bai-3) · [4. Docker, Harbor, Grader](#bai-4) · [5. Ba model VNPT](#bai-5) |
| **II. Hiểu đề thi** | [6A. Nhóm 1–3](#bai-6a) · [6B. Nhóm 4–6](#bai-6b) |
| **III. Hiểu cách xây agent** | [7. Agent dùng công cụ thế nào](#bai-7) · [8. Các phương pháp hiện nay](#bai-8) · [9A. ReAct và Plan-and-Execute](#bai-9a) · [9B. Rule Engine](#bai-9b) · [9C. Operation Merging và Model Routing](#bai-9c) |
| **IV. Giới hạn và bằng chứng** | [10. Context, token, số request](#bai-10) · [11. Lỗi 429](#bai-11) · [12A. Paper nói gì về độ tin cậy](#bai-12a) · [12B. Paper nói gì về đọc ảnh và thao tác](#bai-12b) |
| **V. Ra quyết định** | [13. Các phương án kiến trúc](#bai-13) · [14. Nên học theo thứ tự nào](#bai-14) · [15. Câu hỏi còn bỏ ngỏ](#bai-15) |
| **Tra cứu** | [Bảng từ](#bang-tu) · [Dự án đang ở đâu](#trang-thai) |

---

# Phần I. Hiểu cuộc thi

<a id="bai-1"></a>
## Bài 1. Track 2 thực chất yêu cầu làm gì?

*Khoảng 3 phút*

**Bạn không phải tạo ra model AI.** Ban tổ chức đã đưa sẵn ba model. Bạn cũng không phải giải đề bằng tay.

Thứ bạn nộp là **một chương trình Python điều khiển model**. Chương trình nhận một đề bài tiếng Việt, tự làm việc trong một máy tính ảo, và để lại kết quả đúng. Chương trình đó gọi là **harness**.

Hãy hình dung bạn tuyển một nhân viên rất thông minh nhưng bị nhốt trong phòng kín: chỉ đọc và viết được giấy, không có tay, không nhớ gì sau mỗi lần trao đổi. Harness là người trợ lý đứng ngoài cửa: đưa tài liệu vào, đọc tờ giấy "hãy mở file này", đi mở thật, rồi mang kết quả trở lại.

```mermaid
flowchart LR
    A["Đề bài<br/>tiếng Việt"] --> B["Harness<br/>BẠN VIẾT PHẦN NÀY"]
    B <--> C["Model VNPT<br/>có sẵn"]
    B <--> D["Máy ảo của đề<br/>file, web, màn hình"]
    D --> E["Kết quả để lại"]
    E --> F["Bộ chấm<br/>của BTC"]
```

### Hai vòng thi

| | Vòng 1 | Vòng 2 |
|---|---|---|
| Đề | 100 đề công khai | Bộ đề kín: biến thể mới của dạng cũ **và** dạng hoàn toàn mới |
| Ai chạy | Đội tự chạy, nộp kết quả | BTC chạy harness của đội, mỗi đề 3 lượt |
| Cách tính | 100% độ chính xác, không quyết định giải | 70% chính xác, 20% ổn định, 10% tiết kiệm token |

Toàn bộ bảng trên là **[BTC]**. "Ổn định" nghĩa là đúng **cả ba lượt**.

### Vì sao vòng 2 đổi hẳn cách làm?

Vì đề kín có dạng chưa ai thấy, học thuộc 100 đề công khai là vô ích. Hơn nữa, **cài sẵn lời giải cho từng đề là bị loại** **[BTC]**. Harness phải giỏi *cách làm việc*, không phải giỏi *những đề này*.

Phần 20% ổn định cũng khắc nghiệt hơn vẻ ngoài. Nếu mỗi lượt có xác suất đúng là p và các lượt độc lập, xác suất đúng cả ba là p × p × p:

| Đúng một lượt | Đúng cả ba lượt |
|---|---|
| 70% | 34% |
| 80% | 51% |
| 90% | 73% |
| 95% | 86% |

### Những việc bị cấm **[BTC]**

- Dùng model ngoài danh sách, hoặc truy cập mạng ngoài phạm vi.
- Đổi giới hạn thời gian hay cấu hình chuẩn.
- Đọc hoặc can thiệp bộ chấm.
- Cài sẵn lời giải cho từng nhiệm vụ.

### Lịch **[BTC]**

```mermaid
flowchart LR
    A["22/12<br/>Mở cuộc thi"] --> B["30/12<br/>Đóng cổng<br/>vòng 1"] --> C["31/12<br/>Nhận gói Docker<br/>vòng 2"] --> D["01/01<br/>BTC chạy<br/>bộ đề kín"] --> E["04/01<br/>Công bố"] --> F["07/01<br/>Chung kết"]
```

Trang thể lệ ghi ngày chung kết không thống nhất: có chỗ ghi 30/12/2026.

> **Nhớ một câu:** Track 2 là cuộc thi viết *người điều khiển* cho AI, không phải cuộc thi tạo AI.

<details><summary>Tự kiểm tra: harness đúng 80% mỗi lượt thì được bao nhiêu phần của 20% điểm ổn định?</summary>

Khoảng một nửa. 0,8 × 0,8 × 0,8 = 0,51. Đây là lý do "gần đúng" chưa đủ, và phải làm cho kết quả lặp lại được.
</details>

---

<a id="bai-2"></a>
## Bài 2. Một nhiệm vụ từ đầu đến cuối

*Khoảng 3 phút*

Đây là đề **tự đặt ra**, nhưng có đủ các bẫy hay gặp trong bộ đề thật.

> **Đề giả lập.** Phòng Đào tạo nhận 4 đơn xin hoàn phí hội thảo. Quy chế nằm trong một file PDF scan. Trạng thái đơn nằm trên trang web nội bộ. Hãy duyệt hoặc từ chối từng đơn trên web, rồi ghi kết quả vào `answer.json`.

**Quy chế (sau khi đọc bản scan):**

1. Nộp trong 5 ngày **làm việc**, tính từ ngày sau khi hội thảo kết thúc.
2. Tối đa 2.000.000 đồng. Đúng bằng mức này vẫn được.
3. Hóa đơn phải có dấu tích ở cột "Đã xác nhận".
4. Vi phạm nhiều điều thì chỉ ghi một lý do, ưu tiên: quá hạn, thiếu hóa đơn, vượt mức.

**Bảng hóa đơn, cũng là ảnh scan:**

```
┌───────────────────────────────────────────────┐
│  BẢNG KÊ HÓA ĐƠN              (ảnh scan)      │
├────────┬─────────────┬────────────┬───────────┤
│ Mã đơn │ Số tiền     │ Ngày nộp   │ Xác nhận  │
├────────┼─────────────┼────────────┼───────────┤
│ HP-01  │ 1.500.000   │ 10/12/2026 │   [✓]     │
│ HP-02  │ 2.000.000   │ 04/12/2026 │   [✓]     │
│ HP-03  │ 2.500.000   │ 11/12/2026 │   [✓]     │
│ HP-04  │   900.000   │ 08/12/2026 │   [✗]     │
└────────┴─────────────┴────────────┴───────────┘
   Hội thảo kết thúc thứ Năm, 03/12/2026
```

### Đáp án và cái bẫy ở mỗi dòng

| Đơn | Kết quả | Bẫy |
|---|---|---|
| HP-01 | Duyệt | Ngày làm việc thứ 5 vẫn đúng hạn. Ai đếm ngày lịch sẽ ra 7 và từ chối nhầm |
| HP-02 | Duyệt | Đúng bằng ngưỡng. Viết nhầm `>=` thay cho `>` là sai |
| HP-03 | Từ chối: quá hạn | Vi phạm hai điều. Ghi "vượt mức" là sai, vì quá hạn được ưu tiên |
| HP-04 | Từ chối: thiếu hóa đơn | Đọc nhầm ✗ thành ✓ là duyệt sai |

### Agent làm từng bước

```mermaid
sequenceDiagram
    participant H as Harness
    participant M as Model
    participant C as Máy ảo
    H->>M: Đề bài + danh sách công cụ
    M-->>H: Liệt kê file trong /app
    H->>C: chạy lệnh
    C-->>H: quy_che.pdf, hoa_don.png
    H->>M: Kết quả liệt kê
    M-->>H: Cho xem hai file này
    H->>C: lấy ảnh các trang
    H->>M: Ảnh quy chế và bảng kê
    M-->>H: Viết mã xét 4 đơn, chạy thử
    H->>C: chạy mã
    C-->>H: 2 duyệt, 2 từ chối
    H->>M: Kết quả
    M-->>H: Cập nhật web, ghi answer.json
    H->>C: ghi thay đổi
    M-->>H: Xong
    Note over C: Hết phiên. Bộ chấm xem trạng thái cuối
```

Có ba giai đoạn: **đọc**, **quyết định**, **ghi**. Đọc sai thì đọc lại được. Ghi sai, chẳng hạn gửi một email hay chốt một phiếu, thường không rút lại được. Vì vậy nguyên tắc quan trọng là *đọc xong hết rồi mới ghi*.

### Bộ chấm nhìn gì?

Nó **không đọc** lời model nói. Nó xem `answer.json`, xem trạng thái trên web, và xem có thứ gì bị sửa ngoài phạm vi không. Duyệt đúng cả 4 đơn nhưng lỡ sửa một đơn thứ 5 vẫn có thể trượt.

> **Nhớ một câu:** phép tính thì dễ; mất điểm vì sót một điều khoản, nhầm thứ tự ưu tiên, hoặc bấm trước khi đọc xong.

---

<a id="bai-3"></a>
## Bài 3. LLM, AI Agent và Agent Harness khác nhau thế nào?

*Khoảng 3 phút*

| | LLM (model ngôn ngữ) | AI Agent | Agent Harness |
|---|---|---|---|
| **Là gì** | Hàm nhận văn bản, trả văn bản | LLM được phép hành động nhiều bước để đạt mục tiêu | Phần mềm bao quanh LLM để nó hành động được |
| **Ví như** | Bộ não | Nhân viên đang làm việc | Bàn làm việc, dụng cụ, quy trình, đồng hồ |
| **Tự mở file được không** | Không | Có, nhờ harness | Chính nó mở file |
| **Có nhớ không** | Không nhớ gì giữa hai lần gọi | Nhớ, nhờ harness gửi lại lịch sử | Chính nó giữ lịch sử |
| **Trong cuộc thi** | V Flash, V Swift, V Pro | Thứ xuất hiện khi chạy | **Phần bạn viết và nộp** |

Công thức dễ nhớ: **Agent = LLM + Harness**.

```mermaid
flowchart TB
    subgraph AG["AI Agent"]
        direction LR
        L["LLM<br/>suy nghĩ, chọn bước tiếp"]
        subgraph HA["Harness"]
            T["Công cụ"]
            K["Lịch sử, trí nhớ"]
            N["Ngân sách<br/>giờ, token, request"]
            V["Kiểm tra kết quả"]
        end
        L <--> HA
    end
    AG <--> E["Môi trường: file, web, màn hình"]
```

### Harness làm những việc gì?

1. **Đưa công cụ** cho model: chạy lệnh, xem ảnh, bấm chuột.
2. **Giữ lịch sử** và quyết định gửi lại phần nào.
3. **Canh giờ, token, số request.**
4. **Xử lý lỗi:** lệnh treo, mạng đứt, model trả lời sai định dạng.
5. **Kiểm tra** trước khi ghi và trước khi nộp.
6. **Ghi nhật ký.** Trong cuộc thi, file `trajectory.json` phải được ghi sau mỗi bước; thiếu file là lượt chạy không hợp lệ **[BTC]**.

### Harness có thật sự quan trọng không?

Có, theo bằng chứng bên ngoài. Hai nhóm giữ nguyên model và chỉ đổi harness: điểm trên bộ thử Terminal-Bench 2.0 tăng từ 52,8 lên 66,5, và từ 69,7 lên 77,0 **[PAPER]**. Con số này không dự báo được điểm của ta, vì họ dùng model khác. Nhưng nó cho thấy phần bạn viết có trọng lượng thật.

> **Nhớ một câu:** LLM quyết định *nên làm gì*, harness quyết định *làm được gì và làm an toàn đến đâu*.

<details><summary>Tự kiểm tra: "model quên mất điều khoản số 3" là lỗi của ai?</summary>

Thường là cả hai. Model không có trí nhớ riêng; nó chỉ thấy những gì harness gửi trong lần gọi đó. Nếu harness đã cắt mất điều khoản 3 thì model không thể nhớ.
</details>

---

<a id="bai-4"></a>
## Bài 4. Docker, Harbor và Grader có vai trò gì?

*Khoảng 3 phút*

### Docker: căn phòng dùng một lần

**Là gì.** Phần mềm tạo ra các "máy tính nhỏ" tách biệt trên máy của bạn, gọi là *container*. Bản khuôn để tạo container gọi là *image*.

**Hoạt động.** Mỗi đề có một image chứa sẵn file, web nội bộ, màn hình ảo. Bắt đầu chạy thì tạo container mới tinh, xong thì bỏ đi.

**Ích gì.** Ai chạy cũng có cùng điểm xuất phát, và agent có lỡ xóa nhầm file cũng không ảnh hưởng máy thật.

### Harbor: người tổ chức buổi thi

**Là gì.** Phần mềm mã nguồn mở để chạy và chấm agent. Bộ công cụ của BTC dùng đúng bản 0.27.0 **[BTC]**.

**Hoạt động.** Dựng container, gọi harness của bạn, bấm giờ 600 giây, thu kết quả, gọi bộ chấm.

**Ích gì.** Bạn chỉ cần viết một lớp Python đúng khuôn; Harbor lo phần còn lại.

### Grader: giám khảo

**Là gì.** Đoạn chương trình so kết quả với đáp án.

**Hoạt động.** Nó chạy trong **container riêng, không có mạng**, chỉ thấy những gì được thu lại. 100 đề công khai **không** kèm bộ chấm; chỉ 6 đề ví dụ có **[BTC]**.

```mermaid
flowchart LR
    subgraph HOST["Máy chủ chạy thi"]
        HB["Harbor"] --> HN["Harness của bạn"]
    end
    subgraph C1["Container của đề"]
        F["File, web, màn hình ảo"]
    end
    subgraph C2["Container chấm"]
        G["Grader<br/>không có mạng"]
    end
    HN -- "chạy lệnh, gửi file, lấy file" --> F
    HN -- "gọi model" --> GW["Gateway VNPT"]
    F -- "Harbor thu kết quả" --> G
    G --> S["Điểm"]
```

### Điểm dễ nhầm nhất

Harness chạy **bên ngoài** container của đề, không phải bên trong. Nó chỉ được chạm vào container qua ba hàm: chạy lệnh, gửi file lên, lấy file xuống **[BTC]**.

Vì chạy bên ngoài, harness về mặt kỹ thuật có thể mở thư mục đề thi trên máy. **Làm vậy là vi phạm.** Mã của ta phải tự giữ ranh giới này.

### Grader kiểm tra hai kiểu

| Kiểu | Hỏi | Ví dụ |
|---|---|---|
| Kiểm tra kết quả | Có đúng đáp án không? | Đơn HP-03 có lý do "quá hạn" |
| Điều kiện chặn | Có làm hỏng gì không? | File gốc còn nguyên, không có email thừa |

Trong 6 bộ chấm mẫu, mọi tiêu chí kết quả đều được đánh dấu bắt buộc **[ĐO]**. Nên ta tạm coi **sai một chi tiết là mất cả đề** **[GIẢ THUYẾT]**. BTC chưa nói có điểm một phần hay không **[CHƯA BIẾT]**.

### Hết 10 phút thì sao?

Vẫn được chấm theo trạng thái lúc dừng **[BTC]**. Với đề ghi file, nên ghi sớm một bản kết quả tạm. Với đề có thao tác không rút lại được, làm dở có thể tệ như làm sai.

> **Nhớ một câu:** Docker là phòng thi, Harbor là giám thị, Grader là giám khảo, còn harness là thí sinh ngồi ngoài phòng và làm việc qua điều khiển từ xa.

---

<a id="bai-5"></a>
## Bài 5. Ba model VNPT được sử dụng ra sao?

*Khoảng 3 phút*

Harness gửi yêu cầu qua mạng tới **gateway** của VNPT, tức cổng tiếp nhận chung. Cả ba model dùng chung một địa chỉ, chỉ khác tên model.

| | V Flash | V Swift | V Pro |
|---|---|---|---|
| BTC khuyên dùng cho | Lập trình, việc đơn giản | Phần lớn công việc | Việc phức tạp, chuỗi thao tác dài |
| Đọc được mỗi lần | 128 nghìn token | 64 nghìn token | 64 nghìn token |
| Nhìn ảnh, gọi công cụ | Có | Có | Có |
| Chế độ suy luận | Bật, tắt | Bật, tắt | Ba mức: thấp, vừa, rất cao |

Toàn bộ bảng là **[BTC]**. **Token** là mẩu chữ nhỏ mà model đọc; một ảnh tốn khoảng 1 token cho mỗi 1.024 điểm ảnh **[BTC]**.

Chú ý điều ngược đời: model mạnh nhất lại **đọc được ít hơn** Flash một nửa.

### Một lời gọi trông thế nào?

```python
from openai import OpenAI          # gateway nói cùng "ngôn ngữ" với thư viện này

client = OpenAI(base_url=DIA_CHI_GATEWAY, api_key=KEY)   # lấy từ cấu hình, không viết cứng
tra_loi = client.chat.completions.create(
    model="vnptai-hackathon-2026/v-flash",
    messages=[{"role": "user", "content": "17 + 25 bằng mấy?"}],
    max_tokens=100,                # giới hạn độ dài câu trả lời
)
print(tra_loi.choices[0].message.content)   # câu trả lời
print(tra_loi.usage.total_tokens)           # số token đã dùng
```

Mỗi lời gọi là độc lập: lần sau model không nhớ lần trước, trừ khi bạn gửi lại.

### Ta đã đo được gì? **[ĐO]**

| Quan sát | Số liệu | Cách hiểu đúng |
|---|---|---|
| Câu hỏi vài từ vẫn tốn khoảng 100 token đầu vào | 102–107 token, cả ba model | Có vẻ gateway tự chèn lời dẫn. Thêm lời dẫn của mình **không** làm phần này mất đi (thử trên Swift và Pro) |
| Hỏi "17 + 25", không suy luận | Flash và Pro trả lời 42; Swift tự giới thiệu bản thân rồi hết chỗ | **Một lần thử**, không kết luận Swift kém |
| Bật suy luận ở Swift | Hết 1.024 token mà chưa có câu trả lời | Bật suy luận thì phải cho nhiều chỗ hơn |
| Gateway báo số token | Có ở mọi lời gọi thành công | Đếm chi phí được |

Thí nghiệm so sánh ba model, tên là X1, dự kiến 153 lời gọi và mới xong 12 thì phải dừng (xem [bài 11](#bai-11)). **Hiện chưa có căn cứ để nói model nào giỏi việc nào.**

### Suy luận là gì, khi nào nên bật?

Là chế độ cho model "nháp" trước khi trả lời. Nó tốn thêm token và thời gian. Dự kiến của ta **[GIẢ THUYẾT]**: bật khi đọc quy chế khó hoặc viết mã luật; tắt khi chỉ chép số từ ảnh.

> **Nhớ một câu:** ta biết ba model *có thể* làm gì theo tài liệu, nhưng chưa biết chúng *làm tốt đến đâu*.

---

# Phần II. Hiểu đề thi

<a id="bai-6a"></a>
## Bài 6A. Sáu nhóm đề thi: nhóm 1 đến 3

*Khoảng 3 phút*

100 đề công khai chia thành 6 nhóm và 37 họ. Họ là nhóm nhỏ các đề giống nhau, chỉ khác số liệu và luật. BTC không đặt tên nhóm; tên dưới đây là cách gọi của ta. Số liệu đều là **[ĐO]**.

| Nhóm | Bản chất | Số đề | Cần nhìn ảnh |
|---|---|---|---|
| 1 | Kho, giá, phiếu chi trên phần mềm quản lý | 17 | 11 |
| 2 | Bảng tính và xét duyệt | 17 | 4 |
| 3 | Vận hành hệ thống file | 17 | 15 |
| 4 | Đọc chứng từ, nhập liệu | 16 | 15 |
| 5 | Quy trình qua nhiều ứng dụng | 16 | 14 |
| 6 | Xét yêu cầu theo quy chế | 17 | 4 |

Chia theo nơi làm việc: 38 đề chỉ có file, 39 đề có web, 23 đề phải nhìn và bấm trên màn hình.

### Nhóm 1. Kho và giá: "con số hôm nay không phải con số hôm đó"

**Ví dụ giả lập.** Tiệm hoa đếm kho tối 30/11 được 48 chậu. Hôm nay 05/12, phần mềm ghi còn 40. Từ 01/12 đến nay đã bán 10 và nhập 5. Cần điều chỉnh bao nhiêu?

```mermaid
flowchart LR
    A["Hôm nay<br/>phần mềm: 40"] -->|"cộng lại 10 đã bán"| B["50"]
    B -->|"trừ đi 5 đã nhập"| C["Tối 30/11<br/>phần mềm: 45"]
    C -->|"đếm thật: 48"| D["Điều chỉnh +3"]
```

- **Bẫy:** lấy 48 − 40 = 8 là sai, vì so hai thời điểm khác nhau.
- **Kỹ năng cần:** lùi số liệu về đúng ngày; hiểu rằng phiếu lập sai chỉ bù được chứ không sửa được.

### Nhóm 2. Bảng tính: "tháng không phải lúc nào cũng bắt đầu từ ngày 1"

**Ví dụ giả lập.** Câu lạc bộ thể thao tính phí tháng 11, kỳ từ 21/10 đến hết 20/11.

| Ngày | Số tiền | Ghi chú | Có tính? |
|---|---|---|---|
| 20/10 | 100.000 | | Không, trước kỳ |
| 21/10 | 200.000 | | Có |
| 15/11 | 300.000 | "nhập nhầm, bỏ dòng này" | Không |
| 20/11 | 150.000 | | Có, ngày cuối kỳ |
| 21/11 | 90.000 | | Không, sau kỳ |

Đáp án: 350.000 đồng.

- **Bẫy:** dòng hủy chỉ được nói bằng lời trong ghi chú, không có cột "trạng thái".
- **Kỹ năng cần:** dùng Python để tính, dùng model để hiểu ghi chú.

### Nhóm 3. Hệ thống file: "đừng tin tên file, đừng quên múi giờ"

**Ví dụ giả lập.** Đếm lỗi của máy chủ trong ngày 10/12 **giờ Việt Nam**. Nhật ký ghi theo giờ quốc tế, chậm hơn Việt Nam 7 tiếng.

| Nhật ký ghi | Giờ Việt Nam | Thuộc ngày 10/12? |
|---|---|---|
| 09/12 18:30 | 10/12 01:30 | Có |
| 10/12 09:00 | 10/12 16:00 | Có |
| 10/12 17:10 | 11/12 00:10 | Không |

- **Bẫy:** lọc theo chữ "10/12" sẽ đếm sót một dòng và đếm thừa một dòng.
- **Khó nhất ở đâu:** nhiều đề kèm hàng chục trang scan, mỗi trang rất ít chữ. Bộ đề có 936 trang scan dồn vào 17 đề; 11 đề nặng nhất có từ 58 đến 133 trang mỗi đề.
- **Kỹ năng cần:** đọc nhiều trang theo lô, không sót trang nào.

> **Nhớ một câu:** phép tính ở ba nhóm này rất đơn giản; cái khó là chọn đúng dữ liệu để đưa vào phép tính.

---

<a id="bai-6b"></a>
## Bài 6B. Sáu nhóm đề thi: nhóm 4 đến 6

*Khoảng 3 phút*

### Nhóm 4. Đọc chứng từ: "nhìn cho đúng"

**Ví dụ giả lập.** Nhập một phiếu thu viết tay vào bảng.

```
┌─────────────────────────────────────────┐
│            PHIẾU THU     Số: 0217       │
│  Người nộp:  Hoàng Minh Khuê            │
│  Số tiền:    1.?00.000 đ   (số bị nhòe) │
│  Bằng chữ:   Một triệu bảy trăm nghìn   │
│  Người nộp ký: ~~~~      Thủ quỹ ký:    │
└─────────────────────────────────────────┘
```

Chữ số nhòe, có thể là 1 hoặc 7. Dòng bằng chữ cho biết là 1.700.000.

- **Bẫy:** đoán theo chữ số nhòe; nhập một phiếu hai lần; tưởng thủ quỹ đã ký.
- **Kỹ năng cần:** dùng hai nguồn trên cùng tờ giấy để kiểm tra nhau.

### Nhóm 5. Nhiều ứng dụng: "làm đúng thứ tự, làm đúng một lần"

**Ví dụ giả lập.** Khách gửi thư đặt 20 áo. Thư thứ hai sửa thành 25 áo. Bảng giá trong máy là bản cũ; bảng giá mới nằm trong một thư nội bộ. Hãy tạo đơn trên web và trả lời khách.

```mermaid
flowchart TD
    A["Thư 1: đặt 20 áo"] --> C{"Thư nào<br/>còn hiệu lực?"}
    B["Thư 2: sửa thành 25"] --> C
    D["Bảng giá cũ"] --> E{"Bảng nào<br/>còn hiệu lực?"}
    F["Thư nội bộ: giá mới"] --> E
    C --> G["Chốt: 25 áo, giá mới"]
    E --> G
    G --> H["Tạo ĐÚNG MỘT đơn"]
    H --> I["Gửi ĐÚNG MỘT thư<br/>trả lời thư 2"]
```

- **Bẫy:** mạng chậm, bấm "Tạo" lần hai thành hai đơn. Gửi thư rồi không rút lại được.
- **Kỹ năng cần:** tìm bản mới nhất, xem lại trạng thái trước khi làm lại. 11 trong 16 đề nhóm này được ta xếp mức rất khó **[GIẢ THUYẾT]**.

### Nhóm 6. Xét theo quy chế: "cùng một đơn, khác quy chế, khác kết quả"

**Ví dụ giả lập.** Đơn hoàn phí của HP-01 ở [bài 2](#bai-2): hội thảo kết thúc 03/12, nộp 10/12.

| | Đề biến thể A | Đề biến thể B |
|---|---|---|
| Quy chế ghi | 5 ngày **làm việc** | 5 ngày **lịch** |
| Hạn cuối | 10/12 | 08/12 |
| Kết quả | Duyệt | Từ chối |

- **Bẫy:** agent "nhớ" luật từ đề trước.
- **Kỹ năng cần:** đọc quy chế ngay lúc làm.

Đây không phải chuyện tưởng tượng. Trong bộ đề thật, các biến thể cùng họ có hạn mức, cách đếm ngày và điều khoản khác nhau **[ĐO]**. Hệ quả rất lớn: **viết sẵn luật theo tên đề vừa sai điểm, vừa vi phạm thể lệ**.

### Rút ra từ cả sáu nhóm

| Phát hiện **[ĐO]** | Nghĩa là harness cần |
|---|---|
| 63/100 đề phải nhìn ảnh | Đường đọc ảnh tốt, không phải tính năng phụ |
| 77/100 đề nhắc tới quy chế hoặc quy định | Cách đọc luật và áp luật chắc chắn |
| Ít nhất 25 đề có thao tác khó rút lại | Kiểm tra trước khi ghi |
| Đề web cho sẵn phiên đăng nhập | Có thể gửi yêu cầu web trực tiếp, không cần mở trình duyệt. Còn chờ BTC xác nhận được phép |

> **Nhớ một câu:** đề thi này chấm sự cẩn thận của một nhân viên văn phòng, không chấm sự thông minh của một nhà toán học.

---

# Phần III. Hiểu cách xây agent

<a id="bai-7"></a>
## Bài 7. Agent dùng công cụ và thao tác với môi trường thế nào?

*Khoảng 3 phút*

### Công cụ (tool) là gì?

Là một hàm mà harness cho model mượn. Model **không tự chạy** hàm. Nó chỉ viết ra: "hãy gọi hàm này với tham số này". Harness đọc, chạy thật, rồi gửi kết quả lại.

```mermaid
sequenceDiagram
    participant M as Model
    participant H as Harness
    participant E as Môi trường
    H->>M: Đề bài + mô tả công cụ "chay_lenh"
    M-->>H: Gọi chay_lenh("ls /app/files")
    Note over H: Kiểm tra: tên đúng? tham số đúng?
    H->>E: Chạy lệnh thật
    E-->>H: quy_che.pdf, don.csv
    H->>M: Kết quả của lệnh
    M-->>H: Bước tiếp theo...
```

Yêu cầu của model là một mẩu JSON:

```json
{"name": "chay_lenh", "arguments": {"lenh": "ls /app/files"}}
```

### Agent nhỏ nhất, chạy được ngay

Đoạn này dùng một "model giả" nên không cần key, không tốn token. Chép vào file rồi chạy thử.

```python
import subprocess, sys

def model_gia(lich_su):
    """Đóng vai LLM: nhìn lịch sử rồi quyết định bước tiếp theo."""
    da_lam = sum(1 for m in lich_su if m["vai"] == "cong_cu")
    kich_ban = [
        {"cong_cu": "chay_lenh", "tham_so": "print(sum([120, 80, 45]))"},
        {"cong_cu": "ket_thuc", "tham_so": "Tổng là 245"},
    ]
    return kich_ban[da_lam]

def chay_lenh(ma):                       # công cụ thật: chạy một đoạn Python
    r = subprocess.run([sys.executable, "-c", ma], capture_output=True, text=True, timeout=10)
    return r.stdout.strip() or r.stderr.strip()

lich_su = [{"vai": "nguoi_dung", "noi_dung": "Cộng 120, 80 và 45"}]
for buoc in range(10):                   # giới hạn số bước, tránh chạy mãi
    y_dinh = model_gia(lich_su)          # 1. model quyết định
    print(f"bước {buoc + 1}:", y_dinh)
    if y_dinh["cong_cu"] == "ket_thuc":
        break
    ket_qua = chay_lenh(y_dinh["tham_so"])                    # 2. harness thực thi
    lich_su.append({"vai": "cong_cu", "noi_dung": ket_qua})   # 3. đưa kết quả trở lại
```

Thay `model_gia` bằng lời gọi tới V Pro là bạn có một agent thật. Mọi agent phức tạp đều mọc ra từ vòng lặp ba bước này.

### Ba kiểu môi trường trong cuộc thi

| Kiểu | Số đề | Agent thao tác bằng | Khó ở chỗ |
|---|---|---|---|
| File | 38 | Lệnh hệ thống và Python | Đọc đủ, không sửa file gốc |
| Web nội bộ | 39 | Gửi yêu cầu HTTP, giống điều trình duyệt làm ngầm | Mỗi đề một giao diện, không viết cứng địa chỉ |
| Màn hình | 23 | Chụp màn hình, đoán tọa độ, bấm và gõ | Chậm; bấm nhầm khó phát hiện; gõ tiếng Việt có dấu |

BTC **không phát sẵn công cụ** nào **[ĐO]**. Đội tự định nghĩa công cụ dựa trên quyền chạy lệnh trong container.

### Vì sao không làm thật nhiều công cụ?

Mỗi công cụ thêm một đoạn mô tả vào mọi lời gọi, và càng nhiều lựa chọn model càng dễ chọn nhầm. Ta dự định bắt đầu với ba: **chạy lệnh**, **xem ảnh**, **kết thúc** **[GIẢ THUYẾT]**.

> **Nhớ một câu:** model chỉ *đề nghị*, harness mới *thực hiện*. Chỗ giữa hai việc đó là nơi bạn đặt mọi lớp kiểm tra.

---

<a id="bai-8"></a>
## Bài 8. Các phương pháp xây dựng agent hiện nay

*Khoảng 3 phút*

Câu hỏi phân loại quan trọng nhất: **ai quyết định bước tiếp theo, mã của bạn hay model?**

```mermaid
flowchart LR
    A["Quy trình cố định<br/>MÃ quyết định hết"] --- B["Quy trình có<br/>chỗ cho model"] --- C["Vòng lặp đơn<br/>MODEL quyết định"] --- D["Nhiều agent<br/>nhiều model bàn nhau"]
```

Càng sang trái càng dễ đoán và ổn định. Càng sang phải càng linh hoạt, tốn kém và khó gỡ lỗi.

| Phương pháp | Hoạt động thế nào | Mạnh | Yếu | Hợp với Track 2? |
|---|---|---|---|---|
| **Một lời gọi** | Hỏi một lần, nhận đáp án | Rẻ, nhanh | Không mở được file, không sửa sai | Không |
| **Quy trình cố định** | Bước 1, 2, 3 viết sẵn; model điền vào chỗ trống | Ổn định, dễ đoán | Gãy khi đề khác khuôn | Một phần |
| **Vòng lặp đơn** | Model nghĩ, làm, xem, lặp lại | Linh hoạt, đơn giản | Tốn token, dễ đi lạc | **Làm lõi** |
| **Agent viết mã** | Mỗi lượt model viết cả chương trình thay vì một lệnh | Ít lượt, tính chính xác | Mã sai thì hỏng cả cụm | **Rất hợp** |
| **Điều khiển màn hình** | Nhìn ảnh chụp, bấm và gõ | Dùng được mọi phần mềm | Chậm, dễ bấm trượt | Bắt buộc với 23 đề |
| **Nhiều agent** | Chia việc cho nhiều model | Làm song song | Token tăng mạnh, dễ mâu thuẫn | Không ưu tiên |
| **Huấn luyện thêm model** | Dạy lại model bằng dữ liệu | Giỏi việc hẹp | Cần tài nguyên lớn | **Trái thể lệ** |

Cột cuối là **[GIẢ THUYẾT]**, trừ dòng cuối cùng: thể lệ chỉ cho dùng ba model trong danh sách.

### Vì sao không dùng nhiều agent, dù nghe rất hấp dẫn?

Anthropic báo cáo hệ nghiên cứu nhiều agent của họ dùng khoảng 15 lần token so với một cuộc trò chuyện, trong khi một agent dùng khoảng 4 lần **[PAPER]**. Đề của ta lại là một chuỗi việc nối tiếp nhau trên cùng một máy, khó chia nhỏ. Và mọi agent đều dùng chung giới hạn số request ở [bài 11](#bai-11).

### Các hệ thống mã nguồn mở đã xem

| Hệ thống | Bài học lấy về |
|---|---|
| **mini-swe-agent**, khoảng 200 dòng | Vòng lặp đơn giản vẫn làm được việc. Nên đọc đầu tiên |
| **Terminus-2**, có sẵn trong Harbor | Dùng làm mốc so sánh. Không có đường nhìn ảnh nên dự kiến yếu ở 63 đề |
| **KIRA** | Đọc ảnh trong lời gọi riêng; nhắc lại nguyên văn đề trước khi kết thúc |
| **OpenHands** | Phát hiện agent bị kẹt: lặp cùng thao tác và kết quả 4 lần |
| **Aider** | Đưa lỗi thật từ công cụ trở lại cho model, tối đa 3 vòng |

> **Nhớ một câu:** không có phương pháp tốt nhất; có phương pháp vừa đủ linh hoạt cho đề lạ và vừa đủ cứng để ba lượt ra cùng một kết quả.

---

<a id="bai-9a"></a>
## Bài 9A. ReAct và Plan-and-Execute

*Khoảng 3 phút*

### ReAct: vừa làm vừa nghĩ

**Là gì.** Tên ghép từ *Reasoning* (suy luận) và *Acting* (hành động).

**Hoạt động.** Nghĩ một chút, làm một việc, nhìn kết quả, rồi nghĩ tiếp.

```mermaid
flowchart LR
    N["Nghĩ<br/>cần biết hạn nộp"] --> L["Làm<br/>mở quy chế"] --> X["Xem kết quả<br/>5 ngày làm việc"] --> N
    X --> K["Đủ thông tin<br/>kết thúc"]
```

Giống như bạn tìm chìa khóa: ngó túi áo, không thấy, ngó tiếp mặt bàn.

**Ích gì cho cuộc thi.** Agent không biết trước file nào có gì, nên cách này rất hợp. Vòng lặp ở [bài 7](#bai-7) chính là ReAct.

**Nhược điểm.** Lịch sử dài thêm sau mỗi bước; có thể đi vòng vòng, thử mãi một cách sai.

### Plan-and-Execute: lập kế hoạch rồi mới làm

**Là gì.** Viết danh sách việc trước, sau đó làm lần lượt.

**Hoạt động.**

```mermaid
flowchart LR
    D["Đề bài"] --> P["Lập kế hoạch<br/>1, 2, 3, 4"] --> E1["Làm 1"] --> E2["Làm 2"] --> E3["Làm 3"] --> E4["Làm 4"]
    E2 -. "gặp điều bất ngờ" .-> P
```

Giống như nấu ăn theo công thức.

**Ích gì cho cuộc thi.** Buộc agent liệt kê yêu cầu đầu ra ngay từ đầu, khó quên việc.

**Nhược điểm.** Ở Track 2, luật nằm **trong tài liệu**. Lập kế hoạch trước khi đọc tài liệu thì kế hoạch dễ sai.

### So sánh trên đề hoàn phí

| | ReAct | Plan-and-Execute |
|---|---|---|
| Mở đầu | Xem có file gì | "Bước 1 đọc đơn, bước 2 duyệt, bước 3 ghi" |
| Khi thấy quy chế nhắc phụ lục | Mở phụ lục ngay | Phải sửa kế hoạch |
| Nguy cơ | Duyệt HP-01 khi chưa đọc hết quy chế | Làm theo kế hoạch cũ dù đã lỗi thời |

### Ta định kết hợp thế nào? **[GIẢ THUYẾT]**

Dùng ReAct để **đọc và khám phá**. Khi đã đọc xong, buộc agent **chốt danh sách thay đổi** rồi mới được ghi. Tức là đặt bản kế hoạch ở *giữa*, chứ không phải ở đầu:

```mermaid
flowchart LR
    A["Khám phá tự do<br/>kiểu ReAct"] --> B["Chốt danh sách<br/>sẽ sửa gì, vì sao"] --> C["Ghi theo danh sách"] --> D["Đọc lại, so"]
```

> **Nhớ một câu:** ReAct giỏi khám phá, kế hoạch giỏi chống quên; đọc trước, chốt sau, rồi mới ghi.

---

<a id="bai-9b"></a>
## Bài 9B. Rule Engine: biến quy chế thành mã

*Khoảng 3 phút*

### Là gì?

Rule Engine là "máy áp luật": luật được viết thành mã, máy chạy mã để ra kết luận. Model không tự phán từng đơn.

### Khác gì để model tự quyết?

**Cách A: model tự quyết**

```mermaid
flowchart LR
    A1["Quy chế<br/>và 4 đơn"] --> A2["Model đọc<br/>và phán"] --> A3["Kết quả<br/>mỗi lượt có thể khác"]
```

**Cách B: viết luật thành mã**

```mermaid
flowchart LR
    B1["Quy chế"] --> B2["Model viết<br/>rules.py"] --> B3["Kiểm tra<br/>luật"] --> B4["Python chạy<br/>trên 4 đơn"] --> B5["Kết quả<br/>chạy lại vẫn vậy"]
```

### Ví dụ: luật của đề hoàn phí

```python
from datetime import date, timedelta

def ngay_lam_viec(tu, den):
    """Đếm ngày thứ Hai đến thứ Sáu, tính từ ngày SAU ngày `tu`."""
    n, d = 0, tu
    while d < den:
        d += timedelta(days=1)
        n += d.weekday() < 5
    return n

def xet(don):
    # Thứ tự các dòng if chính là thứ tự ưu tiên lý do ở Điều 4
    if ngay_lam_viec(don["ket_thuc"], don["nop"]) > 5:   # Điều 1
        return "TU_CHOI", "QUA_HAN"
    if not don["hoa_don_hop_le"]:                        # Điều 3
        return "TU_CHOI", "THIEU_HOA_DON"
    if don["so_tien"] > 2_000_000:                       # Điều 2
        return "TU_CHOI", "VUOT_MUC"
    return "DUYET", None
```

Chạy trên 4 đơn ở bài 2, đoạn mã này cho đúng cả 4 đáp án. Mỗi dòng ghi rõ dựa vào điều nào, nên con người và máy đều kiểm tra được.

### Ích gì cho cuộc thi?

- **Ổn định.** Mã chạy ba lần ra ba kết quả giống nhau. Phần này nhắm vào 20% điểm ổn định.
- **Chính xác ở phép tính.** Đếm ngày, so ngưỡng, cộng tiền là việc mã làm tốt hơn model.
- **Diện áp dụng rộng.** 77/100 đề nhắc tới quy chế hoặc quy định **[ĐO]**.

### Mặt trái: ổn định không có nghĩa là đúng

Nếu model viết `>= 2_000_000`, đơn HP-02 bị từ chối oan ở **cả ba lượt**. Mã chạy trơn tru, không báo lỗi, và vẫn 0 điểm.

| Lỗi | Mã có báo lỗi không? | Cách phát hiện |
|---|---|---|
| Nhầm `>` với `>=` | Không | Thử đúng tại ngưỡng |
| Đếm ngày lịch thay vì ngày làm việc | Không | Thử một đơn nộp qua cuối tuần |
| Sai thứ tự ưu tiên | Không | Thử một đơn vi phạm hai điều |
| Bỏ sót một điều khoản | Không | Mỗi điều phải có ít nhất một dòng mã |
| Luật chặn tất cả, hoặc không chặn ai | Không | Đếm số đơn mỗi luật tác động |

### Có được phép không?

| Cách làm | Thể lệ |
|---|---|
| Model đọc quy chế **của đề đang làm** rồi viết luật lúc chạy | Được phép, theo cách ta hiểu thể lệ |
| Đội viết sẵn luật cho từng họ đề | **Bị cấm**: cài sẵn lời giải |

### Đã kiểm chứng chưa?

**Chưa.** Bằng chứng ủng hộ đến từ paper trên model khác (xem [bài 12A](#bai-12a)). Thí nghiệm X5 được thiết kế để trả lời câu này trên model VNPT, và chưa chạy.

> **Nhớ một câu:** viết luật thành mã làm kết quả *lặp lại được*; chỉ có kiểm tra mới làm nó *đúng*.

---

<a id="bai-9c"></a>
## Bài 9C. Operation Merging và Model Routing

*Khoảng 3 phút*

### Operation Merging: gộp nhiều thao tác vào một lượt

**Là gì.** Thay vì hỏi model sau mỗi lệnh nhỏ, để model viết một lần cả cụm lệnh.

**Hoạt động.** So sánh cách cộng số liệu trong 5 file:

| Từng lệnh một | Gộp thành một chương trình |
|---|---|
| "Mở file 1" → xem → "Mở file 2" → xem → … → "Cộng lại" | "Chạy đoạn Python này: mở cả 5 file, cộng, in kết quả và số dòng mỗi file" |
| 6 lượt gọi model | 1 lượt gọi model |

Giống như đi chợ: viết danh sách một lần, thay vì về nhà hỏi sau mỗi món.

**Ích gì cho cuộc thi.** Đây là cách tiết kiệm lớn nhất ta tìm thấy, vì nó giảm cả ba thứ khan hiếm: token, thời gian, số request ([bài 10](#bai-10) giải thích). Theo tính toán, nếu số bước còn một nửa, token mỗi đề giảm từ khoảng 730 xuống 202 nghìn **[GIẢ THUYẾT]**.

**Khi nào không nên gộp?**

- Bước sau phụ thuộc vào điều chưa biết ở bước trước.
- Cụm lệnh có thao tác không rút lại được. Nên gộp phần **đọc**, tách phần **ghi**.
- Trên màn hình lạ, chưa biết bấm xong sẽ hiện gì.

### Model Routing: chọn model theo việc

**Là gì.** Có ba model thì giao việc dễ cho model nhanh, việc khó cho model mạnh.

**Hoạt động.**

```mermaid
flowchart TD
    V["Việc cần làm"] --> Q{"Loại việc?"}
    Q -->|"chép số từ ảnh"| F["Model nhanh"]
    Q -->|"đọc quy chế, viết luật"| P["Model mạnh<br/>bật suy luận"]
    Q -->|"đếm, cộng, lọc, ghi file"| M["Không gọi model<br/>dùng Python"]
```

Nhánh thứ ba thường bị quên, nhưng có lợi nhất: **việc mã làm được thì đừng hỏi model.**

**Ích gì cho cuộc thi.** Có thể nhanh hơn và dành được chỗ suy luận cho phần khó.

**Hạn chế ít người để ý:**

- Cuộc thi tính **số token**, không tính tiền. Model nhỏ mà cần nhiều bước hơn thì vẫn tốn hơn.
- Ba model dùng **chung** giới hạn số request **[ĐO]**, nên đổi model không giúp né giới hạn.
- Thêm model là thêm nguồn khác biệt giữa ba lượt chạy.

Vì vậy ta để routing **sau cùng**, chỉ thêm khi số đo cho thấy hai model hơn hẳn một model.

> **Nhớ một câu:** gộp thao tác là đòn bẩy lớn, chọn model là tinh chỉnh; làm cái đầu trước.

---

# Phần IV. Giới hạn và bằng chứng

<a id="bai-10"></a>
## Bài 10. Tại sao phải tối ưu context, token và số request?

*Khoảng 3 phút*

### Ba khái niệm

| | Là gì | Ví như | Giới hạn |
|---|---|---|---|
| **Token** | Mẩu chữ model đọc và viết | Từng miếng giấy | 150 triệu cho mỗi key **[BTC]** |
| **Context** (ngữ cảnh) | Tất cả những gì model thấy trong một lần gọi | Mặt bàn: chỉ bày được chừng đó giấy | 64 hoặc 128 nghìn token **[BTC]** |
| **Request** | Một lần gọi model | Một lần gõ cửa hỏi | Khoảng 9 lần mỗi phút **[ĐO]**, xem [bài 11](#bai-11) |

### Vì sao token tăng nhanh đến vậy?

Model không có trí nhớ, nên **mỗi lượt harness phải gửi lại toàn bộ lịch sử**. Bước 1 gửi 1 trang. Bước 2 gửi 2 trang. Bước 25 gửi 25 trang.

```
Bước 1  ■
Bước 2  ■ ■
Bước 3  ■ ■ ■
Bước 4  ■ ■ ■ ■
Bước 5  ■ ■ ■ ■ ■      Cộng lại: 15 ô, không phải 5 ô
```

Kết quả là số bước gấp đôi thì token gấp khoảng ba đến bốn lần:

```mermaid
xychart-beta
    title "Token đầu vào mỗi đề, tính bằng nghìn"
    x-axis "Số bước" [5, 10, 15, 20, 25, 30, 40]
    y-axis "Nghìn token" 0 --> 1100
    bar [32, 94, 186, 308, 460, 642, 1096]
```

Biểu đồ là **tính toán**, giả sử phần mở đầu 4.000 token và mỗi bước thêm 1.200 token. Chưa phải số đo.

### Context đầy thì sao?

- Vượt giới hạn: gateway từ chối, lượt chạy có thể hỏng.
- Chưa vượt nhưng quá dài: model dễ bỏ sót thông tin nằm ở giữa **[PAPER]**. Với đề có quy chế 10 điều, sót điều số 6 là mất cả đề.

### Còn số request?

Mỗi đề có 600 giây. Mỗi request lại có giá về thời gian và nằm trong giới hạn mỗi phút. Một đề 25 bước, mỗi bước một request, là 25 lần xếp hàng.

### Các cách tối ưu, xếp theo lợi ích dự kiến **[GIẢ THUYẾT]**

| Cách | Giảm gì | Ví dụ |
|---|---|---|
| 1. Gộp nhiều lệnh vào một lượt | Token, giờ, request | Một chương trình mở cả 5 file |
| 2. Kết quả dài thì ghi ra file, chỉ đưa model xem phần đầu và số dòng | Token | "Đã lưu 4.000 dòng vào log.txt, 5 dòng đầu là…" |
| 3. Đọc ảnh ở lời gọi riêng, vòng chính chỉ nhận dữ liệu | Token | Ảnh không bị gửi lại ở mọi bước sau |
| 4. Nhiều trang trong một lời gọi | Request | 4 trang mỗi lần thay vì 1 |
| 5. Cắt bớt lịch sử cũ | Token | Có thể phản tác dụng, xem [bài 12B](#bai-12b) |

### Đừng tiết kiệm nhầm chỗ

Token chỉ chiếm 10% điểm, độ chính xác 70%, ổn định 20% **[BTC]**. **Không bao giờ bỏ bước kiểm tra trước khi ghi chỉ để tiết kiệm token.**

> **Nhớ một câu:** giảm số bước quan trọng hơn làm mỗi bước ngắn lại.

<details><summary>Tự kiểm tra: vì sao đọc ảnh trong vòng lặp chính lại đắt, dù một trang scan chỉ khoảng 232 token?</summary>

Vì ảnh nằm lại trong lịch sử và bị gửi lại ở mọi bước sau. 100 trang là khoảng 23.000 token, gửi lại qua 20 bước thành gần nửa triệu.
</details>

---

<a id="bai-11"></a>
## Bài 11. Lỗi 429 vừa gặp là gì?

*Khoảng 4 phút*

### Là gì?

429 là mã lỗi web có nghĩa "bạn gửi quá nhiều yêu cầu". Tài liệu của BTC ghi nó xảy ra khi **vượt hạn mức hoặc gửi quá nhanh** **[BTC]**.

Ví như thang máy chở 9 người mỗi phút. Người thứ 10 không hỏng gì cả, chỉ phải đợi chuyến sau. Nhưng nếu ai cũng bấm nút liên tục thì cửa kẹt.

### Chuyện đã xảy ra **[ĐO]**

Thí nghiệm X1 gửi 6 request cùng lúc. Trong lượt đó, 18 request thành công và **302 request bị từ chối**, tất cả trong 28 giây.

```
Phút thứ nhất   ✓✓✓✓✓✓✓✓✓ ✗✗✗✗✗✗✗✗✗✗✗✗✗✗✗✗✗  9 được nhận, còn lại bị chặn
Phút thứ hai    ✓✓✓✓✓✓✓✓✓ ✗✗✗✗✗✗✗✗✗✗           lại đúng 9 được nhận
```

Phút thứ hai có cả ba model, nên giới hạn có vẻ tính chung cho cả key. Ta mới chạm ngưỡng **hai lần**; con số 9 là ước lượng tốt, chưa phải quy định chính thức.

### Nguyên nhân: lỗi ở phía ta

```mermaid
flowchart TD
    A["Gửi 6 request cùng lúc"] --> B["Bị 429"]
    B --> C["Đợi 2 giây rồi gửi lại<br/>trong khi phải đợi hết phút"]
    C --> B
    B --> D["Không có gì bảo dừng<br/>302 lần bị từ chối"]
```

1. Gửi song song khi chưa biết giới hạn.
2. Thử lại quá sớm.
3. Không có cơ chế tự ngắt khi lỗi liên tiếp.
4. Trộn số token ước lượng với số token thật trong cùng một con số.

### Đã sửa thế nào?

| Cơ chế | Hiểu đơn giản |
|---|---|
| **Giữ nhịp** | Mỗi lúc một request, cách nhau 8 giây |
| **Chờ tăng dần, có ngẫu nhiên** | Lần đầu chờ tối đa 8 giây, lần sau 16. Có ngẫu nhiên để nhiều nơi không cùng gửi lại một lúc |
| **Ngắt mạch** | 3 lỗi liên tiếp thì dừng hẳn, như cầu dao điện |
| **Sổ ba cột** | Token đã xác nhận, token chưa chắc, số request bị từ chối |

Đã thử 12 tình huống với gateway giả, đều đạt. Sau đó gửi 3 request thật, cả 3 thành công. Ba lần là quá ít để khẳng định ổn định lâu dài.

### Sổ hiện tại của X1

| Token đã xác nhận | Token chưa chắc | Request bị từ chối |
|---|---|---|
| 11.956 | 187.764 | 302 |

"Chưa chắc" là vì gateway **không cho biết** request bị từ chối có trừ hạn mức hay không **[CHƯA BIẾT]**. Tài liệu API có nhắc cổng thông tin cuộc thi, nơi bạn đăng nhập để tải key. Nếu trong đó có hiển thị số token đã dùng, chỉ cần so: gần 12 nghìn là không bị trừ, gần 200 nghìn là có.

### Ảnh hưởng đến cuộc thi

Mỗi đề có 10 phút. Nếu giới hạn 9 request mỗi phút cũng áp dụng khi chấm, số lời gọi tối đa cho mỗi đề là:

| Số đề chạy song song | Lời gọi tối đa mỗi đề |
|---|---|
| 1 | 90 |
| 2, mặc định của bộ công cụ | 45 |
| 4 | 22 |

Trong khi ta ước tính một đề trung bình cần khoảng 25 bước. Chạy song song 4 đề thì **đề trung bình đã không đủ lượt gọi**. Chạy đủ 100 đề, mỗi đề 25 lời gọi, sẽ mất ít nhất 4 giờ 38 phút; nếu gộp còn 10 lời gọi thì khoảng 1 giờ 51 phút. Đây là **tính toán**, chưa đo trong Harbor.

Hệ quả cho thiết kế: bộ giữ nhịp phải **dùng chung cho mọi đề** đang chạy, và gộp thao tác trở nên quan trọng hơn trước.

> **Nhớ một câu:** 429 không phải lỗi của model; nó là lời nhắc rằng số lần gọi cũng là tài nguyên, giống như token và thời gian.

---

<a id="bai-12a"></a>
## Bài 12A. Paper nói gì về độ tin cậy và áp luật?

*Khoảng 3 phút*

### Đọc phần này thế nào cho đúng?

Phase 1.5 tải 45 paper. Trong đó 26 paper được trích làm căn cứ, cùng 3 kho mã nguồn và nhóm nguồn nền của Phase 0. **Nhiều paper chỉ được đọc phần tóm tắt và các phần liên quan**, đa số là bản chưa qua phản biện. Tất cả số liệu dưới đây là **[PAPER]**: đo trên model khác, nên dùng để *chọn thứ đáng thử*, không dùng để *dự đoán điểm*.

### 1. Cùng độ chính xác, khác độ ổn định

Trong một cuộc thi agent, hai đội cùng đúng 57/90 lượt. Nhưng tính "đúng cả ba lượt" thì một đội được 60%, đội kia 50%.

**Nghĩa với ta:** đúng cách chấm của vòng 2. Hai harness có thể bằng nhau ở vòng 1 mà cách nhau rõ ở vòng 2.

### 2. Đưa luật vào mã giúp ổn định hơn

Khi tăng từ 1 lên 10 lượt chạy, cách áp luật bằng mã chỉ giảm 1,3 điểm. Các cách chỉ dùng lời dặn cho model giảm 6,8 đến 8,9 điểm.

```mermaid
xychart-beta
    title "Điểm bị mất khi đòi đúng qua nhiều lượt"
    x-axis ["Luật bằng mã", "Lời dặn, tốt nhất", "Lời dặn, kém nhất"]
    y-axis "Điểm mất" 0 --> 10
    bar [1.3, 6.8, 8.9]
```

**Nghĩa với ta:** lý do chính để thử Rule Engine ở [bài 9B](#bai-9b).

### 3. Nhưng máy dịch luật rất hay sai

Một nghiên cứu phải bỏ hoặc sửa 13–37% số luật do model sinh ra. Có bộ luật còn chặn nhầm 95,9% thao tác hợp lệ.

**Nghĩa với ta:** luật sinh ra phải được chạy thử trên dữ liệu của đề trước khi tin.

### 4. Quản model quá chặt có thể làm nó kém đi

Cơ chế bắt model đi theo từng khung nhỏ làm model yếu mất 14–26 điểm.

**Nghĩa với ta:** đừng biến harness thành cái khuôn cứng. Chưa biết model VNPT thuộc nhóm nào.

### 5. Ghi sai nguy hiểm hơn đọc sai

Mỗi sai lệch ở bước **ghi** kéo cơ hội thành công xuống rất mạnh, tới 92–96% tính theo tỷ lệ thắng trên thua. Sai lệch ở bước đọc hầu như không ảnh hưởng.

**Nghĩa với ta:** dồn công sức kiểm tra vào ngay trước lúc ghi.

### 6. Agent tự kiểm tra bằng cảm giác thì không ăn thua

Model khó tự sửa lỗi suy luận nếu không có phản hồi từ bên ngoài.

**Nghĩa với ta:** kiểm tra bằng chạy mã, đọc lại file, đếm số dòng. Đừng hỏi model "bạn chắc chưa?".

### 7. Đặt độ ngẫu nhiên về 0 không phải thuốc chữa bách bệnh

*Temperature* là mức ngẫu nhiên khi model chọn từ. Đặt về 0 giúp hai model ổn định hơn, nhưng lại làm một model khác kém ổn định đi.

**Nghĩa với ta:** phải đo trên từng model VNPT.

> **Nhớ một câu:** độ ổn định phần lớn do harness tạo ra; mã giúp lặp lại, còn kiểm tra bên ngoài giúp đúng.

---

<a id="bai-12b"></a>
## Bài 12B. Paper nói gì về đọc ảnh, thao tác và trí nhớ?

*Khoảng 3 phút*

Các số dưới đây cũng là **[PAPER]**, trừ chỗ ghi khác.

### 8. Đọc một mạch tài liệu dài thì sụp

Một model đạt 87,9 điểm khi trích dữ liệu, nhưng chỉ còn 27,9 khi tài liệu dài hơn 50 trang. Hệ thống chia nhỏ tài liệu giữ được 94,4. *Lưu ý: tác giả là hãng bán chính hệ thống 94,4 đó.*

**Nghĩa với ta:** 11 đề có 58–133 trang phải đọc theo lô nhỏ, và đếm xem đã đủ trang chưa.

### 9. Ô tích là điểm yếu thật

| | Điểm đọc ô tích |
|---|---|
| Con người | 97,5 |
| Model tốt nhất khi đó | 83,2 |
| Model nhỏ | xuống tới 40,4 |

Lỗi hay gặp: gán dấu tích cho nhầm dòng, hoặc đoán theo chữ thay vì nhìn ô.

**Nghĩa với ta:** ✓ và ✗ quyết định hiệu lực của cả một dòng trong nhiều đề. Đây là phép thử phải làm sớm.

### 10. Đọc lại y hệt thì sai y hệt

Hỏi lại cùng một câu, model thường lặp lại đúng lỗi cũ. Độ tự tin model tự khai cũng yếu: đạt 0,54–0,74 trên thang mà 0,5 là đoán bừa và 1 là hoàn hảo.

```mermaid
flowchart LR
    A["Đọc lần 1<br/>1.100.000"] --> B{"Kiểm tra<br/>kiểu nào?"}
    B -->|"hỏi lại y hệt"| C["1.100.000<br/>sai như cũ"]
    B -->|"cộng các dòng con"| D["Tổng phải là 1.700.000<br/>phát hiện lỗi"]
    B -->|"đọc dòng bằng chữ"| E["Một triệu bảy<br/>phát hiện lỗi"]
```

**Nghĩa với ta:** kiểm tra chéo bằng **cách khác**: cộng tổng, so mã, đọc chỗ khác trên cùng tờ giấy.

### 11. Trên màn hình: viết chương trình tốt hơn bấm từng nút

Cho model viết đoạn chương trình có điều kiện và vòng lặp để thao tác màn hình được thêm 6,1 điểm và bớt 14,8% số bước.

**Nghĩa với ta:** khớp với hướng gộp thao tác ở [bài 9C](#bai-9c), có ích cho 23 đề màn hình.

### 12. Bằng chứng trái chiều: có nên cắt lịch sử?

| Nghiên cứu | Kết quả |
|---|---|
| Ủng hộ | Chỉ giữ 5 lần gọi công cụ gần nhất: hoàn thành tăng từ 71% lên 79%, giảm 64% token |
| Phản đối | Cắt sớm hơn làm một model giảm từ 73,3% còn 50,7% |

**Nghĩa với ta:** đừng làm cho lịch sử dài ngay từ đầu. Chỉ cắt khi gần đầy, và phải đo.

### Một điều ta tự đo được **[ĐO]**

Các bản scan trong bộ đề chỉ khoảng 96 điểm ảnh mỗi inch, cạnh dài khoảng 840 điểm ảnh. Phóng to lên **không thêm chi tiết mới**, chỉ tốn token hơn.

### Xếp hạng: phát hiện nào đáng giá nhất với ta?

| Hạng | Phát hiện | Vì sao |
|---|---|---|
| 1 | Áp luật bằng mã, có kiểm tra (2, 3) | Chạm tới 77 đề và cả phần điểm ổn định |
| 2 | Gộp thao tác (11, bài 9C) | Giảm token, giờ và request cùng lúc |
| 3 | Đọc theo lô, kiểm tra chéo bằng cách khác (8, 9, 10) | Chạm tới 63 đề cần nhìn |
| 4 | Dồn kiểm tra vào trước lúc ghi (5) | Ít nhất 25 đề có thao tác khó rút lại |

Thứ hạng này là nhận định của ta **[GIẢ THUYẾT]**. Nguồn của từng con số nằm trong [COMPETITIVE_RESEARCH.md](COMPETITIVE_RESEARCH.md) và [archive/phase0/RESEARCH.md](archive/phase0/RESEARCH.md).

> **Nhớ một câu:** paper cho ta danh sách thứ đáng thử; chỉ số đo trên model VNPT mới cho ta quyền tin.

---

# Phần V. Ra quyết định

<a id="bai-13"></a>
## Bài 13. Những phương án kiến trúc đang được xem xét

*Khoảng 4 phút*

Chưa phương án nào được chốt. Mọi đánh giá trong bài này là **[GIẢ THUYẾT]**.

### Phương án A: vòng lặp tối giản

```mermaid
flowchart LR
    D["Đề"] --> M["Model"] --> T["Chạy lệnh<br/>hoặc xem ảnh"] --> M
    M --> X["Kết thúc"]
```

Model cầm lái hoàn toàn, chỉ có ba công cụ.

- **Được:** đơn giản, dễ hiểu lỗi, xử lý được dạng đề lạ.
- **Mất:** tốn token; đọc 100 trang từng ảnh một thì hết giờ; ba lượt dễ ra ba kết quả.

### Phương án B: dây chuyền có các chặng

```mermaid
flowchart LR
    A["Kiểm kê"] --> B["Đọc hết"] --> C["Bảng dữ kiện"] --> D["Viết luật"] --> E["Chạy luật"] --> F["Ghi"] --> G["Đọc lại, so"]
```

Mã của ta cầm lái, model chỉ làm từng chặng.

- **Được:** ổn định nhất, token thấp và dễ đoán.
- **Mất:** gãy khi đề không theo khuôn. Bộ đề kín có dạng hoàn toàn mới, nên đây là rủi ro lớn. Cũng dễ trượt dần sang "viết riêng cho từng loại đề", tức là vi phạm.

### Phương án C: harness thích ứng

```mermaid
flowchart TD
    M["Model viết chương trình"] <--> L["Thư viện: đọc trang,<br/>màn hình, sổ dữ kiện"]
    R["Chọn model theo việc"] -.-> M
    K["Quản lý trí nhớ"] -.-> M
    G["Cổng kiểm tra<br/>trước khi ghi"] -.-> M
```

Model cầm lái, có nhiều cơ chế hỗ trợ.

- **Được:** trần cao nhất nếu mọi phần chạy tốt.
- **Mất:** nhiều phần tác động lẫn nhau, khó biết phần nào gây lỗi, tốn thời gian tinh chỉnh.

### Đặt cạnh nhau

| | A. Tối giản | B. Dây chuyền | C. Thích ứng |
|---|---|---|---|
| Ai cầm lái | Model | Mã của ta | Model, có rào |
| Ổn định ba lượt | Thấp | **Cao nhất** | Trung bình |
| Token mỗi đề, tính toán | 380–730 nghìn | **60–150 nghìn**, đề không có màn hình | 110–200 nghìn |
| Gặp đề lạ | **Tốt** | Kém | **Tốt** |
| Dễ sửa lỗi | **Dễ** | Dễ | Khó |
| Công làm, ước chừng | Khoảng 1 ngày | 3–4 ngày | Trên 6 ngày |
| Rủi ro thể lệ | **Thấp nhất** | Trung bình | Thấp |

### Đề xuất hiện tại: bắt đầu từ A, thêm từng mảnh

```mermaid
flowchart LR
    A["A<br/>vòng lặp"] --> B["+ gộp lệnh"] --> C["+ đọc trang<br/>theo lô"] --> D["+ luật<br/>thành mã"] --> E["+ kiểm tra<br/>trước khi ghi"] --> F["+ thao tác<br/>màn hình"]
```

Mỗi mảnh chỉ được giữ nếu **số đo** cho thấy nó có ích. Cách này cho ta một bản chạy được sớm, và luôn biết mảnh nào tạo ra khác biệt.

### Sự cố 429 làm thay đổi điều gì?

Trước đây ta so các phương án bằng token. Nay thêm một thước đo: **số lời gọi**. Phương án A cần khoảng 25 lời gọi mỗi đề, nên khó chạy song song. Điều đó đẩy hai mảnh "gộp lệnh" và "đọc trang theo lô" lên mức gần như bắt buộc, nếu giới hạn 9 request mỗi phút cũng áp dụng khi chấm **[CHƯA BIẾT]**.

### Điều gì sẽ làm ta đổi ý?

| Nếu đo thấy | Thì |
|---|---|
| Model hay lạc bước nhưng viết luật tốt | Nghiêng về B cho đề không có màn hình |
| Model viết chương trình sai trên 20% số lượt | Bỏ gộp lệnh, quay về từng lệnh |
| Luật bằng mã không hơn model tự quyết | Bỏ Rule Engine |
| Bản A đã đạt trên 80% với ít token | Ngừng thêm, dồn sức cho ổn định |

> **Nhớ một câu:** chọn điểm xuất phát đơn giản nhất chạy được, rồi để số đo quyết định thêm gì.

---

<a id="bai-14"></a>
## Bài 14. Nên học theo thứ tự nào?

*Khoảng 3 phút*

### Lộ trình

```mermaid
flowchart TD
    A["1. Gọi được một model<br/>và đọc câu trả lời"] --> B["2. Bắt model trả về JSON"]
    B --> C["3. Cho model một công cụ"]
    C --> D["4. Viết vòng lặp agent"]
    D --> E["5. Chạy trong Docker"]
    E --> F["6. Cho nhìn ảnh, đọc scan"]
    F --> G["7. Áp luật bằng mã, kiểm tra"]
    G --> H["8. Đo: chạy nhiều lượt, so sánh"]
```

| Bước | Học gì | Biết mình đã hiểu khi | Bài |
|---|---|---|---|
| 1 | Gửi yêu cầu HTTP, JSON, cách gọi model | Giải thích được `messages` và `usage` là gì | 3, 5 |
| 2 | Bắt model trả đúng định dạng | Viết được đoạn xử lý khi JSON bị hỏng | 7 |
| 3 | Gọi công cụ | Nói được ai chạy hàm: model hay harness | 7 |
| 4 | Vòng lặp, giới hạn bước, lịch sử | Sửa được agent nhỏ ở bài 7 để có thêm một công cụ | 7, 9A |
| 5 | Image, container, chạy lệnh bên trong | Phân biệt được harness ở đâu, đề ở đâu | 4 |
| 6 | Ảnh trong lời gọi, đọc theo lô | Giải thích được vì sao không để ảnh trong vòng chính | 10, 12B |
| 7 | Viết luật, thử tại ngưỡng | Tìm được lỗi cố ý trong `rules.py` | 9B |
| 8 | Tỷ lệ đúng, đúng cả ba lượt | Giải thích được vì sao 3 lần chạy chưa đủ kết luận | 1, 12A |

### Bốn bài tập không tốn token nào

1. **Thêm công cụ.** Chạy agent nhỏ ở [bài 7](#bai-7), thêm công cụ `doc_file` và một bước dùng nó trong kịch bản.
2. **Phá luật.** Trong `rules.py` ở [bài 9B](#bai-9b), đổi `> 2_000_000` thành `>=`. Đơn nào đổi kết quả? Vì sao chương trình không báo lỗi?
3. **Viết ca kiểm tra.** Nghĩ thêm 3 đơn hoàn phí để bắt lỗi "đếm ngày lịch", "sai thứ tự ưu tiên" và "bỏ sót điều 3".
4. **Vẽ lại từ trí nhớ.** Vẽ sơ đồ Harbor, harness, container, gateway, grader. So với [bài 4](#bai-4).

### Chưa cần học ngay

Huấn luyện model, toán của mạng Transformer, học tăng cường, các thư viện agent lớn. Chúng hay, nhưng không giúp bạn quyết định gì cho cuộc thi này.

### Nếu chỉ có một buổi

Đọc bài 1, 2, 3, 7, 9B, 13 theo đúng thứ tự đó. Sáu bài này đủ để bạn tham gia chọn hướng triển khai.

### Đọc thêm khi đã sẵn sàng

| Nguồn | Vì sao |
|---|---|
| Mã nguồn mini-swe-agent | Khoảng 200 dòng, là phiên bản thật của agent nhỏ ở bài 7 |
| README trong bộ công cụ của BTC | Quy định chính xác về harness |
| Paper ReAct (arXiv 2210.03629) | Nguồn gốc của vòng lặp nghĩ, làm, xem |

> **Nhớ một câu:** hiểu thật chắc vòng lặp ở bài 7 trước; mọi thứ khác là gắn thêm vào nó.

---

<a id="bai-15"></a>
## Bài 15. Những câu hỏi chưa được giải đáp

*Khoảng 3 phút*

### Chỉ BTC trả lời được

| Câu hỏi | Ảnh hưởng tới quyết định nào | Tạm giả định |
|---|---|---|
| Gói Docker vòng 2 phải có dạng nào? | Cách đóng gói; sai là mất bài | Chưa có mẫu, cần hỏi sớm nhất |
| Request bị 429 có trừ hạn mức không? | Ngân sách thí nghiệm | Không giả định |
| Khi chấm bộ đề kín có giới hạn mỗi phút không, dùng key của ai? | Số đề chạy song song, mức gộp thao tác | Có giới hạn |
| Một đề có điểm một phần không? | Làm gì khi sắp hết giờ | Không có |
| Công thức điểm ổn định và token? Có tính token suy luận, token lượt lỗi? | Mức đầu tư vào tiết kiệm token | Tính hết |
| Lời dặn chung như "đọc hết quy chế trước khi duyệt" có bị coi là cài sẵn lời giải không? | Nội dung lời dẫn cho model | Được phép |
| Đề web có được gửi yêu cầu trực tiếp thay vì mở trình duyệt không? | Cách làm 39 đề | Được phép |
| Có được dùng phần mềm nhận chữ chạy cục bộ không? | Đường dự phòng khi model đọc ảnh kém | Không được |

### Ta phải tự đo

| Câu hỏi | Thí nghiệm | Tình trạng |
|---|---|---|
| Ba model mạnh yếu ở đâu? Có đọc được ✓, ✗, dòng gạch, chữ ký không? | X1 | Dừng ở 12/153 lời gọi |
| Cách gọi công cụ nào ít lỗi nhất? | X6 | Chưa chạy |
| Luật bằng mã có hơn model tự quyết trên model VNPT không? | X5 | Chưa chạy |
| Nên đọc bao nhiêu trang mỗi lời gọi? | X3 | Chưa chạy |
| Model bấm trúng nút trên màn hình bao nhiêu phần trăm? | X7 | Chưa chạy |
| Nhịp 8 giây có ổn định qua hàng trăm request không? | Theo dõi khi chạy tiếp X1 | Mới thử 3 lần |

### Giới nghiên cứu cũng chưa thống nhất

- Có nên cắt bớt lịch sử không, và cắt lúc nào?
- Gọi công cụ kiểu có sẵn của model hay viết JSON trong văn bản thì ít lỗi hơn?
- Chưa tìm thấy bộ thử công khai nào về chữ viết tay tiếng Việt trên biểu mẫu, con dấu, hay dòng gạch hủy.

```mermaid
flowchart LR
    Q1["Hỏi BTC"] --> D1["Cách đóng gói,<br/>giới hạn, điều được phép"]
    Q2["X1: năng lực model"] --> D2["Model nào làm việc gì"]
    Q3["X6: cách gọi công cụ"] --> D3["Hợp đồng công cụ"]
    Q4["X5: luật bằng mã"] --> D4["Có Rule Engine hay không"]
    D1 --> K["Chốt kiến trúc"]
    D2 --> K
    D3 --> K
    D4 --> K
```

> **Nhớ một câu:** ta đã hiểu rõ *đề thi*, hiểu tương đối *các cách làm*, và gần như chưa biết gì về *ba model*. Phần thứ ba là chỗ cần số đo nhất.

---

# Tra cứu

<a id="bang-tu"></a>
## Bảng từ

| Từ | Nghĩa ngắn gọn | Bài |
|---|---|---|
| Agent | Model được phép hành động nhiều bước | 3 |
| Container, image | Máy ảo dùng một lần, và bản khuôn của nó | 4 |
| Context (ngữ cảnh) | Mọi thứ model thấy trong một lần gọi | 10 |
| Gateway | Cổng tiếp nhận yêu cầu gọi model của VNPT | 5 |
| Grader | Chương trình chấm | 4 |
| Harbor | Phần mềm tổ chức chạy và chấm | 4 |
| Harness | Phần mềm điều khiển model, thứ ta nộp | 1, 3 |
| Key | Mật khẩu để gọi model, không được chia sẻ | 5 |
| LLM | Model ngôn ngữ lớn | 3 |
| Operation Merging | Gộp nhiều thao tác vào một lượt | 9C |
| Quota (hạn mức) | Tổng token được dùng | 10 |
| Request | Một lần gọi model | 10 |
| Rule Engine | Máy áp luật viết bằng mã | 9B |
| Temperature | Mức ngẫu nhiên khi model chọn từ | 12A |
| Token | Mẩu chữ model đọc và viết | 5, 10 |
| Tool (công cụ) | Hàm harness cho model mượn | 7 |
| X11 | Hệ thống màn hình của Linux, dùng ở 12 đề | 7 |

<a id="trang-thai"></a>
## Dự án đang ở đâu?

| Giai đoạn | Nội dung | Tình trạng ngày 22/12/2026 |
|---|---|---|
| Phase 0 | Đọc thể lệ, nghiên cứu nền | Xong |
| Phase 1 | Phân tích 100 đề, bộ chấm mẫu, API | Xong |
| Phase 1.5 | Đọc paper, đề xuất ba phương án | Xong |
| Phase 2 | Ba thí nghiệm X1, X6, X5 | **Tạm dừng theo yêu cầu**, X1 mới 12/153 lời gọi |
| Viết harness | | Chưa bắt đầu |
| Chạy thử đề thật | Cần nâng WSL và bật Docker | Chưa bắt đầu |

### Muốn xem chi tiết hơn

| Chủ đề | Tài liệu |
|---|---|
| Thể lệ, cách nộp | [COMPETITION.md](COMPETITION.md) |
| 37 họ đề | [DATASET_ANALYSIS.md](DATASET_ANALYSIS.md) |
| Bộ chấm | [GRADER_ANALYSIS.md](GRADER_ANALYSIS.md) |
| Gateway, sự cố 429 | [API_ANALYSIS.md](API_ANALYSIS.md) |
| Paper và nguồn | [COMPETITIVE_RESEARCH.md](COMPETITIVE_RESEARCH.md) |
| Ba phương án | [ARCHITECTURE_CANDIDATES.md](ARCHITECTURE_CANDIDATES.md) |
| Token | [TOKEN_STRATEGY.md](TOKEN_STRATEGY.md) |
| Câu hỏi mở | [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md) |
