# Từ điển dữ liệu sau khâu nạp

## 1. Phạm vi

DataFrame sau khâu nạp của TV1 có 14 cột. Từ điển này mô tả tên cột, ý nghĩa,
nguồn và đơn vị của dữ liệu trước khi hoàn thiện miền giá trị và quy tắc làm sạch.

## 2. Danh sách cột

| Tên cột | Ý nghĩa | Nguồn | Đơn vị |
|---|---|---|---|
| `ma_tin` | Mã định danh tin rao | JSON – `ad_id` | Mã định danh |
| `thoi_diem_dang` | Thời điểm đăng tin | JSON – `list_time` | Mili-giây Unix |
| `loai_bds` | Loại bất động sản | JSON – `category_name` | Danh mục |
| `gia_dong` | Giá chào bán | JSON – `price` | Đồng |
| `dien_tich_m2` | Diện tích bất động sản | JSON – `size` | m² |
| `so_phong` | Số phòng | JSON – `rooms` | Phòng |
| `phuong_xa` | Phường/xã | JSON – `ward_name` | Tên địa danh |
| `quan_huyen` | Quận/huyện | JSON – `area_name` | Tên địa danh |
| `ten_tinh` | Tên tỉnh/thành theo JSON | JSON – `region_name` | Tên địa danh |
| `khoa_tinh` | Khóa ghép tỉnh đã chuẩn hóa | Sinh bởi TV1 | Khóa chuỗi |
| `thu_nhap_nghin_dong_thang` | Thu nhập bình quân tháng | Excel thu nhập | Nghìn đồng/người/tháng |
| `dien_tich_km2` | Diện tích tự nhiên cấp tỉnh | Excel dân số | km² |
| `dan_so_nghin_nguoi` | Dân số trung bình | Excel dân số | Nghìn người |
| `mat_do_nguoi_km2` | Mật độ dân số | Excel dân số | Người/km² |

## 3. Nội dung cần hoàn thiện

- Bổ sung kiểu dữ liệu sau nạp và sau làm sạch.
- Bổ sung miền giá trị quan sát được từ dữ liệu.
- Ghi rõ cách xử lý giá trị thiếu, bản ghi trùng, kiểu dữ liệu và danh mục.
- Phân biệt khóa nghiệp vụ `ma_tin` với khóa ghép `khoa_tinh`.
