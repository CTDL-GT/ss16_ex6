"""Giao diện dòng lệnh Hasaki Cart Merge CLI."""

from gio_hang import (
    bo_san_pham, dan_nhieu_dong, do_bo_nho, hien_thi_gio, tao_gio, them_san_pham,
)

MENU = """===== HASAKI - GIỎ HÀNG =====
1. Xem giỏ
2. Thêm sản phẩm
3. Bỏ sản phẩm
4. Dán nhiều dòng từ bảng tính
5. Đo bộ nhớ list, set, dict
6. Thoát"""


def main():
    """Hiển thị menu cho đến khi người dùng thoát hoặc hết đầu vào."""
    gio = tao_gio()
    while True:
        print(MENU)
        try:
            chon = input("Chọn chức năng (1-6): ").strip()
            if chon == "1":
                print(hien_thi_gio(gio))
            elif chon == "2":
                sku, tong = them_san_pham(gio, input("Sản phẩm: "))
                print(f"Giỏ có {sku} x{tong}.")
            elif chon == "3":
                sku = bo_san_pham(gio, input("SKU: "))
                print(f"Đã bỏ {sku}.")
            elif chon == "4":
                so_dong = dan_nhieu_dong(gio, input("Dán sản phẩm: "))
                print(f"Đã thêm {so_dong} dòng.")
            elif chon == "5":
                print("n | list (byte) | set (byte) | dict (byte)")
                for n, kich_thuoc_list, kich_thuoc_set, kich_thuoc_dict in do_bo_nho():
                    print(f"{n} | {kich_thuoc_list} | {kich_thuoc_set} | {kich_thuoc_dict}")
            elif chon == "6":
                print("Tạm biệt!")
                break
            else:
                print("Lỗi: Chọn chức năng từ 1 đến 6.")
        except ValueError as loi:
            print(f"Lỗi: {loi}")
        except EOFError:
            break


if __name__ == "__main__":
    main()
