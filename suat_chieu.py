"""Lịch suất chiếu trong ngày của CGV: xem theo nhiều tiêu chí bằng sorted và khóa tuple, đặt vé."""


def make_shows():
    """Có sẵn. Dữ liệu mẫu: list các suất [mã, phim, giờ, phòng, ghế trống] theo thứ tự lên lịch."""
    return [["S01", "Lật Mặt 8", "19:30", 3, 42], ["S02", "Doraemon", "09:15", 1, 120],
            ["S03", "Lật Mặt 8", "09:15", 2, 42], ["S04", "Mai", "21:50", 1, 0],
            ["S05", "Doraemon", "14:00", 2, 80], ["S06", "Mai", "19:30", 1, 42]]


def check_criterion(text):
    """Tiêu chí "1" (giờ), "2" (ghế trống), "3" (phim); trả chuỗi đã bỏ khoảng trắng; sai thì ValueError."""
    # Bỏ khoảng trắng hai đầu rồi kiểm tra nằm trong 1, 2, 3
    criterion = str(text).strip()
    if criterion not in ("1", "2", "3"):
        raise ValueError("Tiêu chí phải là 1, 2 hoặc 3")
    return criterion


def sort_shows(shows, criterion):
    """List MỚI các suất xếp theo tiêu chí (một lần sorted với khóa tuple, không dùng reverse; không sửa shows).

    "1": giờ tăng, cùng giờ thì phòng tăng.
    "2": ghế trống giảm, cùng ghế thì giờ tăng, rồi phòng tăng.
    "3": tên phim A-Z, cùng phim thì giờ tăng.
    """
    valid_criterion = check_criterion(criterion)
    # Chọn khóa tuple tương ứng với từng tiêu chí (đổi dấu ghế trống để giảm dần)
    if valid_criterion == "1":
        key_func = lambda s: (s[2], s[3])
    elif valid_criterion == "2":
        key_func = lambda s: (-s[4], s[2], s[3])
    else:
        key_func = lambda s: (s[1], s[2])
    # Chép từng suất con để lịch đã xếp không bị ảnh hưởng khi đặt vé về sau
    return [show[:] for show in sorted(shows, key=key_func)]


def find_show(shows, code):
    """Suất có mã code (không phân biệt hoa thường); không có thì ValueError."""
    clean_code = str(code).strip().upper()
    # Tìm suất khớp mã không phân biệt hoa thường
    for show in shows:
        if show[0].strip().upper() == clean_code:
            return show
    raise ValueError("Không có suất " + clean_code)


def book(shows, code, seats_text):
    """Đặt vé: trừ số ghế trống của suất; trả (mã, ghế còn lại)."""
    show = find_show(shows, code)
    available = show[4]
    if available == 0:
        raise ValueError("Suất %s đã hết vé" % show[0])

    # Kiểm tra số vé phải là số nguyên từ 1 đến số ghế trống hiện có
    error_msg = "Số vé phải từ 1 đến %d" % available
    try:
        seat_count = int(str(seats_text).strip())
    except ValueError:
        raise ValueError(error_msg)
    if seat_count < 1 or seat_count > available:
        raise ValueError(error_msg)

    show[4] -= seat_count
    return (show[0], show[4])


def still_open(shows):
    """List MỚI các suất còn ghế trống, xếp như tiêu chí "1"."""
    # Lọc ra các suất còn ghế trống rồi xếp theo giờ chiếu và phòng
    open_shows = [show for show in shows if show[4] > 0]
    return sort_shows(open_shows, "1")
