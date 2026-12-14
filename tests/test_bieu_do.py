"""Kiểm thử đơn vị và ca biên cho mô-đun trực quan hóa bieu_do."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import pytest

from bds_chi_tra.bieu_do import NguoiVeBieuDo, ve_bieu_do
from bds_chi_tra.lop_co_so import CauHinhError, DuLieuRongError, ThieuCotError


@pytest.fixture()
def du_lieu_mau_bieu_do() -> pd.DataFrame:
    """Tạo bảng dữ liệu mẫu hợp lệ gồm 4 tỉnh thuộc 4 vùng kinh tế khác nhau."""
    return pd.DataFrame(
        {
            "ten_tinh": (
                ["Hà Nội"] * 5
                + ["TP. Hồ Chí Minh"] * 5
                + ["Cần Thơ"] * 5
                + ["Đà Nẵng"] * 5
            ),
            "gia_dong": (
                [3.0e9, 3.3e9, 3.6e9, 3.9e9, 4.2e9]
                + [4.8e9, 5.4e9, 6.0e9, 6.6e9, 7.2e9]
                + [1.2e9, 1.5e9, 1.8e9, 2.1e9, 2.4e9]
                + [2.4e9, 2.7e9, 3.0e9, 3.3e9, 3.6e9]
            ),
            "dien_tich_m2": [60.0] * 20,
            "thu_nhap_nghin_dong_thang": (
                [7500.0] * 5 + [8000.0] * 5 + [5000.0] * 5 + [6500.0] * 5
            ),
            "dan_so_nghin_nguoi": (
                [8500.0] * 5 + [9500.0] * 5 + [1250.0] * 5 + [1240.0] * 5
            ),
            "mat_do_nguoi_km2": (
                [2636.0] * 5 + [4558.0] * 5 + [870.0] * 5 + [969.0] * 5
            ),
        }
    )


def test_ve_bieu_do_tao_du_4_tep_png_hop_le(
    du_lieu_mau_bieu_do: pd.DataFrame, tmp_path: Path
) -> None:
    """Hàm ve_bieu_do tạo đủ 4 ảnh PNG hợp lệ (>= 150 dpi) trong thư mục được chỉ định."""
    thu_muc_dich = tmp_path / "hinh_kiem_thu"
    ket_qua = ve_bieu_do(du_lieu_mau_bieu_do, thu_muc_dich)

    assert len(ket_qua) == 4
    assert len({p.name for p in ket_qua}) == 4
    for duong_dan in ket_qua:
        assert duong_dan.parent == thu_muc_dich
        assert duong_dan.is_file()
        assert duong_dan.suffix == ".png"
        assert duong_dan.stat().st_size > 1024
        assert duong_dan.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
        anh = plt.imread(duong_dan)
        assert anh.shape[0] >= 600
        assert anh.shape[1] >= 1000


def test_nguoi_ve_bieu_do_sai_cau_hinh() -> None:
    """Khởi tạo với dpi < 150 hoặc kích thước âm/bằng 0 phải báo CauHinhError."""
    with pytest.raises(CauHinhError):
        NguoiVeBieuDo(dpi=100)

    with pytest.raises(CauHinhError):
        NguoiVeBieuDo(dpi=150, kich_thuoc_inch=(0.0, 6.0))

    with pytest.raises(CauHinhError):
        NguoiVeBieuDo(dpi=150, kich_thuoc_inch=(10.0, -2.0))


def test_ve_bieu_do_bang_rong(tmp_path: Path) -> None:
    """Truyền DataFrame rỗng vào ve_bieu_do phải phát DuLieuRongError."""
    bang_rong = pd.DataFrame(
        columns=[
            "ten_tinh",
            "gia_dong",
            "dien_tich_m2",
            "thu_nhap_nghin_dong_thang",
            "dan_so_nghin_nguoi",
            "mat_do_nguoi_km2",
        ]
    )
    with pytest.raises(DuLieuRongError):
        ve_bieu_do(bang_rong, tmp_path)


def test_ve_bieu_do_thieu_cot(
    du_lieu_mau_bieu_do: pd.DataFrame, tmp_path: Path
) -> None:
    """Thiếu cột bắt buộc phải phát ThieuCotError."""
    bang_thieu = du_lieu_mau_bieu_do.drop(columns=["thu_nhap_nghin_dong_thang"])
    with pytest.raises(ThieuCotError):
        ve_bieu_do(bang_thieu, tmp_path)


def test_ve_bieu_do_cot_toan_gia_tri_thieu(
    du_lieu_mau_bieu_do: pd.DataFrame, tmp_path: Path
) -> None:
    """Cột số liệu toàn giá trị thiếu không đủ điểm hợp lệ phải phát DuLieuRongError."""
    bang_nan = du_lieu_mau_bieu_do.copy()
    bang_nan["gia_dong"] = float("nan")
    with pytest.raises(DuLieuRongError):
        ve_bieu_do(bang_nan, tmp_path)


def test_ve_tuong_quan_mat_do_khong_duong(
    du_lieu_mau_bieu_do: pd.DataFrame, tmp_path: Path
) -> None:
    """Mật độ dân số <= 0 không thể vẽ thang log phải phát DuLieuRongError."""
    bang_khong_duong = du_lieu_mau_bieu_do.copy()
    bang_khong_duong["mat_do_nguoi_km2"] = 0.0
    nguoi_ve = NguoiVeBieuDo()
    with pytest.raises(DuLieuRongError):
        nguoi_ve.ve_tuong_quan_mat_do_tin_dan_so(bang_khong_duong, tmp_path)