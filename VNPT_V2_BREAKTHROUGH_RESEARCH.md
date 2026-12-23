# V2 cho VNPT Track 2: nên đổi gì, giữ gì, và vì sao

*Nghiên cứu ngày 23/12/2026, trên V1 (commit `b2d8aac`, 86,6 điểm public). Chưa có dòng mã V2 nào được viết. Không gọi API VNPT, không tốn token của đội.*

| Phần | Dành cho | Nội dung |
|---|---|---|
| **A** | Tùng | V1 yếu ở đâu, V2 đổi gì, đọc khoảng 10 phút |
| **B** | Người viết mã, người phản biện | Số đo, thuật toán, mô phỏng, kiến trúc, nguồn |
| **C** | Cả đội | Khuyến nghị cuối cùng và điều kiện bác bỏ |

---

# Phần A. Dành cho Tùng

## A1. Kết luận

**Nên làm một V2 gọn: giữ cách làm bài của V1, sửa phần hạ tầng, và thêm hai cải tiến cho đề giao diện.** Không nên viết lại từ đầu, và không nên thêm bộ chọn model.

- **Được gì:** theo mô phỏng, số lượt hết giờ giảm từ 12 xuống khoảng 7–10. Mỗi lượt làm xong tốn ít token hơn khoảng 6%.
- **Không được gì:** tổng token của cả batch gần như không đổi, vẫn khoảng 19–20 triệu. Tôi không tìm thấy cách nào có bằng chứng để đạt ≤5 lượt hết giờ hay ≤15 triệu token mà vẫn giữ chất lượng.
- **Về điểm:** V2 có cơ sở để cao hơn 86,6, nhưng tôi không dự báo con số. Từ token và thời gian không suy ra được điểm.
- **Gấp nhất không phải thuật toán:** bộ cài của V1 hiện chưa cài được trên Linux, mà vòng 2 nộp Docker. Việc này phải làm đầu tiên.

Hai từ dùng xuyên suốt: **request** là một lần gọi model; **token** là lượng chữ và ảnh gửi đi, nhận về.

## A2. V1 yếu ở đâu

### Phần lớn thời gian là chờ

```mermaid
pie showData
    title 100 lượt V1 dùng thời gian vào đâu (%)
    "Chờ tới lượt gửi" : 41.3
    "Model trả lời" : 33.0
    "Request bị treo" : 13.2
    "Chạy công cụ" : 7.8
    "Khác" : 4.7
```

Gateway chỉ cho gửi một số request mỗi phút. Hai lượt chạy song song phải chia nhau số đó. Vì vậy trong 600 giây, V1 **hết số lần được hỏi model** trước khi hết token.

### Lượt hết giờ gần như đều là đề giao diện

| Nhóm đề | Số lượt | Hết giờ | Số bước trung bình |
|---|---:|---:|---:|
| File và web | 77 | 1 | 6,6 và 11,2 |
| Màn hình Linux (X11) | 12 | 3 | 22,1 |
| Màn hình điều khiển qua HTTP | 11 | **8** | 25,1 |

Với file, một lệnh Python đọc được cả nghìn dòng. Với màn hình, model phải nhìn, bấm, rồi lại nhìn. Mỗi lần nhìn thường mất một request.

### Bốn chỗ V1 tự làm mình chậm hoặc dễ sai

1. **Tự phạt quá tay.** Bị gateway từ chối một lần là V1 giảm tốc và rất lâu mới tăng lại. 58% số request được gửi ở tốc độ thấp hơn mức cho phép.
2. **Chờ request treo quá lâu.** Một câu trả lời bình thường của vòng chính về trong tối đa 42 giây, nhưng V1 chờ 70, có khi 110 giây mới gửi lại.
3. **Chụp ảnh xong không đưa ngay.** Trên X11, model chạy lệnh chụp màn hình rồi phải tốn thêm một request chỉ để xin xem ảnh. Chuyện này xảy ra khoảng 45 lần.
4. **Ghi sổ sau khi gửi.** Nếu lệnh ghi lên web đã tới nơi mà phản hồi bị mất, V1 không biết và có thể gửi lần hai. Chưa thấy ca nào xảy ra, nhưng đây là lỗi thật trong mã.

## A3. V2 thay đổi gì

### Nhìn cạnh nhau

```mermaid
flowchart LR
    subgraph V1
        direction TB
        a1["Khảo sát đề"] --> a2["Pro nghĩ"]
        a2 --> a3["Chạy lệnh"]
        a3 --> a2
        a2 --> a4["Báo xong"]
        a4 --> a5["Soát"]
    end
    subgraph V2
        direction TB
        b1["Khảo sát đề<br/>+ cảnh báo chỗ dễ đọc sai"] --> b2["Pro nghĩ"]
        b2 --> b3["Chạy lệnh<br/>ảnh mới được đưa kèm ngay"]
        b3 --> b2
        b2 --> b4["Báo xong"]
        b4 --> b6["Mã kiểm trước:<br/>còn lần ghi nào chưa rõ?"]
        b6 --> b5["Soát, không cho xem<br/>ghi chú của người làm"]
        b7["Đồng hồ đếm<br/>số request còn lại"] -.-> b2
    end
    V1 ~~~ V2
```

### Đổi 1: gửi request khéo hơn

Khi bị từ chối, V2 nghỉ đúng tới lúc được gửi lại rồi chạy tiếp ở tốc độ cũ. Nó vẫn không bao giờ gửi quá 8 request trong một phút, nên không phải là lách hạn mức.

Khi request treo:

```mermaid
sequenceDiagram
    participant H as Harness
    participant G as Gateway
    Note over H,G: V1
    H->>G: Gửi request
    G--xH: Không trả lời
    Note over H: Chờ 70 giây
    H->>G: Gửi lại
    G-->>H: Trả lời sau khoảng 4 giây
    Note over H,G: V2
    H->>G: Gửi request
    G--xH: Không trả lời
    Note over H: Chờ 50 giây (lâu hơn nếu câu trả lời được phép dài)
    H->>G: Gửi lại
    G-->>H: Trả lời sau khoảng 4 giây
```

### Đổi 2: bớt bước thừa trên màn hình

**Ví dụ tự đặt:** cần xem danh sách đơn nghỉ phép trên màn hình Linux.

| | V1 | V2 |
|---|---|---|
| Request 1 | "Bấm vào Danh sách rồi chụp màn hình" → "đã lưu ảnh" | "Bấm vào Danh sách rồi chụp màn hình" → **có luôn ảnh** |
| Request 2 | "Cho tôi xem ảnh" → có ảnh | Đọc danh sách, làm tiếp |
| Request 3 | Đọc danh sách, làm tiếp | |

Mỗi lần như vậy bớt được một request, khoảng 15 giây.

Với màn hình qua HTTP, model hay viết lệnh `curl` để tự dò cách điều khiển màn hình, dù harness đã có sẵn công cụ và lời nhắc đã cấm. V2 không chạy lệnh dò đó, mà trả lời ngay "đã có công cụ màn hình" **kèm ảnh màn hình hiện tại**. Request không bị phí. Nếu công cụ màn hình hỏng hai lần liền, V2 mở lại đường cũ cho model.

### Đổi 3: biết mình còn hỏi được bao nhiêu lần

V1 nhắc theo số giây. V2 nhắc theo **số request còn lại**, vì đó mới là thứ sắp hết.

```mermaid
flowchart TD
    A{"Còn hỏi được<br/>bao nhiêu lần?"} -->|"trên 8"| B["Làm bình thường"]
    A -->|"7–8, đề giao diện,<br/>chưa nhập gì"| C["Nhắc: chốt danh sách,<br/>bắt đầu nhập"]
    A -->|"5–6, đề đòi tệp<br/>mà tệp chưa có"| D["Nhắc: ghi ngay<br/>phần đã chắc"]
    A -->|"3–4"| E["Chỉ ghi nốt, lưu, báo xong"]
    A -->|"1–2"| F["Báo xong"]
```

Lý do: khi hết giờ, BTC chấm những gì đang có. 7 trong 12 lượt hết giờ của V1 không có tệp mà đề yêu cầu.

### Đổi 4: ghi lên web an toàn hơn

```mermaid
stateDiagram-v2
    state "Sắp gửi" as SapGui
    state "Đã nhận" as DaNhan
    state "Bị từ chối" as BiTuChoi
    state "Không rõ" as KhongRo
    state "Đọc lại trên web" as DocLai
    [*] --> SapGui: ghi sổ trước
    SapGui --> DaNhan: web báo nhận
    SapGui --> BiTuChoi: web báo lỗi dữ liệu
    SapGui --> KhongRo: mất phản hồi
    KhongRo --> DocLai: phải đọc lại trước
    DocLai --> DaNhan: đã có bản ghi
    DocLai --> SapGui: chưa có, gửi lại
    BiTuChoi --> SapGui: sửa rồi gửi
    DaNhan --> [*]
```

Giống chuyển khoản mà mạng rớt: phải xem lịch sử giao dịch trước, không bấm chuyển lần nữa.

### Đổi 5: khảo sát nói rõ chỗ dễ đọc sai

Khi đọc PDF, V1 xóa mất cột trống trong bảng. "Nhập 120, xuất (trống), tồn 120" thành hai số 120 không rõ thuộc cột nào. V2 giữ nguyên bản khảo sát cũ và **chỉ nối thêm** một đoạn cảnh báo ngắn ở cuối. Tôi không sửa bản cũ, vì 64 trong 88 lượt đang làm xong đều đi qua nó.

## A4. Một lượt V2 chạy ra sao

```mermaid
flowchart TD
    S["Nhận đề"] --> K["Mã khảo sát:<br/>tệp, bảng, trang web, màn hình"]
    K --> Q{"Có trang scan?"}
    Q -->|"có"| R["V Pro đọc theo lô 20–25 trang"]
    Q -->|"không"| P
    R --> P["V Pro nghĩ bước tiếp theo"]
    P --> T{"Việc gì?"}
    T -->|"tính, đọc, ghi hàng loạt"| PY["Python"]
    T -->|"màn hình"| GUI["Công cụ màn hình"]
    PY --> P
    GUI --> P
    T -->|"báo xong"| M{"Mã kiểm:<br/>còn lỗi?"}
    M -->|"còn, và còn giờ"| P
    M -->|"sạch, còn giờ"| L["V Pro soát độc lập"]
    M -->|"sạch, đã muộn"| E["Kết thúc"]
    L -->|"nghi ngờ"| P
    L -->|"ổn"| E
```

## A5. Mỗi model dùng vào việc gì

| Ai làm | Việc | Vì sao |
|---|---|---|
| **V Pro**, suy luận vừa | Hiểu quy định, ra quyết định, viết mã, thao tác màn hình | Là model duy nhất có điểm thật ở vai này |
| **V Pro**, tắt suy luận | Đọc trang scan | Đúng 45/45 trường khi thử; cách biệt với hai model kia quá nhỏ để kết luận |
| **V Pro**, suy luận thấp | Soát trước khi kết thúc | Đang dùng và chạy được |
| **V Swift** | Dự phòng khi V Pro lỗi mạng ba lần liền | Có đường lui |
| **V Flash** | Chưa dùng | Là ứng viên đọc ảnh sau này |
| **Python** | Đếm, cộng, so khóa, ngày tháng, ghi hàng loạt | Đúng tuyệt đối và không tốn request |

**Vì sao không chia việc cho model nhỏ?** Ba model trừ chung một quota và dùng chung một hạn mức gửi. Đổi sang model nhỏ không rẻ hơn, chỉ thêm nguy cơ sai. Nếu làm sai rồi phải làm lại hơn khoảng 1% số việc thì đã lỗ.

## A6. Bớt token mà giữ chất lượng

93% token là phần **gửi đi**, và phần lớn là đọc lại thứ cũ: suy luận cũ, bản khảo sát, kết quả lệnh cũ.

| Cách bớt | Bớt được | Rủi ro | Quyết định |
|---|---|---|---|
| Bỏ request thừa | Khoảng 14–16 nghìn token mỗi request | Thấp | **Làm** |
| Rút bớt khảo sát dài sau vài bước | Khoảng 5% batch | Model quên một điều khoản | Viết sẵn, để tắt, thử rồi mới bật |
| Rút bớt suy luận cũ ở đề giao diện | Khoảng 4–5% batch | Model quên đã làm tới đâu | Như trên |
| Bớt soát | Khoảng 5% batch | Bỏ lọt lỗi | Không |
| Bớt ảnh | Khoảng 2–5% | Phải nhìn lại, lỗ thêm | Không |

**Một điều ngược với trực giác:** cắt hẳn một nửa phần gửi đi cũng không làm giảm số lượt hết giờ. Model đọc nhanh, chỉ viết và chờ mới chậm. Vì vậy "tiết kiệm token" và "kịp giờ" là hai bài toán khác nhau.

Hai cách rút ngữ cảnh ở trên cộng lại đáng khoảng 0,3–0,9 điểm. Chỉ cần chúng làm sai thêm một bài trên 100 là hết lãi. Đó là lý do chúng mặc định tắt.

## A7. V2 khác V1 ở đâu

| | V1 | V2 |
|---|---|---|
| Khi bị gateway từ chối | Giảm tốc lâu | Nghỉ rồi chạy tiếp |
| Khi request treo | Chờ 70–110 giây | Chờ khoảng 50 giây, tăng theo độ dài câu trả lời |
| Chụp ảnh bằng lệnh | Mất thêm một request để xem | Có ảnh ngay |
| Model tự dò màn hình | Cho chạy | Trả lời ngay kèm ảnh |
| Nhắc hết giờ | Theo giây | Theo số request còn lại |
| Ghi lên web | Ghi sổ sau | Ghi sổ trước, mất phản hồi thì phải đọc lại |
| Lệnh trước hỏng | Lệnh sau vẫn chạy | Dừng, báo lệnh nào chưa chạy |
| Báo xong khi còn lỗi và đã muộn | Ghi "đã xác nhận" | Ghi rõ còn lỗi gì |
| Người soát | Được xem ghi chú của người làm | Không được xem |
| Cài trên Linux | Không cài được | Có image chạy được |
| **Giữ nguyên** | | Khảo sát, vòng lặp, V Pro, module web, Python, sáu công cụ |

## A8. Bốn phương án đã so

```mermaid
quadrantChart
    title Vị trí tương đối, tự đánh giá
    x-axis "Dễ làm" --> "Khó làm"
    y-axis "Ít rủi ro" --> "Nhiều rủi ro"
    quadrant-1 "Để sau cuộc thi"
    quadrant-2 "Cân nhắc kỹ"
    quadrant-3 "Nên làm"
    quadrant-4 "Làm nếu còn giờ"
    "Bảo toàn": [0.18, 0.15]
    "V2 chọn": [0.30, 0.24]
    "Tiết kiệm": [0.45, 0.56]
    "Chính xác": [0.68, 0.58]
    "Đột phá": [0.85, 0.86]
```

| Phương án | Ý chính | Lượt hết giờ (mô phỏng, V1 là 15,1) | Token mỗi lượt xong |
|---|---|---:|---:|
| Bảo toàn | Chỉ sửa hạ tầng và lỗi | 12,2 | 225K |
| Tiết kiệm | Thêm việc bớt gửi lại thứ cũ | 9,3 | 190K |
| Chính xác | Tính lại hai lần trước khi ghi | 9,7 | 224K |
| Đột phá | Máy tự chụp hết các trang, biến màn hình thành bảng | 10,3 | 204K |
| **V2 chọn** | **Bảo toàn + hai cải tiến màn hình** | **9,7** | **210K** |

Bộ mô phỏng cho V1 ra 15,1 lượt hết giờ, trong khi thật là 12. Vì vậy hãy so các phương án với nhau, đừng lấy số này so thẳng với 12.

Phương án "Tiết kiệm" trông tốt nhất trên bảng. Tôi không chọn nó làm mặc định, vì lợi thế đó dựa vào giả định model không quên gì khi bị rút ngữ cảnh, mà điều này chưa được đo. Phần mã của nó vẫn được viết sẵn, sau công tắc.

## A9. Có đạt bảng mục tiêu không

| Mục tiêu V2 | V1 | V2 dự kiến | Nhận xét |
|---|---:|---:|---|
| Điểm ≥ 90 | 86,6 | Không dự báo | Có thể, nếu gần như mọi lượt được cứu đều làm đúng |
| Token ≤ 15 triệu | 19,1 | 19–20 | Không. Lượt được cứu chạy dài hơn, ăn hết phần tiết kiệm |
| Hết giờ ≤ 5 | 12 | khoảng 7–10 | Không, với các cách đã có bằng chứng |
| Request ≤ 11 mỗi đề | 13,8 | khoảng 14 | Không |
| Batch ≤ 210 phút | 246 | 214–234 | Sát nút, và thời gian batch không được tính điểm |

BTC chấm hiệu quả token theo **mỗi nhiệm vụ hoàn thành**, không theo tổng batch. Vì vậy con số nên theo dõi là token trên mỗi lượt làm đúng.

## A10. Điều tôi còn chưa chắc

- **Đề màn hình HTTP vẫn là điểm yếu lớn nhất.** V2 chỉ cứu được khoảng 1–2 trong 8 lượt đó. Tôi không tìm ra cách nào có bằng chứng chữa được hẳn.
- **Số lượt BTC chạy song song quan trọng hơn mọi cải tiến ở đây.** Nếu BTC chạy 3 lượt cùng lúc thay vì 2, phần thiệt lớn hơn tổng lợi ích của V2. Cần hỏi BTC ngay.
- **Không biết 88 lượt "xong" có bao nhiêu lượt sai.** Portal chỉ cho một điểm tổng.
- **Thử nghiệm nhỏ chỉ phát hiện được hỏng lớn.** Không ngân sách nào của đội đủ để chứng minh V2 hơn V1 dưới 5 điểm.

## A11. Tùng cần quyết ba việc

1. Đồng ý hướng "V2 gọn" hay muốn tranh luận thêm.
2. Chọn mức token để thử: 500 nghìn, 1,5 triệu hay 3 triệu. Tôi nghiêng về **1,5 triệu**.
3. Ai gửi câu hỏi cho BTC. Hai câu gấp nhất: chạy bao nhiêu lượt song song, và Docker cần theo mẫu nào.

---

# Phần B. Dành cho người phát triển và cho phản biện

## B0. Cách đọc, phạm vi và đính chính

### Nhãn bằng chứng

| Nhãn | Nghĩa |
|---|---|
| **[Đ]** | Đo từ log của batch V1 (100 lượt, 1.505 lần gửi) |
| **[C]** | Đọc từ mã V1, commit `b2d8aac` |
| **[B]** | BTC ghi trong thể lệ, tài liệu API hoặc README của kit |
| **[T]** | Tính từ số đo, có điều kiện ghi kèm |
| **[M]** | Mô phỏng offline; hành vi của model được giả định giữ nguyên |
| **[P]** | Kết quả của paper hoặc sản phẩm khác, chưa chắc đúng trên VNPT |
| **[G]** | Giả thuyết hoặc giả định |
| **[?]** | Chưa kiểm chứng |

### Phạm vi

- 0 request tới VNPT, 0 token của đội. Không sửa harness, không sửa dữ liệu V1, không commit.
- Log V1 chỉ được đọc bằng mã để lấy metadata: tên công cụ, thời gian, số token, độ dài, mã lỗi, tọa độ, cờ có/không. Không đọc nội dung đề, lời giải, ảnh hay dữ liệu nghiệp vụ.
- Vài phép phân loại phải cho mã chạy biểu thức chính quy trên chữ của lệnh bash để ra cờ (ví dụ "lệnh này có `curl` không"). Chỉ in ra cờ và số đếm.
- Hai sự cố phạm vi: một nhóm lỡ in tên một đề và vài dòng ghi chú về bộ chấm mẫu ra terminal; một nhóm đọc các chỉ số trong `result.json` của những job khác. Không số nào từ hai việc đó được dùng ở đây.
- 12 nhóm nghiên cứu (A–L), 3 nhóm phản biện (M, N, O), một người tổng hợp. Các con số then chốt đã được tính lại độc lập; chỗ hai cách tính lệch nhau thì báo cáo ghi cả hai.

### Đính chính so với báo cáo V1

Khi kiểm lại, tôi thấy báo cáo `VNPT_V1_86_6_RESEARCH.md` có sáu chỗ cần sửa. Tôi không sửa file đó; các kết luận dưới đây thay thế nó.

| # | Báo cáo V1 viết | Đúng là |
|---|---|---|
| 1 | Phép so ba model duy nhất không ghi chất lượng | Có ghi, cho việc đọc ảnh: Pro 45/45, Flash 44/45, Swift 44/45 trên 60 trang; với lô 30 trang, Flash 42/45, Pro 38/45. Flash còn đúng 16/20 ở bài áp quy định |
| 2 | 2 lượt đi qua nhánh "quá 520 giây" của `finish()` | 3 lượt: hai lượt ở lần gọi `finish` đầu, một lượt ở lần thứ hai |
| 3 | 12 lần soát bị cắt | 11 lần bị cắt vì độ dài, 1 lần trả rỗng |
| 4 | Gộp mọi đề giao diện thành một nhóm "GUI" | Hai nền khác hẳn nhau: desktop HTTP hết giờ 8/11 lượt, X11 3/12 lượt |
| 5 | Khuyến nghị cuối: bắt buộc khai báo "lệnh cuối" để gộp `finish` | Yếu hơn tôi viết: không cứu được lượt hết giờ nào, và khoảng 1/3 số lần kiểm sạch vẫn dẫn tới sửa thêm (mục B5) |
| 6 | Giữ 3 bước gần nhất thì bớt 4,1% token | Chỉ khoảng 1,6% nếu vẫn giữ phần suy luận rút gọn 1.100 ký tự |

---

## B1. Số đo mới từ 100 lượt V1

### B1.1 Thời gian đi đâu [Đ]

| Nhóm | Lượt | Giây TB | Model trả lời | Request treo | Đọc ảnh, soát | Chờ nhịp và chạy công cụ | Request thành công/lượt | Token/lượt |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Desktop HTTP, hết giờ | 8 | 572 | 16% | 21% | 0% | 63% | 25,5 | 290K |
| Desktop HTTP, xong | 3 | 468 | 18% | 23% | 0% | 59% | 24,7 | 262K |
| X11, hết giờ | 3 | 564 | 33% | 9% | 0% | 58% | 34,3 | 517K |
| X11, xong | 9 | 340 | 25% | 19% | 2% | 53% | 19,0 | 222K |
| File và web, hết giờ | 1 | 545 | 9% | 52% | 4% | 34% | 20,0 | 298K |
| File và web, xong | 76 | 207 | 28% | 9% | 13% | 50% | 10,6 | 160K |

Hai điều rút ra:

- **Trên desktop HTTP, lượt xong và lượt hết giờ dùng số request gần bằng nhau.** Khác biệt là chúng dùng request vào việc gì. Mẫu chỉ 3 so với 8 lượt, nên đây là gợi ý.
- **Trên X11, lượt hết giờ thật sự dài hơn** (34 so với 19 request). Hai nền cần hai cách chữa.

### B1.2 Desktop HTTP: 276 bước dùng vào việc gì [Đ]

| Việc | Bước | Giây | Tỉ lệ giây | TB mỗi lượt xong | TB mỗi lượt hết giờ |
|---|---:|---:|---:|---:|---:|
| Lệnh bash và việc khác | 84 | 1.687 | 29% | 6,3 | 8,1 |
| – trong đó dò dịch vụ bằng `curl` | 51 | 1.045 | 18% | | |
| Bấm rồi nhìn | 61 | 1.119 | 19% | 6,3 | 5,2 |
| Nhập liệu | 35 | 973 | 16% | 4,3 | 2,8 |
| Mở địa chỉ | 45 | 887 | 15% | 3,7 | 4,2 |
| Cuộn để đọc | 37 | 765 | 13% | 3,3 | 3,4 |
| Thu phóng | 8 | 353 | 6% | 0 | 1,0 |
| Chỉ nhìn | 6 | 127 | 2% | | |

- Trung vị tới lần gọi công cụ màn hình đầu tiên là 65 giây (X11: 11 giây). Trung vị tới lần nhập liệu đầu tiên là 274 giây (X11: 109 giây), chỉ tính các lượt có nhập.
- Ba lượt HTTP không nhập liệu lần nào; cả ba hết giờ.
- 157/192 lời gọi `gui` không chứa thao tác nhập.
- 23 trong 51 bước dò nằm ở **một** lượt. Mười lượt còn lại chỉ mất khoảng 57 giây mỗi lượt cho việc này.
- V1 đã gửi sẵn ảnh màn hình đầu tiên ([agent.py:320–323](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/agent.py#L320-L323)) và đã cấm đi đường khác ([prompts.py:40](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/prompts.py#L40)). Model vẫn dò. Dặn thêm bằng chữ vì vậy khó có tác dụng.

### B1.3 X11: model tự viết kịch bản [Đ]

- 8/12 lượt tự dùng `xdotool` và `import` trong bash, tổng 85–90 bước tùy cách đếm.
- 43–45 bước chỉ để mở ảnh mà bash vừa chụp: 620–665 giây, khoảng 0,66 triệu token.
- 34/46 đường dẫn ảnh được mở có nguyên văn trong lệnh ngay trước.

### B1.4 Token: phần lớn là đọc lại [Đ]

Vòng chính dùng 17,81 triệu trong 19,13 triệu token. Đầu vào chiếm 93,3% toàn batch.

| Thành phần đầu vào vòng chính | Mọi lượt | Riêng lượt GUI | Riêng lượt không GUI |
|---|---:|---:|---:|
| Suy luận cũ gửi lại | 22,8% | 30,6% | |
| Bản khảo sát | 20,0% | gần 0 | 31,3% |
| Kết quả công cụ | 17,6% | | |
| Lời nhắc hệ thống và khai báo công cụ | 11,4% | | |
| Ảnh | 11,1% | 24,3% | |
| Tham số lệnh cũ | 9,1% | | |
| Đề bài | 6,2% | | |

Phần còn lại là khung tin nhắn và sai số quy đổi.

- Suy luận **sinh ra** khoảng 0,60 triệu token; suy luận **gửi lại** khoảng 3,74 triệu [T]. Gửi lại đắt gấp sáu.
- Trung vị mỗi lượt 151.544 token, p90 là 391.232, lớn nhất 620.991.
- Lượt hết giờ tốn trung bình 347.507; lượt xong 170.018.
- 23 lượt GUI chiếm 34,8% token.

### B1.5 Bộ giữ nhịp tự phạt mình [Đ]

- V1 hạ một bậc nhịp sau mỗi 429 và cần 12 lần thành công liên tiếp mới lên lại ([llm.py:50–52, 98–109](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/llm.py#L50-L109)).
- 880/1.505 lần gửi (58%) diễn ra ở nhịp 6 hoặc 7 thay vì 8.
- 429 theo giây trong phút: giây 0–19 là 0/578; giây 20–59 là 78/927.
- Đếm theo **phút đồng hồ**, tỉ lệ 429 có tăng theo số request harness đã gửi trong phút đó:

| Đã gửi trong phút | 0 | 1–2 | 3–4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|
| Bị 429 | 0/247 | 5/489 | 27/446 | 32/186 | 13/100 | 1/37 |
| Tỉ lệ | 0% | 1,0% | 6,1% | 17,2% | 13,0% | 2,7% |

- Sau khi phân tầng theo giây trong phút, tỉ số chênh giữa "đã gửi từ 4" và "đã gửi dưới 4" còn 1,5.
- **Tự đính chính:** bản nháp đầu của tôi chỉ xét cửa sổ trượt 60 giây, thấy tỉ lệ 429 không tăng (đã gửi 5: 7,6%; đã gửi 7: 2,0%) và kết luận 429 không liên quan tới tải của mình. Nhóm phản biện M bác điều đó, và phép đếm ở trên cho thấy M đúng.
- Cách hiểu hợp nhất với số liệu: hạn mức đếm theo phút đồng hồ, có nguồn khác dùng chung **[G]**. Hạ nhịp có bớt được một ít 429, nhưng giá phải trả lớn hơn: khi mô phỏng có tính tải của chính mình, bỏ việc hạ nhịp làm 429 tăng từ 79 lên 99 lần mỗi batch, đổi lại nhóm hết giờ nhanh hơn 34 giây **[M, nhóm M]**.
- Tối đa 8 request được nhận trong một phút (36 phút đạt mức này). V1 chưa từng thử cao hơn, nên trần thật chưa biết.

### B1.6 Request treo là treo, không phải chậm [Đ]

| Vai | Hỏng / đã gửi | Lần thành công chậm nhất |
|---|---:|---:|
| Đọc ảnh | 9/83 | 28,0 giây |
| Vòng chính, đề GUI | 28/569 | 42,4 giây (chung vòng chính) |
| Vòng chính, đề khác | 11/696 | |
| Người soát | 1/79 | 52,4 giây; 3/78 vượt 45 giây |

- Request có ảnh treo 37/652 (5,7%); không ảnh 12/775 (1,5%). Đây là tương quan, có thể do loại đề.
- Bản gửi lại xong trong trung vị khoảng 3,8 giây. Request của lượt khác chạy cùng lúc vẫn ở tốc độ thường.
- Treo hay xảy ra theo cụm trong cùng một lượt (26 cặp so với 11,5 kỳ vọng, p≈0,004).

### B1.7 Câu trả lời bị cắt và `finish` lặp [Đ]

- 9 câu của vòng chính bị cắt vì chạm trần 5.000 token. Ba câu trong đó vẫn kèm lệnh bash **rỗng**; V1 chạy lệnh rỗng rồi báo "(no output)" thay vì báo câu trả lời bị cắt.
- 24 lần `finish` bị trả về để tự rà lại. 16 lần, model gọi `finish` lại ngay mà không làm gì ở giữa: 382.058 token.
- Tổng chi phí của soát và các vòng sau nó: 1,56 triệu token, 8,1% batch.
- Cả 62 kết luận "ok" của người soát chỉ là hai ký tự, không kèm bằng chứng.

---

## B2. Giao diện đồ họa (ưu tiên số một)

### B2.1 Trả lời mười câu hỏi bắt buộc

**1. Vì sao đề giao diện tốn nhiều bước hơn web và file?** [Đ]
- Web và file đọc hàng loạt bằng mã: một lệnh lấy hết danh sách. Trên màn hình, mỗi khung hình đổi lấy một ảnh, và thường là một request.
- Kết quả: 22–25 bước mỗi lượt, so với 11,2 (web) và 6,6 (file).
- Mỗi bước HTTP tốn 21,9 giây: model nghĩ 3,5; công cụ 3,7; chờ nhịp 10,0; mất vì treo và 429 là 4,7. Hai phần ba thời gian không phải là nghĩ hay thao tác.

**2. Có gửi ít ảnh hơn được không?** Được, nhưng gần như không nhanh hơn. [T]
- Ảnh chỉ chiếm 7,9% token batch (1,51 triệu).
- Giữ 1 ảnh thay vì 3 bớt 5,0% token, nhưng chỉ nhanh hơn khoảng 2 giây mỗi lượt. Nếu nó làm phát sinh 4 lần phải nhìn lại thì lỗ cả token.
- Giữ 2 ảnh bớt 2,4%, ít rủi ro hơn. Chỉ gửi vùng thay đổi, hoặc hạ độ phân giải: loại, vì mất ngữ cảnh và chữ nhỏ khó đọc.

**3. Có giữ được tọa độ và trạng thái giữa các bước không?** Được một phần. [Đ, T]
- 23–24% cú bấm lặp lại đúng vị trí cũ, nên tọa độ cũ có giá trị.
- Tọa độ hết hiệu lực khi đổi trang, mở hộp thoại, đổi độ phóng, hoặc cuộn mà không rõ độ dịch.
- Trong bảng, **neo chỉ quanh nút là nguy hiểm**: cuộn đúng một dòng thì vùng nút 64×32 khớp hoàn toàn, tức là bấm nhầm bản ghi. Phải neo cả dải dòng.

**4. Phân biệt thay đổi thật với thay đổi không liên quan thế nào?** [M offline]
- V1 so MD5 toàn ảnh, nên con trỏ nhấp nháy cũng thành "đã đổi" ([gui.py:145–163](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/box/gui.py#L145-L163)).
- Cách tốt hơn: chụp 3 ảnh khi **không** thao tác để biết vùng nào tự đổi, rồi so theo ô 16 px và bỏ vùng đó ra.
- Không được lọc theo kích thước: dấu tích 14×14 chiếm 2 ô, đúng bằng con trỏ. Hãy báo **vị trí** đã đổi, đừng kết luận thay model.

**5. Có chạy được nhiều thao tác an toàn mà không hỏi model không?** Có, và V1 đã làm: trung bình 3,4 thao tác mỗi lời gọi. Cái còn thiếu là cuộn đọc tới hết trang, và trả ngay ảnh mà lệnh bash vừa chụp.

**6. Phát hiện bấm lặp vô ích thế nào?** Nhớ (loại thao tác, ô tọa độ, vùng ảnh đích) kèm "lần trước có tác dụng không". Nhưng đây **không** phải lỗi lớn: chỉ 11 lần bấm lại và 9 lần báo không đổi trên 280 lời gọi [Đ].

**7. Làm sao giảm 20–40% request giao diện?** Bằng chứng không ủng hộ mức đó.

| Cơ chế | Bước bỏ được (trần) | Kỳ vọng | Trạng thái |
|---|---:|---:|---|
| X11: bash trả luôn ảnh vừa chụp | 41–45 | 33–41 | Vào lõi |
| HTTP: trả lời ngay lệnh dò dịch vụ màn hình | 49 | 12–25 | Vào lõi |
| HTTP: cuộn đọc tới hết | 23–37 | 8–20 | Thử sau |
| X11: bash bấm rồi mới chụp | 10 | 5 | Đi kèm cơ chế đầu |
| Gộp mở địa chỉ, gộp thu phóng | 11 | 5 | Thử sau |
| **Tổng trên 541 bước** | **136 (25%)** | **59–96 (11–18%)** | |

Muốn vượt 25% phải đổi cách làm: máy tự đi hết các trang (kiến trúc KT4, mục B11), hoặc phát lại thao tác mẫu. Hướng phát lại đã bị số liệu bác: 0/8 lượt HTTP hết giờ có lặp lại cùng một khuôn nhập từ 3 lần.

**8. Phương pháp nào thật sự hợp với X11 và desktop ảo của kit?** [C]

| Dùng được | Không dùng được |
|---|---|
| `xdotool`, ImageMagick `import`, so ảnh bằng Python thuần, `zlib` để giải nén PNG | Cây trợ năng, DOM, UI Automation: HTTP chỉ trả ảnh |
| API HTTP `screenshot` và `action` nêu trong đề | OmniParser, Set-of-Marks, SeeClick: cần model phát hiện riêng, trái luật "không dùng mô hình khác" |
| So khớp vùng ảnh, tìm độ dịch cuộn | OCR cục bộ: BTC chưa trả lời |

**9. Tránh bấm nhầm khi chạy nhiều thao tác thế nào?** Ba lớp: dừng chuỗi ở lỗi đầu tiên và nói rõ thao tác nào **chưa** chạy; thao tác ghi phải là thao tác **đầu** của lời gọi, tức là model đã nhìn form điền xong; với bảng, neo cả dải dòng.

**10. Khi nào phải nhìn lại màn hình?**

| Tình huống | Quy tắc |
|---|---|
| Trang hoặc hộp thoại chưa từng thấy | Phải nhìn |
| Mở danh sách chọn hoặc menu | Phải nhìn, vì vị trí mục phụ thuộc lựa chọn hiện tại |
| Trước thao tác không hoàn tác | Phải nhìn form đã điền |
| Sau thao tác ghi | Phải nhìn, và đọc lại từ danh sách chứ không chỉ màn hình ngay sau bấm |
| Điền nhiều ô trên một form đã thấy | Không cần nhìn giữa chừng |

### B2.2 Thuật toán đưa vào lõi V2

```python
# agent.py, nhánh bash và gui trong dispatch()
def run_calls(calls):
    stop = None                                   # lý do dừng chuỗi
    for c in calls:
        if stop and c.name != "finish":
            reply(c, f"[NOT RUN: {stop}]"); continue
        if c.name == "bash":
            if gui == "http" and screen_ok and targets_screen_service(c.command) and not valve_open:
                reply(c, "[NOT RUN: the harness already drives this screen; use the gui tool. "
                         "Files and Python still work in bash.]", images=[grab()])   # request không bị phí
                blocked += 1; continue
            t = box_clock(); r = sh(c.command)
            new = new_images("/tmp", since=t, readable=True) if gui else []
            reply(c, r.text + names(new[:-2]), images=label_with_time(new[-2:]))
            if r.rc != 0: stop = "an earlier command in this reply failed"
        elif c.name == "gui":
            r = gui_actions(c.actions)
            if r.dropped_shots: r.text += f"[{r.dropped_shots} earlier shots were not shown]"
            reply(c, r.text, images=r.shots)
            if r.error: stop = r.error            # V1 bỏ sót vì kết quả là danh sách
            gui_failures = gui_failures + 1 if r.error else 0
            valve_open |= gui_failures >= 2       # van xả: gui hỏng thì cho dùng bash
        elif c.name == "finish":
            finish(failed=bool(stop))

def targets_screen_service(cmd):
    # CHỈ đúng khi lệnh gọi mạng tới đúng máy chủ màn hình lấy từ đề, và là lệnh đơn mục đích.
    return calls_network(cmd) and screen_host in cmd and not also_does_other_work(cmd)
```

**Vì sao trả kèm ảnh khi chặn.** Lệnh bị chặn vẫn tốn một request. Trả ngay màn hình hiện tại biến request đó thành một lần nhìn.

**Giới hạn phải nói trước.**
- Bộ chặn theo máy chủ chỉ trúng 49/78 lần dò [Đ, nhóm M]; 37% lọt qua.
- 23/51 bước dò nằm ở một lượt. Với mười lượt kia, lợi ích khoảng 2,6 bước mỗi lượt.
- Lệnh vừa tải tệp hợp lệ vừa chạm dịch vụ màn hình phải được chạy bình thường. Nghi ngờ thì cho chạy.

### B2.3 Thuật toán để thử, sau công tắc

```python
# box/gui.py: thao tác đọc cuộn, chỉ ĐỌC, ảnh đi thẳng vào vòng chính
def read(x, y, max_shots=6, budget=20.0):
    shots = [settle()]
    while len(shots) < max_shots and elapsed() < budget:
        scroll(x, y, dy=0.8 * page)               # chừa 20% phần trùng
        f = settle()
        if same_outside_volatile(f, shots[-1]): return shots, "END OF PAGE REACHED"
        shots.append(f)
    return shots, f"STOPPED after {len(shots)} shots; more may exist below"

# box/gui.py: chuỗi có neo
Frames = deque(maxlen=8)          # khung ĐÃ GỬI cho model
Tried  = deque(maxlen=12)         # (loại, x//8, y//8, băm vùng) -> có tác dụng không
def click(a, i):
    if a.commit and i > 0: return stop("look at the filled form before the final write")
    band = row_band(a.y)          # cả dải dòng, không chỉ quanh nút
    if not any(equal_outside_volatile(f, cur, band) for f in Frames): return stop("target differs from what you saw")
    if Tried.get(key(a)) is False: return stop("this spot did not respond last time")
```

- `read` không đi qua người đọc phụ, nên không thêm đường đọc sai mới. Rủi ro còn lại: cuộn trên ô số hoặc danh sách chọn có thể đổi giá trị; vì vậy tọa độ cuộn phải nằm ngoài vùng nhập.
- Vì sao chỉ thử: lượt xong và lượt hết giờ cuộn như nhau (3,3 và 3,4 bước), 18/28 chuỗi cuộn chỉ dài một bước, và V1 đã cho chụp nhiều ảnh mà model hầu như không dùng (1,0–1,18 ảnh mỗi lời gọi) [Đ].

### B2.4 Chi phí và điểm hòa vốn của việc đọc gộp [T, nhóm N]

Giả định: một bước HTTP tốn 12K token và 18 giây; mỗi màn hình thêm 3,2 giây, 900 token ảnh.

| Cách đọc | Token thêm | Giây thêm | Request thêm | Phải bỏ được ít nhất (bước) |
|---|---:|---:|---:|---:|
| Trang chỉ có 1 màn hình | ~0 | 3 | 0 | luôn lỗ |
| 4 màn hình, ảnh đi thẳng | 10,8K | 16 | 0 | 0,9 |
| 6 màn hình, ảnh đi thẳng | 16,2K | 22 | 0 | 1,4 |
| 6 màn hình, qua người đọc phụ, chỉ trích 2.000 ký tự | 15,4K | 36–44 | 1 | 2,4 |
| 12 màn hình, qua người đọc phụ, giữ đủ chữ | 98K | 70–78 | 1 | 8,1 |
| Tự đi 8 trang, 16 màn hình (KT4) | 46K | 113–128 | 3 | 7,1 trên tối đa 14,3 |

Hai kết luận: ảnh đi thẳng luôn hơn người đọc phụ ở cỡ này; và tự đi hết các trang phải xóa được một nửa số bước điều hướng mới hòa vốn.

---

## B3. Ngữ cảnh, bộ nhớ và trạng thái

### B3.1 Phải giữ, có thể bỏ, nên để ngoài

| Giữ nguyên trong ngữ cảnh | Bỏ hoặc rút được bằng mã | Để trong container, lấy lại khi cần |
|---|---|---|
| Đề bài nguyên văn | Ảnh ngoài vài tin nhắn gần nhất | Bản khảo sát đầy đủ |
| Khai báo công cụ | Kết quả công cụ cũ dài | Đầu ra lệnh đầy đủ (V1 đã làm) |
| Bản khảo sát (ít nhất vài bước đầu) | Tham số lệnh cũ dài (V1 đã làm) | Ảnh màn hình (V1 **chưa** lưu, bỏ là mất hẳn) |
| Sổ các lần ghi | Suy luận cũ, **chỉ khi** quyết định đã được ghi ra chỗ khác | Bản chép trang scan |

### B3.2 Trả lời các câu hỏi

- **Mã có tự quản lý ngữ cảnh mà không cần gọi thêm LLM không?** Có. Mọi quy tắc ở bảng trên đều tất định. Tóm tắt bằng LLM bị loại vì tốn request, thứ đang khan hiếm nhất.
- **Khi nào nén gây hại?** Khi nó làm phát sinh bước. Ở lượt không giao diện, bớt 4,8–8,6% đầu vào là lỗ nếu thêm trung bình 0,4–0,8 bước [T]. Một nghiên cứu thấy chính sách nén theo số bước làm tăng 10–27% số lời gọi [P].
- **Có bỏ được suy luận cũ mà vẫn hợp với API VNPT không?** Tài liệu chỉ buộc giữ nguyên tin nhắn assistant có `tool_calls` và trả đủ một tin nhắn tool cho mỗi `tool_call_id` [B]. V1 đã cắt suy luận cũ mà không gặp lỗi 400 nào [Đ]. Nhưng **chưa từng** gửi một bước cũ thiếu hẳn trường này, nên bỏ hẳn vẫn là [?].
- **Rủi ro lớn nhất khi bỏ:** 81% bước giao diện không có chữ hiển thị nào. Quyết định chỉ nằm trong suy luận [Đ].
- **Có thôi gửi lại khảo sát sau khi trích dữ kiện không?** Không nên bỏ hẳn. Khoảng 85% nội dung khảo sát trộn quy định với hồ sơ; chỉ 7% là dữ liệu có cấu trúc mà mã chắc chắn phân loại được [Đ].
- **Giữ điều khoản nghiệp vụ bằng cách nào?** Không tóm tắt điều khoản. Giữ nguyên văn trong khảo sát; chỉ rút phần đã có đường dẫn lấy lại.

### B3.3 Mức tiết kiệm thực tế

Đây là phép phát lại tĩnh trên 100 lượt: tính lại toàn bộ prompt theo từng chính sách, nên không cộng trùng.

| Chính sách | Nhóm | Tiết kiệm trong nhóm | Hòa vốn (bước thêm mỗi lượt) | % toàn batch |
|---|---|---:|---:|---:|
| Giữ 3 suy luận, bỏ phần cũ, có ghi chú; 2 ảnh | Giao diện | 24,9% | 6,9 | 8,6% |
| – chỉ tính lượt đã xong | Giao diện | | | 4,4% |
| Bản nhẹ: 3 suy luận đủ, phần cũ còn 400 ký tự, 2 ảnh | Giao diện | | | 3,7–5,2% |
| Kết quả công cụ cũ từ 3 bước còn 300 ký tự | Không giao diện | 8,6% | 0,79 | |
| Khảo sát còn 6.000 ký tự từ lời gọi 6 | Không giao diện | 8,3% | 0,77 | |
| Khảo sát trên 8.000 ký tự: sau 3 lời gọi còn 40% | 33 lượt chịu tác động | | 2,2 mỗi lượt chịu tác động | 5,9% |
| Bản nhẹ: giữ 4.000 ký tự sau 5 lời gọi | Không giao diện | | 0,8 | 5,5% |

Hai con số hòa vốn 0,8 và 2,2 không mâu thuẫn: một bên chia cho cả 77 lượt, một bên chỉ chia cho 33 lượt có khảo sát dài.

**Phán quyết.** Cả hai bản nhẹ cộng lại bớt khoảng 1,8–2,0 triệu token, tức khoảng 10% batch, đáng 0,3–0,9 điểm tùy công thức chưa công bố. Làm sai thêm khoảng 0,3–1 bài trên 100 là lỗ. Vì vậy chúng nằm **sau công tắc, mặc định tắt**, và chỉ bật khi phép thử so cặp không làm hỏng bài nào.

### B3.4 Trạng thái nhiệm vụ mười trường: không dùng

| Cách | Token ra mỗi lượt | Thời gian |
|---|---:|---:|
| Mười trường, viết lại mỗi bước | ~10.400 | ~58 giây |
| Gửi lại cả danh sách sau mỗi mục | ~18.000 | ~101 giây |
| Model ghi danh sách việc một lần, mã tự cập nhật | ~900 | ~5 giây |

- Mục tiêu và ràng buộc đã có nguyên văn trong đề, viết lại chỉ thêm chỗ sai.
- Việc xong/chưa xong phải do **mã** ghi. Model tự khai "đã xong" là nguồn sai quen thuộc: báo xong sai chiếm 45–76% số ca hỏng trong một nghiên cứu [P].
- Log V1 gần như không có dấu hiệu quên: 0 lần gọi giống hệt lần thứ ba trên 1.363 lần gọi công cụ [Đ]. Bộ nhớ không phải nút thắt.
- Dặn model tự viết danh sách việc ra chữ gần như thất bại: 4/23 lượt giao diện không có chữ nào, chỉ 4/23 có tin trên 600 ký tự [Đ].

### B3.5 Thay bằng gì

Cái V1 thiếu không phải trí nhớ mà là **sổ trạng thái ghi**. Thiết kế gồm hai tệp:

```json
// journal.jsonl: chỉ mã ghi, chỉ nối thêm. Vào lõi, cho web.
{"key":"POST /don/17/duyet","st":"sending|accepted|rejected|unknown|seen","t":312.4,"http":302}
// plan.json: model ghi một lần, tùy chọn. Chỉ để CẢNH BÁO thiếu/thừa, không chặn.
{"source_count":24,"items":[{"id":"k3","act":"approve","why":"Đ5.2","src":"qc.pdf#3"}]}
```

`plan.json` để sau công tắc và chỉ dùng cho web. Lý do: danh sách và lệnh ghi cùng sinh từ một lần hiểu, nên nếu hiểu sai luật thì đếm vẫn đủ mà giá trị vẫn sai. Nó bắt được thiếu, thừa và trùng, không bắt được hiểu sai.

### B3.6 Mã giả dựng prompt

```python
CORE  = dict(think=4, stub=1100, images=3, tool_keep=5, tool_cut=700)      # đúng như V1
LIGHT = dict(think=3, stub=400,  images=2, tool_keep=5, tool_cut=700)      # sau công tắc, chỉ giao diện
def build_prompt(state):
    p = LIGHT if state.gui and cfg.gui_light else CORE
    out = [system, user(task + survey(state))]
    for m in state.history:
        x = copy(m); age = state.step - m.step
        if age > p.think and m.reasoning: x.reasoning = head_tail(m.reasoning, p.stub)   # không bao giờ xóa hẳn
        if m.role == "tool" and age >= p.tool_keep: x.text = cut(m.text, p.tool_cut, path=m.file)
        if has_image(m) and m not in last(p.images): x = replace_image(m, "[image saved: /tmp/w/shot_N.png]")
        out.append(x)
    assert every_tool_call_has_one_answer(out)
    return out

def survey(state):
    s = state.card
    if cfg.survey_light and not state.gui and len(s) > 8000 and state.calls > 5:
        return s[:4000] + f"\n[rest of the survey: /tmp/w/survey.txt, sections: {headings(s)}]"
    return s
```

---

## B4. Chọn model và mức suy luận

### B4.1 Kết luận

Giữ **V Pro, suy luận medium, cố định** ở vòng chính. Không đưa bộ chọn model vào V2. Lý do nằm ở số liệu, không phải ở sự thận trọng:

1. Ba model dùng chung quota và chung nhịp, nên không có chênh lệch giá để khai thác. Các nghiên cứu định tuyến tiết kiệm được là nhờ model lớn đắt gấp 10–50 lần [P].
2. Medium đã tự co giãn: trung vị khoảng 213 token suy luận mỗi bước, p90 khoảng 1.276; 10% số bước chứa 48% tổng suy luận [Đ].
3. Tín hiệu báo trước bước khó rất yếu: gộp 14 tín hiệu chỉ đạt AUC 0,72. Ngay sau lỗi, chỉ 6% bước cần nghĩ dài [Đ].
4. Ở lượt giao diện hết giờ, model trả lời chỉ mất khoảng 4 giây trong mỗi nhịp 20 giây. Đổi model nhanh hơn không gỡ được chờ nhịp.

### B4.2 Tám phương án

| # | Phương án | Token | Thời gian | Hòa vốn | Phán quyết |
|---|---|---|---|---|---|
| 1 | Pro, bớt gửi lại suy luận cũ | −4 đến −8% | ~0 | dưới 1 bước thêm/lượt | Sau công tắc, bản nhẹ |
| 2 | Pro, mức suy luận theo trạng thái | −5 đến −7,5% **nếu** low sinh 30–50% của medium | 8–11 giây/lượt | 0,6–0,9 bước/lượt | Chưa. Phép thử chỉ đủ loại, không đủ chứng nhận |
| 3 | Swift làm chính | chưa đo | chưa đo | Không được thêm bước | Không. Không có điểm nào cho Swift ở vòng chính |
| 4 | Flash cho thao tác đơn giản | ~0 | có thể nhanh hơn | dưới 1% phải làm lại | Không |
| 5 | Ba model theo vai | ~0 (đọc ảnh chỉ 2,6% token) | đọc ảnh nhanh hơn ~2 lần | Độ đọc không kém | Thử riêng việc đọc ảnh, ưu tiên thấp |
| 6 | Chuyển model khi thất bại | ≥0 | tăng | dưới 1% | Chỉ khi **gateway** hỏng, không phải khi bài khó |
| 7 | Để Python thay một bước | −15,9K mỗi bước bỏ | −20 giây mỗi bước | Mã phải đúng | Có, đây là đòn chính |
| 8 | Đề xuất: 7 + Pro medium cố định, đổi model chỉ khi gateway hỏng | cộng dồn chưa đo | giảm | như 7 | **Chọn** |

### B4.3 Bảng quyết định

| Công việc | Dữ kiện | Model ứng viên | Reasoning | Điều kiện chuyển cấp | Rủi ro |
|---|---|---|---|---|---|
| Vòng chính | Chỉ Pro có điểm thật (86,6). Flash, Swift chưa đo ở vòng này | Pro | medium | Không | Tốn token suy luận gửi lại |
| Áp quy định nhiều điều kiện | Flash 16/20. Pro và Swift chưa đo trên cùng bộ | Pro | medium | Mã tính lại không khớp thì tính lại từ dòng nguồn | Sai mà không có tín hiệu |
| Đọc scan, ảnh | 60 trang: Pro 45/45, Flash và Swift 44/45. Lô 30: Flash 42/45, Pro 38/45. Mỗi cấu hình chạy một lần | Pro; Flash là ứng viên | tắt | Thiếu trang hoặc dấu quan trọng mâu thuẫn | Tự thêm dấu, nhầm cột |
| Thao tác màn hình | 11/23 hết giờ. Flash, Swift chưa đo | Pro | medium | Không | Đổi model không gỡ được chờ nhịp |
| Câu trả lời bị cắt | n = 9 | Pro | medium, nới trần token | Bị cắt lần hai thì tắt suy luận | Mẫu nhỏ |
| Soát độc lập | 11/78 bị cắt; trên ca có đáp án bắt 2/4 lỗi | Pro | low | Không kết luận thì ghi "không kết luận" | Báo sạch nhầm |
| Gateway hỏng kéo dài | Chưa đo treo theo model | Swift | bật | Pro lỗi mạng hoặc 5xx ba lần liền. **Không** dùng cho 429 | Đổi model giữa chừng làm lệch hành vi |
| Đếm, ghép khóa, đối chiếu, ngày tháng, tiền | Tất định | Python | – | Dữ liệu lệch khuôn thì đưa về model | Mã đúng nhưng luật sai |

### B4.4 Nhiệt độ

- Giữ 0,6. Hạ về 0 không bảo đảm ổn định: trên SWE-bench độ lệch giữa các lần chạy không giảm [P], và một model giao diện còn tệ đi khi giải mã tất định [P].
- Bỏ việc cộng 0,3 sau khi quá giờ ([llm.py:275–276](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/llm.py#L275-L276)). Request treo không liên quan tới nội dung, nên tăng nhiệt độ chỉ thêm biến động.

```python
def choose(role, s):
    if s.net_or_5xx_streak >= 3 and s.time_left > 60 and role != "reader":
        return SWIFT, "on"                       # bỏ reasoning_content của Pro khi chuyển
    if role == "reader":  return PRO, "off"
    if role == "auditor": return PRO, "low"
    if s.cut_streak >= 2: return PRO, "off"
    return PRO, "medium"
```

---

## B5. Công cụ và chạy mã

### B5.1 1.226 bước của V1 là những gì [Đ]

| Loại bước | Bước | Token | Giây |
|---|---:|---:|---:|
| Công cụ màn hình | 269 | 3,08M | 5.363 |
| Bash có chạm đầu ra hoặc ghi | 210 | 3,55M | 4.061 |
| Bash phân tích dài | 189 | 2,80M | 3.328 |
| `finish` riêng, lần đầu | 88 | 1,44M | 1.503 |
| X11: bash với `xdotool`, `import` | 90 | 1,31M | 1.327 |
| Bash chỉ đọc, dưới 200 ký tự | 78 | 1,25M | 1.122 |
| HTTP: bash gọi dịch vụ | 74 | 0,68M | 1.395 |
| Xem ảnh khác | 57 | 0,73M | 985 |
| X11: xem ảnh vừa chụp | 45 | 0,66M | 665 |
| Lệnh lỗi hoặc quá giờ | 40 | 0,68M | 836 |
| Bước ngay sau lỗi | 38 | 0,66M | 714 |
| `finish` riêng, lần sau | 24 | 0,53M | 442 |
| Đọc lại đầu ra đã lưu; không gọi công cụ; khác | 24 | 0,42M | 671 |

### B5.2 Số bước tối thiểu

| Kịch bản | Bước mỗi đề | Ghi chú |
|---|---:|---|
| V1 | 12,3 | |
| Chỉ trả ảnh ngay | 11,8 | Gần chắc |
| Gộp mọi thứ gộp được, model hợp tác 100% | 10,4 | Không thực tế |
| Thêm gộp các lần đọc ngắn | 9,75 | Không thực tế |
| Trần lý thuyết | 7,25 | Không đạt được |

Với mức hợp tác một nửa, tôi kỳ vọng khoảng 11 bước, tức khoảng 12–13 request mỗi đề khi tính cả đọc ảnh và soát. **Mục tiêu ≤11 request không đạt được chỉ bằng thiết kế công cụ, ≤9 thì càng không.**

### B5.3 Gộp `finish` vào lệnh cuối: bỏ

- Trần tiết kiệm 1,30 triệu token (80 bước), nhưng **0 bước nằm trong lượt hết giờ**.
- Sau 98 lần kiểm sạch ở lượt không giao diện, bước kế tiếp là ghi tiếp 32 lần, `finish` 42 lần, kiểm tiếp 22 lần. Tức khoảng 1/3 lần, model còn việc thật.
- Hòa vốn ở khoảng 0,7 bài đóng sớm sai trên 100. Cả ba nhóm phản biện độc lập cùng bác.
- Trường tùy chọn gần như không được dùng: `then` 0/11, `timeout` 1/843. Nếu sau này muốn thử, trường phải bắt buộc.

### B5.4 Lỗi nhỏ cần sửa kèm

| Lỗi | Chỗ | Tần suất | Sửa |
|---|---|---|---|
| Lệnh sau vẫn chạy khi lệnh trước trong cùng câu trả lời đã hỏng | [agent.py:379–386](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/agent.py#L379-L386) | 7/141 | Dừng chuỗi, báo "chưa chạy" |
| Lỗi của công cụ trả kèm ảnh không được tính là lỗi, vì mã chỉ xét kết quả dạng chuỗi | [agent.py:382](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/agent.py#L382) | Chưa đếm | Trả cờ lỗi riêng |
| Câu trả lời bị cắt vẫn chạy lệnh rỗng | [agent.py:368–377](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/agent.py#L368-L377) | 3 | Không chạy gì, báo bị cắt |
| Bỏ ảnh thứ 7 trở đi mà không báo | [agent.py:486](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/agent.py#L486) | Chưa gặp | Báo số ảnh bị bỏ |

### B5.5 So với các hệ khác

| Hệ | Gộp lệnh | Báo xong | Bài học |
|---|---|---|---|
| Terminus‑2 (trong Harbor) | Mảng lệnh | Cờ báo xong **cùng câu trả lời** với lệnh, rồi xác nhận lần hai | Ý hay, nhưng số liệu V1 không ủng hộ |
| computer_1 (trong Harbor) | Lô có thứ tự, kết quả từng lệnh | Hành động kết thúc trong lô | Trạng thái "chưa chạy" cho phần bị bỏ: lấy |
| mini-swe-agent | Một khối lệnh | Chuỗi báo xong đứng riêng | Gợi ý cách xem tiếp khi bị cắt |
| OpenHands | Một lệnh mỗi lần | – | Lưu đầu ra đầy đủ ra tệp: V1 đã có |

### B5.6 CodeAct, PAL, PoT, ReAct

- V1 đã là CodeAct trên web và file: bash cộng module `web`. Phần lợi lớn nhất đã được lấy.
- PAL và PoT nói đúng một điều: để máy tính làm phép tính. V1 cũng đã làm.
- **Phản chứng cần nhớ:** trên AppWorld với GPT‑4o, viết cả chương trình một lần rồi sửa đạt 33,9%, thua ReAct 48,8% [P]. Trên DeonticBench, dịch luật sang chương trình đạt 60,5–66,5, thua trả lời trực tiếp 88,2; 84% chương trình chạy được mà sai là do **chọn sai quy tắc** [P].
- Bài học: mã giỏi **thực thi** quy tắc, không giúp **hiểu** quy tắc. Vì vậy công kiểm tra nên dồn vào câu "điều khoản nào áp dụng cho bản ghi nào".

### B5.7 Bộ công cụ V2

Giữ sáu công cụ của V1 ở lõi. Bỏ `edit` (dùng 11 lần, khai báo 609 ký tự) và gộp `read_pages` vào `view` chỉ tiết kiệm khoảng 0,3 triệu token; để P1 vì đổi khai báo công cụ là đổi hành vi, cần chạy lại phép thử hồi quy.

---

## B6. Kiểm chứng và phục hồi lỗi

### B6.1 Phân tích riêng hàm `finish()` [C, Đ]

Dòng quyết định của V1 là [agent.py:524](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/agent.py#L524): từ lần gọi thứ hai mà sạch, hoặc từ lần thứ tư, hoặc **quá 520 giây**, thì trả "confirmed" và kết thúc.

| Thời gian | Lần gọi | Lỗi cơ học | Soát LLM | Kết quả | Số lượt |
|---|---|---|---|---|---:|
| > 520 giây | bất kỳ | có hay không | không gọi | **confirmed, mất dấu lỗi** | 3 |
| < 430 giây | 1 | sạch | ok | kết thúc | 62 |
| < 430 giây | 1 | sạch | nêu nghi ngờ | trả về cho model | 4 |
| < 430 giây | 1 | sạch | hỏng hoặc bị cắt | trả về để tự rà | 13 |
| 430–520 giây | 1 | sạch | không gọi | trả về để tự rà | 7 |
| ≤ 520 giây | 2–3 | sạch | không gọi lại | kết thúc | 23 |
| ≤ 520 giây | ≥ 4 | có | không gọi | **confirmed, mất dấu lỗi** | 0 |
| không gọi `finish` | – | – | – | hết giờ, không kiểm gì | 12 |

**Nhánh "quá 520 giây" là lỗi thật nhưng nhỏ.** Lời "confirmed" chỉ đi vào log, BTC chấm trạng thái thật, nên nó không tự làm mất điểm. Tác hại thật là: còn khoảng 54 giây, tức hai bước, mà harness không nói cho model biết còn thiếu gì.

**Bốn chỗ nguy hiểm hơn:**
1. Lần ghi web bị từ chối hoặc không rõ kết quả **không** được tính là lỗi. Nó chỉ xuất hiện trong danh sách ([probe.py:239–244](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/box/probe.py#L239-L244)).
2. Bước kiểm bằng mã mà tự hỏng thì danh sách lỗi rỗng, tức "sạch" ([agent.py:521](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/agent.py#L521)).
3. Lần đầu có lỗi cơ học, lần hai sạch: kết thúc mà không bao giờ được soát.
4. Người soát nhận 5.000 ký tự ghi chú của người làm ([agent.py:501–502](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/agent.py#L501-L502)), nên dễ tin theo.

### B6.2 Vòng rà nào có ích [Đ, nhóm M]

| Loại vòng trả về | Số vòng | Có làm gì tiếp | Quyết định cho V2 |
|---|---:|---:|---|
| Người soát nêu nghi ngờ | 4 | 4 | Giữ |
| Soát hỏng hoặc bị cắt | 13 | 4, trong đó 1 lần ghi | Giữ vòng rà, nhưng sửa để soát ít bị cắt |
| Không soát vì đã muộn | 7 | 0 | Bỏ, kết thúc luôn |

Bản nháp của tôi định bỏ cả 16 vòng rỗng để bớt 382 nghìn token. Nhóm M chỉ ra 13 vòng "soát hỏng" có một lần dẫn tới ghi thật, và mất một lần sửa đúng đắt hơn cả phần token đó. Tôi đổi theo M: chỉ bỏ nhóm 7 vòng.

### B6.3 Máy trạng thái kết thúc của V2

```python
def finish(run, failed, summary):
    c = check() or check(no_sources=True)                  # hỏng hai lần thì là "không rõ", không phải "sạch"
    hard = (c.hard if c else ["CHECK_UNKNOWN"]) + ledger.unresolved() + (["LAST_COMMAND_FAILED"] if failed else [])
    log_state(run, hard)                                   # luôn ghi lại, kể cả lượt hết giờ
    if hard:
        if run.elapsed < 535 and run.fix_rounds < 2 and digest(c) != run.last_digest:
            run.fix_rounds += 1; run.last_digest = digest(c)
            return CONTINUE("Fix exactly these:", hard)    # chỉ gửi lỗi cụ thể
        return END("FORCED_DIRTY", hard)
    if run.audit: return END("REVIEWED")
    if run.elapsed > 430 or run.requests_left <= 4: return END("CLEAN_UNREVIEWED")
    run.audit = audit(task, sources, state)                # KHÔNG gửi ghi chú của người làm
    if run.audit.cut and run.elapsed < 430:
        run.audit = audit_short(only_exceptions, think="off", cap=2500)
    if run.audit.ok: return END("AUDITED_OK")
    return CONTINUE(run.audit.doubts or REVIEW_TEXT)
```

### B6.4 Sổ ghi an toàn

V1 ghi sổ **sau** khi có phản hồi ([web.py:348–357](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/box/web.py#L348-L357)). Nếu POST đã được nhận mà mất phản hồi, sổ trống, và lần gửi lại sẽ lọt.

```python
def _write(url, data, ctype, shown, again):
    k = key(url, without_csrf(shown))
    last = ledger.last(k)
    if last and not again:
        if last["st"] == "accepted": print("SKIPPED: already accepted once"); return replay(last)
        if last["st"] in ("sending", "unknown"):
            raise NeedRead("Outcome of the previous send is unknown. Read the record first; "
                           "then pass again=True if it is not there.")
    ledger.add(k, "sending"); fsync()
    try: p = _open(...)
    except ConnectionRefusedError: ledger.add(k, "not_sent"); raise
    except (TimeoutError, OSError):  ledger.add(k, "unknown");  raise
    ledger.add(k, "rejected" if 400 <= p.status < 500 else "unknown" if p.status >= 500 else "accepted", p.status)
    return p
```

- **Bẫy khi sửa** (nhóm O tìm ra): dòng 349 so `w["status"] < 400`. Nếu ghi trước với `status=None` mà không sửa dòng này, mọi lần ghi sau đó sẽ ném `TypeError`.
- V1 ném lỗi khi gặp ghi trùng, làm dừng cả vòng lặp Python. V2 in "SKIPPED" và trả kết quả cũ.
- Trạng thái 200 của một trang "xác nhận" vẫn chưa phải là đã lưu. Model vẫn phải đọc lại.
- Trong batch V1, chưa thấy ca ghi đôi nào được xác nhận. Đây là bảo hiểm, không phải nguồn điểm đã chứng minh.

### B6.5 Kiểm bằng mã bắt được gì [M offline, 200 bộ dữ liệu mỗi loại lỗi]

| Phép kiểm | 9 lỗi cấu trúc | 14 lỗi hiểu luật | Báo nhầm trên bài đúng |
|---|---:|---:|---:|
| V1 (tệp có, nguồn còn nguyên) | 0/9 | 0/14 | 0 |
| Thêm: khóa, trùng, kiểu, NFC, thứ tự | 9/9 | 0/14 | 0/200 |
| Thêm: bảo toàn tổng | 9/9 | 1/14 | 0/200 |

Nhóm G tự chọn các lỗi, nên đây không phải tỉ lệ bắt ngoài thực tế. Ý chính: **mã bắt tốt lỗi cấu trúc và gần như mù với lỗi hiểu sai luật.**

| Phép kiểm nên thêm | Áp dụng tối đa | Mức | Dễ báo nhầm khi |
|---|---:|---|---|
| Ghi bị từ chối hoặc chưa rõ mà chưa xử lý | 39 lượt web | Chặn một lần | Đã ghi lại thành công bằng khóa khác |
| Khóa trùng, ô trống, kiểu lẫn trong tệp ra | ~80 | Chỉ báo | Đề cho phép trùng |
| Chuỗi chỉ khớp nguồn sau khi chuẩn hóa NFC | ~80 | Chỉ báo | Nguồn vốn là NFD |
| Báo cáo khớp sổ ghi | < 39 | Chỉ báo | Báo cáo gồm cả bản ghi bỏ qua |
| Tài liệu bị cắt trong khảo sát mà chưa từng mở | ~100 | Chỉ báo | Tài liệu nhiễu |

### B6.6 Khi nào soát bằng LLM, khi nào bỏ

- **Bỏ khi:** đã quá 430 giây; còn tối đa 4 request; bài mã nguồn có sẵn test.
- **Giữ khi:** có quyết định theo quy định, có ghi không hoàn tác.
- **Người soát được thấy:** đề, quy định, dòng nguồn, trạng thái cuối. **Không** thấy ghi chú của người làm.
- **Giữ đầu vào ngắn:** không ca nào bị cắt khi đầu vào dưới 5K token (0/26); 8/26 bị cắt khi trên 7,2K [Đ].

**Tính lại độc lập trước khi ghi** (kiến trúc KT3) là ý hay nhất về độ đúng, nhưng chưa đủ căn cứ:
- Hai lời giải của **cùng model** sai trùng nhau nhiều: mức lợi chỉ bằng 0,27 mức lý thuyết, so với 0,44 khi khác model [P].
- Nếu tỉ lệ sai âm thầm chỉ 1,4%, phép tính lại phải bắt **và** sửa đúng trên 62% mới hòa vốn. Nếu tỉ lệ đó là 7%, chỉ cần 12% [T].
- Tỉ lệ trùng lỗi phải đo bằng model thật: 12 bài tự tạo có bẫy, mỗi bài hai lời giải, khoảng 250 nghìn token.

---

## B7. Gateway, giữ nhịp và xếp lịch

### B7.1 Trả lời sáu câu hỏi

**1. Dự đoán request treo từ trường nào?** Hầu như không dự đoán được. Không thấy liên hệ với giây trong phút, khoảng cách giữa các request, độ dài prompt, số request đang bay (p từ 0,29 đến 0,83). Hai tín hiệu yếu: request có ảnh treo nhiều hơn (5,7% so với 1,5%) và treo hay đi cụm trong một lượt. Cách duy nhất tách "treo" khỏi "chậm" là streaming: đo thời gian tới mảnh đầu tiên.

**2. Thời gian chờ nên theo đặc điểm request thế nào?** Theo **trần token đầu ra**, vì độ trễ gần như do số token ra quyết định: `giây ≈ 0,86 + 0,053·K_vào + 5,62·K_ra` (tương quan với số token ra: 0,91).

```python
def first_wait(max_out, est_in, speed):          # speed: tỉ số thật/dự báo của 12 câu gần nhất
    v = max(1.0, median(speed[-12:])) if len(speed) >= 5 else 1.0
    return min(110, max(50, 1.25 * v * (1.6 + 0.06*est_in/1e3 + 5.7*max_out/1e3) + 9))
# trần ra 5.000 -> 50 giây; 8.500 (soát) -> ~72; 11.000 (sau khi bị cắt) -> ~90; đọc ảnh trần 7.000 -> ~62
```

- Dùng số lần **quá giờ** để quyết định chờ lâu hơn, không dùng `attempt`. V1 đếm cả 429 vào `attempt` ([llm.py:220, 229](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/llm.py#L220-L229)), nên sau một lần 429 request treo được chờ 110 giây.
- Mốc 48 giây cố định mà tôi từng định dùng là sai với trần 11.000 token: 123/138 câu dài sẽ bị cắt nếu dùng hết trần đó (nhóm M).
- Hòa vốn: mỗi lần treo tiết kiệm được khoảng 20 giây ở tỉ lệ 3,1%, tức 0,6 giây mỗi request. Cắt nhầm một câu mất khoảng 60 giây. Vậy chịu được tối đa khoảng 1% cắt nhầm; phép phát lại cho 0% khi gateway chậm tới gấp đôi.

**3. Dùng thời gian chờ để làm việc khác được không?** Có, nhưng chỉ lợi tối đa 3,4% thời gian [T]. Khi số request là nút thắt, thứ có giá trị là **bớt một request**: khoảng 19 giây khi chạy 2 lượt, 36 giây khi chạy 4 lượt.

**4. Gần hết giờ thì làm gì trước?** Theo số **request còn lại**, không theo giây.

```python
def requests_left(run, lim):
    r = accepted_last_3_minutes(lim) / 3
    n = active_runs(lim)
    return (574 - run.elapsed) / max(60*n/max(r, 4), run.mean_service + 1.5) - 3   # trừ 3 vì sai số
```

| Còn lại (đã trừ sai số) | Harness làm gì |
|---|---|
| ≤ 8, đề giao diện, chưa nhập gì | Nhắc: chốt danh sách, bắt đầu nhập |
| ≤ 6, đề nêu tên tệp mà tệp chưa có | Nhắc: ghi tệp với phần đã chắc, trong cùng lượt này |
| ≤ 4 | Tắt người soát. Chỉ ghi nốt, lưu, `finish` |
| ≤ 2 | Chỉ `finish`; không gửi lại request treo quá một lần |

7/12 lượt hết giờ của V1 thiếu tệp mà đề nêu tên [Đ]. BTC chấm trạng thái tại lúc dừng [B], nên có tệp dở dang không bao giờ tệ hơn không có. Nó có thêm điểm hay không thì phụ thuộc cách chấm từng phần [?].

**5. Dự báo số request còn lại chính xác tới đâu?** Sai số trung bình 2,6 request ở chân trời 150 giây. "Còn **gửi được** bao nhiêu" dự báo được; "còn **cần** bao nhiêu" thì không, sai 3–5 request trên phần còn lại chỉ 4,5–7,5.

**6. Làm sao một lượt không ăn hết request của lượt khác?** Hàng đợi V1 đã ưu tiên lượt gửi ít hơn trong phút vừa rồi. Đổi sang thứ tự khác (hạn sớm nhất, ít dư nhất) gần như không giúp: thay đổi từ −0,8 tới +0,8 lượt trễ ở hai lượt song song. Bỏ qua hướng này.

### B7.2 Bộ giữ nhịp của V2

```python
class Limiter:                                   # chung cho cả tiến trình
    top = int(env("HARNESS_RPM", 8))             # chỉ nâng khi BTC công bố hạn mức
    def ready(now):                              # LUÔN dùng cửa sổ trượt 62 giây
        t = max(pause_until, last_sent + 0.8)
        return max(t, sent[-top] + 62) if len(sent) >= top else t
    def rejected(retry_after):
        streak += 1
        pause_until = now + (retry_after or 60 - wall % 60) + uniform(1, 3)
        if streak >= 3: pause_until += 20        # nghẽn kéo dài thì giãn thật
        # V1: rpm = max(6, rpm - 1), cần 12 lần thành công để hồi phục. V2 bỏ dòng này.
```

**Vì sao không dùng nhịp theo phút đồng hồ**, dù mô phỏng cho kết quả tốt hơn (lượt trễ 0,4 so với 1,5)? Quanh ranh giới phút, cách đó có thể gửi quá 8 request trong 60 giây trượt. Khi BTC chưa công bố cách đếm, đó là vùng dễ bị coi là lách hạn mức. Cửa sổ trượt an toàn dưới cả hai cách hiểu.

### B7.3 Một, hai, ba, bốn lượt song song

Ba bộ mô phỏng viết độc lập. Số lượt "không đủ giờ" trên 100 lượt:

| Lượt song song | V1, bộ J | V2 lõi, bộ J | V1, bộ M | V2 lõi, bộ M | V1, bộ tổng hợp | V2 lõi, bộ tổng hợp |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8,5 | 5,4 | – | – | 0 | 0 |
| 2 | 15,1 | 9,7 | 7,3 | 0,4 | 3 | 0 |
| 3 | 22,8 | 17,1 | 22 | 9 | 25 | 8 |
| 4 | 32,8 | 28,4 | 34 | 23 | 34 | 22 |

- Bộ J nối thêm số bước còn thiếu cho lượt từng hết giờ, và chỉ cho lõi V2 hưởng một phần lợi ích. Đây là bộ đáng dùng để dự báo.
- Hai bộ kia không nối bước và coi như bỏ được **hết** bước dò và bước xem lại ảnh, nên lạc quan. Chỉ dùng chúng để so tương đối.
- **Cả ba đồng ý: tăng từ 2 lên 3 lượt song song hại hơn tổng lợi ích của mọi thay đổi trong lõi V2.** Số lượt song song BTC dùng là biến quan trọng nhất mà đội chưa biết.
- Ngân sách request mỗi lượt là `574·r/(60·n)`. Với r = 6,2 thực tế của V1: 30, 20, 15 request ở n = 2, 3, 4. Đề giao diện cần trung vị 27, p90 38.
- Vì vậy V2 không thiết kế riêng cho n = 4. Bậc thang "request còn lại" tự co theo tải, và tài liệu nộp ghi rõ n = 2 là mức khuyến nghị.

---

## B8. Hành vi của VNPT AI đo được từ V1

| Đại lượng | Giá trị |
|---|---|
| Token vào mỗi lời gọi chính, p10 / p50 / p90 / lớn nhất | 5,7K / 12,7K / 23,2K / 42,6K |
| Token ra, p50 / p90 / p99 / lớn nhất | 400 / 1.629 / 4.716 / 5.000 |
| Độ trễ | `0,86 + 0,053·K_vào + 5,62·K_ra` giây |
| Ngữ cảnh dài làm chậm bao nhiêu | Bớt 5K token vào chỉ nhanh hơn 0,27 giây |
| Lý do kết thúc của 1.226 câu | 1.216 gọi công cụ, 9 bị cắt, 1 dừng trống |
| Tham số lệnh rỗng hoặc sai định dạng | 3 câu, đều do bị cắt |
| Lệnh bash lỗi | 65/843 (7,7%). 52 trong 59 chuỗi lỗi chỉ dài một bước |
| Request phải gửi lại | 113 lần có số lần thử lớn hơn 1 |
| Mã lỗi 400 hoặc 5xx | 0 |
| Số bước của vòng chính, trung bình | File 6,6; web 11,2; giao diện 23,5 |
| Token mỗi bước, kể cả bước chót | ~14,5K |

**Không suy ra nhân quả.** Request có ảnh treo nhiều hơn có thể vì ảnh, vì loại đề, hoặc vì thời điểm. Bước nghĩ dài sau kết quả dài không có nghĩa là nó **cần** nghĩ dài.

### Trường cần ghi thêm từ lần chạy sau (0 token)

| Trường | Trả lời câu hỏi nào |
|---|---|
| Thời gian tới mảnh đầu tiên, khoảng lặng lớn nhất (chế độ bóng) | Treo xảy ra trước hay sau token đầu |
| Header của cả câu thành công | Hạn mức thật và cách đếm |
| Token suy luận riêng, nếu usage có | Chi phí suy luận thật |
| Lý do kết thúc, danh sách lỗi còn lại, trạng thái soát | Bao nhiêu lượt "xong" mà còn lỗi |
| Mục đích từng bước: dò, đọc, điều hướng, nhập, ghi, kiểm | Nơi đáng tối ưu tiếp |
| Số ảnh gửi, số ảnh bị bỏ | Có mất ảnh không |
| Số request còn lại dự báo tại mỗi bước | Hiệu chỉnh bậc thang |
| Trạng thái từng lần ghi (sẽ gửi, đã nhận, từ chối, không rõ, đã thấy) | Ghi đôi và ghi sót |
| Số lượt đang chạy song song tại lúc gửi | Tách tác động của tải |

---

## B9. Tài liệu, bảng và hình ảnh

### B9.1 Khảo sát của V1 làm mất nghĩa bảng mà không báo [C]

| Chỗ | Chuyện gì xảy ra |
|---|---|
| [probe.py:44](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/box/probe.py#L44) | Ép từ 4 dấu cách thành 3, xóa cột trống. "nhập 120, xuất trống, tồn 120" thành hai số 120 không rõ cột |
| [probe.py:44](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/box/probe.py#L44) | Ranh giới trang thành xuống dòng thường |
| [probe.py:47–50](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/box/probe.py#L47-L50) | Chữ đã xóa trong Word nối liền chữ mới: "500" bị xóa, "700" chèn vào thành `500700` |
| [probe.py:53–70](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/box/probe.py#L53-L70) | Không báo cột ẩn, gạch ngang; hiện công thức thay vì giá trị |
| [web.py:521](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/box/web.py#L521) | Bỏ qua mọi đường dẫn chứa "huy", nên bỏ cả `chuyen`, `huynh`, `khuyen` |

Chưa biết các lỗi này đã làm mất điểm hay chưa.

### B9.2 Sửa mà không phá 88 lượt đang xong

Nhóm M nêu một rủi ro tôi bỏ sót: khảo sát là đầu vào của **mọi** lượt. Nó chạm 64/88 lượt đã xong, và 15/55 thẻ có PDF đã dài trên 12.000 ký tự. Giữ nguyên dấu cách sẽ đẩy điều khoản cuối ra khỏi trần cắt. Quy tắc cho V2:

> **Thẻ khảo sát V1 phải là tiền tố nguyên văn của thẻ V2.** Mọi thông tin mới chỉ được **nối thêm** ở cuối, tối đa 1.500 ký tự.

```python
extra = []
extra += rows_with_missing_cells(pdf)[:20]       # chỉ các dòng nghi mất cột, in kèm vị trí cột
extra += [f"DELETED TEXT in {f}: {t}" for f, t in tracked_deletions(docx)]
extra += [f"HIDDEN column {c} in {f}" for ...]
extra += [f"CUT {f}: shown {a} of {b} lines; read the rest at {path}" for ...]
extra += [f"NOT OPENED (name looks like a write action): {u}" for u in skipped_links]
card = card_v1 + ("\n\nNOTES ON THIS SURVEY\n" + clip("\n".join(extra), 1500) if extra else "")
```

Phép thử hồi quy tốn 0 token: chạy khảo sát V1 và V2 trên cùng môi trường, so tiền tố.

### B9.3 Chọn đường nào cho tài liệu nào

| Loại | Đường chính | Kiểm |
|---|---|---|
| PDF có chữ | `pdftotext -layout`; so với `-raw` khi nghi lệch hàng | Số ô mỗi hàng, tổng |
| Bảng | Dựng từ vị trí chữ khi có cờ lệch | Tổng hàng và cột |
| Scan | V Pro đọc theo lô, suy luận tắt | Đủ trang; vùng có dấu quyết định thì xem lại ảnh gốc |
| Dấu tích, gạch, chữ ký | Model chính xem ảnh cắt | Không có phép kiểm bằng mã đáng tin |
| Excel, CSV, JSON, log | Python | Kiểu dữ liệu theo cả cột |
| Word | Tách chữ đã xóa khỏi chữ hiện hành | Báo rõ phần đã xóa |

### B9.4 Đọc ảnh

- Đọc ảnh chỉ chiếm 2,6% token. Đổi model đọc gần như không tiết kiệm gì.
- 45/45 so với 44/45 không phải khác biệt (p = 1,0). Để phân biệt 97,8% với 93,3% cần khoảng 330 trường mỗi nhánh.
- 45/45 đúng vẫn cho phép tỉ lệ lỗi thật tới 6,4%.
- Việc chắc chắn nên làm: hạ trần token ra từ 14.000 xuống 7.000 và thời gian chờ từ 95 xuống khoảng 60 giây; chia lô theo token ra (khoảng 20–25 trang). Bốn lượt V1 phải chờ 105–129 giây mới bắt đầu vì lô đọc bị treo.
- Lỗi khó phát hiện nhất là **đảo dấu tích** và **nhầm cột**: kết quả trông hoàn toàn hợp lệ.

---

## B10. Mô phỏng offline

### B10.1 Dữ liệu vào, công thức và giới hạn

- **Đầu vào:** thời điểm, vai, độ trễ, trạng thái và token của 1.505 lần gửi; thời gian chạy công cụ; thứ tự 100 lượt.
- **Cách làm:** mô phỏng sự kiện rời rạc với hai lượt song song, bộ giữ nhịp chung, xác suất 429 theo giây trong phút. Lượt từng hết giờ được **nối thêm số bước còn thiếu**, ước từ mô hình sống sót có kiểm duyệt.
- **Công thức chính:**
  - `giây trả lời = 0,86 + 0,053·K_vào + 5,62·K_ra`
  - `phút của batch ≈ số lần gửi / nhịp thực`; nhịp thực 6,2 ở V1, khoảng 7,1 khi không hạ nhịp
  - `lợi ròng của một chính sách = Δtoken − số_bước_thêm × số_lượt × token_mỗi_bước`
- **Không mô phỏng được:** điểm số, và việc model đổi hành vi khi ngữ cảnh đổi. Một nghiên cứu về phát lại thấy chỉ khoảng 3% trạng thái phát lại còn đúng khi đổi model [P].

| Đối chiếu ở 2 lượt song song | Thật | Mô phỏng |
|---|---:|---:|
| Thời gian batch, bỏ quãng ngắt (phút) | 244–246 | 241–245 |
| Số lần 429 | 78 | 70 |
| Token (triệu) | 19,13 | 18,8–18,9 |
| Request thành công mỗi lượt | 13,8 | 13,7 |
| Lượt hết giờ | 12 | **15,1** |

Mô phỏng dư khoảng 3 lượt hết giờ. **Mọi số hết giờ dưới đây phải so với 15,1, không so với 12.**

**Sai số tôi tự tìm và đã sửa:** bộ mô phỏng đầu của tôi cho 429 rơi đều trong phút, khiến thời gian batch dài hơn thật 8%. Nhóm N phát hiện. Sửa xong thì khớp trong 2%.

### B10.2 Từng kịch bản riêng [M]

Mỗi ô ghi tốt / trung bình / xấu. "Nhóm 12" là số giây để 12 lượt từng hết giờ đi tới cùng số bước cũ.

| Kịch bản | Lượt hết giờ | Nhóm 12 (giây) | Token (triệu) | Request/lượt | Batch (phút) | Rủi ro độ đúng |
|---|---|---|---|---|---|---|
| **V1** | 15,2 | 555 | 18,8 | 13,7 | 242 | |
| Request giao diện −10% | 13,8/14,2/16,0 | 504/500/546 | 18,4/18,4/20,4 | 13,5/13,5/14,3 | 239/239/253 | Thấp |
| −20% | 12,2/12,2/13,7 | 462/465/492 | 17,9/17,9/20,0 | 13,3/13,3/14,1 | 236/237/248 | Vừa |
| −30% | 10,3/10,4/11,8 | 407/412/444 | 17,2/17,2/19,4 | 13,0/12,9/13,9 | 231/232/244 | Vừa–cao |
| −40% | 9,0/9,4/10,5 | 367/370/402 | 16,5/16,6/18,8 | 12,7/12,6/13,6 | 227/227/241 | Cao, chưa có cách làm |
| Đầu vào −20% | 15,8/16,0/17,9 | 553/577/627 | 15,5/16,3/17,9 | 13,7/14,1/14,8 | 242/249/259 | Vừa |
| Đầu vào −35% | 15,5/16,2/17,8 | 555/579/631 | 13,0/13,6/15,0 | 13,6/14,0/14,9 | 242/247/260 | Cao |
| Đầu vào −50% | 15,3/16,0/17,8 | 555/578/632 | 10,5/11,0/12,1 | 13,6/14,1/15,0 | 242/247/260 | Rất cao |
| Bớt nửa suy luận | 14,9/15,2/17,5 | 566/574/629 | 17,4/18,3/20,3 | 13,7/14,1/14,9 | 239/245/255 | Cao |
| Bớt soát | 15,2/15,3/16,2 | 566/558/585 | 17,9/18,4/18,9 | 12,8/13,2/13,2 | 226/234/232 | Vừa |
| Hạ thời gian chờ | 14,2/14,7/15,0 | 527/535/551 | 19,1/19,0/18,8 | 13,9/13,8/13,7 | 238/241/244 | Rất thấp |
| Không hạ nhịp sau 429 | 12,8/13,2/13,8 | 485/494/507 | 19,9/19,8/19,6 | 14,3/14,2/14,1 | 224/226/231 | Rất thấp |
| Gộp `finish` | 15,1/14,8/15,2 | 552/563/551 | 17,3/17,8/18,2 | 12,7/13,1/13,3 | 229/232/237 | Vừa |
| 1 lượt song song | 8,5 | 379 | 21,6 | 15,2 | 379 | |
| 3 lượt | 23,1 | 820 | 16,1 | 12,0 | 199 | |
| 4 lượt | 34,0 | 1.071 | 13,9 | 10,7 | 174 | |
| Nhịp thật 12/phút | 7,2/8,7/10,4 | 345/397/434 | 22,2/21,3/20,8 | 15,6/15,1/14,8 | 180/197/208 | |

Giả định của ba mức: đầu vào và suy luận thêm 0/5/15% bước; giao diện ở mức xấu thêm 10% bước mọi nhóm; bớt soát ở mức xấu thêm 5% bước.

**Điều quan trọng nhất trong bảng: cắt nửa đầu vào gần như không đổi số lượt hết giờ.** Token và thời gian là hai bài toán khác nhau.

### B10.3 Lõi V2 [M]

| Cấu hình, 2 lượt song song | Lượt hết giờ (p5–p95) | HTTP | X11 | Khác | Nhóm 12 | Token | Token mỗi lượt xong | Batch |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| V1 | 15,1 (13–16) | 8,8 | 5,0 | 1,3 | 552 | 18,9M | 223K | 241 |
| **Lõi V2, trung bình** | **9,7 (7–11)** | 7,0 | 2,2 | 0,5 | 435 | 19,0M | **210K** | 218 |
| Lõi V2, tốt | 9,2 (8–11) | 7,0 | 2,0 | 0,3 | 408 | 19,0M | 209K | 214 |
| Lõi V2, xấu | 12,2 (10–14) | 8,0 | 3,5 | 0,7 | 499 | 20,0M | 228K | 234 |
| Lõi + hai bản nhẹ của ngữ cảnh | 9,7 (8–11) | 7,0 | 2,1 | 0,5 | 432 | 17,5M | 194K | 218 |
| – nếu phát sinh 5% bước | 10,3 (8–12) | 7,3 | 2,4 | 0,6 | 454 | 18,5M | 206K | 224 |
| Lõi + đọc cuộn gộp | 9,7 (8–12) | 7,2 | 1,9 | 0,6 | 415 | 18,9M | 209K | 218 |

| Riêng từng thành phần | Lượt hết giờ | Nhóm 12 |
|---|---:|---:|
| Chỉ bỏ hạ nhịp | 13,0 | 491 |
| Chỉ hạ thời gian chờ | 14,6 | 532 |
| Chỉ trả ảnh ngay cho X11 | 13,5 | 540 |
| Chỉ trả lời lệnh dò HTTP | 15,0 | 534 |

Giả định: chặn được 60/40/15% bước dò; bỏ được 95/90/70% bước xem lại ảnh; 0/20/50% request treo sẽ treo lại; 429 nhiều hơn 1/1,25/2 lần; mức xấu thêm 5% bước mọi nhóm. 20 hạt giống mỗi dòng; chênh dưới 0,5 lượt là nhiễu.

**Đọc bảng này cho đúng:**
- Lõi V2 giảm khoảng một phần ba số lượt hết giờ (từ một phần năm ở mức xấu tới bốn phần mười ở mức tốt).
- **Desktop HTTP vẫn hỏng khoảng 7/11 lượt.** Lõi V2 không chữa được nó. Không đòn nào có bằng chứng chữa được nó.
- **Tổng token không giảm.** Lượt được cứu chạy dài hơn và ăn hết phần tiết kiệm. Token trên mỗi lượt xong giảm khoảng 6%, và đó mới là thứ BTC chấm [B].

### B10.4 Tổ hợp mạnh hơn [M, nhóm J]

| Gói | Lượt hết giờ | Token | Request/lượt | Batch |
|---|---:|---:|---:|---:|
| P0: bỏ bước lãng phí + gộp `finish` + chờ 45 giây + không hạ nhịp | 8,6 / 9,6 / 11,8 | 17,4 / 18,3 / 18,7 | 13,1 / 13,5 / 13,6 | 202 / 212 / 224 |
| P1 = P0 + bớt nửa soát + đầu vào −20% | 8,6 / 10,4 / 13,2 | 13,9 / 15,5 / 16,7 | 12,7 / 13,5 / 14,1 | 193 / 210 / 228 |
| P2 = P1 với đầu vào −35% + giao diện −20% | 7,2 / 8,6 / 11,5 | 10,7 / 12,1 / 13,9 | 12,1 / 13,0 / 14,1 | 186 / 202 / 228 |
| Lõi V2 + giao diện −30% | 7,9 | 17,0 | 13,2 | 208 |
| Lõi V2 + giao diện −50% | 5,2 | 15,7 | 12,4 | 197 |
| Lõi V2, hạn mức BTC 12/phút | 6,2 | 20,3 | 14,7 | 182 |

Các đòn token theo phần trăm thì **nhân** nhau, không cộng. "Cắt lịch sử" và "bớt gửi lại suy luận" là cùng một phần token.

### B10.5 Số bước phát sinh làm mất hết lợi

| Đòn | Hết lợi về token khi số bước tăng | Hết lợi về thời gian khi số bước tăng |
|---|---:|---:|
| Bỏ bước lãng phí + gộp `finish` + hạ thời gian chờ | ~6% | ~17% |
| Như trên + bớt nửa soát | ~9% | ~16% |
| Đầu vào −35% | ~44% | **0%** |
| Bớt nửa suy luận | ~8% | **0%** |

Riêng trên V1, thêm 5, 10, 15% bước cho 15,9; 16,8; 18,0 lượt hết giờ.

### B10.6 Có đạt được mục tiêu không

| Mục tiêu | Lõi V2 | Muốn đạt thì cần điều gì đúng | Kết luận |
|---|---|---|---|
| Điểm ≥ 90 | Không dự báo được từ token hay giờ | Mô phỏng cứu khoảng 2–5 lượt. Phải gần như **mọi** lượt đó đều đúng và không bài nào đang đúng bị hỏng | Có thể, không hứa |
| Điểm ≥ 95 | – | Cứu gần hết 12 lượt **và** sửa cả lỗi âm thầm | Không có bằng chứng ủng hộ |
| Token ≤ 15 triệu | 19,0 (19,0–20,0) | Đầu vào −20% mà không phát sinh bước | Chưa; đặt mục tiêu token mỗi lượt xong thì đúng hơn |
| Token ≤ 12 triệu | – | Đầu vào −35%, giao diện −20%, không phát sinh bước | Không theo đuổi |
| Hết giờ ≤ 5 | 9,7 trên thang mô phỏng, khoảng 7–10 trên thang thật | Giao diện bớt 50% request, hoặc BTC chạy 1 lượt song song | Không, với đòn đã có bằng chứng |
| Hết giờ ≤ 2 | – | Không kịch bản nào cho trung bình ≤ 2 | Không |
| Request ≤ 11 mỗi lượt | 13,9 | Giao diện −30% và nhóm khác −20% | Chưa |
| Request ≤ 9 | – | Mọi đòn ở mức tốt nhất cùng lúc | Không |
| Batch ≤ 210 phút | 214–234 | Thêm giao diện −20% | Sát nút |
| Batch ≤ 180 phút | – | Nhịp thật 12/phút | Bỏ mục tiêu này: thời gian batch không nằm trong công thức điểm |

"Hết giờ" là nhãn, không phải điểm. Ép kết thúc ở giây 560 đưa số này về 0 mà không làm đúng thêm bài nào. Số nên theo dõi là **bao nhiêu việc bắt buộc đã xong lúc dừng**.

### B10.7 Biên đánh đổi (Pareto) [M, nhóm J]

| Rủi ro chất lượng | Thêm vào V1 | Token | Request/lượt | Nhóm 12 | Batch |
|---:|---|---:|---:|---:|---:|
| 0 | Bỏ bước lãng phí, gộp `finish`, hạ chờ | 17,6 | 13,1 | 472 | 229 |
| 1 | + đầu vào −20% | 15,2 | 13,5 | 484 | 230 |
| 1 | + giao diện −20% | 16,5 | 12,6 | 390 | 222 |
| 2 | + cả hai | 14,2 | 12,8 | 394 | 225 |
| 3 | + giao diện −20%, đầu vào −35% | 12,1 | 13,0 | 405 | 223 |
| 4 | + cả bớt soát | 11,7 | 12,6 | 396 | 218 |

Thang rủi ro 0–4 là nhóm J tự chấm. Bảng này chưa tính việc bỏ hạ nhịp; nó cải thiện thời gian ở mọi dòng. Đọc theo chiều dọc: từ dòng 1 trở đi, mỗi triệu token bớt thêm đều phải trả bằng rủi ro độ đúng mà chưa phép thử nào đo được.

### B10.8 Mã mô phỏng để chạy lại

Mã chỉ đọc log có sẵn, không gọi mạng. Bản này cho V1: 15,1 lượt / 561 giây / 18,8 triệu / 13,7 / 241 phút.

<details>
<summary>Bản rút gọn, 58 dòng Python</summary>

```python
import json,glob,re,heapq,random,math,statistics as S; from collections import deque; from datetime import datetime
P=lambda s:datetime.fromisoformat(s.replace('Z','+00:00')).timestamp();T=[];HZ=[0,0,.016,.094,.11,.123]   # P(429) theo pha 10 giây của phút lịch (đo)
for f in glob.glob('runs/kit/jobs/v1-20261223/*/agent/usage.jsonl'):
    d=f[:-17];r=json.load(open(d+'result.json',encoding='utf8'));t=json.load(open(d+'agent/trajectory.json',encoding='utf8'));x=r['agent_execution'];z=P(x['started_at'])
    ag={s['extra']['response_id']:s for s in t['steps'] if s['source']=='agent'};sy=next(s for s in t['steps'] if s['source']=='system');g=sy['message']
    pl='o' if 'DESKTOP SCREEN' not in g else 'X' if 'plain X11 display' in g else 'H';ev=[];pe=0;ps=None;to=[];lo=None;pn=[];fin=0
    for y in sorted(map(json.loads,open(f,encoding='utf8')),key=lambda y:y['ts']):
        s=P(y['ts'])-z;gap=max(0,s-pe);M=y['role']=='main'
        if lo is None:                                    # lo = tool cục bộ, tách khỏi chờ nhịp bằng nhãn "[Ns of 600s used]"
            q=re.search(r'\[(\d+)s of 600s used\]',ps['observation']['results'][-1]['content'][-400:]) if M and ps and ps.get('observation') else None
            lo=min(gap,max(0,int(q[1])-pe) if q else 1.1 if ev else P(sy['timestamp'])-z if M else 2)
        pe=max(pe,s+y['sec'])
        if y['status']!=200: to+=[y['sec']]*(y['status'] is None);continue
        ps=ag[y['id']];tc=ps.get('tool_calls') or [];n=[c['function_name'] for c in tc];k=''
        if M:                                             # k: 'w' = bước lãng phí đã đo, 'f' = finish đầu tiên
            if pl=='H' and n==['bash'] and re.search(r'\bcurl\b',str(tc[0]['arguments'].get('command'))) or pl=='X' and n==['view'] and 'bash' in pn: k='w'
            if 'finish' in n and not fin: fin=1;k='f'
            pn=n
        ev.append(dict(lo=lo,sec=y['sec'],to=to,r=y['role'][0],p=y['prompt'],c=y['completion'],k=k));to=[];lo=None
    T.append(dict(pl=pl,o=r['agent_result']['metadata']['outcome']!='finished',a=z-P(r['started_at']),b=P(r['finished_at'])-P(x['finished_at']),ev=ev,st=P(r['started_at'])))
T.sort(key=lambda x:x['st']);W0=T[0]['st']%60
def sim(U,R,n=2,rpm=8,floor=6,hz=1,stop=574,win=62):
    h=[];q=[];sent=deque();sq=[0];last=pause=-9.;rate=rpm;ok=rej=bad=act=nx=0;c={}
    def push(t,k,i): sq[0]+=1;heapq.heappush(h,(t,sq[0],k,i))
    def end(i,t,o): c[i].update(s=t-c[i]['t'],o=o);push(t+U[i]['b'],'free',i)
    push(0,'boot',-1)
    while h:
        now,_,k,i=heapq.heappop(h);x=c.get(i);act-=k=='free'
        if k=='arr': sq[0]+=1;heapq.heappush(q,(sum(j==i for t,j in sent if t>now-win)+sum(e[2]==i for e in q),sq[0],i))
        if k=='429': rej+=1;bad+=1;ok=0;rate=max(floor,rate-1);pause=max(pause,now+60-(now+W0)%60+30*min(rej-1,4)+R.uniform(1,3));push(now,'arr',i)
        if k=='to': bad+=1;ok=0;x['j']+=1;push(now+R.uniform(1,3)*2**(x['j']-1),'arr',i)
        if k=='to' and bad>5: pause=max(pause,now+45);bad=3
        if k=='cut': end(i,now,1)
        if k=='ok':
            rej=bad=0;ok+=1;e=U[i]['ev'][x['k']];x['q']+=1;x['tok']+=e['p']+e['c'];x['k']+=1;x['j']=0
            if ok>11 and rate<rpm: rate+=1;ok=0
            L=now+U[i]['ev'][x['k']]['lo'] if x['k']<len(U[i]['ev']) else 0
            end(i,L or now,int(L>0)) if not L or L-x['t']>stop-8 else push(L,'arr',i)
        while act<n and nx<len(U) and k in('free','boot'): i=nx;nx+=1;act+=1;t=now+U[i]['a'];c[i]=dict(t=t,k=0,j=0,q=0,tok=0);push(t+U[i]['ev'][0]['lo'],'arr',i)
        while q:
            while sent and sent[0][0]<=now-win: sent.popleft()
            i=q[0][2];x=c[i];rd=max(pause,last+.8,sent[-rate][0]+win if len(sent)>=rate else 0)
            if max(rd,now)>=x['t']+stop-5: heapq.heappop(q);end(i,now,1);continue
            if rd>now+1e-9: push(rd,'wake',-1);break
            heapq.heappop(q);sent.append((now,i));last=now;e=U[i]['ev'][x['k']];f=x['j']<len(e['to']);s=e['to'][x['j']] if f else e['sec']
            if R.random()<hz*HZ[int((now+W0)%60//10)]: push(now+.12,'429',i)
            else: push(min(now+s,x['t']+stop),'cut' if now+s>x['t']+stop else 'to' if f else 'ok',i)
    return c,now/60
def tr(x,o,R):                                            # áp kịch bản; lượt hết giờ được nối thêm số bước còn thiếu (GIẢ ĐỊNH, từ ước lượng sống sót)
    ev=x['ev'];mn=[e for e in ev if e['r']=='m'];out=[];cut=ca=0;H=dict(H=(496,1.65),X=(591,.45),o=(1548,.6))[x['pl']]
    if x['o'] and not o.get('raw'): ev=ev+[dict(R.choice(mn[-8:])) for _ in range(max(1,min(150,round(o.get('hard',1)*len(mn)*H[1]*math.exp(1.3*R.gauss(0,1))))))]+[dict(mn[-1],k='f')]
    for j,e in enumerate(ev):
        u=R.random();m=e['r']=='m';to=[min(t,o.get('cap',999)) for t in e['to']];to+=[45]*(bool(to) and R.random()<o.get('again',0))
        if e['r']=='a' and u<o.get('aud',0): continue
        if m and u<(dict(w=o.get('waste',0),f=o.get('fin',0)).get(e['k']) or (o.get('gui',0) if x['pl']!='o' else o.get('oth',0))*(j>0 and e['k']!='f')): cut+=1;ca+=e['lo'];continue
        p=max(min(e['p'],2500),e['p']-cut*H[0])*(1-o.get('inp',0)) if m else e['p'];e=dict(e,to=to,p=p,lo=e['lo']+ca,sec=max(.6,e['sec']+.053*(p-e['p'])/1e3));ca=0;out.append(e)
        if m and R.random()<o.get('extra',0): out.append(dict(e,to=[]));cut-=1
    return dict(x,ev=out)
```

Cách chạy: `R=random.Random(s); c,b=sim([tr(x,o,R) for x in T],R,n=2,floor=8,hz=1.25)`, với `o=dict(waste=.6,cap=50,again=.2)`. V1 dùng `o={}` và tham số mặc định. "Nhóm 12": thêm `raw=1` vào `o` và gọi `sim(..., stop=1e9)`. Bảng B10.3 tách `waste` thành hai tỉ lệ riêng cho HTTP và X11, và thêm nhãn cho lần `finish` lặp.

</details>

---

## B11. Bốn kiến trúc khác nhau, và bản được chọn

### B11.0 Danh mục thành phần

Mã TP1–TP21 được dùng chung trong toàn bộ phản biện, ánh xạ mã và kế hoạch thí nghiệm. Các mục C.1–C.6 ở Phần C không liên quan tới mã này.

| Mã | Thành phần | Mã | Thành phần |
|---|---|---|---|
| TP1 | Không hạ nhịp sau 429, vẫn giữ trần 8 trong cửa sổ trượt | TP12 | Danh sách việc do model ghi một lần |
| TP2 | Thời gian chờ theo trần token ra | TP13 | Tính lại độc lập trước khi ghi |
| TP3 | Bash trả ngay ảnh vừa chụp (đề giao diện) | TP14 | So ảnh theo ô, neo cả dải dòng |
| TP4 | Trả lời ngay lệnh dò dịch vụ màn hình, kèm ảnh | TP15 | Rút khảo sát dài sau vài lời gọi |
| TP5 | Đọc cuộn gộp trong một lời gọi | TP16 | Bậc thang theo số request còn lại |
| TP6 | Máy trạng thái kết thúc | TP17 | Flash đọc ảnh |
| TP7 | Sổ ghi web ghi trước khi gửi | TP18 | Pro mức low cho bước dễ |
| TP8 | Phụ lục cảnh báo cho khảo sát | TP19 | Swift ở vòng chính |
| TP9 | Đóng gói Linux, Docker | TP20 | Streaming để cắt request treo |
| TP10 | Rút ngữ cảnh đề giao diện | TP21 | Máy tự đi hết các trang màn hình |
| TP11 | Gộp `finish` vào lệnh cuối | | |

### B11.1 KT1: V2 Bảo toàn

**Ý tưởng:** giữ nguyên cách làm việc của V1, chỉ sửa hạ tầng và lỗi.

```mermaid
flowchart LR
    A["Khảo sát V1<br/>+ phụ lục cảnh báo"] --> B["Vòng chính V Pro<br/>như V1"]
    B --> C["Công cụ như V1<br/>+ dừng chuỗi khi lỗi"]
    C --> B
    B --> D["Kiểm bằng mã"]
    D --> E["Soát LLM"]
    E --> F["Kết thúc có trạng thái"]
    G["Giữ nhịp mới<br/>Chờ theo trần token"] -.-> B
    G -.-> E
    H["Sổ ghi trước khi gửi"] -.-> C
```

- **Gồm:** TP1, TP2, TP6, TP7, TP8, TP9, TP16.
- **Thuật toán:** không đổi vòng lặp. Mọi thay đổi nằm ở lớp gateway, lớp ghi và lớp kết thúc.
- **Module:** `llm.py`, `box/web.py`, `box/probe.py`, `agent.py` (phần kết thúc).

```python
while requests_left() > 0:
    r = pro(prompt_v1(), wait=first_wait(cap))
    if r.cut: tell("cut; nothing ran"); continue
    run_calls(r.calls)                      # dừng ở lỗi đầu
    ladder(requests_left())
```

- **Độ phức tạp:** thấp, khoảng 165 dòng, 18 giờ (chưa tính đóng gói).
- **Mô phỏng:** 12,2 lượt hết giờ (11,0–13,4); token mỗi lượt xong 225K, bằng V1.
- **Hỏng khi:** bộ kín có nhiều đề giao diện. Nó gần như không giúp nhóm này.
- **Kiểm:** toàn bộ bằng gateway giả và môi trường giả, 0 token.
- **Dùng lại V1:** khoảng 95%. **Rủi ro vòng kín:** thấp nhất.

### B11.2 KT2: V2 Tiết kiệm

**Ý tưởng:** cùng kết quả với ít token hơn; bỏ bước thừa và không gửi lại thứ cũ.

```mermaid
flowchart LR
    A["Khảo sát"] --> A2["Sau vài lời gọi:<br/>chỉ gửi mục lục + 4.000 ký tự"]
    A2 --> B["Vòng chính V Pro<br/>suy luận cũ rút gọn"]
    B --> C{"Công cụ"}
    C -- "bash chụp ảnh" --> C1["Trả ảnh ngay"]
    C -- "lệnh dò màn hình" --> C2["Trả ảnh, không chạy"]
    TP1 --> B
    TP2 --> B
    B --> D["Kiểm bằng mã"]
    D --> E["Soát ngắn, đầu vào ≤ 5K"]
    S[("Kho trong container:<br/>khảo sát, ảnh, đầu ra")] -.-> B
```

- **Gồm:** KT1 + TP3, TP4, TP10 nhẹ, TP15 nhẹ, lời nhắc gọn hơn.
- **Thuật toán:** `build_prompt()` ở mục B3.6 với hai công tắc bật.
- **Module:** thêm `agent.py` (dựng prompt, nhánh bash), `prompts.py`.
- **Độ phức tạp:** vừa, khoảng 230 dòng, 33 giờ kể cả phép thử.
- **Mô phỏng:** 9,3 lượt hết giờ (9,2–12,4); token toàn batch 17,2 triệu (16,3–19,1); token mỗi lượt xong 190K (180–218K).
- **Hỏng khi:** model quên một điều khoản hoặc một bản ghi đã xử lý. Đọc lại một bước là mất phần lớn lợi.
- **Kiểm:** so cặp trên bài tự tạo; đếm số bước phát sinh.
- **Dùng lại V1:** khoảng 85%. **Rủi ro vòng kín:** vừa; sai số lớn nhất nằm ở 77 lượt đang chạy tốt.

### B11.3 KT3: V2 Chính xác

**Ý tưởng:** tách "quyết định" khỏi "ghi". Trước lần ghi không hoàn tác đầu tiên, tính lại các ca khó mà không cho thấy đáp án.

```mermaid
flowchart TD
    A["Đọc nguồn"] --> B["V Pro viết danh sách việc:<br/>bản ghi, hành động, giá trị,<br/>điều khoản, dòng nguồn"]
    B --> C["Mã kiểm: thiếu, trùng,<br/>trích dẫn có thật"]
    C -- "lỗi cấu trúc" --> B
    C --> D["Tính lại độc lập<br/>tối đa 6 ca khó + 2 ca thường"]
    D -- "lệch" --> E["Giải quyết: phải dẫn<br/>điều khoản và dòng nguồn"]
    E --> B
    D -- "khớp" --> F["Mở khóa ghi"]
    F --> G["Ghi, có sổ"]
    G --> H["Đọc lại theo lô"]
    H --> I["Báo cáo sinh từ sổ"]
```

- **Gồm:** KT1 + TP3, TP4, TP12, TP13, đọc lại theo lô.
- **Thuật toán và mã giả:**

```python
def register_plan(rows):
    err = missing_keys(rows) + duplicate_keys(rows) + quotes_not_in_source(rows)
    if err: return err
    if irreversible and any(r.flag for r in rows):
        d = compare(rows, blind_recompute(flagged(rows)[:6] + sample(rows, 2)))   # không thấy đáp án, không thấy mã
        if d: return d                      # người làm xử lý, chỉ sửa khi dẫn được điều khoản VÀ dòng nguồn
    unlock_writes(rows)
```

- **Module:** `agent.py` (vai mới cạnh hàm soát), `prompts.py`, `box/probe.py`, tệp mới cho danh sách việc.
- **Độ phức tạp:** cao, khoảng 370 dòng, 46 giờ.
- **Mô phỏng:** 9,7 lượt hết giờ (9,2–12,6); token mỗi lượt xong 224K, tức **không** tiết kiệm so với V1.
- **Hỏng khi:** hai lời giải cùng hiểu sai một điều khoản (khi đó khớp nhau và cùng sai); báo lệch oan làm model sửa bài đúng thành sai; lượt sát giờ mất bước.
- **Kiểm:** 12 bài tự tạo có bẫy × 2 lời giải, khoảng 250K token, để đo tỉ lệ trùng lỗi.
- **Dùng lại V1:** khoảng 75%. **Rủi ro vòng kín:** vừa; nằm ở số bước tăng thêm.

### B11.4 KT4: V2 Đột phá, "màn hình thành dữ liệu"

**Ý tưởng:** biến đề giao diện thành đề dữ liệu. Một lần gọi model để nhận ra menu, sau đó mã tự đi hết các trang, chụp hết, người đọc phụ chép ra bảng; từ đó model làm việc bằng Python như với tệp. Chỉ quay lại màn hình để ghi.

```mermaid
flowchart TD
    A["Ảnh đầu tiên"] --> B["V Pro chỉ ra các mục<br/>điều hướng an toàn"]
    B --> C["Mã tự mở từng trang,<br/>cuộn tới hết, chụp"]
    C --> D["Người đọc phụ chép<br/>theo lô ra bảng"]
    D --> E{"Đủ dòng?<br/>Khóa trùng? Có (?)?"}
    E -- "không" --> F["Xem ảnh gốc"]
    F --> D
    E -- "có" --> G["V Pro viết Python:<br/>áp quy định trên bảng"]
    G --> H["Ghi qua màn hình,<br/>neo cả dải dòng"]
    H --> I["Đọc lại danh sách, so khớp"]
```

- **Gồm:** KT1 + TP3, TP4, TP5, TP14, TP21.
- **Mã giả:**

```python
nav = pro(first_shot, ask="navigation targets that only open a page; exclude anything that writes")
for page in nav[:6]:                        # trần 6 trang hoặc 60 giây
    open(page); shots += read_until_end()
table = reader(shots)                       # lô tối đa 8 màn hình
if not consistent(table): table = recheck_on_images(table)
plan = pro(task, rules, table)              # như một đề tệp
for item in plan: write_on_screen(item); verify_from_list(item)
```

- **Module:** `box/gui.py`, `agent.py`, `prompts.py`, người đọc phụ. **Độ phức tạp:** cao nhất, khoảng 460 dòng, 55 giờ.
- **Mô phỏng:** 10,3 lượt hết giờ (8,6–13,4). **Ở mức trung bình nó thua lõi gọn (9,7)**, vì việc tự đi các trang tốn khoảng 113 giây và 3 request trước khi có lợi.
- **Hỏng khi:** mở nhầm mục có tác dụng phụ; một chữ số đọc sai chạy vào Python rồi thành thao tác ghi; trang nhiều hơn 10.
- **Kiểm:** đếm số bước điều hướng xóa được trên bài tự tạo; loại nếu dưới 50%.
- **Dùng lại V1:** khoảng 70%. **Rủi ro vòng kín:** cao.

### B11.5 Hai hướng khác đã xét và loại

| Hướng | Vì sao hấp dẫn | Vì sao loại |
|---|---|---|
| Làm mẫu một bản ghi rồi máy phát lại (nhóm L) | Số request không tăng theo số bản ghi; một paper giảm từ 10,1 xuống 1 lời gọi | Tự đặt phép thử: ≥40% lượt HTTP hết giờ phải có lặp từ 3 lần. Đo được **0/8** |
| Chương trình có lỗ hổng: mã gọi LLM (nhóm L) | Khoảng 7 lời gọi cho đề tệp | Động vào nhóm 77 lượt đang tốt; AppWorld cho thấy viết cả chương trình một lần thua ReAct 15 điểm |

### B11.6 So sánh

| | V1 | KT1 Bảo toàn | KT2 Tiết kiệm | KT3 Chính xác | KT4 Đột phá | **V2 chọn** |
|---|---|---|---|---|---|---|
| Thành phần chính | – | Hạ tầng, lỗi | + bớt gửi lại | + tính lại trước khi ghi | + màn hình thành bảng | KT1 + TP3, TP4 |
| Hết giờ, trung bình (tốt–xấu) | 15,1 | 12,2 (11,0–13,4) | 9,3 (9,2–12,4) | 9,7 (9,2–12,6) | 10,3 (8,6–13,4) | **9,7 (9,2–12,2)** |
| Token mỗi lượt xong | 223K | 225K | 190K | 224K | 204K | 210K |
| Dòng mã | – | ~165 | ~230 | ~370 | ~460 | ~215 |
| Giờ công, chưa tính đóng gói | – | ~18 | ~33 | ~46 | ~55 | ~24 |
| Rủi ro làm hỏng bài đang đúng | – | Thấp | Vừa | Vừa | Cao | Thấp |
| Kiểm được bằng 0 token | – | Gần hết | Một phần | Một phần | Ít | Phần lớn |

Dòng mã và giờ công là ước lượng từ việc đọc mã. Lượt hết giờ và token là mô phỏng ở 2 lượt song song, 10 hạt giống mỗi ô (cột "V2 chọn" dùng 20); so với V1 = 15,1, không so với 12.

| Giả định thêm so với mục B10.3 | Tốt | Trung bình | Xấu |
|---|---|---|---|
| KT1 | Không phát sinh bước | Không phát sinh bước | +2% bước |
| KT2: đầu vào giảm; bước tăng | 16%; 0 | 13%; 2% | 9%; 8% |
| KT3: bước tăng vì tính lại | 3% | 5% | 10% |
| KT4: bước HTTP bớt thêm; thời gian tự đi các trang | 33%; 113 giây | 16%; 113 giây | 3%; 128 giây |

Bảng cho KT2 lợi thế vì nó **giả định** việc rút ngữ cảnh gần như không làm phát sinh bước. KT4 còn chưa bị trừ 3 request và khoảng 46 nghìn token cho mỗi lần tự đi các trang, nên thực tế kém hơn con số trên. KT3 không được cộng lợi ích về độ đúng, vì mô phỏng không đo được độ đúng.

### B11.7 Bản được chọn: "V2 lõi gọn"

KT1 cộng hai cơ chế giao diện có bằng chứng đo được (TP3, TP4). Các ý hay của KT2 và KT3 nằm sẵn sau công tắc, mặc định tắt.

```mermaid
flowchart TD
    subgraph HOST["Harness trên host"]
        LIM["Bộ giữ nhịp<br/>8 request / 62 giây, không tự hạ"]
        MAIN["Vòng chính V Pro medium"]
        LAD["Bậc thang request còn lại"]
        FIN["Máy trạng thái kết thúc"]
        AUD["Soát V Pro low<br/>không thấy ghi chú người làm"]
        RD["Đọc ảnh V Pro<br/>lô 20–25 trang"]
    end
    subgraph BOX["Container của đề"]
        SV["Khảo sát V1 + phụ lục ≤ 1.500 ký tự"]
        SH["bash, Python"]
        GUI["Công cụ màn hình"]
        LED[("Sổ ghi web<br/>ghi trước khi gửi")]
        IMG[("Ảnh vừa chụp")]
    end
    SV --> MAIN
    RD --> MAIN
    MAIN --> SH
    MAIN --> GUI
    SH --> IMG --> MAIN
    SH --> LED
    GUI --> MAIN
    LAD --> MAIN
    LED --> FIN
    MAIN --> FIN --> AUD
    AUD -- "nghi ngờ" --> MAIN
    LIM -.-> MAIN
    LIM -.-> AUD
    LIM -.-> RD
```

```mermaid
stateDiagram-v2
    state "Khảo sát" as KhaoSat
    state "Làm bài" as LamBai
    state "Ghi ngay phần đã chắc" as GhiNgay
    state "Kiểm bằng mã" as KiemMa
    state "Soát độc lập" as Soat
    state "Soát ngắn" as SoatNgan
    state "Đóng: đã soát" as Dong_DaSoat
    state "Đóng: sạch, chưa soát" as Dong_ChuaSoat
    state "Đóng: còn lỗi, có ghi lại" as Dong_ConLoi
    [*] --> KhaoSat
    KhaoSat --> LamBai
    LamBai --> LamBai: request còn nhiều
    LamBai --> GhiNgay: còn ≤ 6 và thiếu tệp
    GhiNgay --> LamBai
    LamBai --> KiemMa: gọi finish
    KiemMa --> LamBai: còn lỗi cụ thể, trước giây 535
    KiemMa --> Soat: sạch, trước giây 430
    KiemMa --> Dong_ChuaSoat: sạch, đã muộn
    KiemMa --> Dong_ConLoi: hết cơ hội sửa
    Soat --> Dong_DaSoat: ok
    Soat --> LamBai: có nghi ngờ
    Soat --> SoatNgan: bị cắt
    SoatNgan --> Dong_DaSoat: kết luận được
    SoatNgan --> LamBai: vẫn không kết luận
    Dong_ChuaSoat --> [*]
    Dong_ConLoi --> [*]
    Dong_DaSoat --> [*]
```

---

## B12. Ba vòng phản biện và phân xử

### B12.1 Vòng 2: phán quyết của ba nhóm

M ưu tiên độ đúng, N ưu tiên tài nguyên, O ưu tiên đơn giản và tuân thủ. Ba nhóm nhận cùng một bộ bằng chứng và không thấy bài của nhau.

| | M | N | O | Phán quyết cuối |
|---|---|---|---|---|
| TP1 | Giữ, sửa lý do | Giữ | Làm | **Lõi** |
| TP2 | Giữ, tách trần 11.000 | Giữ | Bản gọn 55/60 giây | **Lõi**, theo công thức, sàn 50 giây |
| TP3 | Giữ, kèm tên và giờ tạo | Giữ | Làm, cho mọi loại giao diện | **Lõi** |
| TP4 | Giữ, chỉ khi máy chủ khớp | Giữ, tính lại lợi ích | Làm, có van xả | **Lõi**, có van xả, trả kèm ảnh |
| TP5 | Ngoài lõi | Có điều kiện, ngưỡng 6 ảnh | Chỉ bản gọn | **Sau công tắc**, bản gọn 6 ảnh |
| TP6 | Một nửa | Giữ | Làm | **Lõi**, bản của M |
| TP7 | Ưu tiên cao | Giữ | Làm, cẩn thận `TypeError` | **Lõi** |
| TP8 | Chỉ nối thêm | Giữ | Phần an toàn | **Lõi**, chỉ nối thêm |
| TP9 | Làm đầu tiên | Bắt buộc | Bắt buộc | **Việc số 0** |
| TP10 | Tắt sẵn | Bản nhẹ, có điều kiện | Không bật | Sau công tắc |
| TP11 | Bỏ | Bỏ | Bỏ | **Bỏ** |
| TP12 | Chỉ web, chỉ cảnh báo | Có điều kiện | Bỏ bản đầy đủ | Sau công tắc, bản cảnh báo |
| TP13 | Có điều kiện | Có điều kiện | Bỏ | Sau công tắc, chờ phép đo trùng lỗi |
| TP14 | Có điều kiện | Giữ nửa | Bỏ, trừ bản 12 dòng | Đi kèm TP5 |
| TP15 | Bỏ | Bản nhẹ, có điều kiện | Bỏ | Sau công tắc |
| TP16 | **Vào lõi** | **Vào lõi** | **Vào lõi** | **Lõi** (bản nháp để sau công tắc) |
| TP17, TP18, TP19 | Bỏ | Bỏ | Bỏ | **Bỏ** |
| TP20 | Thử 1 request | Bỏ | Bỏ | Chỉ ghi số liệu ở chế độ bóng, nếu BTC cho stream |
| TP21 | Bỏ | Bỏ | Bỏ | **Bỏ** |

Số phiếu không phải bằng chứng. Bảng dưới ghi lý do thật.

### B12.2 Vòng 3: những chỗ bất đồng và căn cứ phân xử

| Bất đồng | Các bên | Căn cứ quyết định | Kết quả |
|---|---|---|---|
| Đọc cuộn gộp có vào lõi không | Bản nháp và O: có. M: không | Lượt xong và hết giờ cuộn như nhau; 18/28 chuỗi chỉ dài một bước; model gần như không dùng tính năng tương tự đã có; mô phỏng: 9,7 so với 9,7 | Theo M. Để sau công tắc |
| Đọc gộp có mở thêm đường đọc sai không | M: có. O, N: không đáng kể | Đúng với bản qua người đọc phụ: 8 trang có thể chỉ còn 59% khả năng đúng hết. Bản gửi ảnh thẳng cho model chính thì không thêm đường sai mới | Chỉ giữ bản gửi ảnh thẳng |
| Bỏ vòng tự rà | Bản nháp: bỏ cả 16. M: chỉ bỏ 7 | 4/13 vòng "soát hỏng" có hành động, 1 lần ghi thật; 0/7 vòng "đã muộn" | Theo M |
| Sửa cột trống trong khảo sát | Bản nháp: sửa tại chỗ. M, O: nguy hiểm | 64/88 lượt xong đi qua mã này; 15/55 thẻ PDF đã sát trần | Chỉ nối thêm, có phép thử tiền tố |
| 429 có do tải của mình không | Bản nháp: không. M: có | Đếm lại theo phút đồng hồ: 0% lên 17% | M đúng. TP1 vẫn giữ vì lợi lớn hơn giá |
| Thẻ mô tả màn hình và ảnh đầu tiên | Bản nháp coi là mới | Mã V1 đã làm cả hai | Bỏ khỏi thiết kế, chỉ giữ việc trả lời tại chỗ lệnh dò |
| Mức lợi của việc chặn dò | Bản nháp: −0,49 triệu token | 23/51 bước ở một lượt; bộ chặn trúng khoảng 60%; lệnh bị chặn vẫn tốn request | Hạ còn −0,15 đến −0,3 triệu |
| Nhịp theo phút đồng hồ | H: tốt hơn. O: dễ bị coi là lách | Có thể vượt 8 request trong 60 giây trượt | Dùng cửa sổ trượt |
| Rút khảo sát | N, I: nên. M, C, O: không | Hòa vốn 0,8 bước; làm sai thêm 0,2–0,5 bài/100 là lỗ | Sau công tắc, thử trước TP10 |
| Cắt người soát để bớt token | Một nhóm vòng trước đề nghị | Đáng 0,13–0,4 điểm; chỉ cần cứu 0,4 bài/100 là đáng giữ; trên ca có đáp án bắt 2/4 lỗi | Giữ |

### B12.3 Lỗi của chính tôi bị phản biện tìm ra

1. Mô phỏng cho 429 rơi đều trong phút, làm lợi ích thời gian phồng lên khoảng 10% (N).
2. Kết luận "429 không phụ thuộc tải của mình" dựa trên cửa sổ sai (M).
3. Coi thẻ mô tả và ảnh đầu tiên là ý mới trong khi V1 đã có (cả ba nhóm).
4. Mốc chờ 48 giây mâu thuẫn với trần 11.000 token (M).
5. Cách ghi sổ trước khi gửi trong bản nháp sẽ làm hỏng mọi lần ghi tiếp theo (O).

### B12.4 Khi nào lựa chọn này sai

| Nếu thấy | Thì nên đổi sang |
|---|---|
| BTC cho biết bộ kín có từ 35% đề giao diện | Làm KT4 bản tối thiểu, chỉ khi còn thời gian trước tối 26/12 |
| BTC chạy từ 4 lượt song song | Cân nhắc bật TP15 và TP10 nhẹ dù chưa chứng nhận đủ; ưu tiên giữ nhóm file và web |
| BTC chạy 1 lượt với hạn mức rộng | Bật TP12, TP13 đầy đủ: request rẻ, độ đúng đáng mua |
| Lượt "xong nhưng sai" từ 8% trở lên trên dạng đề mới | KT3 |
| Công thức token dốc: −10% token đáng từ 1 điểm | KT2 |
| Lỗi mất cột trống làm sai trên 3/64 lượt | Phụ lục không đủ; phải sửa thẻ tại chỗ |

---

## B13. Ánh xạ giải pháp vào mã V1

Mọi liên kết trỏ tới commit `b2d8aac`. Dòng mã và giờ là ước lượng.

| Giải pháp | Chỗ trong V1 | Sửa gì | Dòng | Giờ | Kiểm bằng 0 token |
|---|---|---|---:|---:|---|
| TP1 | [llm.py:50–52, 92–109](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/llm.py#L50-L109) | Bỏ hạ nhịp; giãn thêm chỉ khi 3 lần 429 liền | 8 | 1,5 | Đồng hồ giả: mọi cửa sổ 60 giây ≤ 8 request |
| TP2 | [llm.py:202, 229](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/llm.py#L202-L229); [agent.py:199, 341, 505](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/agent.py#L341) | Hàm `first_wait`; đếm số lần **quá giờ**, không đếm `attempt`; trần đọc ảnh 7.000 | 10 | 1,5 | 429 rồi treo: vẫn dùng mốc ngắn; trần 11.000 chờ khoảng 90 giây |
| TP3 | [agent.py:451–453](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/agent.py#L451-L453) | Tìm ảnh mới trong `/tmp`, trả tối đa 2, kèm tên và giờ | 25 | 3 | 0, 1, 50 ảnh; ảnh cũ không bị gửi lại |
| TP4 | [agent.py:451](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/agent.py#L451); [prompts.py:33–40](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/prompts.py#L33-L40) | Trả lời tại chỗ kèm ảnh; van xả sau 2 lần `gui` lỗi | 25 | 3 | Đưa mọi lệnh trong log qua bộ chặn: 0 lệnh bị chặn ở 89 lượt không phải HTTP |
| Dừng chuỗi, câu bị cắt, báo ảnh bị bỏ | [agent.py:368–387, 486](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/agent.py#L368-L387) | Cờ lỗi riêng, không dựa vào kiểu chuỗi | 12 | 1 | Lỗi kèm ảnh cạnh `finish` vẫn bị bắt |
| TP6 | [agent.py:298–305, 499–546](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/agent.py#L499-L546); [prompts.py:95](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/prompts.py#L95) | Máy trạng thái; bỏ ghi chú khỏi đầu vào soát; soát ngắn khi bị cắt | 30 | 3 | Quét mọi tổ hợp của bảng B6.1 |
| TP7 | [web.py:341–357, 388](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/box/web.py#L341-L357); [probe.py:239–244](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/box/probe.py#L239-L244) | Ghi trước khi gửi; bỏ csrf khỏi khóa; trạng thái không rõ buộc đọc lại | 20 | 2,5 | Máy chủ giả nhận POST rồi ngắt: 0 ghi đôi |
| TP8 | [probe.py:44–78](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/box/probe.py#L44-L78); [web.py:520–521](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/box/web.py#L520-L521) | Chỉ nối phụ lục; "huy" so theo đoạn đường dẫn, chỉ liệt kê, chưa tự mở | 30 | 3,5 | Thẻ V1 là tiền tố nguyên văn của thẻ V2 |
| Nhận dạng môi trường | [probe.py:158–190](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/box/probe.py#L158-L190) | Không phân biệt hoa thường và chuẩn hóa NFC cho "màn hình"; chỉ nhận tệp phiên có đúng định dạng | 12 | 1,5 | Khoảng 40 bài dò tên gọi lạ |
| Không ném lỗi khi đã có kết quả | [agent.py:301–304, 345–349](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/agent.py#L298-L305) | Có tệp hoặc đã ghi thì kết thúc bình thường | 6 | 0,5 | Gateway giả hỏng ở phút 9 |
| Tên model | [llm.py:153–156, 196–197](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/llm.py#L153-L197) | Tìm "pro" trong tên; ghi cảnh báo khi phải đoán | 6 | 0,5 | Tên giả |
| TP16 | [agent.py:397–405](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/agent.py#L397-L405) | Bậc thang theo request còn lại | 15 | 1,5 | Đồng hồ giả: nhắc đúng mốc, mỗi mốc một lần |
| Nhiệt độ sau quá giờ | [llm.py:275–276](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/llm.py#L275-L276) | Bỏ | 2 | 0,1 | Có sẵn |
| TP9 | `harness/requirements.lock:82`; tệp mới | Thêm điều kiện nền tảng cho `pywin32`; Dockerfile | 60 | 10 | Cài trong Linux sạch, chạy bộ test, quét khóa |
| Ghi thêm số liệu | [trajectory.py:29–43](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/trajectory.py#L29-L43); [llm.py:281–283](https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/llm.py#L281-L283) | Các trường ở mục B8 | 15 | 1 | Schema trajectory vẫn hợp lệ |

**Sau công tắc:** TP5 bản gọn (25 dòng, 4 giờ), TP10 nhẹ (10; 1,5), TP15 nhẹ (15; 2), TP12 bản cảnh báo (20; 2,5), TP13 (60; 8), TP14 bản gọn (12; 1,5).

**Lưu ý về công tắc:** khi chấm, BTC chỉ truyền khóa, địa chỉ và tên model [B]. Vì vậy mặc định trong mã phải là cấu hình cuối cùng; biến môi trường chỉ dùng khi thử.

---

## B14. Kế hoạch thí nghiệm (chỉ thiết kế, chưa chạy)

### B14.1 Cổng 0 token, bắt buộc qua trước

| # | Phép thử | Đạt khi | Loại khi |
|---|---|---|---|
| Z1 | Cài gói từ lock trong image Linux sạch, chạy toàn bộ test cũ (55 hàm test) | Xanh | Không cài được: dừng mọi việc khác |
| Z2 | Gateway giả: treo, 429 dồn, câu bị cắt, tốc độ chậm gấp đôi, mất phản hồi | 0 ghi trùng; 0 công cụ chạy từ câu bị cắt; ≤ 8 request trong mọi 60 giây | Bất kỳ vi phạm nào |
| Z3 | Khảo sát V1 so với V2 trên cùng môi trường | Thẻ V1 là tiền tố nguyên văn | Lệch một ký tự |
| Z4 | Đưa lệnh trong log V1 qua bộ chặn dò (chỉ xuất cờ) | 0 lệnh bị chặn ở lượt không phải HTTP | ≥ 1 |
| Z5 | Khoảng 40 môi trường nhỏ với tên gọi lạ | Nhận đúng nền, có đủ công cụ | Nhận nhầm nền |
| Z6 | Giao diện giả: con trỏ nháy, đồng hồ, hộp thoại bất ngờ | Không bấm ghi hai lần | ≥ 1 lần |
| Z7 | Phát lại 1.505 lần gửi với bộ giữ nhịp mới | Nhanh hơn V1 ở cả ba trần giả định | Chậm hơn ở bất kỳ trần nào |

### B14.2 Ba gói token

Chi phí tham chiếu [Đ], đo lại từ batch V1. Đây là điều quyết định cỡ của kế hoạch:

| Loại lượt | Trung bình | Trung vị | Cộng dồn sau 4 / 8 / 12 request chính |
|---|---:|---:|---|
| Giao diện | 289K | 295K | 24K / 60K / 97K |
| Web | 199K | 171K | 48K / 109K / 154K |
| File | 124K | 58K | 46K / 82K / 100K |

| Phép thử | Câu hỏi | Token | 0,5 triệu | 1,5 triệu | 3 triệu |
|---|---|---:|:---:|:---:|:---:|
| T1. 5 lượt HTTP tự tạo, dừng sau 4 request chính | Model còn dò dịch vụ không, khi đã bị trả lời tại chỗ | 120K | ✓ | ✓ | ✓ |
| T2. Lượt giao diện trọn vẹn | Có hỏng thô không; số bước so với V1 | 290K mỗi lượt | 1 HTTP | 1 HTTP, 1 X11 | 1 HTTP, 1 X11 |
| T3. 4 đề file và web trong bộ ví dụ của kit, chạy từ image cuối | Gói có chạy được không; bài đang đúng còn đúng không | 650K | | ✓ | ✓ |
| T4. Rút khảo sát, 3 bài × 2 nhánh | Có phát sinh bước không | 1.000K | | | ✓ |
| T5. 12 bài có bẫy × 2 lời giải, mỗi lời giải một hai request | Hai lời giải cùng model sai trùng nhau bao nhiêu | 250K | | | ✓ |
| T8. 60 trang tự tạo × Pro và Flash × 2 | Flash có kém khi đọc không | 80K | | | ✓ |
| Dự phòng | | | 90K | 150K | 320K |
| **Tổng** | | | **500K** | **1,5M** | **3,0M** |

**Hai phép thử không vừa gói nào:**
- T6, rút ngữ cảnh giao diện (3 bài × 2 nhánh): khoảng 1,7 triệu token.
- T7, V Pro mức low cho bước dễ (16 trạng thái): khoảng 250K, và chỉ đủ để loại chứ không đủ để chứng nhận.

Hệ quả: việc rút ngữ cảnh ở đề giao diện sẽ **không** được chứng nhận trước 31/12, nên giữ ở trạng thái tắt.

**Tự đính chính:** bản nháp đầu của tôi lấy khoảng 100K cho một lượt giao diện, theo trung vị của các lượt chạy thử cũ. Số đo từ batch là 289K, nên kế hoạch đã phải thu nhỏ.

```mermaid
flowchart TD
    Z["Cổng 0 token Z1–Z7"] -->|"đạt"| T1["T1: 5 lượt mở đầu HTTP"]
    Z -->|"hỏng"| FIX["Sửa hoặc bỏ thành phần"] --> Z
    T1 -->|"≥ 3/5 vẫn dò từ 2 lần"| OFF4["Tắt TP4"]
    T1 -->|"≤ 2/5"| T2["T2: lượt giao diện trọn vẹn"]
    OFF4 --> T2
    T2 -->|"ghi nhầm hoặc ngoại lệ"| R2["Quay về bản hạ tầng"]
    T2 -->|"sạch"| T3["T3: đề ví dụ, từ image"]
    T3 -->|"hỏng bài V1 làm đúng, lặp lại được"| R2
    T3 -->|"giữ nguyên"| FREEZE["Đóng băng 22:00 ngày 28/12"]
    T3 --> T4["T4: rút khảo sát"]
    T4 -->|"thêm ≥ 0,8 bước/lượt hoặc sai 1 bài"| OFF15["Để tắt"]
    T4 -->|"đạt"| ON15["Bật bản nhẹ, chạy lại T3"]
```

### B14.3 Luật dừng

- **Dừng ngay một thành phần** khi: ghi trùng, ghi nhầm bản ghi, sai ràng buộc, hoặc làm hỏng một bài mà đối chứng làm đúng, lặp lại được.
- **Dừng vô ích:** sau vòng đầu nếu số bước giảm dưới 2%; sau vòng hai nếu dưới 6%.
- **T5:** hai lời giải trùng lỗi trên 70% thì bỏ TP13; dưới 30% thì mở rộng.
- **T8:** Flash sai nhiều hơn Pro từ 3 trường trở lên thì bỏ ý dùng Flash. Hòa nhau chưa phải bằng chứng để đổi.
- **TP5:** chỉ bật nếu có thêm lượt HTTP so cặp cho thấy model tự dùng nó và số bước giảm từ 2 bước mỗi lượt. Một lượt T2 không đủ để kết luận.

### B14.4 Phép thử nhỏ này nói được gì và không nói được gì

| Muốn biết | Có đủ mẫu không |
|---|---|
| Có hỏng hạ tầng, có vỡ thô | Đủ. Nhưng 0/6 lượt hỏng vẫn cho phép tỉ lệ hỏng thật tới 39% |
| Số bước giảm 20–30% | Không, với ba gói này. Cần 8–12 bài so cặp |
| Độ đúng thay đổi 5 điểm | **Không.** Cần cỡ 290 đề × 3 lượt |
| Điểm public của V2 | Không. Chỉ batch thật mới cho số, và một batch có sai số chuẩn khoảng 3,4 điểm |

**Chống tối ưu theo đề công khai:** bài tự tạo do người không đọc lời nhắc của harness viết; 4 bài giữ kín tới 29/12; không so khớp theo mã đề, tên đề hay chuỗi đặc trưng; mọi thay đổi phải có lý do từ cơ chế, không từ một đề cụ thể.

### B14.5 Batch public mới

Mặc định **không chạy**: nó tốn khoảng 19–21 triệu token, điểm vòng 1 không tính giải [B], và sai số lớn hơn cải tiến cần đo. Chỉ chạy khi đủ cả bốn: BTC xác nhận quota vòng 2 tách riêng hoặc còn hơn 82 triệu sau batch; chạy đúng image đã đóng băng; các phép thử trên không kém V1; cả đội đồng ý.

---

## B15. Danh sách ưu tiên

### P0: làm trước 26/12

| Thứ tự | Việc | Giờ | Vì sao ở P0 |
|---:|---|---:|---|
| 0 | Gửi câu hỏi cho BTC (mục B16) | 0,5 | Câu trả lời đổi cả thiết kế |
| 1 | Sửa lock, dựng image Linux, chạy test trong đó | 10 | Không cài được thì mọi điểm bằng 0 |
| 2 | Giữ nhịp, thời gian chờ, nhiệt độ | 3 | Đòn thời gian mạnh nhất, kiểm được bằng 0 token |
| 3 | Dừng chuỗi khi lỗi, câu bị cắt, không ném lỗi khi có kết quả, tên model | 2 | Lỗi thật trong mã |
| 4 | Sổ ghi web | 2,5 | Chống ghi đôi |
| 5 | Trả ảnh ngay; trả lời lệnh dò | 6 | Hai cơ chế giao diện có bằng chứng |
| 6 | Bậc thang request còn lại; máy trạng thái kết thúc | 4,5 | Cả ba phản biện cùng đưa vào lõi |
| 7 | Phụ lục khảo sát; nhận dạng môi trường | 5 | Chỉ nối thêm |
| 8 | Ghi thêm số liệu | 1 | Nghiên cứu lần sau cần |

Đóng gói 10 giờ nằm ở quỹ riêng. Phần còn lại là 24,5 giờ; nếu trượt 30% thì thành 32 giờ, cộng 8–10 giờ chạy phép thử là 40–42 trên quỹ khoảng 48 giờ của hai người. Nếu trễ, bỏ việc số 7 trước.

### P1: chỉ khi P0 xong trước 27/12

Đọc cuộn gộp bản gọn; rút khảo sát nhẹ; rút ngữ cảnh giao diện nhẹ; danh sách việc bản cảnh báo; bỏ công cụ `edit`, gọn lời nhắc.

### P2: sau cuộc thi hoặc khi có thêm người

Tính lại độc lập trước khi ghi; streaming; Flash đọc ảnh; Pro low; KT4 đầy đủ.

### Lịch

```mermaid
gantt
    dateFormat YYYY-MM-DD
    axisFormat %d/%m
    tickInterval 1day
    section Bắt buộc
    Hỏi BTC, sửa lock, dựng image      :a1, 2026-12-24, 2d
    Chạy từ image, tài liệu            :a2, 2026-12-28, 2d
    section Lõi V2
    Gateway, sổ ghi, lỗi nhỏ           :b1, 2026-12-24, 2d
    Giao diện, kết thúc, bậc thang     :b2, 2026-12-25, 2d
    Phép thử T1, T2, T3                :b3, 2026-12-26, 2d
    section Chốt
    Bỏ phần chưa chứng minh 18h        :milestone, m1, 2026-12-28, 0d
    Đóng băng 22h                      :milestone, m2, 2026-12-28, 0d
    Tài liệu vòng 1                    :c1, 2026-12-29, 2d
    Nộp vòng 2                         :milestone, m3, 2026-12-31, 0d
```

**Bốn điểm quay lui:** R0 = V1 cộng sửa đóng gói (25/12). R1 = R0 cộng gateway và sổ ghi. R2 = R1 cộng kết thúc và bậc thang (26/12). R3 = R2 cộng giao diện (27/12). Lúc nào cũng có một bản chạy được để nộp. Vòng 2 nộp tối đa 3 lần và BTC dùng bài cuối cùng [B], nên giữ lại một lượt nộp để quay về R0 nếu cần.

---

## B16. Câu hỏi cho BTC

Xếp theo mức làm thay đổi thiết kế.

| # | Câu gửi nguyên văn | Thay đổi điều gì | Giả định an toàn khi chưa có trả lời |
|---:|---|---|---|
| 1 | "Khi chạy Private, BTC chạy bao nhiêu nhiệm vụ song song, và hạn mức request mỗi phút của key là bao nhiêu, đếm theo phút đồng hồ hay cửa sổ trượt?" | Số request cho mỗi lượt; có bật bản tiết kiệm không | 2–4 lượt, 8 request/phút, cửa sổ trượt |
| 2 | "Gói vòng 2 cần Docker image theo cấu trúc nào (entrypoint, phiên bản Python, có sẵn Harbor/track2 không)? BTC có mẫu không?" | Toàn bộ cách đóng gói | Image Linux amd64 đủ phụ thuộc, kèm mã nguồn |
| 3 | "'Nhận Docker 31/12' là đội nộp cho BTC phải không? Cổng vòng 1 và hạn chốt vòng 2 là mấy giờ?" | Ngày đóng băng | Đội nộp; sẵn sàng từ 00:00 ngày 31/12 |
| 4 | "Khi chạy Private, BTC dùng key nào? 3 lượt có trừ vào 150 triệu token của đội không?" | Được tiêu bao nhiêu trước 31/12 | Có trừ; giữ lại 82 triệu |
| 5 | "Độ chính xác có điểm từng phần không? Hiệu quả token tính theo công thức nào, có tính token của lượt không đạt và lượt hết giờ không?" | Có nên ghi nháp sớm; mức cắt token | Đúng/sai; tính mọi token |
| 6 | "Với nhiệm vụ giao diện, có bắt buộc thao tác qua màn hình không?" | Đường tắt cho desktop | Bắt buộc |
| 7 | "Harness có được dùng `stream=True` không? Request bị client ngắt có tính token không?" | Phát hiện request treo sớm | Không dùng |
| 8 | "OCR cục bộ như Tesseract có bị coi là mô hình ngoài danh sách không?" | Đường đọc ảnh thứ hai | Bị cấm |
| 9 | "Hướng dẫn chung theo loại công việc, không theo mã đề, có được phép trong prompt không?" | Lời nhắc theo nền | Chỉ quy tắc chung |
| 10 | "Có được bỏ `reasoning_content` và rút tham số `tool_calls` của các bước cũ khi gửi lại lịch sử không?" | Rút ngữ cảnh | Rút ngắn, không xóa |

---

## B17. Rủi ro mà nghiên cứu không giải được

1. **Không biết đề nào sai.** Portal chỉ cho một điểm tổng. Mọi suy luận về "lỗi âm thầm" đều là khoảng: từ 1,4 tới 13,4 điểm.
2. **Không biết số lượt song song và hạn mức của BTC.** Đây là biến ảnh hưởng lớn nhất trong mọi mô phỏng.
3. **Không biết tỉ lệ đề giao diện trong bộ kín.** Public có 23 lượt. Nếu bộ kín nhiều hơn, lõi V2 yếu đi nhanh.
4. **Không biết hành vi mới của model.** Mọi mô phỏng giả định model đi đường cũ. Thay đổi công cụ có thể đổi đường đi.
5. **Không đo được cải tiến dưới khoảng 5 điểm** với bất kỳ ngân sách nào đội có.
6. **Desktop HTTP vẫn là lỗ hổng.** Không đòn nào có bằng chứng chữa được nó.
7. **Độ lệch giữa ba lượt của cùng một đề chưa từng được đo** trên hệ này, dù nó đáng 20 điểm.

---

## B18. Giả định sai, kết quả âm tính và ý mượn từ ngành khác

### Giả định sai hay gặp

| Nghe có lý | Số liệu nói gì |
|---|---|
| Cắt token thì hết timeout | Cắt nửa đầu vào: 15,2 còn 15,3 lượt hết giờ [M] |
| Ảnh tốn token, phải bớt ảnh | Ảnh chỉ 7,9% batch; suy luận cũ gửi lại mới đắt nhất [Đ] |
| Model phải nhớ tốt hơn | 0 lần gọi giống hệt lần thứ ba [Đ] |
| Dặn trong lời nhắc là đủ | V1 đã cấm đi đường khác, model vẫn dò; đã dặn gộp, vẫn có 41–45 bước chỉ để mở ảnh [Đ] |
| Nhiều agent thì tốt hơn | Bỏ phân cấp ở một hệ giao diện: request từ 73,6 còn 41,4 và điểm tăng [P] |
| Hai lần tính giống nhau là đúng | Cùng model sai trùng nhau nhiều [P] |
| Nhiệt độ 0 thì ổn định | Độ lệch giữa các lần chạy không giảm [P] |
| Bớt lượt hết giờ là tăng điểm | "Hết giờ" là nhãn. Kết thúc sớm cũng làm số này đẹp lên |

### Kết quả âm tính của chính nghiên cứu này

- Phát lại thao tác mẫu: bị loại bởi phép thử tự đặt (0/8).
- Máy tự đi hết các trang: mức trung bình thua lõi gọn (10,3 so với 9,7).
- Đọc cuộn gộp: không đổi số lượt hết giờ trong mô phỏng (9,7 so với 9,7).
- Xáo thứ tự đề, đổi thứ tự hàng đợi: trong nhiễu.
- Gộp `finish`: 0 lượt hết giờ được cứu.
- Trạng thái mười trường: tốn gần gấp đôi token ra của một lượt giao diện.

### Ý mượn từ ngành khác

| Ngành | Ý | Dùng không |
|---|---|---|
| Cơ sở dữ liệu | Ghi nhật ký trước khi làm; khóa chống trùng | **Có**, sổ ghi web |
| Cơ sở dữ liệu | Saga, bù trừ, hai pha | Không: thư đã gửi thì không rút lại được |
| Hệ phân tán | Ngắt mạch, chờ theo phân vị đuôi | **Có**, thời gian chờ và giãn khi nghẽn |
| Hệ phân tán | Gửi hai bản song song, lấy bản về trước | Không: thứ khan hiếm chính là request |
| Trình biên dịch | Chỉ biên dịch lại phần đổi; thông báo lỗi ngắn, đúng chỗ | Đã có ở V1 |
| Trình biên dịch | Biên dịch vết chạy thành chương trình | Không: đề không lặp đủ |
| Lập lịch | Hạn sớm nhất, ít dư nhất | Không: mô phỏng cho lợi gần bằng 0 |
| Điều khiển | So trạng thái thật với trạng thái mong đợi | Một phần: báo vị trí thay đổi |
| Truy hồi thông tin | Mục lục và lấy theo nhu cầu | Sau công tắc |
| Kỹ thuật phần mềm | Phép thử tiền tố, phép thử đột biến | **Có**, cho khảo sát và bộ kiểm |

---

## B19. Nguồn

**Dấu ✔**: tôi đã đối chiếu con số hoặc câu kết luận với tóm tắt hay bản gốc trên arXiv. **Dấu ◦**: đọc qua công cụ trích trang, nên mở lại bảng gốc trước khi trích ở nơi khác. Không nguồn nào đo trên model VNPT.

### Agent giao diện

| Nguồn | Kết quả dùng | Điều kiện | Giới hạn với đội |
|---|---|---|---|
| ✔ [2612.12163](https://arxiv.org/abs/2612.12163), gộp thao tác | Huấn luyện: 24,01 xuống 16,49 request. Chỉ nhắc bằng lời: còn 22,55 | Qwen3.5-27B, 361 đề OSWorld | Phần lợi lớn cần huấn luyện |
| ✔ [2506.16042](https://arxiv.org/abs/2506.16042), OSWorld-Human | Lập kế hoạch 53%, tự xét 34%, chụp màn hình 2% thời gian | Quỹ đạo do người gộp | Là trần của con người |
| ✔ [2404.07972](https://arxiv.org/abs/2404.07972), OSWorld | 369 đề máy tính thật, chấm bằng trạng thái | | Không giới hạn 600 giây |
| ✔ [2501.12326](https://arxiv.org/abs/2501.12326), UI-TARS | OSWorld 24,6 với 50 bước, 22,7 với 15 bước | Model riêng | Không được dùng model khác. Bài học: thêm nhiều bước chỉ thêm ít điểm |
| ✔ [2410.08164](https://arxiv.org/abs/2410.08164), Agent S; ✔ [2510.02250](https://arxiv.org/abs/2510.02250), Agent S3 | Agent S tăng 9,37 điểm nhờ kế hoạch phân cấp. ◦ Agent S3 bỏ phân cấp: 73,6 xuống 41,4 request | GPT-4o; GPT-5, 100 bước | Hai kết quả trái chiều theo đời model |
| ✔ [2401.10935](https://arxiv.org/abs/2401.10935), SeeClick; ✔ [2408.00203](https://arxiv.org/abs/2408.00203), OmniParser | Định vị phần tử chỉ từ ảnh | Model huấn luyện riêng | **Không dùng được** theo luật ba model |
| ✔ [2412.05467](https://arxiv.org/abs/2412.05467), BrowserGym; ✔ [2307.13854](https://arxiv.org/abs/2307.13854), WebArena | Khung đánh giá agent web | Có DOM hoặc cây trợ năng | Desktop HTTP chỉ trả ảnh. Chỉ mượn cách chấm theo trạng thái |
| ✔ [2604.18860](https://arxiv.org/abs/2604.18860), PUSV | So ảnh quanh đích trước khi bấm | Ubuntu GNOME, bài toán bảo mật | Ngưỡng phải hiệu chỉnh lại |
| ✔ [2610.41432](https://arxiv.org/abs/2610.41432), HCU | ◦ 28,6 so với 40,7 bước | Có cây trợ năng | Phần lợi lớn nhất ta không có |
| ✔ [2610.36874](https://arxiv.org/abs/2610.36874), AdaGround | ◦ Phóng to giúp đích nhỏ, không giúp đích lớn | Nhiều lời gọi mỗi lần bấm | Quá đắt với 8 request/phút |
| ✔ [2602.20502](https://arxiv.org/abs/2602.20502), ActionEngine; ✔ [2611.36322](https://arxiv.org/abs/2611.36322), biên dịch vết | ◦ 10,2 xuống 1,8 và 10,1 xuống 1 lời gọi | Phải dò ứng dụng hoặc có vết trước | Đề mới, không có vết |
| ◦ [2604.21375](https://arxiv.org/abs/2604.21375) | Tăng từ 15 lên 50 bước thêm 7–20 điểm | OSWorld | Ủng hộ: thiếu bước là mất điểm |

### Ngữ cảnh, bộ nhớ, model

| Nguồn | Kết quả dùng | Điều kiện | Giới hạn với đội |
|---|---|---|---|
| ✔ [2609.32961](https://arxiv.org/abs/2609.32961) | Nén theo số bước làm tăng 10–27% số lời gọi | Bài lập trình | Khác loại việc |
| ✔ [2609.29875](https://arxiv.org/abs/2609.29875) | Bỏ bớt suy luận cũ: điểm trung bình 0,699 lên 0,718 trên 260 đề | Một model, không kiểm định | Có nhóm đề giảm điểm |
| ✔ [2508.21433](https://arxiv.org/abs/2508.21433) | Che kết quả cũ giảm khoảng nửa chi phí, độ đúng tương đương | SWE-bench | V1 đã làm |
| ✔ [2606.31612](https://arxiv.org/abs/2606.31612) | Trạng thái có cấu trúc giúp agent Android | Model lập kế hoạch mạnh | Gián tiếp |
| ✔ [2609.20804](https://arxiv.org/abs/2609.20804) | Bỏ công cụ kế hoạch: model 30B từ 25,2 xuống 13,6; model lớn không đổi | Lập trình, chạy một lần | Không rõ V Pro thuộc nhóm nào |
| ✔ [2606.22528](https://arxiv.org/abs/2606.22528) | Nén làm rơi ràng buộc; ghim ngắn thì giữ được | 9 nhiệm vụ | V1 không nén đề bài |
| ✔ [2610.34491](https://arxiv.org/abs/2610.34491) | Tự chọn mức suy luận không hơn chọn ngẫu nhiên có quy tắc | Chạy một lần mỗi mức | Model khác |
| ✔ [2608.08239](https://arxiv.org/abs/2608.08239), Replay Gap | Đổi model: 74–77% rẽ khác ngay hành động đầu; khoảng 3% trạng thái còn đúng | Model 4B/14B | Lý do không tin phát lại để so model |
| ✔ [2602.07150](https://arxiv.org/abs/2602.07150) | Một lần chạy lệch 2,2–6,0 điểm; nhiệt độ 0 vẫn lệch | SWE-bench | Lý do không tin một batch |
| ✔ [2604.17849](https://arxiv.org/abs/2604.17849) | Ngẫu nhiên khi chạy là nguồn thiếu tin cậy của agent máy tính | OSWorld | |

### Mã, kiểm chứng, độ tin cậy

| Nguồn | Kết quả dùng | Điều kiện | Giới hạn với đội |
|---|---|---|---|
| ✔ [2402.01030](https://arxiv.org/abs/2402.01030), CodeAct | Hành động bằng mã, tốt hơn tới 20% trên 17 model | Model 2023 | V1 đã dùng |
| ✔ [2211.10435](https://arxiv.org/abs/2211.10435), PAL; ✔ [2211.12588](https://arxiv.org/abs/2211.12588), PoT; ✔ [2210.03629](https://arxiv.org/abs/2210.03629), ReAct | Để máy tính làm phép tính; xen kẽ nghĩ và làm. PoT hơn CoT khoảng 12% | Bài toán và hỏi đáp | V1 đã dùng |
| ✔ [2407.18901](https://arxiv.org/abs/2407.18901), AppWorld | Tốt nhất khoảng 49%. ◦ Viết cả chương trình một lần: 33,9% | GPT-4o | Phản chứng cho hướng "một chương trình" |
| ✔ [2604.04443](https://arxiv.org/abs/2604.04443), DeonticBench | 84% chương trình sai là do chọn sai quy tắc; 88,2 so với 60,5–66,5 | Prolog | Mã không giúp hiểu luật |
| ✔ [2607.02808](https://arxiv.org/abs/2607.02808) | Dư thừa cùng model đạt 0,27 mức lý thuyết; khác model 0,44 | Bài thuật toán | Trần của tính lại độc lập |
| ✔ [2606.20158](https://arxiv.org/abs/2606.20158) | Biểu quyết ba bản: lỗi trung bình 387 xuống 131 | Một đặc tả | Quá đắt ở đây |
| ✔ [2606.09863](https://arxiv.org/abs/2606.09863) | ◦ Báo xong sai chiếm 45–76% ca hỏng | tau2, AppWorld | Lý do không tin model tự khai |
| ✔ [2601.06112](https://arxiv.org/abs/2601.06112), ReliabilityBench | Diễn đạt lại đề: 96,9 xuống 88,1; giới hạn nhịp là lỗi gây hại nhất | Lỗi được tiêm | Chọn thứ cần thử |
| ✔ [2609.29095](https://arxiv.org/abs/2609.29095), LIMBO | Mất phản hồi: model mạnh vẫn ghi đôi khoảng 0,5% | Dịch vụ giả lập | Ủng hộ sổ ghi |
| ✔ [2602.14849](https://arxiv.org/abs/2602.14849), Atomix | ◦ Chặn trước khi gửi 0/500 lọt; bù trừ 400/500 lọt | Lỗi được tiêm | Ủng hộ chặn trước, bác bù trừ |
| ✔ [2605.22100](https://arxiv.org/abs/2605.22100), MPDocBench | ◦ Chất lượng đọc giảm khi nhiều trang | Anh, Trung | Lý do giới hạn lô |

### Mã nguồn và tài liệu

| Nguồn | Dùng cho |
|---|---|
| Harbor 0.27.0: `terminus_2.py`, `computer_1.py` (đọc trong môi trường của kit) | Cờ báo xong cùng lệnh; trạng thái "chưa chạy" |
| [mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent), [OpenHands SDK](https://github.com/OpenHands/software-agent-sdk), [Terminus-KIRA](https://github.com/krafton-ai/KIRA) | Cắt đầu ra, lưu ra tệp, xác nhận hai lần. KIRA không có phép bỏ thử từng phần |
| [PyPI, pywin32 312](https://pypi.org/project/pywin32/312/#files) | Chỉ có bản cho Windows |
| [Timeouts, retries and backoff with jitter](https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter) | Chọn thời gian chờ theo tỉ lệ cắt nhầm chấp nhận được |
| [Stripe, idempotent requests](https://docs.stripe.com/api/idempotent_requests) | Trùng khóa thì trả kết quả cũ, khác dữ liệu thì báo lỗi |
| Tài liệu API VNPT (`data/extracted/api.txt`), README kit, bản chụp thể lệ 22/12 | Mọi dòng ghi [B] |

**Khoảng trống tài liệu.** Không tìm được số đo công khai về lỗi dấu tiếng Việt của model thị giác trên giấy tờ hành chính. Không xác minh được harness mã mở nào đang đứng đầu Terminal-Bench 2. Trên một trang web, có câu lệnh cài trong nội dung yêu cầu công cụ gửi thêm thông tin; nhóm nghiên cứu đã bỏ qua.

---

# Phần C. Khuyến nghị cuối cùng

> Nếu chính bạn chịu trách nhiệm đưa đội vào nhóm dẫn đầu, bạn sẽ triển khai kiến trúc nào, giữ hoặc loại bỏ phần nào của V1, đầu tư thời gian vào đâu và vì sao?

## C.1. Tôi sẽ triển khai "V2 lõi gọn"

Đó là V1, sửa phần hạ tầng và lỗi, cộng hai cơ chế giao diện có số đo ủng hộ. Tôi **không** triển khai kiến trúc đột phá.

Lý do ngắn gọn: cách làm của V1 chạy xong 76/77 lượt file và web, nên không có lý do viết lại. Chỗ mất điểm lớn nhất nhìn thấy được là 12 lượt hết giờ. Những đòn đã có bằng chứng lấy lại được khoảng một phần ba số đó, với rủi ro thấp. Những đòn mạnh hơn hoặc thua trong mô phỏng, hoặc không kiểm chứng được trước 31/12.

## C.2. Giữ, bỏ, thêm

| Giữ của V1 | Bỏ của V1 | Thêm |
|---|---|---|
| V Pro medium ở vòng chính | Tự hạ nhịp sau 429 | Đóng gói Linux chạy được |
| Khảo sát đầu lượt | Chờ 70–110 giây cho request treo | Thời gian chờ theo trần token |
| Module `web`, chạy Python hàng loạt | Tăng nhiệt độ sau quá giờ | Bash trả ngay ảnh vừa chụp |
| Rút suy luận cũ còn 1.100 ký tự | Chạy tiếp sau lệnh lỗi hoặc câu bị cắt | Trả lời tại chỗ lệnh dò màn hình |
| Người soát độc lập | Ghi chú của người làm trong đầu vào soát | Sổ ghi web, ghi trước khi gửi |
| | Vòng tự rà khi đã quá 430 giây | Bậc thang theo request còn lại |
| | | Phụ lục cảnh báo trong khảo sát |

## C.3. Đầu tư thời gian vào đâu

1. **Đóng gói và câu hỏi cho BTC, ngày đầu tiên.** Gói không cài được là 0 điểm. Số lượt song song quyết định nhiều hơn mọi thuật toán trong báo cáo này.
2. **Gateway, hai ngày đầu.** Rẻ, kiểm được bằng 0 token, có lợi cho cả 100 đề.
3. **Giao diện, ngày 25–27.** Hai cơ chế trong lõi. Đọc cuộn gộp chỉ khi còn giờ.
4. **Không đầu tư** vào bộ chọn model, nhiều agent, phát lại thao tác, hay cắt token đại trà.

## C.4. Kỳ vọng tôi dám ký tên

| Điều | Kỳ vọng ở 2 lượt song song | Nhãn |
|---|---|---|
| Lượt hết giờ | Từ 12 còn khoảng 7–10 (quy đổi từ 15,1 còn 9,7 trên thang mô phỏng) | [M] |
| Token cả batch | Gần như không đổi, 19–20 triệu | [M] |
| Token mỗi lượt xong | Giảm khoảng 6%; mức xấu tăng 2% | [M] |
| Request mỗi lượt | Khoảng 14, không giảm | [M] |
| Thời gian batch | 214–234 phút | [M] |
| Điểm | Tăng nếu lượt được cứu làm đúng. Không dự báo con số | [?] |

**So với bảng mục tiêu:** tôi không thấy bằng chứng cho ≤5 lượt hết giờ, ≤15 triệu token hay ≤11 request mà vẫn giữ được chất lượng. Đuổi theo ba con số đó bằng cách cắt ngữ cảnh hoặc ép kết thúc sớm có thể đạt trên giấy và mất điểm thật.

## C.5. Điều kiện bác bỏ

| Thấy điều này | Làm gì |
|---|---|
| Không cài được trong Linux sạch tới hết 25/12 | Dừng mọi việc khác để sửa |
| Trả lời tại chỗ mà ≥3/5 lượt HTTP vẫn dò từ hai lần | Tắt cơ chế đó |
| Lượt HTTP trọn vẹn ở T2 vẫn hết giờ | Bình thường, đã dự báo. Giữ nếu không có lỗi mới; không mở rộng thêm |
| Một bài V1 làm đúng bị hỏng, lặp lại được | Quay về điểm quay lui gần nhất |
| Số request tăng quá 1 mỗi lượt giao diện | Tắt thành phần vừa thêm |
| BTC chạy từ 4 lượt song song | Bật bản rút khảo sát nhẹ, nếu T4 đã đạt (chỉ có ở gói 3 triệu) |
| Tới 18:00 ngày 28/12 chưa có số ủng hộ | Bỏ khỏi bản nộp |

## C.6. Việc cần đội quyết định

1. Có đồng ý kiến trúc "V2 lõi gọn" không, hay muốn tranh luận thêm chỗ nào.
2. Chọn gói token: 500 nghìn, 1,5 triệu hay 3 triệu. Tôi nghiêng về **1,5 triệu**, vì nó là gói nhỏ nhất có chạy đề ví dụ của kit từ image cuối.
3. Ai gửi câu hỏi cho BTC. Câu 1 và câu 2 ở mục B16 nên gửi trong hôm nay.

Tôi dừng ở đây. Chưa có dòng mã V2 nào được viết.
