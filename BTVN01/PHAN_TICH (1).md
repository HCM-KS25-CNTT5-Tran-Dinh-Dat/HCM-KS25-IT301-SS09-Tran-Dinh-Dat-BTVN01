# Phân tích và thiết kế: hàng chờ ưu tiên khách TikiNOW

## 1. Input / Output

| Hàm / phương thức | Đầu vào | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add(code, is_vip=False)` | `code`: mã khách (chuỗi, dùng làm khóa trong `set`); `is_vip`: `bool`, mặc định `False`. | Trả `True` và thêm mã vào cuối `vip` hoặc `normal`. | Mã đã có trong **bất kỳ** hàng nào: trả `False`, không thay đổi vị trí/hàng. Vì vậy gọi lại nhưng đổi loại khách cũng không tạo bản ghi mới (bẫy 4). Sau khi mã đã được phục vụ và xóa khỏi tập đang chờ, mã đó có thể được thêm lại. |
| `serve()` | Không có tham số ngoài `self`. | Trả mã khách (`str`) ở đầu hàng được chọn; VIP được ưu tiên, nhưng sau đủ `VIP_STREAK` VIP liên tiếp thì phục vụ tối đa `NORMAL_STREAK` khách thường nếu hàng thường có khách. | Chỉ VIP: tiếp tục lấy VIP, không dừng ở ngưỡng. Chỉ thường: lấy thường theo FIFO. Khách thường đến sau khi đã đủ chuỗi VIP: được lấy ở lượt phục vụ kế tiếp. Hai hàng rỗng: trả `None`, không làm sai bộ đếm (bẫy 1, 3, 5). |
| `waiting()` | Không có tham số ngoài `self`. | Trả tuple `(len(vip), len(normal))`, lần lượt là số VIP và số thường đang chờ. | Hai hàng rỗng trả `(0, 0)`; thêm khách mới sau đó thì số lượng được cập nhật ngay. Mã trùng không làm tăng số lượng. |
| `serve_all(desk)` | `desk`: một đối tượng `PriorityDesk`. | Trả `list` mã khách theo đúng thứ tự mà gọi `serve()` liên tục cho đến khi hết hàng. | Hai hàng rỗng trả `[]`. Hàng chỉ có một loại khách vẫn phục vụ hết theo FIFO. Sau khi chạy xong, hai hàng rỗng và có thể thêm khách mới. |

## 2. Thông tin lưu thêm; bảng điều kiện chọn hàng

Ngoài hai hàng `deque`, lớp lưu:

- `_waiting_codes` (`set`): chứa tất cả mã hiện đang chờ ở cả hai hàng, giúp phát hiện mã trùng mà không phải duyệt hai hàng.
- `_vip_streak`: số VIP liên tiếp đã phục vụ, tối đa `VIP_STREAK`.
- `_normal_streak`: số khách thường liên tiếp đã phục vụ trong đợt nhường lượt, tối đa `NORMAL_STREAK`.
- `VIP_STREAK = 3`, `NORMAL_STREAK = 1`: hai hằng số cấu hình của đề hiện tại.

| VIP đang chờ | Thường đang chờ | Bộ đếm | Khách được phục vụ |
|---|---|---|---|
| Không | Không | Bất kỳ | Không có khách, trả `None`. |
| Có | Không | Bất kỳ | VIP đầu hàng; tăng `_vip_streak` và đặt `_normal_streak = 0`. |
| Không | Có | Bất kỳ | Thường đầu hàng; tăng `_normal_streak` và đặt `_vip_streak = 0`. |
| Có | Có | `_vip_streak < VIP_STREAK` và chưa ở giữa đợt phục vụ thường | VIP đầu hàng. |
| Có | Có | `_vip_streak >= VIP_STREAK` hoặc `0 < _normal_streak < NORMAL_STREAK` | Thường đầu hàng; điều kiện thứ hai giúp phục vụ đủ số khách thường trong cùng một đợt. |
| Có | Có | Đã đủ `NORMAL_STREAK` khách thường | VIP đầu hàng, bắt đầu chuỗi VIP mới. |

Bộ đếm được giữ nguyên khi cả hai hàng rỗng vì chưa có khách thường nào được phục vụ để ngắt chuỗi VIP. Khi một khách thường thực sự được phục vụ, `_vip_streak` trở về `0`. Nhờ vậy, nếu đã đủ 3 VIP lúc chưa có khách thường, khách thường đến sau sẽ được phục vụ ngay ở lượt kế tiếp.

## 3. Chạy tay ví dụ và bẫy 3

### 3.1. Ví dụ mục 2.4

Khởi tạo: VIP = `[V1, V2, V3, V4, V5]`, thường = `[T1, T2]`; hai bộ đếm đều bằng `0`.

| Lượt | Hàng VIP sau lượt | Hàng thường sau lượt | VIP liên tiếp | Thường liên tiếp | Phục vụ |
|---:|---|---|---:|---:|---|
| 1 | `[V2, V3, V4, V5]` | `[T1, T2]` | 1 | 0 | `V1` |
| 2 | `[V3, V4, V5]` | `[T1, T2]` | 2 | 0 | `V2` |
| 3 | `[V4, V5]` | `[T1, T2]` | 3 | 0 | `V3` |
| 4 | `[V4, V5]` | `[T2]` | 0 | 1 | `T1` |
| 5 | `[V5]` | `[T2]` | 1 | 0 | `V4` |
| 6 | `[]` | `[T2]` | 2 | 0 | `V5` |
| 7 | `[]` | `[]` | 0 | 1 | `T2` |

Kết quả: `['V1', 'V2', 'V3', 'T1', 'V4', 'V5', 'T2']`.

### 3.2. Bẫy 3 — khách thường đến muộn

Ban đầu chỉ có VIP `[V1, V2, V3, V4, V5]`, hàng thường rỗng. Phục vụ 3 VIP trước; sau đó thêm `T1` vào hàng thường.

| Lượt | Hàng VIP sau lượt | Hàng thường sau lượt | VIP liên tiếp | Khách được phục vụ |
|---:|---|---|---:|---|
| 1 | `[V2, V3, V4, V5]` | `[]` | 1 | `V1` |
| 2 | `[V3, V4, V5]` | `[]` | 2 | `V2` |
| 3 | `[V4, V5]` | `[]` | 3 | `V3` |
| Thêm khách | `[V4, V5]` | `[T1]` | 3 | Chưa phục vụ |
| 4 | `[V4, V5]` | `[]` | 0 | `T1` |
| 5 | `[V5]` | `[]` | 1 | `V4` |
| 6 | `[]` | `[]` | 2 | `V5` |

Kết quả: `['V1', 'V2', 'V3', 'T1', 'V4', 'V5']`.

## 4. Vì sao dùng deque

`deque` hỗ trợ `append()` ở cuối và `popleft()` ở đầu với thời gian O(1). Đây đúng là hai thao tác cần cho hàng đợi FIFO. Nếu dùng `list.pop(0)`, các phần tử còn lại phải dịch chuyển vị trí, mất O(n) mỗi lượt lấy; phục vụ nhiều khách có thể tăng tổng thời gian lên O(n²). `deque` giúp xử lý 8.000 khách hiệu quả.

## 5. Thay đổi chính sách trong tương lai

Với chính sách hiện tại, `VIP_STREAK = 3` và `NORMAL_STREAK = 1`. Nếu đổi thành “5 VIP rồi 2 khách thường”, chỉ cần đặt:

```python
VIP_STREAK = 5
NORMAL_STREAK = 2
```

Thuật toán đã dùng hai bộ đếm và hai hằng số quota nên không cần sửa phần logic chọn hàng. Nếu đề chỉ thay đổi số VIP liên tiếp mà vẫn nhường đúng 1 khách thường, chỉ cần đổi `VIP_STREAK` như yêu cầu ban đầu.

## 6. Bộ dữ liệu thử

Các kết quả mong đợi được tính theo quy tắc FIFO và quota trước khi chạy chương trình. Cột “Kết quả chạy thật” được đối chiếu trực tiếp với mã đã triển khai.

| STT | Dữ liệu / thao tác | Kết quả mong đợi | Kết quả chạy thật |
|---:|---|---|---|
| 1 | Thường `T1,T2`; VIP `V1..V5` | `V1,V2,V3,T1,V4,V5,T2` | `V1,V2,V3,T1,V4,V5,T2` — Đạt |
| 2 | Chỉ VIP `V1..V4` | `V1,V2,V3,V4` | `V1,V2,V3,V4` — Đạt |
| 3 | Chỉ thường `T1,T2` | `T1,T2` | `T1,T2` — Đạt |
| 4 | Có `T1`, VIP `V1,V2,V3`; phục vụ 3 VIP, rồi thêm VIP `V4..V7` và thường `T2` | `T1,V4,V5,V6,T2,V7` | `T1,V4,V5,V6,T2,V7` — Đạt |
| 5 | VIP `V1..V5`; phục vụ 3 VIP khi chưa có thường, sau đó thêm `T1` | `V1,V2,V3,T1,V4,V5` | `V1,V2,V3,T1,V4,V5` — Đạt |
| 6 | Thường `T1`, VIP `V1`; gọi lại `T1` (thường và VIP), gọi lại `V1` (thường) | Ba lần thêm trùng đều `False`; `waiting() = (1,1)`; thứ tự `V1,T1` | Ba lần thêm trùng đều `False`; `waiting() = (1,1)`; thứ tự `V1,T1` — Đạt |
| 7 | Phục vụ hết VIP `V1,V2,V3` để hai hàng rỗng; thêm VIP `V4` và thường `T1` | `T1,V4` (chuỗi 3 VIP trước đó vẫn được ghi nhận cho đến khi thường được phục vụ) | `T1,V4` — Đạt |
| 8 | 6.000 VIP và 2.000 thường | 8.000 mã; 5 mã đầu `V0,V1,V2,T0,V3`; mã cuối `T1999` | 8.000 mã; 5 mã đầu `V0,V1,V2,T0,V3`; mã cuối `T1999` — Đạt |

## 7. Độ phức tạp thời gian

Gọi `v` là số khách VIP và `t` là số khách thường đang chờ, `n = v + t`.

| Hàm | Độ phức tạp | Giải thích |
|---|---|---|
| `add` | O(1) trung bình | Kiểm tra `_waiting_codes` trong `set` O(1) trung bình; `deque.append()` O(1); thêm vào `set` O(1) trung bình. Trường hợp xấu lý thuyết của `set` có thể cao hơn do va chạm băm. |
| `serve` | O(1) | Kiểm tra rỗng, đọc bộ đếm, `deque.popleft()` và xóa mã khỏi `set` đều O(1) trung bình. |
| `waiting` | O(1) | `len(deque)` O(1) cho mỗi hàng. |
| `serve_all` | O(v + t) | Gọi `serve()` đúng một lần cho mỗi khách và thêm vào list O(1) khấu hao mỗi lần. |

Bộ nhớ phụ ngoài hai hàng là O(v + t) cho tập mã; danh sách kết quả của `serve_all` cũng cần O(v + t) bộ nhớ.
