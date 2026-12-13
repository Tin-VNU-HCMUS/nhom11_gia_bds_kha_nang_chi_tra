"""Phân tích chênh lệch đơn giá bất động sản và khả năng chi trả theo thu nhập."""

from collections.abc import Iterable
import logging
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import (
    CauHinhError,
    DuLieuRongError,
    KhoaGhepError,
    NguonKhongDocDuocError,
    ThieuCotError,
)
from .nap import BoGhepNguon

nhat_ky = logging.getLogger(__name__)
TEP_CAU_HINH = Path("cau_hinh.yaml")
TEP_VUNG_MAU = Path("tests/du_lieu_mau/vung_kinh_te.csv")
COT_BANG_VUNG = ("ten_tinh", "vung_kinh_te")
COT_DON_GIA = ("gia_dong", "dien_tich_m2")
COT_CHI_SO_TINH = (
    "gia_dong",
    "dien_tich_m2",
    "thu_nhap_nghin_dong_thang",
    "dan_so_nghin_nguoi",
)


class BangTraVung:
    """Đọc và quản lý bảng tra cứu 63 tỉnh/thành sang 6 vùng kinh tế.

    Tham so:
        duong_dan: Đường dẫn tới tệp CSV bảng tra vùng kinh tế.
        bi_danh: Bảng bí danh khóa tỉnh dùng khi chuẩn hóa tên địa phương.
        so_tinh_bat_buoc: Số tỉnh bắt buộc trong bảng tra (mặc định 63, None nếu bỏ qua).

    Ngoai le:
        NguonKhongDocDuocError: Tệp CSV không tồn tại hoặc không đọc được.
        DuLieuRongError: Tệp CSV không có dòng dữ liệu nào.
        ThieuCotError: Thiếu cột ``ten_tinh`` hoặc ``vung_kinh_te``.
        KhoaGhepError: Khóa tỉnh bị trùng lặp trong bảng tra vùng.
        CauHinhError: Số lượng tỉnh trong bảng tra không khớp ``so_tinh_bat_buoc``.
    """

    def __init__(
        self,
        duong_dan: str | Path,
        bi_danh: dict[str, str] | None = None,
        so_tinh_bat_buoc: int | None = 63,
    ) -> None:
        self._duong_dan = Path(duong_dan)
        self._bi_danh = dict(bi_danh or {})
        self._so_tinh_bat_buoc = so_tinh_bat_buoc
        self._bang = self._doc_va_kiem_tra()

    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinh | None = None) -> "BangTraVung":
        """Khởi tạo bảng tra vùng từ đối tượng ``CauHinh``.

        Tham so:
            cau_hinh: Đối tượng cấu hình đã kiểm tra, None sẽ đọc từ ``TEP_CAU_HINH``.

        Tra ve:
            Đối tượng ``BangTraVung`` đã kiểm tra hợp lệ.
        """
        ch = cau_hinh or CauHinh.tu_tep(TEP_CAU_HINH)
        khoi_pt = ch.noi_dung.get("phan_tich", {})
        tep_vung = khoi_pt.get("tep_vung_kinh_te", "data/external/vung_kinh_te.csv")
        so_tinh = khoi_pt.get("so_tinh_chuan", 63)
        bi_danh = ch.nap.get("bi_danh_tinh", {})
        return cls(ch.duong_dan(tep_vung), bi_danh=bi_danh, so_tinh_bat_buoc=so_tinh)

    @property
    def duong_dan(self) -> Path:
        """Đường dẫn tệp bảng tra vùng kinh tế (chỉ đọc)."""
        return self._duong_dan

    @property
    def bang(self) -> pd.DataFrame:
        """Bản sao bảng tra cứu gồm ``khoa_tinh``, ``ten_tinh_chuan``, ``vung_kinh_te``."""
        return self._bang.copy()

    def __len__(self) -> int:
        return len(self._bang)

    def __repr__(self) -> str:
        return f"BangTraVung('{self.duong_dan.as_posix()}', so_tinh={len(self)})"

    def _doc_va_kiem_tra(self) -> pd.DataFrame:
        if not self._duong_dan.is_file():
            raise NguonKhongDocDuocError(f"Không tìm thấy bảng tra vùng: {self._duong_dan}")
        try:
            bang = pd.read_csv(self._duong_dan, encoding="utf-8")
        except (ValueError, OSError, UnicodeDecodeError) as loi:
            raise NguonKhongDocDuocError(
                f"Không đọc được bảng tra vùng {self._duong_dan}"
            ) from loi
        if bang.empty:
            raise DuLieuRongError(f"Bảng tra vùng {self._duong_dan} không có dữ liệu")
        thieu = [cot for cot in COT_BANG_VUNG if cot not in bang.columns]
        if thieu:
            raise ThieuCotError(self._duong_dan.name, thieu)
        bang = bang.dropna(subset=["ten_tinh", "vung_kinh_te"]).copy()
        if bang.empty:
            raise DuLieuRongError(f"Bảng tra vùng {self._duong_dan} toàn giá trị thiếu")
        bang["khoa_tinh"] = bang["ten_tinh"].map(
            lambda t: BoGhepNguon.tao_khoa_tinh(t, self._bi_danh)
        )
        trung = bang.loc[bang["khoa_tinh"].duplicated(), "ten_tinh"].tolist()
        if trung:
            raise KhoaGhepError(f"Khóa tỉnh bị trùng trong {self._duong_dan.name}: {trung}")
        if self._so_tinh_bat_buoc is not None and len(bang) != self._so_tinh_bat_buoc:
            raise CauHinhError(
                f"Bảng tra vùng cần đúng {self._so_tinh_bat_buoc} tỉnh, hiện có {len(bang)}"
            )
        bang = bang.rename(columns={"ten_tinh": "ten_tinh_chuan"})
        return bang[["khoa_tinh", "ten_tinh_chuan", "vung_kinh_te"]].reset_index(drop=True)

    def gan_vung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Gắn cột ``vung_kinh_te`` vào bảng dữ liệu dựa trên khóa tỉnh chuẩn hóa.

        Tham so:
            df: Bảng dữ liệu có cột ``khoa_tinh`` hoặc ``ten_tinh``.

        Tra ve:
            Bản sao bảng dữ liệu có bổ sung cột ``vung_kinh_te``.

        Ngoai le:
            DuLieuRongError: Bảng đầu vào rỗng.
            ThieuCotError: Bảng đầu vào thiếu cả ``khoa_tinh`` và ``ten_tinh``.
        """
        if df.empty:
            raise DuLieuRongError("Bảng dữ liệu truyền vào gan_vung đang rỗng")
        if "khoa_tinh" not in df.columns and "ten_tinh" not in df.columns:
            raise ThieuCotError("df", ["khoa_tinh"])
        ket_qua = df.copy()
        if "khoa_tinh" not in ket_qua.columns:
            ket_qua["khoa_tinh"] = ket_qua["ten_tinh"].map(
                lambda t: BoGhepNguon.tao_khoa_tinh(t, self._bi_danh)
            )
        if "vung_kinh_te" in ket_qua.columns:
            ket_qua = ket_qua.drop(columns=["vung_kinh_te"])
        ket_qua = ket_qua.merge(
            self._bang[["khoa_tinh", "vung_kinh_te"]],
            on="khoa_tinh",
            how="left",
            validate="many_to_one",
        )
        khong_khop = int(ket_qua["vung_kinh_te"].isna().sum())
        if khong_khop:
            nhat_ky.warning("gan_vung: %d dòng không ánh xạ được vùng kinh tế", khong_khop)
        return ket_qua


def _tao_bang_vung_mac_dinh() -> BangTraVung:
    try:
        return BangTraVung.tu_cau_hinh()
    except (NguonKhongDocDuocError, CauHinhError):
        return BangTraVung(TEP_VUNG_MAU)


def _tuong_quan_cap(x: pd.Series, y: pd.Series, phuong_phap: str) -> float:
    cap = pd.DataFrame({"x": x, "y": y}).dropna()
    if len(cap) < 2 or cap["x"].nunique() < 2 or cap["y"].nunique() < 2:
        return float("nan")
    if phuong_phap == "spearman":
        he_so = cap["x"].rank().corr(cap["y"].rank(), method="pearson")
    else:
        he_so = cap["x"].corr(cap["y"], method=phuong_phap)
    return round(float(he_so), 4)


class PhanTichKhaNangChiTra:
    """Tính toán đơn giá, số năm thu nhập, mật độ tin rao và tương quan theo địa phương.

    Tham so:
        bang_tra_vung: Đối tượng tra cứu 63 tỉnh sang 6 vùng kinh tế (None tự nạp mặc định).
        dien_tich_chuan: Diện tích bất động sản tiêu chuẩn tính bằng m2 (mặc định 60.0).
        so_thang_nam: Số tháng thu nhập quy đổi trong một năm (mặc định 12).
        mau_so_dan_so: Quy mô dân số chuẩn hóa mật độ tin rao (mặc định 100000).
        so_tin_toi_thieu_tinh: Ngưỡng số tin tối thiểu của một tỉnh khi tính tương quan.

    Ngoai le:
        CauHinhError: Tham số diện tích chuẩn, số tháng hoặc mẫu số dân số không dương.
    """

    def __init__(
        self,
        bang_tra_vung: BangTraVung | None = None,
        dien_tich_chuan: float = 60.0,
        so_thang_nam: int = 12,
        mau_so_dan_so: float = 100_000.0,
        so_tin_toi_thieu_tinh: int = 5,
    ) -> None:
        if dien_tich_chuan <= 0 or so_thang_nam <= 0 or mau_so_dan_so <= 0:
            raise CauHinhError("Tham số diện tích chuẩn, số tháng và mẫu số dân số phải dương")
        self._bang_tra_vung = bang_tra_vung or _tao_bang_vung_mac_dinh()
        self._dien_tich_chuan = float(dien_tich_chuan)
        self._so_thang_nam = int(so_thang_nam)
        self._mau_so_dan_so = float(mau_so_dan_so)
        self._so_tin_toi_thieu_tinh = int(so_tin_toi_thieu_tinh)

    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinh | None = None) -> "PhanTichKhaNangChiTra":
        """Khởi tạo bộ phân tích từ đối tượng ``CauHinh``.

        Tham so:
            cau_hinh: Đối tượng cấu hình đã kiểm tra, None sẽ đọc từ ``TEP_CAU_HINH``.

        Tra ve:
            Đối tượng ``PhanTichKhaNangChiTra`` với các tham số đọc từ cấu hình.
        """
        ch = cau_hinh or CauHinh.tu_tep(TEP_CAU_HINH)
        khoi_pt = ch.noi_dung.get("phan_tich", {})
        try:
            bang_vung = BangTraVung.tu_cau_hinh(ch)
        except (NguonKhongDocDuocError, CauHinhError):
            bang_vung = BangTraVung(TEP_VUNG_MAU, bi_danh=ch.nap.get("bi_danh_tinh", {}))
        return cls(
            bang_tra_vung=bang_vung,
            dien_tich_chuan=khoi_pt.get("dien_tich_tieu_chuan_m2", 60.0),
            so_thang_nam=khoi_pt.get("so_thang_nam", 12),
            mau_so_dan_so=khoi_pt.get("mau_so_dan_so", 100_000.0),
            so_tin_toi_thieu_tinh=khoi_pt.get("so_tin_toi_thieu_tinh", 5),
        )

    @property
    def bang_tra_vung(self) -> BangTraVung:
        """Đối tượng bảng tra cứu vùng kinh tế đang sử dụng."""
        return self._bang_tra_vung

    @property
    def dien_tich_chuan(self) -> float:
        """Diện tích bất động sản tiêu chuẩn (m2)."""
        return self._dien_tich_chuan

    @property
    def so_thang_nam(self) -> int:
        """Số tháng thu nhập trong một năm."""
        return self._so_thang_nam

    def __repr__(self) -> str:
        return (
            f"PhanTichKhaNangChiTra(dien_tich_chuan={self._dien_tich_chuan}, "
            f"so_thang_nam={self._so_thang_nam})"
        )

    def _kiem_tra_bang(self, df: pd.DataFrame, cot_bat_buoc: Iterable[str]) -> pd.DataFrame:
        if df.empty:
            raise DuLieuRongError("Bảng dữ liệu truyền vào phân tích đang rỗng")
        thieu = [cot for cot in cot_bat_buoc if cot not in df.columns]
        if thieu:
            raise ThieuCotError("df", thieu)
        return df.copy()

    def tinh_don_gia(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tính cột dẫn xuất ``don_gia_trieu_m2`` cho từng tin rao hợp lệ.

        Tham so:
            df: Bảng dữ liệu có cột ``gia_dong`` và ``dien_tich_m2``.

        Tra ve:
            Bản sao bảng dữ liệu chỉ giữ dòng hợp lệ kèm cột ``don_gia_trieu_m2``.

        Ngoai le:
            DuLieuRongError: Bảng rỗng hoặc không còn dòng nào có giá và diện tích dương.
            ThieuCotError: Thiếu cột ``gia_dong`` hoặc ``dien_tich_m2``.
        """
        bang = self._kiem_tra_bang(df, COT_DON_GIA)
        gia = pd.to_numeric(bang["gia_dong"], errors="coerce")
        dien_tich = pd.to_numeric(bang["dien_tich_m2"], errors="coerce")
        hop_le = (gia > 0) & (dien_tich > 0)
        bang = bang.loc[hop_le].copy()
        if bang.empty:
            raise DuLieuRongError("Không có bản ghi nào có gia_dong và dien_tich_m2 hợp lệ")
        bang["don_gia_trieu_m2"] = (
            gia.loc[hop_le].to_numpy(dtype=float)
            / dien_tich.loc[hop_le].to_numpy(dtype=float)
            / 1_000_000.0
        )
        return bang

    def tong_hop_theo_tinh(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tổng hợp đơn giá trung vị, mật độ tin và số năm thu nhập theo từng tỉnh/thành.

        Tham so:
            df: Bảng dữ liệu bất động sản đã ghép thu nhập và dân số.

        Tra ve:
            Bảng tổng hợp mỗi dòng là một tỉnh/thành phố kèm các chỉ số khả năng chi trả.

        Ngoai le:
            DuLieuRongError: Bảng đầu vào rỗng hoặc không có dữ liệu hợp lệ.
            ThieuCotError: Thiếu cột định danh tỉnh hoặc cột chỉ số bắt buộc.
        """
        bang = self._kiem_tra_bang(df, COT_CHI_SO_TINH)
        if "khoa_tinh" not in bang.columns and "ten_tinh" not in bang.columns:
            raise ThieuCotError("df", ["ten_tinh"])
        if "vung_kinh_te" not in bang.columns:
            bang = self._bang_tra_vung.gan_vung(bang)
        bang = self.tinh_don_gia(bang)

        cot_nhom = "khoa_tinh" if "khoa_tinh" in bang.columns else "ten_tinh"
        phep_gom: dict[str, Any] = {
            "so_tin": ("don_gia_trieu_m2", "count"),
            "don_gia_trung_vi": ("don_gia_trieu_m2", "median"),
            "dien_tich_trung_vi": ("dien_tich_m2", "median"),
            "thu_nhap_nghin_dong_thang": ("thu_nhap_nghin_dong_thang", "first"),
            "dan_so_nghin_nguoi": ("dan_so_nghin_nguoi", "first"),
        }
        if "ten_tinh" in bang.columns and cot_nhom != "ten_tinh":
            phep_gom["ten_tinh"] = ("ten_tinh", "first")
        if "vung_kinh_te" in bang.columns:
            phep_gom["vung_kinh_te"] = ("vung_kinh_te", "first")
        if "mat_do_nguoi_km2" in bang.columns:
            phep_gom["mat_do_nguoi_km2"] = ("mat_do_nguoi_km2", "first")

        kq = bang.groupby(cot_nhom, as_index=False).agg(**phep_gom)
        dan_so_nguoi = kq["dan_so_nghin_nguoi"].to_numpy(dtype=float) * 1000.0
        thu_nhap_trieu = kq["thu_nhap_nghin_dong_thang"].to_numpy(dtype=float) / 1000.0
        don_gia = kq["don_gia_trung_vi"].to_numpy(dtype=float)

        kq["mat_do_tin_100k_dan"] = np.where(
            dan_so_nguoi > 0,
            (kq["so_tin"].to_numpy(dtype=float) / dan_so_nguoi) * self._mau_so_dan_so,
            np.nan,
        )
        kq["so_nam_thu_nhap"] = np.where(
            thu_nhap_trieu > 0,
            (don_gia * self._dien_tich_chuan) / (thu_nhap_trieu * self._so_thang_nam),
            np.nan,
        )
        return kq.sort_values("so_nam_thu_nhap", ascending=False).reset_index(drop=True)

    def _bo_sung_chi_so_nhom(
        self,
        bang: pd.DataFrame,
        kq: pd.DataFrame,
        ds_theo: list[str],
    ) -> pd.DataFrame:
        cot_tinh = "khoa_tinh" if "khoa_tinh" in bang.columns else (
            "ten_tinh" if "ten_tinh" in bang.columns else None
        )
        cot_duy_nhat = [*ds_theo, cot_tinh] if cot_tinh and cot_tinh not in ds_theo else ds_theo
        bang_tinh_nhom = bang.drop_duplicates(subset=cot_duy_nhat)

        chi_so_phu: list[dict[str, Any]] = []
        for khoa_nhom, nhom_df in bang_tinh_nhom.groupby(ds_theo, dropna=False):
            bo_khoa = khoa_nhom if isinstance(khoa_nhom, tuple) else (khoa_nhom,)
            ban_ghi: dict[str, Any] = dict(zip(ds_theo, bo_khoa))
            tn = pd.to_numeric(nhom_df["thu_nhap_nghin_dong_thang"], errors="coerce")
            ds = pd.to_numeric(nhom_df["dan_so_nghin_nguoi"], errors="coerce")
            hop_le = tn.notna() & ds.notna() & (ds > 0)
            if hop_le.any():
                tong_ds = float(ds.loc[hop_le].sum())
                tn_bq = float(np.average(tn.loc[hop_le], weights=ds.loc[hop_le]))
            else:
                tong_ds = float(ds.dropna().sum()) if ds.notna().any() else np.nan
                tn_bq = float(tn.dropna().mean()) if tn.notna().any() else np.nan
            ban_ghi["thu_nhap_bq_nghin_dong_thang"] = tn_bq
            ban_ghi["tong_dan_so_nghin_nguoi"] = tong_ds
            chi_so_phu.append(ban_ghi)

        phu_df = pd.DataFrame(chi_so_phu)
        kq = kq.merge(phu_df, on=ds_theo, how="left")
        dan_so_nguoi = kq["tong_dan_so_nghin_nguoi"].to_numpy(dtype=float) * 1000.0
        thu_nhap_trieu = kq["thu_nhap_bq_nghin_dong_thang"].to_numpy(dtype=float) / 1000.0
        don_gia = kq["don_gia_trung_vi"].to_numpy(dtype=float)

        kq["mat_do_tin_100k_dan"] = np.where(
            dan_so_nguoi > 0,
            (kq["so_tin"].to_numpy(dtype=float) / dan_so_nguoi) * self._mau_so_dan_so,
            np.nan,
        )
        kq["so_nam_thu_nhap"] = np.where(
            thu_nhap_trieu > 0,
            (don_gia * self._dien_tich_chuan) / (thu_nhap_trieu * self._so_thang_nam),
            np.nan,
        )
        return kq

    def tong_hop_theo_nhom(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Gom nhóm dữ liệu theo danh sách cột và tính các chỉ số thống kê mô tả.

        Tham so:
            df: Bảng dữ liệu đã làm sạch.
            theo: Danh sách tên cột dùng để phân nhóm.

        Tra ve:
            Bảng mới, mỗi dòng là một nhóm, kèm đơn giá trung vị, phân vị và chỉ số chi trả.

        Ngoai le:
            CauHinhError: Danh sách cột nhóm ``theo`` rỗng.
            DuLieuRongError: Bảng đầu vào rỗng hoặc không còn dữ liệu hợp lệ.
            ThieuCotError: Một cột trong ``theo`` hoặc cột giá/diện tích không có trong ``df``.
        """
        ds_theo = list(theo)
        if not ds_theo:
            raise CauHinhError("Danh sách cột nhóm 'theo' không được rỗng")
        if df.empty:
            raise DuLieuRongError("Bảng dữ liệu truyền vào tong_hop đang rỗng")

        bang = df.copy()
        if "vung_kinh_te" in ds_theo and "vung_kinh_te" not in bang.columns:
            bang = self._bang_tra_vung.gan_vung(bang)

        thieu = [cot for cot in [*ds_theo, *COT_DON_GIA] if cot not in bang.columns]
        if thieu:
            raise ThieuCotError("df", list(dict.fromkeys(thieu)))

        bang = self.tinh_don_gia(bang)
        bang = bang.dropna(subset=ds_theo).copy()
        if bang.empty:
            raise DuLieuRongError("Không có dòng hợp lệ sau khi loại giá trị thiếu ở cột nhóm")

        kq = bang.groupby(ds_theo, as_index=False).agg(
            so_tin=("don_gia_trieu_m2", "count"),
            don_gia_trung_vi=("don_gia_trieu_m2", "median"),
            don_gia_trung_binh=("don_gia_trieu_m2", "mean"),
            don_gia_q25=("don_gia_trieu_m2", lambda s: float(np.percentile(s, 25))),
            don_gia_q75=("don_gia_trieu_m2", lambda s: float(np.percentile(s, 75))),
            dien_tich_trung_vi=("dien_tich_m2", "median"),
        )
        if {"thu_nhap_nghin_dong_thang", "dan_so_nghin_nguoi"}.issubset(bang.columns):
            kq = self._bo_sung_chi_so_nhom(bang, kq, ds_theo)
        return kq.sort_values("don_gia_trung_vi", ascending=False).reset_index(drop=True)

    def tinh_he_so_tuong_quan(self, df: pd.DataFrame) -> dict[str, float]:
        """Tính hệ số tương quan mô tả Pearson và Spearman cấp tỉnh.

        Tham so:
            df: Bảng dữ liệu bất động sản đã ghép thu nhập và dân số.

        Tra ve:
            Từ điển gồm 4 hệ số tương quan giữa đơn giá với thu nhập và mật độ tin với dân số.

        Ngoai le:
            DuLieuRongError: Bảng đầu vào rỗng hoặc không có dữ liệu hợp lệ.
            ThieuCotError: Thiếu cột bắt buộc để tổng hợp cấp tỉnh.
        """
        bang_tinh = self.tong_hop_theo_tinh(df)
        du_tin = bang_tinh[bang_tinh["so_tin"] >= self._so_tin_toi_thieu_tinh]
        mau = du_tin if len(du_tin) >= 3 else bang_tinh
        cot_dan_so = (
            "mat_do_nguoi_km2" if "mat_do_nguoi_km2" in mau.columns else "dan_so_nghin_nguoi"
        )
        return {
            "pearson_don_gia_thu_nhap": _tuong_quan_cap(
                mau["don_gia_trung_vi"], mau["thu_nhap_nghin_dong_thang"], "pearson"
            ),
            "spearman_don_gia_thu_nhap": _tuong_quan_cap(
                mau["don_gia_trung_vi"], mau["thu_nhap_nghin_dong_thang"], "spearman"
            ),
            "pearson_mat_do_tin_dan_so": _tuong_quan_cap(
                mau["mat_do_tin_100k_dan"], mau[cot_dan_so], "pearson"
            ),
            "spearman_mat_do_tin_dan_so": _tuong_quan_cap(
                mau["mat_do_tin_100k_dan"], mau[cot_dan_so], "spearman"
            ),
        }

    def tra_loi_ket_qua(self, df: pd.DataFrame) -> dict[str, object]:
        """Tổng hợp các chỉ số cốt lõi trả lời câu hỏi phân tích của đề tài.

        Tham so:
            df: Bảng dữ liệu bất động sản đã làm sạch.

        Tra ve:
            Từ điển chứa các kết quả định lượng chính (vùng cao/thấp, tỷ số, tương quan).

        Ngoai le:
            DuLieuRongError: Bảng đầu vào rỗng hoặc không có bản ghi hợp lệ.
            ThieuCotError: Thiếu cột định danh tỉnh, giá, diện tích, thu nhập hoặc dân số.
        """
        bang_vung = self.tong_hop_theo_nhom(df, ["vung_kinh_te"])
        bang_tinh = self.tong_hop_theo_tinh(df)
        tuong_quan = self.tinh_he_so_tuong_quan(df)

        vung_gia_cao = bang_vung.sort_values("don_gia_trung_vi", ascending=False).iloc[0]
        vung_gia_thap = bang_vung.sort_values("don_gia_trung_vi", ascending=True).iloc[0]
        gia_cao = float(vung_gia_cao["don_gia_trung_vi"])
        gia_thap = float(vung_gia_thap["don_gia_trung_vi"])
        ty_so_gia = round(gia_cao / gia_thap, 2) if gia_thap > 0 else float("nan")

        vung_chi_tra = bang_vung.dropna(subset=["so_nam_thu_nhap"])
        if vung_chi_tra.empty:
            raise DuLieuRongError("Không tính được số năm thu nhập hợp lệ cho các vùng")
        vung_kho = vung_chi_tra.sort_values("so_nam_thu_nhap", ascending=False).iloc[0]
        vung_de = vung_chi_tra.sort_values("so_nam_thu_nhap", ascending=True).iloc[0]
        nam_cao = float(vung_kho["so_nam_thu_nhap"])
        nam_thap = float(vung_de["so_nam_thu_nhap"])
        ty_so_nam = round(nam_cao / nam_thap, 2) if nam_thap > 0 else float("nan")

        vung_md = bang_vung.dropna(subset=["mat_do_tin_100k_dan"])
        vung_md_cao = vung_md.sort_values("mat_do_tin_100k_dan", ascending=False).iloc[0]
        vung_md_thap = vung_md.sort_values("mat_do_tin_100k_dan", ascending=True).iloc[0]
        md_cao = float(vung_md_cao["mat_do_tin_100k_dan"])
        md_thap = float(vung_md_thap["mat_do_tin_100k_dan"])
        ty_so_md = round(md_cao / md_thap, 2) if md_thap > 0 else float("nan")

        tinh_cao = bang_tinh.sort_values("don_gia_trung_vi", ascending=False).iloc[0]
        ten_tinh_cao = str(tinh_cao["ten_tinh"]) if "ten_tinh" in bang_tinh.columns else str(
            tinh_cao["khoa_tinh"]
        )

        return {
            "vung_don_gia_cao_nhat": str(vung_gia_cao["vung_kinh_te"]),
            "don_gia_trung_vi_cao_nhat_trieu_m2": round(gia_cao, 2),
            "vung_don_gia_thap_nhat": str(vung_gia_thap["vung_kinh_te"]),
            "don_gia_trung_vi_thap_nhat_trieu_m2": round(gia_thap, 2),
            "ty_so_don_gia_cao_tren_thap": ty_so_gia,
            "vung_so_nam_thu_nhap_cao_nhat": str(vung_kho["vung_kinh_te"]),
            "so_nam_thu_nhap_cao_nhat": round(nam_cao, 2),
            "vung_so_nam_thu_nhap_thap_nhat": str(vung_de["vung_kinh_te"]),
            "so_nam_thu_nhap_thap_nhat": round(nam_thap, 2),
            "ty_so_so_nam_thu_nhap_cao_tren_thap": ty_so_nam,
            "vung_mat_do_tin_cao_nhat": str(vung_md_cao["vung_kinh_te"]),
            "mat_do_tin_cao_nhat_100k_dan": round(md_cao, 2),
            "vung_mat_do_tin_thap_nhat": str(vung_md_thap["vung_kinh_te"]),
            "mat_do_tin_thap_nhat_100k_dan": round(md_thap, 2),
            "ty_so_mat_do_tin_cao_tren_thap": ty_so_md,
            "tinh_don_gia_cao_nhat": ten_tinh_cao,
            "don_gia_trung_vi_tinh_cao_nhat_trieu_m2": round(
                float(tinh_cao["don_gia_trung_vi"]), 2
            ),
            **tuong_quan,
        }


def _tao_bo_phan_tich_mac_dinh() -> PhanTichKhaNangChiTra:
    try:
        return PhanTichKhaNangChiTra.tu_cau_hinh()
    except (NguonKhongDocDuocError, CauHinhError):
        return PhanTichKhaNangChiTra()


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tổng hợp số liệu theo các cột được chỉ định.

    Tham so:
        df: Bảng dữ liệu đã làm sạch.
        theo: Danh sách tên cột dùng để nhóm.

    Tra ve:
        Bảng mới, mỗi dòng là một nhóm, kèm các cột thống kê mô tả.

    Ngoai le:
        ThieuCotError: Khi một tên cột trong ``theo`` không có trong df.
    """
    bo_phan_tich = _tao_bo_phan_tich_mac_dinh()
    return bo_phan_tich.tong_hop_theo_nhom(df, theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tính các chỉ số cốt lõi trả lời câu hỏi phân tích khả năng chi trả.

    Tham so:
        df: Bảng dữ liệu đã làm sạch.

    Tra ve:
        Từ điển chứa các chỉ số chênh lệch giữa các vùng và hệ số tương quan.

    Ngoai le:
        DuLieuRongError: Khi bảng dữ liệu đầu vào rỗng.
        ThieuCotError: Khi bảng dữ liệu thiếu cột bắt buộc để tính chỉ số.
    """
    bo_phan_tich = _tao_bo_phan_tich_mac_dinh()
    return bo_phan_tich.tra_loi_ket_qua(df)