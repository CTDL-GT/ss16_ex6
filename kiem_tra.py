"""Năm nhóm kiểm tra cho Hasaki Cart Merge CLI. Chạy bằng python kiem_tra.py."""

import os
import subprocess
import sys
import time
import unittest

from gio_hang import (
    bo_san_pham, dan_nhieu_dong, do_bo_nho, hien_thi_gio, phan_tich_dong,
    tao_gio, them_san_pham,
)


class KiemTraGioHang(unittest.TestCase):
    def test_01_them_va_bo(self):
        gio = tao_gio()
        self.assertEqual(hien_thi_gio(gio), "SRM0101 x2, TONER22 x1")
        self.assertEqual(them_san_pham(gio, "srm0101 x3"), ("SRM0101", 5))
        them_san_pham(gio, "KEM123 x2")
        self.assertEqual(list(gio), ["SRM0101", "TONER22", "KEM123"])
        with self.assertRaisesRegex(ValueError, "Mỗi sản phẩm tối đa 50 cái: SRM0101"):
            them_san_pham(gio, "SRM0101 x46")
        self.assertEqual(gio["SRM0101"], 5)
        bo_san_pham(gio, "toner22")
        with self.assertRaisesRegex(ValueError, "Giỏ không có TONER22"):
            bo_san_pham(gio, "toner22")

    def test_02_du_lieu_sai(self):
        for dong in ("", "KEM x2", "AB_CD x2", "ABCD 2", "ABCD x0", "ABCD x51", "ABCD x1.5", "ABCDEFGHIJK x1"):
            with self.subTest(dong=dong):
                with self.assertRaises(ValueError) as loi:
                    phan_tich_dong(dong)
                self.assertEqual(str(loi.exception), f"Dòng sản phẩm sai dạng: {dong}")

    def test_03_dan_nguyen_tu(self):
        gio = tao_gio()
        ban_dau = gio.copy()
        for van_ban in ("ABCD x2;KEM x2", "ABCD x2;", "SRM0101 x48;srm0101 x1"):
            with self.assertRaises(ValueError):
                dan_nhieu_dong(gio, van_ban)
            self.assertEqual(gio, ban_dau)
        self.assertEqual(dan_nhieu_dong(gio, "abcd x2;SRM0101 x3;ABCD x4"), 3)
        self.assertEqual(hien_thi_gio(gio), "SRM0101 x5, TONER22 x1, ABCD x6")

    def test_04_bo_nho_va_toc_do(self):
        ket_qua = do_bo_nho()
        self.assertEqual([dong[0] for dong in ket_qua], [1000, 10000, 100000])
        for _, kich_thuoc_list, kich_thuoc_set, kich_thuoc_dict in ket_qua:
            self.assertGreater(kich_thuoc_set, kich_thuoc_list)
            self.assertGreater(kich_thuoc_dict, kich_thuoc_list)
        gio = {}
        bat_dau = time.perf_counter()
        for i in range(100000):
            them_san_pham(gio, f"SKU{i % 20000:07d} x1")
        thoi_gian = time.perf_counter() - bat_dau
        self.assertEqual(len(gio), 20000)
        self.assertTrue(all(so_luong == 5 for so_luong in gio.values()))
        print(f"\n100.000 lần thêm: {thoi_gian:.3f} giây")
        self.assertLess(thoi_gian, 2, "Vượt giới hạn 2 giây trên máy kiểm tra")

    def test_05_chay_menu(self):
        du_lieu = "1\n2\nsrm0101 x3\n2\nSRM0101 x46\n2\nKEM x2\n4\nABCD x2;BAD\n1\n3\nZZZZ\n9\n5\n6\n"
        moi_truong = dict(os.environ, PYTHONIOENCODING="utf-8")
        ket_qua = subprocess.run(
            [sys.executable, "main.py"], input=du_lieu, capture_output=True,
            text=True, encoding="utf-8", env=moi_truong, check=True,
        )
        for thong_bao in (
            "SRM0101 x2, TONER22 x1", "Giỏ có SRM0101 x5.",
            "Lỗi: Mỗi sản phẩm tối đa 50 cái: SRM0101",
            "Lỗi: Dòng sản phẩm sai dạng: KEM x2", "Lỗi: Dòng sản phẩm sai dạng: BAD",
            "SRM0101 x5, TONER22 x1", "Lỗi: Giỏ không có ZZZZ",
            "Lỗi: Chọn chức năng từ 1 đến 6.", "n | list (byte) | set (byte) | dict (byte)", "Tạm biệt!",
        ):
            self.assertIn(thong_bao, ket_qua.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
