"""Kiểm thử khâu làm sạch và thống kê chất lượng dữ liệu."""

import importlib
import logging
from pathlib import Path

import pandas as pd
import pytest
import yaml

from bds_chi_tra import lam_sach, thong_ke_lam_sach
from bds_chi_tra.lam_sach import ThongKeLamSach
from bds_chi_tra.lop_co_so import ThieuCotError

GOC_DU_AN = Path(__file__).resolve().parents[1]
TEP_BANG_MAU = (
    Path(__file__).resolve().parent
    / "du_lieu_mau"
    / "bang_tin_rao_lam_sach.csv"
)
mo_dun_lam_sach = importlib.import_module("bds_chi_tra.lam_sach")


@pytest.fixture
def cau_hinh_thu(tmp_path, monkeypatch):
    """Tạo cấu hình làm sạch riêng trong thư mục tạm cho từng test."""
    cau_hinh = yaml.safe_load((GOC_DU_AN / "cau_hinh.yaml").read_text(encoding="utf-8"))
    tep = tmp_path / "cau_hinh.yaml"
    tep.write_text(yaml.safe_dump(cau_hinh, allow_unicode=True, sort_keys=False), encoding="utf-8",)
    monkeypatch.setattr(mo_dun_lam_sach, "TEP_CAU_HINH", tep)
    return tep


@pytest.fixture
def bang_mau(cau_hinh_thu):
    """Đọc bảng mẫu làm sạch từ tests/du_lieu_mau/."""
    return pd.read_csv(TEP_BANG_MAU, encoding="utf-8")


def test_lam_sach_xu_ly_du_lieu_thuong(bang_mau):
    ket_qua = lam_sach(bang_mau)
    assert ket_qua["ma_tin"].tolist() == [1, 2, 3]
    assert ket_qua.loc[ket_qua["ma_tin"] == 1, "gia_dong"].iloc[0] == 5_000_000_000


def test_lam_sach_giu_gia_tri_thieu_theo_cot(bang_mau):
    ket_qua = lam_sach(bang_mau)
    dong_thieu_dien_tich = ket_qua.loc[ket_qua["ma_tin"] == 2].iloc[0]
    assert pd.isna(dong_thieu_dien_tich["dien_tich_m2"])
    assert pd.isna(dong_thieu_dien_tich["so_phong"])


def test_lam_sach_xoa_trung_va_giu_ban_moi_nhat(bang_mau):
    ket_qua = lam_sach(bang_mau)
    assert ket_qua["ma_tin"].is_unique
    assert ket_qua.loc[ket_qua["ma_tin"] == 1, "gia_dong"].iloc[0] == 5_000_000_000


def test_lam_sach_chuyen_doi_kieu_du_lieu(bang_mau):
    ket_qua = lam_sach(bang_mau)
    assert pd.api.types.is_datetime64_any_dtype(ket_qua["thoi_diem_dang"].dtype)
    assert str(ket_qua["so_phong"].dtype) == "Int64"


def test_lam_sach_chuan_hoa_danh_muc(bang_mau):
    ket_qua = lam_sach(bang_mau).set_index("ma_tin")
    assert ket_qua.loc[2, "loai_bds"] == "Căn hộ/Chung cư"
    assert ket_qua.loc[3, "loai_bds"] == "Nhà ở"


def test_lam_sach_loc_dien_tich_va_don_gia_ngoai_nguong(bang_mau):
    ket_qua = lam_sach(bang_mau)
    assert set(ket_qua["ma_tin"]) == {1, 2, 3}
    assert 4 not in ket_qua["ma_tin"].values
    assert 5 not in ket_qua["ma_tin"].values
    assert 6 not in ket_qua["ma_tin"].values
    assert 7 not in ket_qua["ma_tin"].values
    assert 8 not in ket_qua["ma_tin"].values


def test_lam_sach_bang_rong(cau_hinh_thu):
    bang = pd.DataFrame(columns=["ma_tin", "thoi_diem_dang", "loai_bds", "gia_dong", "dien_tich_m2", "so_phong", ])
    ket_qua = lam_sach(bang)
    assert ket_qua.empty
    assert ket_qua.columns.tolist() == bang.columns.tolist()


def test_lam_sach_thieu_cot_bat_buoc(cau_hinh_thu):
    bang = pd.DataFrame({"ma_tin": [1]})
    with pytest.raises(ThieuCotError):
        lam_sach(bang)


def test_lam_sach_cot_toan_gia_tri_thieu_so_phong(bang_mau):
    bang_mau["so_phong"] = pd.NA
    ket_qua = lam_sach(bang_mau)
    assert not ket_qua.empty
    assert ket_qua["so_phong"].isna().all()
    assert str(ket_qua["so_phong"].dtype) == "Int64"


def test_thong_ke_lam_sach_bang_rong(cau_hinh_thu):
    cot = ["ma_tin", "thoi_diem_dang", "loai_bds", "gia_dong", "dien_tich_m2", "so_phong", ]
    bang = pd.DataFrame(columns=cot)

    assert thong_ke_lam_sach(bang, bang) == {
        "gia_tri_thieu": 0,
        "ban_ghi_trung": 0,
        "kieu_sai": 0,
        "danh_muc_chuan_hoa": 0,
    }


def test_thong_ke_lam_sach_thieu_cot(cau_hinh_thu):
    bang = pd.DataFrame({"ma_tin": [1]})
    with pytest.raises(ThieuCotError):
        thong_ke_lam_sach(bang, bang)


def test_thong_ke_lam_sach_cot_toan_gia_tri_thieu(bang_mau):
    bang_mau["so_phong"] = pd.NA
    sau = lam_sach(bang_mau)
    ket_qua = thong_ke_lam_sach(bang_mau, sau)
    assert ket_qua["gia_tri_thieu"] == 10


def test_thong_ke_lam_sach_co_dung_bon_khoa(bang_mau):
    sau = lam_sach(bang_mau)

    assert list(thong_ke_lam_sach(bang_mau, sau)) == [
        "gia_tri_thieu",
        "ban_ghi_trung",
        "kieu_sai",
        "danh_muc_chuan_hoa",
    ]


def test_thong_ke_lam_sach_lop_co_eq_repr_va_tong():
    thong_ke_1 = ThongKeLamSach(2, 3, 4, 5)
    thong_ke_2 = ThongKeLamSach(2, 3, 4, 5)

    assert thong_ke_1 == thong_ke_2
    assert thong_ke_1.tong == 14
    assert "ThongKeLamSach" in repr(thong_ke_1)
    assert thong_ke_1 != object()


def test_lam_sach_khong_thay_doi_bang_dau_vao(bang_mau):
    ban_sao = bang_mau.copy(deep=True)
    lam_sach(bang_mau)
    pd.testing.assert_frame_equal(bang_mau, ban_sao)


def test_lam_sach_lap_lai_cho_ket_qua_tuong_duong(bang_mau):
    ket_qua_1 = lam_sach(bang_mau)
    ket_qua_2 = lam_sach(bang_mau)
    pd.testing.assert_frame_equal(ket_qua_1, ket_qua_2)


def test_thong_ke_lam_sach_doi_chieu_so_tinh_tay(bang_mau):
    sau = lam_sach(bang_mau)
    ket_qua = thong_ke_lam_sach(bang_mau, sau)
    assert ket_qua == {
        "gia_tri_thieu": 3,
        "ban_ghi_trung": 1,
        "kieu_sai": 16,
        "danh_muc_chuan_hoa": 2,
    }


def test_lam_sach_neu_thoi_diem_trung_giu_dong_xuat_hien_sau(bang_mau):
    bang_mau.loc[1, "thoi_diem_dang"] = bang_mau.loc[0, "thoi_diem_dang"]
    bang_mau.loc[1, "gia_dong"] = 5_500_000_000
    ket_qua = lam_sach(bang_mau)
    gia_tin_1 = ket_qua.loc[ket_qua["ma_tin"] == 1, "gia_dong"].iloc[0]
    assert gia_tin_1 == 5_500_000_000


def test_lam_sach_ghi_nhat_ky_ly_do_loai(caplog, bang_mau):
    caplog.set_level(logging.INFO, logger="bds_chi_tra.lam_sach")
    lam_sach(bang_mau)
    assert "dòng trùng ma_tin" in caplog.text
    assert "vượt phân vị diện tích" in caplog.text
    assert "đơn giá ngoài khoảng" in caplog.text
