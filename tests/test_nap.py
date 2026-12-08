"""Kiểm thử khâu nạp và ghép nguồn."""

import json
from pathlib import Path

import pytest

from bds_chi_tra import nap_du_lieu
from bds_chi_tra.cau_hinh import CauHinh
from bds_chi_tra.lop_co_so import CauHinhError, DuLieuRongError, NguonDuLieu, ThieuCotError
from bds_chi_tra.nap import BoGhepNguon, NguonJsonTinRao, NguonThuNhapExcel

MAU = Path(__file__).parent / "du_lieu_mau"
DOI_TEN = {"ad_id": "ma_tin", "region_name": "ten_tinh", "size": "dien_tich_m2"}
COT_THU_NHAP = ["ten_tinh", "thu_nhap_nghin_dong_thang"]
COT_DAN_SO = ["ten_tinh", "dien_tich_km2", "dan_so_nghin_nguoi", "mat_do_nguoi_km2"]


def ghi_json(thu_muc, ban_ghi):
    tep = thu_muc / "tin.json"
    tep.write_text(json.dumps(ban_ghi), encoding="utf-8")
    return tep


def tao_cau_hinh(thu_muc):
    def excel(ten, cot):
        return {"duong_dan": str(MAU / ten), "so_dong_tieu_de": 4, "ten_cot": cot}

    noi_dung = {
        "nap": {
            "tin_rao": {"duong_dan": str(MAU / "tin_rao.json"), "doi_ten_cot": DOI_TEN},
            "thu_nhap": excel("thu_nhap.xlsx", COT_THU_NHAP),
            "dan_so": excel("dan_so.xlsx", COT_DAN_SO),
        }
    }
    tep = thu_muc / "cau_hinh.yaml"
    tep.write_text(json.dumps(noi_dung), encoding="utf-8")  # JSON cũng là YAML hợp lệ
    return tep


def test_nap_giu_nguyen_so_dong_va_ghep_lech_dau(tmp_path):
    bang = nap_du_lieu(tao_cau_hinh(tmp_path))
    assert len(bang) == 6
    khanh_hoa = bang[bang["khoa_tinh"] == "khanhhoa"]
    assert khanh_hoa["thu_nhap_nghin_dong_thang"].tolist() == [5000]
    hcm = bang[bang["khoa_tinh"] == "tphochiminh"]
    assert hcm["dan_so_nghin_nguoi"].tolist() == [9550, 9550]


def test_tinh_khong_khop_de_trong(tmp_path):
    bang = nap_du_lieu(tao_cau_hinh(tmp_path))
    la = bang[bang["ten_tinh"] == "Tỉnh Không Có"]
    assert la["thu_nhap_nghin_dong_thang"].isna().all()


def test_ghi_nhan_khoa_khong_khop():
    bo_ghep = BoGhepNguon(
        NguonJsonTinRao(MAU / "tin_rao.json", DOI_TEN),
        [NguonThuNhapExcel(MAU / "thu_nhap.xlsx", COT_THU_NHAP, 4)],
    )
    bo_ghep.ghep()
    assert len(bo_ghep) == 2
    assert bo_ghep.khoa_khong_khop == {"thu_nhap.xlsx": ["Tỉnh Không Có"]}


@pytest.mark.parametrize(
    "ten", ["TP.Hồ Chí Minh", "TP. Hồ Chí Minh", "Tp Hồ Chí Minh"]
)
def test_tao_khoa_tinh(ten):
    assert BoGhepNguon.tao_khoa_tinh(ten) == "tphochiminh"


def test_bang_rong(tmp_path):
    with pytest.raises(DuLieuRongError):
        NguonJsonTinRao(ghi_json(tmp_path, []), DOI_TEN).doc()


def test_thieu_cot_neu_ro_tep_va_cot(tmp_path):
    tep = ghi_json(tmp_path, [{"ad_id": 1, "size": 10}])
    with pytest.raises(ThieuCotError, match="tin.json.*region_name"):
        NguonJsonTinRao(tep, DOI_TEN).doc()


def test_cot_toan_gia_tri_thieu(tmp_path):
    tep = ghi_json(tmp_path, [{"ad_id": 1, "region_name": "Hà Nội", "size": None}])
    assert NguonJsonTinRao(tep, DOI_TEN).doc()["dien_tich_m2"].isna().all()


def test_khong_tao_duoc_lop_truu_tuong():
    with pytest.raises(TypeError):
        NguonDuLieu("x")


def test_cau_hinh_thieu_khoi_nap():
    with pytest.raises(CauHinhError):
        CauHinh({})
