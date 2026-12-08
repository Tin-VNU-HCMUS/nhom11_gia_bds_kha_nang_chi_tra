"""Nạp và ghép các nguồn dữ liệu."""

import json
import logging
import re
import unicodedata
import zipfile
from pathlib import Path

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import (
    DuLieuRongError,
    KhoaGhepError,
    NguonDuLieu,
    NguonKhongDocDuocError,
    ThieuCotError,
)

nhat_ky = logging.getLogger(__name__)
TEP_CAU_HINH = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"


class NguonJsonTinRao(NguonDuLieu):
    """Nguồn tin rao bất động sản dạng JSON (danh sách bản ghi).

    Tham so:
        duong_dan: Đường dẫn tệp JSON.
        doi_ten_cot: Bảng tên cột gốc sang tên theo hợp đồng cột.
    """

    def __init__(self, duong_dan: str | Path, doi_ten_cot: dict[str, str]) -> None:
        super().__init__(duong_dan)
        self._doi_ten_cot = dict(doi_ten_cot)

    def doc(self) -> pd.DataFrame:
        """Đọc tin rao, giữ và đổi tên các cột đã cấu hình.

        Tra ve:
            Bảng mỗi dòng một tin rao.

        Ngoai le:
            DuLieuRongError: Tệp không có bản ghi.
            ThieuCotError: Thiếu cột bắt buộc.
        """
        self.kiem_tra_ton_tai()
        try:
            with self.duong_dan.open(encoding="utf-8") as tep:
                ban_ghi = json.load(tep)
        except ValueError as loi:
            raise NguonKhongDocDuocError(f"Tệp {self.duong_dan} không phải JSON hợp lệ") from loi
        if not ban_ghi:
            raise DuLieuRongError(f"Tệp {self.duong_dan} không có bản ghi nào")
        bang = pd.DataFrame(ban_ghi)
        thieu = [cot for cot in self._doi_ten_cot if cot not in bang.columns]
        if thieu:
            raise ThieuCotError(self.duong_dan.name, thieu)
        return bang[list(self._doi_ten_cot)].rename(columns=self._doi_ten_cot)


class NguonExcelBang(NguonDuLieu):
    """Bảng thống kê cấp tỉnh dạng Excel có nhiều dòng tiêu đề.

    Tham so:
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
        """Đọc bảng, bỏ các dòng tiêu đề và gán lại tên cột.

        Tra ve:
            Bảng mỗi tỉnh một dòng, các cột số liệu đã chuyển sang kiểu số.

        Ngoai le:
            NguonKhongDocDuocError: Không đọc được tệp.
            DuLieuRongError: Không còn dòng dữ liệu.
            ThieuCotError: Tệp có ít cột hơn cấu hình.
        """
        self.kiem_tra_ton_tai()
        try:
            bang = pd.read_excel(self.duong_dan, header=None)
        except (ValueError, OSError, zipfile.BadZipFile) as loi:
            raise NguonKhongDocDuocError(f"Tệp {self.duong_dan} không phải Excel hợp lệ") from loi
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


class BoGhepNguon:
    """Ghép các bảng cấp tỉnh vào bảng tin rao theo ``khoa_tinh``.

    Tham so:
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

    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinh, thu_muc: str | Path) -> "BoGhepNguon":
        """Tạo bộ ghép từ cấu hình và thư mục dữ liệu thô.

        Tham so:
            cau_hinh: Cấu hình đã kiểm tra.
            thu_muc: Thư mục chứa các tệp nguồn.

        Tra ve:
            Bộ ghép gồm nguồn tin rao và hai nguồn cấp tỉnh.
        """
        khoi, thu_muc = cau_hinh.nap, Path(thu_muc)
        tin_rao = NguonJsonTinRao(
            thu_muc / khoi["tin_rao"]["ten_tep"], khoi["tin_rao"]["doi_ten_cot"]
        )
        nguon_phu = [
            NguonExcelBang(
                thu_muc / khoi[ten]["ten_tep"], khoi[ten]["ten_cot"], khoi[ten]["so_dong_tieu_de"]
            )
            for ten in ("thu_nhap", "dan_so")
        ]
        return cls(tin_rao, nguon_phu, khoi.get("bi_danh_tinh"))

    def __len__(self) -> int:
        return 1 + len(self._nguon_phu)

    @staticmethod
    def tao_khoa_tinh(ten: object, bi_danh: dict[str, str] | None = None) -> str | None:
        """Chuẩn hóa tên tỉnh thành khóa ghép.

        Ví dụ ``"Khánh  Hoà"`` và ``"Khánh Hòa"`` cùng cho ``"khanhhoa"``.

        Tham so:
            ten: Tên tỉnh gốc.
            bi_danh: Bảng bí danh khóa tỉnh.

        Tra ve:
            Khóa ghép, hoặc None nếu tên bị thiếu.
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

        Tra ve:
            Bảng tin rao kèm khoa_tinh và các cột cấp tỉnh.

        Ngoai le:
            KhoaGhepError: Khóa của nguồn phụ bị trùng.
        """
        ket_qua = self._them_khoa(self._nguon_chinh.doc())
        so_dong_truoc = len(ket_qua)
        nhat_ky.info("Ghép %d nguồn, nguồn chính %r", len(self), self._nguon_chinh)
        for nguon in self._nguon_phu:
            phu = self._them_khoa(nguon.doc())
            trung = phu.loc[phu["khoa_tinh"].duplicated(), "ten_tinh"].tolist()
            if trung:
                raise KhoaGhepError(f"Khóa tỉnh bị trùng trong {nguon.duong_dan.name}: {trung}")
            khong_khop = ~ket_qua["khoa_tinh"].isin(phu["khoa_tinh"])
            ten_lech = sorted(ket_qua.loc[khong_khop, "ten_tinh"].dropna().unique())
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


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Đọc ba nguồn trong một thư mục và trả về một bảng đã ghép.

    Tham so:
        duong_dan: Thư mục chứa dữ liệu thô, thường là ``data/raw``.

    Tra ve:
        Bảng cấp tin rao kèm thu nhập, diện tích và dân số của tỉnh.

    Ngoai le:
        LoiDuAn: Cấu hình sai hoặc không đọc được một nguồn.
    """
    return BoGhepNguon.tu_cau_hinh(CauHinh.tu_tep(TEP_CAU_HINH), duong_dan).ghep()
