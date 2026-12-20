# Phân tích và thiết kế Hasaki Cart Merge CLI

## Dữ liệu và giao diện

Giỏ là `dict[str, int]`, khởi tạo theo thứ tự `SRM0101 x2`, `TONER22 x1`. SKU gồm 4–10 chữ cái Latin hoặc chữ số ASCII, được chuyển sang chữ hoa. Dòng có dạng `SKU xSỐ`, số nguyên từ 1 đến 50. Khoảng trắng ở hai đầu được bỏ qua.

| Chức năng | Đầu vào | Đầu ra và trường hợp biên |
|---|---|---|
| 1. Xem | Giỏ hiện tại | Chuỗi `SRM0101 x2, TONER22 x1` theo thứ tự thêm; giỏ rỗng hiện `Giỏ trống.` |
| 2. Thêm | Một dòng, ví dụ `srm0101 x3` | `Giỏ có SRM0101 x5.`; nếu tổng vượt 50 báo `Mỗi sản phẩm tối đa 50 cái: SRM0101` và giữ nguyên giỏ. Dòng sai báo `Dòng sản phẩm sai dạng: <dòng>`. |
| 3. Bỏ | SKU, ví dụ `toner22` | Xóa cả SKU và báo `Đã bỏ TONER22.`; nếu không tồn tại báo `Giỏ không có TONER22`. |
| 4. Dán | Các dòng ngăn bằng `;`, ví dụ `ABCD x2;abcd x3` | Gộp theo thứ tự và báo số dòng đã thêm. Nếu một dòng sai hoặc tổng vượt 50, báo lỗi tương ứng và giữ nguyên toàn bộ giỏ. Dấu `;` cuối tạo dòng rỗng và bị từ chối. |
| 5. Đo | Không cần nhập thêm | In kích thước vùng chứa list, set, dict ở 1.000, 10.000, 100.000 SKU. Không cộng kích thước chuỗi và giá trị. |
| 6. Thoát | `6` | In `Tạm biệt!` rồi kết thúc. |

SKU quá ngắn, quá dài, chứa ký tự lạ, thiếu `x`, số lượng 0, 51, số thập phân hoặc dòng rỗng đều bị báo sai dạng. Menu ngoài 1–6 báo lỗi và hiển thị lại menu. CLI thêm tiền tố `Lỗi: ` trước thông báo lỗi nghiệp vụ. Khi hết đầu vào, CLI kết thúc.

## Luồng xử lý

1. Khởi tạo giỏ và hiển thị menu.
2. Đọc lựa chọn, gọi hàm nghiệp vụ tương ứng.
3. Khi thêm, kiểm tra toàn bộ định dạng, chuẩn hóa SKU, lấy số lượng cũ bằng `get`, kiểm tra tổng rồi mới ghi vào dict.
4. Khi dán, tách theo `;` và kiểm tra định dạng từng dòng. Thực hiện các lần thêm trên bản sao để phát hiện cả trường hợp nhiều dòng cùng SKU vượt 50. Chỉ cập nhật giỏ thật khi tất cả thành công.
5. Hiển thị kết quả hoặc bắt `ValueError`, sau đó quay lại menu cho đến khi thoát.

Các hàm trong `gio_hang.py` không đọc hay in dữ liệu. `main.py` phụ trách giao diện.

## Độ phức tạp

Dict dùng bảng băm nên tra cứu và cập nhật có độ phức tạp trung bình O(1). Khi cập nhật khóa đã có, Python giữ nguyên vị trí chèn. Nếu xóa rồi thêm lại, khóa đứng cuối. Trường hợp xấu do va chạm băm có thể là O(n); việc mở rộng bảng cũng có thể tốn O(n) ở một lần chèn, với chi phí trung bình được phân bổ qua các lần chèn.

List các cặp phải duyệt tối đa n phần tử để tìm SKU, nên mỗi lần thêm là O(n). Thêm m lần có thể tốn O(mn), và O(m²) nếu số SKU tăng theo m. Dict có chi phí trung bình O(m) cho m lần thêm. Xem giỏ tốn O(n). Dán k dòng dùng O(n + k) thời gian trung bình và bộ nhớ phụ O(n + k) do bản sao và danh sách dòng.

## Đo bộ nhớ

Đo bằng `sys.getsizeof` trên Python 3.14.5, Windows. Tạo list chứa n chuỗi SKU duy nhất, set từ list và dict từ các khóa đó với giá trị 1. Số byte chỉ tính vùng chứa trực tiếp. Kết quả có thể thay đổi theo phiên bản và cách tạo vùng chứa.

| n | list (byte) | set (byte) | dict (byte) | set/list | dict/list |
|---:|---:|---:|---:|---:|---:|
| 1.000 | 8.856 | 32.984 | 26.032 | 3,72 | 2,94 |
| 10.000 | 85.176 | 524.504 | 207.616 | 6,16 | 2,44 |
| 100.000 | 800.984 | 4.194.520 | 3.844.864 | 5,24 | 4,80 |

Dict tốn thêm bộ nhớ cho bảng băm nhưng đáng dùng cho giỏ sỉ vì vừa tra cứu nhanh, vừa lưu số lượng và giữ thứ tự. Set hỗ trợ kiểm tra thành viên nhưng không lưu số lượng hay bảo đảm thứ tự thêm.

Chạy `python kiem_tra.py` để kiểm tra 5 nhóm, gồm chạy CLI bằng tiến trình con. Trên máy đo, 100.000 lần thêm vào giỏ 20.000 SKU mất khoảng 0,082 giây. Thời gian phụ thuộc máy và tải hệ thống.
