# Phân tích lỗi chồng phiếu xuất kho Tiki (`SlipStack`)

## 1. Chuỗi nút sau ba lần `push` và nguyên nhân lỗi ở `pop()` hiện tại

- **Trạng thái chuỗi nút sau 3 lần `push("PX01")`, `push("PX02")`, `push("PX03")`:**
  ```text
  head -> [PX03 | next] -> [PX02 | next] -> [PX01 | None]
  (_size = 3)
  ```
- **Sau lần `pop()` đầu tiên của mã hiện tại:**
  - Biến `head` **vẫn trỏ tới nút `PX03`** (không hề thay đổi) và `_size` vẫn giữ nguyên là `3`.
- **Vì sao lần `pop()` tiếp theo vẫn ra `PX03`:**
  - Hàm `pop()` cũ chỉ đọc `value = self.head.value` rồi `return value` mà quên cập nhật `self.head = self.head.next` và quên giảm `self._size -= 1`. Do đỉnh ngăn xếp không dịch chuyển xuống nút kế tiếp (`PX02`), mọi lần gọi `pop()` sau đó đều đọc lại chính nút `PX03` ở `self.head`.

---

## 2. Cách sửa phương thức `pop()` và thứ tự câu lệnh

- **Các dòng cần thêm và đúng thứ tự:**
  ```python
  value = self.head.value      # 1. Đọc và lưu giá trị nút đỉnh hiện tại
  self.head = self.head.next   # 2. Chuyển con trỏ head sang nút thứ hai
  self._size -= 1              # 3. Giảm số lượng phần tử đi 1
  return value                 # 4. Trả về giá trị đã lưu
  ```
- **Nếu đổi thứ tự "đọc giá trị" và "chuyển `head`" thì sao?**
  - Nếu viết `self.head = self.head.next` trước rồi mới đọc `value = self.head.value`:
    1. Lần `pop()` sẽ trả về nhầm giá trị của nút thứ hai (`PX02`) thay vì nút đỉnh (`PX03`).
    2. Khi chồng chỉ còn 1 phần tử (`self.head.next` là `None`), `self.head` bị gán thành `None` trước khi đọc giá trị, dẫn đến lỗi **`AttributeError: 'NoneType' object has no attribute 'value'`**.

---

## 3. Số phận của nút `PX03` cũ sau khi sửa `pop()`

- Sau khi `self.head` chuyển sang trỏ tới nút `PX02`, **không còn biến hay con trỏ nào tham chiếu tới nút `PX03` cũ nữa** (bộ đếm tham chiếu của đối tượng nút `PX03` giảm về `0`).
- Bộ thu gom rác (Garbage Collector / cơ chế đếm tham chiếu) của Python sẽ **tự động giải phóng vùng nhớ** của nút `PX03` cũ ngay lập tức.

---

## 4. Vì sao `peek()` trả về `None` là sai đặc tả?

- **Sai đặc tả:** Theo yêu cầu nghiệp vụ, khi chồng phiếu rỗng, cả `pop()` và `peek()` đều phải ném ngoại lệ `IndexError("ngăn xếp rỗng")` để báo hiệu trạng thái không có dữ liệu. Trả về `None` làm mất sự phân biệt giữa "chồng rỗng" và "giá trị dữ liệu mang giá trị `None`".
- **Tình huống gây lỗi ở màn hình quầy:**
  - Giả sử hệ thống giao diện màn hình quầy hiển thị dòng chữ `"Phiếu trên cùng: " + slips.peek()` hoặc kiểm tra `if slips.peek() != "": in_len_man_hinh(...)`. Khi chồng rỗng, `peek()` trả về `None` khiến chương trình bị sập với lỗi `TypeError: can only concatenate str (not "NoneType") to str`, hoặc hiển thị nhầm `"Phiếu trên cùng: None"` làm nhân viên tưởng có phiếu mã `"None"` đang chờ xử lý.

---

## 5. Độ phức tạp Big-O và vai trò của `_size`

| Phương thức | Độ phức tạp thời gian | Giải thích |
| :--- | :---: | :--- |
| `push(slip)` | **$O(1)$** | Tạo nút mới trỏ vào `head` cũ và cập nhật `head`, cộng `_size` thêm 1. |
| `pop()` | **$O(1)$** | Lấy giá trị ở `head`, dời `head = head.next`, trừ `_size` đi 1. |
| `peek()` | **$O(1)$** | Truy cập trực tiếp `self.head.value`. |
| `size()` | **$O(1)$** | Trả về trực tiếp thuộc tính `self._size`. |

- **Vì sao cần `_size` thay vì đếm nút?**
  - Nếu không duy trì biến `_size`, mỗi lần gọi `size()` để cập nhật màn hình quầy sẽ phải duyệt tuần tự từ `head` đến nút cuối cùng (`None`), tốn **$O(n)$**. Dùng `_size` giúp hàm `size()` luôn đạt **$O(1)$** bất kể chồng có bao nhiêu nghìn phiếu.

---

## 6. Bốn bộ dữ liệu kiểm thử (Test Cases)

| STT | Kịch bản kiểm thử | Thao tác thực hiện | Kết quả mong đợi |
| :---: | :--- | :--- | :--- |
| 1 | **Chồng 1 phiếu** | `push("PX01")` $ightarrow$ `peek()` $ightarrow$ `pop()` | `size() == 1`, `peek() == "PX01"`, `pop() == "PX01"`, sau đó `is_empty() == True` và `size() == 0`. |
| 2 | **`pop` / `peek` trên chồng rỗng** | Khởi tạo `SlipStack()` rỗng $ightarrow$ gọi `pop()` và `peek()` | Cả hai đều ném ngoại lệ `IndexError("ngăn xếp rỗng")`. |
| 3 | **`push` lại sau khi `pop` hết** | `push("PX01")`, `push("PX02")` $ightarrow$ `pop()` 2 lần $ightarrow$ `push("PX03")` | `is_empty()` chuyển từ `True` về `False`, `size() == 1`, `peek() == "PX03"`, `pop() == "PX03"`. |
| 4 | **`peek` hai lần liên tiếp** | `push("PX01")`, `push("PX02")` $ightarrow$ gọi `peek()` 2 lần | Cả hai lần đều trả về `"PX02"`, kích thước `size()` vẫn giữ nguyên bằng `2` (không làm mất phần tử). |

---

## 7. So sánh `SlipStack` (chuỗi nút) với `ArrayStack` (`list`, đỉnh ở cuối)

| Tiêu chí | `SlipStack` (Chuỗi nút - Linked Stack) | `ArrayStack` (Mảng động `list` - đỉnh ở cuối) |
| :--- | :--- | :--- |
| **`push` / `pop`** | **$O(1)$** ổn định trong mọi trường hợp (worst-case). | **$O(1)$ khấu hao (amortized)**; thỉnh thoảng tốn $O(n)$ khi mảng đầy và phải cấp phát lại vùng nhớ mới. |
| **`peek` / `size`** | **$O(1)$** | **$O(1)$** |
| **Bộ nhớ thêm (Overhead)** | Tốn thêm bộ nhớ cho **con trỏ `next`** và header đối tượng `Node` ở **từng phần tử** ($O(n)$ bộ nhớ phụ trội cố định trên mỗi nút). | Không tốn con trỏ cho từng phần tử, nhưng đôi khi dư thừa một phần ô nhớ trống được cấp phát trước ở cuối mảng động. |
| **Tính cục bộ bộ nhớ** | Các nút nằm rải rác trên heap (kém thân thiện với CPU cache). | Các phần tử nằm liền kề nhau (tận dụng tốt CPU cache). |
