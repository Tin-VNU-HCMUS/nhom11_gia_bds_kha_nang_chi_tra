# Từ điển dữ liệu

## 1. `nha_tot_bds_63_tinh.json` — Tin rao bất động sản

**Quy mô:** 32.795 dòng × 20 cột. Dữ liệu được ghi nhận tại `2026-11-28T06:21:33+00:00`.

| Cột | Kiểu dữ liệu | Ý nghĩa | Đơn vị | Miền giá trị |
|---|---|---|---|---|
| `ad_id` | `int64` | Mã định danh tin rao do nguồn cấp | Không có | 78,071,922–180,415,931; 32,764 mã phân biệt trong 32,795 dòng (có mã trùng) |
| `list_time` | `int64` | Thời điểm đăng tin, Unix timestamp | Mili-giây kể từ Unix epoch | 1,790,694,069,000–1,795,847,595,000 ms (2026-09-29 15:01:09 đến 2026-11-28 06:33:15 UTC) |
| `date` | `object` | Thời gian đăng được nguồn hiển thị dưới dạng tương đối | Không cố định; phút, giờ, ngày, tuần hoặc tháng | 99 nhãn chuỗi thời gian tương đối theo nguồn (giây, phút, giờ, ngày, tuần hoặc tháng trước) |
| `category` | `int64` | Mã loại bất động sản | Mã danh mục | {1010, 1020, 1040} |
| `category_name` | `object` | Tên loại bất động sản | Không có | {Căn hộ/Chung cư, Nhà ở, Đất} |
| `price` | `int64` | Giá rao bán | Đồng (VND) | 1,360,000–561,600,000,000 VND; các giá trị quan sát đều dương |
| `price_string` | `object` | Giá rao bán ở dạng văn bản hiển thị | Chuỗi biểu diễn giá; thường có đơn vị triệu hoặc tỷ đồng | 2,066 chuỗi giá hiển thị phân biệt theo định dạng của nguồn |
| `size` | `float64` | Diện tích bất động sản được rao bán | m² | 0.3–1,200,000 m²; 320 giá trị thiếu |
| `rooms` | `float64` | Số phòng được khai báo | Phòng | 1–11 phòng; 10,637 giá trị thiếu |
| `toilets` | `float64` | Số nhà vệ sinh được khai báo | Nhà vệ sinh | 1–7 nhà vệ sinh; 17,194 giá trị thiếu |
| `floors` | `float64` | Số tầng được khai báo | Tầng | 0–120 tầng; 21,297 giá trị thiếu |
| `direction` | `float64` | Mã hướng bất động sản | Mã danh mục | {1, 2, 3, 4, 5, 6, 7, 8}; 23,554 giá trị thiếu |
| `property_legal_document` | `float64` | Mã loại giấy tờ pháp lý | Mã danh mục | {1, 2, 4, 5, 6}; 10,007 giá trị thiếu |
| `furnishing_sell` | `float64` | Mã tình trạng nội thất khi bán | Mã danh mục | {1, 2, 3, 4}; 19,870 giá trị thiếu |
| `ward_name` | `object` | Tên phường/xã của bất động sản | Không có | 1,936 nhãn; có 6 chuỗi rỗng và nhãn “Không có Xã/Phường” |
| `area_name` | `object` | Tên quận/huyện/thị xã/thành phố hoặc khu vực theo nguồn | Không có | 436 nhãn tên khu vực theo dữ liệu nguồn |
| `region_name` | `object` | Tên tỉnh/thành phố của tin rao | Không có | 56 tên tỉnh/thành phố có tin rao |
| `ma_danh_muc_tai` | `int64` | Mã danh mục được lưu tại thời điểm tải | Mã danh mục | {1010, 1020, 1040} |
| `ma_vung_tai` | `int64` | Mã vùng do nguồn lưu tại thời điểm tải | Mã danh mục | 56 mã nguyên trong khoảng 1,001–13,000 (các mã không liên tục) |
| `thoi_diem_tai` | `object` | Thời điểm ghi nhận dữ liệu tại nguồn | Chuỗi thời gian ISO 8601, có múi giờ | Một giá trị duy nhất: 2026-11-28T06:21:33+00:00 |

## 2. `thu_nhap_binh_quan.xlsx` — Thu nhập bình quân đầu người

**Sheet:** `V14.30`. Bỏ 4 dòng đầu; dữ liệu gồm 63 địa phương. Chỉ tiêu là **sơ bộ năm 2025**, nhóm `Bình quân chung`, theo giá hiện hành.

| Cột | Kiểu dữ liệu | Ý nghĩa | Đơn vị | Miền giá trị |
|---|---|---|---|---|
| `Địa phương` | `object` | Tên tỉnh/thành phố | Không có | 63 tên tỉnh/thành phố trong sheet (giữ cách ghi của nguồn) |
| `Bình quân chung` | `float64` | Thu nhập bình quân đầu người một tháng, nhóm bình quân chung | Nghìn đồng/người/tháng | 2,552.32–9,393.98 nghìn đồng/người/tháng; 63 giá trị, không thiếu |

## 3. `dan_so_mat_do.xlsx` — Diện tích, dân số và mật độ dân số

**Sheet:** `V02.01`. Bỏ 4 dòng đầu; dữ liệu gồm 63 địa phương. Số liệu năm 2025.

| Cột | Kiểu dữ liệu | Ý nghĩa | Đơn vị | Miền giá trị |
|---|---|---|---|---|
| `Địa phương` | `object` | Tên tỉnh/thành phố | Không có | 63 tên tỉnh/thành phố trong sheet |
| `Diện tích` | `float64` | Diện tích tự nhiên của tỉnh/thành phố | km² | 822.71–16,486.50 km²; 63 giá trị, không thiếu |
| `Dân số trung bình` | `float64` | Dân số trung bình | Nghìn người | 331.50–9,690.83 nghìn người; 63 giá trị, không thiếu |
| `Mật độ dân số (Người/km2)` | `int64` | Số người trung bình trên một đơn vị diện tích | Người/km² | 55–4,625 người/km²; 63 giá trị, không thiếu |

## 4. `vung_kinh_te.csv` — Bảng tra tỉnh/thành và vùng kinh tế

**Quy mô:** 63 dòng × 2 cột; 63 tỉnh/thành phân biệt, thuộc 6 vùng kinh tế.

| Cột | Kiểu dữ liệu | Ý nghĩa | Đơn vị | Miền giá trị |
|---|---|---|---|---|
| `ten_tinh` | `object` | Tên tỉnh/thành phố dùng để đối chiếu với dữ liệu tin rao và bảng thống kê | Không có | 63 tên tỉnh/thành phố phân biệt |
| `vung_kinh_te` | `object` | Vùng kinh tế của tỉnh/thành phố | Không có | {Đồng bằng sông Hồng, Trung du và miền núi phía Bắc, Bắc Trung Bộ và Duyên hải miền Trung, Tây Nguyên, Đông Nam Bộ, Đồng bằng sông Cửu Long} |

## 5. `tin_da_ghep.pkl` — Bảng tin rao sau khi nạp và ghép

**Quy mô:** 32.795 dòng × 14 cột. Bảng được tạo từ JSON và hai tệp Excel. Các bảng thống kê cấp tỉnh được ghép trái theo `khoa_tinh`; vì vậy dữ liệu thống kê được lặp lại trên các tin thuộc cùng tỉnh.

| Cột | Kiểu dữ liệu | Ý nghĩa | Đơn vị | Miền giá trị |
|---|---|---|---|---|
| `ma_tin` | `int64` | Mã định danh tin rao, lấy từ `ad_id` | Không có | 78,071,922–180,415,931; 32,764 mã phân biệt trong 32,795 dòng (có mã trùng) |
| `thoi_diem_dang` | `int64` | Thời điểm đăng tin, lấy từ `list_time` | Mili-giây kể từ Unix epoch | 1,790,694,069,000–1,795,847,595,000 ms (2026-09-29 15:01:09 đến 2026-11-28 06:33:15 UTC) |
| `loai_bds` | `object` | Loại bất động sản, lấy từ `category_name` | Không có | {Căn hộ/Chung cư, Nhà ở, Đất} |
| `gia_dong` | `int64` | Giá rao bán, lấy từ `price` | Đồng (VND) | 1,360,000–561,600,000,000 VND; các giá trị quan sát đều dương |
| `dien_tich_m2` | `float64` | Diện tích bất động sản, lấy từ `size` | m² | 0.3–1,200,000 m²; 320 giá trị thiếu |
| `so_phong` | `float64` | Số phòng, lấy từ `rooms` | Phòng | 1–11 phòng; 10,637 giá trị thiếu |
| `phuong_xa` | `object` | Tên phường/xã của bất động sản | Không có | 1,936 nhãn theo nguồn; có 6 chuỗi rỗng |
| `quan_huyen` | `object` | Tên quận/huyện/khu vực của bất động sản | Không có | 436 nhãn tên khu vực theo dữ liệu nguồn |
| `ten_tinh` | `object` | Tên tỉnh/thành hiển thị trên tin rao | Không có | 56 tên tỉnh/thành phố xuất hiện trong dữ liệu tin rao |
| `khoa_tinh` | `object` | Khóa kỹ thuật dùng để ghép dữ liệu theo tỉnh/thành | Không có | 56 khóa phân biệt; chữ thường không dấu, chỉ gồm ký tự a–z và chữ số 0–9 |
| `thu_nhap_nghin_dong_thang` | `float64` | Thu nhập bình quân đầu người một tháng của tỉnh | Nghìn đồng/người/tháng | 3,052.08–9,393.98 nghìn đồng/người/tháng (56 tỉnh có tin rao) |
| `dien_tich_km2` | `float64` | Diện tích tự nhiên của tỉnh | km² | 822.71–16,486.50 km² (56 tỉnh có tin rao) |
| `dan_so_nghin_nguoi` | `float64` | Dân số trung bình của tỉnh | Nghìn người | 612.52–9,690.83 nghìn người (56 tỉnh có tin rao) |
| `mat_do_nguoi_km2` | `int64` | Mật độ dân số của tỉnh | Người/km² | 63–4,625 người/km² (56 tỉnh có tin rao) |

## 6. `tin_sach.pkl` — Bảng tin rao sau khi làm sạch

**Quy mô:** 31.855 dòng × 14 cột trong kết quả được cung cấp. Giữ nguyên lược đồ 14 cột của `tin_da_ghep.pkl`; kiểu dữ liệu và miền hợp lệ thay đổi theo các quy tắc làm sạch.

| Cột | Kiểu dữ liệu | Ý nghĩa | Đơn vị | Miền giá trị |
|---|---|---|---|---|
| `ma_tin` | `int64` | Mã định danh tin rao | Không có | Số nguyên dương, duy nhất sau loại trùng; thuộc khoảng mã nguồn 78,071,922–180,415,931 |
| `thoi_diem_dang` | `datetime64[us, UTC]` | Thời điểm đăng tin đã chuyển từ Unix timestamp | Ngày giờ UTC | Ngày giờ UTC; nằm trong khoảng dữ liệu nguồn 2026-09-29 15:01:09 đến 2026-11-28 06:33:15 UTC |
| `loai_bds` | `object` | Loại bất động sản sau chuẩn hóa nhãn | Không có | {Căn hộ/Chung cư, Nhà ở, Đất} sau chuẩn hóa nhãn |
| `gia_dong` | `int64` | Giá rao bán sau chuyển kiểu và lọc giá không hợp lệ | Đồng (VND) | Số nguyên dương theo ngưỡng cấu hình; nếu có diện tích thì đơn giá phải thuộc khoảng cấu hình `don_gia_trieu_m2` |
| `dien_tich_m2` | `float64` | Diện tích bất động sản sau lọc | m² | Có thể thiếu; nếu có giá trị thì lớn hơn `dien_tich_m2.toi_thieu_lon_hon` và không vượt ngưỡng tối đa theo `loai_bds` trong cấu hình |
| `so_phong` | `Int64` | Số phòng, dùng kiểu số nguyên nullable | Phòng | Số nguyên từ 1–11 hoặc thiếu (`<NA>`); giá trị không nguyên được chuyển thành thiếu |
| `phuong_xa` | `object` | Tên phường/xã của bất động sản | Không có | Tập con các nhãn phường/xã của nguồn (tối đa 1,936 nhãn); chuỗi rỗng có thể được giữ |
| `quan_huyen` | `object` | Tên quận/huyện/khu vực của bất động sản | Không có | Tập con 436 nhãn tên khu vực theo dữ liệu nguồn |
| `ten_tinh` | `object` | Tên tỉnh/thành hiển thị | Không có | Tập con của 56 tên tỉnh/thành phố trong dữ liệu tin rao |
| `khoa_tinh` | `object` | Khóa kỹ thuật ghép tỉnh đã tạo ở khâu nạp | Không có | Khóa chữ thường không dấu, chỉ gồm ký tự a–z và chữ số 0–9; dùng đối chiếu tỉnh/thành |
| `thu_nhap_nghin_dong_thang` | `float64` | Thu nhập bình quân đầu người một tháng của tỉnh | Nghìn đồng/người/tháng | Nằm trong khoảng nguồn ghép 3,052.08–9,393.98 nghìn đồng/người/tháng (56 tỉnh có tin rao) |
| `dien_tich_km2` | `float64` | Diện tích tự nhiên của tỉnh | km² | Nằm trong khoảng nguồn ghép 822.71–16,486.50 km² (56 tỉnh có tin rao) |
| `dan_so_nghin_nguoi` | `float64` | Dân số trung bình của tỉnh | Nghìn người | Nằm trong khoảng nguồn ghép 612.52–9,690.83 nghìn người (56 tỉnh có tin rao) |
| `mat_do_nguoi_km2` | `int64` | Mật độ dân số của tỉnh | Người/km² | Nằm trong khoảng nguồn ghép 63–4,625 người/km² (56 tỉnh có tin rao) |