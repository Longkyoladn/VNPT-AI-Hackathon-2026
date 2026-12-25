# VNPT AI Hackathon, Track 2: Kế hoạch tổng thể V2

Bản chốt thiết kế, 23/12/2026. Trạng thái: **chờ duyệt. Harness trong repo vẫn là V1.**

Đây là tài liệu nghiên cứu duy nhất còn được cập nhật. Người mới vào chỉ cần đọc mục 1 và 2. Người triển khai đọc thêm mục 9, 10, 12, 14; không cần đọc lại các báo cáo cũ.

**Nhãn bằng chứng.** [Đ] đo từ log V1 · [C] đọc từ mã · [R] tái hiện bằng script · [B] tài liệu BTC · [T] tính ra · [M] mô phỏng · [P] nguồn ngoài · [G] phán đoán. Số dòng mã đúng với commit `b2d8aac`. V1 là mã ở commit đó.

## Mục lục

- [1. Đọc trong 5 phút](#1-đọc-trong-5-phút)
- [2. Trả lời thẳng](#2-trả-lời-thẳng)
- [3. Bảng quyết định kỹ thuật](#3-bảng-quyết-định-kỹ-thuật)
- [4. Ba báo cáo trước mâu thuẫn ở đâu, và phân xử](#4-ba-báo-cáo-trước-mâu-thuẫn-ở-đâu-và-phân-xử)
- [5. Số liệu nền của V1](#5-số-liệu-nền-của-v1)
- [6. Giao diện: chuyện gì đã xảy ra](#6-giao-diện-chuyện-gì-đã-xảy-ra)
- [7. Kiểm toán điểm mù](#7-kiểm-toán-điểm-mù)
- [8. Các cơ hội lớn đã xét](#8-các-cơ-hội-lớn-đã-xét)
- [9. Thiết kế V2](#9-thiết-kế-v2)
  - [9.1 Ý chính](#91-ý-chính)
  - [9.2 Phần lõi](#92-phần-lõi)
  - [9.3 Phần có điều kiện: tắt sẵn](#93-phần-có-điều-kiện-tắt-sẵn)
  - [9.4 Mã cho những chỗ dễ viết sai](#94-mã-cho-những-chỗ-dễ-viết-sai)
  - [9.5 Bẫy khi viết mã](#95-bẫy-khi-viết-mã)
- [10. V2 có thể làm hỏng bài V1 đang làm được như thế nào](#10-v2-có-thể-làm-hỏng-bài-v1-đang-làm-được-như-thế-nào)
- [11. Dự báo: con số nào dùng được](#11-dự-báo-con-số-nào-dùng-được)
- [12. Kế hoạch thực nghiệm](#12-kế-hoạch-thực-nghiệm)
  - [12.1 Cổng 0 token](#121-cổng-0-token)
  - [12.2 Phép thử có token](#122-phép-thử-có-token)
  - [12.3 Bốn mức ngân sách](#123-bốn-mức-ngân-sách)
  - [12.4 Sức phân biệt của các luật trên](#124-sức-phân-biệt-của-các-luật-trên)
  - [12.5 Những phép thử này không trả lời được gì](#125-những-phép-thử-này-không-trả-lời-được-gì)
- [13. Quota là của cả đội](#13-quota-là-của-cả-đội)
- [14. Thứ tự làm, đóng băng, quay lui](#14-thứ-tự-làm-đóng-băng-quay-lui)
- [15. Câu hỏi cho BTC](#15-câu-hỏi-cho-btc)
- [16. Kết quả âm tính: đã xét và loại](#16-kết-quả-âm-tính-đã-xét-và-loại)
- [17. Điều chưa biết và giới hạn](#17-điều-chưa-biết-và-giới-hạn)
- [Phụ lục A. Bảng từng lượt giao diện](#phụ-lục-a-bảng-từng-lượt-giao-diện)
- [Phụ lục B. Nguồn ngoài](#phụ-lục-b-nguồn-ngoài)
- [Phụ lục C. Tài liệu này từ đâu ra](#phụ-lục-c-tài-liệu-này-từ-đâu-ra)

## 1. Đọc trong 5 phút

**V1 được 86,6 điểm.** 88/100 lượt tự xong, 12 lượt hết giờ, 11 trong 12 là đề giao diện.

**Vì sao đề giao diện hết giờ.** Không phải vì model né màn hình: cả 23 lượt đều có thao tác thật. Có hai nguyên nhân khác nhau:

- **Desktop qua HTTP (8/11 hết giờ): hết số lần được hỏi model.** Lượt xong cần 22–28 lần hỏi, lượt hết giờ trung bình chỉ hỏi được 25 lần. Chờ tới lượt gửi và request treo ăn 58% thời gian.
- **Màn hình X11 (3/12 hết giờ): rời công cụ `gui` sang gõ lệnh.** Mỗi vòng "làm rồi nhìn" thành hai bước.

**Điều quan trọng nhất mới tìm ra.** Hai lượt chạy song song chia nhau 8 request mỗi phút. Chạy **từng lượt một** cho mỗi lượt HTTP thêm khoảng 11–22 lần hỏi, trong khi mọi sửa mã ở chế độ hai lượt chỉ cho thêm khoảng 3. Nhưng ở vòng 2, BTC chạy bài chứ không phải đội. Vì vậy phải hỏi BTC ngay, và không được thiết kế V2 dựa vào điều đó.

**V2 là gì.** Vẫn là V1, thêm ba thứ: không tự làm mất lượt hỏi, không nuốt lỗi, nối model với màn hình cho rõ. Không viết lại kiến trúc, không đổi model, không sửa lời nhắc cũ.

**Điều đã tự bác.** Báo cáo trước sai ở nhiều chỗ: dự báo "88 điểm", xác suất "95 điểm", cắt treo 45 giây cho mọi đề, chặn `finish` bằng lỗi của trang web, và lý do "không đủ 48 giờ công". Bản nháp của chính tài liệu này cũng bị một nhóm được giao bác bỏ tìm ra hơn mười lỗi; tất cả đã sửa và thử lại ([mục 10.1](#101-những-lỗi-đã-suýt-đưa-vào-v2)).

**Kiểm thử.** Phần lớn rủi ro do mã gây ra kiểm được bằng **0 token**. Token chủ yếu dành cho hành vi trên màn hình, với V1 làm mốc so. Trần đề nghị là 3 triệu, chi theo bậc.

**Mức sẵn sàng.** Sáu thay đổi đầu của phần lõi đã có mã chạy thử trên bản sao, với gateway giả. Chưa có gì chạy trên Linux hay với model thật.

**Chưa biết.** V2 được bao nhiêu điểm. Không phép thử nào trong tầm ngân sách trả lời được, và tài liệu này không đoán.

**Ba việc cần người quyết**

1. Gửi ba câu hỏi đầu ở [mục 15](#15-câu-hỏi-cho-btc) cho BTC.
2. Duyệt ngân sách thử theo bậc ở [mục 12.3](#123-bốn-mức-ngân-sách), sau khi đối soát số dư.
3. Cho phép dùng Docker (bắt buộc cho R0), và cho script đọc log gốc của V1 để phát lại mà không hiển thị nội dung.

## 2. Trả lời thẳng

**Nếu là đội trưởng, tôi sẽ xây V2 thế nào?**
Giữ nguyên V1 và đi theo thang ba bậc, bậc nào cũng nộp được.

| Bậc | Gồm gì | Vai trò |
|---|---|---|
| **R0** | V1 nguyên mã, đóng gói chạy được trên Linux, kèm khuyến nghị `-n 1` | Lưới an toàn. Xong trước mọi việc khác |
| **R1** | R0 và lõi nhóm 1, nhóm 2 ở [mục 9.2](#92-phần-lõi), qua các cổng 0 token | **Phương án dự phòng.** Không cần token VNPT |
| **R2** | R1, câu nối HTTP và những mục có điều kiện đã qua phép thử với model thật | **Phương án chính** |

**Ba thay đổi giá trị cao nhất?**

1. **Thêm số lần được hỏi model.** Chạy từng lượt một nếu được chọn; một lần 429 không tự hạ nhịp; cắt treo sớm ở lượt giao diện.
2. **Bước kết thúc và ghi web nói thật.** Người soát nêu lỗi dạng nào cũng được đọc ra, lượt có lỗi cơ học cũng được soát, phản hồi của trang web không bị giấu.
3. **Nối model với màn hình.** Nói rõ `gui` chính là dịch vụ mà đề nhắc tới. Chỉ bật khi phép thử với model thật cho thấy có tác dụng.

Điểm 1 và 3 nhắm vào lượt hết giờ. Điểm 2 là bảo hiểm cho bộ kín: ở bộ public nó gần như không kéo điểm lên.

**Tuyệt đối không sửa gì ở V1?**
Lời nhắc hiện có, model và mức suy luận, hằng số giữ lịch sử, thang 0–1000, chốt chống ghi trùng, nhịp 8 request mỗi 62 giây, luật nhận `finish` sau giây 520. Danh sách đủ ở [mục 10.3](#103-những-phần-của-v1-tuyệt-đối-không-sửa).

**Cơ hội lớn nhất chưa được kiểm chứng?**
Số lượt chạy song song. Phát lại cho thấy mỗi lượt HTTP hết giờ có thêm 11–22 lần hỏi khi chạy một mình. Chưa ai chạy thật, và chưa biết BTC có cho chọn không.

**Học được gì với ít token nhất?**

- 0 token: mã mới có làm hỏng đường đi cũ của V1 không.
- 0,39 triệu: câu nối có làm model thôi dò đường không, nhãn thang có bớt lẫn tọa độ không, và soát lại không suy luận có bắt được lỗi không.

**Khi nào dừng và đóng băng?**
22:00 ngày 28/12, hoặc sớm hơn nếu hai thay đổi liên tiếp không qua cổng, hết trần token, hay phép thử kế tiếp không còn đổi được quyết định nào.

**Điều gì khiến quay lại V1?**
V2 có một lượt chết vì lỗi harness mà không tìm ra nguyên nhân, hoặc hết 25/12 mà image Linux chưa chạy: nộp R0. Trên cùng một đề kín, V1 đúng nhiều hơn V2 từ hai lượt trở lên: lùi về R1. Điểm một batch thấp hơn 86,6 **không** phải lý do.

**Còn thiếu gì trước khi lập trình?**

- Quyền dùng Docker. Thiếu nó thì không làm được R0.
- Câu trả lời của BTC về số lượt song song, cấu trúc Docker và quota.
- Số dư quota thật, và đội duyệt trần token. Phần lõi làm được trước khi có mục này.
- Quyền cho script đọc log V1 để phát lại.
- Một người, hoặc một phiên khác, soạn đề kín.

## 3. Bảng quyết định kỹ thuật

"Lõi" là bật sẵn. "Có điều kiện" là tắt sẵn, qua phép thử mới bật. Cột cuối là mục trong tài liệu này có bằng chứng đầy đủ.

| Vấn đề | Quyết định | Bằng chứng chính | Mục |
|---|---|---|---|
| Kiến trúc tổng thể | **Giữ V1**: một vòng lặp, một người soát | "Máy pha" có 75–85% lợi ích đến từ các sửa nhỏ đi kèm | 16 |
| Model | **V Pro ở mọi vai** | Ba model cùng giá token; đổi chỉ rút 1–3% thời gian; chưa có phép đo độ đúng | 8.3 |
| Số lượt song song | **Khuyến nghị `-n 1`**, hỏi BTC, không dựa vào | Phát lại: dư 11–22 bước ở lượt HTTP hết giờ | 8.1 |
| Lỗi 429 | **Lõi.** Một lần không hạ nhịp, hai lần liên tiếp thì hạ | Mô phỏng: thêm 1,1–1,4 bước mỗi lượt, nhiều tiến trình chung key cũng không hại | 9.2 |
| Request treo | **Lõi.** Cắt theo số lần treo: 45, 60, 110 giây; chỉ lượt có `gui` | Câu tốt chậm nhất: HTTP 17,8 giây, X11 34,2; file 42,4 nên không đụng | 9.2 |
| Khảo sát mất vì ký tự ngắt dòng ẩn | **Lõi** | Tái hiện được; mất cả công cụ `gui` | 7.2 |
| Lỗi công cụ bị nuốt | **Lõi** | Đọc mã và tái hiện | 7.2 |
| Câu nối màn hình | **Có điều kiện**, chỉ HTTP, sau phép A | 11/11 lượt HTTP dò dịch vụ bằng bash; 11/12 lượt X11 thì mở bằng `gui` ngay | 6.3 |
| Kết quả ghi web | **Lõi.** In nguyên văn phản hồi, ghi "chưa biết" khi mất câu trả lời, không tự phán | Đoán bằng chữ báo nhầm 6/14 trang thành công | 9.4 |
| Lời người soát | **Lõi.** Đọc theo dấu hiệu nêu lỗi | Nuốt lỗi 19/21 xuống 3/21 trên câu mẫu; báo nhầm giữ 1/22 | 9.4 |
| Lượt có lỗi cơ học không được soát | **Lõi** | Tái hiện được | 7.2 |
| Bash trả ảnh | **Có điều kiện**, chỉ X11 | 45/265 bước chỉ để mở ảnh, nhưng đụng 4/9 lượt đang xong | 9.3 |
| Thang tọa độ | **Giữ 0–1000.** Nhãn nhắc thang là có điều kiện, sau phép A | 7/12 lượt X11 có dấu hiệu lẫn, nhưng chỉ khoảng hai mục tiêu độc lập | 6.3 |
| Hỏi lại người soát bị cắt | **Có điều kiện**, sau phép C | 12/78 lần soát không cho kết quả | 5.4 |
| Nhắc khi đi lạc | **Chạy ngầm**, chỉ ghi log | Luật cũ kêu 14 lần, 10 lần không trúng | 8.2 |
| Tự đọc trọn trang, nén lịch sử, đổi model, bỏ phiếu | **Loại** | Xem từng dòng | 16 |
| Batch public cho V2 | **Mặc định không chạy** | 21–22 triệu token, không phân biệt nổi vài điểm | 14.5 |

## 4. Ba báo cáo trước mâu thuẫn ở đâu, và phân xử

Gọi tắt: **BC1** là [phân tích điểm 86,6](docs/archive/research-v1-v2/VNPT_V1_86_6_RESEARCH.md), **BC2** là [đề xuất V2](docs/archive/research-v1-v2/VNPT_V2_BREAKTHROUGH_RESEARCH.md), **BC3** là bản đào sâu về giao diện, nay đã biên tập thành tài liệu này. Bản mới không mặc nhiên đúng hơn: ở 6 trong 18 dòng dưới đây, chính BC3 phải sửa. Hai dòng cuối là chỗ bản nháp của tài liệu này bị bác.

| # | Mâu thuẫn | Bằng chứng kiểm lại | Phán quyết |
|--:|---|---|---|
| 1 | **Chạy từng lượt một có đáng không?** BC1: cứu khoảng 3/11. BC2: 15,1 xuống 8,5 lượt hết giờ, tốt hơn cả lõi V2. BC3: chỉ nhắc như một câu hỏi cho BTC | Bốn lần phát lại độc lập: dư 11–22 bước cho lượt HTTP hết giờ. 8/11 lượt HTTP chạy cạnh một lượt HTTP khác | **Cả ba đánh giá thấp.** Đây là đòn lớn nhất. Không nêu số lượt cứu được, vì dư bước chưa phải là xong |
| 2 | **429 có do ta gửi dày không?** BC1: không. BC2: tỉ lệ tăng từ 0 lên 17% | Request thứ 1–3 trong phút bị từ chối khoảng 1%, thứ 6 là 14%. Nhưng phút có 429 thường mới nhận 4–5 request của ta | **Mỗi bên đúng một nửa.** Có thêm nguồn khác dùng chung hạn mức |
| 3 | **Cắt treo ở bao nhiêu giây?** BC1: hoãn, sợ cắt nhầm. BC2: 50. BC3: 45 cho vòng chính, mọi đề | Câu tốt chậm nhất: file 42,4 giây, X11 34,2, web 29,6, HTTP 17,8 | **BC3 sai khi áp cho mọi đề.** Chỉ lượt có `gui`: treo lần đầu cắt ở 45 giây, lần hai 60, lần ba 110 |
| 4 | **Đưa lỗi của trang web vào danh sách chặn `finish`?** BC3: có. BC2: ghi sổ, không nói tới chặn | Tái hiện: sổ không bao giờ xóa nên mất luôn người soát, phải `finish` 4 lần | **BC3 sai.** Chỉ in ra |
| 5 | **Người soát bị cắt thì mất gì?** BC3: "mất phần đuôi", nên nới trần lên 12.000 | Cả 11 câu có phần trả lời dài 0 | **BC3 sai.** Mất toàn bộ. Nới trần chưa chắc cứu |
| 6 | **Bỏ vòng tự rà ở giây 430–520?** BC2: bỏ, vì 0/7 lượt làm gì thêm. BC1: giữ tới khi đo được | 0/7 là mẫu nhỏ, và bỏ đi chỉ lợi một request ở lượt đã xong | **Giữ như V1** |
| 7 | **Lời dặn có tác dụng không?** BC1, BC2: gần như không. BC3: chưa thử câu nối | 0/112 lần gộp `finish`; model gộp ảnh 5/192 lần dù được dặn. Nhưng cả 11/11 lượt HTTP dò dịch vụ bằng bash ngay câu đầu, tức chúng *không biết* `gui` là gì | Dặn *cách làm* thì yếu. Báo *một sự thật* thì chưa thử. Phép A trả lời |
| 8 | **Thước đo của phép thử câu nối.** BC3: đếm lượt mở bằng `gui` (V1 2/11) | Hai lượt "mở bằng `gui`" đó cũng gọi dịch vụ bằng bash trong cùng câu | **BC3 đo sai thứ.** Đếm lượt có bash gọi dịch vụ màn hình (V1 11/11) |
| 9 | **Tự đọc trọn trang HTTP.** BC2: kiến trúc đột phá. BC3: để sau hạn nộp | Chỉ 21/98 trang mới cần đọc tiếp. Lợi tối đa 2,7 bước mỗi lượt, tốn khoảng 3,5 bước khi chạy `-n 1` | **Loại hẳn** |
| 10 | **Nhắc sau 4 bước không chạm màn hình.** BC3: đưa vào lõi | Phát lại V1: kêu 14 lần, 10 lần không trúng hai lượt thật sự lạc, có khi đúng lúc model đang xem ảnh. Luật hẹp hơn: 5 lần, trượt 1 | **BC3 sai khi đưa vào lõi.** Chạy ngầm trước |
| 11 | **V2 được bao nhiêu điểm?** BC2, BC3: khoảng 88 | Mọi đầu vào của mô phỏng đều tự đặt | **Bỏ con số.** Xem mục 11 |
| 12 | **Token của V2.** Hai mô phỏng trái dấu: −0,5 và +0,6 tới +1,2 triệu | Khác cấu trúc: một bên có nhịp gửi chung, một bên không | Ghi 18,6–20,3 triệu, chưa biết dấu |
| 13 | **Giữ V Pro vì sao?** BC2: vì tốt hơn. BC1, BC3: vì đổi không lãi | Không có phép đo độ đúng nào ở vòng chính | Theo BC1 và BC3 |
| 14 | **Lượt hết giờ vì né giao diện?** Giả thuyết ban đầu | 23/23 lượt có thao tác thật | **Sai nói chung**, đúng ở 1 lượt |
| 15 | **V1 có lỗi âm thầm không?** BC3: "0 lỗi cơ học" | Đúng cho 100 lượt đã chạy. Nhưng trong mã có hơn 20 lỗi tái hiện hoặc đọc ra được mà bộ public không chạm tới | **"Không thấy" khác với "không có"** |
| 16 | **Vì sao loại nhiều hướng?** BC2, BC3: không đủ 48 giờ công | Viết mã nhanh hơn ước tính nhiều; chứng minh an toàn mới chậm | Kết luận loại vẫn giữ, **lý do phải đổi** (mục 14.1) |
| 17 | **Câu nối có nằm trong lõi an toàn không?** BC3 và bản nháp: có, cho cả HTTP và X11 | 11/12 lượt X11 đã mở bằng `gui`. Câu mới chưa thử với model nào | **Không.** Chỉ HTTP, và chỉ sau phép A |
| 18 | **Phát lại V1 (Z4) có phải cổng chính không?** Bản nháp: có, "quan trọng nhất cho 76 lượt" | Chỉ chạm tới các mục chạy trong container và bước kết thúc; dễ báo lệch giả | **Không.** Phép thử phụ, chạy nền, kèm bảng nhánh đã chạy |

## 5. Số liệu nền của V1

Dùng mục này làm mốc so sánh. Nguồn: metadata của 100 lượt chính thức, commit `b2d8aac` [Đ]. Số tổng hợp công khai: [results/v1-20261223.md](results/v1-20261223.md).

### 5.1 Kết cục

| Nhóm | Lượt | Hết giờ | Token trung bình | Lần hỏi thành công, trung bình |
|---|--:|--:|--:|--:|
| Tất cả | 100 | 12 | 191 nghìn | 13,8 |
| Xong | 88 | 0 | 170 nghìn | 11,9 |
| Hết giờ | 12 | 12 | 348 nghìn | 27,2 |
| Giao diện HTTP | 11 | **8** | 283 nghìn | 25 |
| Giao diện X11 | 12 | 3 | 296 nghìn (xong 222, hết giờ 517) | 23 |
| File và web | 77 | 1 | 162 nghìn | 11 |

- Điểm portal 86,6 là **một** con số tổng. Không có điểm từng đề, và mỗi đề chỉ chạy một lần.
- Nếu 100 đề nặng bằng nhau và X là tổng điểm 12 lượt hết giờ vẫn được, thì 88 lượt đã xong mất đúng **1,4 + X** điểm [T]. Khoảng này rộng từ 1,4 tới 13,4 và log không thu hẹp được.
- 7/12 lượt hết giờ không đổi dòng dữ liệu nào. Ba lượt trong số đó đã có tệp báo cáo.

### 5.2 Thời gian đi đâu

| Phần | Cả 100 lượt | 12 lượt hết giờ | 8 lượt HTTP hết giờ |
|---|--:|--:|--:|
| Chờ tới lượt gửi | 34% | 39% | 203 giây (36%) |
| Request treo | 13% | 19% | 121 giây (22%) |
| Model trả lời | 33% | 20% | 89 giây (16%) |
| Công cụ và thao tác | 8% | 14% | 99 giây (18%) |
| Nghỉ sau lỗi 429 và chờ gửi lại | 8% | 7% | 51 giây (9%) |

Phần còn lại của hai cột đầu là khảo sát và khoảng không tách được.

- **Nhịp gửi do harness tự đặt**: 8 request mỗi 62 giây, dùng chung cho mọi lượt trong tiến trình ([`llm.py:43-116`](harness/bengbeng/llm.py#L43-L116)). Hạn mức thật của gateway chưa biết. Đội từng thấy gateway chặn ở khoảng 9 request mỗi phút ([API_ANALYSIS §7](docs/API_ANALYSIS.md)).
- **Lỗi 429**: 78 lần, không lần nào trong 20 giây đầu của phút đồng hồ. Ba request đầu mỗi phút chỉ bị từ chối khoảng 1%, request thứ sáu là 14%. Nhưng phút có 429 thường mới nhận 4–5 request của ta, trong khi 36 phút khác nhận đủ 8. Vậy có nguồn khác cùng dùng hạn mức, hoặc hạn mức thay đổi; log không phân biệt được.
- **Request treo**: 48 lần. Câu trả lời tốt chậm nhất ở vòng chính mất 42,4 giây, trong khi V1 chờ tới 70 giây ở lần đầu. Gửi lại cùng model thì 40/46 lần được ngay.
- **Độ trễ** xấp xỉ `0,86 + 0,053 × nghìn token vào + 5,62 × nghìn token ra` giây [T].

### 5.3 Token đi đâu

| Thành phần đầu vào vòng chính (16,94 triệu) | Tất cả | Không giao diện | Giao diện |
|---|--:|--:|--:|
| Suy luận cũ gửi lại | 22,8% | 18,1% | 30,6% |
| Bản khảo sát | 20,0% | 31,3% | 1,2% |
| Kết quả công cụ | 17,6% | 23,1% | 8,2% |
| Lời nhắc và khai báo công cụ | 11,4% | 9,2% | 15,0% |
| Ảnh | 11,1% | 3,2% | 24,3% |
| Tham số lệnh cũ | 9,1% | 8,4% | 10,3% |
| Đề | 6,2% | 5,4% | 7,6% |
| Phần dư | 1,8% | 1,3% | 2,7% |

- Batch: 19,13 triệu token xác nhận, cộng 1,89 triệu của request hỏng do harness tự ước lượng. **Chưa biết** BTC có trừ phần sau vào quota không.
- 93,3% token là đầu vào. Vì vậy số bước và độ dài lịch sử quyết định chi phí, còn tên model thì không: ba model trừ chung một quota, một token như nhau [B].

### 5.4 Bước soát

78 lần gọi trả lời được: 62 "OK", 4 nghi ngờ, 12 bị cắt hoặc rỗng. 1 lần treo. 21 lượt không được soát (12 hết giờ, 9 quá mốc giờ). Vậy **22/88 lượt đã xong không có ý kiến của người soát**. Ở 11 lượt bị cắt, lần nào cũng còn ít nhất 176 giây.

## 6. Giao diện: chuyện gì đã xảy ra

Bảng từng lượt ở [Phụ lục A](#phụ-lục-a-bảng-từng-lượt-giao-diện). Mã H là desktop điều khiển qua HTTP, X là màn hình Linux X11, R là lượt khác; tất cả là mã ẩn danh.

### 6.1 V1 có né giao diện không

**Không, nếu nói chung.** Cả 23 lượt đều có thao tác thật; 337/541 bước là thao tác thật [Đ].

| Nghi ngờ | Phán quyết | Số đo |
|---|---|---|
| Né giao diện | Sai nói chung | 1 lượt né rõ (H05: 29/38 bước dò đường mạng), 1 lượt lạc một phần (X09) |
| Bỏ công cụ `gui` để gõ lệnh | Đúng ở X11 | 7/12 lượt bấm bằng `xdotool`. Trung vị 29 bước so với 7 bước ở 5 lượt chỉ dùng `gui` |
| Làm mà không tiến triển | 1 lượt | X04: 20 bước thao tác, 0 dòng dữ liệu đổi |
| Bỏ cuộc hoặc đóng sớm | Không thấy | 11/11 lượt hết giờ vẫn đang làm ở bước cuối |

Khác biệt 29 so với 7 bước là **liên hệ**. Chỉ có 3 cặp cùng nhóm đề để so, và gặp khó rồi mới đổi công cụ cũng cho ra đúng hình ảnh này.

### 6.2 Hai loại đề hỏng theo hai cách

| | HTTP | X11 |
|---|---|---|
| Hết giờ | 8/11 | 3/12 |
| Mở bằng `gui` ngay câu đầu | 2/11 | 11/12 |
| Chỗ nghẽn | Hết số lần được hỏi model | Rời `gui`, mỗi vòng "làm rồi nhìn" tốn gấp đôi |
| Lượt xong khác lượt hết giờ ở đâu | Không thấy khác: 23 so với 25,5 bước, dò 3 so với 4,5 bước | Kênh thao tác |

Ở HTTP, một bước tốn khoảng 17 giây khi không treo, trong đó máy chỉ làm khoảng 4 giây. Lượt hết giờ chỉ hỏi được trung bình 25 lần, còn lượt xong cần 22–28 lần. **Chỗ thừa gần như bằng không**, nên mọi thứ ăn vào số lần hỏi đều đẩy lượt HTTP qua hạn.

### 6.3 Bốn mối nối hỏng giữa model và màn hình

| Mối nối | Mã | Cái giá đo được |
|---|---|---|
| Harness không nói `gui` *chính là* dịch vụ và token mà đề nêu | [`probe.py:160-179`](harness/bengbeng/box/probe.py#L160-L179), [`prompts.py:33-42`](harness/bengbeng/prompts.py#L33-L42) | 36 bước dò ở 11 lượt HTTP trước khi bắt đầu làm |
| Đổi thang tọa độ âm thầm, không báo cú bấm rơi vào đâu | [`gui.py:171`](harness/bengbeng/box/gui.py#L171) | 7/12 lượt X11 có dấu hiệu gửi pixel vào thang 0–1000; 8–15 bước |
| Chụp bằng `bash` thì không trả ảnh | [`agent.py:451-453`](harness/bengbeng/agent.py#L451-L453) | 45 bước chỉ để mở ảnh, 0,66 triệu token |
| Không ai kéo lại khi đi lạc | [`agent.py:447-453`](harness/bengbeng/agent.py#L447-L453) | H05 gọi mạng 29 bước mà không nhận lời nhắc nào |

**Về câu nối cho HTTP.** Hai nền cùng lời dặn chung, cùng danh sách công cụ, mà mở đúng 2/11 so với 11/12. Hai nguyên nhân còn dính nhau: harness thiếu câu giải thích, và lời đề HTTP mời gọi thẳng dịch vụ. Dữ liệu cũ không tách được. Dò đường cũng **không** giải thích được việc hết giờ, vì lượt xong cũng dò gần bằng thế.

**Về lẫn thang tọa độ.** Con số gửi lần đầu gấp đúng 1,28 lần con số gửi lại, bằng 1280/1000. Độ tin cao ở X04, X09, X10, khá ở bốn lượt còn lại [G]. 6/7 ca rơi vào cùng một loại nút, nên thực chất chỉ có khoảng hai mục tiêu độc lập. **Không được suy ra "58% đề X11 sẽ mắc".**

### 6.4 Request treo gắn với ảnh

| Loại request | Treo |
|---|--:|
| Vòng chính, không ảnh | 1/454 (0,2%) |
| Vòng chính, có ảnh | 38/811 (4,7%) |
| Vai đọc ảnh | 9/83 (10,8%) |
| Người soát, đề file và web | 1/72 (1,4%) |

Liên hệ này chắc (p ≈ 6×10⁻⁷) nhưng chưa phải nhân quả: request có ảnh cũng thường nặng hơn. Không được viết "bớt ảnh sẽ bớt treo".

## 7. Kiểm toán điểm mù

Cột "Trong mã" cho biết lỗi có tái hiện được bằng gateway và máy chủ giả không. Cột "Trong V1" cho biết nó đã thật sự xảy ra trong 100 lượt chưa. **Phần lớn lỗi có thật trong mã nhưng chưa nổ lần nào ở bộ public.** Vì vậy sửa chúng là bảo hiểm cho bộ kín, không phải cách kéo điểm public lên.

### 7.1 Mười điểm được yêu cầu kiểm tra

| Điểm nghi ngờ | Trong mã | Trong V1 | Kết luận |
|---|---|---|---|
| Người soát báo lỗi nhưng sai định dạng thì bị ghi là OK ([`agent.py:514`](harness/bengbeng/agent.py#L514)) | **Có.** Nuốt 12/13 mẫu báo lỗi tự đặt: danh sách đánh số, văn xuôi, bảng, "OK, nhưng…" | 0/78. Cả 62 câu sạch đều đúng hai ký tự "OK" | Sửa, T4. Không đổi câu soát nào của V1 |
| Kết quả tool là danh sách nên lỗi không được nhận ra ([`agent.py:382`](harness/bengbeng/agent.py#L382)) | **Có**, với `gui` và `view` | 0. `finish` chưa lần nào đi kèm tool khác | Sửa, T3 |
| Kiểm tra cơ học hỏng mà hiểu là sạch ([`agent.py:521`](harness/bengbeng/agent.py#L521)) | **Có**, khi đề không nêu tên tệp ra. Đề có nêu thì ngược lại: báo thiếu tệp giả và bỏ luôn người soát | 0/112 lần `finish` | Sửa, T3 |
| Đã báo kết thúc mà lệnh sau vẫn chạy ([`agent.py:379-388`](harness/bengbeng/agent.py#L379-L388)) | **Có** | 0 | Sửa, T3 |
| Đổi dữ liệu đúng nhưng báo cáo sai | Không có gì so báo cáo với sổ ghi | Không đo được | Chưa có cách kiểm tổng quát. Vẫn giao cho người soát |
| Có báo cáo mà chưa đổi dữ liệu | **Có.** Người soát không được báo "0 lệnh ghi" | 3 lượt hết giờ (H07, H10, X04) có tệp mà 0 dòng đổi | Sửa cho đề web, T3. Đề giao diện chưa có cách: model có thể thao tác ngoài `gui` |
| Mất thông tin khi đọc bảng, Word, PDF, Excel | **Có**, bảng 7.3 | Ô Excel bị cắt ở 45 ký tự: 17 ô ở 6 lượt. Hàng quá 24 cột: 2 lượt | Có điều kiện, T18: ghi chú vào cuối khảo sát |
| Web trả HTTP 200 nhưng nghiệp vụ thất bại ([`web.py:348-357`](harness/bengbeng/box/web.py#L348-L357)) | **Có.** Harness im lặng, coi là thành công, rồi **chặn cả lần gửi lại** | Chốt trùng kêu 12 lần ở 9 lượt; đúng hay sai không biết | Sửa, T5: in phản hồi. Chốt trùng giữ nguyên |
| Gọi người soát khi thiếu bằng chứng | **Có.** Quá 12 tệp ra thì chỉ thấy tên tệp. Đề giao diện chỉ thấy một ảnh cuối | 5 lượt quá 12 tệp; 7 lượt giao diện | **Chưa sửa.** Đưa thêm bằng chứng là đổi đầu vào người soát ở lượt đang xong, mà lợi chưa đo được |
| Tiếp tục thao tác mà không tiến triển | **Có.** Chỉ bắt lệnh giống hệt từng ký tự | 1 lượt rõ (X04), 1 lượt lạc (H05) | T20: ghi log ngầm, chưa nhắc model |

### 7.2 Lỗi mới tìm ra ở vòng này

Cả ba báo cáo trước đều không nêu. Tôi đã tự tái hiện các dòng đánh dấu ● bằng script riêng; các dòng còn lại do nhóm kiểm toán mã tái hiện hoặc đọc ra.

| | Lỗi | Hậu quả | Trong V1 |
|---|---|---|---|
| ● | `sh_json` tách dòng bằng `splitlines()` ([`agent.py:149`](harness/bengbeng/agent.py#L149)). Ký tự ngắt dòng ẩn U+2028 trong tệp hay trang web bẻ đôi JSON | **Mất toàn bộ khảo sát, mất công cụ `gui`** và lời nhắc web | Không thấy |
| ● | `<select multiple>`: chỉ giữ lựa chọn đầu ([`web.py:78-82`](harness/bengbeng/box/web.py#L78-L82)) | Sửa một ô khác mà **xóa mất lựa chọn đang có**, không báo | Không đo được |
| ● | Bỏ qua `formaction` của nút | Bấm "Từ chối" mà gửi tới địa chỉ mặc định của form | Không đo được |
| ● | Gặp chuyển hướng 307 hoặc 308 thì không gửi tiếp, nhưng sổ vẫn ghi là đã gửi và chặn gửi lại ([`web.py:285-291`](harness/bengbeng/box/web.py#L285-L291)). Flask và FastAPI trả hai mã này khi lệch dấu `/` cuối | **Lệnh ghi không tới nơi mà harness coi là xong** | Không đo được |
| ● | `crawl` lấy bảng nhiều dòng nhất của từng trang ([`web.py:437`](harness/bengbeng/box/web.py#L437)) | Trang cuối ngắn hơn bảng chú thích: mất bản ghi, lẫn dòng rác | 13 lượt web có dùng `crawl` |
| ● | Chuyến khảo sát "chỉ đọc" đi theo cả link "Duyệt" ở cột thứ hai của bảng ([`web.py:541`](harness/bengbeng/box/web.py#L541)) | Ứng dụng ghi bằng GET thì **dữ liệu bị đổi trước khi model chạy** | Không đo được |
| ● | Có lỗi cơ học ở `finish` đầu thì lần sau được nhận mà **không ai soát** ([`agent.py:524`](harness/bengbeng/agent.py#L524), [`:536`](harness/bengbeng/agent.py#L536)) | Lượt rủi ro nhất lại không được soát | 0 |
| | Lỗi và timeout của `gui.py`, `pages.py` bị nuốt | Model tưởng mọi thao tác đã chạy | 1/280 lần `gui` không có ảnh |
| | Một trang PDF treo hoặc ảnh hỏng làm chết cả lô ([`pages.py:49-90`](harness/bengbeng/box/pages.py#L49-L90)) | Khảo sát vẫn ghi "đã đọc", số trang là 0 | Không thấy |
| | Tệp tên `sessions.csv` bị coi là cookie ([`probe.py:159`](harness/bengbeng/box/probe.py#L159)) | Đề X11 mất công cụ `gui` | Không thấy |
| | Gateway trả rỗng 4 lần, hoặc lỗi 400 không phải do độ dài | Lượt chết vì lỗi harness, và kit **không chạy lại** loại lỗi này | 0 |
| | Gateway lỗi sau khi đã soát xong | Lượt đã xong bị chạy lại từ đầu | 0 |

**Phát hiện lớn nhất không nằm trong mã mà ở cách chạy:** 8/11 lượt HTTP chạy cạnh một lượt HTTP khác, nên hai lượt đói request chia nhau 8 request mỗi phút. Xem mục 8.1.

### 7.3 Chỗ khảo sát làm mất thông tin

| Loại tệp | Mất gì | Có báo không |
|---|---|---|
| Excel | Ô dài quá 45 ký tự; cột thứ 25 trở đi; cột ẩn; chữ gạch ngang; công thức hiện thay cho giá trị | Không |
| Word | Chữ đã xóa có theo dõi vẫn dính vào ("50" và "80" thành "5080"); chú thích cuối trang; đầu trang | Không |
| PDF | Khoảng cách cột bị gộp; ranh giới trang | Không |
| Web | Ô gộp dòng làm lệch cột; phân trang bằng con trỏ hoặc bằng đường dẫn chỉ lấy được trang đầu | Không |
| Quá nhiều trang ảnh | Từ trang 261 bị bỏ | Không |

Model vẫn tự mở được tệp gốc. Cái hại là khảo sát nói "đã có gần đủ", nên model có ít lý do để mở lại.

## 8. Các cơ hội lớn đã xét

### 8.1 Cơ hội lớn nhất: mỗi lượt được hỏi bao nhiêu lần

Mọi lượt trong một tiến trình chia nhau 8 request mỗi 62 giây. Batch V1 chạy hai lượt song song và xếp đề theo nhóm, nên 8/11 lượt HTTP chạy cạnh một lượt HTTP khác, đúng lúc cả hai cùng cần hỏi nhiều nhất.

Phát lại 8 lượt HTTP hết giờ, giữ nguyên số request, thời gian model và số lần treo [M]:

| | Đi hết dãy bước cũ ở giây | Còn dư bao nhiêu bước |
|---|--:|--:|
| Hai lượt song song (thật: 557) | 559 | −1 |
| Một lượt, vẫn bị 429 nhiều như V1 | 431 | 11 |
| Một lượt, không bị 429 | 316–342 | 20–22 |
| Một lượt, không 429, cắt treo 45 giây | 268–294 | 26–27 |
| **Ba lượt song song** | 574 | **−10**, và 15–20 lượt đang xong cũng bị hết giờ |

- Bốn lần tính độc lập cho cùng cỡ. Chỗ yếu nhất là chưa biết chạy một mình thì 429 nhiều hay ít. Ba request đầu mỗi phút của V1 chỉ bị từ chối khoảng 1%, nên tôi nghiêng về đầu cao, với điều kiện không ai khác dùng chung key.
- **Dư bước chưa phải là làm xong.** 3/8 lượt đã đi từ 28 bước trở lên mà vẫn chưa xong. Không nêu số lượt sẽ cứu được.
- Giá: batch 100 đề dài thêm khoảng 1–2 giờ. Token mỗi lượt chỉ tăng ở lượt được chạy tiếp.
- **Đội có thể không được chọn.** Ở vòng 2 BTC chạy bài. Vì vậy phải hỏi (câu 1 mục 15), phải ghi khuyến nghị `-n 1` vào tài liệu nộp, và **không được thiết kế V2 dựa vào nó**.

Hai báo cáo đầu đã đo được hướng này nhưng gạt sang bên vì "có thể không do đội quyết định". Đó là đánh giá thấp. Nó là đòn duy nhất cho thêm hơn 10 bước mà không đổi dòng mã nào.

### 8.2 Mười hướng

| Hướng | Phán quyết | Lý do |
|---|---|---|
| Điều phối request theo thời gian còn lại | **Lõi, phần nhỏ.** Không hạ nhịp sau một lần 429, cắt treo theo số lần treo, khuyến nghị `-n 1` | Nhường lượt cho nhau không giúp gì khi hai lượt cùng đói |
| Kiểm chứng trạng thái sau hành động | **Lõi, bản hẹp.** In nguyên văn phản hồi, ghi "chưa biết" khi mất câu trả lời, không tự phán | Tự phán bằng chữ trên trang báo nhầm 6/14 trang thành công |
| Kiểm tra độc lập dựa trên bằng chứng | **Lõi.** Sửa cách đọc lời người soát, không để lượt rủi ro lọt soát | Lỗi nằm rõ trong mã; giá 0 bước ở 88 lượt V1 |
| Theo dõi tiến độ | **Ghi log ngầm.** Không gửi sổ việc cho model | Sổ mười trường làm gấp đôi token ra; luật nhắc được chọn sau khi nhìn số |
| Phục hồi khi sai hướng | Câu nối cho HTTP, sau phép A; nhắc khi lạc chạy ngầm | Luật cũ kêu 14 lần thì 10 lần không trúng lượt lạc; luật mới 1/5 lần |
| GUI grounding, tọa độ | **Thử trước, chọn sau** | 7/12 lượt X11 có dấu hiệu lẫn thang, nhưng chỉ khoảng hai mục tiêu độc lập |
| Giảm vòng quan sát–hành động | X11: bash trả ảnh, có điều kiện. HTTP: thao tác `read`, có điều kiện | Tự đọc trọn trang bị loại: chỉ 21/98 trang mới cần đọc tiếp |
| Bộ nhớ chọn lọc, nén ngữ cảnh | **Không làm trước hạn** | Đụng 76 lượt đang xong; hòa vốn chỉ khi hỏng dưới khoảng 1% mà đội không đo nổi mức đó |
| Phân bổ model theo năng lực đã đo | **Giữ V Pro ở mọi vai** | Chưa có phép đo nào về độ đúng. Ba model cùng giá token, nên đổi model không tự tiết kiệm |
| Hướng tự tìm: **phát lại V1 để kiểm hồi quy** | **Làm, chạy nền** | Giữ model cố định, chỉ đổi mã, 0 token. Phạm vi hẹp hơn tôi tưởng lúc đầu: xem mục 12.1 |

### 8.3 Vì sao giữ V Pro

- Lý do đúng là **đổi không có lãi về token và giờ**, không phải "Pro đã được chứng minh tốt hơn". Đội chưa có lượt nào của Swift hoặc Flash ở vòng chính.
- Phép đo duy nhất về đọc ảnh, 60 trang tự tạo: V Pro 45/45 trong 31 giây, V Flash 44/45 trong 14 giây, V Swift 44/45 trong 22 giây, cùng khoảng 19 nghìn token. Đổi vai đọc ảnh chỉ lợi khoảng 1% thời gian batch.
- Muốn đổi thì model khác phải **đúng hơn**, và phải thử trên bài có đáp án. Phép thử đó khoảng 2,6 triệu token, không nằm trong kế hoạch này.

## 9. Thiết kế V2

### 9.1 Ý chính

**V2 là V1, cộng ba thứ: không tự làm mất lượt hỏi, không nuốt lỗi, và nối model với màn hình cho rõ.** Không đổi vòng lặp, model, lời nhắc cũ hay cách nén lịch sử.

```mermaid
flowchart TD
    subgraph KS["Khảo sát trong container"]
        A1["probe.py: tệp, web, màn hình"] --> A2["Đọc JSON theo từng dòng thật"]
        A2 --> A3["Thẻ khảo sát của V1, giữ nguyên"]
    end
    subgraph VL["Vòng làm việc"]
        B1["V Pro chọn công cụ"] --> B2["bash, edit, view, read_pages, gui"]
        B2 --> B3["Kết quả, kèm mọi lỗi của công cụ"]
        B3 --> B1
        B2 --> B4["Ghi web: gửi, ghi sổ, in phản hồi của trang"]
        B4 --> B3
    end
    subgraph KT["Kết thúc"]
        C1["finish, luôn chạy sau cùng"] --> C2["Kiểm bằng mã"]
        C2 --> C3["Người soát, nêu lỗi dạng nào cũng được đọc ra"]
        C3 -->|"sạch"| C4["Dừng"]
        C3 -->|"nghi ngờ"| B1
    end
    KS --> VL --> KT
    N["Đường gửi: 8 request mỗi 62 giây, một lần 429 không hạ nhịp, lượt giao diện cắt treo sớm"] -.-> VL
    N -.-> KT
```

**Luồng của một lượt.** Chữ MỚI đánh dấu chỗ khác V1.

```mermaid
sequenceDiagram
    participant H as Harness
    participant C as Container
    participant P as V Pro
    H->>C: khảo sát, tối đa 80 giây
    C-->>H: thẻ khảo sát, loại màn hình
    Note over H: MỚI: JSON không vỡ vì ký tự lạ
    loop tới khi finish hoặc giây 574
        H->>P: lịch sử đã rút gọn như V1
        Note over H,P: MỚI: lượt có gui cắt treo ở 45, 60, 110 giây
        P-->>H: lời gọi công cụ
        H->>C: chạy
        C-->>H: kết quả
        Note over H,C: MỚI: lỗi công cụ và phản hồi trang web không bị giấu
    end
    P->>H: finish
    H->>C: kiểm trạng thái cuối
    H->>P: vai người soát, ngữ cảnh mới
    Note over H,P: MỚI: lượt có lỗi cơ học ở lần đầu cũng được soát, nếu còn trước giây 360
```

### 9.2 Phần lõi

Các thay đổi mang mã T1 tới T20. Phần lõi có ba nhóm, làm đúng thứ tự này. Trễ thì dừng ở cuối nhóm nào cũng nộp được. "Lượt đổi" là số lượt V1 đã xong mà request sẽ khác đi, suy từ điều kiện kích hoạt.

**Nhóm 1. Làm trước: có bằng chứng từ V1 hoặc hậu quả nặng**

| # | Thay đổi | Ở đâu | Lượt đổi |
|--:|---|---|--:|
| T1 | **Một lần 429 không hạ nhịp.** Hai lần liên tiếp thì hạ như cũ. Vẫn nghỉ tới đầu phút sau, vẫn tối đa 8 request mỗi 62 giây | [`llm.py:98-111`](harness/bengbeng/llm.py#L98-L111) | 0, chỉ đổi giờ |
| T2 | **Cắt treo theo số lần treo: 45, 60, rồi 110 giây.** Chỉ vòng chính của lượt có `gui`. Tiết kiệm 491 giây ở 11 lượt HTTP, 225 giây ở 12 lượt X11 [T] | [`llm.py:229`](harness/bengbeng/llm.py#L229), [`agent.py:340-341`](harness/bengbeng/agent.py#L340-L341) | 0, chỉ đổi giờ |
| T3 | **Bước kết thúc chặt hơn.** `finish` luôn chạy sau cùng; lượt có lỗi cơ học lần đầu vẫn được soát; kiểm hỏng thì nói là hỏng; đề web báo thêm "0 lệnh ghi" | [`agent.py:379-388`](harness/bengbeng/agent.py#L379-L388), [`:517-546`](harness/bengbeng/agent.py#L517-L546) | 2–3 |
| T4 | **Đọc đúng lời người soát**, theo dấu hiệu nêu lỗi thay vì theo gạch đầu dòng | [`agent.py:514`](harness/bengbeng/agent.py#L514) | 0/66 câu cũ |
| T5 | **Ghi web nói thật.** In phản hồi của trang; mất câu trả lời thì ghi "chưa biết" và chặn gửi lại; đi theo chuyển hướng 307/308 | [`web.py:341-357`](harness/bengbeng/box/web.py#L341-L357) | tới 36 web |

**Nhóm 2. Sửa nhỏ: 0 lần kích hoạt ở V1, bảo hiểm cho bộ kín**

| # | Thay đổi | Ở đâu |
|--:|---|---|
| T6 | **Đọc JSON theo `\n`**, không dùng `splitlines()`. Một dòng mã | [`agent.py:149`](harness/bengbeng/agent.py#L149) |
| T7 | **Không nuốt lỗi công cụ.** Dòng không phải JSON của `gui.py`, `pages.py` được trả về (600 ký tự cuối). Một trang hỏng không giết cả lô | [`agent.py:146-155`](harness/bengbeng/agent.py#L146-L155), [`pages.py:49-90`](harness/bengbeng/box/pages.py#L49-L90) |
| T8 | **Form đúng nghĩa.** `<select multiple>` giữ mọi lựa chọn đang có; `formaction` của nút được dùng | [`web.py:78-82`](harness/bengbeng/box/web.py#L78-L82), [`:360-389`](harness/bengbeng/box/web.py#L360-L389) |
| T9 | **Lỗi gateway cuối lượt.** Soát bị cắt và không có lỗi cơ học thì kết thúc bình thường. Trả rỗng hoặc 400 thì gửi lại nguyên vẹn một lần, rồi mới rút gọn | [`agent.py:339-358`](harness/bengbeng/agent.py#L339-L358) |
| T10 | **Nhận diện màn hình.** Thêm "Màn hình" viết hoa và dạng NFC. Chỉ thử lại khi lần trước *hỏng nhanh* (dưới 3 giây, ví dụ bị từ chối kết nối), tối đa 3 lần. **Lần chậm giữ hạn 30 giây như V1** | [`probe.py:157-179`](harness/bengbeng/box/probe.py#L157-L179) |

**Nhóm 3. Chỉ sau khi phép A đạt**

| # | Thay đổi | Ở đâu | Lượt đổi |
|--:|---|---|--:|
| T11 | **Câu nối cho desktop HTTP**, thêm vào cuối phần giao diện của lời nhắc hệ thống, song song với `GUI_X11` đã có | [`prompts.py:42`](harness/bengbeng/prompts.py#L42), [`agent.py:325`](harness/bengbeng/agent.py#L325) | 3 HTTP |

**Không có câu nối cho X11.** 11/12 lượt X11 đã gọi `gui` ngay bước đầu, nên không có gì để chữa.

### 9.3 Phần có điều kiện: tắt sẵn

| # | Thay đổi | Vì sao chưa bật | Bật khi |
|--:|---|---|---|
| T12 | **Bash trả ảnh ở X11**, chỉ khi lệnh chạm màn hình hoặc sinh tệp ảnh mới | Bớt được 45/265 bước, nhưng đụng 4/9 lượt X11 đang xong bằng `xdotool` | Lượt trọn X11 không thêm bước, không mất ảnh cần dùng |
| T13 | **Nhãn ghi rõ thang 0–1000 và điểm rơi** của cú bấm ở X11 | Chưa biết model quen thang nào | Phép A |
| T14 | **Hỏi lại người soát khi bị cắt**, tắt suy luận. Chỉ khi lần soát đầu bắt đầu trước giây 300 | 12/78 lần soát không cho kết quả là khuyết tật đo được lớn nhất của bước này. Nhưng chưa biết tắt suy luận thì có soát nổi không | Phép C |
| T15 | **Xóa ô cho sạch** ở X11 | Phím tắt khác nhau theo bộ giao diện | Cổng Z6, 0 token |
| T16 | **Thao tác `read`**, cuộn tối đa 4 màn hình một lần gọi | 25/31 lần cuộn chỉ đi nửa màn hình, nhưng model hầu như không gộp ảnh dù được dặn | Phép D, sau hạn nộp cũng được |
| T17 | **`crawl` chọn bảng cùng tiêu đề với trang đầu** | 13 lượt web dùng hàm này | Cổng Z4 không thấy lượt nào đổi kết quả |
| T18 | **Ghi chú khảo sát** về ô bị cắt, cột ẩn, chữ đã xóa; nối vào cuối, tối đa 1.500 ký tự | Thêm chữ vào khoảng 8 lượt đang xong | Cổng Z5: chỉ đúng các lượt đó đổi |
| T19 | **Khảo sát web không đi theo link hành động** trong bảng | Có thể mất trang mà khảo sát đang đọc | Cổng Z5: 0 đề public đổi thẻ |
| T20 | **Nhắc khi lạc**: 4 bước liền không chạm và không nhìn màn hình | Luật được chọn sau khi nhìn số liệu | Chạy **ngầm**: chỉ ghi log lúc đáng lẽ kêu |

### 9.4 Mã cho những chỗ dễ viết sai

Các đoạn dưới đây là mã **đã chạy thử** trên một bản sao tạm của V1, với gateway và máy chủ web giả [R]. Phạm vi thử: T1 tới T6. T7 tới T11 chưa có mã.

- 21 chuỗi kết thúc và 19 tình huống ghi web: không trường hợp nào mất việc đã làm, mất người soát hay ghi trùng so với V1. Năm chuỗi tốn thêm một lượt soát hoặc một bước, đều có chủ ý.
- Test cũ: 40/42 xanh. Một test cần gói Harbor mà máy thử không có, V1 cũng vậy. Một test khẳng định hành vi hạ nhịp mà T1 cố ý đổi, nên phải sửa theo.
- 4/5 kịch bản mẫu gửi đi giống V1 từng byte. Kịch bản thứ năm là đề web chưa ghi gì, khác có chủ ý.
- **Chưa thử trên Linux, chưa thử với model thật.**
- Hai việc cố ý không làm: người soát chưa được xem phản hồi của trang web, và lượt có quá 12 tệp ra vẫn chỉ cho người soát thấy tên tệp. Cả hai đổi đầu vào của lượt đang xong mà lợi chưa đo được.

**Đọc lời người soát (T4).** Chỉ nghi ngờ khi có dấu hiệu nêu lỗi; còn lại coi là sạch như V1. Cần thêm `import unicodedata`.

```python
SIGN = re.compile(r"\b(should|expected|but|however|except|missing|incorrect|instead|mismatch(es)?|omitted|does not|did not|is not|are not"
                  r"|nhưng|tuy nhiên|ngoại trừ|phải là|đúng ra|thiếu|thừa|bỏ sót|bị sai|chưa)\b|(?<!provably )(?<!is )\bwrong\b"
                  r"|^\s*(?:[-*•–—]|\d+[.)])\s|\|", re.I | re.M)
CLEAN = re.compile(r"(ok(ay)?|không (có |thấy |phát hiện )?(lỗi|vấn đề|sai sót)( nào)?|no (provable )?(errors?|problems?|issues?|mistakes?)( found)?|nothing (is )?(provably )?wrong)\W*", re.I)


def reads_clean(out: str) -> bool:
    t = re.sub(r"[*_`#>\"']", "", unicodedata.normalize("NFC", out)).strip()
    return bool(CLEAN.fullmatch(t)) or not SIGN.search(t)
```

| Luật | Báo nhầm câu sạch | Nuốt câu nêu lỗi |
|---|--:|--:|
| V1 | 1/22 | 19/21 |
| Chỉ nhận cụm cố định như "OK" (bản nháp trước) | 15/22 | 0/21 |
| **Theo dấu hiệu nêu lỗi (chọn)** | **1/22** | **3/21** |

Câu mẫu do hai nhóm khác nhau tự đặt, và luật được chỉnh trên chính bộ đó, nên con số thật sẽ kém hơn. Báo nhầm tốn khoảng 52 giây và 25 nghìn token mỗi lần, lại có thể khiến model sửa bài đúng thành sai. Vì vậy không chọn luật chặt nhất.

**Kết thúc (T3).** `AUDIT_AGAIN = 360`; các mốc khác như V1. Trong vòng chính, thêm `calls.sort(key=lambda c: c["name"] == "finish")` trước khi chạy.

```python
rows = await self.sh_json(f"python3 {BOX}/probe.py check {BOX}/task.md", 70)
r = rows[-1] if rows else {"bad": [], "files": [], "show": ["(the harness could not read the final state)"], "writes": []}
want = {x.rstrip(".,;:/") for x in re.findall(r"/app/output/[\w./-]*\w\.\w+", self.instruction)}
missing = [f"MISSING {p} (named in the task)" for p in sorted(want) if rows and p not in r["files"]]
bad = r["bad"] + missing
again, same = self.reviewed >= 2, bad == self.last_bad
self.last_bad = list(bad)
retry = self.audited.startswith("failed:") and self.audited != "failed:cut" and self.audits < 2      # lần soát trước hỏng vì gateway
need = (not self.audited or retry) and not missing and (not (bad or failed) or again) and self.elapsed < (AUDIT_AGAIN if again else AUDIT_UNTIL)
if again and (not (bad or failed) or self.reviewed >= 4) and not need or self.elapsed > 520:
    self.outcome = "finished"
    return "confirmed", None, True
...
if need:
    self.audits += 1
    doubts = await self.audit("\n".join(lines), summary, shot, r.get("sources") or "")
    if self.audited == "ok" and not failed and (not bad or same) or again and self.audited.startswith("failed") and not (bad or failed):
        self.outcome = "finished"
        return "confirmed", None, True
    if doubts:
        lines.append(prompts.DOUBTS.replace("{doubts}", doubts))
```

- Không gọi người soát khi còn thiếu tệp: lượt soát duy nhất sẽ bị tiêu vào bài chưa xong.
- Phép kiểm hỏng thì **vẫn** gọi người soát, như V1.
- Người soát nói sạch và danh sách lỗi cơ học không đổi thì dừng, thay vì bắt `finish` bốn lần.
- Đừng bỏ test cũ `test_finish_is_refused_while_output_is_missing`: nó đã bắt một lỗi trong bản nháp đầu.

**Ghi web (T5).**

```python
_said = [None]


def _log(row):
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def _write(url, data, ctype, shown, again):
    old = [] if again else [w for w in _ledger() if w["url"] == url and w["data"] == shown and (w["status"] is None or w["status"] < 400)]
    if old and old[-1]["status"] is None:
        raise RuntimeError("This exact write was sent before but its answer was lost, so it may have been applied. Read the current state; pass again=True only if it is not there.")
    if old:
        raise RuntimeError("This exact write was already accepted once. Read the current state first; pass again=True only if a second identical write is intended."
                           + (f" Its answer was: {old[-1]['msg'][:200]}" if old[-1]["msg"] else ""))
    try:
        p = _open(urllib.request.Request(url, data=data, method="POST", headers=_headers(url, {"Content-Type": ctype, "Referer": url})))
    except Exception as e:
        if not isinstance(getattr(e, "reason", e), ConnectionRefusedError):       # bị từ chối kết nối thì chắc chắn chưa gửi
            _log({"url": url, "data": shown, "status": None, "msg": f"answer lost: {type(e).__name__}"})
            print("!! WRITE OUTCOME UNKNOWN: no answer came back. Read the current state before sending it again.", file=sys.stderr)
        raise
    msg = p.text if p.json is not None else " ".join(_plain(n) for n in p.root.walk() if re.search(r"loi|error|alert|thong-bao|flash|toast|msg", n.attrs.get("class", "") + n.attrs.get("role", "")))
    msg = _tidy(msg).strip() or _tidy(p.main).strip()
    _log({"url": url, "data": shown, "status": p.status, "msg": msg[:300]})
    if p.status >= 400:
        print(f"!! WRITE REJECTED: HTTP {p.status} {_tidy(p.text)[:400]}")
    else:
        kind = (p.status, re.sub(r"\d+", "#", msg[:300]))
        if kind != _said[-1]:                                                    # vòng lặp nhiều lệnh: chỉ in khi câu trả lời đổi dạng
            _said.append(kind)
            print(f"[write answered HTTP {p.status}: {msg[:300]}]".replace("\n", " / "), file=sys.stderr)
    return p
```

- Trong `_Redirect.redirect_request`: gặp 307/308 cùng máy chủ thì gửi lại đúng lệnh POST tới địa chỉ mới. Flask và FastAPI trả hai mã này khi thiếu hoặc thừa dấu `/` cuối; V1 ghi nhận đó là "đã gửi" dù chưa có gì được lưu.
- In ra **stderr**, không phải stdout, để `script.py > report.json` không bị hỏng tệp.
- Giữ nguyên trường CSRF trong bản so trùng. Bỏ nó đi sẽ chặn nhầm duyệt hai cấp và hai dòng giống hệt nhau mà đề yêu cầu.
- JSON báo `ok: false` thì **vẫn chặn gửi lại** như V1: máy chủ có thể đã lưu một phần.
- Không đoán thành công hay thất bại từ chữ trên trang, và không đưa gì vào `bad`.
- [`probe.py:239-244`](harness/bengbeng/box/probe.py#L239-L244) phải in được dòng có `status` rỗng là "chưa biết kết quả".

**Cắt treo (T2).** Trong `chat()`, thêm tham số `hang_cuts`, đếm riêng số lần treo:

```python
wait = hang_cuts[min(hangs, len(hang_cuts) - 1)] if hang_cuts else timeout_cap if attempt > 1 else min(first_timeout, timeout_cap)
...
hangs += slow          # chỉ tăng khi APITimeoutError, không tăng khi 429
```

Vòng chính truyền `hang_cuts=(45, 60, 110) if self.gui else None`. V1 đếm cả lần bị 429, nên treo ngay sau một 429 phải chờ đủ 110 giây.

**Câu nối (T11).** Rẽ theo loại màn hình dò được, không theo nội dung đề, giống cách V1 làm với `GUI_X11`:

```text
- The desktop service described in the task is already connected to the gui tool: its address and token are configured
  and a screenshot was received. Use gui for the screen; calling the service from bash gains nothing unless gui itself fails.
```

### 9.5 Bẫy khi viết mã

1. Bash trả kèm ảnh thì kết quả thành danh sách, và [`agent.py:382`](harness/bengbeng/agent.py#L382) không còn thấy lệnh hỏng. Gộp phần chữ lại rồi mới dò cờ hỏng.
2. `KEEP_IMAGES = 3` đếm **tin nhắn** có ảnh. Không đính hai ảnh giống hệt nhau.
3. Con trỏ nháy làm băm ảnh lúc nào cũng đổi. Bỏ qua vùng đổi nhỏ chỉ sau cú *bấm*; sau khi *gõ* thì chữ "l" cũng nhỏ như con trỏ.
4. Đừng đọc lại ô bằng Ctrl+A rồi Ctrl+C: có ứng dụng mà phím đó không chọn hết.
5. Container không có PIL. Vẽ và cắt ảnh bằng ImageMagick như `pages.py`. Không chạy lệnh `convert` trên Windows: đó là công cụ đổi định dạng ổ đĩa.
6. Nếu chạy `-n 1`, thời gian chờ lượt gửi chỉ còn khoảng 0,8 giây mỗi bước. Việc thêm trong container **không còn miễn phí**: thêm 3 giây mỗi bước là mất 4–5 bước mỗi lượt HTTP.
7. BTC chỉ truyền key, địa chỉ gateway và tên model. Mọi giá trị mặc định trong mã phải là cấu hình cuối cùng.
8. `harness/requirements.lock` ghim `pywin32` không có điều kiện nền, nên cài trên Linux sẽ hỏng. Thêm `; sys_platform == "win32"`.
9. Số dòng trong tài liệu này đúng với commit `b2d8aac`. Khi mã đã đổi, xem bản gốc bằng `git show b2d8aac:harness/bengbeng/agent.py`.

## 10. V2 có thể làm hỏng bài V1 đang làm được như thế nào

Hai nhóm được giao đánh vào thiết kế: một nhóm bảo vệ phương án giữ nguyên V1, một nhóm cố bác bỏ bản V2 cuối cùng. **Cả hai đều tìm ra chỗ thiết kế của tôi sẽ làm hỏng bài đang chạy tốt.** Tôi đã tái hiện lại từng chỗ rồi sửa.

### 10.1 Những lỗi đã suýt đưa vào V2

Nhóm bảo vệ V1 tìm ra ba lỗi:

| Thiết kế trước viết | Nó hỏng thế nào | Nay |
|---|---|---|
| Đưa thông báo lỗi của trang web vào danh sách `bad` để chặn `finish` | Sổ ghi chỉ thêm, không xóa. Model gửi lại đúng rồi thì `bad` vẫn còn: người soát được gọi **0** lần và phải `finish` 4 lần [R]. Trường `msg` còn chứa cả thông báo *thành công*: luật từ khóa phân loại sai 3/4 phản hồi thành công giả | In nguyên văn phản hồi cho model. **Không phân loại, không chặn** |
| Cắt request ở 45 giây cho mọi đề, mọi lần gửi | Câu trả lời tốt chậm nhất là 42,4 giây, và **cả ba câu trên 36 giây đều ở đề file**. Gateway chậm thêm 25% là cắt nhầm lượt đang xong. Nếu áp cả cho lần gửi lại, một câu cần 50 giây sẽ bị cắt bốn lần rồi làm lỗi cả lượt [C] | Chỉ lượt có `gui`, theo số lần treo: 45, 60, rồi 110 giây. HTTP chậm nhất 17,8 giây, X11 34,2 giây. File và web giữ 70 giây |
| Thử lại nhận diện màn hình 3 lần | Mỗi lần có hạn 30 giây, cả bước khảo sát có hạn 80 giây ([`agent.py:310`](harness/bengbeng/agent.py#L310)). Dịch vụ treo thì mất **toàn bộ** khảo sát và cả công cụ `gui` | Chỉ thử lại khi lần trước hỏng nhanh |

Nhóm bác bỏ tìm thêm các lỗi sau trong bản đã sửa [R]:

| Bản nháp viết | Nó hỏng thế nào | Nay |
|---|---|---|
| Nhận diện màn hình: mỗi lần tối đa 3 giây | Dịch vụ mất 5 giây mỗi ảnh: V1 vẫn có `gui`, bản nháp mất hẳn | Lần chậm giữ hạn 30 giây như V1 |
| Ghi web: bỏ trường CSRF khi so trùng | Chặn nhầm cấp duyệt thứ hai và dòng thứ hai giống hệt mà đề yêu cầu | Giữ CSRF như V1 |
| Ghi web: JSON `ok: false` thì cho gửi lại | Máy chủ đã lưu 2/3 bản ghi, gửi lại thành ghi trùng | Vẫn chặn như V1, chỉ in phản hồi |
| Ghi web: in kết quả ra stdout, lấy 300 ký tự đầu của trang | Làm hỏng tệp của `script.py > report.json`; trang có thanh điều hướng thì 300 ký tự đầu không chứa thông báo lỗi | In ra stderr; bỏ thanh điều hướng trước khi cắt |
| Bỏ mọi lệnh đứng sau `finish` | Phần việc còn lại không được ghi | Chuyển `finish` xuống cuối |
| Kiểm tra cơ học hỏng thì không gọi người soát | V1 vẫn gọi | Vẫn gọi, và nói rõ là kiểm hỏng |
| Lượt soát duy nhất dùng ngay ở `finish` thứ hai | Bị tiêu vào bài còn thiếu tệp; hoặc bắt đầu ở giây 425 rồi đẩy lượt tới giây 568 | Không soát khi thiếu tệp; lần thứ hai chỉ soát trước giây 360 |
| Chỉ "OK" trơn mới là sạch | Báo nhầm 15/22 câu sạch mẫu | Luật theo dấu hiệu nêu lỗi: 1/22 |
| Câu nối cho cả X11, kèm kích thước pixel | 11/12 lượt X11 đã dùng `gui` ngay bước đầu; con số pixel dễ làm lẫn thang thêm | Chỉ HTTP, không nêu kích thước |

### 10.2 Rủi ro theo từng thay đổi

"Lượt bị đổi" là số lượt V1 đã tự xong mà sẽ thấy hành vi khác, trên 38 file, 38 web, 9 X11, 3 HTTP.

| Thay đổi | Lượt bị đổi | Cách nó có thể làm hỏng | Chốt chặn |
|---|--:|---|---|
| Câu nối cho desktop HTTP | 3 HTTP | Câu mới có thể làm model đổi cách làm ở ba lượt đang xong | Chỉ bật khi phép A đạt; X11 không có câu nào |
| Nhãn thang, dòng báo điểm rơi ở X11 | 9 | Thêm chữ dễ làm lẫn thang hơn là bớt | Không nêu số pixel; chỉ bật khi phép A đạt |
| Bash trả ảnh | 11 | Con trỏ nháy làm ảnh nào cũng "mới"; ảnh thừa đẩy ảnh bằng chứng ra khỏi lịch sử; che mất cờ lệnh hỏng ở [`agent.py:382`](harness/bengbeng/agent.py#L382) | Công tắc riêng; qua phép thử nhỏ mới bật |
| Nhắc sau 4 bước không chạm màn hình | 3 | Ba lượt này xong ở giây 515–551. Trễ một bước là hết giờ | Tắt sẵn |
| Hỏi lại người soát khi bị cắt | 11 | Bắt đầu quá muộn thì đẩy lượt qua hạn | Chỉ khi lần soát đầu bắt đầu trước giây 300 (8/11 lượt) |
| Nhận diện màn hình rộng hơn | 0 | V1 không có đề nào thử được luật rộng. "Màn hình Dell 24 inch" hay `display_name` có thể bị nhận nhầm | Chỉ thêm dạng viết hoa và NFC; đề có URL và phiên thì luôn khảo sát web |
| Một lần 429 không hạ nhịp | mọi lượt, chỉ về thời điểm | Nếu BTC chạy nhiều tiến trình chung key thì đây là cái phanh | Lần 429 thứ hai liên tiếp vẫn hạ |
| In phản hồi của trang web | tới 36 lượt web có ghi | Thêm chữ vào kết quả công cụ | Cắt ngắn, chỉ thêm ở cuối |
| Đọc đúng lời người soát | 0/66 câu cũ | Câu sạch nhưng có chữ "should", "but" sẽ thành nghi ngờ: khoảng 52 giây, 25 nghìn token | Chấp nhận được; 62/62 câu sạch của V1 chỉ là "OK" |
| Lượt có lỗi cơ học, hoặc lần soát trước hỏng vì gateway, cũng được soát | 0–1 | Thêm một lượt soát, 9/10 lần dưới 43 giây, ở lượt vốn đã chậm | Chỉ trước giây 360; hỏng hai lần thì thôi |

### 10.3 Những phần của V1 tuyệt đối không sửa

| Phần | Vì sao |
|---|---|
| Lời nhắc hiện có, từng chữ | 88 lượt xong, 0 lượt hỏng cơ học thấy được. Đội không đủ lượt chạy để chứng minh câu chữ mới an toàn. Chỉ được **nối thêm** ở phần giao diện, sau phép A |
| V Pro, suy luận mức vừa, nhiệt độ 0,6, trần 5.000 rồi 11.000 | 9/1.226 câu bị cắt, và cả 9 lần đều hồi phục ở bước sau |
| Các hằng số giữ lịch sử và nén | Đụng 76 lượt file và web đang xong |
| Thang 0–1000 của `gui` | 0/312 tọa độ vượt thang |
| Không tự gửi lại lệnh ghi web, chốt chống gửi trùng | Ghi hai lần khó đảo ngược hơn thiếu một lần |
| Nhận `finish` ngay sau giây 520 | 2 lượt xong nhờ luật này (X03, X06) |
| Không thêm mục mới vào danh sách chặn `finish` | Mỗi mục không xóa được sẽ làm mất người soát |
| 8 request mỗi 62 giây; tên các lớp lỗi báo cho Harbor | 100/100 lượt không lỗi hạ tầng |
| Thứ tự bấm, gõ, chờ trong `gui.py` | Mọi lượt giao diện xong đều đi qua đây |

### 10.4 Lập luận mạnh nhất để giữ nguyên V1

> V1 cộng chạy từng lượt một không đổi dòng mã nào, nên không có rủi ro hồi quy do mã. Trong phát lại, nó cho các lượt HTTP hết giờ thêm 11–22 bước, nhiều hơn mọi sửa đổi của V2 ở chế độ hai lượt song song (khoảng 3 bước).

Lập luận này đúng, và đã đổi kế hoạch của tôi: **V2 phải được so với V1 ở `-n 1`, không phải với 86,6.** Nó thua ở ba chỗ:

- **Đội không quyết định số lượt song song ở vòng 2.** Nếu BTC chạy ba lượt cùng lúc, phát lại cho thấy V1 mất thêm 15–20 lượt đang xong [M].
- **Dư bước chưa chắc là xong.** 3/8 lượt HTTP hết giờ đã đi từ 28 bước trở lên, bằng hoặc hơn lượt xong dài nhất.
- **Các lỗi ở mục 7 vẫn còn đó.** Chúng chưa nổ ở bộ public, nhưng bộ kín có dạng đề hoàn toàn mới.

### 10.5 Điều kiện để một thay đổi được vào V2

1. Có bằng chứng tái hiện được, hoặc đã thấy ở ít nhất 3 lượt V1.
2. Có công tắc riêng. Giá trị mặc định trong mã là giá trị dùng để nộp.
3. Tắt công tắc, hoặc bật mà điều kiện không xảy ra, thì request giống V1 từng byte.
4. Có test đỏ ở V1 và xanh ở V2, chạy trên Linux.
5. Một người hoặc một phiên khác đã cố phá nó. Các lỗi ở mục 10.1 chỉ lộ ra nhờ bước này.
6. Không thêm gì vào danh sách chặn `finish`.
7. Vào nhánh chính trước 22:00 ngày 28/12.

## 11. Dự báo: con số nào dùng được

Báo cáo trước đưa ra năm dự báo. Kiểm lại script gốc thì phần lớn là phán đoán được cho chạy qua mô phỏng, nên trông chắc hơn thực tế.

### 11.1 Kiểm toán từng con số

| Con số | Nó từ đâu ra | Phán quyết |
|---|---|---|
| 86,6 điểm; 12 hết giờ; 19,13 triệu token | Đo | **Dùng** |
| "88 điểm (85–91)" | Mô phỏng mà mọi đầu vào đều tự đặt: lượt cứu đúng 40–80%, hỏng thêm dưới 1,5%, nhiễu 2 điểm. Đổi giả định thì tâm chạy từ 85,3 tới 89,9 | **Bỏ** |
| "95 điểm: 0–3%" | Hoàn toàn do độ rộng nhiễu tự đặt | **Bỏ xác suất.** Giữ phép cộng: 95 cần thêm 8,4 điểm. Cứu cả 7 lượt và đúng cả 7 thì tối đa 93,6, nếu không sửa thêm lỗi nào ở lượt đã xong |
| "4–11 lượt hết giờ, 8 phần 10 khả năng" | Không có công thức. Phân phối trong chính script cho khoảng đó 95%, không phải 80% | **Bỏ** |
| "Khoảng 8 lượt hết giờ" | Mô phỏng ba giả định: 10,2 / 8,6 / 5,5 trên 12 lượt cũ, tùy lượt hết giờ còn thiếu nhiều, vừa hay ít bước. Chỉ có 3 lượt HTTP xong để ước | **Giữ dạng "nếu"**, không lấy trung bình. Chưa đếm lượt đang xong bị lật |
| "Sai số 3,4 điểm mỗi batch" | √(100 × 0,866 × 0,134). Giả định đề khó như nhau và độc lập. Chưa ai chạy lặp lại | **Chưa đo.** Đề khó không đều thì nhỏ hơn; gateway xấu cả buổi thì lớn hơn |
| "2,3 lượt hết giờ" dao động | Cùng loại giả định | **Chưa đo** |
| "19,5–20 triệu token" | Hai mô phỏng trái dấu: một cho giảm 0,5, một cho tăng 0,6–1,2 | **Ghi 18,6–20,3, chưa biết dấu** |
| "Hỏng thêm 1% lượt mất 1,1 điểm" | Công thức điểm vòng 2, với đề vốn đúng chắc | **Dùng**, kèm điều kiện đó |
| "0,866³ = 0,65" | Coi mọi đề có cùng xác suất đúng | **Chỉ là đầu thấp** của khoảng 0,65–0,87 |

### 11.2 Thay bằng phép tính "nếu… thì…"

Mỗi đề ở vòng 2 đáng `0,7p + 0,2p³` điểm, với p là xác suất đúng mỗi lượt; chưa kể 10% token. Gọi `c` là số đề vốn hết giờ nay đúng chắc, `h` là số đề vốn đúng chắc bị V2 làm hỏng.

| Lợi ròng vòng 2, khi lỗi mới rải đều theo lượt | h = 0 | h = 1 | h = 2 | h = 3 | h = 5 | Hòa vốn |
|---|--:|--:|--:|--:|--:|--:|
| c = 1 | 0,9 | −0,4 | −1,7 | −2,9 | −5,4 | h = 0,7 |
| c = 3 | 2,7 | 1,4 | 0,1 | −1,1 | −3,6 | h = 2,1 |
| c = 5 | 4,5 | 3,2 | 1,9 | 0,7 | −1,8 | h = 3,5 |
| c = 7 | 6,3 | 5,0 | 3,7 | 2,5 | 0,0 | h = 5,0 |

- **Lỗi rải rác đắt hơn lỗi tập trung.** Hỏng trọn một đề mất 0,9 điểm. Cùng lượng lỗi đó rải ra nhiều đề mất 1,3, vì mỗi đề đều rớt khỏi "đúng cả ba lần".
- **Lượt cứu được thường không đúng chắc.** Nếu chỉ đúng một nửa số lần thì mỗi đề đáng 0,375 thay vì 0,9, và một đề hỏng xóa sạch hơn ba đề cứu.
- Bảng này là lý do V2 phải ưu tiên *không làm hỏng* hơn là *cứu thêm*.

### 11.3 Số lượt chạy nói được gì

| Số cặp V1–V2 độc lập | 12 | 24 | 40 | 60 | 80 |
|---|--:|--:|--:|--:|--:|
| Chênh lệch nhỏ nhất thấy được (điểm phần trăm) | 42 | 22 | 14 | 9 | 7 |

| Số lượt sạch liên tiếp | 3 | 6 | 12 | 24 | 60 |
|---|--:|--:|--:|--:|--:|
| Chỉ loại được tỉ lệ hỏng trên | 54% | 32% | 18% | 9% | 4% |

Tính với độ tin 90%, lực 80%, và không cặp nào V2 kém hơn. Chạy ba lượt trên cùng một đề **không** phải ba mẫu độc lập.

**Hệ quả.** Mọi phép thử dưới 3 triệu token chỉ bắt được gói hỏng nặng hoặc hiệu ứng rất lớn. Không phép thử nào trong tầm ngân sách chứng minh được V2 hơn V1 vài điểm. Vì vậy an toàn phải đến từ **thiết kế** (công tắc, cổng so từng byte, phạm vi hẹp), không thể trông vào phép thử.

## 12. Kế hoạch thực nghiệm

**Chưa phép thử nào được chạy. Mọi mục tốn token cần đội duyệt trước.**

Nguyên tắc: câu hỏi nào trả lời được bằng 0 token thì không trả tiền. Token dành cho thứ chỉ model thật mới trả lời được, chủ yếu là **hành vi trên màn hình**: 81–95% token ở các mức từ 1 triệu trở lên là cho giao diện.

### 12.1 Cổng 0 token

| Cổng | Giả thuyết | Cách làm | Đạt khi | Không đạt thì |
|---|---|---|---|---|
| **Z1. Đóng gói** | Image Linux sạch chạy được harness | Sửa lock, dựng image, chạy test bên trong | Test xanh; một lượt với gateway giả đi trọn từ đầu tới cuối | Dừng mọi việc khác |
| **Z2. Tái hiện** | Mỗi lỗi được sửa có một test: đỏ ở V1, xanh ở V2 | Gateway giả, máy chủ web giả, **chạy trên Linux** | Đủ; test cũ vẫn xanh, trừ test hạ nhịp | Không gộp thay đổi đó |
| **Z3. So từng byte** | Tắt công tắc, hoặc điều kiện không xảy ra, thì request giống V1 | Băm thân request, bỏ đồng hồ và mã lời gọi | Giống 100% trên kịch bản file, web, ảnh quét, HTTP, X11 | Không gộp |
| **Z4. Phát lại V1** | Mã V2 trong container không đổi kết quả trên đường V1 đã đi | Xem bên dưới | Trạng thái cuối giống nhau ở mọi lượt ổn định | Tìm thay đổi gây lệch, tắt nó |
| **Z5. Băm thẻ khảo sát** | V2 không đổi khảo sát của đề đang chạy tốt | Chạy `probe.py` V1 và V2 trong container của 100 đề public, chỉ in "giống / khác, dài thêm bao nhiêu" | 0 đề đổi ở phần lõi | Tắt mục gây khác |
| **Z6. Ô nhập trên X thật** | Xóa ô không để sót chữ cũ | Container X11, bốn loại ô: một dòng, nhiều dòng, bảng tính, trình duyệt | 20/20 lần mỗi loại | Giữ cách xóa của V1 |
| **Z7. Luật ngầm** | Luật nhắc khi lạc không kêu nhầm | Ghi log lúc đáng lẽ kêu, không nói với model | Đọc lại sau các lượt trọn | Bỏ luật |

**Z4: phát lại V1 qua gateway giả.** `trajectory.json` của V1 lưu đủ tên công cụ, tham số và câu trả lời của mọi vai ([`trajectory.py:29-48`](harness/bengbeng/trajectory.py#L29-L48)). Gateway giả trả lại đúng các câu đó, còn công cụ chạy thật trong container.

- **Nó kiểm được** mã chạy trong container (T5, T7, T8, T17) và bước kết thúc, trên đúng những đề V1 đã đi qua.
- **Nó không kiểm được** đường gửi (gateway giả không treo, không 429), câu nối, và mọi nhánh V1 chưa từng chạm tới. Vì vậy phải in kèm bảng "nhánh mới nào thật sự đã chạy"; nhánh 0 lần thì ghi là *chưa kiểm*, không ghi là đạt.
- **Bốn cái bẫy.** (1) Phát lại V1 bằng mã V1 hai lần trước, chỉ giữ lượt ổn định. (2) So *nội dung* đã chuẩn hóa, không so băm byte: tệp Excel cùng nội dung tạo cách nhau 2 giây đã khác băm [R]. (3) Vai đọc ảnh chạy song song và log lưu theo thứ tự xong, nên phải khớp theo nhãn trang; phát theo thứ tự gán sai 10/20 trang [R]. (4) Dịch đồng hồ theo dấu giờ cũ.
- **Giá:** phần chạy công cụ của 76 lượt file và web tối đa 2,2 giờ mỗi vòng. Máy phát lại chưa tồn tại.
- **Không chặn R1.** Chạy nền; phát hiện lệch thì tắt công tắc tương ứng.
- Script chỉ in băm và số đếm, dùng bản sao thư mục chạy, không bao giờ dùng để nộp. **Cần chủ dự án cho phép đọc log gốc bằng script.**

### 12.2 Phép thử có token

Cảnh thử là trang HTML tự viết, chụp ở 1280×720 và 1280×800; khung từng nút lấy từ trình duyệt nên đáp án sinh tự động. Không lấy bố cục hay lời văn từ đề của BTC. Mọi lượt trọn chạy `-n 1`.

| Phép | Giả thuyết | Đầu vào và mốc so | Đạt | Dừng | Token gốc | Quay lui |
|---|---|---|---|---|--:|---|
| **A. Câu đầu tiên**: chọn công cụ, bấm tọa độ | Câu nối làm model thôi dò dịch vụ bằng bash. Nhãn thang làm hết lẫn tọa độ | V1 và V2 trên **cùng ảnh, cùng đề**. HTTP: 8 cảnh × 2. X11: 16 cảnh × 2 | V2 hơn ít nhất 5 cảnh và không thua cảnh nào, hoặc hơn ít nhất 7 và thua 1 | V1 dò dưới 6/8 cảnh HTTP: cảnh chưa tái hiện được lỗi thật (11/11), không kết luận | 222K | **Mặc định là V1.** Không đạt thì để tắt T11 hoặc T13 |
| **C. Người soát khi bị cắt** | Tắt suy luận vẫn bắt được lỗi | 8 trạng thái có một lỗi tự nhiên, 4 trạng thái sạch. Mốc so là *không có người soát*, tức bắt 0/8 | Bắt ≥5/8, báo nhầm ≤1/4 | Bắt ≤2/8 | 120K | Tắt T14 |
| **E. Lượt trọn, đề phát triển** | Cả gói chạy được với model thật | 1 đề HTTP tự viết, có bộ chấm từng thao tác | Không ghi nhầm, không lỗi harness, không vòng lặp lạ | Một lỗi harness: dừng, tái hiện bằng gateway giả, sửa rồi mới chạy lại | 282K | Tắt thay đổi bật gần nhất |
| **F. Lượt trọn, đề kín** | Gói không chỉ chạy được trên đề đã nhìn thấy | 1 đề HTTP **do người không viết mã giao diện soạn**, khóa trước khi sửa mã. 3 lượt V2; **chỉ khi V2 đúng ≤1/3 mới chạy 3 lượt V1** trên chính đề đó | V2 đúng ≥2/3 và không ghi nhầm lần nào | V2 ghi nhầm vào bản ghi không liên quan | 282K mỗi lượt | V1 hơn V2 từ 2 lượt trở lên: nộp R1 |

**Vì sao X11 không có lượt trọn mặc định.** Khi T12, T13, T15 còn tắt, V2 ở X11 gần như là V1, nên chạy lượt trọn không đổi quyết định nào. Mục nào được bật thì thêm 1–2 lượt trọn X11, mỗi lượt khoảng 340 nghìn.

**Chấm từng thao tác, không chỉ chấm cuối bài.** Đề E và F là ứng dụng của đội, nên máy chủ tự ghi mọi sự kiện. Mỗi lượt khoảng 25 bước cho hàng chục phép đo có đáp án, thay vì một chữ "đúng" hay "sai":

| Kỹ năng | Đo bằng gì |
|---|---|
| Chọn công cụ | Số bước gọi dịch vụ bằng bash trước thao tác đầu tiên |
| Bấm tọa độ | Tỉ lệ cú bấm rơi vào một phần tử bấm được |
| Điền form | Giá trị từng ô lúc bấm lưu so với đáp án |
| Điều hướng | Số trang mở thừa so với đường ngắn nhất |
| Đọc bảng | Tỉ lệ dòng của bảng dài đã hiện trên màn hình trước khi ghi |
| Kiểm tra thay đổi | Sau mỗi lần lưu, có nhìn lại trạng thái mới không |

Mỗi đề phải có ít nhất một form, một bảng dài hơn hai màn hình và một bước xác nhận. **Đề kín chỉ dùng một lần:** đọc nhật ký để sửa rồi chạy lại thì nó thành đề phát triển.

**Để sau, chỉ chạy khi mục liên quan được cân nhắc:** B (nhận ra cú bấm trượt, 221 nghìn, chỉ khi A chọn nhãn) và D (đọc tiếp trang dài bằng `read`, 83 nghìn).

### 12.3 Bốn mức ngân sách

Đơn giá lượt trọn là trung bình **mọi** lượt V1: HTTP 282 nghìn, X11 296 nghìn. Tất cả nhân **1,15** cho 429, request treo và gửi lại; ở V1 phần này là 9,9% toàn batch và 15,5% ở HTTP. Khi chạy `-n 1`, một lượt HTTP có thể dài thêm 11 bước và tốn tới khoảng 550 nghìn. Trần mỗi lượt đặt ở 650 nghìn.

| Mức | Chạy gì | Chi | Dự phòng | Học được | Không học được |
|---|---|--:|--:|---|---|
| **0,5 triệu** | A, C | 394K | 106K | Câu nối và nhãn có đổi *câu đầu* không; soát lại không suy luận có đáng không | Gói có chạy trọn được không |
| **1 triệu** | A, C, E | 718K | 282K | Thêm: một lượt trọn, có số đo từng kỹ năng | Độ ổn định; đề chưa từng thấy |
| **2 triệu** | A, C, E, F hai lượt V2 | 1,37M | 634K, đủ một tới hai lượt V1 đối chứng hoặc một lượt X11 | Thêm: đề kín | Ổn định ba lượt |
| **3 triệu** | A, C, E, F ba lượt V2, và ba lượt V1 *nếu cần* | 1,69M nếu V2 đạt; 2,66M nếu phải chạy V1 | 1,31M hoặc 338K | Thêm: một đề kín qua ba lượt, có mốc so. V2 đạt thì phần dư dùng cho X11 | Số lượt hết giờ, điểm vòng kín, mức hỏng nhẹ |

Cột "Chi" dùng đơn giá trung bình. Nếu lượt nào cũng dài tới mức 550–650 nghìn thì 3 triệu chỉ đủ A, C và **bốn** lượt trọn thay vì bảy; khi đó bỏ lượt V1 đối chứng trước.

**Đề nghị: duyệt trần 3 triệu, chi theo từng bậc, dừng ở bậc nào không đạt.** Hai phép đầu trả lời ba câu hỏi thiết kế với 0,39 triệu. Từ đó trở đi, mỗi lượt trọn thêm một lần đo ổn định của đúng một đề.

### 12.4 Sức phân biệt của các luật trên

| Luật | Khi V2 thật sự tốt | Khi V2 không hơn gì |
|---|---|---|
| A, phần HTTP | V1 dò 95%, V2 dò 10%: đạt 94%. V2 dò 40%: đạt 47% | Đạt nhầm dưới 1% |
| A, phần X11 | V1 lẫn 50%, V2 lẫn 5%: đạt khoảng 63% trở lên. V1 lẫn 30%: khoảng 30% | Đạt nhầm khoảng 1–2% |
| C | Bắt 85% số lỗi: đạt 98%. Bắt 50%: 36% | Bắt 30%: đạt nhầm 6% |
| F | Mỗi lượt đúng 87%: bị nghi oan 5% | Mỗi lượt đúng 50%: vẫn lọt 50% |

Luật cũ ở phần X11 của A có ba nhánh. Nếu ba nhánh giống hệt nhau và cùng sai 20%, nó vẫn đổi khỏi V1 do may rủi ở 32% số lần. Luật mới sửa chỗ đó, và giá phải trả là dễ bỏ sót hiệu ứng vừa.

### 12.5 Những phép thử này không trả lời được gì

- **"V2 ít hết giờ hơn V1 không?"** Cần khoảng 40 cặp lượt, hơn 22 triệu token.
- **"V2 được bao nhiêu điểm?"** Không phép nào dưới một batch trả lời được, và một batch cũng chỉ thấy chênh lệch lớn.
- **"Có làm hỏng 1–5% số bài không?"** Không. Chỉ Z3, Z4, Z5 chặn được loại hỏng này, và chỉ phần do mã gây ra, trên nhánh đã thật sự chạy.

## 13. Quota là của cả đội

Đã dùng khoảng 26,8 triệu trong 150 triệu token: 24,4 triệu xác nhận và 2,4 triệu ước tính cho request hỏng [Đ]. Còn khoảng **123 triệu nếu** đồng đội chưa dùng thêm và quota không làm mới. Số dư thật phải xem trên portal.

**Điều chưa biết làm đổi cả kế hoạch:** vòng kín có trừ vào key của đội không. Nếu có, với cỡ 100 đề × 3 lượt thì riêng nó đã cần khoảng 63 triệu [T, theo mức V1].

Đây là ba phương án để đội chọn. Tôi không quyết thay đội.

| Ngăn (triệu token) | A: vòng kín trừ quota đội | B: BTC trả vòng kín | C: chưa có câu trả lời |
|---|--:|--:|--:|
| 1. Nghiên cứu, thử request đơn | 1 | 3 | 1 |
| 2. Thử V2 chạy trọn | 2 | 10 | 2 |
| 3. Batch V2 chính thức | 22 | 44 (hai batch) | 22 |
| 4. Phiên bản sau | 0 | 26 | 8 |
| 5. Để lại cho đồng đội, sự cố, vòng kín | **98** | 40 | **90** |

- **Cho tới khi BTC trả lời, đi theo C.** Nó chi bằng A ở mọi ngăn thử nghiệm nên không khóa lựa chọn nào.
- Batch public thứ hai không giúp so V1 với V2: chênh lệch vài điểm chìm trong nhiễu (mục 11).
- Đồng đội dùng chung key cùng lúc thì tác động y như có thêm một lượt chạy song song: mỗi lượt mất bớt số lần hỏi. Phải báo giờ chạy cho nhau.

**Đo tiết kiệm bằng gì.** Dùng năm số, theo thứ tự: số bài đúng, số bài đúng cả ba lượt, token trên mỗi bài đúng, số request, số giây. V1 tốn khoảng 221 nghìn token cho mỗi điểm. Một bài đúng thêm đáng giá hơn mọi khoản tiết kiệm token đã xét: đúng đều cả ba lượt được 0,9 điểm, bằng khoảng 3–8 triệu token mỗi batch tùy công thức BTC dùng [T].

**Không mở batch mới khi:** chưa đối soát số dư; số còn lại trừ phần để dành nhỏ hơn 1,3 lần chi phí dự kiến; đồng đội đang dùng key; hoặc chưa có câu hỏi nào mà batch đó trả lời được.

## 14. Thứ tự làm, đóng băng, quay lui

### 14.1 Cái gì quyết định thời gian

Hai báo cáo trước loại nhiều hướng vì "không đủ 48 giờ công". **Lý do đó không còn đứng vững** nếu phần mã do trợ lý lập trình viết: trong lượt rà soát này, một nhóm viết bản vá 173 dòng, dựng 29 tình huống thử và tìm 18 nhóm lỗi trong khoảng 10 phút.

Nhưng viết nhanh không có nghĩa là đúng nhanh. Bản nháp đầu của tôi cho bước kết thúc và ghi web có **mười một** đường hỏng mà V1 không có, và chỉ lộ ra khi một nhóm khác cố tình phá nó. Vì vậy phạm vi V2 bị giới hạn bởi **khả năng chứng minh là an toàn**. Phần chậm thật sự là:

| Việc | Vì sao không rút ngắn được |
|---|---|
| BTC trả lời câu hỏi | Ngoài tầm đội |
| Dựng và thử image Linux | Cần Docker trên máy thật; chưa ai làm |
| Đội duyệt token, đối soát số dư | Cần người |
| Gọi VNPT | Tối đa 8 request mỗi phút. Phép A và C mất ít nhất 8 phút; bảy lượt trọn mất tới 70 phút |
| Phản biện và đọc lại từng thay đổi | Mỗi mục có một công tắc và một test để đọc nhanh |

### 14.2 Thứ tự

```mermaid
flowchart TD
    Q["Gửi ba câu hỏi cho BTC, đối soát quota"] --> P["Z1: image Linux chạy được mã V1"]
    P --> R0["R0: V1 đóng gói, nộp được ngay"]
    R0 --> L1["Lõi nhóm 1, rồi nhóm 2, kèm Z2, Z3, Z5"]
    L1 --> R1["R1: lõi, không có câu nối"]
    R1 --> A{"Phép A và C"}
    Z4["Z4 phát lại V1, chạy nền"] -.->|"lệch thì tắt mục gây lệch"| R1
    A -->|"đạt mục nào bật mục đó"| E{"Phép E: lượt trọn"}
    A -->|"không mục nào đạt"| E
    E -->|"đạt"| F{"Phép F: đề kín"}
    E -->|"vỡ, chưa sửa được"| R0
    F -->|"đạt"| R2["R2: bản nộp cuối"]
    F -->|"V1 hơn hẳn V2"| R1
    R2 --> D["Đóng băng 22:00 ngày 28/12"]
    R1 --> D
    R0 --> D
```

| Mốc | Phải có |
|---|---|
| 24/12 | Câu hỏi đã gửi BTC. Số dư quota đã đối soát. Người soạn đề kín bắt đầu |
| 25/12 | **R0**: V1 nguyên mã, cài được trên Linux, chạy trọn một lượt với gateway giả |
| 26/12 | **R1**: lõi nhóm 1 bắt buộc, nhóm 2 nếu kịp; qua Z2, Z3, Z5 |
| 27/12 | Phép A, C, E xong; chọn công tắc |
| 28/12, 22:00 | **Đóng băng.** Phép F xong. Sau giờ này chỉ sửa lỗi đóng gói |
| 29–30/12 | Chạy lại từ đúng image cuối; tài liệu; đóng cổng vòng 1 ngày 30/12 |
| 31/12 | Nộp Docker, 00:00 tới 23:59. Tối đa 3 lần, BTC dùng lần cuối. Giữ lại một lần |

### 14.3 Khi nào dừng cải tiến

Dừng khi gặp **bất kỳ** điều nào: tới 22:00 ngày 28/12; hai thay đổi liên tiếp không qua cổng; đã chi hết trần token được duyệt; hoặc phép thử kế tiếp không còn khả năng đổi quyết định nào.

### 14.4 Khi nào quay lại V1

| Dấu hiệu | Làm gì |
|---|---|
| Hết 25/12 chưa có image Linux chạy được | Dừng mọi việc V2, dồn hết vào đóng gói R0 |
| Z4 hoặc Z5 thấy lệch mà hết 27/12 chưa rõ nguyên nhân | Bỏ các thay đổi trong container (T5, T7, T8, T10), giữ phần trên host |
| F: V1 đúng hơn V2 từ 2 lượt trở lên | Nộp R1. Nếu phép thử cho thấy R1 cũng sai cùng chỗ thì nộp R0 |
| Lượt nào kết thúc bằng lỗi harness không do gateway | Nộp R0, trừ khi tìm được nguyên nhân và có test |
| Điểm một batch public thấp hơn 86,6 | **Không** phải lý do quay lại: chênh lệch vài điểm nằm trong nhiễu |

### 14.5 Có chạy batch public cho V2 không

Mặc định là **không**. Điểm vòng 1 không tính vào xét giải [B], batch tốn khoảng 21–22 triệu token, và không phân biệt nổi chênh lệch vài điểm. Chỉ nên chạy khi BTC xác nhận vòng 2 không trừ quota của đội. Khi đó chạy `-n 1` và dùng nó như phép thử vỡ thô trên 100 đề: đếm lỗi harness và số lượt hết giờ theo từng loại, không đọc điểm như bằng chứng.

## 15. Câu hỏi cho BTC

Chưa câu nào được gửi. Xếp theo mức làm đổi thiết kế. **Ba câu đầu nên gửi ngay.** Phần lõi làm được trong lúc chờ.

| # | Câu gửi nguyên văn | Đổi điều gì | Giả định khi chưa có trả lời |
|--:|---|---|---|
| 1 | "Ở vòng 2, BTC chạy bao nhiêu nhiệm vụ song song (`-n`)? Các lượt chạy chung một tiến trình hay nhiều tiến trình dùng chung key? Hạn mức request mỗi phút là bao nhiêu? Đội có được đề nghị `-n 1` không?" | Mỗi lượt được hỏi model bao nhiêu lần. Đây là biến lớn nhất trong mọi mô phỏng | `-n 2`, một tiến trình, 8 request mỗi phút |
| 2 | "Gói vòng 2 cần Docker image theo cấu trúc nào (entrypoint, phiên bản Python, có sẵn Harbor và track2 không)? BTC có mẫu không?" | Toàn bộ cách đóng gói. Sai là 0 điểm | Image Linux amd64 đủ phụ thuộc, kèm mã nguồn |
| 3 | "Vòng 2 dùng key nào? Ba lượt có trừ vào 150 triệu token của đội không? Request bị 429 hoặc bị ngắt có tính token không?" | Đội được tiêu bao nhiêu trước 31/12 | Có trừ. Để lại ít nhất 90 triệu |
| 4 | "Hạn nộp Docker ngày 31/12 là mấy giờ, qua cổng nào?" | Giờ đóng băng | Sẵn sàng từ 00:00 ngày 31/12 |
| 5 | "Độ chính xác có điểm từng phần không? Hiệu quả token tính theo công thức nào, có tính lượt không đạt và lượt hết giờ không?" | Có đáng giảm token không | Tính mọi token; không điểm từng phần |
| 6 | "Harness có được dùng `stream=True` để phát hiện request treo sớm không?" | Phát hiện treo sau 15 giây thay vì 45 | Không dùng |
| 7 | "Hướng dẫn chung theo loại môi trường (web, màn hình), không theo mã đề, có được phép trong lời nhắc không?" | Câu nối | Được, vì V1 đã làm và đã được chấm |
| 8 | "Với nhiệm vụ giao diện, có bắt buộc thao tác qua màn hình không?" | Cách xử lý lượt dò đường mạng | Bắt buộc |
| 9 | "Tesseract hoặc OCR cục bộ có bị coi là mô hình ngoài danh sách không?" | Đường đọc ảnh thứ hai | Bị cấm |
| 10 | "Có được bỏ `reasoning_content` của các bước cũ khi gửi lại lịch sử không?" | Giảm token | Chỉ rút ngắn, không xóa |

## 16. Kết quả âm tính: đã xét và loại

Giữ lại để không ai phải làm lại. "Mô phỏng" nghĩa là phát lại log V1 với hành vi mới do nhóm giả định.

| Hướng | Vì sao loại | Điều gì mở lại |
|---|---|---|
| "Máy pha": xóa hội thoại, chuyển pha bằng bảng quyết định | 75–85% lợi ích trong mô phỏng thuộc về các sửa nhỏ đi kèm. 74/76 lượt tính và ghi trong cùng một chương trình, nên bàn giao là một bước *thêm*. Kịch bản xấu thêm khoảng 4 lượt hết giờ ở X11 | Không |
| Công cụ mở theo pha | 41/76 lượt file và web còn ghi thêm sau lần ghi đầu | Không |
| Khối trạng thái gửi kèm mỗi bước, sổ việc mười trường | Khoảng 6 nghìn token mỗi lượt; làm gấp đôi token ra; chưa có dấu hiệu model dùng tới | Không |
| Máy tự cuộn và đọc trọn trang | Chỉ gộp được 24% bước đọc, 9% số bước HTTP. Trong mô phỏng bớt 0,1–0,7 lượt hết giờ | Sau hạn nộp |
| Tự đổi pixel sang 0–1000 hộ model | 0/312 tọa độ vượt 1.000 nên không phân biệt được hai thang; sẽ âm thầm phá lượt đang bấm đúng | Không |
| Dặn model gộp thao tác | 0/112 lần `finish` được gửi kèm lệnh khác dù lời nhắc có yêu cầu. Nguồn ngoài cũng vậy: 1,03 lên 1,05 | Không |
| Model nhỏ làm trước, V Pro sửa sau | Ba model cùng giá token, nên chuỗi luôn tốn hơn: +14 tới +25% | BTC tính token theo hệ số từng model |
| Đổi sang Swift hoặc Flash cho nhanh | Nhanh gấp 1,9 lần chỉ rút 3% thời gian batch; chờ lượt gửi mới là chỗ nghẽn | Model khác đúng hơn hẳn trong phép thử có đáp án |
| Bỏ phiếu nhiều lượt | Gấp 2–3 lần token và request, vượt nhịp gửi | Không |
| Cửa sổ 128K của Flash | Prompt lớn nhất của V1 là 42,6K; chỉ 1/1.226 bước vượt 40K | Đề có tài liệu dài hơn hẳn |
| Trần token cứng mỗi lượt | Trần 250 nghìn sẽ cắt 21 lượt đang xong | Không |
| Nén mạnh lịch sử để về 10–12 triệu token | Đụng lượt đang tự xong; không đủ lượt chạy để chứng minh an toàn | BTC công bố công thức token rất dốc |
| Phát lại thao tác mẫu | 0/8 trường hợp dùng được | Không |
| Đổi thứ tự đề, ưu tiên lượt dài trong hàng chờ | Lợi 14 giây, nằm trong nhiễu; hai lượt cạnh nhau cùng đói request thì nhường ai cũng vậy | Không |
| Gộp `finish` vào lệnh cuối | Đỡ một request ở lượt đã xong, cứu 0 lượt hết giờ | Công thức token dốc |
| Mã tự bắt lỗi hiểu sai luật | Kiểm bằng mã bắt 9/9 lỗi cấu trúc nhưng chỉ 0–1/14 lỗi đọc sai luật | Không |
| Sinh lại câu trả lời ở nhiệt độ cao hơn sau khi treo | Không liên quan nguyên nhân treo, chỉ thêm ngẫu nhiên | Không |
| Bớt ảnh để bớt treo | Mới là liên hệ, chưa phải nhân quả | Phép thử request nặng không ảnh |

**Những câu không được trích từ nghiên cứu này:** "V1 né giao diện"; "88 lượt xong là đúng"; "12 lượt hết giờ là 0 điểm"; "58% đề X11 lẫn tọa độ"; "đi đường `gui` rẻ hơn 6–8 lần" (phần do kênh chỉ khoảng 1,25 lần); "V2 sẽ được 88 điểm".

## 17. Điều chưa biết và giới hạn

| Chưa biết | Vì sao | Cách trả lời |
|---|---|---|
| Lượt nào đúng, lượt nào sai | Portal chỉ cho điểm tổng | Không có, trừ khi BTC cho điểm từng đề |
| V1 ổn định tới đâu qua ba lượt | Mỗi đề chỉ chạy một lần | Chạy lặp; đắt |
| BTC chạy mấy lượt song song, hạn mức bao nhiêu | Chưa hỏi | Câu 1 mục 15 |
| Chạy một mình thì 429 nhiều hay ít | Chưa thử | Nhìn log ở phép E và F |
| Model có dùng câu nối không, quen thang tọa độ nào | Chưa thử | Phép A |
| Lỗi trong mã có gặp ở bộ kín không | Bộ kín có dạng đề mới | Không có cách biết trước |
| Tỉ lệ đề giao diện ở bộ kín | BTC chưa công bố | Hỏi, có thể không được trả lời |
| Bao nhiêu lượt V1 phát lại được ổn định | Chưa ai chạy Z4 | Bước đầu của Z4, 0 token |
| Người soát của V Pro viết câu sạch dài hay ngắn ở đề lạ | V1 chỉ trả đúng "OK" | Phép C cho thêm vài mẫu |
| Bản vá thử có chạy đúng trên Linux không | Mới chạy trên Windows | Z2 |

**Giới hạn của chính nghiên cứu này**

- Chỉ dùng metadata: tên công cụ, thời gian, số token, độ dài, mã lỗi, tọa độ, cờ có hoặc không. Không đọc nội dung đề, ảnh, đáp án hay lời suy luận.
- Nhóm giao diện chỉ có 11 và 12 lượt. Nhiều quy luật được phát hiện *sau khi* nhìn số liệu, nên phải coi là gợi ý.
- Mọi mô phỏng giả định model hành xử như cũ. Đổi công cụ thì điều đó không còn đúng.
- Các bộ mẫu để thử luật (trang web giả, 43 câu trả lời của người soát) do chính các nhóm rà soát đặt ra. Tỉ lệ trên đó không phải tỉ lệ ngoài thực tế.
- Nhóm bác bỏ chỉ đánh một vòng. Bản sửa sau đó được kiểm bằng chính script của họ và các kịch bản tôi thêm, chưa qua vòng thứ hai của một nhóm độc lập.
- Nghiên cứu này nhìn rõ lượt hết giờ vì chúng để lại dấu vết. Lỗi hiểu sai ở 88 lượt đã xong gần như không để lại dấu vết nào, nên có thể lớn hơn ta tưởng.

## Phụ lục A. Bảng từng lượt giao diện

Cả 23 lượt đều được nhận ra là đề giao diện và đều nhận ảnh ngay tin nhắn đầu. "Thao tác thật" là bấm, nhập chữ, phím tắt, cuộn, kéo, mở địa chỉ, qua `gui` hoặc `xdotool`; chụp và chờ không tính. "Giây" ở cột Kết thúc là lúc có câu trả lời cuối cùng. "1/1" nghĩa là đề đòi một tệp và tệp có mặt; "-" là đề không đòi tệp. **Không cột nào cho biết bài làm đúng hay sai.**

| Lượt | Kết thúc | Bước | Thao tác thật đầu tiên | Nhập chữ đầu tiên | Bước làm qua `gui` (bấm + nhập) | Bước làm qua xdotool | Chỉ nhìn | Dò đường khác | Báo "không đổi" | Nhầm thang tọa độ | Treo | Dòng dữ liệu đổi; tệp ra | Nhận xét |
|---|---|--:|---|---|--:|--:|--:|--:|--:|---|--:|---|---|
| H01 | **hết giờ**, 568 s | 19 | bước 6, giây 80 | bước 8, giây 255 | 14 | 0 | 0 | 5 | 0 | không thấy | 250 s | 1; 0/1 | Làm thẳng; treo ăn 250 giây |
| H02 | **hết giờ**, 512 s | 21 | bước 1, giây 6 | bước 17, giây 449 | 19 | 0 | 0 | 2 | 1 | không thấy | 256 s | 0; 0/1 | Làm thẳng nhưng mò chỗ; treo 256 giây |
| H03 | xong, 504 s | 23 | bước 4, giây 61 | bước 10, giây 292 | 15 | 0 | 3 | 3 | 0 | không thấy | 140 s | 2; 1/1 | Làm thẳng, 2 lần chụp lại bằng bash |
| H04 | **hết giờ**, 554 s | 25 | bước 2, giây 21 | không gõ | 19 | 0 | 1 | 4 | 0 | không thấy | 0 s | 0; 0/1 | Mở trang mới tới tận bước cuối, chưa tới lúc ghi |
| H05 | **hết giờ**, 571 s | 38 | bước 8, giây 91 | không gõ | 7 | 0 | 0 | 29 | 0 | không thấy | 4 s | 0; 0/1 | **Né GUI thật: 29/38 bước tìm đường mạng** |
| H06 | **hết giờ**, 556 s | 26 | bước 6, giây 101 | bước 13, giây 236 | 21 | 0 | 0 | 5 | 2 | không thấy | 70 s | 2; 0/1 | Dò 5 bước đầu rồi làm thẳng |
| H07 | **hết giờ**, 574 s | 32 | bước 6, giây 46 | bước 25, giây 427 | 27 | 0 | 0 | 5 | 0 | không thấy | 140 s | 0; 1/1 | Đang điền biểu mẫu thì hết giờ |
| H08 | xong, 386 s | 22 | bước 4, giây 65 | bước 12, giây 198 | 17 | 0 | 0 | 3 | 0 | không thấy | 0 s | 2; 1/1 | Làm thẳng, gọn nhất nền HTTP |
| H09 | xong, 513 s | 28 | bước 1, giây 6 | bước 13, giây 311 | 22 | 0 | 0 | 3 | 1 | không thấy | 180 s | 4; 1/1 | Điền lại cùng bản ghi nhiều lần (12 lần gõ lại) |
| H10 | **hết giờ**, 565 s | 28 | bước 5, giây 85 | bước 14, giây 256 | 24 | 0 | 1 | 3 | 0 | không thấy | 0 s | 0; 1/1 | Thử lại bộ lọc, chưa đổi dữ liệu |
| H11 | **hết giờ**, 559 s | 14 | bước 4, giây 110 | không gõ | 7 | 0 | 4 | 3 | 0 | không thấy | 250 s | 2; 1/1 | Chỉ đi được 14 bước vì treo 250 giây |
| X01 | xong, 138 s | 7 | bước 1, giây 24 | bước 5, giây 97 | 5 | 0 | 0 | 0 | 0 | có, tự sửa | 0 s | 2; - | Gọn |
| X02 | xong, 515 s | 34 | bước 1, giây 9 | không gõ | 17 | 4 | 6 | 0 | 0 | không thấy | 0 s | 4; 1/1 | 17 bước `gui`, sau đó sang xdotool |
| X03 | xong, 551 s | 28 | bước 1, giây 8 | bước 24, giây 480 | 4 | 9 | 11 | 0 | 0 | không thấy | 95 s | 3; - | Dùng xdotool từ bước 1 |
| X04 | **hết giờ**, 564 s | 38 | bước 1, giây 17 | không gõ | 10 | 10 | 12 | 1 | 5 | **có, sang bash** | 0 s | 0; 1/1 | **Làm nhiều mà không tiến triển** |
| X05 | xong, 316 s | 7 | bước 1, giây 12 | bước 5, giây 214 | 6 | 0 | 0 | 0 | 1 | có, tự sửa | 210 s | 4; - | Gọn; treo 210 giây |
| X06 | xong, 551 s | 26 | bước 1, giây 4 | bước 9, giây 140 | 13 | 5 | 6 | 0 | 0 | không thấy | 280 s | 4; - | Điền lại nhiều lần rồi sang xdotool |
| X07 | xong, 123 s | 7 | bước 1, giây 5 | bước 5, giây 53 | 5 | 0 | 0 | 0 | 0 | có, tự sửa | 0 s | 3; - | Gọn |
| X08 | xong, 362 s | 18 | bước 1, giây 10 | không gõ | 13 | 0 | 0 | 0 | 1 | không thấy | 0 s | 3; 1/1 | Chỉ dùng `gui` để thao tác |
| X09 | **hết giờ**, 478 s | 39 | bước 1, giây 5 | bước 35, giây 426 | 4 | 11 | 8 | 10 | 1 | **có, sang bash** | 88 s | 3; - | **Lạc hướng giữa lượt**, đọc cả mã harness |
| X10 | xong, 427 s | 29 | bước 1, giây 17 | bước 21, giây 332 | 1 | 13 | 13 | 0 | 1 | **có, sang bash** | 0 s | 3; - | Gần như toàn bộ bằng xdotool |
| X11 | xong, 74 s | 6 | bước 1, giây 8 | bước 4, giây 31 | 4 | 0 | 0 | 0 | 0 | có, tự sửa | 0 s | 3; - | Gọn nhất |
| X12 | **hết giờ**, 548 s | 26 | bước 1, giây 15 | không gõ | 5 | 6 | 13 | 0 | 1 | không thấy | 70 s | 1; 0/1 | 13 bước nhìn, 11 bước làm |
**Từng loại thao tác.** Các cột tới "Chờ" chỉ đếm qua `gui`; `xdotool` đếm riêng và là cận dưới, vì lệnh trong vòng lặp chỉ đếm một lần.

| Lượt | Chụp qua `gui` | Bấm | Nhập chữ | Phím tắt | Cuộn, kéo | Mở địa chỉ | Chờ | xdotool: bấm / nhập / phím | Chụp bằng lệnh (bước) | Mở ảnh bằng `view` |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| H01 | 14 | 9 | 4 | 6 | 7 | 1 | 5 | - | 1 | 0 |
| H02 | 19 | 7 | 7 | 32 | 3 | 4 | 0 | - | 0 | 0 |
| H03 | 15 | 7 | 4 | 15 | 3 | 6 | 1 | - | 2 | 1 |
| H04 | 19 | 10 | 0 | 20 | 3 | 7 | 0 | - | 2 | 0 |
| H05 | 7 | 1 | 0 | 0 | 0 | 8 | 7 | - | 0 | 0 |
| H06 | 22 | 14 | 3 | 4 | 10 | 2 | 9 | - | 1 | 0 |
| H07 | 22 | 24 | 9 | 7 | 2 | 7 | 0 | - | 0 | 0 |
| H08 | 17 | 11 | 3 | 0 | 7 | 2 | 9 | - | 1 | 0 |
| H09 | 25 | 14 | 31 | 22 | 1 | 11 | 0 | - | 0 | 0 |
| H10 | 25 | 10 | 8 | 12 | 7 | 6 | 20 | - | 1 | 0 |
| H11 | 8 | 3 | 0 | 7 | 1 | 3 | 6 | - | 2 | 1 |
| X01 | 5 | 4 | 2 | 1 | 0 | 0 | 0 | - | 0 | 0 |
| X02 | 17 | 17 | 0 | 0 | 5 | 0 | 0 | 5 / 0 / 1 | 8 | 3 |
| X03 | 4 | 7 | 7 | 10 | 0 | 0 | 1 | 39 / 0 / 2 | 9 | 6 |
| X04 | 12 | 14 | 0 | 1 | 0 | 0 | 1 | 20 / 0 / 1 | 11 | 11 |
| X05 | 8 | 11 | 4 | 5 | 0 | 0 | 0 | - | 0 | 0 |
| X06 | 13 | 11 | 11 | 11 | 3 | 0 | 0 | 5 / 2 / 4 | 6 | 4 |
| X07 | 5 | 4 | 3 | 0 | 0 | 0 | 0 | - | 0 | 0 |
| X08 | 13 | 15 | 0 | 5 | 3 | 0 | 0 | - | 0 | 0 |
| X09 | 5 | 2 | 0 | 1 | 1 | 0 | 0 | 16 / 3 / 1 | 12 | 6 |
| X10 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 25 / 5 / 6 | 13 | 13 |
| X11 | 4 | 3 | 3 | 0 | 0 | 0 | 1 | - | 0 | 0 |
| X12 | 5 | 6 | 0 | 0 | 1 | 0 | 0 | 11 / 0 / 1 | 11 | 7 |
| **Tổng HTTP** | 193 | 110 | 69 | 125 | 44 | 57 | 57 | - | 10 | 2 |
| **Tổng X11** | 93 | 96 | 30 | 34 | 13 | 0 | 3 | 121 / 10 / 16 | 70 | 50 |
**Bảy ca lẫn thang tọa độ ở X11.**

| Lượt | Số gửi lần đầu | Số gửi lại | 1,28 × x mới | Màn hình sau cú bấm lệch | Sau đó |
|---|---|---|--:|---|---|
| X01 | 285, 755 | 223, 759 | 285,4 | có đổi | tiếp tục `gui`, 7 bước |
| X05 | 289, 678 | 226, 679 | 289,3 | có đổi | tiếp tục `gui`, 7 bước |
| X07 | 286, 713 | 223, 713 | 285,4 | có đổi | tiếp tục `gui`, 7 bước |
| X11 | 285, 958 | 227, 958 | 290,6 | có đổi | tiếp tục `gui`, 6 bước |
| X10 | 288, 573 | xdotool 288, 573 px | trùng số pixel | không đổi | sang xdotool, 29 bước |
| X09 | 286, 688 | 223, 860 | 285,4 | không đổi | sang bash, hết giờ |
| X04 | 519, 518 | 405, 648 | 518,4 | không đổi | sang bash, hết giờ |
Hai nhóm từng bất đồng về X04 và X09: sai cả hai trục hay chỉ x. Chưa phân xử được; chỉ X10 chắc chắn sai cả hai.

## Phụ lục B. Nguồn ngoài

Con số đã đối chiếu với bản gốc. **Không nguồn nào đo trên model VNPT**, và không nguồn nào có cùng lúc hạn 600 giây, 8 request mỗi phút và quota token chung. Chỉ dùng để gợi ý phép thử, không dùng làm bằng chứng cho V2.

| Mã | Nguồn | Dùng cho | Giới hạn |
|---|---|---|---|
| P1 | [OSWorld-Human, 2506.16042 v2](https://arxiv.org/abs/2506.16042) | Agent dùng gấp 2,7–4,3 lần số bước của người; gọi model chiếm trên 75% thời gian | 369 đề, so với đường đi ngắn nhất của người; thời gian chỉ đo trên 39 đề |
| P2 | [When to Look Again, 2612.12163](https://arxiv.org/abs/2612.12163) | Nhắc gộp: 1,03 lên 1,05 thao tác (Qwen3.5-27B). Có huấn luyện mới giảm 24,0 xuống 16,5 lời gọi | Model mở 27–32 tỉ tham số |
| P3 | [Harness Tax, 2611.36377](https://arxiv.org/abs/2611.36377) | Cùng model, đổi giao diện công cụ lệch tới 52,7 điểm; 1 ảnh 76,9, 3 ảnh 84,9 | Một model; model khác đi ngược chiều |
| P4 | [OSWorld 2.0, 2606.29537](https://arxiv.org/abs/2606.29537) | Công cụ nhận nhiều lệnh: bớt 46–50% số lượt, nhưng số lời gọi công cụ *tăng* và chi phí chỉ giảm 5–6% | 108 đề, trần 500 bước, không giới hạn 600 giây |
| P5 | [ScreenSpot-Pro, vòng sửa, 2512.01979](https://arxiv.org/abs/2512.01979) | Phản hồi bằng dấu trên ảnh 65,8; bằng chữ 64,3; không phản hồi 61,4 | Chênh ảnh và chữ chỉ 1,5 điểm |
| P6 | [NVIDIA/NOCA, issue 67](https://github.com/NVIDIA/NOCA/issues/67) | Cùng khai báo pixel: một model vẫn trả 0–1000, model kia trả pixel | Một người báo, chưa tái lập |
| P7 | [esp32-iphone-agent, PR 39](https://github.com/jinwon-int/esp32-iphone-agent/pull/39) | Xin 0–1000 mà model vẫn trả pixel; dặn bằng chữ không ổn định | Một dự án |
| P8 | [Qwen3-VL, issue 1485](https://github.com/QwenLM/Qwen3-VL/issues/1485) | Phần suy nghĩ dùng pixel, hành động dùng 0–1000, trong cùng một câu trả lời | Chưa có giải thích chính thức |
| P9 | [MyPCBench, 2606.16748](https://arxiv.org/abs/2606.16748) | Bỏ một câu gợi ý ngắn, agent có thêm bash kém khoảng 24 điểm so với chỉ dùng màn hình | Số sơ bộ, không có bảng |
| P10 | [Tool Preferences, 2505.18135](https://arxiv.org/abs/2505.18135) | Hai công cụ giống hệt nhau: cái đứng trước được chọn 80,2%, cái đứng sau 13,6% | `bash` và `gui` không giống nhau |
| P11 | [GUI vs. CLI, 2606.24551](https://arxiv.org/abs/2606.24551) | Màn hình 59,1%; dòng lệnh trần 48,2%; dòng lệnh có kỹ năng bổ sung 69,3% | Không giới hạn 600 giây |
| P12 | [Hidden Costs of Forgetting, 2610.35496](https://arxiv.org/abs/2610.35496) | Xóa kết quả công cụ làm 21/42 cấu hình chạy dài hơn; xóa suy luận cũ: 0/14 | Đề lập trình |
| P13 | [How Do AI Agents Spend Your Money, 2604.22750](https://arxiv.org/abs/2604.22750) | Cùng đề, lượt đắt nhất gấp khoảng 2 lần lượt rẻ nhất | Tương quan |
| P14 | [CommitJIT, 2611.39728](https://arxiv.org/abs/2611.39728) | Soát ảnh ở mọi bước bằng model nhỏ chặn nhầm 63/63; ghi trùng 8/32 xuống 0/32 | Một tác giả |
| P15 | [AgentCollab, 2603.26034](https://arxiv.org/abs/2603.26034), [Routing and Cascading, 2410.10347](https://arxiv.org/abs/2410.10347) | Dây chuyền model nhỏ rồi lớn phụ thuộc chủ yếu vào việc ước lượng được chất lượng câu trả lời | Model khác |
| P16 | [What Effort Level, 2610.34491](https://arxiv.org/abs/2610.34491), [cua-speedrun, 2609.40284](https://arxiv.org/abs/2609.40284) | Hạ mức suy luận có thể làm *tăng* số bước: 32,5 lên 56,0 | Gemini 3 Flash Preview |
| P17 | [Done Is Not Correct, 2611.10063](https://arxiv.org/abs/2611.10063) | Kiểm bằng phép đo: lỗi âm thầm 14,1% xuống 3,2% | Đề CAD, 13 đề |
| P18 | [τ-bench, 2406.12045](https://arxiv.org/abs/2406.12045), [Adding Error Bars to Evals, 2411.00640](https://arxiv.org/abs/2411.00640) | Đúng cả k lần khó hơn hẳn đúng một lần; cách tính số cặp cần thử | Chỉ mượn phương pháp, không mượn con số |
| P19 | [Shortening agent skills…, 2607.03048](https://arxiv.org/abs/2607.03048) | Rút ngắn hướng dẫn không giảm chi phí; model nhỏ tốn nhiều token hơn mà thành công ít hơn (42,5% so với 64,2%) | Đề lập trình |
| P20 | [Context Has a Price, 2611.22238](https://arxiv.org/abs/2611.22238), [The Complexity Trap, 2508.21433](https://arxiv.org/abs/2508.21433) | Che kết quả cũ tiết kiệm 19–36% khi không có cache; che đơn giản ngang với tóm tắt | Phụ thuộc cách tính cache |
| P21 | [Governance Decay, 2606.22528](https://arxiv.org/abs/2606.22528) | Nén ngữ cảnh làm vi phạm ràng buộc từ 0% lên 30%; ghim lại khoảng 47 token ràng buộc thì về 0% | Lý do phải ghim luật nếu cắt lịch sử |
| P22 | [From Confident Closing to Silent Failure, 2606.09863](https://arxiv.org/abs/2606.09863) | 45–48% lượt thất bại vẫn tự báo thành công | "OK" không phải bằng chứng đúng |

**Thang tọa độ của các model khác:** không có chuẩn chung. Qwen3-VL, GLM-4.5V, InternVL và Gemini dùng 0–1000 hoặc 0–999. Qwen2.5-VL, UI-TARS 1.5, Claude và OpenAI dùng pixel. VNPT chưa công bố V Pro quen thang nào.

**Nguồn của BTC** (chỉ có trên máy đã tải kit): [tài liệu API](data/extracted/api.txt), [README của kit](runs/kit/README.md), [bản chụp thể lệ 22/12](contest/snapshots/2026-12-22/text/S1_sovereign-intelligence-now_2026-12-22.txt).

## Phụ lục C. Tài liệu này từ đâu ra

| Tài liệu | Trạng thái |
|---|---|
| **VNPT_V2_MASTER_PLAN.md** | Tài liệu nghiên cứu duy nhất còn được cập nhật |
| [VNPT_V1_86_6_RESEARCH.md](docs/archive/research-v1-v2/VNPT_V1_86_6_RESEARCH.md) | Lưu trữ. Phân tích điểm V1 |
| [VNPT_V2_BREAKTHROUGH_RESEARCH.md](docs/archive/research-v1-v2/VNPT_V2_BREAKTHROUGH_RESEARCH.md) | Lưu trữ. Đề xuất kiến trúc V2 đầu tiên |
| VNPT_V2_RESEARCH_DEEP_DIVE.md | Đã biên tập thành tài liệu này |

Khi hai bản lưu trữ và tài liệu này nói khác nhau, tin tài liệu này: mục 4 ghi lý do từng chỗ.

**Cách làm.** Sáu góc nhìn đã phản biện: kiểm toán mã, kiến trúc giao diện, thống kê và token, kiểm chứng nghiệp vụ, bảo vệ phương án giữ V1, và bác bỏ thiết kế V2 cuối cùng. Các khẳng định làm đổi thiết kế được kiểm lại bằng script riêng trước khi đưa vào đây. 0 request tới VNPT. Không đọc nội dung đề, ảnh, đáp án hay suy luận thô.
