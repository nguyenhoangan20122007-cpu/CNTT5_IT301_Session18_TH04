"""Nghiep vu bang ke buu pham Viettel Post."""
import re


def make_offices():
    """Có sẵn. Dữ liệu mẫu: list các cặp (tên bưu cục, list (giờ nhận, mã bưu phẩm) đã xếp theo giờ)."""
    return [("Cầu Giấy", [("07:10", "VP1001"), ("08:40", "VP1004"), ("10:05", "VP1007")]),
            ("Hà Đông", [("07:10", "VP1002"), ("09:00", "VP1005")]),
            ("Long Biên", [("06:55", "VP1003"), ("08:40", "VP1006"), ("11:30", "VP1008")])]


def check_time(text):
    """Có sẵn. Giờ dạng HH:MM từ 06:00 đến 21:00; sai thì ValueError."""
    t = text.strip()
    if not (len(t) == 5 and t[2] == ":" and t[:2].isdigit() and t[3:].isdigit()) or int(t[3:]) > 59 \
            or not "06:00" <= t <= "21:00":
        raise ValueError("Giờ phải có dạng HH:MM từ 06:00 đến 21:00")
    return t


def add_parcel(offices, office_text, code, time_text):
    """Thêm bưu phẩm vào bưu cục; kiểm tra đúng thứ tự yêu cầu."""
    try:
        office_number = int(office_text.strip())
    except (ValueError, AttributeError):
        office_number = 0
    if not 1 <= office_number <= len(offices):
        raise ValueError(f"Bưu cục phải từ 1 đến {len(offices)}")

    normalized_code = code.strip().upper()
    if re.fullmatch(r"VP\d{4}", normalized_code) is None:
        raise ValueError("Mã bưu phẩm phải có dạng VP và 4 chữ số")

    for _, parcels in offices:
        for _, old_code in parcels:
            if old_code.upper() == normalized_code:
                raise ValueError(f"Mã bưu phẩm đã có: {normalized_code}")

    normalized_time = check_time(time_text)
    parcels = offices[office_number - 1][1]
    if parcels and normalized_time < parcels[-1][0]:
        raise ValueError(
            "Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (%s)" % parcels[-1][0]
        )

    parcels.append((normalized_time, normalized_code))
    return normalized_code, offices[office_number - 1][0]


def merge_two(left, right):
    """Trộn hai list đã xếp; cùng giờ lấy phần tử left trước."""
    merged = []
    i = 0
    j = 0
    comparisons = 0
    while i < len(left) and j < len(right):
        comparisons += 1
        if left[i][0] <= right[j][0]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged, comparisons


def merge_all(offices):
    """Trộn lần lượt từng bưu cục; trả list mới và tổng phép so sánh."""
    result = []
    total_comparisons = 0
    for _, parcels in offices:
        result, comparisons = merge_two(result, parcels)
        total_comparisons += comparisons
    return result, total_comparisons


def in_window(offices, start_text, end_text):
    """Lấy các bưu phẩm trong khung giờ, tính cả hai đầu."""
    start_time = check_time(start_text)
    end_time = check_time(end_text)
    if start_time > end_time:
        raise ValueError("Giờ bắt đầu không được muộn hơn giờ kết thúc")
    rows, _ = merge_all(offices)
    return [(time, code) for time, code in rows if start_time <= time <= end_time]
