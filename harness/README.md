# Harness bengbeng, Track 2

Chương trình điều khiển model VNPT AI làm một nhiệm vụ trong container. Chạy trong tiến trình của Harbor, chỉ chạm container qua `exec` và `upload_file`, chỉ gọi mạng tới gateway của BTC.

## Luồng của một lượt

1. `setup()` chép các helper trong `bengbeng/box/` vào `/tmp/.hx` của container.
2. `probe.py` khảo sát bằng mã: tệp trong `/app`, nội dung tài liệu, màn hình mà đề nêu. Với trang web, mã chỉ tự mở địa chỉ mà đề cho rồi liệt kê các link; V Pro chọn link nào được mở (thường hai lời gọi ngắn), mã mở đúng những link đó, mỗi trang tối đa 6 giây. Danh sách dài được chia thành phần tối đa 24 mục và hỏi cùng lúc. Câu trả lời phải là một JSON trọn vẹn; bị cắt, sai dạng hay kèm chữ khác thì không mở gì của phần đó. Link cùng dạng địa chỉ mà khác nhãn được tách thành mục riêng, và khảo sát không đi theo chuyển hướng tới một thao tác. Mục được cân nhắc mà để đóng thì nêu tên cho model; lần đầu model gọi `get()` tới đó, công cụ báo rằng mở có thể chính là thực hiện, muốn mở thì thêm `sure=True`.
3. Ảnh và trang scan được đọc trước bằng các lời gọi riêng, chữ đưa vào bản khảo sát.
4. Vòng lặp: model V Pro nhận đề cùng khảo sát, gọi tool (`bash`, `edit`, `view`, `read_pages`, `gui`, `finish`), harness chạy và trả kết quả. Lệnh bị cắt vì hết trần token thì không chạy, kể cả `finish`. Khi một lệnh hỏng hẳn (văng lỗi, hết giờ, bị từ chối), các lệnh ghi phía sau trong cùng câu trả lời chờ model đọc kết quả, và `finish` đi kèm cũng chờ; lệnh chỉ đọc vẫn chạy. Từ lúc harness nhắc chốt bài thì không giữ lệnh nào lại nữa.
5. Khi model gọi `finish`, mã kiểm tra trạng thái cuối và tách hai loại: lỗi chắc chắn (JSON hỏng, tệp không mở được, lệnh đi kèm thất bại) và sự kiện đúng hay sai tùy đề (tệp có tên trong đề mà không thấy, tệp nguồn bị đổi). Lỗi chắc chắn không bao giờ thành sạch; sự kiện được nêu cho model đúng một lần. `finish` luôn được xét sau mọi tool khác trong cùng câu trả lời.
6. Sau đó một lời gọi riêng (người soát) đối chiếu trạng thái cuối với đề và tệp nguồn, không thấy cuộc hội thoại của model chính. `verdict.py` đọc lời soát thành ba kết luận: sạch thì kết thúc; có lỗi thì model chính kiểm chứng từng điểm; chưa rõ thì model tự soát lại đúng một lần và được dặn không sửa gì chỉ vì lời đó. Bài được sửa sau khi soát thì bản mới được soát thêm một lần nếu còn thời gian. Không đọc được trạng thái cuối thì lượt không bao giờ được ghi là đã soát. Metadata của lượt ghi `verified`: `checked`, `unverified` hoặc `problems`.
7. Từ giây 390 harness nhắc model làm nốt việc bắt buộc, từ giây 510 nhắc chốt bài, và ngừng gọi model ở giây 574.

`trajectory.json` (ATIF) và `usage.jsonl` được ghi sau mỗi lời gọi.

| Tệp | Việc |
|---|---|
| `bengbeng/agent.py` | Vòng lặp, chạy tool, rút gọn lịch sử, dừng đúng giờ |
| `bengbeng/llm.py` | Gọi model: nhịp chung, 429, cắt request treo theo tốc độ sinh chữ đang đo được, retry có giới hạn, trần token, phân loại lỗi |
| `bengbeng/verdict.py` | Đọc lời người soát: sạch, có lỗi, chưa rõ |
| `bengbeng/guard.py` | Từ chối sớm lệnh cài OCR và thư viện học máy nặng; nhận ra lệnh chắc chắn chỉ đọc |
| `bengbeng/prompts.py` | Lời nhắc và khai báo tool, chỉ có cách làm việc chung |
| `bengbeng/trajectory.py` | Ghi trajectory |
| `bengbeng/box/` | Helper chạy trong container: khảo sát, web, màn hình, trang scan, sửa tệp |

## Lỗi của gateway và cấu hình

Bốn lỗi mà kit chạy lại (`ServiceUnavailableError`, `InternalServerError`, `APIConnectionError`, `RateLimitError`) được để nổi lên đúng tên. Khóa hay quyền bị từ chối ngay lời gọi đầu thì báo ngay, không gửi lại. Câu trả lời 200 mà không đọc được (trang HTML, JSON cụt) được gửi lại; hỏng mãi thì nổi lên với tên riêng `EmptyReply`. Lỗi khác xảy ra khi đã có việc làm xong thì lượt kết thúc bình thường với trạng thái đang có, và `outcome` ghi rõ lỗi. `VNPTAI_MODELS` không có `v-pro`, hoặc có hai tên cùng khớp mà tên Harbor truyền cho lượt không phân định được, thì lượt dừng với `ModelConfigError` trước khi gửi request nào.

## Chạy lại

Cần kit của BTC (`track2`, `harbor==0.27.0`), Docker và `.env.team`. Trong thư mục kit, Python 3.13:

```bash
pip install . -r <repo>/harness/requirements.lock
export PYTHONPATH=<repo>/harness PYTHONUTF8=1
track2 run -p tasks/examples --agent-import-path bengbeng.agent:HarnessAgent -n 1
track2 batch run --batch-id <mã mới> --agent-import-path bengbeng.agent:HarnessAgent -n 1
```

| Biến môi trường | Mặc định | Ý nghĩa |
|---|---|---|
| `HARNESS_RPM` | 8 | Nhịp khởi điểm: số request tối đa mỗi 62 giây của cả tiến trình. Bị 429 hai lần liền thì hạ |
| `HARNESS_RPM_MAX` | 14 | Trần khi tự nới nhịp. Chỉ nới từng bậc khi nhiệm vụ đang phải chờ nhịp và 150 giây liền không có 429 |
| `HARNESS_TOKEN_CAP` | 0 (không đặt) | Trần token; chạm trần thì không gửi thêm request |

Tham số của lớp agent (`--ak tên=giá_trị`): `think` (mặc định `medium`), `gui_think` (mức suy luận riêng cho các bước màn hình, trống là theo `think`), `main_model`, `read_model` (mặc định `v-pro`), `read_fallback` (trống: không tự đổi model).

## Kiểm thử, không gọi gateway thật

```bash
cd harness && python -m unittest tests.test_llm tests.test_agent tests.test_verdict tests.test_v3
for t in WebTest ToolsTest SiteV3Test ProbeV3Test X11V3Test; do docker run --rm --network none -v "$PWD:/h:ro" <image env-base trong IMAGES.txt> bash /h/tests/box_test.sh $t; done
```

`tests/synth/make.py` và `tests/synth/scenes.py` sinh 10 đề tổng hợp tự viết kèm bộ chấm. Chạy thử bằng `track2 run -p <thư mục đề>`. `tools/pace_sim.py` mô phỏng bộ giữ nhịp bằng đồng hồ ảo.

## Thư viện bên thứ ba

`box/openpyxl.pyz` đóng gói nguyên bản openpyxl 3.1.5 (MIT) và et_xmlfile 2.0.0 (MIT, một phần theo giấy phép Python), kèm nguyên văn giấy phép trong tệp.
