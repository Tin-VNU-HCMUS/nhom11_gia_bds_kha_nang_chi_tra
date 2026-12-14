"""Trực quan hóa chênh lệch đơn giá bất động sản và khả năng chi trả theo vùng."""

import logging
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import (
    CauHinhError,
    DuLieuRongError,
    NguonKhongDocDuocError,
    ThieuCotError,
)
from .phan_tich import PhanTichKhaNangChiTra

nhat_ky = logging.getLogger(__name__)
TEP_CAU_HINH = Path("cau_hinh.yaml")
DPI_TOI_THIEU = 150

TEN_TEP_MAC_DINH: dict[str, str] = {
    "so_nam_thu_nhap": "h1_so_nam_thu_nhap_theo_vung.png",
    "don_gia_vung": "h2_phan_bo_don_gia_theo_vung.png",
    "tuong_quan_thu_nhap": "h3_tuong_quan_don_gia_thu_nhap.png",
    "tuong_quan_mat_do": "h4_tuong_quan_mat_do_tin_dan_so.png",
}

BANG_MAU_VUNG: dict[str, str] = {
    "Đông Nam Bộ": "#C0392B",
    "Đồng bằng sông Hồng": "#1F618D",
    "Bắc Trung Bộ và Duyên hải miền Trung": "#D4AC0D",
    "Tây Nguyên": "#117A65",
    "Đồng bằng sông Cửu Long": "#2E86C1",
    "Trung du và miền núi phía Bắc": "#7D6608",
}
MAU_MAC_DINH = "#34495E"


def _cau_hinh_phong_chu() -> None:
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "sans-serif"]
    plt.rcParams["axes.unicode_minus"] = False


def _lam_sach_truc(ax: plt.Axes) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, linestyle="--", alpha=0.4, color="#BDC3C7")
    ax.set_axisbelow(True)


class NguoiVeBieuDo:
    """Dựng và lưu bộ biểu đồ phân tích khả năng chi trả bất động sản ở định dạng PNG.

    Tham so:
        bo_phan_tich: Đối tượng ``PhanTichKhaNangChiTra`` dùng để tổng hợp số liệu vẽ biểu đồ.
        dpi: Độ phân giải ảnh xuất ra (tối thiểu 150 dpi).
        kich_thuoc_inch: Cặp kích thước ``(chiều rộng, chiều cao)`` tính bằng inch.
        ten_tep: Từ điển ánh xạ khóa biểu đồ sang tên tệp ``.png`` đầu ra.

    Ngoai le:
        CauHinhError: Độ phân giải nhỏ hơn 150 dpi hoặc kích thước hình không dương.
    """

    def __init__(
        self,
        bo_phan_tich: PhanTichKhaNangChiTra | None = None,
        dpi: int = 150,
        kich_thuoc_inch: tuple[float, float] = (10.0, 6.0),
        ten_tep: dict[str, str] | None = None,
    ) -> None:
        if dpi < DPI_TOI_THIEU:
            raise CauHinhError(f"Độ phân giải biểu đồ phải từ {DPI_TOI_THIEU} dpi trở lên")
        rong, cao = kich_thuoc_inch
        if rong <= 0 or cao <= 0:
            raise CauHinhError("Kích thước chiều rộng và chiều cao biểu đồ phải dương")
        self._bo_phan_tich = bo_phan_tich or self._tao_bo_phan_tich_mac_dinh()
        self._dpi = int(dpi)
        self._kich_thuoc_inch = (float(rong), float(cao))
        self._ten_tep = {**TEN_TEP_MAC_DINH, **(ten_tep or {})}

    @staticmethod
    def _tao_bo_phan_tich_mac_dinh() -> PhanTichKhaNangChiTra:
        try:
            return PhanTichKhaNangChiTra.tu_cau_hinh()
        except (NguonKhongDocDuocError, CauHinhError):
            return PhanTichKhaNangChiTra()

    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinh | None = None) -> "NguoiVeBieuDo":
        """Khởi tạo đối tượng vẽ biểu đồ từ cấu hình ``CauHinh``.

        Tham so:
            cau_hinh: Đối tượng cấu hình đã kiểm tra, None sẽ đọc từ ``TEP_CAU_HINH``.

        Tra ve:
            Đối tượng ``NguoiVeBieuDo`` với độ phân giải, kích thước và tên tệp từ cấu hình.
        """
        ch = cau_hinh or CauHinh.tu_tep(TEP_CAU_HINH)
        khoi_bd = ch.noi_dung.get("bieu_do", {})
        try:
            bo_pt = PhanTichKhaNangChiTra.tu_cau_hinh(ch)
        except (NguonKhongDocDuocError, CauHinhError):
            bo_pt = PhanTichKhaNangChiTra()
        return cls(
            bo_phan_tich=bo_pt,
            dpi=khoi_bd.get("dpi", 150),
            kich_thuoc_inch=(
                khoi_bd.get("chieu_rong_inch", 10.0),
                khoi_bd.get("chieu_cao_inch", 6.0),
            ),
            ten_tep=khoi_bd.get("ten_tep", {}),
        )

    @property
    def dpi(self) -> int:
        """Độ phân giải xuất ảnh PNG (chỉ đọc)."""
        return self._dpi

    @property
    def kich_thuoc_inch(self) -> tuple[float, float]:
        """Kích thước khung hình ``(rộng, cao)`` tính bằng inch."""
        return self._kich_thuoc_inch

    @property
    def ten_tep(self) -> dict[str, str]:
        """Bản sao từ điển ánh xạ khóa biểu đồ sang tên tệp đầu ra."""
        return dict(self._ten_tep)

    def __repr__(self) -> str:
        return (
            f"NguoiVeBieuDo(dpi={self._dpi}, kich_thuoc_inch={self._kich_thuoc_inch})"
        )

    def _chuan_bi_duong_dan(self, thu_muc_ra: str | Path, khoa_tep: str) -> Path:
        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        return thu_muc / self._ten_tep[khoa_tep]

    def ve_so_nam_thu_nhap_theo_vung(
        self, df: pd.DataFrame, thu_muc_ra: str | Path
    ) -> Path:
        """Vẽ biểu đồ cột ngang so sánh số năm thu nhập mua BĐS chuẩn theo vùng kinh tế.

        Tham so:
            df: Bảng dữ liệu bất động sản đã làm sạch.
            thu_muc_ra: Thư mục lưu tệp ảnh ``.png`` đầu ra.

        Tra ve:
            Đường dẫn ``Path`` tới tệp biểu đồ cột ngang đã lưu.

        Ngoai le:
            DuLieuRongError: Bảng đầu vào rỗng hoặc không có giá trị số năm thu nhập hợp lệ.
            ThieuCotError: Thiếu cột giá, diện tích, tỉnh, thu nhập hoặc dân số.
        """
        cot_can = ("thu_nhap_nghin_dong_thang", "dan_so_nghin_nguoi")
        thieu = [c for c in cot_can if c not in df.columns]
        if not df.empty and thieu:
            raise ThieuCotError("df", thieu)

        bang_vung = self._bo_phan_tich.tong_hop_theo_nhom(df, ["vung_kinh_te"])
        bang_vung = bang_vung.dropna(subset=["so_nam_thu_nhap"]).copy()
        if bang_vung.empty:
            raise DuLieuRongError("Không có dữ liệu số năm thu nhập hợp lệ để vẽ biểu đồ")

        bang_vung = bang_vung.sort_values("so_nam_thu_nhap", ascending=True).reset_index(
            drop=True
        )
        _cau_hinh_phong_chu()
        fig, ax = plt.subplots(figsize=self._kich_thuoc_inch)

        vung = bang_vung["vung_kinh_te"].astype(str).tolist()
        gia_tri = bang_vung["so_nam_thu_nhap"].to_numpy(dtype=float)
        mau_sac = [BANG_MAU_VUNG.get(ten, MAU_MAC_DINH) for ten in vung]

        cac_cot = ax.barh(vung, gia_tri, color=mau_sac, height=0.58, edgecolor="none")
        _lam_sach_truc(ax)

        gia_tri_lon_nhat = float(gia_tri.max()) if len(gia_tri) else 1.0
        ax.set_xlim(0, gia_tri_lon_nhat * 1.18)
        for cot, val in zip(cac_cot, gia_tri):
            ax.text(
                val + gia_tri_lon_nhat * 0.015,
                cot.get_y() + cot.get_height() / 2.0,
                f"{val:.1f} năm",
                va="center",
                ha="left",
                fontsize=9.5,
                fontweight="bold",
                color="#2C3E50",
            )

        dien_tich = int(self._bo_phan_tich.dien_tich_chuan)
        ax.set_xlabel("Số năm thu nhập tích lũy (năm)", fontsize=10.5, labelpad=8)
        ax.set_ylabel("Vùng kinh tế", fontsize=10.5)
        ax.set_title(
            f"Số năm thu nhập cần để mua BĐS tiêu chuẩn {dien_tich} m² theo vùng kinh tế",
            fontsize=12,
            fontweight="bold",
            pad=12,
        )

        duong_dan_ra = self._chuan_bi_duong_dan(thu_muc_ra, "so_nam_thu_nhap")
        fig.savefig(duong_dan_ra, dpi=self._dpi, bbox_inches="tight")
        plt.close(fig)
        nhat_ky.info("Đã lưu biểu đồ số năm thu nhập: %s", duong_dan_ra)
        return duong_dan_ra

    def ve_phan_bo_don_gia_theo_vung(
        self, df: pd.DataFrame, thu_muc_ra: str | Path
    ) -> Path:
        """Vẽ biểu đồ hộp phân bố đơn giá bất động sản (triệu đồng/m²) theo vùng kinh tế.

        Tham so:
            df: Bảng dữ liệu bất động sản đã làm sạch.
            thu_muc_ra: Thư mục lưu tệp ảnh ``.png`` đầu ra.

        Tra ve:
            Đường dẫn ``Path`` tới tệp biểu đồ hộp đã lưu.

        Ngoai le:
            DuLieuRongError: Bảng rỗng hoặc không có đơn giá hợp lệ theo vùng.
            ThieuCotError: Thiếu cột giá, diện tích hoặc thông tin tỉnh.
        """
        bang = self._bo_phan_tich.tinh_don_gia(df)
        if "vung_kinh_te" not in bang.columns:
            bang_vung_tra = getattr(
                self._bo_phan_tich,
                "bang_tra_vung",
                self._bo_phan_tich._bang_tra_vung,
            )
            bang = bang_vung_tra.gan_vung(bang)

        hop_le = bang.dropna(subset=["don_gia_trieu_m2", "vung_kinh_te"]).copy()
        if hop_le.empty:
            raise DuLieuRongError("Không có dữ liệu đơn giá theo vùng hợp lệ để vẽ biểu đồ hộp")

        thu_tu = (
            hop_le.groupby("vung_kinh_te")["don_gia_trieu_m2"]
            .median()
            .sort_values(ascending=True)
            .index.tolist()
        )
        nhom_gia = [
            hop_le.loc[hop_le["vung_kinh_te"] == v, "don_gia_trieu_m2"].to_numpy(dtype=float)
            for v in thu_tu
        ]

        _cau_hinh_phong_chu()
        fig, ax = plt.subplots(figsize=self._kich_thuoc_inch)
        hop = ax.boxplot(
            nhom_gia,
            orientation="horizontal",
            tick_labels=thu_tu,
            patch_artist=True,
            showfliers=False,
            widths=0.52,
            medianprops={"color": "#111111", "linewidth": 2.0},
            boxprops={"edgecolor": "#2C3E50", "linewidth": 1.1},
            whiskerprops={"color": "#566573", "linewidth": 1.1},
            capprops={"color": "#566573", "linewidth": 1.1},
        )
        for manh_hop, vung in zip(hop["boxes"], thu_tu):
            manh_hop.set_facecolor(BANG_MAU_VUNG.get(vung, MAU_MAC_DINH))
            manh_hop.set_alpha(0.82)

        _lam_sach_truc(ax)
        ax.plot([], [], color="#111111", linewidth=2.0, label="Trung vị (Q2)")
        ax.fill(
            [], [], color="#5D6D7E", alpha=0.82, label="Khoảng tứ phân vị (Q1–Q3, ẩn ngoại lai)"
        )
        ax.set_xlabel("Đơn giá rao bán (triệu đồng/m²)", fontsize=10.5, labelpad=8)
        ax.set_ylabel("Vùng kinh tế", fontsize=10.5)
        ax.set_title(
            "Phân bố đơn giá bất động sản theo vùng kinh tế",
            fontsize=12,
            fontweight="bold",
            pad=12,
        )
        ax.legend(loc="lower right", fontsize=9, frameon=True)

        duong_dan_ra = self._chuan_bi_duong_dan(thu_muc_ra, "don_gia_vung")
        fig.savefig(duong_dan_ra, dpi=self._dpi, bbox_inches="tight")
        plt.close(fig)
        nhat_ky.info("Đã lưu biểu đồ phân bố đơn giá theo vùng: %s", duong_dan_ra)
        return duong_dan_ra

    def ve_tuong_quan_don_gia_thu_nhap(
        self, df: pd.DataFrame, thu_muc_ra: str | Path
    ) -> Path:
        """Vẽ biểu đồ tán xạ đơn giá trung vị và thu nhập bình quân đầu người cấp tỉnh.

        Tham so:
            df: Bảng dữ liệu bất động sản đã làm sạch.
            thu_muc_ra: Thư mục lưu tệp ảnh ``.png`` đầu ra.

        Tra ve:
            Đường dẫn ``Path`` tới tệp biểu đồ tán xạ đã lưu.

        Ngoai le:
            DuLieuRongError: Bảng rỗng hoặc không có dữ liệu cấp tỉnh hợp lệ.
            ThieuCotError: Thiếu cột giá, diện tích, tỉnh, thu nhập hoặc dân số.
        """
        bang_tinh = self._bo_phan_tich.tong_hop_theo_tinh(df)
        hop_le = bang_tinh.dropna(subset=["thu_nhap_nghin_dong_thang", "don_gia_trung_vi"]).copy()
        if hop_le.empty:
            raise DuLieuRongError(
                "Không có dữ liệu cấp tỉnh hợp lệ để vẽ biểu đồ tương quan thu nhập"
            )

        tq = self._bo_phan_tich.tinh_he_so_tuong_quan(df)
        r_p = float(tq["pearson_don_gia_thu_nhap"])
        r_s = float(tq["spearman_don_gia_thu_nhap"])

        _cau_hinh_phong_chu()
        fig, ax = plt.subplots(figsize=self._kich_thuoc_inch)
        for vung, nhom in hop_le.groupby("vung_kinh_te", sort=False):
            ten_vung = str(vung)
            ax.scatter(
                nhom["thu_nhap_nghin_dong_thang"].to_numpy(dtype=float),
                nhom["don_gia_trung_vi"].to_numpy(dtype=float),
                label=ten_vung,
                color=BANG_MAU_VUNG.get(ten_vung, MAU_MAC_DINH),
                s=65,
                alpha=0.88,
                edgecolors="#1C2833",
                linewidths=0.6,
            )

        top_tinh = hop_le.nlargest(3, "don_gia_trung_vi")
        for _, dong in top_tinh.iterrows():
            ax.annotate(
                str(dong["ten_tinh"]),
                (float(dong["thu_nhap_nghin_dong_thang"]), float(dong["don_gia_trung_vi"])),
                textcoords="offset points",
                xytext=(6, 4),
                fontsize=8.5,
                color="#2C3E50",
            )

        _lam_sach_truc(ax)
        ax.set_xlabel("Thu nhập bình quân đầu người (nghìn đồng/tháng)", fontsize=10.5, labelpad=8)
        ax.set_ylabel("Đơn giá trung vị (triệu đồng/m²)", fontsize=10.5)
        ax.set_title(
            "Tương quan đơn giá trung vị và thu nhập bình quân cấp tỉnh\n"
            f"(Pearson r = {r_p:.2f}, Spearman ρ = {r_s:.2f})",
            fontsize=11.5,
            fontweight="bold",
            pad=12,
        )
        ax.legend(title="Vùng kinh tế", loc="upper left", fontsize=8.5, title_fontsize=9)

        duong_dan_ra = self._chuan_bi_duong_dan(thu_muc_ra, "tuong_quan_thu_nhap")
        fig.savefig(duong_dan_ra, dpi=self._dpi, bbox_inches="tight")
        plt.close(fig)
        nhat_ky.info("Đã lưu biểu đồ tương quan đơn giá - thu nhập: %s", duong_dan_ra)
        return duong_dan_ra

    def ve_tuong_quan_mat_do_tin_dan_so(
        self, df: pd.DataFrame, thu_muc_ra: str | Path
    ) -> Path:
        """Vẽ biểu đồ tán xạ mật độ tin rao và mật độ dân số cấp tỉnh (thang log10 ghi rõ).

        Tham so:
            df: Bảng dữ liệu bất động sản đã làm sạch.
            thu_muc_ra: Thư mục lưu tệp ảnh ``.png`` đầu ra.

        Tra ve:
            Đường dẫn ``Path`` tới tệp biểu đồ tán xạ thang log đã lưu.

        Ngoai le:
            DuLieuRongError: Bảng rỗng hoặc không có giá trị dương để vẽ thang log.
            ThieuCotError: Thiếu cột mật độ dân số hoặc các cột cấp tỉnh bắt buộc.
        """
        bang_tinh = self._bo_phan_tich.tong_hop_theo_tinh(df)
        if "mat_do_nguoi_km2" not in bang_tinh.columns:
            raise ThieuCotError("df", ["mat_do_nguoi_km2"])

        hop_le = bang_tinh.dropna(subset=["mat_do_nguoi_km2", "mat_do_tin_100k_dan"]).copy()
        hop_le = hop_le[
            (hop_le["mat_do_nguoi_km2"] > 0) & (hop_le["mat_do_tin_100k_dan"] > 0)
        ]
        if hop_le.empty:
            raise DuLieuRongError(
                "Không có dữ liệu dương hợp lệ để vẽ biểu đồ thang log mật độ"
            )

        tq = self._bo_phan_tich.tinh_he_so_tuong_quan(df)
        r_p = float(tq["pearson_mat_do_tin_dan_so"])
        r_s = float(tq["spearman_mat_do_tin_dan_so"])

        _cau_hinh_phong_chu()
        fig, ax = plt.subplots(figsize=self._kich_thuoc_inch)
        for vung, nhom in hop_le.groupby("vung_kinh_te", sort=False):
            ten_vung = str(vung)
            ax.scatter(
                nhom["mat_do_nguoi_km2"].to_numpy(dtype=float),
                nhom["mat_do_tin_100k_dan"].to_numpy(dtype=float),
                label=ten_vung,
                color=BANG_MAU_VUNG.get(ten_vung, MAU_MAC_DINH),
                s=65,
                alpha=0.88,
                edgecolors="#1C2833",
                linewidths=0.6,
            )

        top_tinh = hop_le.nlargest(3, "mat_do_tin_100k_dan")
        for _, dong in top_tinh.iterrows():
            ax.annotate(
                str(dong["ten_tinh"]),
                (float(dong["mat_do_nguoi_km2"]), float(dong["mat_do_tin_100k_dan"])),
                textcoords="offset points",
                xytext=(6, 4),
                fontsize=8.5,
                color="#2C3E50",
            )

        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.margins(x=0.12, y=0.15)
        _lam_sach_truc(ax)
        ax.grid(True, which="minor", linestyle=":", alpha=0.25, color="#BDC3C7")
        ax.set_xlabel(
            "Mật độ dân số cấp tỉnh (người/km² — thang log₁₀)", fontsize=10.5, labelpad=8
        )
        ax.set_ylabel(
            "Mật độ tin rao bán (tin / 100.000 dân — thang log₁₀)", fontsize=10.5
        )
        ax.set_title(
            "Tương quan mật độ tin rao và mật độ dân số cấp tỉnh (thang log₁₀)\n"
            f"(Pearson r = {r_p:.2f}, Spearman ρ = {r_s:.2f})",
            fontsize=11.5,
            fontweight="bold",
            pad=12,
        )
        ax.legend(
            title="Vùng kinh tế",
            bbox_to_anchor=(1.02, 1.0),
            loc="upper left",
            borderaxespad=0.0,
            fontsize=8.5,
            title_fontsize=9,
        )

        duong_dan_ra = self._chuan_bi_duong_dan(thu_muc_ra, "tuong_quan_mat_do")
        fig.savefig(duong_dan_ra, dpi=self._dpi, bbox_inches="tight")
        plt.close(fig)
        nhat_ky.info("Đã lưu biểu đồ tương quan mật độ tin - dân số: %s", duong_dan_ra)
        return duong_dan_ra

    def ve_tat_ca(self, df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
        """Dựng và lưu toàn bộ 4 biểu đồ phân tích dưới dạng PNG vào thư mục đầu ra.

        Tham so:
            df: Bảng dữ liệu bất động sản đã làm sạch.
            thu_muc_ra: Thư mục lưu các tệp ảnh ``.png``.

        Tra ve:
            Danh sách đường dẫn ``Path`` tới 4 tệp biểu đồ đã xuất.

        Ngoai le:
            DuLieuRongError: Bảng đầu vào rỗng hoặc thiếu dữ liệu hợp lệ.
            ThieuCotError: Bảng đầu vào thiếu cột bắt buộc.
        """
        if df.empty:
            raise DuLieuRongError("Bảng dữ liệu truyền vào ve_bieu_do đang rỗng")
        danh_sach_hinh = [
            self.ve_so_nam_thu_nhap_theo_vung(df, thu_muc_ra),
            self.ve_phan_bo_don_gia_theo_vung(df, thu_muc_ra),
            self.ve_tuong_quan_don_gia_thu_nhap(df, thu_muc_ra),
            self.ve_tuong_quan_mat_do_tin_dan_so(df, thu_muc_ra),
        ]
        nhat_ky.info(
            "Đã xuất %d biểu đồ (>= %d dpi) vào %s",
            len(danh_sach_hinh),
            self._dpi,
            Path(thu_muc_ra),
        )
        return danh_sach_hinh


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Vẽ và lưu toàn bộ biểu đồ phân tích dưới dạng PNG từ 150 dpi.

    Tham so:
        df: Bảng dữ liệu đã làm sạch.
        thu_muc_ra: Thư mục lưu các tệp ảnh PNG.

    Tra ve:
        Danh sách đường dẫn các tệp PNG đã xuất.

    Ngoai le:
        DuLieuRongError: Bảng đầu vào rỗng hoặc thiếu dữ liệu tính toán.
        ThieuCotError: Bảng đầu vào thiếu cột bắt buộc.
    """
    try:
        nguoi_ve = NguoiVeBieuDo.tu_cau_hinh()
    except (NguonKhongDocDuocError, CauHinhError):
        nguoi_ve = NguoiVeBieuDo()
    return nguoi_ve.ve_tat_ca(df, thu_muc_ra)