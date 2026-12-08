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
