"""Thống kê chất lượng dữ liệu của khâu làm sạch."""


class ThongKeLamSach:
    """Lưu bốn bộ đếm khuyết tật dữ liệu của khâu làm sạch.

    Tham so:
        gia_tri_thieu: Số ô thiếu được ghi nhận theo cấu hình.
        ban_ghi_trung: Số dòng dư theo khóa mã tin.
        kieu_sai: Số ô được chuyển sang kiểu dữ liệu phù hợp.
        danh_muc_chuan_hoa: Số nhãn danh mục được chuẩn hóa.

    Tra ve:
        Một đối tượng chứa bốn bộ đếm và tổng của chúng.

    Ngoai le:
        Không phát sinh ngoại lệ riêng.
    """

    def __init__(self, gia_tri_thieu: int = 0, ban_ghi_trung: int = 0, kieu_sai: int = 0, danh_muc_chuan_hoa: int = 0,) -> None:
        """Khởi tạo bốn bộ đếm không âm.

        Tham so:
            gia_tri_thieu: Số giá trị thiếu được ghi nhận.
            ban_ghi_trung: Số dòng trùng đã xử lý.
            kieu_sai: Số ô được chuyển kiểu.
            danh_muc_chuan_hoa: Số nhãn đã chuẩn hóa.

        Tra ve:
            Không trả về giá trị; cập nhật trạng thái đối tượng.

        Ngoai le:
            Không phát sinh ngoại lệ riêng.
        """
        self.gia_tri_thieu = int(gia_tri_thieu)
        self.ban_ghi_trung = int(ban_ghi_trung)
        self.kieu_sai = int(kieu_sai)
        self.danh_muc_chuan_hoa = int(danh_muc_chuan_hoa)

    @property
    def tong(self) -> int:
        """Tổng bốn bộ đếm đã ghi nhận.

        Tham so:
            Không có.

        Tra ve:
            Tổng số nguyên của bốn bộ đếm.

        Ngoai le:
            Không phát sinh ngoại lệ riêng.
        """
        return (self.gia_tri_thieu + self.ban_ghi_trung + self.kieu_sai + self.danh_muc_chuan_hoa)

    def __eq__(self, doi_tuong: object) -> bool:
        """So sánh hai bộ thống kê theo cả bốn bộ đếm.

        Tham so:
            doi_tuong: Đối tượng cần so sánh.

        Tra ve:
            True nếu đối tượng cùng kiểu và có bốn bộ đếm bằng nhau.

        Ngoai le:
            Không phát sinh ngoại lệ riêng.
        """
        if not isinstance(doi_tuong, ThongKeLamSach):
            return False
        return (
            self.gia_tri_thieu == doi_tuong.gia_tri_thieu
            and self.ban_ghi_trung == doi_tuong.ban_ghi_trung
            and self.kieu_sai == doi_tuong.kieu_sai
            and self.danh_muc_chuan_hoa == doi_tuong.danh_muc_chuan_hoa
        )

    def __repr__(self) -> str:
        """Biểu diễn đối tượng thống kê để kiểm tra.

        Tham so:
            Không có.

        Tra ve:
            Chuỗi gồm tên lớp và bốn bộ đếm.

        Ngoai le:
            Không phát sinh ngoại lệ riêng.
        """
        return (
            "ThongKeLamSach("
            f"gia_tri_thieu={self.gia_tri_thieu}, "
            f"ban_ghi_trung={self.ban_ghi_trung}, "
            f"kieu_sai={self.kieu_sai}, "
            f"danh_muc_chuan_hoa={self.danh_muc_chuan_hoa})"
        )
