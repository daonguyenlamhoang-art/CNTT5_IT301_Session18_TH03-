"""Chương trình menu dòng lệnh lịch suất chiếu CGV. Chạy: python main.py"""
from suat_chieu import make_shows, sort_shows, book, still_open


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== CGV - LỊCH SUẤT CHIẾU =====")
    print("1. Xem lịch theo tiêu chí")
    print("2. Đặt vé")
    print("3. Xem suất còn vé")
    print("4. Thoát")


def show_rows(rows):
    """Có sẵn. In từng dòng "1. S02 | 09:15 | P1 | Doraemon | 120 ghế"."""
    for k, (code, film, time, room, seats) in enumerate(rows, 1):
        print("%d. %s | %s | P%d | %s | %d ghế" % (k, code, time, room, film, seats))


def show_criteria_menu():
    """In menu phụ chọn tiêu chí sắp xếp."""
    print("1. Theo giờ chiếu")
    print("2. Nhiều ghế trống nhất")
    print("3. Theo tên phim")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-4; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    # Khởi tạo lịch 6 suất chiếu mẫu theo thứ tự lên lịch
    shows = make_shows()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-4): ").strip()
        except (EOFError, KeyboardInterrupt):
            break

        if choice == "1":
            # In menu phụ, đọc tiêu chí 1-3 và hiển thị lịch trên bản chép
            show_criteria_menu()
            try:
                criterion = input("Chọn tiêu chí (1-3): ")
            except (EOFError, KeyboardInterrupt):
                break
            try:
                rows = sort_shows(shows, criterion)
                show_rows(rows)
            except ValueError as err:
                print("Lỗi: %s" % err)
        elif choice == "2":
            # Đọc mã suất và số vé, gọi hàm book để kiểm tra và trừ ghế trống
            try:
                code = input("Mã suất: ")
                seats_text = input("Số vé: ")
            except (EOFError, KeyboardInterrupt):
                break
            try:
                show_code, remain = book(shows, code, seats_text)
                print("Đã đặt vé suất %s, còn %d ghế" % (show_code, remain))
            except ValueError as err:
                print("Lỗi: %s" % err)
        elif choice == "3":
            # Hiển thị các suất còn ghế trống theo thứ tự giờ chiếu (tiêu chí 1)
            rows = still_open(shows)
            if not rows:
                print("Không còn suất chiếu nào còn vé")
            else:
                show_rows(rows)
        elif choice == "4":
            # Thoát khỏi vòng lặp menu
            print("Tạm biệt!")
            break
        else:
            # Thông báo khi nhập ngoài 1-4 và quay lại menu chính
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.")


if __name__ == "__main__":
    main()
