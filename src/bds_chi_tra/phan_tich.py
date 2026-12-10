"""Phân tích chênh lệch đơn giá bất động sản và khả năng chi trả theo thu nhập."""

import logging
from pathlib import Path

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
COT_BANG_VUNG = ("ten_tinh", "vung_kinh_te")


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