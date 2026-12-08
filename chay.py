"""Điểm vào duy nhất của chương trình."""

import argparse
import importlib
import logging
import sys
from pathlib import Path

import pandas as pd

GIAI_DOAN = ("nap", "lam-sach", "phan-tich", "bieu-do")
THU_MUC_MA = Path(__file__).resolve().parent / "src"
nhat_ky = logging.getLogger("chay")


def doc_tham_so(doi_so: list[str] | None = None) -> argparse.Namespace:
    """Phân tích tham số dòng lệnh.

    Tham so:
        doi_so: Danh sách đối số, None nghĩa là lấy từ dòng lệnh.

    Tra ve:
        Không gian tên gồm giai_doan và cau_hinh.
    """
    bo_doc = argparse.ArgumentParser(description="Phân tích đơn giá BĐS và khả năng chi trả")
    bo_doc.add_argument("--giai-doan", required=True, choices=(*GIAI_DOAN, "tat-ca"))
    bo_doc.add_argument("--cau-hinh", default="cau_hinh.yaml")
    return bo_doc.parse_args(doi_so)


class BoDieuPhoi:
    """Chạy từng giai đoạn và ghi tệp trung gian, bảng, hình, tóm tắt.

    Tham so:
        cau_hinh: Đối tượng CauHinh đã kiểm tra.
    """

    def __init__(self, cau_hinh) -> None:
        self._cau_hinh = cau_hinh
        self._khoi = cau_hinh.noi_dung["chay"]
        self._goi = importlib.import_module("bds_chi_tra")

    def chay(self, giai_doan: str) -> None:
        """Chạy một giai đoạn rồi in dòng báo xong.

        Tham so:
            giai_doan: Một trong các giá trị của GIAI_DOAN.

        Ngoai le:
            LoiDuAn: Thiếu dữ liệu đầu vào hoặc thiếu hàm của giai đoạn.
        """
        nhat_ky.info("Bắt đầu giai đoạn %s", giai_doan)
        getattr(self, "_" + giai_doan.replace("-", "_"))()
        print(f"[xong] {giai_doan}")

    def _ham(self, ten: str):
        ham = getattr(self._goi, ten, None)
        if not callable(ham):
            loi = importlib.import_module("bds_chi_tra.lop_co_so").LoiDuAn
            raise loi(f"Gói bds_chi_tra chưa xuất hàm '{ten}' trong __init__.py")
        return ham

    def _tep(self, khoa: str) -> Path:
        return self._cau_hinh.duong_dan(self._khoi[khoa])

    def _doc_bang(self, khoa: str) -> pd.DataFrame:
        tep = self._tep(khoa)
        if not tep.is_file():
            loi = importlib.import_module("bds_chi_tra.lop_co_so").NguonKhongDocDuocError
            raise loi(f"Chưa có tệp {tep}, hãy chạy giai đoạn trước đó")
        return pd.read_pickle(tep)

    def _ghi_bang(self, bang: pd.DataFrame, khoa: str) -> None:
        tep = self._tep(khoa)
        tep.parent.mkdir(parents=True, exist_ok=True)
        bang.to_pickle(tep)

    def _nap(self) -> None:
        nap = importlib.import_module("bds_chi_tra.nap")
        thu_muc = self._cau_hinh.duong_dan(self._cau_hinh.nap["thu_muc_raw"])
        bang = nap.BoGhepNguon.tu_cau_hinh(self._cau_hinh, thu_muc).ghep()
        self._ghi_bang(bang, "tep_trung_gian")
        nhat_ky.info("nap: ra %d dòng, bị loại 0 dòng (ghép trái)", len(bang))

    def _lam_sach(self) -> None:
        truoc = self._doc_bang("tep_trung_gian")
        sau = self._ham("lam_sach")(truoc)
        self._ghi_bang(sau, "tep_sach")
        nhat_ky.info(
            "lam-sach: vào %d dòng, ra %d dòng, bị loại %d dòng (trùng hoặc ngoài ngưỡng)",
            len(truoc), len(sau), len(truoc) - len(sau),
        )

    def _phan_tich(self) -> None:
        sach = self._doc_bang("tep_sach")
        thu_muc = self._tep("thu_muc_bang")
        thu_muc.mkdir(parents=True, exist_ok=True)
        for ten, theo in self._khoi["bang"].items():
            bang = self._ham("tong_hop")(sach, theo)
            bang.to_csv(thu_muc / f"{ten}.csv", index=False, encoding="utf-8")
            nhat_ky.info("phan-tich: vào %d dòng, bảng %s có %d dòng", len(sach), ten, len(bang))

    def _bieu_do(self) -> None:
        sach = self._doc_bang("tep_sach")
        hinh = self._ham("ve_bieu_do")(sach, self._tep("thu_muc_hinh"))
        nhat_ky.info("bieu-do: vào %d dòng, ra %d hình", len(sach), len(hinh))


def ghi_nhat_ky(tep: Path) -> None:
    """Ghi nhật ký của lần chạy gần nhất vào tệp.

    Tham so:
        tep: Đường dẫn tệp nhật ký.
    """
    tep.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        filename=tep, filemode="w", encoding="utf-8", level=logging.INFO, force=True,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )


def main(doi_so: list[str] | None = None) -> int:
    """Chạy chương trình.

    Tham so:
        doi_so: Danh sách đối số dòng lệnh.

    Tra ve:
        Mã thoát, 0 nếu thành công.
    """
    tham_so = doc_tham_so(doi_so)
    sys.path.insert(0, str(THU_MUC_MA))
    cau_hinh = importlib.import_module("bds_chi_tra.cau_hinh").CauHinh.tu_tep(tham_so.cau_hinh)
    ghi_nhat_ky(cau_hinh.duong_dan(cau_hinh.noi_dung["chay"]["tep_nhat_ky"]))
    dieu_phoi = BoDieuPhoi(cau_hinh)
    for giai_doan in GIAI_DOAN if tham_so.giai_doan == "tat-ca" else (tham_so.giai_doan,):
        dieu_phoi.chay(giai_doan)
    return 0


if __name__ == "__main__":
    sys.exit(main())
