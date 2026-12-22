"""Bộ kiểm thử pytest 5 mục cho phong_do.py (phủ đủ 5 bẫy dữ liệu).

Lưu ý: Đặt tên riêng để không ghi đè file test có sẵn của đề (nếu có).
"""

import ast
import os

import pytest

import phong_do


def test_bay_1_lap_lai_duoc():
    """Bẫy 1: make_data cùng tham số ra cùng list; recommend(100) khớp số Lesson 04."""
    for kind in ("xáo trộn", "gần xếp xong", "đã xếp", "xếp ngược"):
        first = phong_do.make_data(kind, 100)
        second = phong_do.make_data(kind, 100)
        assert first == second
        assert len(first) == 100
        assert len(set(first)) == 100

    assert phong_do.make_data("đã xếp", 100) == sorted(phong_do.make_data("xáo trộn", 100))
    assert phong_do.make_data("xếp ngược", 100) == list(reversed(phong_do.make_data("đã xếp", 100)))

    expected_lines = [
        "xáo trộn: 4950 / 4830 / 2388 -> Insertion",
        "gần xếp xong: 4950 / 294 / 104 -> Insertion",
        "đã xếp: 4950 / 99 / 99 -> Bubble hoặc Insertion",
        "xếp ngược: 4950 / 4950 / 4950 -> như nhau",
    ]
    assert phong_do.recommend(100).splitlines() == expected_lines


def test_bay_2_khong_sua_du_lieu_va_khong_dung_sort():
    """Bẫy 2: count không sửa list gốc; gọi 3 lần liên tiếp cùng kết quả; cấm sort/sorted."""
    original = phong_do.make_data("xáo trộn", 5)
    snapshot = list(original)

    r1 = phong_do.count("bubble", original)
    assert original == snapshot
    r2 = phong_do.count("bubble", original)
    assert original == snapshot
    r3 = phong_do.count("bubble", original)
    assert original == snapshot
    assert r1 == r2 == r3 == 9

    assert phong_do.count("selection", original) == 10
    assert original == snapshot
    assert phong_do.count("insertion", original) >= 4
    assert original == snapshot

    # Xác minh mã nguồn phong_do.py không gọi sort() hoặc sorted()
    module_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "phong_do.py")
    with open(module_path, "r", encoding="utf-8") as f:
        tree = ast.parse(f.read(), filename=module_path)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                assert node.func.id != "sorted", "phong_do.py không được gọi sorted()"
            elif isinstance(node.func, ast.Attribute):
                assert node.func.attr != "sort", "phong_do.py không được gọi .sort()"


def test_bay_3_ten_sai():
    """Bẫy 3: Thuật toán hoặc loại dữ liệu không hợp lệ báo ValueError đúng thông báo."""
    with pytest.raises(ValueError) as exc_algo:
        phong_do.count("heap", [3, 1, 2])
    assert str(exc_algo.value) == "Thuật toán không hợp lệ: heap"

    with pytest.raises(ValueError) as exc_kind:
        phong_do.make_data("ngẫu nhiên", 5)
    assert str(exc_kind.value) == "Loại dữ liệu không hợp lệ: ngẫu nhiên"


def test_bay_4_hoa_va_growth():
    """Bẫy 4: Xử lý hòa 2 bên, hòa 3 bên và tỉ lệ tăng trưởng khi n gấp đôi."""
    lines = phong_do.recommend(100).splitlines()
    assert lines[2] == "đã xếp: 4950 / 99 / 99 -> Bubble hoặc Insertion"
    assert lines[3] == "xếp ngược: 4950 / 4950 / 4950 -> như nhau"

    assert phong_do.growth("insertion", "gần xếp xong", 100) == "104 -> 204 (×1.96)"
    assert phong_do.growth("selection", "đã xếp", 100) == "4950 -> 19900 (×4.02)"


def test_bay_5_du_lieu_qua_nho():
    """Bẫy 5: List rỗng/1 phần tử cho 0 phép so sánh; growth(n=1) không chia cho 0."""
    for algo in ("selection", "bubble", "insertion"):
        assert phong_do.count(algo, []) == 0
        assert phong_do.count(algo, [7]) == 0

    for kind in ("xáo trộn", "gần xếp xong", "đã xếp", "xếp ngược"):
        assert phong_do.make_data(kind, 0) == []
        assert len(phong_do.make_data(kind, 1)) == 1

    assert phong_do.growth("insertion", "xáo trộn", 1) == "Không đủ dữ liệu"
    assert phong_do.growth("bubble", "đã xếp", 0) == "Không đủ dữ liệu"
