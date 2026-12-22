# Harness bengbeng, Track 2

Chương trình điều khiển model VNPT AI làm một nhiệm vụ trong container. Chạy trong tiến trình của Harbor, chỉ chạm container qua `exec` và `upload_file`, chỉ gọi mạng tới gateway của BTC.

## Luồng của một lượt

1. `setup()` chép các helper trong `bengbeng/box/` vào `/tmp/.hx` của container.
2. `probe.py` khảo sát bằng mã: tệp trong `/app`, nội dung tài liệu, trang web hoặc màn hình mà đề nêu. Không tốn token.
3. Ảnh và trang scan được đọc trước bằng các lời gọi riêng, chữ đưa vào bản khảo sát.
4. Vòng lặp: model V Pro nhận đề cùng khảo sát, gọi tool (`bash`, `edit`, `view`, `read_pages`, `gui`, `finish`), harness chạy và trả kết quả.
5. Khi model gọi `finish`, mã kiểm tra trạng thái cuối: tệp thiếu, JSON hỏng, tệp nguồn bị sửa, các lệnh ghi web đã gửi.
6. Nếu sạch, một lời gọi riêng (người soát) đối chiếu trạng thái cuối với đề và tệp nguồn, không thấy cuộc hội thoại của model chính. Không có điểm nghi ngờ thì lượt kết thúc; có thì model chính kiểm chứng từng điểm rồi gọi `finish` lại.

`trajectory.json` (ATIF) và `usage.jsonl` được ghi sau mỗi lời gọi.

| Tệp | Việc |
|---|---|
| `bengbeng/agent.py` | Vòng lặp, chạy tool, rút gọn lịch sử, dừng đúng giờ |
| `bengbeng/llm.py` | Gọi model: nhịp chung, 429, retry có giới hạn, trần token, phân loại lỗi |
| `bengbeng/prompts.py` | Lời nhắc và khai báo tool, chỉ có cách làm việc chung |
| `bengbeng/trajectory.py` | Ghi trajectory |
| `bengbeng/box/` | Helper chạy trong container: khảo sát, web, màn hình, trang scan, sửa tệp |

## Chạy lại

Cần kit của BTC (`track2`, `harbor==0.27.0`), Docker và `.env.team`. Trong thư mục kit, Python 3.13:

```bash
pip install . -r <repo>/harness/requirements.lock
export PYTHONPATH=<repo>/harness PYTHONUTF8=1
track2 run -p tasks/examples --agent-import-path bengbeng.agent:HarnessAgent -n 2
track2 batch run --batch-id <mã mới> --agent-import-path bengbeng.agent:HarnessAgent -n 2
```

| Biến môi trường | Mặc định | Ý nghĩa |
|---|---|---|
| `HARNESS_RPM` | 8 | Số request tối đa mỗi 62 giây của cả tiến trình; tự hạ khi gặp 429 |
| `HARNESS_TOKEN_CAP` | 0 (không đặt) | Trần token của tiến trình; chạm trần thì không gửi thêm request |

## Kiểm thử, không gọi gateway thật

```bash
cd harness && python -m unittest tests.test_llm tests.test_agent
docker run --rm --network none -v "$PWD:/h:ro" <image env-base trong IMAGES.txt> bash /h/tests/box_test.sh
```

`tests/synth/make.py` sinh 5 đề tổng hợp tự viết kèm bộ chấm. Chạy thử bằng `track2 run -p <thư mục đề>`.

## Thư viện bên thứ ba

`box/openpyxl.pyz` đóng gói nguyên bản openpyxl 3.1.5 (MIT) và et_xmlfile 2.0.0 (MIT, một phần theo giấy phép Python), kèm nguyên văn giấy phép trong tệp.
