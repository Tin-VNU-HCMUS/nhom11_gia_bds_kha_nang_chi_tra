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
    """Thực hiện các bước làm sạch trên bản sao của DataFrame.

    Tham so:
        cau_hinh: Khối cấu hình làm sạch của dự án.

    Tra ve:
        Một bộ làm sạch đã nhận cấu hình.

    Ngoai le:
        Không phát sinh ngoại lệ khi chỉ khởi tạo.
    """

    def __init__(self, cau_hinh: dict[str, Any]) -> None:
        self._cau_hinh = cau_hinh


    def xu_ly_gia_tri_thieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Giữ thiếu theo chính sách riêng của từng cột.

        Tham so:
            df: Bảng dữ liệu đầu vào.

        Tra ve:
            Bản sao DataFrame, không thay đổi giá trị thiếu.

        Ngoai le:
            Không phát sinh ngoại lệ riêng.
        """
        ket_qua = df.copy(deep=True)
        for cot, chinh_sach in self._cau_hinh["gia_tri_thieu"].items():
            if chinh_sach != "giu_nguyen":
                raise CauHinhError(f"Chính sách thiếu chưa được hỗ trợ: {cot}")
            so_thieu = int(ket_qua[cot].isna().sum())
            if so_thieu:
                nhat_ky.info("lam_sach: giữ nguyên %d giá trị thiếu tại cột %s", so_thieu, cot, )
        return ket_qua

    def xoa_ban_ghi_trung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Giữ bản mới nhất cho mỗi mã tin.

        Tham so:
            df: Bảng đã chuyển thời điểm đăng sang datetime.

        Tra ve:
            Bảng mỗi mã tin có tối đa một dòng.

        Ngoai le:
            Không phát sinh ngoại lệ riêng.
        """
        cot_khoa = self._cau_hinh["trung_lap"]["khoa"]
        cot_thoi_gian = self._cau_hinh["trung_lap"]["cot_thoi_gian"]
        ket_qua = df.copy(deep=True).reset_index(drop=True)
        cot_thu_tu = "__vi_tri_goc_tv2__"
        ket_qua[cot_thu_tu] = range(len(ket_qua))
        ket_qua = ket_qua.sort_values(cot_thoi_gian, kind="stable")
        ket_qua = ket_qua.drop_duplicates(subset=cot_khoa, keep="last")
        ket_qua = ket_qua.sort_values(cot_thu_tu, kind="stable")
        return ket_qua.drop(columns=cot_thu_tu).reset_index(drop=True)

    def chuyen_kieu_du_lieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chuyển các cột theo kiểu được khai báo trong cấu hình.

        Tham so:
            df: Bảng dữ liệu cần chuyển kiểu.

        Tra ve:
            Bản sao DataFrame với kiểu dữ liệu phù hợp.

        Ngoai le:
            Không phát sinh ngoại lệ riêng.
        """
        ket_qua = df.copy(deep=True)
        for cot, kieu in self._cau_hinh["kieu_du_lieu"].items():
            if kieu == "datetime_mili_giay_utc":
                gia_tri = pd.to_numeric(ket_qua[cot], errors="coerce")
                ket_qua[cot] = pd.to_datetime(gia_tri, unit="ms", utc=True, errors="coerce")
            elif kieu == "Int64":
                gia_tri = pd.to_numeric(ket_qua[cot], errors="coerce")
                khong_nguyen = gia_tri.notna() & (gia_tri % 1 != 0)
                ket_qua[cot] = gia_tri.mask(khong_nguyen).astype("Int64")
            elif kieu == "numeric":
                ket_qua[cot] = pd.to_numeric(ket_qua[cot], errors="coerce")
        return ket_qua

    @staticmethod
    def khoa_danh_muc(gia_tri: object) -> str:
        """Tạo khóa so sánh nhãn, không làm thay đổi nhãn hiển thị."""
        chuoi = str(gia_tri).strip().lower().replace("đ", "d")
        tach = unicodedata.normalize("NFD", chuoi)
        khong_dau = "".join(ky_tu for ky_tu in tach if not unicodedata.combining(ky_tu))
        return "".join(ky_tu for ky_tu in khong_dau if ky_tu.isalnum())

    def chuan_hoa_danh_muc(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chuẩn hóa nhãn loại bất động sản theo cấu hình.

        Tham so:
            df: Bảng cần chuẩn hóa danh mục.

        Tra ve:
            Bản sao DataFrame với nhãn đã ánh xạ.

        Ngoai le:
            Không phát sinh ngoại lệ riêng.
        """
        ket_qua = df.copy(deep=True)
        bang_anh_xa = self._cau_hinh["danh_muc"]["loai_bds"]
        anh_xa = {
            self.khoa_danh_muc(nhan): ten_chuan
            for nhan, ten_chuan in bang_anh_xa.items()
        }
        def chuan_hoa(gia_tri: object) -> object:
            if pd.isna(gia_tri):
                return gia_tri
            return anh_xa.get(self.khoa_danh_muc(gia_tri), gia_tri)
        ket_qua["loai_bds"] = ket_qua["loai_bds"].map(chuan_hoa)
        return ket_qua

    def loc_ngoai_lai(self, df: pd.DataFrame) -> pd.DataFrame:
        """Loại diện tích và đơn giá ngoài ngưỡng, ghi log theo từng lý do.

        Tham so:
            df: Bảng sau khi xử lý khóa, kiểu và danh mục.

        Tra ve:
            Bảng đã lọc các điều kiện ngoại lai.

        Ngoai le:
            Không phát sinh ngoại lệ riêng.
        """
        ket_qua = df.copy(deep=True)
        nguong = self._cau_hinh["nguong"]
        dien_tich = ket_qua["dien_tich_m2"]
        min_area = float(nguong["dien_tich_m2"]["toi_thieu_lon_hon"])
        mask = dien_tich.notna() & dien_tich.le(min_area)
        nhat_ky.info("lam_sach: loại %d dòng diện tích không dương", int(mask.sum()))
        ket_qua = ket_qua.loc[~mask].copy()

        mask_lon = pd.Series(False, index=ket_qua.index)
        for loai, gioi_han in nguong["dien_tich_m2"]["toi_da_theo_loai_bds"].items():
            mask_lon |= (ket_qua["loai_bds"].eq(loai) & ket_qua["dien_tich_m2"].gt(float(gioi_han)))
        nhat_ky.info("lam_sach: loại %d dòng vượt ngưỡng diện tích", int(mask_lon.sum()))
        ket_qua = ket_qua.loc[~mask_lon].copy()

        gia = ket_qua["gia_dong"]
        mask_gia = gia.notna() & gia.le(float(nguong["gia_dong"]["toi_thieu_lon_hon"]))
        nhat_ky.info("lam_sach: loại %d dòng giá không dương", int(mask_gia.sum()))
        ket_qua = ket_qua.loc[~mask_gia].copy()

        don_gia = ket_qua["gia_dong"] / ket_qua["dien_tich_m2"] / 1_000_000
        co_du_lieu = ket_qua["gia_dong"].notna() & ket_qua["dien_tich_m2"].notna()
        nguong_gia = nguong["don_gia_trieu_m2"]
        mask_gia_ngoai = co_du_lieu & (don_gia.lt(float(nguong_gia["toi_thieu"])) | don_gia.gt(float(nguong_gia["toi_da"])))
        nhat_ky.info("lam_sach: loại %d dòng đơn giá ngoài ngưỡng", int(mask_gia_ngoai.sum()))
        return ket_qua.loc[~mask_gia_ngoai].copy().reset_index(drop=True)
