"""Hàng chờ chăm sóc khách hàng Tiki có ưu tiên VIP nhưng không bỏ quên khách thường."""

from collections import deque

VIP_STREAK = 3
NORMAL_STREAK = 1  # Có thể đổi thành 2 nếu muốn phục vụ 2 khách thường mỗi đợt.


class PriorityDesk:
    """Quản lý hai hàng chờ VIP và thường theo chính sách ưu tiên có chống bỏ quên."""

    def __init__(self):
        self.vip = deque()
        self.normal = deque()
        self._waiting_codes = set()  # Theo dõi mã đang chờ để kiểm tra trùng O(1) trung bình.
        self._vip_streak = 0
        self._normal_streak = 0

    def add(self, code, is_vip=False):
        """Thêm khách vào cuối hàng tương ứng; mã đang chờ thì không thêm lần nữa."""
        if code in self._waiting_codes:
            return False

        if is_vip:
            self.vip.append(code)
        else:
            self.normal.append(code)

        self._waiting_codes.add(code)
        return True

    def serve(self):
        """Lấy khách tiếp theo; trả None nếu cả hai hàng đều rỗng."""
        if not self.vip and not self.normal:
            return None

        # Khi cả hai hàng đều có khách, ưu tiên VIP cho đến đủ quota,
        # sau đó phục vụ đủ quota khách thường rồi bắt đầu lại chu kỳ.
        serve_normal = bool(self.normal) and (
            not self.vip
            or self._vip_streak >= VIP_STREAK
            or 0 < self._normal_streak < NORMAL_STREAK
        )

        if serve_normal:
            code = self.normal.popleft()
            self._normal_streak = min(self._normal_streak + 1, NORMAL_STREAK)
            self._vip_streak = 0
        else:
            code = self.vip.popleft()
            self._vip_streak = min(self._vip_streak + 1, VIP_STREAK)
            self._normal_streak = 0

        self._waiting_codes.remove(code)
        return code

    def waiting(self):
        """Trả về (số khách VIP đang chờ, số khách thường đang chờ)."""
        return len(self.vip), len(self.normal)


def serve_all(desk):
    """Phục vụ đến khi hết khách và trả về danh sách mã theo thứ tự."""
    served_codes = []
    while True:
        code = desk.serve()
        if code is None:
            return served_codes
        served_codes.append(code)


if __name__ == "__main__":
    desk = PriorityDesk()
    for code in ("T1", "T2"):
        desk.add(code)
    for code in ("V1", "V2", "V3", "V4", "V5"):
        desk.add(code, is_vip=True)
    print("Thêm trùng V2:", desk.add("V2", is_vip=True), "| đang chờ (VIP, thường):", desk.waiting())
    print("Thứ tự phục vụ:", serve_all(desk))
    only_vip = PriorityDesk()
    for k in range(5):
        only_vip.add(f"V{k}", is_vip=True)
    print("Chỉ có VIP:", serve_all(only_vip))
