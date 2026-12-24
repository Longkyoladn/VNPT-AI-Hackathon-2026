# Image vòng 2 của đội BengBeng

Image chứa Python 3.13, Harbor 0.27.0, Docker CLI và harness `bengbeng`. Không chứa kit, bộ đề, khóa API hay log của BTC.

## Nạp và tự kiểm tra (không cần mạng, không cần khóa)

```bash
docker load -i bengbeng-track2-3.0.0.tar.gz
docker run --rm --network none bengbeng-track2:3.0.0 selftest
```

`selftest` in phiên bản rồi chạy bộ kiểm thử với gateway giả. Kết thúc bằng `OK` là đạt.

## Chạy với kit

Harbor trong image điều khiển Docker của máy chạy, và Docker của máy đó phải thấy được đường dẫn của kit. Vì vậy gắn kit vào **đúng đường dẫn tuyệt đối mà nó có trên máy**:

```bash
KIT=/duong/dan/tuyet/doi/kit      # thư mục có track2/, tasks/, track2.json và .env.team
docker run --rm -it \
  -v /var/run/docker.sock:/var/run/docker.sock \
  -v "$KIT:$KIT" -w "$KIT" -e TMPDIR="$KIT/.tmp" \
  bengbeng-track2:3.0.0 \
  track2 batch run --batch-id b0001 --agent-import-path bengbeng.agent:HarnessAgent -n 1
```

`track2` đọc khóa, địa chỉ gateway và tên model từ `.env.team` trong kit như khi chạy trực tiếp. Tạo sẵn `$KIT/.tmp`. Giữ `-n 1`: bộ giữ nhịp gửi request nằm trong một tiến trình, và cấu hình này là cấu hình đã đo.

Harness chỉ dùng model V Pro. `VNPTAI_MODELS` phải có đúng một tên ứng với `v-pro` (dạng `<nhóm>/v-pro`); thiếu hoặc trùng thì lượt dừng ngay với `ModelConfigError` và không gửi request nào.

Thử trọn vòng với gateway giả trước khi dùng khóa thật (`docker/smoke.py` trong mã nguồn; không tốn token, chạy một đề ví dụ, điểm 0 là đúng vì model giả không làm bài):

```bash
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v "$KIT:$KIT" -v "$PWD/docker/smoke.py:/smoke.py:ro" -w "$KIT" -e TMPDIR="$KIT/.tmp" \
  bengbeng-track2:3.0.0 python /smoke.py "$KIT"
```

Nếu BTC gọi Harbor theo cách riêng, chỉ cần `PYTHONPATH` có `/opt/harness` (image đã đặt sẵn) và lớp agent `bengbeng.agent:HarnessAgent`. Có thể gọi thẳng `docker run ... bengbeng-track2:3.0.0 harbor run ...`.

## Biến môi trường tùy chọn

Mọi giá trị mặc định trong mã là cấu hình dự thi, không cần đặt gì.

| Biến | Mặc định | Ý nghĩa |
|---|---|---|
| `HARNESS_RPM` | 8 | Nhịp khởi điểm: số request mỗi 62 giây của cả tiến trình |
| `HARNESS_RPM_MAX` | 14 | Trần khi tự nới nhịp |
| `HARNESS_TOKEN_CAP` | 0 (không đặt) | Trần token; chạm trần thì không gửi thêm request |

## Dựng lại từ mã nguồn

```bash
docker build -f docker/Dockerfile -t bengbeng-track2:3.0.0 .
```
