"""Ngoại lệ dùng chung của dự án."""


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


class CauHinhError(LoiDuAn):
    """Tệp cấu hình không đọc được, thiếu khóa hoặc có giá trị sai."""
