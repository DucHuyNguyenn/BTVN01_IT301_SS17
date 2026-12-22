# PHÂN TÍCH VÀ THIẾT KẾ — CÔNG CỤ ĐO `phong_do.py` (LAZADA)

## 1. Bối cảnh & Mục tiêu
Nhóm hạ tầng tìm kiếm của Lazada cần một công cụ đo dùng chung (`phong_do.py`) để đánh giá khách quan các đề xuất đổi thuật toán sắp xếp theo đúng phương pháp của Lesson 04:
- Dùng **số phép so sánh hai phần tử** (độc lập với tốc độ CPU, bộ nhớ đệm hay hệ điều hành).
- Đo trên đủ **4 loại dữ liệu**: `xáo trộn`, `gần xếp xong`, `đã xếp`, `xếp ngược`.
- Kiểm tra **tỉ lệ tăng trưởng** khi kích thước `n` tăng gấp đôi (`n → 2n`).
- Đảm bảo **tính lặp lại được** (cùng tham số cho cùng dữ liệu và số đếm) và **không sửa đổi dữ liệu gốc** người dùng truyền vào.
- Không sử dụng `sort()` hay `sorted()` trong `phong_do.py`.

---

## 2. Phân tích Input / Output của 4 hàm

| Hàm | Input (Trường hợp thường) | Output (Trường hợp thường) | Trường hợp bẫy / Ngoại lệ | Output khi gặp bẫy |
|---|---|---|---|---|
| **`make_data(kind, n, seed=15)`** | `kind` thuộc `{"xáo trộn", "gần xếp xong", "đã xếp", "xếp ngược"}`; `n >= 0`; `seed` là số nguyên (mặc định `15`). | `list[int]` gồm `n` số nguyên khác nhau được sinh lặp lại được từ `random.Random(seed).sample(range(max(1000, 10 * n)), n)`. | - **Bẫy 1 (lặp lại được):** Gọi hai lần cùng `(kind, n, seed)`.<br>- **Bẫy 3 (loại sai):** `kind = "ngẫu nhiên"`.<br>- **Bẫy 5 (`n < 2`):** `n = 0` hoặc `n = 1` với `kind = "gần xếp xong"`. | - Bẫy 1: Hai lần trả về cùng một `list` giống hệt nhau.<br>- Bẫy 3: Ném `ValueError("Loại dữ liệu không hợp lệ: ngẫu nhiên")`.<br>- Bẫy 5: `n = 0` trả `[]`; `n = 1` trả list 1 phần tử (`[988]` với `seed=15`), **không** gọi `randrange(0)`. |
| **`count(algorithm, data)`** | `algorithm` thuộc `{"selection", "bubble", "insertion"}`; `data: list[int]`. | `int` là tổng số phép so sánh hai phần tử khi sắp xếp tăng dần một bản chép của `data` (đếm cả lần không đổi chỗ và lần làm vòng dịch `while` dừng). | - **Bẫy 2 (không sửa dữ liệu):** Gọi liên tiếp nhiều lần trên cùng `data`.<br>- **Bẫy 3 (tên sai):** `algorithm = "heap"`.<br>- **Bẫy 5 (`data` nhỏ):** `[]` hoặc `[7]`. | - Bẫy 2: `data` gốc giữ nguyên thứ tự sau mọi lần gọi; 3 lần gọi liên tiếp cho cùng số đếm.<br>- Bẫy 3: Ném `ValueError("Thuật toán không hợp lệ: heap")`.<br>- Bẫy 5: Cả 3 thuật toán đều trả về `0`. |
| **`growth(algorithm, kind, n)`** | `algorithm` hợp lệ, `kind` hợp lệ, `n >= 2`. | Chuỗi `"<đếm_n> -> <đếm_2n> (×<tỉ lệ 2 chữ số thập phân>)"`, ví dụ `"4950 -> 19900 (×4.02)"`. | - **Bẫy 3 (tên sai):** `algorithm` hoặc `kind` sai khi `n >= 2`.<br>- **Bẫy 5 (`n < 2`):** `n = 1`, `n = 0` (tránh chia cho `0`). | - Bẫy 3: Lan truyền `ValueError` đúng thông báo từ `count`/`make_data`.<br>- Bẫy 5: Trả chuỗi `"Không đủ dữ liệu"`, không ném `ZeroDivisionError`. |
| **`recommend(n)`** | `n >= 0` (mặc định bài toán thử với `n = 100`). | Chuỗi 4 dòng theo thứ tự `xáo trộn`, `gần xếp xong`, `đã xếp`, `xếp ngược`; mỗi dòng dạng `"<loại>: <Sel> / <Bub> / <Ins> -> <kết luận>"`. | - **Bẫy 1:** `recommend(100)` khớp số Lesson 04.<br>- **Bẫy 4 (hòa):** 2 thuật toán bằng nhau (ví dụ `đã xếp`) hoặc cả 3 bằng nhau (`xếp ngược`).<br>- **Bẫy 5 (`n = 0` hoặc `n = 1`).** | - Bẫy 4: Hòa 2 nối bằng `" hoặc "` theo thứ tự Selection, Bubble, Insertion (`Bubble hoặc Insertion`); hòa cả 3 ghi `"như nhau"`.<br>- Bẫy 5: Cả 3 đều `0` → mọi dòng kết thúc bằng `-> như nhau`. |

---

## 3. Quy trình đo từng bước (theo Lesson 04) và ánh xạ vào `phong_do.py`

| Bước | Nội dung trong quy trình đo (Lesson 04) | Hàm / Thành phần đảm nhiệm trong `phong_do.py` |
|---|---|---|
| **B1. Chọn phép toán đếm** | Chọn **phép so sánh hai phần tử dữ liệu** (`arr[j] < arr[min_index]`, `arr[j] > arr[j + 1]`, `arr[j] > key`) vì chi phí ổn định và không phụ thuộc phần cứng máy đo. | Ba hàm nội bộ `_count_selection`, `_count_bubble`, `_count_insertion` — biến `comparisons += 1` đặt **ngay trên dòng so sánh**. |
| **B2. Xác định bộ dữ liệu thử** | Dùng đủ 4 dạng dữ liệu đại diện: `xáo trộn`, `gần xếp xong` (đổi 5 cặp kề bằng `Random(seed + 1)`), `đã xếp`, `xếp ngược`, cùng kích thước `n = 100` (và `2n = 200`). | `make_data(kind, n, seed=15)` dùng hàm nội bộ `_sap_xep_noi_bo` (Insertion sort), không gọi `sort()`/`sorted()`. |
| **B3. Đo trên cùng đầu vào sạch** | Đảm bảo mỗi thuật toán chạy trên bản sao độc lập của **cùng một list** để không bị sai lệch do thuật toán trước đã sắp xếp sẵn dữ liệu. | `count(algorithm, data)` tạo `arr_copy = list(data)` trước khi chạy bộ đếm; `recommend(n)` gọi `make_data(kind, n)` một lần rồi truyền cùng `data` cho cả 3 thuật toán. |
| **B4. So sánh giữa các thuật toán** | Đặt số phép so sánh của Selection / Bubble (dừng sớm) / Insertion cạnh nhau trên từng loại dữ liệu để xác định thuật toán ít phép so sánh nhất (xử lý cả trường hợp hòa). | `recommend(n)`. |
| **B5. Kiểm tra tốc độ tăng trưởng** | Gấp đôi kích thước từ `n` lên `2n`, tính tỉ lệ `count_2n / count_n` (~`×4` gợi ý $O(n^2)$, ~`×2` gợi ý $O(n)$). | `growth(algorithm, kind, n)` (kèm chặn `n < 2` và `count_n == 0` để tránh chia cho 0). |
| **B6. Rút ra kết luận kỹ thuật** | Tổng hợp kết quả `recommend(100)` và `growth(...)` thành khuyến nghị chọn thuật toán theo từng đặc thù dữ liệu cho nhóm. | Báo cáo phân tích tại Mục 6 của tài liệu này. |

---

## 4. Lý do thiết kế quan trọng

### 4.1. Vì sao `make_data` phải dùng `random.Random(seed)` riêng thay vì `random.sample` trực tiếp?
- Hàm toàn cục `random.sample(...)` dùng **bộ sinh số ngẫu nhiên dùng chung** của cả tiến trình Python. Nếu gọi `random.seed(15)` toàn cục, bất kỳ đoạn code hay thư viện nào khác gọi `random` ở nơi khác trong cùng chương trình (kể cả khi `pytest` chạy các test khác thứ tự) đều có thể làm lệch trạng thái sinh số hoặc ngược lại bị `make_data` ghi đè seed.
- Dùng đối tượng cục bộ `random.Random(seed)` (và `random.Random(seed + 1)` riêng cho 5 lần đổi cặp kề của `"gần xếp xong"`) cô lập hoàn toàn trạng thái ngẫu nhiên: cùng tham số `(kind, n, seed)` luôn cho ra cùng một `list`, bảo đảm **tính lặp lại tuyệt đối** (Bẫy 1) mà không gây tác dụng phụ ra ngoài.

### 4.2. Vì sao `count` phải sắp xếp trên bản chép (`list(data)`)?
- Cả 3 thuật toán Selection, Bubble và Insertion đều sắp xếp **tại chỗ** (hoán đổi/dịch trực tiếp các phần tử trong list).
- Nếu không sao chép trước, việc gọi `count("bubble", data)` sẽ làm biến đổi `data` gốc thành danh sách đã xếp tăng dần:
  - Phá hỏng dữ liệu thật của trang sản phẩm Lazada mà người gọi đang giữ tham chiếu.
  - Làm sai kết quả của các lần đo kế tiếp (ví dụ gọi `count("insertion", data)` ngay sau đó sẽ đo nhầm trên mảng đã xếp và ra `n - 1` thay vì số đếm của mảng xáo trộn).

---

## 5. Chạy tay `count` trên `[13, 10, 14]`

Gọi `n = 3`, chỉ số hợp lệ `0, 1, 2`. Cả ba thuật toán chạy trên bản sao `[13, 10, 14]`:

### 5.1. Selection sort (`_count_selection`)
- **Lượt `i = 0`** (`min_index = 0`, `arr[0] = 13`):
  1. Phép so #1: `arr[1] = 10 < arr[0] = 13` → `True` (cập nhật `min_index = 1`).
  2. Phép so #2: `arr[2] = 14 < arr[1] = 10` → `False`.
  - Đổi chỗ `arr[0]` và `arr[1]` → `[10, 13, 14]`.
- **Lượt `i = 1`** (`min_index = 1`, `arr[1] = 13`):
  3. Phép so #3: `arr[2] = 14 < arr[1] = 13` → `False`.
  - Không đổi chỗ → `[10, 13, 14]`.
- **Tổng số phép so sánh:** **`3`**.

### 5.2. Bubble sort có cờ dừng sớm (`_count_bubble`)
- **Lượt `i = 0`** (`swapped = False`):
  1. Phép so #1: `arr[0] = 13 > arr[1] = 10` → `True` → đổi chỗ thành `[10, 13, 14]`, đặt `swapped = True`.
  2. Phép so #2: `arr[1] = 13 > arr[2] = 14` → `False`.
- **Lượt `i = 1`** (`swapped = False`):
  3. Phép so #3: `arr[0] = 10 > arr[1] = 13` → `False`.
  - Kết thúc lượt không có đổi chỗ (`swapped == False`) → **dừng sớm (`break`)**.
- **Tổng số phép so sánh:** **`3`**.

### 5.3. Insertion sort (`_count_insertion`)
- **Lượt `i = 1`** (`key = 10`, `j = 0`):
  1. Phép so #1: `arr[0] = 13 > key = 10` → `True` → dịch `13` sang `arr[1]` (`[13, 13, 14]`), giảm `j = -1`.
  - `j >= 0` sai nên thoát vòng `while` (không so sánh thêm hai phần tử). Chèn `key = 10` vào `arr[0]` → `[10, 13, 14]`.
- **Lượt `i = 2`** (`key = 14`, `j = 1`):
  2. Phép so #2: `arr[1] = 13 > key = 14` → `False` → **dừng vòng dịch (`break`)**.
  - Chèn `key = 14` vào `arr[2]` → `[10, 13, 14]`.
- **Tổng số phép so sánh:** **`2`**.

*(Đối chiếu bằng `phong_do.count` trên Python: Selection = `3`, Bubble = `3`, Insertion = `2`.)*

---

## 6. Đọc kết quả `recommend(100)`, hai dòng `growth` & Kết luận gửi nhóm

### 6.1. Kết quả chạy thực tế `python phong_do.py`
```text
xáo trộn: 4950 / 4830 / 2388 -> Insertion
gần xếp xong: 4950 / 294 / 104 -> Insertion
đã xếp: 4950 / 99 / 99 -> Bubble hoặc Insertion
xếp ngược: 4950 / 4950 / 4950 -> như nhau
Insertion, gần xếp xong: 104 -> 204 (×1.96)
Selection, đã xếp: 4950 -> 19900 (×4.02)
```

*(Số đo bổ sung để đối chiếu xu hướng: `Bubble, đã xếp: 99 -> 199 (×2.01)`; `Insertion, đã xếp: 99 -> 199 (×2.01)`; `Bubble, xáo trộn: 4830 -> 19834 (×4.11)`; `Insertion, xáo trộn: 2388 -> 9833 (×4.12)`; `Insertion, xếp ngược: 4950 -> 19900 (×4.02)`; `Bubble, gần xếp xong: 294 -> 397 (×1.35)`.)*

### 6.2. Dấu hiệu $O(n^2)$ và $O(n)$ qua tỉ lệ khi gấp đôi `n`
- **Dấu hiệu $O(n^2)$ (`~×4`):** `Selection, đã xếp: 4950 -> 19900 (×4.02)` — khi `n` tăng gấp đôi từ `100` lên `200`, số phép so sánh tăng khoảng **4 lần** đúng theo $rac{n(n-1)}{2}$ ($rac{200 	imes 199}{100 	imes 99} pprox 4{,}02$). Tương tự trên dữ liệu xáo trộn hoặc xếp ngược, cả ba thuật toán đều có tỉ lệ xấp xỉ `×4,02` đến `×4,12`.
- **Dấu hiệu $O(n)$ (`~×2`):** `Insertion, gần xếp xong: 104 -> 204 (×1.96)` — khi `n` tăng gấp đôi, số phép so sánh chỉ tăng gần **2 lần** (chi phí nền là $n - 1$, cộng tối đa vài phép so sánh do 5 cặp kề bị đổi chỗ; khi `n` tăng gấp đôi thì 5 cặp đổi chỗ vẫn cố định nên số phép so sánh tăng xấp xỉ tuyến tính).

### 6.3. Kết luận & Khuyến nghị gửi nhóm hạ tầng tìm kiếm Lazada
1. **Dữ liệu gần xếp xong** (phổ biến nhất trên các trang đã sắp sẵn theo giá/lượt bán và chỉ vừa cập nhật vài sản phẩm): **Ưu tiên `Insertion sort`** (`104` phép so sánh, thấp hơn Bubble `294` gần 3 lần và thấp hơn Selection `4950` gần 48 lần).
2. **Dữ liệu đã xếp sẵn**: **`Bubble sort (dừng sớm)` hoặc `Insertion sort`** đều đạt mức tối ưu **`99`** phép so sánh ($O(n)$). Không dùng `Selection sort` vì vẫn phải quét đủ `4950` phép so sánh.
3. **Dữ liệu xáo trộn (trong phạm vi 3 thuật toán cơ bản)**: **`Insertion sort`** hiệu quả nhất (`2388` so với `4830` và `4950`, giảm khoảng một nửa do dừng sớm ở từng lượt chèn). Tuy nhiên tỉ lệ khi gấp đôi `n` vẫn là `×4,12` ($O(n^2)$), nên với màn hình lớn (hàng nghìn đến hàng chục nghìn sản phẩm), nhóm nên chuyển sang thuật toán $O(n \log n)$ (Merge sort / Timsort).
4. **Dữ liệu xếp ngược**: Cả ba thuật toán đều bằng nhau ở mức xấu nhất **`4950`** ($O(n^2)$) — **không** chọn bất kỳ thuật toán nào trong ba loại này cho dữ liệu ngược kích thước lớn.

---

## 7. Bộ dữ liệu thử (phủ đủ 5 bẫy)

| STT | Bẫy kiểm thử | Đầu vào | Kết quả mong đợi | Kết quả chạy thật | Đánh giá |
|---|---|---|---|---|---|
| 1 | **Bẫy 1 — Lặp lại được** | `make_data("xáo trộn", 5)` gọi 2 lần | Hai lần trả về cùng list `[988, 213, 11, 533, 753]` | `[988, 213, 11, 533, 753]` (khớp 100%) | Đạt |
| 2 | **Bẫy 1 — Khớp Lesson 04** | `recommend(100)` | 4 dòng đúng số `4950/4830/2388`, `4950/294/104`, `4950/99/99`, `4950/4950/4950` | Trùng khớp từng ký tự với kịch bản mẫu | Đạt |
| 3 | **Bẫy 2 — Không sửa dữ liệu** | `d = [988, 213, 11, 533, 753]`, gọi `count("bubble", d)` 3 lần | Cả 3 lần đều trả `9`; `d` vẫn là `[988, 213, 11, 533, 753]` | `9`, `9`, `9`; `d` giữ nguyên `[988, 213, 11, 533, 753]` | Đạt |
| 4 | **Bẫy 3 — Tên thuật toán sai** | `count("heap", [3, 1, 2])` | Ném `ValueError: Thuật toán không hợp lệ: heap` | `ValueError: Thuật toán không hợp lệ: heap` | Đạt |
| 5 | **Bẫy 3 — Loại dữ liệu sai** | `make_data("ngẫu nhiên", 5)` | Ném `ValueError: Loại dữ liệu không hợp lệ: ngẫu nhiên` | `ValueError: Loại dữ liệu không hợp lệ: ngẫu nhiên` | Đạt |
| 6 | **Bẫy 4 — Hòa 2 & 3 bên** | `recommend(100)` (dòng `đã xếp` và `xếp ngược`) | `đã xếp` → `Bubble hoặc Insertion`; `xếp ngược` → `như nhau` | Đúng: `đã xếp: 4950 / 99 / 99 -> Bubble hoặc Insertion`; `xếp ngược: 4950 / 4950 / 4950 -> như nhau` | Đạt |
| 7 | **Bẫy 5 — List rỗng & 1 phần tử** | `count("selection", [])`, `count("bubble", [7])`, `count("insertion", [7])` | Cả ba đều trả về `0`; `make_data("gần xếp xong", 0/1)` không lỗi | `0`, `0`, `0`; `[]`, `[988]` | Đạt |
| 8 | **Bẫy 5 — `growth` với `n = 1`** | `growth("insertion", "xáo trộn", 1)` | `"Không đủ dữ liệu"` (không chia cho `0`) | `"Không đủ dữ liệu"` | Đạt |
| 9 | **Bổ sung — Chạy tay `[13, 10, 14]`** | `count` cho 3 thuật toán trên `[13, 10, 14]` | Selection `3`, Bubble `3`, Insertion `2` | `3`, `3`, `2` | Đạt |

---

## 8. Phân tích độ phức tạp (Big-O thời gian)

| Hàm / Thuật toán | Trường hợp tốt nhất | Trường hợp xấu nhất | Giải thích ngắn gọn |
|---|---|---|---|
| **`count("selection", data)`** | **$O(n^2)$** | **$O(n^2)$** | Hai vòng lặp cố định theo `n`, không có dừng sớm; luôn thực hiện đúng $rac{n(n-1)}{2}$ phép so sánh (cộng $O(n)$ cho bước sao chép `list(data)`). |
| **`count("bubble", data)`** *(có cờ dừng sớm)* | **$O(n)$** | **$O(n^2)$** | Đã xếp sẵn: chạy 1 lượt (`n - 1` phép so sánh) rồi `break`. Xếp ngược: chạy đủ $rac{n(n-1)}{2}$ phép so sánh. |
| **`count("insertion", data)`** | **$O(n)$** | **$O(n^2)$** | Đã xếp sẵn: mỗi lượt so sánh đúng 1 lần rồi `break` (`n - 1` phép so sánh). Xếp ngược: dịch toàn bộ phần đã xếp ở mọi lượt ($rac{n(n-1)}{2}$ phép so sánh). |
| **`recommend(n)`** | **$O(n^2)$** | **$O(n^2)$** | Với mỗi trong 4 loại dữ liệu (hằng số `4`): `make_data` tốn $O(n)$ (xáo trộn) đến $O(n^2)$ (vì `_sap_xep_noi_bo` dùng Insertion sort nội bộ), rồi chạy `count` cho cả 3 thuật toán — trong đó Selection sort luôn tốn $O(n^2)$. Do đó tổng thời gian của `recommend(n)` luôn là **$O(n^2)$**. |

*(Về bộ nhớ phụ: `count` tốn $O(n)$ cho bản chép `arr_copy = list(data)`; `make_data` và `recommend` tốn $O(n)$ để chứa list dữ liệu kích thước `n`.)*
