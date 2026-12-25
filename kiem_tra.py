"""Bộ tự kiểm tra nhanh các yêu cầu chính của bài Viettel Post."""
import copy
import random
import subprocess
import sys
import time

from bang_ke import make_offices, add_parcel, merge_two, merge_all, in_window


def check_add():
    offices = make_offices()
    assert add_parcel(offices, " 2 ", "vp1009", "09:00") == ("VP1009", "Hà Đông")
    assert offices[1][1][-1] == ("09:00", "VP1009")
    cases = [
        ("Bưu cục phải từ 1 đến 3", lambda: add_parcel(offices, "0", "bad", "99:99")),
        ("Mã bưu phẩm phải có dạng VP và 4 chữ số", lambda: add_parcel(offices, "1", "VT2000", "12:00")),
        ("Mã bưu phẩm đã có: VP1008", lambda: add_parcel(offices, "1", "vp1008", "12:00")),
        ("Giờ phải có dạng HH:MM từ 06:00 đến 21:00", lambda: add_parcel(offices, "1", "VP2000", "21:30")),
        ("Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (11:30)", lambda: add_parcel(offices, "3", "VP2000", "11:00")),
    ]
    for message, task in cases:
        try:
            task()
        except ValueError as error:
            assert str(error) == message
        else:
            raise AssertionError("Thiếu lỗi: " + message)


def check_merge():
    offices = make_offices()
    snapshot = copy.deepcopy(offices)
    rows, count = merge_all(offices)
    assert [code for _, code in rows] == ["VP1003", "VP1001", "VP1002", "VP1004", "VP1006", "VP1005", "VP1007", "VP1008"]
    assert count == 11
    assert offices == snapshot
    one = [("Cầu Giấy", [("07:00", "VP0001")])]
    result = merge_all(one)[0]
    assert result == one[0][1] and result is not one[0][1]
    assert merge_all([]) == ([], 0)
    assert merge_all([("A", []), ("B", [])]) == ([], 0)
    assert merge_two([("08:00", "VP0002")], [("08:00", "VP0001")]) == ([("08:00", "VP0002"), ("08:00", "VP0001")], 1)


def check_window_and_scale():
    offices = make_offices()
    assert [code for _, code in in_window(offices, "07:10", "08:40")] == ["VP1001", "VP1002", "VP1004", "VP1006"]
    assert in_window(offices, "12:00", "21:00") == []
    try:
        in_window(offices, "10:00", "09:00")
    except ValueError as error:
        assert str(error) == "Giờ bắt đầu không được muộn hơn giờ kết thúc"
    else:
        raise AssertionError("Chưa kiểm tra khung giờ ngược")

    rng = random.Random(4)
    big = [("BC%02d" % b, sorted(("%02d:%02d" % (rng.randint(6, 20), rng.randint(0, 59)), "VP%02d%04d" % (b, k)) for k in range(2000))) for b in range(20)]
    started = time.perf_counter()
    rows, _ = merge_all(big)
    elapsed = time.perf_counter() - started
    assert len(rows) == 40000
    assert elapsed < 3, "Trộn 40.000 bưu phẩm vượt quá 3 giây"


def check_cli():
    keys = ["1", "2", "2", "vp1009", "09:30", "2", "1", "VP1001", "12:00", "2", "3", "VP1010", "11:00", "2", "5", "VP1010", "12:00", "3", "4", "07:10", "07:10", "4", "10:00", "09:00", "4", "12:00", "20:00", "8", "5"]
    result = subprocess.run([sys.executable, "main.py"], input="\n".join(keys) + "\n", text=True, capture_output=True, encoding="utf-8", timeout=10)
    assert result.returncode == 0, result.stderr
    output = result.stdout
    expected = ["1. Cầu Giấy: 3 bưu phẩm", "3. Long Biên: 3 bưu phẩm", "Đã nhận VP1009 tại bưu cục Hà Đông", "Lỗi: Mã bưu phẩm đã có: VP1001", "Lỗi: Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (11:30)", "Lỗi: Bưu cục phải từ 1 đến 3", "1. 06:55 | VP1003", "9. 11:30 | VP1008", "Tổng 9 bưu phẩm, 13 phép so sánh", "Lỗi: Giờ bắt đầu không được muộn hơn giờ kết thúc", "Không có bưu phẩm trong khung giờ này", "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.", "Tạm biệt!"]
    position = 0
    for line in expected:
        found = output.find(line, position)
        assert found >= 0, "Không thấy hoặc sai thứ tự: " + line
        position = found + len(line)


if __name__ == "__main__":
    checks = [("Nhận bưu phẩm và thứ tự kiểm tra lỗi", check_add), ("Trộn, cùng giờ, số phép so sánh, không sửa dữ liệu", check_merge), ("Khung giờ và 40.000 bưu phẩm", check_window_and_scale), ("Chạy thử CLI", check_cli)]
    passed = 0
    for name, check in checks:
        try:
            check()
            print("ĐẠT      |", name)
            passed += 1
        except Exception as error:
            print("CHƯA ĐẠT |", name, "-", error)
    print("Kết quả: %d/%d mục đạt" % (passed, len(checks)))
