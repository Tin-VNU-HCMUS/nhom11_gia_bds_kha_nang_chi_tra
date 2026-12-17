"""
Nạp và ghép các nguồn dữ liệu.

"""

import json
import logging
import unicodedata
import zipfile
from pathlib import Path

import openpyxl
import pandas as pd
from openpyxl.utils.exceptions import InvalidFileException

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
KY_TU_GIU_LAI = "abcdefghijklmnopqrstuvwxyz0123456789"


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
        ban_ghi = self._doc_json()
        self._kiem_tra_cot(ban_ghi)

        cac_dong = []
        for tin in ban_ghi:
            dong = {}
            for ten_cu, ten_moi in self._doi_ten_cot.items():
                dong[ten_moi] = tin.get(ten_cu)
            cac_dong.append(dong)
        return pd.DataFrame(cac_dong)

    def _doc_json(self) -> list[dict]:
        self.kiem_tra_ton_tai()
        try:
            with self.duong_dan.open(encoding="utf-8") as tep:
                ban_ghi = json.load(tep)
        except ValueError as loi:
            raise NguonKhongDocDuocError(f"Tệp {self.duong_dan} không phải JSON hợp lệ") from loi
        if not isinstance(ban_ghi, list):
            raise NguonKhongDocDuocError(f"Tệp {self.duong_dan} phải là danh sách bản ghi")
        if not ban_ghi:
            raise DuLieuRongError(f"Tệp {self.duong_dan} không có bản ghi nào")
        return ban_ghi

    def _kiem_tra_cot(self, ban_ghi: list[dict]) -> None:
        cac_khoa = set()
        for tin in ban_ghi:
            for khoa in tin:
                cac_khoa.add(khoa)

        thieu = []
        for cot in self._doi_ten_cot:
            if cot not in cac_khoa:
                thieu.append(cot)
        if thieu:
            raise ThieuCotError(self.duong_dan.name, thieu)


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
        tat_ca_dong = self._doc_o()

        dong_du_lieu = []
        for dong in tat_ca_dong[self._so_dong_tieu_de:]:
            if not all(self.la_o_trong(o) for o in dong):
                dong_du_lieu.append(dong)
        if not dong_du_lieu:
            raise DuLieuRongError(f"Tệp {self.duong_dan} không có dòng dữ liệu")

        so_cot_tep = len(dong_du_lieu[0])
        if so_cot_tep < len(self._ten_cot):
            raise ThieuCotError(self.duong_dan.name, self._ten_cot[so_cot_tep:])

        cac_dong = []
        for dong in dong_du_lieu:
            cac_o_so = dong[1:len(self._ten_cot)]
            if all(self.la_o_trong(o) for o in cac_o_so):
                continue
            moi = {self._ten_cot[0]: dong[0]}
            for ten, o in zip(self._ten_cot[1:], cac_o_so):
                moi[ten] = self.chuyen_thanh_so(o)
            cac_dong.append(moi)

        return pd.DataFrame(cac_dong, columns=self._ten_cot)

    def _doc_o(self) -> list[tuple]:
        """Đọc giá trị từng ô của trang tính đầu tiên."""
        self.kiem_tra_ton_tai()
        try:
            so_tinh = openpyxl.load_workbook(self.duong_dan, data_only=True)
        except (zipfile.BadZipFile, InvalidFileException, KeyError, OSError, ValueError) as loi:
            raise NguonKhongDocDuocError(f"Tệp {self.duong_dan} không phải Excel hợp lệ") from loi
        return list(so_tinh.worksheets[0].iter_rows(values_only=True))

    @staticmethod
    def la_o_trong(gia_tri: object) -> bool:
        """Một ô Excel được coi là trống khi không có gì hoặc là chuỗi rỗng."""
        return gia_tri is None or gia_tri == ""

    @staticmethod
    def chuyen_thanh_so(gia_tri: object) -> int | float:
        """Đổi giá trị sang số, không đổi được thì trả về NaN (giá trị thiếu)."""
        if isinstance(gia_tri, (int, float)):
            return gia_tri
        if isinstance(gia_tri, str):
            try:
                return int(gia_tri)
            except ValueError:
                pass
            try:
                return float(gia_tri)
            except ValueError:
                pass
        return float("nan")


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
    def la_gia_tri_thieu(gia_tri: object) -> bool:
        """Thiếu khi là None hoặc NaN (NaN là giá trị duy nhất không bằng chính nó)."""
        return gia_tri is None or gia_tri != gia_tri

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
        if BoGhepNguon.la_gia_tri_thieu(ten):
            return None

        tach = unicodedata.normalize("NFD", str(ten).lower().replace("đ", "d"))
        khoa = ""

        for ky_tu in tach:
            if ky_tu in KY_TU_GIU_LAI:
                khoa += ky_tu
        if bi_danh and khoa in bi_danh:
            return bi_danh[khoa]

        return khoa

    def ghep(self) -> pd.DataFrame:
        """Ghép trái lần lượt từng nguồn phụ, giữ nguyên số dòng tin rao.

        Tra ve:
            Bảng tin rao kèm khoa_tinh và các cột cấp tỉnh.

        Ngoai le:
            KhoaGhepError: Khóa của nguồn phụ bị trùng.
        """
        ket_qua = self._nguon_chinh.doc().to_dict("records")

        for dong in ket_qua:
            dong["khoa_tinh"] = self.tao_khoa_tinh(dong["ten_tinh"], self._bi_danh)

        so_dong_truoc = len(ket_qua)
        nhat_ky.info("Ghép %d nguồn, nguồn chính %r", len(self), self._nguon_chinh)

        for nguon in self._nguon_phu:
            bang_phu = nguon.doc()
            tra_cuu = self._lap_bang_tra(bang_phu, nguon.duong_dan.name)

            cac_cot_them = [cot for cot in bang_phu.columns if cot != "ten_tinh"]
            self._ghep_trai(ket_qua, tra_cuu, cac_cot_them, nguon.duong_dan.name)

            nhat_ky.info(
                "Ghép %s: %d dòng trước, %d dòng sau",
                nguon.duong_dan.name, so_dong_truoc, len(ket_qua),
            )

        return pd.DataFrame(ket_qua)

    def _lap_bang_tra(self, bang_phu: pd.DataFrame, ten_tep: str) -> dict:
        """Lập từ điển khóa tỉnh -> dòng thống kê, mỗi khóa chỉ được một dòng."""

        tra_cuu = {}
        trung = []

        for dong in bang_phu.to_dict("records"):
            khoa = self.tao_khoa_tinh(dong["ten_tinh"], self._bi_danh)
            if khoa in tra_cuu:
                trung.append(dong["ten_tinh"])
            else:
                tra_cuu[khoa] = dong

        if trung:
            raise KhoaGhepError(f"Khóa tỉnh bị trùng trong {ten_tep}: {trung}")

        return tra_cuu

    def _ghep_trai(
        self, ket_qua: list[dict], tra_cuu: dict, cac_cot_them: list[str], ten_tep: str
    ) -> None:
        """Thêm cột thống kê vào từng tin; không tìm thấy tỉnh thì để thiếu."""

        so_dong_lech = 0
        ten_lech = set()

        for dong in ket_qua:
            thong_ke = tra_cuu.get(dong["khoa_tinh"])
            if thong_ke is None:
                so_dong_lech += 1
                if not self.la_gia_tri_thieu(dong["ten_tinh"]):
                    ten_lech.add(dong["ten_tinh"])
            for cot in cac_cot_them:
                if thong_ke is None:
                    dong[cot] = float("nan")
                else:
                    dong[cot] = thong_ke[cot]
        if ten_lech:
            nhat_ky.warning(
                "%s: %d dòng không khớp, tỉnh %s", ten_tep, so_dong_lech, sorted(ten_lech)
            )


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