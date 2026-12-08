"""Nạp và ghép các nguồn dữ liệu."""

import json
import logging
import re
import unicodedata
from pathlib import Path

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import DuLieuRongError, LoiDuAn, NguonDuLieu, ThieuCotError

nhat_ky = logging.getLogger(__name__)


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


class BoGhepNguon:
    """Ghép các bảng cấp tỉnh vào bảng tin rao theo ``khoa_tinh``.

    Args:
        nguon_chinh: Nguồn tin rao (bảng bên trái).
        nguon_phu: Danh sách nguồn cấp tỉnh, mỗi tỉnh một dòng.
        bi_danh: Bảng bí danh khóa tỉnh.
    """

    def __init__(
        self,
        nguon_chinh: NguonDuLieu,
        nguon_phu: list[NguonDuLieu],
        bi_danh: dict[str, str] | None = None,
    ) -> None:
        self._nguon_chinh = nguon_chinh
        self._nguon_phu = list(nguon_phu)
        self._bi_danh = dict(bi_danh or {})
        self._khoa_khong_khop: dict[str, list[str]] = {}

    def __len__(self) -> int:
        return 1 + len(self._nguon_phu)

    @property
    def khoa_khong_khop(self) -> dict[str, list[str]]:
        """Tên tỉnh trong tin rao không tìm thấy ở từng nguồn phụ."""
        return dict(self._khoa_khong_khop)

    @staticmethod
    def tao_khoa_tinh(ten: object, bi_danh: dict[str, str] | None = None) -> str | None:
        """Chuẩn hóa tên tỉnh thành khóa ghép.

        Ví dụ ``"Khánh  Hoà"`` và ``"Khánh Hòa"`` cùng cho ``"khanhhoa"``.
        """
        if pd.isna(ten):
            return None
        tach = unicodedata.normalize("NFD", str(ten).lower().replace("đ", "d"))
        khong_dau = "".join(c for c in tach if not unicodedata.combining(c))
        khoa = re.sub(r"[^a-z0-9]", "", khong_dau)
        return (bi_danh or {}).get(khoa, khoa)

    def _them_khoa(self, bang: pd.DataFrame) -> pd.DataFrame:
        khoa = bang["ten_tinh"].map(lambda t: self.tao_khoa_tinh(t, self._bi_danh))
        return bang.assign(khoa_tinh=khoa)

    def ghep(self) -> pd.DataFrame:
        """Ghép trái lần lượt từng nguồn phụ, giữ nguyên số dòng tin rao.

        Raises:
            LoiDuAn: Khóa của nguồn phụ bị trùng.
        """
        ket_qua = self._them_khoa(self._nguon_chinh.doc())
        so_dong_truoc = len(ket_qua)
        self._khoa_khong_khop = {}
        for nguon in self._nguon_phu:
            phu = self._them_khoa(nguon.doc())
            trung = phu.loc[phu["khoa_tinh"].duplicated(), "ten_tinh"].tolist()
            if trung:
                raise LoiDuAn(f"Khóa tỉnh bị trùng trong {nguon.duong_dan.name}: {trung}")
            khong_khop = ~ket_qua["khoa_tinh"].isin(phu["khoa_tinh"])
            ten_lech = sorted(ket_qua.loc[khong_khop, "ten_tinh"].dropna().unique())
            self._khoa_khong_khop[nguon.duong_dan.name] = ten_lech
            if ten_lech:
                nhat_ky.warning(
                    "%s: %d dòng không khớp, tỉnh %s",
                    nguon.duong_dan.name, int(khong_khop.sum()), ten_lech,
                )
            ket_qua = ket_qua.merge(
                phu.drop(columns="ten_tinh"),
                on="khoa_tinh", how="left", validate="many_to_one",
            )
            nhat_ky.info(
                "Ghép %s: %d dòng trước, %d dòng sau",
                nguon.duong_dan.name, so_dong_truoc, len(ket_qua),
            )
        return ket_qua


def nap_du_lieu(duong_dan_cau_hinh: str | Path = "cau_hinh.yaml") -> pd.DataFrame:
    """Đọc ba nguồn theo cấu hình và trả về một bảng đã ghép.

    Args:
        duong_dan_cau_hinh: Đường dẫn tệp ``cau_hinh.yaml``.

    Returns:
        Bảng cấp tin rao kèm thu nhập, diện tích và dân số của tỉnh.
    """
    cau_hinh = CauHinh.tu_tep(duong_dan_cau_hinh)
    khoi = cau_hinh.nap
    tin_rao = NguonJsonTinRao(
        cau_hinh.duong_dan_nguon("tin_rao"), khoi["tin_rao"]["doi_ten_cot"]
    )
    nguon_phu = [
        lop(
            cau_hinh.duong_dan_nguon(ten),
            khoi[ten]["ten_cot"],
            khoi[ten]["so_dong_tieu_de"],
        )
        for ten, lop in (("thu_nhap", NguonThuNhapExcel), ("dan_so", NguonDanSoExcel))
    ]
    return BoGhepNguon(tin_rao, nguon_phu, khoi.get("bi_danh_tinh")).ghep()
