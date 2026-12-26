# Phân tích và thiết kế: lịch suất chiếu CGV

## 1. Input / Output

### Theo từng chức năng CLI

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem lịch theo tiêu chí (menu phụ 1-3) | Lựa chọn `"1"` (`str`); tiêu chí `"1"`, `"2"` hoặc `"3"` (`str`) | In danh sách suất đã xếp theo tiêu chí dạng `1. <mã>` \| `<giờ>` \| `P<phòng>` \| `<phim>` \| `<ghế> ghế` | Tiêu chí khác `1, 2, 3` (ví dụ `"5"`, `"0"`, `""`, `"giờ"`) -> `Lỗi: Tiêu chí phải là 1, 2 hoặc 3`. Bẫy 1: nhóm cùng 42 ghế (`S03, S06, S01`) vẫn hiện giờ sớm trước, cùng giờ phòng nhỏ trước. Bẫy 2: cùng giờ `09:15` hay `19:30` xếp phòng nhỏ trước. Bẫy 3: lịch gốc `shows` giữ nguyên thứ tự lên lịch. Bẫy 5: 20.000 suất xếp xong dưới 2 giây mỗi tiêu chí bằng một lần `sorted` không dùng `reverse`, `sort()`. |
| 2. Đặt vé | Lựa chọn `"2"`; mã suất (`str`, không phân biệt hoa thường), số vé (`str` đổi sang `int` từ `1` đến ghế trống) | Trừ số ghế trống của suất tương ứng và in `Đã đặt vé suất <mã>, còn <n> ghế` | Mã không tồn tại (`s09`, `S10`) -> `Lỗi: Không có suất <MÃ>`. Bẫy 4: suất còn 0 ghế (`s04`) -> `Lỗi: Suất S04 đã hết vé`; số vé `<= 0`, lớn hơn ghế trống, số thập phân, chữ, rỗng -> `Lỗi: Số vé phải từ 1 đến <ghế trống>` (không trừ ghế khi lỗi). |
| 3. Xem suất còn vé | Lựa chọn `"3"` (`str`) | Lọc các suất có `ghế trống > 0` và xếp theo tiêu chí 1 (giờ tăng, cùng giờ phòng tăng), in danh sách | Bẫy 4: suất vốn 0 ghế (`S04`) hoặc vừa đặt về 0 ghế (`S05`) không còn xuất hiện trong danh sách; nếu tất cả đã hết vé thì báo `Không còn suất chiếu nào còn vé`. Lịch gốc không bị sửa. |
| 4. Thoát | Lựa chọn `"4"` (`str`) | In `Tạm biệt!` rồi kết thúc vòng lặp | Dừng chương trình bình thường. |
| Nhập menu sai | Chuỗi khác `"1"`..`"4"` (ví dụ `"0"`, `"9"`, `""`) | Không thay đổi dữ liệu | In `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` và quay lại menu chính, không dừng chương trình. |

### Input / Output các hàm trong `suat_chieu.py`

- `check_criterion(text)`: bỏ khoảng trắng; nếu thuộc `("1", "2", "3")` trả chuỗi đó, sai ném `ValueError("Tiêu chí phải là 1, 2 hoặc 3")`.
- `sort_shows(shows, criterion)`: kiểm tra tiêu chí rồi gọi một lần `sorted` với khóa tuple tương ứng, trả list mới (chép từng suất con), không sửa `shows`.
- `find_show(shows, code)`: tìm suất khớp `code` (bỏ khoảng trắng, không phân biệt hoa thường); không có ném `ValueError("Không có suất <MÃ>")`.
- `book(shows, code, seats_text)`: tìm suất, kiểm tra còn vé (`> 0`), kiểm tra số vé nguyên từ `1` đến ghế trống; hợp lệ thì trừ ghế trống tại chỗ và trả `(mã, ghế còn lại)`.
- `still_open(shows)`: lọc các suất có `show[4] > 0` rồi gọi `sort_shows(..., "1")`, trả list mới.

## 2. Luồng chương trình

Mã giả của `main()`:

```text
shows = make_shows()
lặp vô hạn:
    show_menu()
    đọc choice = input("Chọn chức năng (1-4): ").strip()

    nếu choice == "1":
        show_criteria_menu()
        đọc criterion = input("Chọn tiêu chí (1-3): ")
        thử:
            rows = sort_shows(shows, criterion)
            show_rows(rows)
        bắt ValueError err:
            in "Lỗi: <err>"

    ngược lại nếu choice == "2":
        đọc code, seats_text từ bàn phím
        thử:
            show_code, remain = book(shows, code, seats_text)
            in "Đã đặt vé suất <show_code>, còn <remain> ghế"
        bắt ValueError err:
            in "Lỗi: <err>"

    ngược lại nếu choice == "3":
        rows = still_open(shows)
        nếu rows rỗng:
            in "Không còn suất chiếu nào còn vé"
        ngược lại:
            show_rows(rows)

    ngược lại nếu choice == "4":
        in "Tạm biệt!"
        thoát vòng lặp

    ngược lại:
        in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."
```

## 3. Khóa tuple của ba tiêu chí, chạy tay tiêu chí 2

Mỗi suất trong `shows` có dạng `s = [mã, phim, giờ, phòng, ghế trống]` ứng với chỉ số `s[0]..s[4]`.

Khóa tuple của ba tiêu chí:
- Tiêu chí `"1"` (theo giờ chiếu): `(s[2], s[3])` — giờ `"HH:MM"` tăng dần (cùng định dạng 2 chữ số nên so chuỗi cho đúng thứ tự sớm đến muộn); cùng giờ thì số phòng `s[3]` tăng dần.
- Tiêu chí `"2"` (nhiều ghế trống nhất): `(-s[4], s[2], s[3])` — đổi dấu số ghế trống thành `-s[4]` để xếp tăng dần thành ghế trống giảm dần; cùng số ghế thì giờ `s[2]` tăng dần; cùng cả giờ thì phòng `s[3]` tăng dần.
- Tiêu chí `"3"` (theo tên phim): `(s[1], s[2])` — tên phim `s[1]` tăng dần từ A đến Z; cùng tên phim thì giờ `s[2]` tăng dần.

Cách Python so sánh hai tuple `a` và `b`:
- Python so sánh lần lượt từng phần tử từ trái sang phải (kiểu từ điển): so `a[0]` với `b[0]` trước; nếu khác nhau thì quyết định thứ tự ngay; chỉ khi `a[0] == b[0]` mới so tiếp `a[1]` với `b[1]`, và tiếp tục sang `a[2]` với `b[2]` nếu vẫn bằng nhau. Nhờ vậy phần tử đầu của tuple là tiêu chí chính, các phần tử sau lần lượt là tiêu chí phụ.

Chạy tay tiêu chí 2 với khóa `(-s[4], s[2], s[3])` trên 6 suất mẫu `make_shows()`:

| Suất | Dữ liệu `[mã, phim, giờ, phòng, ghế]` | Khóa `(-ghế, giờ, phòng)` | Vị trí sau khi xếp |
|---|---|---|---|
| `S01` | `["S01", "Lật Mặt 8", "19:30", 3, 42]` | `(-42, "19:30", 3)` | 5 |
| `S02` | `["S02", "Doraemon", "09:15", 1, 120]` | `(-120, "09:15", 1)` | 1 |
| `S03` | `["S03", "Lật Mặt 8", "09:15", 2, 42]` | `(-42, "09:15", 2)` | 3 |
| `S04` | `["S04", "Mai", "21:50", 1, 0]` | `(0, "21:50", 1)` | 6 |
| `S05` | `["S05", "Doraemon", "14:00", 2, 80]` | `(-80, "14:00", 2)` | 2 |
| `S06` | `["S06", "Mai", "19:30", 1, 42]` | `(-42, "19:30", 1)` | 4 |

Sắp xếp tăng dần theo khóa tuple:
`(-120, "09:15", 1) < (-80, "14:00", 2) < (-42, "09:15", 2) < (-42, "19:30", 1) < (-42, "19:30", 3) < (0, "21:50", 1)`

Thứ tự kết quả: `S02 -> S05 -> S03 -> S06 -> S01 -> S04`.
Trong nhóm cùng 42 ghế: `S03` (`09:15`) đứng đầu vì `"09:15" < "19:30"`; hai suất cùng `19:30` thì `S06` (phòng 1) đứng trước `S01` (phòng 3) vì `1 < 3`.

## 4. Vì sao reverse=True sai

Nếu viết tiêu chí 2 bằng `sorted(shows, key=lambda s: (s[4], s[2], s[3]), reverse=True)`, tham số `reverse=True` sẽ đảo chiều toàn bộ tuple khóa — tức là cả ba thành phần đều bị xếp giảm dần (ghế trống giảm dần, giờ cũng giảm dần, phòng cũng giảm dần).

Xét riêng nhóm 3 suất cùng 42 ghế với khóa `(ghế trống, giờ, phòng)`:
- `S03`: `(42, "09:15", 2)`
- `S06`: `(42, "19:30", 1)`
- `S01`: `(42, "19:30", 3)`

Khi xếp giảm dần (`reverse=True`), so từ trái sang phải ta có:
`(42, "19:30", 3) > (42, "19:30", 1) > (42, "09:15", 2)`.

Do đó nhóm 42 ghế bị đảo ngược hoàn toàn thành `S01 (19:30, P3) -> S06 (19:30, P1) -> S03 (09:15, P2)` (cả danh sách 6 suất ra `S02, S05, S01, S06, S03, S04`): suất muộn `19:30` hiện trước suất sớm `09:15`, và cùng `19:30` thì phòng 3 lại hiện trước phòng 1. Đúng yêu cầu phải là `S03 -> S06 -> S01` (`S02, S05, S03, S06, S01, S04`). Vì vậy phải bỏ `reverse=True` và chỉ đổi dấu thành phần cần giảm dần là `-s[4]`.

## 5. Big-O, sorted và list.sort()

Độ phức tạp của `sort_shows` trên `n` suất chiếu:
- Thời gian: trung bình và xấu nhất là `O(n log n)`, tốt nhất là `O(n)` khi dữ liệu đã gần có thứ tự sẵn (do `sorted` trong Python dùng thuật toán Timsort cài bằng C). Với `n = 20.000` suất, `sort_shows` chỉ tốn vài chục mili giây nên vượt xa yêu cầu dưới 2 giây cho mỗi tiêu chí.
- Bộ nhớ phụ: `O(n)` vì `sorted` tạo một list mới gồm `n` phần tử (và bước trộn của Timsort cũng dùng vùng nhớ phụ tỉ lệ với `n`, cộng thêm bước chép từng suất con `[show[:] ...]`).

Vì sao `sorted` trả list mới còn `list.sort()` trả `None`:
- `sorted(iterable, key=...)` là hàm dùng chung cho mọi iterable (list, tuple, set...), không làm biến đổi dữ liệu đầu vào nên bắt buộc phải tạo và trả về một list mới đã sắp xếp. Nhờ đó gọi `sort_shows(shows, ...)` bao nhiêu lần thì lịch gốc `shows` vẫn giữ nguyên thứ tự lên lịch.
- `list.sort(key=...)` là phương thức riêng của `list`, sửa trực tiếp thứ tự phần tử ngay trên list gốc (sắp xếp tại chỗ để không tốn thêm bộ nhớ tạo list mới). Python quy ước các phương thức sửa tại chỗ như `list.sort()`, `list.append()`, `list.reverse()` đều trả về `None` để nhắc người viết code biết rõ list gốc đã bị thay đổi, tránh nhầm rằng nó trả về một list mới.
