# Phân tích và thiết kế: Viettel Post Manifest CLI

## 1. Input / Output

| Chức năng | Input | Output khi hợp lệ | Trường hợp đặc biệt / lỗi |
|---|---|---|---|
| 1. Xem bưu cục | Không có | Tên từng bưu cục và số bưu phẩm | Bưu cục rỗng vẫn hiển thị với số lượng 0. |
| 2. Nhận bưu phẩm | Số bưu cục, mã VP + 4 chữ số, giờ HH:MM | Thêm vào cuối bưu cục; in mã đã chuẩn hóa và tên bưu cục | Kiểm tra lần lượt số bưu cục, định dạng mã, mã trùng, định dạng giờ, giờ không sớm hơn bưu phẩm cuối. |
| 3. Xem bảng kê chung | Không có | Danh sách tăng dần theo giờ và tổng số bưu phẩm / phép so sánh | Không có bưu cục hoặc mọi bưu cục rỗng: danh sách rỗng, 0 phép so sánh. |
| 4. Xem theo khung giờ | Giờ bắt đầu, giờ kết thúc | Các bưu phẩm có giờ nằm trong đoạn đóng [bắt đầu, kết thúc] | Khung giờ ngược báo lỗi; không có kết quả in `Không có bưu phẩm trong khung giờ này`. |
| 5. Thoát | Không có | In `Tạm biệt!` và kết thúc | Lựa chọn ngoài 1–5 được báo lỗi và quay lại menu. |

Các thông báo lỗi nghiệp vụ:
- `Bưu cục phải từ 1 đến k` (k là số bưu cục hiện có).
- `Mã bưu phẩm phải có dạng VP và 4 chữ số`.
- `Mã bưu phẩm đã có: <mã>`.
- `Giờ phải có dạng HH:MM từ 06:00 đến 21:00`.
- `Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (<giờ>)`.
- `Giờ bắt đầu không được muộn hơn giờ kết thúc`.

## 2. Luồng chương trình

1. Tạo dữ liệu ban đầu bằng `make_offices()`.
2. In menu và đọc lựa chọn trong vòng lặp.
3. Nếu chọn 1, duyệt các bưu cục và in tên cùng số bưu phẩm.
4. Nếu chọn 2, đọc đủ ba trường; gọi `add_parcel`. Hàm kiểm tra theo đúng thứ tự đề bài. Nếu có `ValueError`, in `Lỗi: ...`, không kết thúc chương trình.
5. Nếu chọn 3, gọi `merge_all`, in từng dòng và tổng số phép so sánh.
6. Nếu chọn 4, đọc hai mốc giờ, gọi `in_window`; in kết quả hoặc thông báo không có bưu phẩm. Lỗi cũng được bắt và in ra.
7. Nếu chọn 5, in lời chào và thoát; lựa chọn khác in thông báo không hợp lệ rồi lặp lại.

## 3. Giải thuật merge_all, lưu đồ và chạy tay

### Ý tưởng

Khởi tạo `result = []`, `total_comparisons = 0`. Duyệt các bưu cục theo thứ tự trong danh sách. Với mỗi bưu cục, gọi `merge_two(result, parcels)` để trộn kết quả đang có với danh sách đã xếp của bưu cục hiện tại. Gán list mới trả về cho `result` và cộng số so sánh vào tổng. Cuối cùng trả `(result, total_comparisons)`.

### Mã giả

```text
result = []
total = 0
for office in offices theo thứ tự:
    (result, count) = merge_two(result, office.parcels)
    total = total + count
return (result, total)
```

### Lưu đồ dạng văn bản

```text
[Bắt đầu]
    |
[result = []; total = 0; i = 0]
    |
  i < số bưu cục?
    | Có                    | Không
[merge_two(result,         [Trả result, total]
 parcels[i])]                    |
    |                         [Kết thúc]
[cộng count vào total]
    |
[i = i + 1]
    |
    +------ quay lại điều kiện
```

### Chạy tay trên dữ liệu mẫu

- Ban đầu: `result = []`, số so sánh = 0.
- Sau bưu cục 1 (Cầu Giấy): `[(07:10, VP1001), (08:40, VP1004), (10:05, VP1007)]`. Trộn list rỗng với list 3 phần tử nên có 0 phép so sánh. Tổng = 0.
- Sau bưu cục 2 (Hà Đông): trộn kết quả 3 phần tử với `[(07:10, VP1002), (09:00, VP1005)]`. Các lần so sánh lần lượt: 07:10 với 07:10; 08:40 với 07:10; 08:40 với 09:00; 10:05 với 09:00. Có 4 phép. Kết quả: `VP1001, VP1002, VP1004, VP1005, VP1007` theo các giờ `07:10, 07:10, 08:40, 09:00, 10:05`. Tổng = 4.
- Sau bưu cục 3 (Long Biên): trộn 5 phần tử với `[(06:55, VP1003), (08:40, VP1006), (11:30, VP1008)]`. Có 7 phép so sánh. Kết quả cuối: `VP1003, VP1001, VP1002, VP1004, VP1006, VP1005, VP1007, VP1008`. Tổng cộng = 0 + 4 + 7 = 11 phép so sánh.

## 4. Vì sao cùng giờ vẫn đúng thứ tự

Trong `merge_two`, khi hai phần tử đang xét có cùng giờ, điều kiện `left[i][0] <= right[j][0]` chọn phần tử bên trái trước. `merge_all` luôn trộn kết quả của các bưu cục trước với bưu cục hiện tại ở bên phải. Vì vậy, nếu cùng giờ, bưu phẩm từ bưu cục đã xuất hiện trước trong danh sách sẽ được đưa vào kết quả trước. Cách trộn ổn định này cũng giữ thứ tự ban đầu trong từng bưu cục.

## 5. Chi phí và hướng cải tiến

Giả sử có k bưu cục, mỗi bưu cục có m bưu phẩm. Lần trộn thứ nhất chép cỡ m phần tử; lần thứ hai chép cỡ 2m; lần thứ ba cỡ 3m; ...; lần thứ k cỡ km. Tổng số phần tử được chép xấp xỉ:

`m(1 + 2 + ... + k) = m*k*(k+1)/2`, tức cỡ `k²*m/2`.

Có thể giảm chi phí bằng cách trộn theo cặp (pairwise / balanced merge): ghép các danh sách thành từng cặp, sau đó tiếp tục ghép các kết quả theo từng tầng. Mỗi tầng xử lý tổng cộng khoảng km phần tử và có khoảng log2(k) tầng, nên lượng dữ liệu phải chép giảm còn cỡ `k*m*log(k)`. Cần giữ quy tắc ưu tiên bưu cục có thứ tự ban đầu nhỏ hơn khi giờ bằng nhau.

## 6. Các bẫy đã xử lý

- Cùng giờ ở nhiều bưu cục: dùng `<=` để bưu cục trước được ưu tiên.
- Không có bưu cục / danh sách rỗng: vòng lặp trộn không chạy hoặc trộn list rỗng, kết quả `([], 0)`.
- Chỉ một bưu cục: `merge_two([], parcels)` tạo list mới, không trả lại chính list gốc.
- Không sửa dữ liệu: chỉ đọc list nguồn, tạo list kết quả mới.
- Thứ tự lỗi: kiểm tra số bưu cục trước, sau đó mã, trùng mã, giờ, cuối cùng mới kiểm tra thứ tự giờ trong bưu cục.
- Dữ liệu lớn: dùng phép trộn hai con trỏ, không gọi `sort()` hoặc `sorted()` trong mã nghiệp vụ.
