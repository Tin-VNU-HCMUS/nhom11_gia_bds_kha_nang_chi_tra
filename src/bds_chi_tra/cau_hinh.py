"""Đọc và kiểm tra tệp cấu hình ``cau_hinh.yaml``."""

from pathlib import Path
from typing import Any

import yaml

from .lop_co_so import CauHinhError

KHOA_NGUON = ("tin_rao", "thu_nhap", "dan_so")


class CauHinh:
    """Cấu hình dự án đã được kiểm tra.

    Tham so:
        noi_dung: Nội dung cấu hình dạng từ điển.
        thu_muc_goc: Thư mục dùng để giải các đường dẫn tương đối.

    Ngoai le:
        CauHinhError: Thiếu khóa bắt buộc hoặc giá trị sai kiểu.
    """

    def __init__(self, noi_dung: dict[str, Any], thu_muc_goc: str | Path = ".") -> None:
        self._noi_dung = noi_dung
        self._thu_muc_goc = Path(thu_muc_goc)
        self._kiem_tra()

    @classmethod
    def tu_tep(cls, duong_dan: str | Path) -> "CauHinh":
        """Tạo cấu hình từ một tệp YAML.

        Tham so:
            duong_dan: Đường dẫn tệp YAML.

        Tra ve:
            Đối tượng cấu hình đã kiểm tra.

        Ngoai le:
            CauHinhError: Không có tệp, sai cú pháp hoặc sai giá trị.
        """
        duong_dan = Path(duong_dan)
        if not duong_dan.is_file():
            raise CauHinhError(f"Không tìm thấy tệp cấu hình: {duong_dan}")
        try:
            noi_dung = yaml.safe_load(duong_dan.read_text(encoding="utf-8"))
        except yaml.YAMLError as loi:
            raise CauHinhError(f"Tệp {duong_dan} sai cú pháp YAML: {loi}") from loi
        return cls(noi_dung, duong_dan.parent)

    @property
    def nap(self) -> dict[str, Any]:
        """Khối cấu hình của khâu nạp."""
        return self._noi_dung["nap"]

    def duong_dan(self, tuong_doi: str) -> Path:
        """Giải một đường dẫn tương đối tính từ thư mục chứa tệp cấu hình.

        Tham so:
            tuong_doi: Đường dẫn ghi trong cấu hình.

        Tra ve:
            Đường dẫn dùng được từ thư mục làm việc hiện tại.
        """
        return self._thu_muc_goc / tuong_doi

    @property
    def noi_dung(self) -> dict[str, Any]:
        """Toàn bộ nội dung cấu hình (bản sao nông)."""
        return dict(self._noi_dung)

    def _kiem_tra(self) -> None:
        if not isinstance(self._noi_dung, dict) or not isinstance(
            self._noi_dung.get("nap"), dict
        ):
            raise CauHinhError("Cấu hình thiếu khối 'nap'")
        if not self.nap.get("thu_muc_raw"):
            raise CauHinhError("Thiếu 'nap.thu_muc_raw'")
        for ten in KHOA_NGUON:
            khoi = self.nap.get(ten)
            if not isinstance(khoi, dict) or not khoi.get("ten_tep"):
                raise CauHinhError(f"Thiếu 'nap.{ten}.ten_tep'")
        if not isinstance(self.nap["tin_rao"].get("doi_ten_cot"), dict):
            raise CauHinhError("'nap.tin_rao.doi_ten_cot' phải là bảng tên cũ: tên mới")
        for ten in ("thu_nhap", "dan_so"):
            so_dong = self.nap[ten].get("so_dong_tieu_de")
            if not isinstance(so_dong, int) or so_dong < 0:
                raise CauHinhError(f"'nap.{ten}.so_dong_tieu_de' phải là số nguyên không âm")
            if not isinstance(self.nap[ten].get("ten_cot"), list):
                raise CauHinhError(f"'nap.{ten}.ten_cot' phải là danh sách")
