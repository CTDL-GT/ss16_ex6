"""Nghiệp vụ gộp giỏ hàng Hasaki. SKU được lưu bằng chữ hoa."""

import re
import sys

_DONG = re.compile(r"([A-Za-z0-9]{4,10})\s+x([0-9]+)", re.IGNORECASE | re.ASCII)


def tao_gio():
    """Tạo giỏ độc lập với thứ tự ban đầu."""
    return {"SRM0101": 2, "TONER22": 1}


def phan_tich_dong(dong):
    """Đọc một dòng SKU xSỐ, báo lỗi khi sai định dạng hoặc số lượng."""
    match = _DONG.fullmatch(dong.strip())
    if match:
        # Loại số 0 đầu trước khi chuyển để tránh giới hạn int với chuỗi rất dài.
        so = match.group(2).lstrip("0") or "0"
        if len(so) <= 2 and 1 <= int(so) <= 50:
            return match.group(1).upper(), int(so)
    raise ValueError(f"Dòng sản phẩm sai dạng: {dong.strip()}")


def them_san_pham(gio, dong):
    """Thêm một dòng, giữ nguyên giỏ nếu vượt giới hạn."""
    sku, so_luong = phan_tich_dong(dong)
    tong = gio.get(sku, 0) + so_luong
    if tong > 50:
        raise ValueError(f"Mỗi sản phẩm tối đa 50 cái: {sku}")
    gio[sku] = tong
    return sku, tong


def bo_san_pham(gio, sku):
    """Xóa toàn bộ sản phẩm theo SKU."""
    sku = sku.strip().upper()
    if sku not in gio:
        raise ValueError(f"Giỏ không có {sku}")
    del gio[sku]
    return sku


def dan_nhieu_dong(gio, van_ban):
    """Kiểm tra trên bản sao, chỉ cập nhật giỏ khi mọi dòng đều hợp lệ."""
    cac_dong = van_ban.split(";")
    for dong in cac_dong:
        phan_tich_dong(dong)
    gio_tam = gio.copy()
    for dong in cac_dong:
        them_san_pham(gio_tam, dong)
    gio.update(gio_tam)
    return len(cac_dong)


def hien_thi_gio(gio):
    """Định dạng theo thứ tự thêm lần đầu."""
    return ", ".join(f"{sku} x{so_luong}" for sku, so_luong in gio.items()) or "Giỏ trống."


def do_bo_nho(cac_moc=(1000, 10000, 100000)):
    """Đo kích thước nông của vùng chứa, dùng chung các chuỗi SKU."""
    ket_qua = []
    for n in cac_moc:
        sku = [f"SKU{i:07d}" for i in range(n)]
        tap = set(sku)
        bang = dict.fromkeys(sku, 1)
        ket_qua.append((n, sys.getsizeof(sku), sys.getsizeof(tap), sys.getsizeof(bang)))
    return ket_qua
