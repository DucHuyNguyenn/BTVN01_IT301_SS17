"""Công cụ đo và so sánh số phép so sánh của 3 thuật toán sắp xếp cơ bản.

Nhóm hạ tầng tìm kiếm Lazada — dùng chung theo quy trình đo Lesson 04:
- Selection sort
- Bubble sort (có cờ dừng sớm)
- Insertion sort

Lưu ý:
- Kết quả lặp lại được nhờ đối tượng random.Random(seed) độc lập.
- Không sửa trực tiếp list đầu vào của người dùng.
- Không dùng hàm dựng sẵn sắp xếp của Python trong module này.
"""

from __future__ import annotations

import random
import sys

VALID_KINDS = ("xáo trộn", "gần xếp xong", "đã xếp", "xếp ngược")
VALID_ALGORITHMS = ("selection", "bubble", "insertion")
ALGO_LABELS = (
    ("selection", "Selection"),
    ("bubble", "Bubble"),
    ("insertion", "Insertion"),
)


def _sap_xep_noi_bo(data: list[int]) -> list[int]:
    """Trả về bản sao tăng dần của data bằng Insertion sort nội bộ."""
    arr = list(data)
    n = len(arr)
    for i in range(1, n):
        key = arr[i]
        j = i - 1
        while j >= 0 and arr[j] > key:
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = key
    return arr


def make_data(kind: str, n: int, seed: int = 15) -> list[int]:
    """Tạo list gồm n số nguyên khác nhau theo loại dữ liệu yêu cầu.

    Các loại hợp lệ:
        - "xáo trộn": mẫu ngẫu nhiên n phần tử từ range(max(1000, 10 * n)).
        - "đã xếp": dữ liệu xáo trộn đã xếp tăng dần.
        - "xếp ngược": dữ liệu đã xếp đảo ngược giảm dần.
        - "gần xếp xong": dữ liệu đã xếp rồi đổi chỗ 5 cặp kề nhau bằng Random(seed + 1).
    """
    if kind not in VALID_KINDS:
        raise ValueError(f"Loại dữ liệu không hợp lệ: {kind}")

    base = random.Random(seed).sample(range(max(1000, 10 * n)), n)
    if kind == "xáo trộn":
        return base

    asc_data = _sap_xep_noi_bo(base)
    if kind == "đã xếp":
        return asc_data
    if kind == "xếp ngược":
        return asc_data[::-1]

    # kind == "gần xếp xong"
    near_sorted = list(asc_data)
    if n >= 2:
        rng = random.Random(seed + 1)
        for _ in range(5):
            k = rng.randrange(n - 1)
            near_sorted[k], near_sorted[k + 1] = near_sorted[k + 1], near_sorted[k]
    return near_sorted


def _count_selection(arr: list[int]) -> int:
    """Đếm số phép so sánh hai phần tử khi chạy Selection sort trên arr."""
    n = len(arr)
    comparisons = 0
    for i in range(n - 1):
        min_index = i
        for j in range(i + 1, n):
            comparisons += 1
            if arr[j] < arr[min_index]:
                min_index = j
        if min_index != i:
            arr[i], arr[min_index] = arr[min_index], arr[i]
    return comparisons


def _count_bubble(arr: list[int]) -> int:
    """Đếm số phép so sánh hai phần tử khi chạy Bubble sort có cờ dừng sớm."""
    n = len(arr)
    comparisons = 0
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            comparisons += 1
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
        if not swapped:
            break
    return comparisons


def _count_insertion(arr: list[int]) -> int:
    """Đếm số phép so sánh hai phần tử khi chạy Insertion sort trên arr."""
    n = len(arr)
    comparisons = 0
    for i in range(1, n):
        key = arr[i]
        j = i - 1
        while j >= 0:
            comparisons += 1
            if arr[j] > key:
                arr[j + 1] = arr[j]
                j -= 1
            else:
                break
        arr[j + 1] = key
    return comparisons


def count(algorithm: str, data: list[int]) -> int:
    """Trả về số phép so sánh hai phần tử khi xếp một bản chép của data.

    Không bao giờ thay đổi list data gốc người dùng truyền vào.
    """
    if algorithm not in VALID_ALGORITHMS:
        raise ValueError(f"Thuật toán không hợp lệ: {algorithm}")

    arr_copy = list(data)
    if algorithm == "selection":
        return _count_selection(arr_copy)
    if algorithm == "bubble":
        return _count_bubble(arr_copy)
    return _count_insertion(arr_copy)


def growth(algorithm: str, kind: str, n: int) -> str:
    """Đo số phép so sánh khi kích thước tăng gấp đôi từ n lên 2n."""
    if n < 2:
        return "Không đủ dữ liệu"

    count_n = count(algorithm, make_data(kind, n))
    count_2n = count(algorithm, make_data(kind, 2 * n))
    if count_n == 0:
        return "Không đủ dữ liệu"

    ratio = count_2n / count_n
    return f"{count_n} -> {count_2n} (×{ratio:.2f})"


def recommend(n: int) -> str:
    """Đo cả 3 thuật toán trên đủ 4 loại dữ liệu và trả về báo cáo 4 dòng."""
    kind_order = ("xáo trộn", "gần xếp xong", "đã xếp", "xếp ngược")
    lines: list[str] = []

    for kind in kind_order:
        data = make_data(kind, n)
        counts = [count(algo_key, data) for algo_key, _ in ALGO_LABELS]
        min_count = min(counts)

        winners = [
            label
            for (_, label), val in zip(ALGO_LABELS, counts)
            if val == min_count
        ]
        if len(winners) == len(ALGO_LABELS):
            best_text = "như nhau"
        else:
            best_text = " hoặc ".join(winners)

        lines.append(f"{kind}: {counts[0]} / {counts[1]} / {counts[2]} -> {best_text}")

    return "\n".join(lines)


def _configure_utf8_stdout() -> None:
    """Đảm bảo in đúng dấu tiếng Việt và ký tự × trên terminal Windows."""
    if sys.stdout is not None and hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except (OSError, ValueError):
            pass


if __name__ == "__main__":
    _configure_utf8_stdout()

    print(recommend(100))
    print(f"Insertion, gần xếp xong: {growth('insertion', 'gần xếp xong', 100)}")
    print(f"Selection, đã xếp: {growth('selection', 'đã xếp', 100)}")
    print(f"n = 1: {growth('insertion', 'xáo trộn', 1)}")

    sample_data = make_data("xáo trộn", 5)
    before = list(sample_data)
    comparisons = count("bubble", sample_data)
    print(f"{before} {comparisons} {sample_data}")

    try:
        count("heap", sample_data)
    except ValueError as err:
        print(err)

    try:
        make_data("ngẫu nhiên", 5)
    except ValueError as err:
        print(err)
