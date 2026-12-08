"""Kiểm thử khâu nạp và ghép nguồn."""

import json
import shutil
from pathlib import Path

import pytest
import yaml

from bds_chi_tra import nap, nap_du_lieu
from bds_chi_tra.cau_hinh import CauHinh
from bds_chi_tra.lop_co_so import (
    CauHinhError,
    DuLieuRongError,
    NguonKhongDocDuocError,
    ThieuCotError,
)
from bds_chi_tra.nap import BoGhepNguon

MAU = Path(__file__).parent / "du_lieu_mau"
TEN_TEP = ("tin_rao.json", "thu_nhap.xlsx", "dan_so.xlsx")


@pytest.fixture
def thu_muc(tmp_path, monkeypatch):
    """Chép dữ liệu mẫu vào thư mục tạm và trỏ nap_du_lieu tới cấu hình thử."""
    for ten in TEN_TEP:
        shutil.copy(MAU / ten, tmp_path / ten)
    cau_hinh = CauHinh.tu_tep(nap.TEP_CAU_HINH).noi_dung
    for khoa, ten in zip(("tin_rao", "thu_nhap", "dan_so"), TEN_TEP):
        cau_hinh["nap"][khoa]["ten_tep"] = ten
    tep = tmp_path / "cau_hinh.yaml"
    tep.write_text(yaml.safe_dump(cau_hinh, allow_unicode=True), encoding="utf-8")
    monkeypatch.setattr(nap, "TEP_CAU_HINH", tep)
    return tmp_path


def doc_tin(thu_muc):
    return json.loads((thu_muc / "tin_rao.json").read_text(encoding="utf-8"))


def ghi_tin(thu_muc, ban_ghi):
    (thu_muc / "tin_rao.json").write_text(json.dumps(ban_ghi), encoding="utf-8")


def test_nap_du_lieu_giu_nguyen_so_dong(thu_muc):
    assert len(nap_du_lieu(thu_muc)) == 6


def test_nap_du_lieu_ghep_ten_tinh_lech_dau(thu_muc):
    bang = nap_du_lieu(thu_muc)
    khanh_hoa = bang[bang["khoa_tinh"] == "khanhhoa"]
    assert khanh_hoa["thu_nhap_nghin_dong_thang"].tolist() == [5000]
    hcm = bang[bang["khoa_tinh"] == "tphochiminh"]
    assert hcm["dan_so_nghin_nguoi"].tolist() == [9550, 9550]


def test_nap_du_lieu_tinh_khong_khop(thu_muc, caplog):
    bang = nap_du_lieu(thu_muc)
    la = bang[bang["ten_tinh"] == "Tỉnh Không Có"]
    assert la["thu_nhap_nghin_dong_thang"].isna().all()
    assert "Tỉnh Không Có" in caplog.text


def test_nap_du_lieu_bang_rong(thu_muc):
    ghi_tin(thu_muc, [])
    with pytest.raises(DuLieuRongError):
        nap_du_lieu(thu_muc)


def test_nap_du_lieu_thieu_cot(thu_muc):
    ghi_tin(thu_muc, [{k: v for k, v in r.items() if k != "price"} for r in doc_tin(thu_muc)])
    with pytest.raises(ThieuCotError, match="tin_rao.json.*price"):
        nap_du_lieu(thu_muc)


def test_nap_du_lieu_cot_toan_gia_tri_thieu(thu_muc):
    ghi_tin(thu_muc, [{**r, "size": None} for r in doc_tin(thu_muc)])
    assert nap_du_lieu(thu_muc)["dien_tich_m2"].isna().all()


def test_nap_du_lieu_thieu_tep(tmp_path):
    with pytest.raises(NguonKhongDocDuocError):
        nap_du_lieu(tmp_path)


@pytest.mark.parametrize("ten", ["TP.Hồ Chí Minh", "TP. Hồ Chí Minh", "Tp Hồ Chí Minh"])
def test_tao_khoa_tinh_cac_cach_viet(ten):
    assert BoGhepNguon.tao_khoa_tinh(ten) == "tphochiminh"


def test_cau_hinh_thieu_khoi_nap():
    with pytest.raises(CauHinhError):
        CauHinh({})
