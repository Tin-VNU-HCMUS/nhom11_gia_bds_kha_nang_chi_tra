"""Nạp và ghép các nguồn dữ liệu."""

import json
from pathlib import Path

import pandas as pd

from .lop_co_so import DuLieuRongError, NguonDuLieu, ThieuCotError


class NguonJsonTinRao(NguonDuLieu):
    """Nguồn tin rao bất động sản dạng JSON (danh sách bản ghi).

    Args:
        duong_dan: Đường dẫn tệp JSON.
        doi_ten_cot: Bảng tên cột gốc sang tên theo hợp đồng cột.
    """

    def __init__(self, duong_dan: str | Path, doi_ten_cot: dict[str, str]) -> None:
        super().__init__(duong_dan)
        self._doi_ten_cot = dict(doi_ten_cot)

    def doc(self) -> pd.DataFrame:
        """Đọc tin rao, giữ và đổi tên các cột đã cấu hình.

        Raises:
            DuLieuRongError: Tệp không có bản ghi.
            ThieuCotError: Thiếu cột bắt buộc.
        """
        self.kiem_tra_ton_tai()
        with self.duong_dan.open(encoding="utf-8") as tep:
            ban_ghi = json.load(tep)
        if not ban_ghi:
            raise DuLieuRongError(f"Tệp {self.duong_dan} không có bản ghi nào")
        bang = pd.DataFrame(ban_ghi)
        thieu = [cot for cot in self._doi_ten_cot if cot not in bang.columns]
        if thieu:
            raise ThieuCotError(self.duong_dan.name, thieu)
        return bang[list(self._doi_ten_cot)].rename(columns=self._doi_ten_cot)


class NguonThuNhapExcel(NguonDuLieu):
    """Thu nhập bình quân đầu người một tháng (nghìn đồng).

    Args:
        duong_dan: Đường dẫn tệp Excel.
        ten_cot: Tên gán cho các cột theo đúng thứ tự trong tệp.
        so_dong_tieu_de: Số dòng tiêu đề cần bỏ qua.
    """

    def __init__(
        self, duong_dan: str | Path, ten_cot: list[str], so_dong_tieu_de: int
    ) -> None:
        super().__init__(duong_dan)
        self._ten_cot = list(ten_cot)
        self._so_dong_tieu_de = so_dong_tieu_de

    def doc(self) -> pd.DataFrame:
        """Đọc bảng, bỏ các dòng tiêu đề và gán lại tên cột."""
        self.kiem_tra_ton_tai()
        bang = pd.read_excel(self.duong_dan, header=None)
        bang = bang.iloc[self._so_dong_tieu_de:].dropna(how="all")
        if bang.empty:
            raise DuLieuRongError(f"Tệp {self.duong_dan} không có dòng dữ liệu")
        if bang.shape[1] < len(self._ten_cot):
            raise ThieuCotError(self.duong_dan.name, self._ten_cot[bang.shape[1]:])
        bang = bang.iloc[:, : len(self._ten_cot)]
        bang.columns = self._ten_cot
        # Dòng chú thích cuối bảng không có số liệu nên bị loại.
        bang = bang.dropna(subset=self._ten_cot[1:], how="all").reset_index(drop=True)
        for cot in self._ten_cot[1:]:
            bang[cot] = pd.to_numeric(bang[cot], errors="coerce")
        return bang


class NguonDanSoExcel(NguonThuNhapExcel):
    """Diện tích (km2), dân số trung bình (nghìn người) và mật độ dân số.

    Bố cục tiêu đề giống bảng thu nhập nên dùng lại cách đọc của lớp cha, sau đó
    kiểm tra thêm các cột bắt buộc cho phân tích.
    """

    COT_BAT_BUOC = ("ten_tinh", "dan_so_nghin_nguoi", "mat_do_nguoi_km2")

    def doc(self) -> pd.DataFrame:
        """Đọc bảng dân số và kiểm tra cột bắt buộc."""
        bang = super().doc()
        thieu = [cot for cot in self.COT_BAT_BUOC if cot not in bang.columns]
        if thieu:
            raise ThieuCotError(self.duong_dan.name, thieu)
        return bang
