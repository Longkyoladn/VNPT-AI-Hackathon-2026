"""Mẫu giữ lại cho bộ đọc lời người soát: viết sau khi luật đã chốt, chỉ để đo, không dùng để chỉnh luật. python -m tests.verdict_heldout"""
from bengbeng import verdict

CLEAN = ["OK!", "Ok, mọi thứ hợp lệ", "ok (đã đối chiếu 12 dòng)", "Kết quả chính xác, không sai lệch.", "All 14 decisions are consistent with the rules.", "I checked the exceptions and boundary dates; every value matches. OK", "Không tìm thấy vấn đề gì.",
         "Trang thai cuoi dung voi quy dinh.", "The final state is correct.", "Nothing wrong found.", "OK\n\nCác bản ghi KH-1, KH-4 khớp với phụ lục.", "No missing or extra records, values are accurate.", "**Kết luận:** OK", "Đạt yêu cầu.", "There are no discrepancies.", "Hồ sơ hợp lệ, không cần sửa.", "OK. Tổng 4.250.000 khớp.", "Checked 9 rows: all correct.", "Không có gì sai."]
BAD = ["Số lượng của SP-04 là 12 trong khi nguồn ghi 21.", "Bản ghi DX-9 bị duyệt dù đã hết hạn.", "- DX-9: approved although expired", "Ngày hẹn lệch một ngày so với phiếu.", "Phiếu số 3 lẽ ra bị từ chối.", "KH-2 is listed but was cancelled on 03/04.", "Cột 'cuoc' ghi dạng chuỗi, đề yêu cầu số.",
       "1) TB-07: giá trị 650000 → 6500000", "Tong tien tinh nham vi bo qua dong 14", "Two records are missing from the report.", "The report counts 5 vouchers, only 4 exist.", "Email gửi cho nhầm người.", "OK về định dạng; dòng 9 cộng cả phiếu đã hủy.", "Row 3: rate 0.05 was applied, clause 7 sets 0.08.", "Đơn DH-20 giao cho kho Bắc, quy định là kho Nam.", "Phiếu 12 lấy đơn giá tháng trước.", "Mã lý do của DM-2606 để trống, theo Điều 4 cần ghi TH02.", "HD-11 đã bị khóa trước khi sửa giá.", "Chưa cập nhật trạng thái cho đơn thứ ba."]
UNSURE = ["Không nhìn thấy ảnh của phiếu 5 nên không xác định được.", "The attachment is not shown, so I can't tell.", "Cần xem thêm phụ lục.", "Tài liệu bị cắt, chưa kiểm được phần sau.", "Unable to determine whether KH-3 was sent.", "Đang đối chiếu...", "I will now compare the rows", "Thông tin không đủ rõ.", "The screenshot is too small to read.", "Hmm"]

if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    for name, rows in (("ok", CLEAN), ("doubts", BAD), ("unclear", UNSURE)):
        got = [verdict.read(x) for x in rows]
        print(name, {k: got.count(k) for k in ("ok", "doubts", "unclear")}, [(g, x) for g, x in zip(got, rows) if g != name])
