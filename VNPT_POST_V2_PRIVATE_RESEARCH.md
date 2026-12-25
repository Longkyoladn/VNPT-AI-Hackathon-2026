# Nghiên cứu sau V2: bản chốt trước khi quyết định V2.1

Cập nhật lần 3, ngày 24/12/2026. Thay toàn bộ hai bản trước. Phiên này dùng 0 token VNPT, không sửa harness, không commit. Mã thử nằm ngoài mã nguồn, có bản lưu ở `runs/luu-nghien-cuu-24-12/` (git bỏ qua thư mục này).

| Nhãn | Nghĩa |
|---|---|
| [ĐO THẬT] | Từ log của hai lượt chạy công khai V1, V2 hoặc các lượt thử cũ với gateway thật |
| [ĐỌC CODE] | Chạy mã thật của V2 hoặc bản thử với trang giả, tệp giả, model kịch bản. Không nói gì về cách V Pro suy luận |
| [MÔ PHỎNG] | Tính lại trên số liệu cũ |
| [PAPER] | Nguồn ngoài, mức kiểm ở phụ lục C |
| [GIẢ THUYẾT] / [CHƯA BIẾT] | Chưa kiểm / không trả lời được từ dữ liệu đang có |

**Từ dùng trong bài.** *Người soát*: lời gọi model riêng ở cuối lượt để xem lại bài. *Thẻ khảo sát*: phần mô tả môi trường mà harness viết sẵn cho model trước lượt đầu. *Bộ mù*: bộ thử do một agent khác viết, không được xem mã, và tôi chỉ mở sau khi đã khóa bản thử bằng mã băm. *Đề màn hình HTTP*: đề điều khiển phần mềm qua một dịch vụ chụp ảnh và bấm chuột.

---

## 1. Tóm tắt cho người đọc nhanh

**Kết luận: giữ kiến trúc V2. Làm V2.1 gồm năm thay đổi nhỏ, khoảng 120 dòng. Chỉ nộp V2.1 nếu nó qua các cổng ở mục 9 trước 22:00 ngày 28/12; không thì nộp V2.** Không cần V3.

Năm thay đổi đó là:

| | Thay đổi | Giải quyết việc gì |
|---|---|---|
| 1 | Bước kết thúc nêu **sự kiện**, không gọi là lỗi | V2 thúc agent làm sai khi đề có tệp tùy điều kiện, rồi nhận bài mà không soát |
| 2 | Hàm đọc danh sách in thêm **phần còn lại của trang** | V2 trả 10 trên 41 dòng mà không báo gì |
| 3 | Trình đọc docx và Excel **đánh dấu chữ đã xóa, chữ bị cắt** | "50" đã xóa dính vào "30" mới chèn thành "5030" |
| 4 | Request treo ở đề màn hình bị cắt sau 20 giây thay vì 32 | Mỗi đề màn hình HTTP mất khoảng 74 giây vì treo |
| 5 | Khảo sát web có giờ cho từng trang | Một trang treo làm mất cả thẻ khảo sát |

**Ba điều mới quan trọng nhất của vòng này**

1. **Bản khảo sát web tôi đề xuất lần trước không an toàn như tôi nói.** Trên hai bộ đã thấy, nó gây 6 lần đổi trạng thái so với 21 của V2. Trên bộ mù thứ ba, nó gây **18 lần** trên 6/14 trang. Tôi loại nó.
2. **Đề màn hình HTTP phí thời gian ở chỗ không ai để ý.** Trong 11 lượt, 10 lượt mở đầu bằng việc đọc token và dò địa chỉ bằng `bash`, dù lời nhắc của V2 đã dặn đừng làm. Trung bình mất 44 giây mỗi đề, và kết quả không dùng được. Cả ba lượt hết giờ của V2 đều thuộc nhóm này.
3. **Không có "25% request thừa".** Tôi đi tìm từng nguồn và chỉ thấy khoảng 3–4% bớt được khá chắc, trần khoảng 8–12% nếu model đổi thói quen.

**Điều V2.1 không làm được:** nó gần như không giảm token, không đảm bảo tăng điểm công khai, và chưa ai biết V Pro có dùng thông tin mới đúng cách không. Muốn biết thì cần tối thiểu khoảng 1 triệu token.

---

## 2. Trả lời 12 câu hỏi

**1. V2 còn yếu ở đâu?** Ở ba chỗ: lấy dữ liệu thiếu mà không báo; bước kết thúc hiểu sai một số đề làm đúng; và đề màn hình HTTP chạy sát giờ. Chi tiết ở mục 3.

**2. Điểm yếu nào mất điểm nhiều nhất nếu gặp ở Private?** Xếp theo mức hại mỗi lần gặp, vì tần suất ở Private là [CHƯA BIẾT]:
- Danh sách đọc thiếu: sai cả đề, và cả ba lượt chạy lại đều sai giống nhau.
- Khảo sát tự mở một link làm đổi dữ liệu: không hoàn tác được.
- Đề màn hình HTTP hết giờ: 3/11 ở lượt công khai. Đây là điểm yếu duy nhất đã **thấy thật** ở đề thi.
- Đề có tệp tùy điều kiện hoặc sửa tại chỗ: agent có thể bị thúc sửa bài đúng thành sai.

**3. Vấn đề nào đã giải quyết đủ tốt?** Giữ nhịp request khi bị 429, bộ nhớ và rút gọn lịch sử, phát hiện lặp lệnh, đọc PDF, ghi web một lần duy nhất, chờ màn hình ổn định. Mục 3.2 có bằng chứng từng mục.

**4. Giải pháp tổng quát tốt nhất cho từng vấn đề còn lại?** Mục 4. Nguyên tắc chung: harness nêu điều nó thấy và điều nó chưa đọc, quyết định để agent.

**5. Cải tiến nào tăng cả chính xác, ổn định và token?** Chỉ có một nhóm: giảm thời gian chết ở đề màn hình HTTP, gồm cắt treo sớm và bỏ việc dò bằng `bash`. Phần cắt treo đã tính lại trên log thật của hai đêm. Phần bỏ dò cần thử với model thật.

**6. Cải tiến nào trông tốt nhưng nên bỏ?** Bộ đọc danh sách tự đi hết trang, bắt agent trích nguyên văn đề, chặn lệnh `bash` theo mẫu, dòng quan sát "chỉ hiện khi cần", chụp màn hình nhanh hơn, bộ phát hiện bế tắc, tự học nhịp request. Lý do ở mục 10.

**7. Có cần đổi kiến trúc không?** Không. Chưa có lỗi nào đo được mà vòng lặp của V2 là nguyên nhân.

**8. Nếu chỉ làm ba việc?** (1) bước kết thúc nêu sự kiện, (2) in phần còn lại của trang danh sách, (3) giảm thời gian chết ở đề màn hình HTTP. Người bảo vệ V2 xếp trình đọc tài liệu lên đầu. Tôi để nó thứ tư vì ở đề công khai chỉ có 5 đề dùng docx.

**9. V2.1 hay V3?** V2.1.

**10. Cần tối thiểu bao nhiêu token để kiểm chứng?** Khoảng **1 triệu** để biết bản mới không vỡ. **2 triệu** để biết thêm V Pro có đổi hành vi ở hai điểm quan trọng nhất không. Phần lớn việc kiểm còn lại tốn 0 token.

**11. Điều gì vẫn chưa thể kết luận?** Tần suất các dạng đề khó ở Private, độ ổn định 3/3 của V2, tác dụng thật của người soát, và V Pro phản ứng ra sao với thông tin mới. Mục 11.

**12. Khi nào dừng?** 22:00 ngày 28/12, hoặc sớm hơn nếu một nhóm thay đổi hỏng cổng sau một lần sửa. Mục 9.3.

---

## 3. V2 yếu ở đâu

### 3.1 Theo vòng đời của agent

Đo trên 100 lượt V2 thật, chỉ đếm, không đọc nội dung đề [ĐO THẬT], trừ chỗ ghi khác.

| Giai đoạn | V2 làm gì | Điểm yếu thấy được | Có cần cơ chế mới không |
|---|---|---|---|
| Hiểu nhiệm vụ | Model tự đọc đề và thẻ khảo sát | Không đo được khi không có điểm từng đề | Không, chưa có bằng chứng |
| Khám phá môi trường | Mã khảo sát một lần | Nhận màn hình bằng chữ trong đề; tự mở link có thể đổi dữ liệu | Có, phần khảo sát |
| Thu thập dữ kiện | Hàm có sẵn cho danh sách, tài liệu | **Yếu nhất.** Trên 104 danh sách giả, V2 đọc đủ 37 và không báo gì ở 67 ca còn lại [ĐỌC CODE] | **Có** |
| Chọn chiến lược, công cụ | Model tự chọn | Đề màn hình HTTP: 10/11 lượt mở đầu bằng việc dò sai chỗ | Có, riêng nhóm này |
| Dùng công cụ | 1 lệnh mỗi lượt ở 1.066/1.220 câu trả lời | 60–70% bước màn hình chỉ có một thao tác thật | Chưa, xem mục 4.6 |
| Quan sát kết quả | Trả lỗi thật cho model | Không thấy vấn đề | Không |
| Phát hiện sai lệch | Model tự nhận ra | Sau một bước kiểm, model quay lại sửa ở 36% ca web và 10% ca tệp. Nó có phản ứng với bằng chứng | Không |
| Phục hồi | Model tự làm | 1/100 lượt lặp lệnh; 4/100 lượt có từ 3 bước lỗi liền nhau | Không |
| Hoàn thành và kiểm chứng | Kiểm bằng mã, rồi một người soát | Hiểu sai tệp tùy điều kiện; 17/94 lần soát bị cắt | Có, phần kết thúc |

Bạn nói đúng rằng "77% bước lỗi sạch lại ngay" không chứng minh agent phục hồi đúng mục tiêu. Log công khai không có nhãn đúng sai nên không kiểm được điều đó. Con số 36% và 10% ở trên là bằng chứng tốt hơn một chút: model thật sự sửa sau khi kiểm. Nó cũng là lý do tôi không ép model kết thúc trong cùng lượt với bước kiểm cuối.

### 3.2 Phân loại toàn bộ tồn đọng

| Loại | Vấn đề | Căn cứ |
|---|---|---|
| **A. Đã tốt, giữ nguyên** | Giữ nhịp khi bị 429 | Không chính sách nào hơn rõ trong 10 kiểu gateway [MÔ PHỎNG] |
| | Bộ nhớ, rút lịch sử | Ngữ cảnh lớn nhất 47K trên cửa sổ 64K |
| | Đọc PDF (66/100 đề công khai) | Bộ đọc khác không hơn |
| | Chống ghi trùng trên web | Chặn 9–10 lần, model xử lý được cả |
| | Chờ màn hình ổn định | Bản nhanh hơn chỉ bớt 0,4 giây mỗi ảnh |
| **B. Lỗi thật, cách sửa đáng tin** | Bước kết thúc hiểu sai (G1, G2) | 36/36 tình huống được soát, V2 chỉ 12/36 |
| | Danh sách thiếu im lặng (G3, G12) | 104/104 giữ nguyên dòng và request của V2 |
| | docx, Excel đọc sai (G5) | Bộ mù: mất im lặng 9 → 0, đọc sai 4 → 0 |
| | Trang treo, trang hỏng (G6) | Khảo sát không còn hỏng cả cụm |
| | Request treo ở đề màn hình | Tính lại trên log hai đêm |
| **C. Lỗi thật, cách sửa chưa đủ tốt** | Khảo sát đổi trạng thái (G7) | Bản tốt nhất vẫn hỏng 2/14 trang mù |
| | Dò cửa sau ở đề màn hình HTTP | Lời nhắc đã có mà model không theo |
| **D. Rủi ro, thiếu bằng chứng** | Đề vừa màn hình vừa web (G4) | Chưa có đề nào như vậy để đo |
| | Người soát bị cắt; câu soát lạ (G11) | Cần phát lại với model thật |
| | Độ ổn định ba lượt | Chưa đề nào chạy lại trên cùng phiên bản |
| **E. Đã bác bỏ** | Tự đi hết các trang; bắt trích nguyên văn; M5b cũ; tự học nhịp; gửi đôi request | Mục 10 |
| **F. Không đáng làm trước cuộc thi** | Hai vai trò đăng nhập (G10), bảng gộp ô, kho 3.000 thư mục (G13), eml, pptx | Không thấy ở đề công khai; agent tự xử lý được bằng Python |

**Loại tệp nguồn ở đề công khai** (số đề có) [ĐO THẬT]: pdf 66, ảnh png 28, xlsx 22, txt 13, csv 11, docx 5, gz 5. Không có thư, PowerPoint hay tệp zip. Private có dạng đề mới nên danh sách này chỉ giúp xếp ưu tiên, không phải giới hạn.

### 3.3 Nguyên nhân gốc

Bốn gốc của bản trước vẫn đứng vững, và gốc thứ hai có thêm bằng chứng:

1. **Đưa phán quyết thay vì sự kiện.** Tệp vắng mặt bị gọi là "thiếu".
2. **Che phần chưa đọc.** Đây là gốc nguy hiểm nhất, vì cả agent lẫn người soát đều không có gì để nghi ngờ.
3. **Chốt môi trường một lần bằng câu chữ.**
4. **Harness tự hành động thay agent.** Vòng này cho thấy gốc này không vá được bằng luật: mỗi bộ thử mới lại có một link mà luật cũ không lường.

---

## 4. Giải pháp, sau phản biện

### 4.1 Bước kết thúc nêu sự kiện (M3 mới, thay bản bắt trích nguyên văn)

**Vấn đề.** Đề viết "nếu có lỗi thì tạo `loi.csv`". Không có lỗi nên agent không tạo. V2 báo "MISSING loi.csv" dưới tiêu đề "Problems found", trả lại tới 4 lần, và **không bao giờ gọi người soát** ([`agent.py:610`](runs/v2-frozen/harness/bengbeng/agent.py#L610), [`agent.py:615`](runs/v2-frozen/harness/bengbeng/agent.py#L615)).

**Cách làm.** Chia thành hai loại:

| Loại | Ví dụ | Harness làm gì |
|---|---|---|
| Lỗi chắc chắn | JSON hỏng, Excel không mở được | Vẫn là "Problems", vẫn trả lại như V2 |
| Sự kiện | Tệp có tên trong đề mà vắng mặt; tệp nguồn bị đổi, thêm, xóa | Nêu một lần, nói rõ "đúng nếu đề yêu cầu". Agent gọi `finish` lại với cùng trạng thái thì người soát chạy |

Bạn đúng khi nghi ngờ việc trích nguyên văn: trích đúng vẫn có thể hiểu sai, mà lại thêm một trường vào mọi lượt gọi. Bản mới bỏ hẳn phần đó. Nó cũng sửa một câu trong lời nhắc hệ thống, vì câu cũ cấm mọi thay đổi ngoài `/app/output` kể cả khi đề yêu cầu ([`prompts.py:11`](runs/v2-frozen/harness/bengbeng/prompts.py#L11)).

**Bằng chứng** [ĐỌC CODE], model kịch bản, 6 tình huống × 3 kiểu trả lời của người soát × 2 mốc giờ:

| | V2 | V2.1 |
|---|---|---|
| Bài được người soát xem trước khi nhận | 12/36 | **36/36** |
| Số lần `finish` nhiều nhất | 4 | 3 |
| Quên tệp thật, viết bù ở lần 2: người soát có xem bản cuối không | 3/6 | 6/6 |

**Giới hạn.** Nếu agent vẫn nhất quyết báo xong một bài sai, V2.1 nhận sau 2–3 lần thay vì 4. V2 cũng nhận bài đó, chỉ là phần lớn không soát.

**Phạm vi.** Cờ cơ học của V2 không hiện lần nào trong 100 lượt công khai, nên với đề kiểu đó chỉ có một câu lời nhắc thay đổi.

### 4.2 Danh sách: in phần còn lại của trang (M1 mới, gọn hơn)

**Cách làm.** Hàm `crawl` ([`web.py:450`](runs/v2-frozen/harness/bengbeng/box/web.py#L450)) trả đúng những dòng như V2. Sau đó nó in ra kênh thông báo, nguyên văn, mọi thứ trên trang mà nó **không** trả về, tối đa 700 ký tự: "Trang 1/4", `"totalPages": 4`, bảng thứ hai, nút "Xem thêm". Không lọc, không kết luận đủ hay thiếu.

Bản trước dùng 98 dòng mã để chọn manh mối. Bản này dùng khoảng 30 dòng và không chọn gì cả.

| Ba bộ thử, 104 danh sách | Kết quả |
|---|---|
| Dòng trả về giống hệt V2 | 104/104 |
| Request giống hệt V2 | 104/104 |
| V2 đọc thiếu, phần in thêm có tổng thật hoặc địa chỉ dẫn tới dòng thiếu | 43/67; riêng bộ mù 9/14 |
| V2 đọc thiếu mà không in được gì | 1/67, do hàm của V2 tự báo lỗi |
| Độ dài thêm | trung bình 330–420 ký tự |

43/67 là cách đếm máy móc và khắt khe. Nhiều ca còn lại vẫn có dấu hiệu đọc được, như `"has_more": true`.

**Tôi đã thử làm nó im khi danh sách có vẻ đủ, và bỏ ý đó.** Bộ lọc làm 5 danh sách thiếu mất hẳn lời ghi, mà chỉ tiết kiệm khoảng 50 ký tự mỗi danh sách. Lọc cũng chính là phán quyết trá hình.

**Rủi ro.** Agent có thể lấy thừa vì thấy địa chỉ "2025" hay "Kho 2". Chỉ model thật mới trả lời được.

### 4.3 Đọc tài liệu: sửa trình đọc của V2, không thay (M2 mới)

**Tiêu chí cũ sai.** "Giữ mọi từ V2 từng đọc" sẽ giữ luôn chữ đã xóa như thể còn hiệu lực. Tiêu chí mới: *mỗi đoạn chữ xuất hiện đúng trạng thái của nó (thường, đã xóa, bị gạch, ẩn), và phần không đọc thì được nêu tên.*

**Cách làm**, khoảng 30 dòng, chỉ chạm docx và xlsx ([`probe.py:47`](runs/v2-frozen/harness/bengbeng/box/probe.py#L47), [`probe.py:70`](runs/v2-frozen/harness/bengbeng/box/probe.py#L70)): đánh dấu chữ xóa, gạch, ẩn; thêm chú thích, đầu trang, bình luận; ô Excel bị cắt ghi rõ còn bao nhiêu ký tự; nêu cột ẩn; tệp nén và nhị phân được nêu tên thay vì bỏ qua.

| | Dữ kiện | V2: thấy / mất im lặng / đọc sai | V2.1 | Bộ đọc đầy đủ, 146 dòng |
|---|---|---|---|---|
| Bộ 1, 44 tệp | 153 | 104 / 22 / 9 | 110 / 3 / 3 | 131 / 0 / 1 |
| Bộ 2, 16 tệp | 53 | 33 / 14 / 4 | 33 / 11 / 4 | 40 / 9 / 4 |
| **Bộ 3, 16 tệp (mù)** | 71 | 39 / 9 / 4 | **42 / 0 / 0** | 48 / 0 / 0 |

"Mất im lặng" là dữ kiện không hiện ra và cũng không có dấu hiệu nào cho biết bị cắt. Dòng bộ 3 là lần chấm mù; sau khi sửa theo phản biện, V2.1 thấy 43.

Tôi chọn bản gọn. Bộ đầy đủ thấy nhiều hơn chủ yếu nhờ thư, tệp nén và PowerPoint, những thứ agent tự mở được bằng Python một khi biết chúng tồn tại.

### 4.4 Khảo sát web (M5): lùi một bước

Năm cách trên 36 trang giả [ĐỌC CODE]:

| Cách | Đổi trạng thái, 22 trang đã thấy | Đổi trạng thái, **14 trang mù** | Trang quan trọng ở bộ mù: mở / chỉ nêu địa chỉ, trên 41 |
|---|---|---|---|
| V2 | 21 lần, 5 trang | **24 lần, 7 trang** | 40 / 0 |
| M5b của bản trước (mở thử rồi so lại) | 6 lần, 4 trang | **18 lần, 6 trang** | 38 / 2 |
| Chỉ mở mục trong thực đơn, link khác liệt kê | 0 | **4 lần, 2 trang** | 30 / 5 |
| Không tự mở gì ngoài trang gốc | 0 | **0** | 0 / 27 |

Bạn đúng ở cả hai ý: mở thử rồi mới kiểm là quá muộn, và "ít lỗi hơn V2" chưa đủ. **Chỉ cách cuối an toàn theo cấu trúc.** Hai trang mà cách "chỉ thực đơn" vẫn hỏng đều do mở bản ghi trong bảng: link trong dòng là "Để tôi" (nhận ca trực) và "+7 ngày" (gia hạn).

**Quyết định, chia ba phần:**

| Phần | Trạng thái |
|---|---|
| Giờ cho từng trang (6 giây), trang hỏng không kéo theo trang khác, trang gốc vẫn được chờ và gửi lại như V2 | **Vào V2.1** |
| Chỉ mở mục trong thực đơn | Chờ một phép so 0 token trên đề công khai. Người phản biện chỉ ra rằng trang không có thực đơn rõ ràng sẽ không được mở gì |
| Không tự mở gì, đưa cho agent một hàm để tự đi thăm | Chờ thử với model thật, vì chạm 39/100 đề |

[RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.1) coi GET là an toàn và giao trách nhiệm đó cho chủ trang web. Nó cho phép ta khảo sát, nhưng không bảo vệ ta khi trang web làm sai.

### 4.5 Nhận biết môi trường (M4): để sau

Tôi đã dựng bản thử nhận màn hình bằng cách kiểm tra máy chủ hiển thị có đang chạy không, và cho phép vừa màn hình vừa web. Nó chạy đúng trong container ở cả năm tình huống. Nhưng phản biện nêu hai vấn đề thật:

- Lời nhắc màn hình của V2 cấm liên hệ ứng dụng phía sau bằng đường khác. Tự khảo sát địa chỉ web nằm trong đề màn hình có thể phạm đúng điều đó.
- Nếu image nào đó chạy sẵn máy chủ hiển thị, mọi đề tệp sẽ bị gắn thêm công cụ màn hình.

V2 hiện vẫn cho agent dùng `curl` ở đề lai, nên đây là bất tiện, không phải bị chặn. **Hoãn**, chỉ xét lại nếu BTC cho biết có đề lai.

### 4.6 Đề màn hình HTTP

**Thời gian của 11 đề đi đâu** [ĐO THẬT], trung bình 440 giây mỗi đề:

| Phần | Giây mỗi đề | Bớt được không |
|---|---|---|
| Model suy nghĩ và trả lời | 157 | Ít. Câu trả lời trung vị chỉ 275 token |
| Công cụ, chụp ảnh, khảo sát | 130 | Rất ít. Mỗi thao tác tốn khoảng 0,5 giây ở chính dịch vụ |
| Request treo | 74 | **Có, còn khoảng 44** |
| Chờ 429 và giữ nhịp | 70 | Phụ thuộc khóa |
| Người soát | 8 | Không |

Trong đó **44 giây mỗi đề (cao nhất 133) là các lượt `bash` không ghi gì**: đọc token, thử cổng khác, tìm ứng dụng phía sau. Đây là 42 bước, 24 trước lần dùng màn hình đầu tiên và 18 sau đó.

**Việc 1, cắt treo sớm hơn: vào V2.1.** Tính lại đúng cách harness tự chỉnh mốc, trên log thật:

| | Thời gian mất vì treo, mốc 32 giây | Mốc 20 giây | Cắt nhầm câu trả lời tốt |
|---|---|---|---|
| Đêm V2 | 1.163 giây | 780 giây | 6/505 |
| Đêm V1 | 899 giây | 548 giây | 5/541 |

Đã tính cả giá của việc cắt nhầm. Ở đêm V2, 29 câu trả lời ngay sau một lần treo đều xong trong 16 giây, nên không lần gửi lại nào bị cắt oan. Ba đề hết giờ có thêm khoảng 57, 23 và 46 giây. Đủ hay không thì chưa biết. Một người phản biện khuyên bỏ thay đổi này vì chưa đo được; log hai đêm trả lời điều đó.

**Việc 2, ngừng dò cửa sau: cần thử.** Lời nhắc của V2 **đã** nói "dùng gui ngay từ lượt đầu, gọi dịch vụ từ bash không được gì thêm" ([`prompts.py:47`](runs/v2-frozen/harness/bengbeng/prompts.py#L47)) mà 10/11 lượt vẫn dò. Thêm một câu nữa khó ăn thua. Hai phương án đáng thử:
- Lượt đầu chỉ đưa công cụ màn hình, từ lượt hai mới đưa `bash`.
- Đặt câu nhắc ngay cạnh đoạn đề mô tả dịch vụ, thay vì trong lời nhắc hệ thống.

Tôi từng định chặn các lệnh `bash` gọi thẳng dịch vụ. Thử mẫu đó trên log thật thì nó chặn nhầm 5 lệnh có ghi kết quả vào `/app/output`. **Loại.**

**Các ý khác về giao diện**

| Ý | Kết luận |
|---|---|
| Gộp nhiều thao tác mỗi lượt | Có lợi khi model được **huấn luyện** cho việc đó: thành công 48,2 → 55,0, số lần gọi giảm 31%. Chỉ **nhắc** thì số thao tác mỗi lượt gần như không đổi (1,03 → 1,05), và một model tụt từ 50 xuống 34 [PAPER]. Không thêm lời nhắc |
| Hạ mức suy luận | Không tìm được thí nghiệm có đối chứng theo từng bước. Phần chữ sinh ra chỉ chiếm 3% token ở nhóm này, nên đây là chuyện thời gian, không phải token. Giữ `medium` |
| Chụp màn hình nhanh hơn | Bớt 0,4 giây mỗi ảnh, tức chưa tới 15 giây mỗi đề, đổi lấy nguy cơ thấy màn hình cũ. Bỏ |

---

## 5. Ba góc nhìn và cách phân xử

| Góc nhìn | Lập luận mạnh nhất | Phân xử |
|---|---|---|
| Người bảo vệ V2 | Vài lượt chạy thử không chứng minh được bản vá vô hại. 10 lượt sạch vẫn có thể là tỉ lệ hỏng tới 26%, trong khi điểm hòa vốn khoảng 1,3% | **Đúng.** Vì vậy cổng chính không phải là chạy thử, mà là chứng minh đề thường **không thấy khác biệt**: so thẻ khảo sát trên đề công khai với 0 token |
| Người đề xuất | V2 im lặng ở 67/104 danh sách. Đề mới sẽ gặp chuyện này | Đúng về cơ chế, chưa biết tần suất |
| Người tìm lỗi | 20 ca làm bản ghép kém V2, phần lớn tái hiện được bằng mã. "Tôi sẽ không nộp bản này" | **Đúng với bản lúc đó.** Tôi sửa hoặc bỏ các phần liên quan rồi chạy lại toàn bộ |

**Các lỗi phản biện tìm ra và cách xử lý**

| Lỗi | Xử lý |
|---|---|
| Người soát xem bài lúc còn thiếu tệp, rồi không xem bản cuối | Sửa. Dùng cách của người phản biện: sửa ít dòng hơn và tốt hơn cách của tôi |
| Dòng in thêm làm hỏng `script > ket_qua.json` | Chuyển sang kênh thông báo |
| Trang gốc chậm 7 giây làm mất cả khảo sát | Trang gốc không chịu giới hạn 6 giây |
| Trang 2 của danh sách chậm làm mất cả khảo sát | Bọc riêng từng danh sách |
| Thư không khai báo mã chữ bị đọc hỏng | Bỏ trình đọc thư, giữ cách của V2 |
| Chặn `bash` nuốt cả lệnh hợp lệ | Bỏ |
| Tự khảo sát web ở đề màn hình | Hoãn |

Bản V2.1 lõi sau khi sửa: **22/22 kiểm thử container, 44/45 kiểm thử vòng lặp.** Ca còn lại kiểm đúng hành vi "trả lại 4 lần" mà mục 4.1 cố ý bỏ.

**Lưu ý:** cả ba bộ thử nay đều đã mở. Lần sửa sau cùng chưa có bộ mù nào kiểm.

---

## 6. Token và request: 25% đến từ đâu

V2 dùng 20,05 triệu token xác nhận cho 100 đề. Phần gửi vào chiếm 93–97%, nên **số lượt gọi và độ dài ngữ cảnh mới là thứ quyết định, không phải mức suy luận.** Khoảng 41% phần gửi vào của model chính là phần mở đầu lặp lại ở mỗi lượt. [ĐO THẬT]

| Nguồn | Request | Triệu token | Bớt được thật không |
|---|---|---|---|
| Dò cửa sau ở đề màn hình HTTP | 42 | khoảng 0,5 (ước) | Có thể, cần thử model |
| `finish` đầu tiên gửi riêng một lượt | 98 | 1,67 | Không ép. Ép gộp sẽ mất các lần sửa sau khi kiểm (36% ở web) |
| `finish` gửi lại | 27 | 0,60 | Rất ít. Đều do người soát hoặc model, không do cờ cơ học |
| Người soát bị cắt | 17 | 0,33 | Cần phát lại |
| Bị chặn ghi trùng | khoảng 10 | khoảng 0,15 | Hoãn |
| Sửa sau khi có lỗi | 72 | 1,31 | Phần lớn là việc thật |
| Kiểm lại sau khi ghi | 105 | 2,20 | Việc thật |
| Đọc trước lần ghi đầu | 339 | 4,67 | Đa số là việc thật |

- **Bớt được khá chắc:** 3–4%, nếu bỏ được việc dò cửa sau.
- **Trần thực tế:** 8–12%, nếu cả phép gộp `finish` và người soát đều cải thiện.
- **V2.1 lõi:** gần như không đổi token. Mỗi lần đọc danh sách thêm khoảng 100–150 token.
- **265 lần gửi bị từ chối hoặc treo** ứng với 4,56 triệu token chưa rõ có bị tính không. Cần hỏi BTC.

Con số "bớt 1/4 request thì số lượt hết giờ giảm từ 12,2% xuống 8,0%" ở bản trước vẫn đúng như một phép tính, nhưng không có con đường nào thật để đạt tới nó.

---

## 7. Hạn mức request và nhiều đề chạy cùng lúc

Không nghiên cứu lại. Kết luận giữ nguyên: **không đổi bộ giữ nhịp.**

| Bố trí [MÔ PHỎNG] | Lượt hết giờ thêm so với chạy một mình |
|---|---|
| 1 máy, `-n 1` | 0% |
| 1 máy, `-n 2` | 3% |
| 1 máy, `-n 4` | 29% |
| 2 máy, mỗi máy `-n 1` | 4% |
| 3 tiến trình không chung sổ, mỗi tiến trình `-n 1` | 12% |

- **Nhiều đề cùng lúc:** rủi ro lớn nhất nằm ở cách BTC chạy, không ở mã. Lệnh mặc định của kit là `-n 2`. Hướng dẫn nộp cũng đang ghi `-n 2`, nên sửa thành `-n 1` ở [`HUONG_DAN.md:24`](runs/nop_v2/vong2/HUONG_DAN.md#L24) và [`docker/README.md:24`](runs/v2-frozen/docker/README.md#L24).
- **Gateway chậm:** cắt treo sớm ở đề màn hình (mục 4.6) giúp được. Ở đề tệp và web, đổi mốc không có lợi. Gửi đôi request cũng không hơn cắt sớm.
- **Khi giờ còn ít:** V2 đã nhắc model ghi kết quả ở giây 390 và 510, và bỏ người soát sau giây 430. Các lượt thử cũ có điểm lẻ 0,25, 0,42 và 0,49, nên bài dở dang vẫn có thể có điểm. Giữ nguyên.

---

## 8. Người soát

**Giữ người soát của V2.** Chưa có bằng chứng để đổi, và cũng chưa có bằng chứng nó có ích rõ rệt.

| Câu hỏi | Trả lời |
|---|---|
| Vì sao 17/94 lần bị cắt? | Suy luận dùng hết 8.500 token trước khi viết chữ nào. Các lần này có đầu vào dài hơn (trung vị 8,5K so với 5,0K) và mất 57 giây, gấp hơn hai lần bình thường |
| Khi bị cắt thì sao? | V2 kết thúc như chưa soát. Mất giờ và 0,33 triệu token, không làm hỏng bài |
| Tăng giới hạn token? | Không nên. Người soát dừng ở giây 430 và mỗi 1.000 token thêm mất khoảng 7 giây |
| Ý đáng thử | Tắt suy luận ẩn, bắt viết danh sách kiểm ngắn có kết luận ở dòng đầu. Bị cắt thì vẫn dùng được phần đã viết. Không tìm được nghiên cứu đo đúng tình huống này |
| Giảm lỗi chung của agent và người soát | V2.1 cho người soát thấy sự kiện trung tính và phần tài liệu bị cắt. Nếu cả hai cùng hiểu sai đề thì không cơ chế nào ở đây chặn chắc |

**Phân biệt các mức kiểm:**

| Mức | Ai kiểm ở V2.1 |
|---|---|
| Có tệp kết quả | Mã, nêu sự kiện |
| Đúng định dạng | Mã, lỗi chắc chắn |
| Không đổi ngoài yêu cầu | Mã nêu tệp bị đổi; agent và người soát phán xét |
| Đúng nội dung | Người soát |
| Trạng thái ứng dụng web đúng | Chỉ thấy lệnh đã gửi, **chưa đọc lại trạng thái**. Hoãn, vì cách đọc lại khác nhau ở mỗi trang |
| Đủ mục tiêu | Người soát, đối chiếu với đề |

---

## 9. Kế hoạch kiểm chứng, cổng và điểm dừng

### 9.1 Phép thử rẻ hơn: phát lại một điểm quyết định

Thay vì chạy cả đề (trung bình 246 nghìn token kể cả phần chưa rõ), dựng lại đúng tình huống rồi hỏi V Pro **một lượt**, tốn 5–15 nghìn token. Ví dụ: đưa danh sách 10/41 dòng kèm phần còn lại của trang, xem nó có đi lấy tiếp không. Cách này dùng để **loại ý tồi**, không dùng để dự báo điểm. Một paper cảnh báo rằng khớp từng bước có thể là thước đo tồi cho thành công cả lượt [PAPER].

### 9.2 Ngân sách

Chưa khoản nào được duyệt.

| Bước | Token | Trả lời câu hỏi | Đạt khi |
|---|---|---|---|
| **A.** So thẻ khảo sát V2 và V2.1 trên môi trường của 100 đề công khai. Không gọi model, script chỉ in số đếm | **0** | V2.1 có đổi gì ở đề thường không | Đề không có docx, xlsx, tệp nén: giống hệt. Còn lại: không mất chữ nào, dài thêm không quá 20% |
| **B.** Ba lượt chạy trọn vẹn trên đề tự tạo: tệp, web, màn hình HTTP | khoảng 0,8M | Bản mới có vỡ không | Cả ba kết thúc bình thường và đúng |
| **C.** Đề màn hình HTTP, ba lượt đầu: V2 và hai phương án bỏ dò, 6 mẫu mỗi bản | khoảng 0,3M | Có bỏ được 44 giây dò không | Tỉ lệ dò giảm ít nhất một nửa |
| **D.** Điểm quyết định ở danh sách: 14 ca thiếu và 10 ca đủ | khoảng 0,6M | V Pro có dùng phần in thêm đúng cách không | Lấy tiếp nhiều hơn V2 ở ca thiếu; lấy thừa không quá 1/10 ở ca đủ |
| E. Phát lại người soát trên 61 trạng thái biết đáp án, hai lời nhắc | 1,3–1,6M | Lời nhắc mới có tốt hơn không | Không quá 1 lần báo nhầm trên bài đúng |

- **Tối thiểu: A + B, khoảng 1 triệu.** Không có B thì không nên nộp V2.1.
- **Khuyến nghị: A + B + C + D, khoảng 2 triệu.**
- E để riêng, chỉ làm nếu còn ngân sách.
- Nhiều tiền hơn không giúp nhiều. Muốn chứng minh tỉ lệ làm hỏng dưới 1,3% cần khoảng 230 lượt sạch, tức gần 50 triệu token.

Bước A đụng tới môi trường đề công khai nên cần bạn đồng ý, dù không gọi model và không đọc nội dung.

### 9.3 Điểm dừng

Nộp V2.1 khi A và B đạt, kiểm thử cũ chỉ lệch ca đã biết, và mọi việc xong trước **22:00 ngày 28/12**. Mỗi nhóm thay đổi là một commit riêng.

Dừng và nộp V2 nếu gặp một trong các điều sau:

- Bước A có đề khác V2 mà không giải thích được.
- Một lượt ở bước B bị vỡ hoặc hết giờ vì lý do V2 không gặp.
- Một nhóm hỏng cổng, sửa một lần vẫn hỏng: bỏ nhóm đó. Còn dưới hai nhóm thì nộp V2.
- Không có token cho bước B.

---

## 10. Bảng quyết định

### Giữ nguyên

| Phần | Lý do | Tin cậy |
|---|---|---|
| Kiến trúc: khảo sát, một vòng lặp, một người soát | Không lỗi nào đo được có gốc ở đây | Cao |
| Bộ giữ nhịp, các mốc giờ, rút lịch sử | Phương án khác không hơn rõ | Khá |
| V Pro, mức `medium` | Phần sinh ra chỉ 3–7% token | Khá |
| Người soát của V2 | Chưa có bằng chứng để đổi | Trung bình |
| Đọc PDF, cách ghi web, chờ màn hình | Đang tốt ở đề công khai | Cao |

### Nên triển khai ngay (vào V2.1, vẫn phải qua cổng mục 9)

| Đề xuất | Lợi ích | Rủi ro | Tin cậy | Kiểm chứng | Quay lui |
|---|---|---|---|---|---|
| Kết thúc bằng sự kiện (12 dòng) | Đề có tệp tùy điều kiện, sửa tại chỗ được soát thay vì bị thúc sửa | Bài sai cố chấp được nhận sớm hơn 1–2 lượt; một câu lời nhắc chạm mọi đề | Cao về mã, trung bình về hành vi | Bảng 36 tình huống, bước B | Bỏ commit |
| In phần còn lại của danh sách (33 dòng) | Hết cảnh thiếu mà không ai biết | Agent lấy thừa | Cao về mã, chưa biết về hành vi | 104 danh sách, bước D | Đổi lại tên hàm cũ |
| docx, Excel đánh dấu xóa, cắt (31 dòng) | Hết đọc sai số đã xóa | Thẻ khảo sát dài hơn chút | Khá, đạt bộ mù | Bước A | Bỏ commit |
| Cắt treo 20 giây ở đề màn hình (1 dòng) | Thêm khoảng 30 giây mỗi đề | Cắt nhầm khoảng 1% câu trả lời, phải gửi lại | Khá, đúng ở cả hai đêm | Log hai đêm, bước B | Đổi lại một số |
| Giờ từng trang khi khảo sát (41 dòng) | Một trang treo không làm mất cả thẻ | Trang cần 6–30 giây chỉ được nêu tên | Khá | 36 trang giả, bước A | Bỏ commit |

### Cần thử nghiệm thêm

| Đề xuất | Lợi ích | Rủi ro | Tin cậy | Phép thử | Quay lui |
|---|---|---|---|---|---|
| Lượt đầu đề màn hình chỉ có công cụ màn hình | Tới 44 giây mỗi đề, bớt khoảng 3% request | Model bối rối khi thiếu `bash` một lượt | Trung bình | Bước C | Một cờ bật tắt |
| Khảo sát chỉ mở thực đơn | Đổi trạng thái 24 → 4 lần ở bộ mù | Mất trang ở site không có thực đơn rõ | Trung bình | Bước A, đếm số trang | Bỏ commit |
| Không tự mở link nào | An toàn theo cấu trúc | Thêm khoảng 1 lượt ở 39% số đề | Thấp về hiệu quả | Vài cặp đề web với model thật | Một cờ bật tắt |
| Người soát viết danh sách kiểm ngắn | Bớt 18% lượt soát câm | Báo nhầm bài đúng | Thấp | Bước E | Giữ lời nhắc cũ |

### Hoãn tới phiên bản sau

| Đề xuất | Lý do hoãn |
|---|---|
| Vừa màn hình vừa web (M4) | Có thể phạm lời dặn "chỉ làm qua màn hình"; chưa thấy đề nào như vậy |
| Gộp bước kiểm cuối với `finish` | Tiết kiệm tới 8% token nhưng chạm mọi đề, có thể mất các lần sửa cuối |
| Ghi trùng thì trả lại câu trả lời cũ thay vì báo lỗi | Chỉ khoảng 0,7% token |
| Đọc lại trạng thái web sau khi ghi | Mỗi trang một kiểu |
| Bộ đọc thư, PowerPoint, tệp nén | Không có ở đề công khai; agent tự mở được |
| Đa mô hình | Chưa thấy lợi ích cụ thể nào |

### Loại bỏ

| Ý tưởng | Vì sao |
|---|---|
| Bộ đọc danh sách tự đi hết các trang | Hỏng hai bộ mù liên tiếp: thiếu im lặng 9/50 rồi 7/30, có ca tự bấm "Duyệt" |
| Bắt agent trích nguyên văn đề khi kết thúc | Trích đúng vẫn hiểu sai; bản không trích đạt kết quả ngang bằng |
| M5b cũ: mở thử một link rồi so lại | 18 lần đổi trạng thái ở bộ mù |
| Chặn lệnh `bash` theo mẫu | Chặn nhầm 5 lệnh ghi kết quả thật |
| Dòng quan sát chỉ hiện khi cần | Làm mất dấu hiệu, tiết kiệm không đáng kể |
| Chụp màn hình nhanh hơn | Chưa tới 15 giây mỗi đề |
| Phát hiện bế tắc, bảng mục tiêu, bộ nhớ có cấu trúc | 1/100 lượt lặp; chưa lượt nào chạm cửa sổ ngữ cảnh |
| Tự học nhịp request | Hơn chủ yếu nhờ giành phần của máy khác |
| Nhắc model gộp nhiều thao tác hơn | Paper: nhắc suông gần như vô tác dụng, có model tụt mạnh |

---

## 11. Chưa kết luận được

| Câu hỏi | Vì sao | Phép thử |
|---|---|---|
| Các dạng làm V2 hỏng gặp bao nhiêu ở Private | Đề ẩn | Không có |
| V Pro dùng thông tin mới ra sao | Cần model thật | Bước B, D |
| Độ ổn định 3/3 | Từ khi có người soát, 21/23 lượt thử có chấm đạt điểm tối đa, nhưng khác phiên bản và khác đề. Một trong hai lượt hỏng là do trần token đặt tay | 8 đề × 3 lượt, khoảng 5M. Chưa đáng |
| Người soát giúp bao nhiêu | Mẫu cũ chỉ có 4 bài sai khác nhau | Bước E |
| 5,9 điểm mất ở đâu | Không có điểm từng đề. Ba lượt hết giờ giải thích tối đa 3 điểm nếu mỗi đề 1 điểm | Hỏi BTC |

**Câu hỏi cho BTC, theo mức ảnh hưởng**

1. Vòng 2 chạy song song bao nhiêu đề? Ba lượt nối tiếp hay cùng lúc?
2. Dùng khóa của đội hay khóa riêng, hạn mức mỗi phút bao nhiêu?
3. Request bị từ chối hoặc treo có tính vào hiệu quả token không? Công thức là gì?
4. Chấm đúng/sai hay từng phần? "Ổn định" có đòi đúng cả ba lượt không?
5. Harness có được tự mở trang web của đề bằng GET để khảo sát không?
6. Đề màn hình kèm địa chỉ web thì có được dùng web trực tiếp không?

Trang công khai của cuộc thi hiện chỉ có màn hình đăng nhập, nên tôi không kiểm được có thông báo mới sau 22/12 hay không.

**Giới hạn của báo cáo**

- Ba bộ thử đều do agent viết, bộ 1 và 2 cùng một tác giả. Chúng khó hơn đề công khai và không dùng để dự báo điểm.
- Bản V2.1 lõi được sửa sau khi đã mở cả ba bộ.
- Phần màn hình chỉ thử trên một cảnh tự tạo.

---

## Phụ lục A. Số liệu V1 và V2

Điểm do chủ dự án báo; phần còn lại từ log.

| | V1 | V2 |
|---|---|---|
| Điểm công khai | 86,6 | 94,1 |
| Xong / hết giờ | 88 / 12 | 97 / 3 |
| Song song | `-n 2` | `-n 1` |
| Token xác nhận / chưa rõ | 19,13M / 1,89M | 20,05M / 4,56M |
| Số lần 429 | 78 | 203 (đồng đội dùng chung khóa) |
| Giây mỗi đề, trung bình / trung vị | 270 / 225 | 228 / 173 |

| Loại đề ở V2 | Số đề | Hết giờ | Request mỗi đề (model chính) | Nghìn token mỗi đề (model chính) |
|---|---|---|---|---|
| Tệp | 38 | 0 | 6,9 | 116 |
| Web | 39 | 0 | 11,6 | 210 |
| Màn hình HTTP | 11 | 3 | 29,5 | 366 |
| Màn hình X11 | 12 | 0 | 15,0 | 167 |

- **Vì sao tăng 7,5 điểm:** chưa tách được. Mã, `-n` và tình trạng gateway đổi cùng lúc.
- **Hạn mức thật của khóa:** không suy ra được từ hai đêm này, vì có tải của đồng đội.
- **Quỹ token:** hai lượt công khai đã dùng 39,2 triệu xác nhận trên 150 triệu. Nếu Private dùng khóa đội với 100 đề × 3 lượt thì cần 60–74 triệu. Phần đồng đội đã dùng chưa biết, nên hỏi trước khi duyệt thêm.

## Phụ lục B. Mười ba lỗi G1–G13

Tất cả đã tái hiện trên mã đóng băng với dữ liệu giả.

| # | Chỗ trong mã V2 | Trạng thái ở V2.1 |
|---|---|---|
| G1 tệp có điều kiện | [`agent.py:610`](runs/v2-frozen/harness/bengbeng/agent.py#L610) | Sửa |
| G2 sửa tại chỗ | [`prompts.py:11`](runs/v2-frozen/harness/bengbeng/prompts.py#L11), [`probe.py:222`](runs/v2-frozen/harness/bengbeng/box/probe.py#L222) | Sửa |
| G3 phân trang lạ | [`web.py:450`](runs/v2-frozen/harness/bengbeng/box/web.py#L450) | Báo phần còn lại, agent tự lấy |
| G4 vừa màn hình vừa web | [`probe.py:185`](runs/v2-frozen/harness/bengbeng/box/probe.py#L185), [`probe.py:191`](runs/v2-frozen/harness/bengbeng/box/probe.py#L191) | Hoãn |
| G5 docx, ô Excel | [`probe.py:47`](runs/v2-frozen/harness/bengbeng/box/probe.py#L47) | Sửa; số "Điều" tự đánh chỉ được báo là không hiện |
| G6 trang treo | [`web.py:575`](runs/v2-frozen/harness/bengbeng/box/web.py#L575) | Sửa |
| G7 link đổi trạng thái | [`web.py:571`](runs/v2-frozen/harness/bengbeng/box/web.py#L571), [`web.py:607`](runs/v2-frozen/harness/bengbeng/box/web.py#L607) | **Chưa sửa**, chờ bước A |
| G8 người soát mù định dạng | [`probe.py:222`](runs/v2-frozen/harness/bengbeng/box/probe.py#L222) | Chưa sửa |
| G9 trang vẽ bằng script | [`web.py:575`](runs/v2-frozen/harness/bengbeng/box/web.py#L575) | Chưa sửa; agent thấy trang rỗng |
| G10 hai vai trò đăng nhập | [`web.py:373`](runs/v2-frozen/harness/bengbeng/box/web.py#L373) | Không làm; agent dùng được hai phiên `curl` |
| G11 câu soát lạ | [`agent.py:585`](runs/v2-frozen/harness/bengbeng/agent.py#L585) | Chờ bước E |
| G12 nhiều bảng trên một trang | [`web.py:450`](runs/v2-frozen/harness/bengbeng/box/web.py#L450) | Báo bảng chưa lấy |
| G13 kho tệp rất lớn | [`probe.py:92`](runs/v2-frozen/harness/bengbeng/box/probe.py#L92) | Không làm |

## Phụ lục C. Nguồn ngoài có ảnh hưởng tới quyết định

"Nguyên văn": đã thấy câu hoặc bảng gốc. "Qua tóm tắt": số do công cụ đọc trang trích lại. Mọi số đo trên model và bộ đề khác, không dùng để dự báo điểm VNPT.

| Nguồn | Dùng cho quyết định nào | Mức kiểm |
|---|---|---|
| [2612.12163](https://arxiv.org/abs/2612.12163) When to Look Again | Không nhắc suông model gộp thao tác. Phần nhắc suông đo trên 50 đề, mỗi điều kiện một lượt | Nguyên văn |
| [2504.14603](https://arxiv.org/html/2504.14603v2) UFO2 | Gộp thao tác giảm bước, tỉ lệ thành công gần như giữ nguyên; cần kiểm trạng thái từng nút, thứ ta không có | Qua tóm tắt |
| [2602.22190](https://arxiv.org/html/2602.22190v1) GUI-Libra | Khớp từng bước có thể là thước đo tồi cho cả lượt; chỉ dùng phát lại để loại ý tồi | Nguyên văn |
| [RFC 9110, 9.2.1](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.1) | GET an toàn theo định nghĩa, trách nhiệm thuộc chủ trang | Qua tóm tắt |
| [2512.12692](https://arxiv.org/html/2512.12692v1) WebOperator | Agent khác cũng coi link là an toàn; GET đổi trạng thái sẽ lọt | Qua tóm tắt |
| [2606.07810](https://arxiv.org/html/2606.07810) SLMJury | Giới hạn token quá nhỏ làm giám khảo không ra kết luận | Qua tóm tắt |
| [2611.20595](https://arxiv.org/abs/2611.20595) Invariant-Aware Harness | Lời nhắc cẩn thận chung chung gần như vô ích (74,0% và 73,3% câu trả lời sai) | Một phần nguyên văn |
| [2610.30284](https://arxiv.org/abs/2610.30284) SWE-Verifier | Kiểm mọi bước không hơn, chi phí gấp 3,35 lần | Nguyên văn |
| [2610.34577](https://arxiv.org/abs/2610.34577) Rethinking Verification | Giữ người soát trong ngữ cảnh mới (+5,9 tới +9,5 điểm trên Terminal-Bench) | Nguyên văn |
| [2610.22466](https://arxiv.org/abs/2610.22466) Harness-Delta | Trung bình 54% mức tăng khi tối ưu harness là khớp quá mức | Nguyên văn |
| [2604.12147](https://arxiv.org/abs/2604.12147) From Plan to Action | Kế hoạch kém hại hơn không có kế hoạch | Nguyên văn |
| [2611.19275](https://arxiv.org/abs/2611.19275) Beyond Clumsy Tool Calling | Can thiệp chống lặp gần như không đổi kết quả | Nguyên văn phần tóm tắt |

**Tìm mà không thấy:** thí nghiệm đổi mức suy luận theo từng bước cho agent giao diện; so người soát viết danh sách ngắn với suy luận ẩn bị cắt; nghiên cứu về thiệt hại do agent tự mở link GET.

## Phụ lục D. Mã thử

Hai tệp nén trong `runs/luu-nghien-cuu-24-12/`. Đã rà không có khóa.

| Tệp | Nội dung chính |
|---|---|
| `scratchpad-phien-truoc.zip` | Bản thử p0–p5, bộ giữ kín 1 và 2, mô phỏng hạn mức |
| `scratchpad-phien-3.zip` | `mkcore.py` dựng V2.1 lõi từ mã đóng băng, bật tắt được từng nhóm; `v21/core`; bộ thử 3; script chấm; các ca của người tìm lỗi |
