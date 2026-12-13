"""Kiểm thử tự động cho khâu phân tích và tổng hợp chỉ số khả năng chi trả."""

from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

GOC_DU_AN = Path(__file__).resolve().parents[1]
if str(GOC_DU_AN / "src") not in sys.path:
    sys.path.insert(0, str(GOC_DU_AN / "src"))

from bds_chi_tra.lop_co_so import CauHinhError, DuLieuRongError, ThieuCotError
from bds_chi_tra.phan_tich import tong_hop, tra_loi_cau_hoi


@pytest.fixture
def bang_mau_chuan() -> pd.DataFrame:
    """Tạo bảng dữ liệu sạch mẫu gồm 15 tin rao tại 3 thành phố thuộc 3 vùng kinh tế."""
    return pd.DataFrame(
        {
            "ma_tin": [f"TIN_{i:02d}" for i in range(1, 16)],
            "loai_bds": (
                ["Căn hộ/Chung cư", "Nhà ở", "Căn hộ/Chung cư", "Nhà ở", "Căn hộ/Chung cư"]
                + ["Căn hộ/Chung cư"] * 5
                + ["Đất"] * 5
            ),
            "ten_tinh": ["Hà Nội"] * 5 + ["TP. Hồ Chí Minh"] * 5 + ["Cần Thơ"] * 5,
            "gia_dong": (
                [3.0e9, 3.3e9, 3.3e9, 3.6e9, 3.3e9]
                + [5.4e9] * 5
                + [1.5e9] * 5
            ),
            "dien_tich_m2": [60.0] * 15,
            "thu_nhap_nghin_dong_thang": [7500.0] * 5 + [8000.0] * 5 + [5000.0] * 5,
            "dan_so_nghin_nguoi": [8500.0] * 5 + [9500.0] * 5 + [1250.0] * 5,
            "mat_do_nguoi_km2": [2500.0] * 5 + [4500.0] * 5 + [870.0] * 5,
        }
    )


def test_tong_hop_theo_vung_kinh_te(bang_mau_chuan: pd.DataFrame) -> None:
    """Kiểm tra tổng hợp theo vùng kinh tế trả về đủ cột và không sửa bảng gốc."""
    ban_sao_goc = bang_mau_chuan.copy()
    ket_qua = tong_hop(bang_mau_chuan, ["vung_kinh_te"])

    pd.testing.assert_frame_equal(bang_mau_chuan, ban_sao_goc)
    assert len(ket_qua) == 3
    cot_mong_doi = {
        "vung_kinh_te",
        "so_tin",
        "don_gia_trung_vi",
        "don_gia_trung_binh",
        "don_gia_q25",
        "don_gia_q75",
        "mat_do_tin_100k_dan",
        "so_nam_thu_nhap",
    }
    assert cot_mong_doi.issubset(ket_qua.columns)
    assert ket_qua["vung_kinh_te"].tolist() == [
        "Đông Nam Bộ",
        "Đồng bằng sông Hồng",
        "Đồng bằng sông Cửu Long",
    ]


def test_tong_hop_bat_bien_so_lieu_tinh_tay(bang_mau_chuan: pd.DataFrame) -> None:
    """Đối chiếu bất biến các chỉ số của tong_hop với số liệu tính tay."""
    ket_qua = tong_hop(bang_mau_chuan, ["vung_kinh_te"]).set_index("vung_kinh_te")

    assert ket_qua.loc["Đông Nam Bộ", "so_tin"] == 5
    assert ket_qua.loc["Đông Nam Bộ", "don_gia_trung_vi"] == pytest.approx(90.0)
    assert ket_qua.loc["Đông Nam Bộ", "so_nam_thu_nhap"] == pytest.approx(56.25)
    assert ket_qua.loc["Đông Nam Bộ", "mat_do_tin_100k_dan"] == pytest.approx(5.0 / 95.0)

    assert ket_qua.loc["Đồng bằng sông Hồng", "don_gia_trung_vi"] == pytest.approx(55.0)
    assert ket_qua.loc["Đồng bằng sông Hồng", "so_nam_thu_nhap"] == pytest.approx(3300.0 / 90.0)
    assert ket_qua.loc["Đồng bằng sông Hồng", "mat_do_tin_100k_dan"] == pytest.approx(5.0 / 85.0)

    assert ket_qua.loc["Đồng bằng sông Cửu Long", "don_gia_trung_vi"] == pytest.approx(25.0)
    assert ket_qua.loc["Đồng bằng sông Cửu Long", "so_nam_thu_nhap"] == pytest.approx(25.0)
    assert ket_qua.loc["Đồng bằng sông Cửu Long", "mat_do_tin_100k_dan"] == pytest.approx(0.4)


def test_tong_hop_nhieu_cot_nhom(bang_mau_chuan: pd.DataFrame) -> None:
    """Kiểm tra gom nhóm đồng thời theo vùng kinh tế và loại bất động sản."""
    ket_qua = tong_hop(bang_mau_chuan, ["vung_kinh_te", "loai_bds"])

    assert len(ket_qua) == 4
    assert (ket_qua["don_gia_q25"] <= ket_qua["don_gia_trung_vi"]).all()
    assert (ket_qua["don_gia_trung_vi"] <= ket_qua["don_gia_q75"]).all()


def test_tra_loi_cau_hoi_bat_bien_ty_so_va_tuong_quan(bang_mau_chuan: pd.DataFrame) -> None:
    """Kiểm tra từ điển kết quả của tra_loi_cau_hoi khớp với tỷ số và tương quan tính tay."""
    kq = tra_loi_cau_hoi(bang_mau_chuan)

    assert kq["vung_don_gia_cao_nhat"] == "Đông Nam Bộ"
    assert kq["vung_don_gia_thap_nhat"] == "Đồng bằng sông Cửu Long"
    assert kq["ty_so_don_gia_cao_tren_thap"] == pytest.approx(3.6)
    assert kq["ty_so_so_nam_thu_nhap_cao_tren_thap"] == pytest.approx(2.25)
    assert kq["tinh_don_gia_cao_nhat"] == "TP. Hồ Chí Minh"
    assert kq["spearman_don_gia_thu_nhap"] == pytest.approx(1.0)
    for khoa_tq in (
        "pearson_don_gia_thu_nhap",
        "spearman_don_gia_thu_nhap",
        "pearson_mat_do_tin_dan_so",
        "spearman_mat_do_tin_dan_so",
    ):
        assert -1.0 <= float(kq[khoa_tq]) <= 1.0


def test_tong_hop_bang_rong() -> None:
    """Ca biên 1: Bảng đầu vào rỗng phải phát ngoại lệ DuLieuRongError."""
    with pytest.raises(DuLieuRongError):
        tong_hop(pd.DataFrame(), ["vung_kinh_te"])


def test_tra_loi_cau_hoi_bang_rong() -> None:
    """Ca biên 1: Bảng đầu vào rỗng ở tra_loi_cau_hoi phải phát DuLieuRongError."""
    with pytest.raises(DuLieuRongError):
        tra_loi_cau_hoi(pd.DataFrame())


def test_tong_hop_thieu_cot_bat_buoc(bang_mau_chuan: pd.DataFrame) -> None:
    """Ca biên 2: Thiếu cột bắt buộc phải phát ngoại lệ ThieuCotError."""
    bang_thieu = bang_mau_chuan.drop(columns=["gia_dong"])
    with pytest.raises(ThieuCotError):
        tong_hop(bang_thieu, ["vung_kinh_te"])


def test_tra_loi_cau_hoi_thieu_cot_bat_buoc(bang_mau_chuan: pd.DataFrame) -> None:
    """Ca biên 2: Thiếu cột thu nhập khi trả lời câu hỏi phải phát ThieuCotError."""
    bang_thieu = bang_mau_chuan.drop(columns=["thu_nhap_nghin_dong_thang"])
    with pytest.raises(ThieuCotError):
        tra_loi_cau_hoi(bang_thieu)


def test_tong_hop_cot_toan_gia_tri_thieu(bang_mau_chuan: pd.DataFrame) -> None:
    """Ca biên 3: Cột giá toàn NaN khiến không còn bản ghi hợp lệ phải phát DuLieuRongError."""
    bang_nan = bang_mau_chuan.copy()
    bang_nan["gia_dong"] = np.nan
    with pytest.raises(DuLieuRongError):
        tong_hop(bang_nan, ["vung_kinh_te"])


def test_tra_loi_cau_hoi_cot_toan_gia_tri_thieu(bang_mau_chuan: pd.DataFrame) -> None:
    """Ca biên 3: Cột thu nhập toàn NaN không tính được số năm thu nhập phải phát DuLieuRongError."""
    bang_nan = bang_mau_chuan.copy()
    bang_nan["thu_nhap_nghin_dong_thang"] = np.nan
    with pytest.raises(DuLieuRongError):
        tra_loi_cau_hoi(bang_nan)


def test_tong_hop_danh_sach_nhom_rong(bang_mau_chuan: pd.DataFrame) -> None:
    """Ca biên cấu hình: Truyền danh sách cột nhóm rỗng phải phát CauHinhError."""
    with pytest.raises(CauHinhError):
        tong_hop(bang_mau_chuan, [])