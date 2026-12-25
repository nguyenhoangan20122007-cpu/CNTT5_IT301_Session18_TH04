"""Chương trình menu dòng lệnh bảng kê bưu phẩm Viettel Post."""
from bang_ke import make_offices, add_parcel, merge_all, in_window


def show_menu():
    """In menu chính."""
    print()
    print("===== VIETTEL POST - BẢNG KÊ BƯU PHẨM =====")
    print("1. Xem các bưu cục")
    print("2. Nhận bưu phẩm")
    print("3. Xem bảng kê chung")
    print("4. Xem bưu phẩm trong khung giờ")
    print("5. Thoát")


def show_rows(rows):
    """In các dòng của bảng kê."""
    for index, (time, code) in enumerate(rows, 1):
        print("%d. %s | %s" % (index, time, code))


def main():
    """Vòng lặp menu; lỗi thao tác được thông báo và chương trình tiếp tục."""
    offices = make_offices()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            for index, (name, parcels) in enumerate(offices, 1):
                print("%d. %s: %d bưu phẩm" % (index, name, len(parcels)))
        elif choice == "2":
            office_text = input("Bưu cục số: ")
            code = input("Mã bưu phẩm: ")
            time_text = input("Giờ nhận (HH:MM): ")
            try:
                normalized_code, office_name = add_parcel(
                    offices, office_text, code, time_text
                )
                print("Đã nhận %s tại bưu cục %s" % (normalized_code, office_name))
            except ValueError as error:
                print("Lỗi: %s" % error)
        elif choice == "3":
            rows, comparisons = merge_all(offices)
            show_rows(rows)
            print("Tổng %d bưu phẩm, %d phép so sánh" % (len(rows), comparisons))
        elif choice == "4":
            start_text = input("Giờ bắt đầu (HH:MM): ")
            end_text = input("Giờ kết thúc (HH:MM): ")
            try:
                rows = in_window(offices, start_text, end_text)
                if rows:
                    show_rows(rows)
                else:
                    print("Không có bưu phẩm trong khung giờ này")
            except ValueError as error:
                print("Lỗi: %s" % error)
        elif choice == "5":
            print("Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
