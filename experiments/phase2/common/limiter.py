"""Giữ nhịp, chờ có nhiễu và ngắt mạch. Không phụ thuộc gateway, để sau này đưa vào harness.

Đồng hồ (clock) và hàm chờ (sleep) truyền từ ngoài, nên thử được bằng thời gian giả.
"""
import email.utils, random


class CircuitOpen(RuntimeError):
    """Quá nhiều lỗi liên tiếp: dừng cả lượt chạy, không gửi thêm."""


def parse_retry_after(value, now):
    """Retry-After là số giây hoặc ngày HTTP. Trả số giây cần chờ, hoặc None nếu không có hay không đọc được."""
    if value is None:
        return None
    try:
        return max(0.0, float(value))
    except ValueError:
        pass
    try:
        return max(0.0, email.utils.parsedate_to_datetime(value).timestamp() - now)
    except (TypeError, ValueError):
        return None


def backoff(attempt, retry_after=None, base=8.0, cap=90.0, rng=random):
    """Có Retry-After thì chờ ít nhất chừng đó, cộng nhiễu nhỏ. Không có thì chờ gấp đôi mỗi lần, lấy ngẫu nhiên trong nửa trên."""
    if retry_after is not None:
        return retry_after + rng.uniform(0.2, 1.5)
    top = min(cap, base * 2 ** (attempt - 1))
    return rng.uniform(top / 2, top)


class Pacer:
    """Khoảng cách tối thiểu giữa hai lần gửi. Bị 429 thì giãn gấp đôi, thành công liên tục thì rút dần về sàn."""

    def __init__(self, start=8.0, floor=7.0, ceil=60.0, last=None):
        self.gap, self.floor, self.ceil, self.last, self.run_ok = start, floor, ceil, last, 0

    def wait_for(self, now):
        return 0.0 if self.last is None else max(0.0, self.last + self.gap - now)

    def sent(self, now):
        self.last = now

    def ok(self):
        self.run_ok += 1
        if self.run_ok % 10 == 0:
            self.gap = max(self.floor, self.gap * 0.9)

    def rejected(self):
        self.run_ok = 0
        self.gap = min(self.ceil, self.gap * 2)


class Breaker:
    """Mở sau `limit` lỗi liên tiếp. Đã mở thì mọi lời gọi sau đều bị từ chối tại chỗ."""

    def __init__(self, limit=3):
        self.limit, self.fails = limit, 0

    def check(self):
        if self.fails >= self.limit:
            raise CircuitOpen(f"{self.fails} loi lien tiep, da ngat")

    def ok(self):
        self.fails = 0

    def fail(self):
        self.fails += 1
