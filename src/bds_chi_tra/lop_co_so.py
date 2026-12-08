"""Ngoại lệ và lớp cơ sở dùng chung của dự án."""

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


class LoiDuAn(Exception):
    """Lớp gốc cho mọi ngoại lệ tự định nghĩa của dự án."""


class ThieuCotError(LoiDuAn):
    """Bảng đầu vào thiếu cột bắt buộc."""

    def __init__(self, ten_tep: str, cot_thieu: list[str]) -> None:
        self.ten_tep = ten_tep
        self.cot_thieu = list(cot_thieu)
        super().__init__(f"Tệp '{ten_tep}' thiếu cột: {', '.join(self.cot_thieu)}")


class DuLieuRongError(LoiDuAn):
    """Nguồn dữ liệu không có bản ghi nào."""


class NguonKhongDocDuocError(LoiDuAn):
    """Tệp nguồn không tồn tại hoặc sai định dạng."""


class KhoaGhepError(LoiDuAn):
    """Khóa ghép ở bảng bên phải bị trùng."""


class CauHinhError(LoiDuAn):
    """Tệp cấu hình không đọc được, thiếu khóa hoặc có giá trị sai."""


class NguonDuLieu(ABC):
    """Giao diện chung của mọi nguồn dữ liệu.

    Tham so:
        duong_dan: Đường dẫn tới tệp nguồn.
    """

    def __init__(self, duong_dan: str | Path) -> None:
        self._duong_dan = Path(duong_dan)

    @property
    def duong_dan(self) -> Path:
        """Đường dẫn tệp nguồn (chỉ đọc)."""
        return self._duong_dan

    def __repr__(self) -> str:
        return f"{type(self).__name__}('{self.duong_dan.as_posix()}')"

    def kiem_tra_ton_tai(self) -> None:
        """Báo lỗi nếu tệp nguồn không tồn tại.

        Ngoai le:
            NguonKhongDocDuocError: Không tìm thấy tệp.
        """
        if not self.duong_dan.is_file():
            raise NguonKhongDocDuocError(f"Không tìm thấy tệp dữ liệu: {self.duong_dan}")

    @abstractmethod
    def doc(self) -> pd.DataFrame:
        """Đọc nguồn và trả về bảng đã đổi tên cột theo hợp đồng cột."""
