# Từ điển dữ liệu

## 1. `nha_tot_bds_63_tinh.json` — Tin rao bất động sản

**Quy mô:** 32.795 dòng × 20 cột.

| Cột | Kiểu dữ liệu | Ý nghĩa/Đơn vị |
|---|---|---|
| `ad_id` | `int64` | Mã tin rao |
| `list_time` | `int64` | Thời điểm đăng, Unix timestamp mili-giây |
| `date` | `object` | Thời gian đăng dạng tương đối |
| `category` | `int64` | Mã loại bất động sản |
| `category_name` | `object` | Tên loại bất động sản |
| `price` | `int64` | Giá rao bán, đồng (VND) |
| `price_string` | `object` | Giá hiển thị dạng văn bản |
| `size` | `float64` | Diện tích bất động sản, m² |
| `rooms` | `float64` | Số phòng |
| `toilets` | `float64` | Số nhà vệ sinh |
| `floors` | `float64` | Số tầng |
| `direction` | `float64` | Mã hướng bất động sản |
| `property_legal_document` | `float64` | Mã loại giấy tờ pháp lý |
| `furnishing_sell` | `float64` | Mã tình trạng nội thất |
| `ward_name` | `object` | Tên phường/xã |
| `area_name` | `object` | Tên quận/huyện/khu vực |
| `region_name` | `object` | Tên tỉnh/thành phố |
| `ma_danh_muc_tai` | `int64` | Mã danh mục theo nguồn |
| `ma_vung_tai` | `int64` | Mã vùng theo nguồn |
| `thoi_diem_tai` | `object` | Thời điểm dữ liệu được ghi nhận tại nguồn |

## 2. `thu_nhap_binh_quan.xlsx` — Thu nhập bình quân đầu người

**Sheet:** `V14.30`. Bỏ 4 dòng đầu; dữ liệu gồm 63 địa phương. Chỉ tiêu là sơ bộ năm 2025, nhóm “Bình quân chung”.

| Cột | Kiểu dữ liệu | Ý nghĩa/Đơn vị |
|---|---|---|
| `Địa phương` | `object` | Tên tỉnh/thành phố |
| `Bình quân chung` | `float64` | Nghìn đồng/người/tháng, giá hiện hành |

## 3. `dan_so_mat_do.xlsx` — Diện tích, dân số và mật độ dân số

**Sheet:** `V02.01`. Bỏ 4 dòng đầu; dữ liệu gồm 63 địa phương. Số liệu năm 2025.

| Cột | Kiểu dữ liệu | Ý nghĩa/Đơn vị |
|---|---|---|
| `Địa phương` | `object` | Tên tỉnh/thành phố |
| `Diện tích` | `float64` | Diện tích tỉnh, km² |
| `Dân số trung bình` | `float64` | Dân số trung bình, nghìn người |
| `Mật độ dân số (Người/km2)` | `int64` | Mật độ dân số, người/km² |

## 4. `vung_kinh_te.csv` — Bảng tra tỉnh/thành và vùng kinh tế

**Quy mô:** 63 dòng × 2 cột; 63 tỉnh/thành phân biệt, thuộc 6 vùng kinh tế.

| Cột | Kiểu dữ liệu | Ý nghĩa/Đơn vị |
|---|---|---|
| `ten_tinh` | `object` | Tên tỉnh/thành phố dùng để tạo khóa ghép |
| `vung_kinh_te` | `object` | Tên vùng kinh tế |

## 5. `tin_da_ghep.pkl` — Bảng tin rao sau khi nạp và ghép

**Quy mô:** 32.795 dòng × 14 cột. Bảng được tạo bởi `nap_du_lieu()` từ JSON và hai tệp Excel. Khóa `khoa_tinh` được sinh từ `ten_tinh`; các bảng thống kê được ghép trái theo khóa này.

| Cột | Kiểu dữ liệu | Ý nghĩa/Đơn vị | Ghi chú |
|---|---|---|---|
| `ma_tin` | `int64` | Mã định danh tin rao | Nguồn: JSON `ad_id`; có 31 dòng dư theo mã tin |
| `thoi_diem_dang` | `int64` | Thời điểm đăng tin, Unix timestamp mili-giây | Nguồn: JSON `list_time`; chưa chuyển sang datetime |
| `loai_bds` | `object` | Loại bất động sản | Nguồn: JSON `category_name`; có 3 nhãn: Căn hộ/Chung cư, Nhà ở, Đất |
| `gia_dong` | `int64` | Giá rao bán, đồng (VND) | Nguồn: JSON `price` |
| `dien_tich_m2` | `float64` | Diện tích bất động sản, m² | Nguồn: JSON `size`; thiếu 320 dòng |
| `so_phong` | `float64` | Số phòng | Nguồn: JSON `rooms`; thiếu 10.637 dòng; kiểu float do có giá trị thiếu |
| `phuong_xa` | `object` | Tên phường/xã | Nguồn: JSON `ward_name` |
| `quan_huyen` | `object` | Tên quận/huyện/khu vực | Nguồn: JSON `area_name` |
| `ten_tinh` | `object` | Tên tỉnh/thành hiển thị | Nguồn: JSON `region_name` |
| `khoa_tinh` | `object` | Khóa kỹ thuật ghép tỉnh, không có đơn vị | Sinh từ `ten_tinh` trong `nap.py`; chữ thường, bỏ dấu và ký tự thừa, có áp dụng bí danh |
| `thu_nhap_nghin_dong_thang` | `float64` | Nghìn đồng/người/tháng | Nguồn: Excel thu nhập |
| `dien_tich_km2` | `float64` | Diện tích tỉnh, km² | Nguồn: Excel dân số |
| `dan_so_nghin_nguoi` | `float64` | Dân số trung bình, nghìn người | Nguồn: Excel dân số |
| `mat_do_nguoi_km2` | `int64` | Mật độ dân số, người/km² | Nguồn: Excel dân số |

## 6. `tin_sach.pkl` — Bảng tin rao sau khi làm sạch

**Quy mô:** 31.855 dòng × 14 cột trong kết quả làm sạch được cung cấp. Bảng giữ schema 14 cột của `tin_da_ghep.pkl`; các thay đổi kiểu và quy tắc làm sạch được thể hiện dưới đây.

| Cột | Kiểu dữ liệu | Ý nghĩa/Đơn vị | Ghi chú |
|---|---|---|---|
| `ma_tin` | `int64` | Mã định danh tin rao | |
| `thoi_diem_dang` | `datetime64[us, UTC]` | Thời điểm đăng tin, UTC | Chuyển từ Unix timestamp mili-giây sang datetime UTC |
| `loai_bds` | `object` | Loại bất động sản | Chuẩn hóa theo ba nhãn trong `cau_hinh.yaml`; nhãn không nhận diện được được giữ nguyên |
| `gia_dong` | `int64` | Giá rao bán, đồng (VND) | Chuyển kiểu số; chỉ giữ giá lớn hơn 0 |
| `dien_tich_m2` | `float64` | Diện tích bất động sản, m² | Giá trị thiếu được giữ; giá trị không dương và vượt ngưỡng theo loại bị loại |
| `so_phong` | `Int64` | Số phòng | Giữ giá trị thiếu; kiểu số nguyên nullable |
| `phuong_xa` | `object` | Tên phường/xã | |
| `quan_huyen` | `object` | Tên quận/huyện/khu vực | |
| `ten_tinh` | `object` | Tên tỉnh/thành hiển thị | |
| `khoa_tinh` | `object` | Khóa kỹ thuật ghép tỉnh, không có đơn vị | Giữ khóa đã tạo ở khâu nạp |
| `thu_nhap_nghin_dong_thang` | `float64` | Nghìn đồng/người/tháng | |
| `dien_tich_km2` | `float64` | Diện tích tỉnh, km² | |
| `dan_so_nghin_nguoi` | `float64` | Dân số trung bình, nghìn người | |
| `mat_do_nguoi_km2` | `int64` | Mật độ dân số, người/km² | |
