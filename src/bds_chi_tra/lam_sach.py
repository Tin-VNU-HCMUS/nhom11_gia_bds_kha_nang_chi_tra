"""Làm sạch và thống kê chất lượng dữ liệu tin rao bất động sản."""

import logging
import unicodedata
from typing import Any

import pandas as pd
from pandas.api.types import is_datetime64_any_dtype, is_integer_dtype

from .cau_hinh import CauHinh
from .lop_co_so import CauHinhError, DuLieuRongError, ThieuCotError
from .nap import TEP_CAU_HINH

nhat_ky = logging.getLogger(__name__)


class ThongKeLamSach:
    """Lưu bốn bộ đếm khuyết tật dữ liệu của khâu làm sạch.

    Tham so:
        gia_tri_thieu: Số ô thiếu được ghi nhận theo cấu hình.
        ban_ghi_trung: Số dòng dư theo khóa mã tin.
        kieu_sai: Số ô được chuyển sang kiểu dữ liệu phù hợp.
        danh_muc_chuan_hoa: Số nhãn danh mục được chuẩn hóa.

    Tra ve:
        Một đối tượng chứa bốn bộ đếm và tổng của chúng.

    Ngoai le:
        Không phát sinh ngoại lệ riêng.
    """

    def __init__(self, gia_tri_thieu: int = 0, ban_ghi_trung: int = 0, kieu_sai: int = 0, danh_muc_chuan_hoa: int = 0,) -> None:
        """Khởi tạo bốn bộ đếm không âm.

        Tham so:
            gia_tri_thieu: Số giá trị thiếu được ghi nhận.
            ban_ghi_trung: Số dòng trùng đã xử lý.
            kieu_sai: Số ô được chuyển kiểu.
            danh_muc_chuan_hoa: Số nhãn đã chuẩn hóa.

        Tra ve:
            Không trả về giá trị; cập nhật trạng thái đối tượng.

        Ngoai le:
            Không phát sinh ngoại lệ riêng.
        """
        self.gia_tri_thieu = int(gia_tri_thieu)
        self.ban_ghi_trung = int(ban_ghi_trung)
        self.kieu_sai = int(kieu_sai)
        self.danh_muc_chuan_hoa = int(danh_muc_chuan_hoa)

    @property
    def tong(self) -> int:
        """Tổng bốn bộ đếm đã ghi nhận.

        Tham so:
            Không có.

        Tra ve:
            Tổng số nguyên của bốn bộ đếm.

        Ngoai le:
            Không phát sinh ngoại lệ riêng.
        """
        return (self.gia_tri_thieu + self.ban_ghi_trung + self.kieu_sai + self.danh_muc_chuan_hoa)

    def __eq__(self, doi_tuong: object) -> bool:
        """So sánh hai bộ thống kê theo cả bốn bộ đếm.

        Tham so:
            doi_tuong: Đối tượng cần so sánh.

        Tra ve:
            True nếu đối tượng cùng kiểu và có bốn bộ đếm bằng nhau.

        Ngoai le:
            Không phát sinh ngoại lệ riêng.
        """
        if not isinstance(doi_tuong, ThongKeLamSach):
            return False
        return (
            self.gia_tri_thieu == doi_tuong.gia_tri_thieu
            and self.ban_ghi_trung == doi_tuong.ban_ghi_trung
            and self.kieu_sai == doi_tuong.kieu_sai
            and self.danh_muc_chuan_hoa == doi_tuong.danh_muc_chuan_hoa
        )

    def __repr__(self) -> str:
        """Biểu diễn đối tượng thống kê để kiểm tra.

        Tham so:
            Không có.

        Tra ve:
            Chuỗi gồm tên lớp và bốn bộ đếm.

        Ngoai le:
            Không phát sinh ngoại lệ riêng.
        """
        return (
            "ThongKeLamSach("
            f"gia_tri_thieu={self.gia_tri_thieu}, "
            f"ban_ghi_trung={self.ban_ghi_trung}, "
            f"kieu_sai={self.kieu_sai}, "
            f"danh_muc_chuan_hoa={self.danh_muc_chuan_hoa})"
        )


class BoLamSach:
    """Thực hiện tuần tự các quy tắc làm sạch trên bản sao DataFrame.

    Tham so:
        cau_hinh: Khối ``lam_sach`` đã đọc từ tệp cấu hình YAML.

    Ngoai le:
        CauHinhError: Thiếu hoặc sai cấu trúc một tham số làm sạch.
        ThieuCotError: DataFrame không có cột bắt buộc.
        DuLieuRongError: Không còn bản ghi có mã tin và thời điểm đăng hợp lệ.
    """

    def __init__(self, cau_hinh: dict[str, Any]) -> None:
        """Khởi tạo bộ làm sạch từ khối cấu hình.

        Tham so:
            cau_hinh: Các quy tắc thiếu, trùng, kiểu, danh mục và ngưỡng.

        Tra ve:
            Không trả về giá trị; lưu cấu hình đã kiểm tra.

        Ngoai le:
            CauHinhError: Cấu hình thiếu khóa hoặc sai kiểu.
        """
        self._cau_hinh = cau_hinh
        self._kiem_tra_cau_hinh()
        self._bang_loai_bds = self._lay_bang_danh_muc()

    def xu_ly(self, df: pd.DataFrame) -> pd.DataFrame:
        """Làm sạch DataFrame mà không thay đổi bảng đầu vào.

        Tham so:
            df: Bảng tin rao sau khi TV1 nạp và ghép các nguồn.

        Tra ve:
            DataFrame đã xử lý, giữ nguyên tên và thứ tự các cột nghiệp vụ.

        Ngoai le:
            ThieuCotError: Bảng thiếu cột bắt buộc.
            DuLieuRongError: Không còn bản ghi có khóa và thời điểm hợp lệ.
        """
        self._kiem_tra_bang(df)
        ket_qua = df.copy(deep=True).reset_index(drop=True)
        if ket_qua.empty:
            return ket_qua

        self._ghi_nhan_gia_tri_thieu(ket_qua)
        ket_qua = self._chuyen_kieu_du_lieu(ket_qua)
        ket_qua = self._loai_bo_khoa_khong_hop_le(ket_qua)
        ket_qua = self._xoa_ban_ghi_trung(ket_qua)
        ket_qua = self._chuan_hoa_danh_muc(ket_qua)
        ket_qua = self._loc_ngoai_lai(ket_qua)

        nhat_ky.info("lam_sach: hoàn tất, đầu vào %d dòng, đầu ra %d dòng", len(df), len(ket_qua), )
        return ket_qua.reset_index(drop=True)

    def thong_ke( self, truoc: pd.DataFrame, sau: pd.DataFrame, ) -> ThongKeLamSach:
        """Tính lại bốn bộ đếm chỉ từ hai DataFrame được cung cấp.

        Tham so:
            truoc: Bảng đã ghép trước khi làm sạch.
            sau: Bảng sau khi áp dụng quy tắc làm sạch.

        Tra ve:
            Đối tượng thống kê gồm đúng bốn bộ đếm.

        Ngoai le:
            ThieuCotError: Một trong hai bảng thiếu cột bắt buộc.
        """
        self._kiem_tra_bang(truoc)
        self._kiem_tra_bang(sau)
        if truoc.empty:
            return ThongKeLamSach()

        so_thieu = self._dem_gia_tri_thieu(truoc)
        so_kieu_sai = self._dem_o_can_chuyen_kieu(truoc)
        bang_chuan_bi = self._chuyen_kieu_du_lieu(truoc.copy(deep=True))
        bang_chuan_bi = self._loai_bo_khoa_khong_hop_le(bang_chuan_bi, ghi_nhat_ky=False, )
        cot_khoa = self._cau_hinh["trung_lap"]["khoa"]
        so_trung_truoc = int(bang_chuan_bi[cot_khoa].duplicated().sum())
        bang_sau_trung = self._xoa_ban_ghi_trung(bang_chuan_bi, ghi_nhat_ky=False,)
        so_trung_sau = int(sau[cot_khoa].duplicated().sum())
        so_trung = max(0, so_trung_truoc - so_trung_sau)
        so_chuan_hoa = self._dem_danh_muc_can_chuan_hoa(bang_sau_trung)

        return ThongKeLamSach(
            gia_tri_thieu=so_thieu,
            ban_ghi_trung=so_trung,
            kieu_sai=so_kieu_sai,
            danh_muc_chuan_hoa=so_chuan_hoa,
        )

    def _kiem_tra_cau_hinh(self) -> None:
        cot_bat_buoc = self._cau_hinh.get("cot_bat_buoc")
        chinh_sach_thieu = self._cau_hinh.get("gia_tri_thieu")
        trung_lap = self._cau_hinh.get("trung_lap")
        kieu_du_lieu = self._cau_hinh.get("kieu_du_lieu")
        danh_muc = self._cau_hinh.get("danh_muc")
        nguong = self._cau_hinh.get("nguong")

        if not isinstance(cot_bat_buoc, list) or not cot_bat_buoc:
            raise CauHinhError("'lam_sach.cot_bat_buoc' phải là danh sách không rỗng")
        if not isinstance(chinh_sach_thieu, dict):
            raise CauHinhError("'lam_sach.gia_tri_thieu' phải là một bảng cấu hình")
        if not isinstance(trung_lap, dict):
            raise CauHinhError("'lam_sach.trung_lap' phải là một bảng cấu hình")
        if not isinstance(kieu_du_lieu, dict) or not kieu_du_lieu:
            raise CauHinhError(
                "'lam_sach.kieu_du_lieu' phải là bảng cấu hình không rỗng"
            )
        if not isinstance(danh_muc, dict):
            raise CauHinhError("'lam_sach.danh_muc' phải là một bảng cấu hình")
        if not isinstance(nguong, dict):
            raise CauHinhError("'lam_sach.nguong' phải là một bảng cấu hình")

        for cot, cach_xu_ly in chinh_sach_thieu.items():
            if cach_xu_ly != "giu_nguyen":
                raise CauHinhError(
                    f"Chính sách thiếu của cột '{cot}' chưa được hỗ trợ: "
                    f"{cach_xu_ly}"
                )

        if trung_lap.get("khoa") != "ma_tin":
            raise CauHinhError("'lam_sach.trung_lap.khoa' phải là 'ma_tin'")
        if trung_lap.get("cot_thoi_gian") != "thoi_diem_dang":
            raise CauHinhError("'lam_sach.trung_lap.cot_thoi_gian' phải là 'thoi_diem_dang'")
        for cot, kieu in kieu_du_lieu.items():
            if cot not in cot_bat_buoc:
                raise CauHinhError(f"Cột chuyển kiểu '{cot}' chưa có trong cot_bat_buoc")
            if kieu not in ("datetime_mili_giay_utc", "Int64", "numeric"):
                raise CauHinhError(f"Kiểu chuyển đổi '{kieu}' của cột '{cot}' chưa được hỗ trợ")

        if not isinstance(danh_muc.get("loai_bds"), dict):
            raise CauHinhError("'lam_sach.danh_muc.loai_bds' phải là một bảng ánh xạ")
        if not isinstance(nguong.get("dien_tich_m2"), dict):
            raise CauHinhError("Thiếu cấu hình ngưỡng 'dien_tich_m2'")
        if not isinstance(nguong["dien_tich_m2"].get("toi_da_theo_loai_bds"), dict):
            raise CauHinhError("Thiếu bảng ngưỡng diện tích theo loại bất động sản")
        if not isinstance(nguong.get("don_gia_trieu_m2"), dict):
            raise CauHinhError("Thiếu cấu hình ngưỡng 'don_gia_trieu_m2'")
        if not isinstance(nguong.get("gia_dong"), dict):
            raise CauHinhError("Thiếu cấu hình ngưỡng 'gia_dong'")

    def _kiem_tra_bang(self, df: pd.DataFrame) -> None:
        if not isinstance(df, pd.DataFrame):
            raise TypeError("Đầu vào phải là pandas.DataFrame")

        cot_bat_buoc = self._cau_hinh["cot_bat_buoc"]
        cot_thieu = [cot for cot in cot_bat_buoc if cot not in df.columns]
        if cot_thieu:
            raise ThieuCotError("DataFrame làm sạch", cot_thieu)

    def _ghi_nhan_gia_tri_thieu(self, df: pd.DataFrame) -> None:
        for cot in self._cau_hinh["gia_tri_thieu"]:
            if cot not in df.columns:
                continue
            so_thieu = int(df[cot].isna().sum())
            if so_thieu:
                nhat_ky.info("lam_sach: giữ nguyên %d giá trị thiếu tại cột %s", so_thieu, cot,)

    def _dem_gia_tri_thieu(self, df: pd.DataFrame) -> int:
        tong = 0
        for cot in self._cau_hinh["gia_tri_thieu"]:
            if cot in df.columns:
                tong += int(df[cot].isna().sum())
        return tong

    def _dem_o_can_chuyen_kieu(self, df: pd.DataFrame) -> int:
        tong = 0
        for cot, kieu in self._cau_hinh["kieu_du_lieu"].items():
            if kieu == "datetime_mili_giay_utc":
                if not is_datetime64_any_dtype(df[cot].dtype):
                    tong += int(df[cot].notna().sum())
            elif kieu == "Int64":
                if not is_integer_dtype(df[cot].dtype):
                    tong += int(df[cot].notna().sum())
            elif kieu == "numeric":
                if not pd.api.types.is_numeric_dtype(df[cot].dtype):
                    tong += int(df[cot].notna().sum())
        return tong

    def _chuyen_kieu_du_lieu(self, df: pd.DataFrame) -> pd.DataFrame:
        ket_qua = df.copy()
        for cot, kieu in self._cau_hinh["kieu_du_lieu"].items():
            gia_tri = ket_qua[cot]
            if kieu == "datetime_mili_giay_utc":
                if is_datetime64_any_dtype(gia_tri.dtype):
                    thoi_gian = pd.to_datetime(gia_tri, utc=True, errors="coerce")
                else:
                    gia_tri_so = pd.to_numeric(gia_tri, errors="coerce")
                    so_gia_tri_goc = int(gia_tri.notna().sum())
                    so_gia_tri_so = int(gia_tri_so.notna().sum())
                    if so_gia_tri_goc == so_gia_tri_so:
                        thoi_gian = pd.to_datetime(gia_tri_so, unit="ms", utc=True, errors="coerce", )
                    else:
                        thoi_gian = pd.to_datetime(gia_tri, utc=True, errors="coerce", )
                ket_qua[cot] = thoi_gian
            elif kieu == "Int64":
                so_nguyen = pd.to_numeric(gia_tri, errors="coerce")
                khong_nguyen = so_nguyen.notna() & (so_nguyen % 1 != 0)
                so_luong_khong_nguyen = int(khong_nguyen.sum())
                if so_luong_khong_nguyen:
                    nhat_ky.warning("lam_sach: chuyển %d giá trị %s không nguyên thành thiếu", so_luong_khong_nguyen, cot,)
                    so_nguyen = so_nguyen.mask(khong_nguyen)
                ket_qua[cot] = so_nguyen.astype("Int64")
            elif kieu == "numeric":
                ket_qua[cot] = pd.to_numeric(gia_tri, errors="coerce")
        return ket_qua

    def _loai_bo_khoa_khong_hop_le(self, df: pd.DataFrame, ghi_nhat_ky: bool = True,) -> pd.DataFrame:
        cot_khoa = self._cau_hinh["trung_lap"]["khoa"]
        cot_thoi_gian = self._cau_hinh["trung_lap"]["cot_thoi_gian"]
        hop_le = df[cot_khoa].notna() & df[cot_thoi_gian].notna()
        so_loai = int((~hop_le).sum())
        if so_loai and ghi_nhat_ky:
            nhat_ky.warning("lam_sach: loại %d dòng thiếu %s hoặc %s", so_loai, cot_khoa, cot_thoi_gian, )
        ket_qua = df.loc[hop_le].copy()
        if ket_qua.empty:
            raise DuLieuRongError("Không còn bản ghi có ma_tin và thoi_diem_dang hợp lệ sau khi làm sạch")
        return ket_qua

    def _xoa_ban_ghi_trung(self, df: pd.DataFrame, ghi_nhat_ky: bool = True,) -> pd.DataFrame:
        ket_qua = df.copy().reset_index(drop=True)
        cot_thu_tu = "__vi_tri_goc_tv2__"
        cot_khoa = self._cau_hinh["trung_lap"]["khoa"]
        cot_thoi_gian = self._cau_hinh["trung_lap"]["cot_thoi_gian"]
        ket_qua[cot_thu_tu] = range(len(ket_qua))
        ket_qua = ket_qua.sort_values(cot_thoi_gian, kind="stable")
        so_dong_truoc = len(ket_qua)
        ket_qua = ket_qua.drop_duplicates(subset=cot_khoa, keep="last")
        so_dong_loai = so_dong_truoc - len(ket_qua)
        ket_qua = ket_qua.sort_values(cot_thu_tu, kind="stable")
        ket_qua = ket_qua.drop(columns=cot_thu_tu).reset_index(drop=True)

        if so_dong_loai and ghi_nhat_ky:
            nhat_ky.info(
                "lam_sach: loại %d dòng trùng %s, giữ thời điểm mới nhất; "
                "nếu thời điểm bằng nhau giữ dòng xuất hiện sau",
                so_dong_loai,
                cot_khoa,
            )
        return ket_qua

    @staticmethod
    def _khoa_danh_muc(gia_tri: object) -> str:
        """Tạo khóa so sánh nhãn, không làm thay đổi giá trị hiển thị."""
        chuoi = str(gia_tri).strip().lower().replace("đ", "d")
        tach = unicodedata.normalize("NFD", chuoi)
        khong_dau = "".join(ky_tu for ky_tu in tach if not unicodedata.combining(ky_tu))
        return "".join(ky_tu for ky_tu in khong_dau if ky_tu.isalnum())

    def _lay_bang_danh_muc(self) -> dict[str, str]:
        bang_goc = self._cau_hinh["danh_muc"]["loai_bds"]
        return {
            self._khoa_danh_muc(nhan): ten_chuan
            for nhan, ten_chuan in bang_goc.items()
        }

    def _chuan_hoa_mot_nhan(self, gia_tri: object) -> object:
        if pd.isna(gia_tri):
            return gia_tri
        khoa = self._khoa_danh_muc(gia_tri)
        return self._bang_loai_bds.get(khoa, gia_tri)

    def _dem_danh_muc_can_chuan_hoa(self, df: pd.DataFrame) -> int:
        nhan_cu = df["loai_bds"]
        nhan_moi = nhan_cu.map(self._chuan_hoa_mot_nhan)
        return int((nhan_cu.notna() & nhan_moi.ne(nhan_cu)).sum())

    def _chuan_hoa_danh_muc(self, df: pd.DataFrame) -> pd.DataFrame:
        ket_qua = df.copy()
        nhan_cu = ket_qua["loai_bds"]
        nhan_moi = nhan_cu.map(self._chuan_hoa_mot_nhan)
        so_chuan_hoa = int((nhan_cu.notna() & nhan_moi.ne(nhan_cu)).sum())
        ket_qua["loai_bds"] = nhan_moi
        if so_chuan_hoa:
            nhat_ky.info("lam_sach: chuẩn hóa %d nhãn tại cột loai_bds", so_chuan_hoa, )
        return ket_qua

    def _loc_ngoai_lai(self, df: pd.DataFrame) -> pd.DataFrame:
        ket_qua = df.copy()
        nguong = self._cau_hinh["nguong"]

        nguong_dien_tich = nguong["dien_tich_m2"]
        dien_tich_toi_thieu = float(nguong_dien_tich["toi_thieu_lon_hon"])
        dien_tich = ket_qua["dien_tich_m2"]
        dien_tich_khong_hop_le = dien_tich.notna() & dien_tich.le(dien_tich_toi_thieu)
        so_loai = int(dien_tich_khong_hop_le.sum())
        ket_qua = ket_qua.loc[~dien_tich_khong_hop_le].copy()
        if so_loai:
            nhat_ky.info("lam_sach: loại %d dòng có dien_tich_m2 <= %s", so_loai, dien_tich_toi_thieu,)

        gioi_han_theo_loai = nguong_dien_tich["toi_da_theo_loai_bds"]
        mask_dien_tich_lon = pd.Series(False, index=ket_qua.index)
        for loai, gioi_han in gioi_han_theo_loai.items():
            mask_dien_tich_lon |= (ket_qua["loai_bds"].eq(loai) & ket_qua["dien_tich_m2"].gt(float(gioi_han)))
        so_loai = int(mask_dien_tich_lon.sum())
        ket_qua = ket_qua.loc[~mask_dien_tich_lon].copy()
        if so_loai:
            nhat_ky.info("lam_sach: loại %d dòng vượt phân vị diện tích theo loai_bds", so_loai,)

        gia = ket_qua["gia_dong"]
        gia_khong_hop_le = gia.notna() & gia.le(float(nguong["gia_dong"]["toi_thieu_lon_hon"]))
        so_loai = int(gia_khong_hop_le.sum())
        ket_qua = ket_qua.loc[~gia_khong_hop_le].copy()
        if so_loai:
            nhat_ky.info("lam_sach: loại %d dòng có gia_dong không dương", so_loai,)

        nguong_don_gia = nguong["don_gia_trieu_m2"]
        don_gia = ket_qua["gia_dong"] / ket_qua["dien_tich_m2"] / 1_000_000
        co_don_gia = ket_qua["gia_dong"].notna() & ket_qua["dien_tich_m2"].notna()
        ngoai_nguong = co_don_gia & (don_gia.lt(float(nguong_don_gia["toi_thieu"])) | don_gia.gt(float(nguong_don_gia["toi_da"])))
        so_loai = int(ngoai_nguong.sum())
        ket_qua = ket_qua.loc[~ngoai_nguong].copy()
        if so_loai:
            nhat_ky.info(
                "lam_sach: loại %d dòng có đơn giá ngoài khoảng "
                "[%s, %s] triệu đồng/m2",
                so_loai,
                nguong_don_gia["toi_thieu"],
                nguong_don_gia["toi_da"],
            )
        return ket_qua


def _doc_cau_hinh_lam_sach() -> dict[str, Any]:
    """Đọc riêng khối cấu hình được TV2 sở hữu."""
    cau_hinh = CauHinh.tu_tep(TEP_CAU_HINH)
    khoi = cau_hinh.noi_dung.get("lam_sach")
    if not isinstance(khoi, dict):
        raise CauHinhError("Tệp cau_hinh.yaml chưa có khối 'lam_sach'")
    return khoi


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Làm sạch bảng tin rao theo cấu hình của dự án.

    Tham so:
        df: DataFrame đã được nạp và ghép bởi khâu TV1.

    Tra ve:
        DataFrame đã làm sạch, không ghi file và không sửa bảng đầu vào.

    Ngoai le:
        CauHinhError: Thiếu hoặc sai cấu hình làm sạch.
        ThieuCotError: DataFrame thiếu cột bắt buộc.
        DuLieuRongError: Không còn bản ghi hợp lệ sau khi xử lý khóa.
    """
    return BoLamSach(_doc_cau_hinh_lam_sach()).xu_ly(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame,) -> dict[str, int]:
    """Tính bốn thống kê làm sạch chỉ từ bảng trước và sau xử lý.

    Tham so:
        truoc: DataFrame trước khi làm sạch.
        sau: DataFrame sau khi làm sạch.

    Tra ve:
        Dictionary có đúng bốn khóa: gia_tri_thieu, ban_ghi_trung, kieu_sai,
        danh_muc_chuan_hoa.

    Ngoai le:
        CauHinhError: Thiếu hoặc sai cấu hình làm sạch.
        ThieuCotError: Một trong hai DataFrame thiếu cột bắt buộc.
        DuLieuRongError: Bảng trước không còn bản ghi có khóa hợp lệ.
    """
    thong_ke = BoLamSach(_doc_cau_hinh_lam_sach()).thong_ke(truoc, sau)
    return {
        "gia_tri_thieu": thong_ke.gia_tri_thieu,
        "ban_ghi_trung": thong_ke.ban_ghi_trung,
        "kieu_sai": thong_ke.kieu_sai,
        "danh_muc_chuan_hoa": thong_ke.danh_muc_chuan_hoa,
    }
