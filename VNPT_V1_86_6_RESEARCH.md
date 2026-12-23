# V1 đạt 86,6: giới hạn thật nằm ở đâu

## Phần 1. Đọc trong 3 phút

**Kết luận.** Trong 600 giây, V1 thiếu lượt gọi model hơn là thiếu token. Chưa có bằng chứng đổi V Pro sang model nhỏ sẽ đỡ quota. Cũng chưa có bằng chứng V Pro tốt hơn.

```
Đề → mã khảo sát → [ Pro nghĩ → chạy lệnh ] × ~12 → Pro báo xong → Pro soát → hết
                     mỗi vòng gửi lại lịch sử
```

*Request* là một lần gọi model. *Token* là lượng chữ và ảnh gửi đi, nhận về. Hỏi 10 câu ngắn tốn nhiều request nhưng ít token.

**1. Điểm 86,6.** Ta chỉ có điểm tổng. Nếu 100 đề nặng bằng nhau, 12 lượt hết giờ làm mất 0–12 điểm; 88 lượt "xong" mất ít nhất khoảng 1,4 điểm. Cần xem trước: 12 lượt đó để lại gì. 11 lượt trong số đó là việc thao tác màn hình.

**2. Vì sao chỉ có Pro?** Do hai giá trị mặc định ở [agent.py:45–46][a45]. Flash chỉ được gọi khi đọc ảnh hỏng hai lần liền, việc chưa từng xảy ra. Đó là *fallback* (đổi khi lỗi), không phải *routing* (chọn model theo việc). Swift không có đường gọi. Tôi không tìm thấy phép so chất lượng nào trước khi chọn.

**3. Nút thắt.** Thời gian: chờ đến lượt gửi 41%, Pro trả lời 33%, request treo 13%, công cụ 8%. Đây là lý do chậm, chưa chắc là lý do mất điểm. Có thêm giờ, có lẽ chỉ khoảng 3 trong 11 lượt màn hình kịp xong.

**4. Giao việc.**
- Mã: khảo sát, tính, ghi, đếm, kiểm định dạng.
- Pro: luật, ngoại lệ, viết mã, màn hình.
- Swift, Flash: ứng viên, phải đo trước.
- *Audit* (gọi model lần nữa để tìm lỗi): chỉ là cảnh báo. Với 4 trạng thái sai có đáp án, nó bắt được 2.
- Dừng khi việc bắt buộc đã xong, hoặc chỉ còn 3–4 lượt gọi.

**5. Nếu chỉ đổi một quyết định.** Để mã quản việc kết thúc theo số request còn lại, thay vì nhắc model. Lời nhắc không có tác dụng: 112/112 lần báo xong đều tốn một request riêng. Tôi sẽ đổi ý nếu BTC chạy từng lượt một với nhịp gọi rộng, hoặc điểm từng đề cho thấy lỗi nằm ở các lượt "xong".

**Quota đội.** Cả quá trình làm V1 tốn 24,4 triệu token chắc chắn, cộng 2,4 triệu chưa rõ có bị trừ không. Một batch bằng khoảng 14% hạn mức 150 triệu dùng chung cho ba model. Số dư thật phải hỏi BTC và đồng đội.

**Ba khuyến nghị**
1. Hỏi BTC: vòng 2 chạy mấy lượt song song, nhịp gọi bao nhiêu, có điểm từng phần không. Đối soát quota trong đội. Tốn 0 token.
2. Thiết kế phần kết thúc do mã quản.
3. Thử bớt suy luận trước khi thử đổi model. Suy luận sinh ra rồi gửi lại chiếm khoảng 23–25% token.

**Nên hoãn:** Flash làm trước, Pro sửa sau. Trên cùng đầu vào, Flash tốn gần bằng Pro, nên chỉ cần khoảng 1% số việc phải làm lại là hết lãi.

---

## Phần 2. Bằng chứng

**Mục lục**

- [1. Cách làm và nhãn](#1-cách-làm-và-nhãn)
- [2. Điểm 86,6 giải thích được đến đâu](#2-điểm-866-giải-thích-được-đến-đâu)
- [3. Số liệu V1 sau kiểm toán](#3-số-liệu-v1-sau-kiểm-toán)
- [4. Thời gian đi đâu](#4-thời-gian-đi-đâu)
- [5. Mười hai lượt hết giờ](#5-mười-hai-lượt-hết-giờ)
- [6. Đường gọi model trong mã](#6-đường-gọi-model-trong-mã)
- [7. Token đi đâu](#7-token-đi-đâu)
- [8. Bước soát và lỗi âm thầm](#8-bước-soát-và-lỗi-âm-thầm)
- [9. So sánh các chính sách](#9-so-sánh-các-chính-sách)
- [10. Bảng quyết định theo việc](#10-bảng-quyết-định-theo-việc)
- [11. Hai tình huống mô phỏng](#11-hai-tình-huống-mô-phỏng)
- [12. Quota của cả đội](#12-quota-của-cả-đội)
- [13. Phản biện và kết luận đã đổi](#13-phản-biện-và-kết-luận-đã-đổi)
- [14. Năm thí nghiệm trên giấy](#14-năm-thí-nghiệm-trên-giấy)
- [15. Nguồn](#15-nguồn)
- [16. Giới hạn và kiểm tra cuối](#16-giới-hạn-và-kiểm-tra-cuối)

## 1. Cách làm và nhãn

Mười tác nhân nghiên cứu đã chạy thật: tám vai A–H làm việc riêng, rồi hai vai phản biện I (thiên chất lượng) và J (thiên tiết kiệm) không thấy kết luận của nhau. Tác nhân chính kiểm lại mã, số học và nguồn, rồi viết file này. **Số request gửi tới VNPT trong phiên: 0.**

| Nhãn | Nghĩa |
|---|---|
| **BTC ghi** | Có trong trang thể lệ, README của kit hoặc tài liệu API |
| **đọc từ code** | Đọc ở đúng commit V1 `b2d8aac` |
| **đo từ log** | Tính từ trường số, thời gian, tên công cụ và cờ trạng thái của batch |
| **paper trên hệ khác** | Kết quả công bố, đo trên model và tác vụ khác |
| **tính có điều kiện** | Đúng nếu giả định nêu kèm là đúng, gồm cả mô phỏng số học |
| **chưa biết** | Không có dữ liệu để kết luận |

**Mã nào đã chạy?** Hồ sơ chạy batch ghi commit `b2d8aac`, tag `track2-v1`, cho cả lần chạy đầu và lần chạy tiếp. Thư mục `harness/` hiện tại trùng với commit đó; commit `c793261` chỉ sửa `docs/HANDOFF.md` và `work.log`. Bản trong `runs/stage` là 1.0.0, không phải bản thi. Không có mã băm của phần mã được nạp lúc chạy, nên mức chắc chắn là cao, chưa phải tuyệt đối.

**Một chỗ dễ đọc nhầm.** File cấu hình mà Harbor ghi ra nêu tên model là `v-swift`, vì Harbor lấy tên đầu danh sách. Harness không dùng giá trị đó. Trajectory ghi model do gateway trả về, và cả 1.378 câu trả lời đều là `v-pro` ([trajectory.py:40][t40]).

## 2. Điểm 86,6 giải thích được đến đâu

**BTC ghi** ([thể lệ, bản chụp 22/12](contest/snapshots/2026-12-22/text/S1_sovereign-intelligence-now_2026-12-22.txt), dòng 242–247, 304–314, 484–513; trang công khai hôm nay không khác bản chụp):

- Vòng 1 chấm 100% theo độ chính xác trên 100 nhiệm vụ công khai, và "chỉ dùng để tham khảo, không tính vào kết quả xét giải".
- Vòng 2 chấm trên đề ẩn: 70 điểm độ chính xác, 20 điểm độ ổn định (đúng cả ba lượt), 10 điểm tiết kiệm token cho mỗi nhiệm vụ hoàn thành. Token gồm cả đầu vào và đầu ra.
- Đề ẩn gồm biến thể mới và dạng hoàn toàn mới.
- Mỗi lượt tối đa 10 phút. Hết giờ thì chấm trạng thái tại lúc dừng. Được phối hợp cả ba model.

### Cận toán học

**Tính có điều kiện:** 100 đề trọng số bằng nhau, mỗi đề tối đa 1. Làm tròn điểm portal ±0,05 chỉ làm lệch khoảng ±0,0006 ở cột giữa.

| Nếu 12 lượt hết giờ đạt trung bình | Thì 88 lượt "xong" đạt trung bình | Điểm mất ở nhóm hết giờ | Điểm mất ở nhóm "xong" |
|---:|---:|---:|---:|
| 0 | 0,984 | 12,0 | 1,4 |
| 0,25 | 0,950 | 9,0 | 4,4 |
| 0,5 | 0,916 | 6,0 | 7,4 |
| 0,75 | 0,882 | 3,0 | 10,4 |
| 1 | 0,848 | 0 | 13,4 |

Không kịch bản nào bất khả thi. Điểm từng phần có tồn tại ở ít nhất một nhiệm vụ ví dụ của BTC: [work.log](work.log) ghi một lượt đạt 0,49. Vì vậy hết giờ không đồng nghĩa với 0 điểm.

### Xếp hạng nguyên nhân theo bằng chứng

| Giả thuyết | Chứng cứ thuận | Chứng cứ nghịch hoặc còn thiếu | Kết luận |
|---|---|---|---|
| Lượt màn hình hết giờ | 11/23 lượt có công cụ `gui` hết giờ, so với 1/77 lượt còn lại (Fisher p ≈ 1×10⁻⁷) | Không biết các lượt này được mấy điểm | Rủi ro thấy rõ nhất, tác động 0–12 điểm |
| Lỗi âm thầm ở lượt "xong" | Số học buộc phải có ít nhất 1,4 điểm mất ở đây. Một bài tổng hợp trước đây sai vẫn được báo "confirmed" | Không biết lỗi nào, ở lượt nào | Chắc chắn có nếu giả định trọng số đúng |
| 429 và request treo | Chiếm nhiều thời gian của lượt hết giờ | Không nối được với điểm | Là nguyên nhân chậm, chưa phải nguyên nhân mất điểm |
| Soát quá muộn làm hết giờ | Không có | 0/12 lượt hết giờ từng vào bước soát | **Bác bỏ** |
| Lỗi hạ tầng làm 0 điểm | Không có | 0 ngoại lệ, đủ 100 trajectory | Gần như loại trừ |
| Mất trang tài liệu mà không báo | Mã có khả năng này ([agent.py:177–179][a177]) | 39 lượt đọc trước 940 trang, không lượt nào rỗng; 1 lượt có 10 trang không đọc được và đã đánh dấu | Không phải nguyên nhân chính |

**Cần điều tra trước:** với 12 lượt hết giờ, đếm số việc bắt buộc đã xong và chưa xong ngay từ trạng thái đã lưu. Việc này không tốn token nhưng phải mở dữ liệu từng đề, nên ngoài phạm vi phiên này.

**Dễ đo khác với gây mất điểm.** Token, 429 và giây đều dễ đếm. Không cái nào trong số đó cho biết đáp án sai ở đâu.

## 3. Số liệu V1 sau kiểm toán

Tất cả **đo từ log**, trừ khi ghi khác.

| Chỉ dấu | Lời bàn giao | Kiểm lại |
|---|---|---|
| Lượt chính thức | 88 xong, 12 hết giờ | Đúng |
| Token batch | 19,2 triệu + ~1,9 triệu | 19.131.623 xác nhận + 1.891.626 ước tính cho 100 lượt cuối. Cộng 2 lượt dở bị xóa khi chạy tiếp: 19.169.431 + 1.914.442 |
| Thời gian batch | 4 giờ 6 phút | Khoảng 4 giờ 4–5 phút, không tính lúc tạm dừng |
| Toàn quá trình V1 | ~26,8 triệu | 24.444.308 xác nhận + 2.362.329 ước tính = 26.806.637. **Đã gồm batch** |
| Request | 1.384 / 80 / 50 | Đúng khi tính cả 2 lượt dở. Riêng 100 lượt cuối: 1.505 lần gửi = 1.378 thành công + 78 lần 429 + 49 lỗi (48 quá giờ chờ, 1 mất kết nối) |
| Bước soát | 21 không soát, 13 không kết luận | Đúng: 62 "ok", 4 nghi ngờ, 12 bị cắt, 1 lỗi kết nối, 21 không soát |
| Thử lỗi cố ý | 3 lỗi, bắt 1 | Đúng. Cộng 1 lỗi thật thì là bắt 2/4 |

Phần "ước tính" là token của các request thất bại, do harness tự ước lượng. BTC chưa cho biết chúng có bị trừ quota không. Tổng này là cận dưới: request đang bay lúc tiến trình dừng không được ghi.

### Phân bố theo lượt

| Nhóm | Số lượt | Token trung bình | Số lần gọi thành công | Tỷ trọng token | Hết giờ |
|---|---:|---:|---:|---:|---:|
| Tất cả | 100 | 191.316 | 13,8 | 100% | 12 |
| Xong | 88 | 170.018 | 11,9 | 78,2% | 0 |
| Hết giờ | 12 | 347.507 | 27,2 | 21,8% | 12 |
| Có công cụ màn hình | 23 | 289.309 | 24,0 | 34,8% | 11 |
| Không màn hình, có đọc ảnh | 39 | 200.323 | 12,1 | 40,8% | 1 |
| Không màn hình, không đọc ảnh | 38 | 122.761 | 9,3 | 24,4% | 0 |

- Token mỗi lượt: p50 151.544, p90 391.232, p95 496.140, lớn nhất 620.991. Mười lượt tốn nhất chiếm 26,6%.
- Thời gian mỗi lượt: p50 225 giây, p90 554 giây, p95 570 giây.
- Cặp "Xong / Hết giờ" và ba dòng cuối là hai cách chia khác nhau của cùng 100 lượt. Không cộng chúng với nhau.

## 4. Thời gian đi đâu

**Đo từ log**, mẫu số là 27.024 giây cộng dồn của 100 lượt. Hai lượt chạy song song nên số này lớn hơn thời gian thực của batch.

| Phần | Tất cả | 12 lượt hết giờ |
|---|---:|---:|
| Chờ nhịp trước lần gửi đầu | 33,6% | 38,6% |
| Chờ gửi lại, gồm nghỉ sau 429 | 7,7% | 6,8% |
| Model trả lời thành công | 33,0% | 19,7% |
| Request treo đến khi quá giờ chờ | 13,2% | 19,3% |
| Công cụ trong container | 7,8% | 14,1% |
| Khảo sát và phần không tách được | ~5% | phần còn lại |

**Nhịp gửi là do harness tự đặt.** Client cho tối đa 8 request trong 62 giây, tính chung cho mọi lượt trong tiến trình ([llm.py:43–116][l43], mặc định ở [llm.py:142][l142]). Đây không phải giới hạn chính thức của BTC; giới hạn đó **chưa biết**. Tài liệu API chỉ ghi vượt hạn mức thì trả mã 429.

**429 không tăng theo nhịp của ta.** 78 lần 429 đều rơi vào giây 20–59 của phút đồng hồ, không lần nào trong 20 giây đầu. Phút có 429 thường chỉ mới nhận 5 request của ta, trong khi 36 phút khác nhận đủ 8. Điều này hợp với một tác nhân bên ngoài: đồng đội dùng chung key, giới hạn thay đổi, hoặc tải gateway. Log không phân biệt được ba khả năng. Hỏi đồng đội giờ dùng key là cách kiểm miễn phí.

**Request treo nhiều hơn là câu trả lời dài.** Trong 1.226 câu trả lời thành công của vòng chính, câu chậm nhất mất 42,4 giây. Client chờ tới 70 giây ở lần đầu. Khi gửi lại, phần lớn trả lời sau chưa đến 4 giây (trung vị). Chú thích trong mã đoán "model suy luận lòng vòng"; số liệu nghiêng về phía request bị treo, nhưng log máy chủ mới khẳng định được.

**Đổi sang model nhanh hơn ít giúp.** Theo mô phỏng của vai J, giảm nửa thời gian trả lời gần như không giúp nhóm hết giờ, vì bộ giữ nhịp ăn hết phần nhanh hơn (**tính có điều kiện**).

**Các dấu hiệu khác đã kiểm:**
- *Gửi lại lồng nhau:* không có. Bộ thư viện bị tắt tự gửi lại, chỉ harness gửi lại (**đọc từ code**, [llm.py:182][l182]).
- *Đọc ảnh tranh nhịp với vòng chính:* trong cùng một lượt thì không, vì việc đọc xong trước khi vòng chính đi tiếp. Giữa hai lượt chạy cùng lúc thì có, vì dùng chung bộ giữ nhịp.
- *Trước và sau khi chạy tiếp:* 429 chiếm 53/1.274 lần gửi trước lúc dừng và 25/231 lần sau đó. Hai khoảng này khác giờ trong ngày, nên không quy được cho việc chạy tiếp.
- *CPU, RAM:* không được ghi trong batch, nên **chưa biết**.

### Chạy mấy lượt song song

**Tính có điều kiện:** phát lại thời lượng cũ qua bộ giữ nhịp của V1, giả định model hành xử như cũ. Mô phỏng của tôi chậm hơn thực tế khoảng 9%. I và J tự viết mô phỏng riêng.

| Số lượt song song | 12 lượt hết giờ đạt cùng số bước ở giây | Số lượt vượt 574 giây | Batch |
|---:|---:|---:|---:|
| 1 | 401 (I: 382, J: 396) | 0 | 6,05 giờ |
| 2 | 587 (I: 559, J: 566; thật: 568) | 11 (thật: 12 hết giờ) | 4,42 giờ (thật: 4,07) |
| 3 | 863 | 33 (I: 26) | 4,12 giờ |
| 4 | 1.144 | 43 (I: 37) | 4,08 giờ |
| 2, không có 429 | 433 (I: 451) | – | 3,39 giờ |
| 4, không có 429 | 795 | 24 | 3,08 giờ |

Từ 3 lượt trở lên, batch gần như không ngắn hơn nhưng nhiều lượt vốn xong sẽ hết giờ. README của kit minh họa `-n 4` ([README](runs/kit/README.md), dòng 91). BTC ghi vòng 2 họ truyền key, gateway và tên model ([api.txt](data/extracted/api.txt), dòng 519), không nói gì về số lượt song song hay nhịp. **Đây là rủi ro vòng 2 lớn nhất mà batch này chưa thử.** Nếu nhịp của BTC rộng hơn, V1 vẫn tự ghìm ở 8 request mỗi 62 giây.

## 5. Mười hai lượt hết giờ

**Đo từ log.** 11 lượt dùng màn hình, 1 lượt không.

| Dừng ở đâu | Số lượt | Ghi chú |
|---|---:|---|
| Còn đang đọc | 1 | Lượt không dùng màn hình |
| Giữa vòng làm việc, chưa có file kết quả | 7 | Dữ liệu trong ứng dụng có thể vẫn đúng một phần |
| Đã có file, chưa báo xong | 4 | File đầu tiên xuất hiện ở khoảng giây 502–565 |
| Đang soát | 0 | |

- Không lượt nào từng gọi `finish`.
- Mỗi bước mất khoảng 20 giây ở mọi nhóm. Lượt màn hình không chậm hơn mỗi bước, chúng cần nhiều bước hơn: lượt xong có trung vị 22,5 bước, lượt hết giờ 26 bước.
- V1 nhắc đúng một lần sau giây 420 rằng sắp hết giờ ([agent.py:397–405][a397]). Sau mốc đó, 12 lượt này vẫn gọi khoảng 40 lần màn hình, 17–20 lần bash và 0 lần `finish`.

**Thêm giờ có cứu được không?** *(đổi sau phản biện)* Hai vai phản biện dùng ước lượng sống sót trên 23 lượt màn hình và cùng ra khoảng **3/11 lượt** xong thêm. Tôi tính lại được 2,6–3,3. Ba lượt đã đi 38–39 bước, trong khi lượt xong dài nhất là 34 bước. Mẫu nhỏ, và "xong" chưa chắc là "đúng".

**Giảm request bên trong lượt màn hình có tác dụng rõ hơn.** Bớt 10% số request của các lượt màn hình kéo nhóm hết giờ từ 587 xuống 545 giây; bớt 20% xuống 480 giây (**tính có điều kiện**). Chưa ai có cách đã chứng minh để đạt mức đó. Một nghiên cứu trên hệ khác cho thấy chỉ nhắc model gộp thao tác giảm chưa tới 10% lời gọi [N7].

## 6. Đường gọi model trong mã

Sơ đồ: **đọc từ code**. Số lần gọi, token, độ trễ: **đo từ log**.

```
track2 batch run ... --agent-import-path bengbeng.agent:HarnessAgent   (không truyền tên model)
 └ HarnessAgent.__init__      main_model = v-pro, read_model = v-pro            agent.py:45–46
    ├ khảo sát bằng mã        không gọi model
    ├ đọc trước ảnh           reader → read_model, suy luận tắt                 agent.py:197–199, 316
    │   └ lô hỏng → chia đôi → vẫn hỏng → chia tiếp: v-flash                    agent.py:197
    ├ vòng chính              main_model, suy luận medium                       agent.py:340–341
    │   ├ read_pages / view / gui / bash / edit
    │   └ finish → kiểm bằng mã → auditor: main_model, suy luận low             agent.py:505, 536
    └ mọi lời gọi             giữ nhịp → gửi → 429: nghỉ → lỗi: gửi lại CÙNG model   llm.py:199–285
```

| Vai trò | Model mặc định | Điều kiện đổi | Model quan sát | Gửi / thành công | Token xác nhận | Độ trễ p50 / p95 / lớn nhất | Chất lượng bằng chứng |
|---|---|---|---|---:|---:|---|---|
| Vòng chính | v-pro, medium | Không có | v-pro | 1.333 / 1.226 | 17.807.528 (93,1%) | 3,7 / 17,7 / 42,4 giây | Đo đủ; chưa so với model khác |
| Đọc ảnh | v-pro, tắt suy luận | Chia lô đến lần thứ hai → v-flash ([agent.py:197][a197]) | v-pro | 88 / 74 | 491.643 (2,6%) | 5,9 / 20,9 / 28,0 giây | Đo đủ chi phí; độ đúng chưa đo |
| Đọc ảnh, nhánh Flash | v-flash | Như trên | Chưa từng gọi | 0 / 0 | 0 | chưa đo | Nhánh có trong mã, chưa chạy trong batch |
| Soát | main_model, low ([agent.py:505][a505]) | Không có | v-pro | 84 / 78 | 832.452 (4,4%) | 18,3 / 44,0 / 52,4 giây | 8 ca có đáp án ở đúng mức suy luận |
| v-swift | không có | Chỉ khi bí danh viết sai ([llm.py:196–197][l196]) | Chưa từng gọi | 0 / 0 | 0 | chưa đo | – |

**Ai quyết định?** Hai giá trị mặc định trong hàm khởi tạo. Chúng có thể đổi bằng tham số khởi tạo, nhưng lệnh chạy batch không truyền gì. Các giá trị này đã có từ bản 1.0.0.

**Có so sánh trước khi chọn không?** Không tìm thấy. [ARCHITECTURE.md](docs/ARCHITECTURE.md) dòng 90 ghi "Chưa có số đo". [EXPERIMENT_PLAN.md](docs/EXPERIMENT_PLAN.md) dòng 38 lên kế hoạch so ba model nhưng chưa chạy. Không có ghi chép không có nghĩa là người viết không cân nhắc. Lý do thuận duy nhất bằng văn bản là bảng của BTC ([api.txt](data/extracted/api.txt), mục 3.1): Pro hợp "tác vụ phức tạp, chuỗi thao tác dài", **Swift hợp "phần lớn tác vụ"**, Flash hợp "lập trình, tác vụ đơn giản". Đó là mô tả sản phẩm, không phải số đo.

**Fallback không giảm token.** Nhánh Flash chỉ mở sau khi request đã hỏng hai lần. Trong đường chạy thường nó không được gọi, và khi được gọi thì chi phí hỏng đã trả rồi.

**Điểm yếu trong mã nên biết:**
- Bí danh sai không báo lỗi mà lặng lẽ lấy model đầu danh sách ([llm.py:196–197][l196]).
- Log lời gọi ghi model *yêu cầu* ([llm.py:226][l226]); trajectory ghi model *phục vụ*. V1 không so hai giá trị này.
- Pro được nhận ra bằng chuỗi "pro" trong tên ([llm.py:208–212][l208]).

## 7. Token đi đâu

93,3% token là đầu vào. Mỗi vòng gửi lại đề, khảo sát, công cụ và lịch sử. Bảng dưới do vai E dựng lại từ log bằng hồi quy theo độ dài, nên là **ước lượng**; tổng thì đo được.

| Thành phần đầu vào vòng chính (16,94 triệu) | Tất cả | Lượt không màn hình | Lượt màn hình |
|---|---:|---:|---:|
| Hướng dẫn hệ thống + khai báo công cụ | 11,4% | 9,2% | 15,0% |
| Đề | 6,2% | 5,4% | 7,6% |
| Bản khảo sát | 20,0% | 31,3% | 1,2% |
| Suy luận cũ gửi lại | 22,8% | 18,1% | 30,6% |
| Kết quả công cụ | 17,6% | 23,1% | 8,2% |
| Tham số lệnh cũ | 9,1% | 8,4% | 10,3% |
| Ảnh | 11,1% | 3,2% | 24,3% |
| Chữ khác và phần dư | 1,8% | 1,3% | 2,7% |

**Suy luận là khoản lớn nhất có thể bớt mà không đổi model.** Phần sinh ra khoảng 0,63 triệu token, bằng 72% đầu ra vòng chính. Phần gửi lại khoảng 3,9–4,2 triệu. Cộng lại khoảng 4,5–4,9 triệu, tức 23–25% batch.

### Khoản tránh được

Các dòng có thể trùng nhau, **không cộng dồn**.

| Khoản | Token | Request | Độ chắc | Rủi ro |
|---|---:|---:|---|---|
| Lượt soát bị cắt, không ra kết luận | 221.515 | 11 | Đo được, chắc là lãng phí | Thấp |
| Lần báo xong đầu tiên đứng riêng | 1.444.294 (7,5%) | 88 | Chi phí đo được; thu hồi được bao nhiêu chưa biết | Đóng bài sớm |
| Vòng chính sau khi soát hỏng hoặc không soát | ~560.000 (2,9%) | ~25 | Khá chắc | Mất lượt tự rà |
| Lệnh giống hệt lặp lại | 165.982 | 15 lệnh | Đo được | Thấp |
| Suy luận cũ hơn 4 bước, bỏ hẳn | ~1,6–1,9 triệu | 0 | Phát lại tĩnh | Model quên quyết định đã chốt |
| Giữ 3 bước, 2 ảnh, suy luận cũ ngắn | ~2,6 triệu | 0 | Phát lại tĩnh | Đọc lại nhiều hơn |
| Bớt nửa suy luận | ~2,4 triệu | 0 | Giả định | Cao, chưa đo |

"Phát lại tĩnh" nghĩa là tính trên log cũ với giả định model hành xử y hệt. Thực tế model có thể thêm bước, và mỗi bước thêm tốn khoảng 14.500 token.

**Cache:** tài liệu BTC không nhắc tới. Trường chi tiết cache đều rỗng trong 28 phản hồi đã lưu của đợt thử đầu, và V1 không lưu trường này. Báo cáo không tính bất kỳ khoản giảm nào nhờ cache.

## 8. Bước soát và lỗi âm thầm

### Trên ca có đáp án (**đo từ log**, không gộp cấu hình)

| Cấu hình | Ca đúng: sạch / báo nhầm / bị cắt | Ca sai: bắt được / báo sạch nhầm / bị cắt |
|---|---|---|
| Medium, lời nhắc cũ | 8 / 0 / 1 | 2 / 1 / 1 |
| Medium, lời nhắc V1 | 4 / 0 / 2 | 2 / 3 / 1 |
| **Low, lời nhắc V1 (gần bản thi nhất)** | 3 / 0 / 1 | **2 / 1 / 1** |

Khoảng tin cậy 95% cho "không bắt được 2/4" là 7–93%. Nhiều ca lặp lại giữa các cấu hình. Vì vậy **không có tỷ lệ nào đáng tin để công bố**. Ca thử cũng thiếu phần trích nguồn và ảnh mà bản thi có gửi.

### Trong batch

| Kết quả soát | Số lượt | Sau đó |
|---|---:|---|
| "ok" | 62 | Kết thúc ngay |
| Nghi ngờ | 4 | Cả 4 chạy thêm lệnh; không biết có sửa hay sửa đúng |
| Bị cắt hoặc lỗi | 13 | 9 báo xong lại ngay, 4 chạy thêm lệnh |
| Không soát | 21 | 12 hết giờ, 9 quá mốc 430 giây |

- **"ok" chỉ có nghĩa là không chứng minh được lỗi.** Lời nhắc bảo trả "OK" khi không có gì sai rõ ràng ([prompts.py:92–93][p92]). Không có lựa chọn "không đủ chứng cứ".
- **Soát thiếu đúng chỗ rủi ro.** 16/23 lượt màn hình không được soát. 7 lượt còn lại chỉ gửi một ảnh màn hình hiện tại.
- **Người soát không độc lập về dữ liệu.** Họ dùng cùng model, cùng bản khảo sát, cùng bản chép trang ảnh với người làm. Đọc sai một dấu tích thì cả hai cùng sai.
- **Kiểm bằng mã chưa báo lỗi lần nào** trong các lần `finish` của batch. Điều đó có thể là kết quả sạch, hoặc là phép kiểm quá nông.
- **Phản ví dụ:** không có báo nhầm nào trên ca đúng. Ở một ví dụ của BTC, điểm từ 0,49 lên 1,0 sau khi có người soát, với token tăng khoảng gấp đôi. Đó là một mẫu.

### Các cách sai dù chương trình báo "xong"

| Cách sai | V1 thấy không? | Kiểm hợp lệ, ưu tiên mã |
|---|---|---|
| Ghi lặp | Chỉ chặn khi địa chỉ và dữ liệu trùng hệt ([web.py:348–350][w348]) | Ghi ý định trước khi gửi, đếm theo mã bản ghi |
| Lệnh ghi bị từ chối | In cảnh báo, không chặn kết thúc | Coi là lỗi cho tới khi có lần thành công cùng đích |
| Đúng định dạng, sai luật | Chỉ người soát | Tính lại độc lập từng bản ghi có ngoại lệ |
| Đọc sai dấu trên ảnh | Không | Đánh dấu chỗ mờ, cắt phóng to, đọc lần hai |
| Thiếu bản ghi | Không | So số bản ghi nguồn và đích, so tập khóa |
| Báo cáo lệch hành động thật | Chỉ lời nhắc | Ghép khóa giữa báo cáo và sổ ghi |
| Kết thúc sau giây 520 khi còn lỗi | Bỏ qua ([agent.py:524][a524]) | Ghi trạng thái "kết thúc khi còn lỗi" |

## 9. So sánh các chính sách

"–" là chưa đo. Không có chính sách nào ngoài V1 có điểm.

| Chính sách | Chất lượng, ổn định | Token | Request | Thời gian | Độ phức tạp | Rủi ro và khả năng tổng quát |
|---|---|---|---|---|---|---|
| **0. V1** | 86,6 một lần; ổn định chưa đo | 191 nghìn/đề | ~15 lần gửi/đề | p95 570 giây | Đang có | Yếu khi từ 3 lượt song song |
| **1. Giữ Pro, gửi ít hơn** | – | −12 đến −16% nếu số bước không đổi | 0 | ~0 | Thấp | Quên ràng buộc; hòa vốn khoảng 1,6–2 bước thêm mỗi lượt |
| **2. Mã quản kết thúc** (tôi chọn) | – | −4,5 đến −7,5% | −53 đến −88 mỗi batch | Lượt xong nhanh hơn 10–17 giây | Vừa | Đóng sớm; dùng được với mọi loại đề |
| **3. Model theo vai trò** | – | Đọc ảnh: dưới 0,6%. Vòng chính: chưa biết | Có thể tăng | Đọc ảnh lợi ~1% | Vừa | Hai model, hai kiểu lỗi |
| **4. Chọn theo rủi ro** | – | Phụ thuộc tỷ lệ chuyển cấp, xem mục 12 | Tăng khi chuyển cấp | Tăng khi chuyển cấp | Cao | Tín hiệu rủi ro chưa kiểm với nhãn đúng/sai |
| **5a. Cổng cuối giờ** (vai I) | – | ~0 | 0 | Trong hạn | Thấp | Tối đa 7 lượt public hưởng lợi; vô ích nếu không có điểm từng phần |
| **5b. Suy luận theo tín hiệu** (vai J) | – | −7,7 đến −18,2% nếu số bước không đổi | 0 | 6–9 giây cho nhóm hết giờ | Thấp | Có thể hạ suy luận đúng lúc cần |
| **6. Đối chứng: chỉ soát khi bất thường** | – | Tối đa −4,4%; bỏ 62 lượt "ok" được −3,0% | Tối đa −84 | ~18 giây/lượt | Thấp | Lỗi hiểu sai luật không phát tín hiệu sẽ lọt hoàn toàn |

**Lý do mạnh nhất để giữ Pro.** Đây là cấu hình duy nhất có điểm chính thức. Trên cùng đầu vào, model nhỏ không tốn ít token hơn đáng kể. Prompt lớn nhất là 42,6 nghìn token, nên cửa sổ 128K của Flash chưa giúp gì. BTC cảnh báo lệnh công cụ có thể ra dạng văn bản, nhất là V Flash ([api.txt](data/extracted/api.txt), dòng 372).

**Lý do mạnh nhất chống lại Pro.** Chưa ai đo. Phép so duy nhất tìm thấy gồm 12 lời gọi đơn, tắt suy luận, không ghi chất lượng. Lần dài nhất: Flash 18.775 token trong 13,8 giây, Swift 19.030 trong 21,5 giây, Pro 19.035 trong 30,6 giây. Kết quả đó không nói gì về vòng làm việc nhiều bước.

Mọi chính sách trên chỉ dùng ba model của BTC, không đổi giới hạn thời gian và không né giới hạn nhịp, nên không thấy rủi ro tuân thủ riêng.

**Vì sao tôi chọn chính sách 2.** *(đổi sau phản biện)* V1 dựa vào lời nhắc ở ba chỗ và cả ba đều không có tác dụng: gộp `finish` với lệnh kiểm cuối (0/112), tham số tùy chọn chạy lệnh ngay sau khi sửa file (0/11), nhắc sắp hết giờ (0 lần `finish`). Trong khi đó, công cụ màn hình nhận sẵn một *danh sách* thao tác, và model gộp trung bình khoảng 3 thao tác mỗi lần. Cấu trúc có tác dụng, lời nhắc thì không. Cụ thể, quyết định này gồm:

1. Mỗi lời gọi lệnh phải khai có phải lệnh cuối không. Nếu có, mã kiểm rồi soát ngay, không cần một request báo xong.
2. Mã đo nhịp thật của lượt. Khi chỉ còn 3–4 request **và** còn thiếu file mà đề nêu tên, mã chỉ cho ghi kết quả, không cho khám phá thêm. Không được báo cáo việc chưa làm.

Đây là lựa chọn của tôi từ dữ liệu trên, **không phải kết quả đo được bằng điểm**. Nó sẽ thua nếu điểm mất chủ yếu do hiểu sai luật.

## 10. Bảng quyết định theo việc

Đây là đề xuất để đo, không phải luật đã chứng minh. Mọi tín hiệu đều quan sát được trong nhiệm vụ đang chạy, không dựa vào mã đề. Mức suy luận: Pro có low, medium, xhigh; Flash và Swift bật hoặc tắt.

### 10.1. Giao cho ai, gửi gì

| Việc | Dữ kiện có / thiếu | Mã làm được? | Công cụ hoặc model, mức suy luận | Gửi tối thiểu | Không gửi lại |
|---|---|---|---|---|---|
| Khảo sát | Có: 1–2% thời gian. Thiếu: ô bị cắt có gây sai không | Có, toàn bộ | Mã | Danh sách file, cột, số dòng, vài dòng mẫu, chỗ đã cắt | Bản khảo sát dài sau khi đã dùng |
| Văn bản ngắn | Có: độ dài. Thiếu: độ đúng | Trích thì có, hiểu thì không | Gộp vào vòng chính, Pro medium | Nguyên văn đoạn luật | Bản trích trùng |
| Bảng dễ lệch cột | Thiếu: tỷ lệ lệch | Có nếu file có cấu trúc hoặc tọa độ | Mã; nếu là ảnh thì cắt vùng, Pro tắt suy luận | Vùng bảng kèm hàng tiêu đề | Cả trang |
| Chữ ký, checkbox | Thiếu: tỷ lệ đọc sai | Chỉ định vị | Cắt vùng, đọc hai lần độc lập; Pro, Flash là ứng viên | Vùng quanh dấu | Phần chữ đã chép |
| Ảnh nhiều trang | Có: ~450 token/trang, lô tối đa 45. Thiếu: độ đúng theo cỡ lô | Chia lô, đếm trang | Pro tắt suy luận; Flash là ứng viên về tốc độ | Trang cần dùng, câu hỏi hẹp | Trang đã chép rõ |
| Suy luận ngoại lệ | Thiếu: lỗi nào do suy luận | Áp luật đã rõ thì có | Pro medium | Điều khoản, ngày hiệu lực, dòng liên quan | Toàn bộ quy chế |
| Sinh mã | Có: bash 843 lời gọi. Thiếu: chất lượng Flash, Swift | Chạy và thử thì có | Pro medium; Swift là ứng viên | Khuôn dữ liệu, lỗi gần nhất | Mã cũ đã thay |
| Thao tác màn hình | Có: 11/23 hết giờ. Thiếu: điểm | Một phần, nếu ứng dụng có đường nhập khác hợp lệ | Pro medium, gộp thao tác không cần nhìn giữa chừng | 1–2 ảnh gần nhất, danh sách việc còn lại | Ảnh cũ |
| Ghi dữ liệu | Có: sổ ghi web. Thiếu: ghi qua màn hình | Có | Mã, sau khi có danh sách việc | Khóa bản ghi, giá trị, điều khoản | Nguồn đã dùng |
| Xác minh cuối | Có: 62 "ok". Thiếu: bao nhiêu "ok" đúng | Đếm, khóa, định dạng, đọc lại: có | Mã trước; Pro low khi có rủi ro | Bản ghi có ngoại lệ, trạng thái đọc lại | Ghi chú tự khen của người làm |
| Xử lý lỗi | Có: 78 lần 429, 48 lần quá giờ chờ | Có | Mã, gửi lại cùng model | Nguyên request | – |

### 10.2. Khi nào chuyển, khi nào dừng

| Việc | Kích hoạt | Dấu hiệu thất bại | Chuyển cấp | Dừng, chống lặp |
|---|---|---|---|---|
| Khảo sát | Luôn chạy một lần | File không mở được, bị cắt | Đọc đúng phần bị cắt | Một lần mỗi file |
| Văn bản ngắn | Vừa một lời gọi | Thiếu trường mà đề hỏi | Mở lại file gốc | Không quá một lần đọc lại |
| Bảng dễ lệch cột | Gộp ô, nhiều tiêu đề, bảng trong ảnh | Tổng không khớp, sai kiểu ở một cột | Cắt vùng đọc lại, rồi Pro medium | Hai lần không khớp thì đánh dấu, không đoán |
| Chữ ký, checkbox | Trường quyết định kết quả | Hai lần đọc khác nhau, có dấu "(?)" | Phóng to một lần, model khác một lần | Tối đa 3 lần đọc mỗi vùng |
| Ảnh nhiều trang | Trang không có lớp chữ | Thiếu trang trong câu trả lời, câu bị cắt | Chia đôi lô; trang quyết định đọc riêng | Độ sâu chia tối đa 3 |
| Suy luận ngoại lệ | Có sửa đổi, hủy, ngày biên, luật mâu thuẫn | Không dẫn được điều khoản | Pro medium với đúng bản ghi đó | Một lần tính lại; vẫn mơ hồ thì theo cách an toàn đề cho phép |
| Sinh mã | Trên vài bản ghi hoặc có phép tính | Lệnh lỗi, số bản ghi lệch | Gửi lỗi ngắn; lần hai tăng suy luận | Ba lần cùng lỗi thì đổi cách |
| Thao tác màn hình | Không có đường dữ liệu hợp lệ | Màn hình không đổi, sai cửa sổ | Dùng bàn phím hoặc menu | Hai lần không đổi thì đổi cách; còn 3–4 request thì chốt |
| Ghi dữ liệu | Danh sách việc đã khóa | Bị từ chối, quá giờ chờ khi gửi | Đọc lại trạng thái **trước** khi gửi lại | Không gửi lần hai khi chưa đọc lại |
| Xác minh cuối | Lệnh cuối tự khai xong | Lệch số lượng, "(?)", ghi bị từ chối, không đủ chứng cứ | Tính lại đúng bản ghi bị nêu | Một vòng soát, một vòng sửa |
| Xử lý lỗi | 429, quá giờ chờ, 5xx | Lỗi lặp lại | 429: chờ theo gateway, **không** đổi model để né. Lỗi khác: gửi lại, rồi gọn ngữ cảnh | Tối đa số lần cố định, chừa giờ để ghi |

### 10.3. Rủi ro và bằng chứng còn thiếu

Giá tham chiếu, **đo từ log**: một bước vòng chính khoảng 14.500 token và 20 giây; một lần soát khoảng 10.700 token; đọc một trang khoảng 450 token.

| Việc | Rủi ro nếu dùng model yếu hơn | Giá chuyển cấp | Độ chắc của đề xuất | Phép đo tối thiểu để chốt |
|---|---|---|---|---|
| Khảo sát | Không dùng model | 0 | Cao | Đếm ô bị cắt mà lượt đó cần |
| Văn bản ngắn | Bỏ sót phủ định | 1 bước | Trung bình | So trường trên bài tự tạo |
| Bảng dễ lệch cột | Sai lặng lẽ cả cột | 1 request, 0,5–2 nghìn token | Trung bình | Khớp từng ô có đáp án |
| Chữ ký, checkbox | Sai cả ba lượt giống nhau | 1–2 request | Thấp | Độ đúng từng dấu, ba model |
| Ảnh nhiều trang | Bỏ trang, nhầm trang | 1 request mỗi nửa lô | Thấp | Độ đúng theo cỡ lô |
| Suy luận ngoại lệ | Sai luật nhưng trình bày thuyết phục | 1 bước trở lên | Trung bình | Bài quy chế có đáp án |
| Sinh mã | Thêm vòng sửa lỗi | 1 bước mỗi lần sửa | Trung bình | Số bước và độ đúng, cùng bài |
| Thao tác màn hình | Bấm sai, thêm bước, hết giờ | 1 bước, ~16–20 nghìn token ở cuối lượt | Thấp | Bài màn hình tự tạo, 3 lượt |
| Ghi dữ liệu | Ghi sai không hoàn tác | Đọc lại: 0–1 request | Cao | Bài có lỗi mạng giả lập |
| Xác minh cuối | Báo sạch nhầm | 10,7 nghìn token | Thấp | 20 trạng thái sai, 20 đúng |
| Xử lý lỗi | Đổi hành vi giữa lượt | Token của request hỏng, chưa rõ có bị trừ | Trung bình | Log máy chủ hoặc trả lời của BTC |

Muốn phân biệt đọc đúng 98% với 95%, cần khoảng 590 trường độc lập mỗi model.

## 11. Hai tình huống mô phỏng

**Cả hai là ví dụ tự tạo.** Số token suy từ công thức khớp log V1, không phải đo.

```
V1:      khảo sát → [Pro + lệnh] × n → Pro kiểm cuối → Pro báo xong → Pro soát → hết
Đề xuất: khảo sát → [Pro + lệnh] × n → Pro kiểm cuối, tự khai "lệnh cuối" → mã kiểm → soát → hết
                       │                               └ (−1) bỏ request báo xong
                       ├ (+1..2) vùng ảnh mờ ở trường quyết định: cắt, đọc lại
                       ├ (0)     sau khi ghi: mã đọc lại trạng thái
                       └ (0)     còn 3–4 request và thiếu file: chỉ cho ghi kết quả
```

### Tình huống A. Mã làm được phần lớn

*Đối chiếu 300 khoản chi giữa hai file CSV, xuất các dòng lệch ra JSON.*

| | V1 | Đề xuất |
|---|---|---|
| Vòng chính | 5 request: đọc, viết mã, sửa, kiểm, báo xong | 4 request |
| Soát | 1 | 1 |
| Tổng request | 6 | 5 |
| Đầu vào vòng chính | ~48 nghìn token | ~37 nghìn token |
| Cộng một lần soát | ~59 nghìn | ~47 nghìn |

Mã kiểm được số dòng, tổng tiền và tập khóa. Nếu bỏ cả lượt soát thì còn 4 request, nhưng một luật hiểu sai sẽ lọt vì tổng vẫn khớp.

### Tình huống B. Quy chế có ngoại lệ, ảnh mờ, hành động khó đảo ngược

*Duyệt 12 đơn hoàn tiền. Quy chế có phụ lục sửa đổi, một phiếu quét có dấu tích mờ, bấm duyệt trên web không hoàn tác được.*

| Bước | V1 | Đề xuất | Chênh |
|---|---|---|---:|
| Đọc phiếu quét | 1 lần đọc cả trang | 1 lần đọc cả trang | 0 |
| Dấu tích mờ | Dùng luôn kết quả | Cắt vùng, đọc lại 1–2 lần | +1 đến +2 |
| Lập quyết định | Trong vòng chính | Mã ghi danh sách: đơn, điều khoản, hành động | 0 |
| Bấm duyệt | Mã ghi lần lượt | Như V1, sau khi danh sách đã khóa | 0 |
| Đọc lại trang web | Tùy model | Mã đọc lại từng đơn | 0 |
| Báo xong | 1 request riêng | Không cần | −1 |
| Soát | 1 | 1, chỉ gửi đơn có ngoại lệ và dấu mờ | 0 |

Tổng: ngang bằng hoặc thêm 1 request. **Ở đây đề xuất không rẻ hơn.** Nó mua thêm một lần kiểm đúng chỗ, trước hành động không hoàn tác.

## 12. Quota của cả đội

### Bốn tài nguyên khác nhau

| Tài nguyên | Biết gì |
|---|---|
| Tổng token của key | **BTC ghi** 150 triệu, chung ba model, có thể thay đổi ([README](runs/kit/README.md), dòng 38). Không thấy hệ số theo model, không thấy chu kỳ reset |
| Nhịp request | **Chưa biết** con số chính thức. 8 request/62 giây là tham số của ta |
| Cửa sổ một lời gọi | **BTC ghi** Flash 128K; Swift và Pro 64K. V1 dùng tối đa 42,6K |
| Thời gian mỗi lượt | **BTC ghi** 600 giây. V1 thôi gọi model ở khoảng giây 566–574 |

Quota token chung không chứng minh nhịp request cũng chung. Model nhanh hơn tiết kiệm giây, không tiết kiệm token.

**Về nhận định "tiêu hao quá nhiều tài nguyên chung".** Dữ liệu chỉ ủng hộ một phần. Một batch, kể cả phần ước tính, là 21,0 triệu token, khoảng 14% hạn mức ghi trong kit. Con số đó đáng kể với đội, nhưng nguyên nhân là số vòng và lịch sử gửi lại, không phải vì tên model là Pro. Tôi không lấy 150 trừ 26,8 làm số dư, vì chưa biết đồng đội đã dùng bao nhiêu.

### Mức token tối đa mỗi đề

(Q − R − D) / (100 × N), với Q là số còn lại sau đối soát, R phần giữ cho đội, D cho thí nghiệm, N số batch. Số 100 chỉ đúng cho vòng public.

**Ví dụ minh họa, không phải số dư đã xác minh.** D = 10 triệu, đơn vị nghìn token mỗi đề. V1 cần 191 (210 nếu tính phần ước tính).

| Q giả định | Giữ cho đội | N = 1 | N = 2 | N = 3 |
|---|---|---:|---:|---:|
| 120 triệu | 30% | 740 | 370 | 247 |
| 120 triệu | 50% | 500 | 250 | **167** |
| 120 triệu | 70% | 260 | **130** | **87** |
| 90 triệu | 30% | 530 | 265 | **177** |
| 90 triệu | 50% | 350 | **175** | **117** |
| 90 triệu | 70% | **170** | **85** | **57** |

Ô in đậm là không đủ cho một batch kiểu V1.

### Tiết kiệm 20%, 35%, 50%

| Mục tiêu | Token mỗi đề | Cho 100 đề | Có đường đi không? |
|---|---:|---:|---|
| V1 | 191.316 | 19,13 triệu | Đã đo |
| −20% | 153.053 | 15,31 triệu | Khả dĩ: mã quản kết thúc + dừng sau khi soát hỏng + cắt lịch sử vừa phải, tính ra −22%. Nếu số bước tăng 10% thì chỉ còn khoảng −14% |
| −35% | 124.355 | 12,44 triệu | Giả thuyết: phải thêm bớt nửa suy luận và rút ngắn hướng dẫn, khảo sát |
| −50% | 95.658 | 9,57 triệu | Không có bằng chứng giữ được chất lượng |

Các mức này là mục tiêu, chưa phải kết quả. Cắt hẳn soát chỉ được 4,4%, cắt hẳn đọc ảnh 2,6%, cả hai 6,9%. Không đường nào trong đó tới 20%.

### Chuyển cấp một lần

Chi phí kỳ vọng = c₁ + p × c₂. Trong đó c₁ là bước đầu bằng model nhỏ, p là xác suất phải làm lại, c₂ là toàn bộ phần làm lại, gồm cả prompt lặp. So với gọi Pro trực tiếp tốn c, chuyển cấp chỉ lãi khi **p < (c − c₁) / c₂**.

| c₁ so với c | Hòa vốn nếu c₂ = c | Hòa vốn nếu c₂ = 1,2c |
|---:|---:|---:|
| 0,99 (đo được trên cùng đầu vào) | 1,1% | 0,9% |
| 0,75 | 25% | 21% |
| 0,50 | 50% | 42% |
| 0,25 | 75% | 63% |

Công thức chưa tính lỗi bị bỏ lọt, request tăng và thời gian chờ. Vì vậy hoặc bước nhỏ phải gửi ít dữ liệu hơn hẳn, hoặc đừng chuyển cấp.

**Kẽ hở của lập luận này.** *(đổi sau phản biện)* Tỷ lệ 0,99 đo khi tắt suy luận, ở lời gọi đơn. Trong vòng nhiều bước, một model suy luận ít hơn có thể thật sự rẻ hơn. Vai J tính: nếu bỏ hẳn suy luận, model được phép dùng thêm khoảng 3,5 bước mỗi lượt trước khi hết lãi. Nhưng Pro cũng hạ được mức suy luận, nên đây là lý do thử *mức suy luận* trước.

### Nếu lượt màn hình có thêm giờ

| Thêm mỗi lượt hết giờ | Token thêm | Lượt xong thêm trong 11 |
|---:|---:|---:|
| 5 bước | 1,07 triệu (5,6%) | ~1,9 |
| 8 bước | 1,70 triệu (8,9%) | ~2,9 |
| 12 bước | 2,51 triệu (13,1%) | ~3,4 |

**Tính có điều kiện** bởi vai J. Chạy từng lượt một có thể đáng cho batch public, nhưng tốn thêm khoảng 1,6 giờ mỗi batch theo mô phỏng.

### Khi nào không nên mở batch mới

- Chưa đối soát được Q, hoặc Q − R − D nhỏ hơn 1,3 lần chi phí dự kiến (khoảng 27 triệu ở mức V1).
- Đồng đội đang dùng key trong khung giờ đó.
- Chưa có câu hỏi nào mà batch trả lời được. Điểm public không tính giải.
- Bản mới chưa qua bài có đáp án mà không kém V1.
- Máy thiếu RAM hoặc đĩa. Lúc kiểm tra trong phiên này, RAM trống dưới 1 GB.

Không biết lúc nào reset thì lập kế hoạch như không reset. Chủ quota của đội là người quyết định phân bổ.

## 13. Phản biện và kết luận đã đổi

### Ba bất đồng quan trọng nhất

**1. Nên đổi quyết định nào?** Bản nháp của tôi nghiêng về chạy từng lượt một hoặc ưu tiên nhịp cho lượt dài. I muốn cổng cuối giờ. J muốn bỏ request báo xong.
- *Phân xử:* hai mô phỏng độc lập cho thấy ưu tiên nhịp chỉ bớt 14 giây, nằm trong nhiễu. Chạy từng lượt thì có tác dụng, nhưng chỉ cứu khoảng 3/11 lượt và có thể không do đội quyết định ở vòng 2. Tôi bỏ phương án của mình. Đề xuất của I và J có chung một gốc: lời nhắc không có tác dụng, nên để mã quản.
- *Còn mở:* I cho rằng đóng tự động dễ đóng nhầm bài dở. Chưa có số đo về tỷ lệ khai sớm.

**2. Đổi model có tiết kiệm quota không?** Tôi viết là gần như không. J chỉ ra phép so chỉ có lời gọi đơn, tắt suy luận.
- *Phân xử:* kiểm lại log thử, J đúng. Kết luận được thu hẹp: *cùng đầu vào, cùng hành vi* thì không tiết kiệm. Đòn thật là lượng suy luận, và nó không buộc phải đổi model.
- *Còn mở:* chưa có một lượt nào của Flash, Swift hoặc Pro low trong vòng chính.

**3. Lượt tự rà sau khi soát hỏng có vô ích không?** Bản nháp nói vô ích, vì 16/20 lượt báo xong lại ngay.
- *Phân xử:* cả I và J chỉ ra 4/20 lượt có chạy thêm lệnh. Tôi đếm lại và thấy đúng. Chữ "vô ích" bị rút; giữ bước này cho tới khi đo được.
- *Còn mở:* 4 lượt đó có sửa đúng gì không.

### Kết luận đã thay đổi

| Trước | Sau phản biện |
|---|---|
| Thêm giờ có thể cứu 12 lượt | Khoảng 3/11 lượt màn hình, và "xong" chưa phải "đúng" |
| Ưu tiên nhịp cho lượt dài | Bỏ |
| Đổi model tiết kiệm tối đa 0–5% | Chỉ đúng khi hành vi như nhau; suy luận là đòn 23–25% |
| Hạ giờ chờ lần đầu xuống 45 giây | Hoãn. Câu chậm nhất dài 4.716 token, sát trần. Gateway chậm đi thì 45 giây cắt cả câu hợp lệ. Nên tính giờ chờ theo trần token |
| Thử Flash đọc ảnh vì nhanh | Hạ ưu tiên: lợi tối đa khoảng 1% thời gian |
| Soát muộn gây hết giờ | Bác bỏ |
| Chưa để ý | V1 yếu rõ khi chạy từ 3 lượt song song |

### Mỗi bên thua khi nào

- **I thua** nếu điểm mất nằm chủ yếu ở 88 lượt "xong", hoặc không có điểm từng phần.
- **J thua** nếu đề ẩn có nhiều việc màn hình: bỏ request báo xong không chạm tới lượt chưa bao giờ báo xong.
- **Tôi thua** nếu BTC cho nhịp rộng và chạy từng lượt. Khi đó request hết khan hiếm, và tiền đề của khuyến nghị mất.

**Độ ổn định chưa từng được đo.** Nếu lỗi luôn rơi vào cùng một đề, 86,6 tương ứng khoảng 17,3/20 điểm ổn định; nếu lỗi rải ngẫu nhiên thì khoảng 13,0. **Tính có điều kiện:** coi mỗi đề chỉ đúng hoặc sai. Khoảng cách 4,3 điểm này lớn hơn mọi lợi ích token có thể kỳ vọng. Một batch cũng chỉ có sai số chuẩn khoảng 3,4 điểm, nên không phân biệt được hai bản hơn kém vài điểm.

## 14. Năm thí nghiệm trên giấy

**Chưa cấp ngân sách. Chưa được phép chạy.** Thứ tự theo đánh giá của tôi về thông tin thu được trên chi phí.

**Bộ T:** 8 bài tổng hợp *mới*, gồm 5 bài file hoặc web và 3 bài màn hình. Người viết đáp án không phải người chỉnh lời nhắc. Các ví dụ và bài tổng hợp cũ đã dùng khi làm V1, nên chỉ dùng để kiểm không bị thụt lùi. Một lượt cả bộ dự kiến 1,68 triệu token theo mức V1; trần đặt ở 1,3 lần. Cỡ mẫu này chỉ là **thăm dò**.

Quy ước chung: so cặp trên cùng bài, xen kẽ thứ tự, cùng số lượt song song. Tiêu chí chính là đúng, rồi đúng cả ba lượt; token, request và giây xét sau. Tính mọi request, kể cả hỏng.

| # | Câu hỏi | Thiết kế | Dự kiến / trần | Dừng sớm | Bác bỏ khi | Quay lui |
|---:|---|---|---:|---|---|---|
| 1 | Bước soát có bắt lỗi thật không? | 20 trạng thái sai kiểu tự nhiên + 20 đúng, đúng đầu vào V1, mỗi ca 3 lần. So với chỉ kiểm bằng mã | 1,3 / 1,7 triệu | Sau 10 ca sai mà bắt không quá 2 | Bắt dưới 30% thì bỏ người soát. Trên 80% thì giữ và mở cho lượt màn hình | Giữ V1 |
| 2 | V1 ổn định đến đâu? **(đối chứng V1)** | Bộ T × 3 lượt, V1 nguyên vẹn | 5,0 / 6,5 triệu | Sau lượt đầu nếu bài hỏng | Không áp dụng; đây là mốc cho 3, 4, 5 | – |
| 3 | Mã quản kết thúc có giảm request mà không đóng sớm? | Trước tiên thử offline với gateway giả (0 token). Rồi bộ T × 3 | 5,0 / 6,5 triệu | Một lần đóng khi bài dở mà V1 không mắc | Khai sót trên một nửa, hoặc thêm một bài sai | Tắt cờ |
| 4 | **Pro với ít ngữ cảnh hơn** có giữ được chất lượng? | Chỉ đổi một thứ: bớt suy luận cũ gửi lại. Không kém thì mới thử nhánh hạ mức suy luận | 5,0 / 6,5 triệu mỗi nhánh | Số bước tăng quá 2 mỗi lượt | Token không giảm, hoặc thêm một bài sai luật | Trả lại tham số |
| 5 | **Đổi model ở một vai trò:** vòng chính có cần Pro? | 5 bài không màn hình × 3, Swift bật suy luận, mọi thứ khác giữ nguyên | 2,4 / 3,2 triệu | 2 trong 5 bài đầu sai mà V1 đúng | Đúng ít hơn, hoặc token mỗi bài đúng cao hơn Pro | Về v-pro |

- **Vì sao Swift chứ không phải Flash ở số 5:** BTC mô tả Swift hợp phần lớn tác vụ và cảnh báo Flash hay trả lệnh dạng văn bản; prompt V1 vừa cửa sổ 64K. Đây là lý do chọn ứng viên, chưa phải bằng chứng.
- **Tách tác động:** số 4 đổi ngữ cảnh, số 5 đổi model. Không gộp.
- Cả năm cộng lại khoảng 18,8 triệu token dự kiến, gần bằng một batch. Nếu chỉ được duyệt ít, làm số 1 và 2: 6,3 triệu.

### Làm được ngay từ log, không tốn token

- Phân loại trạng thái cuối của 12 lượt hết giờ, nếu chủ dự án cho phép mở dữ liệu từng đề.
- So giờ có 429 với giờ dùng key của đồng đội.
- Đếm trường hợp lệnh cuối trước `finish` vẫn còn sửa kết quả, để biết trần thật của khoản 7,5%.

### Nên ghi thêm trong tương lai

Thời điểm bắt đầu và hết chờ nhịp; token suy luận và cache do gateway trả; model yêu cầu so với model phục vụ; giới hạn nhịp trong header nếu có; giây ghi kết quả đầu tiên; số việc bắt buộc còn lại lúc dừng; lý do soát không kết luận; mã băm của mã đã nạp.

## 15. Nguồn

**BTC:** trang thể lệ công khai và bản chụp 22/12/2026; [README của kit](runs/kit/README.md); [tài liệu API](data/extracted/api.txt) v1.0 ngày 21/12/2026 (mục 3.1, 3.2, 4.1, 4.2).

**Chỗ BTC chưa nói rõ:** số lượt song song, nhịp request và key ở vòng 2; công thức quy token ra điểm; điểm từng phần; 429 và quá giờ chờ có trừ quota không; cache; dạng Docker image.

**Nghiên cứu ngoài.** Tôi đã mở và đối chiếu số trong từng bài dưới đây. Hầu hết là preprint, đo trên lập trình hoặc màn hình tiếng Anh. Không bài nào có quota token chung, nhịp thấp và hạn 600 giây cùng lúc.

| | Nguồn | Đo gì, kết quả | Ảnh hưởng tới khuyến nghị | Cần kiểm ở VNPT |
|---|---|---|---|---|
| N1 | [Shortening agent skills leaves LLM agent cost unchanged](https://arxiv.org/abs/2607.03048) | Rút ngắn hướng dẫn không làm giảm chi phí. Model nhỏ dùng 46–51 nghìn token/tác vụ, model lớn từ khoảng 42 nghìn, thành công 42,5% so với 64,2% | Chống "model nhỏ thì rẻ" | Token trên mỗi bài đúng |
| N2 | [Reducing Inference Cost of Coding Agents with Timeout Cascades](https://arxiv.org/abs/2611.24324) | Nhỏ trước, lớn sau: giờ GPU −16,4%, thành công 73,4% so với 71,2%, nhưng thời gian 41,6 → 65,5 phút | Ủng hộ cascade về chi phí máy, chống nó khi có hạn giờ | Số request và giây |
| N3 | [Context Has a Price](https://arxiv.org/abs/2611.22238) | Che kết quả cũ tiết kiệm 19–36% khi cache không giảm giá, tốn thêm 38–116% khi cache rẻ bằng một phần mười. Prompt ngắn có thể sinh thêm bước | Phải đo số bước, và hỏi về cache | Thí nghiệm 4 |
| N4 | [The Complexity Trap](https://arxiv.org/abs/2508.21433) | Một model lập trình: để nguyên 53,4% với 1,29 USD; che bớt 54,8% với 0,61; tóm tắt 53,8% với 0,64 | Che đơn giản ngang tóm tắt | Như trên |
| N5 | [Less Context, Better Agents](https://arxiv.org/abs/2606.10209) | Một quy trình nhiều bước: 71,0% với 1,48 triệu token → 79,0% với 0,54 triệu | Bớt ngữ cảnh có khi tăng chất lượng | Như trên |
| N6 | [Governance Decay](https://arxiv.org/abs/2606.22528) | Nén ngữ cảnh làm vi phạm ràng buộc từ 0% lên 30%; ghim khoảng 47 token ràng buộc thì về 0% | Nếu cắt lịch sử thì ghim luật và danh sách việc | Đếm lỗi phạm vi |
| N7 | [When to Look Again](https://arxiv.org/abs/2612.12163) | Lời gọi mỗi bài màn hình 24,01 → 16,49 sau huấn luyện; chỉ nhắc thì 22,55 và thành công 49,31% | Lời nhắc là đòn yếu | Số request màn hình |
| N8 | [OSWorld-Human](https://arxiv.org/abs/2506.16042) (v2) | Với một hệ, lập kế hoạch và tự xét chiếm khoảng 87% thời gian, chụp màn hình dưới 2%. Tác nhân tốt nhất dùng thừa 2,7–4,3 lần số bước | Số bước quyết định thời gian | Bài màn hình tự tạo |
| N9 | [From Confident Closing to Silent Failure](https://arxiv.org/abs/2606.09863) | 45–48% lượt thất bại vẫn tự báo thành công; model làm giám khảo đạt AUROC tối đa 0,65 | "ok" không phải bằng chứng đúng | Thí nghiệm 1 |

**Kết quả trái chiều đáng nhớ:** N2 và N5 ủng hộ hướng tiết kiệm; N1, N3 và N6 cảnh báo ngược lại. Vì thế báo cáo không suy từ paper ra điều gì về Flash, Swift hay Pro.

## 16. Giới hạn và kiểm tra cuối

- **Không có điểm từng đề**, nên không quy được điểm mất cho model, 429, soát hay màn hình.
- **Một lượt mỗi đề**, nên không nói được gì về độ ổn định.
- **Bộ public không phải tập kiểm tra mù.** Đội đã tiếp xúc với nó khi làm V1.
- **Mọi mô phỏng** giả định model hành xử như cũ khi nhịp, ngữ cảnh hay giờ chờ thay đổi.
- **Lệch phạm vi đã xảy ra:** vài lệnh liệt kê thư mục và phần `work.log` được đọc có hiện tên một số đề public. Không dùng chúng trong phân tích. Một vai suy ra công thức cộng điểm của bộ chấm; tôi loại phần đó và không dùng.
- **Không bị chặn công cụ nào.** Phần thiếu là dữ liệu: số dư quota, điểm từng đề, log máy chủ, cấu hình vòng 2.
- **Phạm vi thay đổi:** chỉ tạo file này. Không gọi API VNPT, không chạy harness, Docker hay bộ chấm, không commit, không push.

[a45]: https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/agent.py#L45-L46
[a177]: https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/agent.py#L177-L179
[a197]: https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/agent.py#L197
[a397]: https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/agent.py#L397-L405
[a505]: https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/agent.py#L505
[a524]: https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/agent.py#L524-L526
[l43]: https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/llm.py#L43-L116
[l142]: https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/llm.py#L142
[l182]: https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/llm.py#L182
[l196]: https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/llm.py#L196-L197
[l208]: https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/llm.py#L208-L212
[l226]: https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/llm.py#L226
[p92]: https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/prompts.py#L92-L93
[t40]: https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/trajectory.py#L40
[w348]: https://github.com/Nguyen-XuanTung/VNPT-AI-Hackathon-2026/blob/b2d8aac996552ab015bc770119ef3e15dfa526cd/harness/bengbeng/box/web.py#L348-L350
