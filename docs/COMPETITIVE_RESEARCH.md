# COMPETITIVE_RESEARCH — Kỹ thuật agent có giá trị cạnh tranh cho Track 2

> Cập nhật 2026-12-22, Phase 1.5. Chưa gọi API VNPT, chưa chạy đề nào.
> Chỉ ghi phần **mới** so với `archive/phase0/RESEARCH.md`. Mã `[Px]`, `[Bx]`, `[Gx]` là nguồn cũ trong `archive/phase0/REFERENCES.md`; mã `[Rx]` là nguồn mới, liệt kê ở §9.
> Nhãn: CONFIRMED (tài liệu BTC), OBSERVED (tự đo trên kit hoặc đọc trong mã), PAPER (số liệu của tác giả, chưa tự kiểm chứng), HYPOTHESIS (suy ra cho Track 2, phải đo).
> **Mọi số PAPER đến từ model khác, đa số là model lớn và tác vụ tiếng Anh. Không số nào dự báo điểm của model VNPT.**

## 1. Tám phát hiện đáng giá nhất

| # | Phát hiện | Bằng chứng | Ý nghĩa cho Track 2 |
|---|---|---|---|
| F1 | **Tính nhất quán do harness tạo ra, độ phủ do model tạo ra.** Hai đội CAR-bench cùng đúng 57/90 lượt, nhưng Pass³ là 60% và 50%, vì mức nhất quán khác nhau (92,5% và 73,9%) | PAPER [R1], điểm do ban tổ chức CAR-bench chấm | Cách tính Pass³ trùng với "đúng cả 3 lượt" của vòng 2 |
| F2 | **Đưa luật vào mã thì ổn định hơn để LLM tự kết luận.** Độ chính xác từ 1 lượt sang 10 lượt chỉ giảm 1,3 điểm, trong khi các cách prompt giảm 6,8–8,9 điểm | PAPER [R2]; cùng hướng: [R1], [R3], [R4], [R5] | 77/100 đề có luật, 65 đề kèm PDF quy chế (OBSERVED, §4.1) |
| F3 | **Đọc tài liệu dài trong một lượt thì sụp.** Một model rơi từ 87,9 xuống 27,9 F1 khi tài liệu vượt 50 trang; hệ thống chia nhỏ giữ 94,4 | PAPER [R6]. Lưu ý: tác giả là hãng bán chính hệ thống 94,4 đó | 11 đề có 58–133 trang scan |
| F4 | **Đọc lại bằng cùng một cách không bắt được lỗi hệ thống.** Model trả cùng một giá trị sai ở mọi lần đọc. Độ tự tin do model tự khai cũng yếu (AUROC 0,54–0,74) | PAPER [R7], [R8], [R9] | Lần đọc thứ hai phải khác về cấu trúc: model khác, ảnh cắt khác, hoặc ràng buộc số học |
| F5 | **Viết thao tác GUI thành chương trình tốt hơn phát từng cú bấm.** Thêm 6,1 điểm và bớt 14,8% bước so với GUI + CLI gộp lô | PAPER [R10]; cùng hướng: [R11], [R12] | 23 đề GUI, giới hạn 600 giây |
| F6 | **Lỗi ở bước ghi quyết định thất bại; lỗi ở bước đọc hầu như không.** Mỗi sai lệch ở bước ghi làm giảm tỷ lệ thành công (odds) tới 92–96% | PAPER [R13]; [R14] ghi nhận agent không gỡ được lỗi tool rồi vẫn đi tiếp | 25 đề có thao tác khó đảo ngược, 29 đề chưa rõ |
| F7 | **Token của vòng lặp tăng theo bình phương số bước.** Với số bước ước tính trong catalog, vòng lặp đơn tốn 380–730 nghìn token mỗi đề | Tính toán, giả định ở `TOKEN_STRATEGY.md` §1 | Ước lượng 100 nghìn token của Phase 1 quá lạc quan |
| F8 | **Cắt lịch sử không chắc tiết kiệm.** Cùng một cách che kết quả cũ: tiết kiệm 19–36% khi không có giá cache, nhưng đắt thêm 38–116% khi token cache rẻ bằng 1/10 | PAPER [R15] | Phải biết BTC đếm token cache thế nào trước khi chọn cách nén |

## 2. Harness terminal và tác vụ dài

| Hệ thống | Vòng lặp, tool | Trạng thái và ngữ cảnh | Phục hồi, xác minh | Điểm yếu với Track 2 | Lấy gì |
|---|---|---|---|---|---|
| **Terminus-2** [R16], Harbor 0.27.0 (OBSERVED, đọc mã) | Một tool duy nhất là tmux; lệnh nằm trong văn bản JSON hoặc XML | Đầu ra cắt giữa ở 10.000 byte. Còn dưới 8.000 token trống thì tóm tắt, mỗi lần tóm tắt là **ba lời gọi model** | Hỏi lại "chắc chưa" một lần trước khi kết thúc | Không có đường nhìn ảnh; với cửa sổ 64K, ba lời gọi tóm tắt ăn vào 600 giây | Chỉ làm mốc so sánh B0 |
| **Terminus-KIRA** [R17] (OBSERVED, đọc mã) | Tool native: chạy lệnh, đọc ảnh, báo xong | Đầu ra 30 KB. Ảnh được đọc trong **lời gọi riêng**, vòng chính chỉ nhận chữ | Dấu mốc `echo` để biết lệnh xong sớm; checklist kèm nguyên văn đề trước khi kết thúc | Mỗi lần chỉ một ảnh; checklist do LLM tự trả lời | Lời gọi ảnh tách riêng; dấu mốc kết thúc lệnh; nhắc lại nguyên văn đề ở cuối |
| **mini-swe-agent** [G3] (OBSERVED, đọc mã) | Khoảng 200 dòng, một hành động shell | Giữ lịch sử tuyến tính; có giới hạn bước, chi phí, **thời gian**; lưu quỹ đạo sau mỗi bước | Dừng sau 3 lỗi định dạng liên tiếp | Không có ảnh, không có cổng ghi | Khung cho B1; lưu quỹ đạo trong khối `finally` |
| **OpenHands SDK** [G7] (OBSERVED, đọc mã) | Sự kiện có kiểu | Tóm tắt bằng LLM, luôn giữ các sự kiện đầu | Phát hiện kẹt: lặp cùng hành động và kết quả 4 lần, lặp lỗi 3 lần, tự nói 3 lần | Nặng, nhiều phụ thuộc | Ngưỡng phát hiện kẹt, viết lại khoảng 30 dòng |
| **Aider** [R18] (OBSERVED, đọc mã) | Sửa file theo khối tìm–thay | Bản đồ kho mã | Chạy lint hoặc test, đưa lỗi thật trở lại, tối đa **3 vòng** | Chỉ dành cho sửa mã | Phản hồi phải đến từ công cụ và có giới hạn số vòng |
| **AHE** [P14] | Tiến hóa harness | Bộ nhớ dài hạn | Middleware | Cần rất nhiều lượt chạy | Đã rút ra ở Phase 0: lợi ích nằm ở tool và middleware, không ở prompt |

Hai lưu ý khi đọc bảng xếp hạng:

- [R19] kiểm tra Terminal-Bench 2.0 và SWE-bench: hồ sơ công khai không đủ để kết luận lợi thế của một harness là do harness hay do cặp harness–model. Không chọn kiến trúc theo thứ hạng.
- [R20]: trên 50% lượt thất bại của Terminal-Bench 2.1 là hết giờ; nới giờ xóa được khoảng cách 20 điểm giữa hai harness. Với trần 600 giây, **tốc độ là một phần của độ chính xác**.

## 3. Computer use và web

**Chương trình thay cho từng cú bấm.** Ở [R10], mỗi lượt model viết một đoạn chương trình có điều kiện và vòng lặp; chương trình gọi thao tác GUI. Cấu hình đầy đủ tăng 19,6 điểm và giảm 53% số bước so với GUI gộp lô. Phần đáng tin hơn cho ta là so sánh hẹp: cùng quyền truy cập, chỉ đổi sang chương trình, được 6,1 điểm và bớt 14,8% bước. [R11] (Qwen-UI-Agent) cũng gộp hơn 40% thao tác.

**Chụp ảnh khi cần, không chụp sau mỗi cú bấm.** Để model tự quyết lúc chụp làm tăng tỷ lệ trúng cache 10,5–14,4 điểm ở hai model mà không giảm điểm [R10].

**Hướng dẫn dùng tool ngắn giúp giảm lỗi tham số** từ 17,37% xuống 1,36% [R12]. Đây là khoản rẻ nhất nên thử.

**Web qua HTTP.** Trên WebArena, agent gọi API đạt 29,2%, agent trình duyệt 14,8%, kết hợp 38,9% [R21] (model đời cũ). Bộ đề của ta có 39 đề web làm được bằng HTTP với cookie sẵn, nên không cần trình duyệt làm đường chính. Quyền gọi thẳng HTTP vẫn là câu hỏi N4.

**Không áp dụng được:** cây accessibility như [R12] (chưa biết container có AT-SPI không, và đề desktop chỉ cho API màn hình); mọi cách cần huấn luyện như [R11], UltraCUA.

**Nhận biết trạng thái sau thao tác** (HYPOTHESIS, chưa có paper đo riêng): ImageMagick có sẵn trong container, nên harness có thể so ảnh trước và sau để trả lời "màn hình có đổi không" mà không tốn token. Không đổi thì không được bấm lại mù; phải chụp và nhìn.

## 4. Văn bản, ảnh và luật

### 4.1 Số đo mới trên kit (OBSERVED)

| Câu hỏi | Kết quả | Hệ quả |
|---|---|---|
| Bản scan nét đến đâu? | 936 trang đều nhúng ảnh. DPI: p10, trung vị và p90 đều là **96**, cao nhất 144. Cạnh dài trung vị 840 px; chỉ 10 trang từ 1.100 px trở lên | Không có chi tiết ẩn để "phóng to ra". Render 150 DPI tốn 2,4 lần token mà không thêm thông tin; nên lấy đúng ảnh gốc |
| Đọc cả tài liệu tốn bao nhiêu? | 133 trang: khoảng 29 nghìn token ở cỡ gốc, 118 nghìn nếu phóng đôi | Ảnh rẻ. Phóng đôi toàn bộ thì vượt cửa sổ 64K, phải chia lô |
| Bao nhiêu đề có luật? | 77 đề nhắc tới quy chế, quy định hoặc quy trình; 65 đề có PDF quy chế đi kèm | "Luật thành mã" là cơ chế có diện áp dụng rộng nhất |

[R22] đo trên tài liệu tiếng Anh: giới hạn cạnh dài 512 px làm mất 21 điểm, 1.024 px chỉ mất 2,4 điểm so với 144 DPI. Bản scan của ta (840 px) nằm giữa hai mốc này, nên lỗi đọc chữ nhỏ là rủi ro thật.

### 4.2 Đọc tiếng Việt

- Chữ in: trên SEA-Vision, Qwen3-VL-32B có sai số NED 0,107 với tiếng Việt và 0,133 với tiếng Anh [R23]. Đọc chữ in tiếng Việt không kém tiếng Anh.
- Hỏi đáp dựa trên chữ trong ảnh: cùng model chỉ đạt 28,8% tiếng Việt, 71,7% tiếng Anh [R23]. **Tách việc đọc khỏi việc suy luận**: trước hết chép ra dữ liệu, sau đó mới xử lý bằng mã.
- Khoảng cách giữa các model rất rộng: tỷ lệ sai ký tự tiếng Việt từ 4,1% đến trên 200% [R24]. Không đoán được model VNPT ở đâu; phải đo.
- Không tìm thấy benchmark công khai cho chữ viết tay tiếng Việt trên biểu mẫu hành chính.

### 4.3 Dấu tích, chữ ký, con dấu, dòng hủy

CheckboxQA [R25]: người đạt 97,5; model tốt nhất 83,2; model nhỏ xuống tới 40,4. Lỗi điển hình: gán dấu tích cho nhầm dòng, đoán theo chữ thay vì nhìn ô, không loại ô trống. Cách giảm (HYPOTHESIS): hỏi từng ô kèm nhãn chữ bên cạnh, cho phép trả lời "không rõ", cắt riêng vùng có ô.
Không tìm thấy benchmark tương đương cho con dấu và dòng gạch hủy. Đây là khoảng trống, phải tự tạo trang thử.

### 4.4 Kiểm chứng kết quả đọc

| Cách | Bằng chứng | Kết luận |
|---|---|---|
| Model tự khai độ chắc chắn | AUROC 0,54–0,74 [R7]; 0,69 [R8] | **Không dùng làm cổng** |
| Đọc lại 5 lần cùng prompt | 0,744 [R8]; không hơn đọc một lần [R7] | Không dùng |
| Hai cách đọc khác cấu trúc: hỏi theo từng trường, và quét cả trang | 0,928 [R8] | Đáng thử, tốn 2 lời gọi |
| Kiểm tra số học, định dạng, model thứ hai | Kết hợp nhiều kênh đạt 0,90–0,99 [R7] | **Ưu tiên**: tổng dòng, mã trùng, ngày hợp lệ không tốn token |

[R9] (265.000 mẫu): mức đồng thuận chỉ dự báo yếu độ đúng (ρ 0,20–0,59).

Số học của tài liệu dài: nếu mỗi trang đọc đúng 99% và mọi trang đều cần đúng, xác suất sạch cả 133 trang là 26%; ở 99,9% là 88%. Vì vậy phải đo **lỗi theo trường**, không đo "đọc có vẻ ổn".

## 5. Suy luận, lập kế hoạch, luật

- **Bài học CAR-bench** [R1]: model chỉ viết chương trình Python; chương trình gọi nhiều tool rồi mới quay lại model. Trung vị 2 lời gọi model mỗi đề, 113 nghìn token mỗi lượt so với 342 nghìn của đội nhì. Đội này viết sẵn luật bằng tay. **Ta không được làm vậy**: luật của Track 2 đổi theo từng đề, viết sẵn là cài lời giải.
- **Cách hợp lệ là biên dịch luật lúc chạy.** [R3] biên dịch chính sách đi kèm từng cuộc hội thoại thành luật máy kiểm được. Với Track 2, model đọc quy chế của chính đề đó rồi viết `rules.py` trong container, mỗi luật kèm số điều khoản.
- **Biên dịch ngây thơ thất bại.** Phải bỏ hoặc sửa 13–37% luật ứng viên; một bộ luật chặn nhầm 95,9% thao tác hợp lệ [R4]. Vì vậy `rules.py` phải chạy thử trên chính dữ liệu của đề: đếm số bản ghi mỗi luật tác động, xem mẫu, rồi mới dùng.
- **Dẫn dắt từng bước làm hại model yếu.** Văn bản luật dạng mã không gây hại đáng kể và tăng tới 16 điểm, nhưng cơ chế bắt model đi theo từng khung làm model yếu mất 14–26 điểm [R5]. Đây là cảnh báo chính cho kiến trúc quá phức tạp.
- **Suy luận sâu khi nào:** đọc luật và viết `rules.py`; giải mâu thuẫn. **Mã xác định khi nào:** tính toán, đối chiếu, lọc, xếp hạng, ghi file, kiểm tra. **Không cần suy luận:** chép dữ liệu từ ảnh.

## 6. Ổn định qua ba lượt

- Agent S3 với GPT-5 trên OSWorld: đúng ít nhất 1 trong 10 lượt là 78%, đúng cả 10 lượt chỉ 36% [R26].
- **Temperature 0 không phải thuốc chung**: OpenCUA và UI-TARS tăng Pass³ (0,125→0,180 và 0,152→0,205), Qwen lại giảm (0,222→0,166) [R26]. Phải đo trên từng model VNPT.
- Làm rõ tiêu chí thành công trước khi chạy giúp mọi model [R26]. Bản hợp lệ cho ta: từ đề bài, rút danh sách tiêu chí trước khi làm. Bản của paper dùng thông tin từ bộ chấm, **bị cấm**.
- Rút kế hoạch từ lượt chạy trước để dùng lại cũng tăng Pass³ [R26], nhưng lưu kế hoạch của từng đề là cài sẵn lời giải, **bị cấm**.
- [R27]: phân hạng agent bằng vài lượt chạy là không đáng tin; cần hàng chục tới hơn trăm lượt. Hệ quả cho thí nghiệm ở `EXPERIMENT_MATRIX.md` §1.

**Ưu tiên theo điểm.** Giả sử điểm = 0,7p + 0,2p³ (công thức thật là câu hỏi Q-C2): tăng p từ 0,9 lên 1,0 được 0,124 điểm, từ 0,1 lên 0,2 chỉ được 0,071. Làm cho đề gần đúng trở nên chắc đúng có lợi hơn 1,7 lần so với cứu đề gần như vô vọng.

## 7. Đáng và không đáng áp dụng

| Đáng áp dụng, theo thứ tự | Điều kiện giữ lại |
|---|---|
| 1. Đọc trang theo lô nhỏ, lời gọi tách riêng, kết quả ghi vào file kèm số trang | X3, X10 |
| 2. Một lượt model = một chương trình (nhiều lệnh, có điều kiện) | X9: giảm từ 30% số lượt gọi |
| 3. Luật thành `rules.py` lúc chạy, có trích điều khoản và chạy thử | X5, X11 |
| 4. Cổng trước khi ghi: xem trạng thái, đối chiếu danh sách, ghi, đọc lại | X12 |
| 5. Kiểm tra số học trước, đọc lại bằng cách khác chỉ cho ô nghi ngờ | X4 |
| 6. Chụp màn hình khi cần, so ảnh để biết có đổi | X7, X9 |
| 7. Đồng hồ thật trong ngữ cảnh, dừng sớm khi đủ bằng chứng | Số lượt hết giờ |

| Không đáng áp dụng | Lý do |
|---|---|
| Nhiều agent, bỏ phiếu nhiều lượt, best-of-N cả đề | Nhân token và thời gian; [P9], [B4]; lỗi hệ thống vẫn còn [R7] |
| LLM tự chấm bài mình làm cổng cuối | [P7]; độ tự tin yếu [R7] |
| Tóm tắt lịch sử bằng LLM làm mặc định | Tốn lời gọi; kết quả trái chiều (§8) |
| Bắt model đi theo máy trạng thái chi tiết | Hại model yếu [R5] |
| Phóng to bản scan mặc định | Không có chi tiết mới (§4.1); chỉ thử ở X2 |
| Fine-tune, RL, model grounding riêng | Trái luật "chỉ dùng model trong danh sách" |

## 8. Bằng chứng trái chiều, chưa kết luận

**Nén ngữ cảnh.** [R28]: 50 đề nhập chi phí khách sạn; chỉ giữ 5 lời gọi tool gần nhất tăng hoàn thành từ 71% lên 79% và giảm 64% token, thêm tóm tắt thì lên 91,6%. Ngược lại [R29] (gần 35.000 lượt): dùng 1/3 số token có thể chạy lâu hơn 20–80%; nén từ mốc 10K thay vì 20K làm Qwen giảm từ 73,3% còn 50,7%. Hướng dung hòa: tránh sinh lịch sử dài ngay từ đầu, và chỉ nén khi gần đầy. Đo ở X13.

**Tool native hay JSON trong văn bản.** KIRA chuyển sang native và báo cáo tăng điểm; đội thắng CAR-bench cố ý dùng JSON văn bản vì cho rằng ràng buộc giải mã làm giảm độ chính xác. Đo ở X6.

## 9. Đối chiếu thể lệ

| Kỹ thuật | Trạng thái | Căn cứ, điều kiện |
|---|---|---|
| Lời gọi model song song qua gateway, tách lời gọi đọc ảnh | **Được phép** | Chỉ gọi model VNPT qua `model_connection`. Mức song song chưa biết; cách ghi quỹ đạo là N6 |
| Ghi file tạm, `rules.py`, sổ bằng chứng trong container | **Được phép** | Qua `environment.exec`; để ngoài thư mục đầu ra, tránh bị tính là file thừa |
| Model viết mã luật lúc chạy từ tài liệu của đề | **Được phép** | Không có tri thức cài sẵn |
| `pdftoppm`, `pdfimages`, ImageMagick, `xdotool` có sẵn trong image | **Được phép** | OBSERVED trong image của kit |
| Định tuyến giữa ba model VNPT | **Được phép** | Cùng danh sách `VNPTAI_MODELS`; chung quota |
| Cài thư viện Python trong `setup()` | **Chưa xác minh** | N2 |
| Quy tắc làm việc chung trong prompt ("đọc hết quy chế trước khi duyệt") | **Chưa xác minh** | Q-E1 |
| OCR cục bộ như Tesseract | **Chưa xác minh**, tạm coi là cấm | Q-E2 |
| Gọi thẳng HTTP cho đề web | **Chưa xác minh**, lời giải mẫu có làm | N4 |
| Dùng prompt cache của gateway | **Chưa xác minh** | Q-A2b |
| Viết sẵn luật, kế hoạch hoặc prompt theo họ đề | **Bị cấm** | Cài sẵn lời giải |
| Rút tiêu chí từ bộ chấm; đọc file kit trên host | **Bị cấm** | Can thiệp bộ chấm |
| Model ngoài danh sách; mạng ngoài phạm vi; đổi giới hạn thời gian | **Bị cấm** | Thể lệ [S1], hợp đồng kit |
| Đi đường tắt vào dữ liệu của ứng dụng GUI thay vì dùng giao diện | **Coi như cấm** | N5 chưa trả lời |

## 10. Nguồn mới và mức đã đọc

Đọc toàn văn HTML bằng script rồi xem các phần liên quan, trừ khi ghi khác. Phần lớn là bản in trước, chưa qua phản biện.

| Mã | Nguồn | Mức đọc, hạn chế |
|---|---|---|
| R1 | [Policy as Code: Coroutine-Bridge Harness, CAR-bench](https://arxiv.org/abs/2609.29251) | Đọc phần thân. Tập ẩn chỉ 30 đề; tác giả tự báo cáo |
| R2 | [PolicyGuard](https://arxiv.org/abs/2606.32004) | Phần kết quả, ablation. 5 hợp đồng, 95 quy tắc, tiếng Anh |
| R3 | [Verification Harness for In-Car Agents](https://arxiv.org/abs/2608.23282) | Tóm tắt, kết luận. Không thấy ablation |
| R4 | [NOMOS policy compiler](https://arxiv.org/abs/2610.11030) | Tóm tắt |
| R5 | [Compile, Then Page](https://arxiv.org/abs/2607.11346) | Tóm tắt, bảng runtime |
| R6 | [ExtractBench](https://arxiv.org/abs/2607.29677) | Bảng 2. Tác giả là hãng có sản phẩm đứng đầu bảng |
| R7 | [Perception, Layout, and Validation](https://arxiv.org/abs/2609.20110) | Phần phương pháp, kết quả |
| R8 | [ExtractConf](https://arxiv.org/abs/2606.24420) | Tóm tắt, kết quả chính |
| R9 | [When LLMs Agree, Are They Right?](https://arxiv.org/abs/2607.08065) | Tóm tắt |
| R10 | [OpenGCUA](https://arxiv.org/abs/2610.22200) | Phần 1, 3. Toàn model lớn |
| R11 | [Qwen-UI-Agent](https://arxiv.org/abs/2607.28227) | Phần không gian hành động |
| R12 | [Hybrid Computer Use](https://arxiv.org/abs/2610.41432) | Phần thiết kế, ablation tóm tắt |
| R13 | [SABER](https://arxiv.org/abs/2512.07850) | Tóm tắt, phần phân tích |
| R14 | [Thinkingbox](https://arxiv.org/abs/2608.19741) | Phần phân tích thất bại. Nhãn lỗi gán theo thứ tự ưu tiên, nên tỷ lệ "lỗi tool" 79,9% bị đẩy cao |
| R15 | [Context Has a Price](https://arxiv.org/abs/2611.22238) | Tóm tắt, phần chi phí. Tác vụ sửa mã |
| R16 | [Harbor, Terminus-2 v0.27.0](https://github.com/harbor-framework/harbor/tree/v0.27.0/src/harbor/agents/terminus_2) | Đọc các hàm tóm tắt, cắt đầu ra, kết thúc |
| R17 | [krafton-ai/KIRA](https://github.com/krafton-ai/KIRA), Apache-2.0 | Đọc mã tool, ảnh, checklist. Điểm 74,8–75,7% trên Terminal-Bench 2.0 do tác giả công bố |
| R18 | [Aider-AI/aider](https://github.com/Aider-AI/aider) | Chỉ đọc vòng sửa lỗi trong `base_coder.py` |
| R19 | [Audit bảng xếp hạng coding agent](https://arxiv.org/abs/2612.00693) | Tóm tắt, mở đầu |
| R20 | [Benchmarks as Software](https://arxiv.org/abs/2611.08417) | Tóm tắt, phần hết giờ |
| R21 | [Beyond Browsing: API-Based Web Agents](https://arxiv.org/abs/2410.16464) | Qua kết quả tìm kiếm, chưa đọc kỹ toàn văn |
| R22 | [VLM Pipelines for Long-Document QA](https://arxiv.org/abs/2609.29933) | Bảng 6, phần tool |
| R23 | [SEA-Vision](https://arxiv.org/abs/2603.15409) | Bảng 2 và bảng hỏi đáp, cột tiếng Việt |
| R24 | [VMMU](https://arxiv.org/abs/2508.13680) | Bảng 3 về đọc chữ. 210 câu, ảnh đề thi, không phải văn bản hành chính |
| R25 | [CheckboxQA](https://arxiv.org/abs/2504.10419) | Phần kết quả. Model năm 2025 |
| R26 | [On the Reliability of Computer Use Agents](https://arxiv.org/abs/2604.17849) | Bảng 1, 4, phần 3–5 |
| R27 | [Identical Runs, Different Results](https://arxiv.org/abs/2609.33812) | Tóm tắt. Một bài toán học máy duy nhất |
| R28 | [Less Context, Better Agents](https://arxiv.org/abs/2606.10209) | Tóm tắt. Một loại quy trình, GPT-5 |
| R29 | [Beyond Token Savings](https://arxiv.org/abs/2609.32961) | Tóm tắt, phần kết quả |

Chỉ thấy qua tìm kiếm, chưa đọc nên không dùng làm căn cứ: GateArena, "On the Clock" (NeurIPS 2026), Cordon (2606.17573), FICO (ACL Findings 2026). AutoFormBench (2603.29832) chỉ có tóm tắt. Bảng xếp hạng OSWorld-Verified trên các trang tổng hợp mâu thuẫn nhau, nên không trích số.
