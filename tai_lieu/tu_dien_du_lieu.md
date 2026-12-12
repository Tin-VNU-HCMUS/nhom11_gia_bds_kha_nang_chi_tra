# Từ điển dữ liệu

## 1. Phạm vi

Tài liệu mô tả **bảng tin rao bất động sản sau khi nạp và ghép ba nguồn dữ liệu**, gồm 14 cột. Mỗi dòng tương ứng một tin rao; sau bước làm sạch, mỗi `ma_tin` hợp lệ chỉ còn một dòng.

| Nguồn | Nội dung | Quy mô trong tệp nguồn |
|---|---|---:|
| `nha_tot_bds_63_tinh.json` | Tin rao Nhà Tốt | 32.795 dòng, 20 trường |
| `thu_nhap_binh_quan.xlsx` | Thu nhập bình quân đầu người tháng, sơ bộ năm 2025 | 63 tỉnh/thành |
| `dan_so_mat_do.xlsx` | Diện tích, dân số trung bình và mật độ dân số năm 2025 | 63 tỉnh/thành |

Tệp JSON có 20 trường, nhưng `cau_hinh.yaml` chỉ giữ 9 trường cần thiết. Hai tệp Excel bỏ 4 dòng đầu, sau đó lấy 63 dòng dữ liệu. Ba nguồn được ghép theo khóa tỉnh đã chuẩn hóa `khoa_tinh`; phép ghép trái giữ nguyên 32.795 dòng tin rao.

## 2. Danh mục 14 cột

| Tên cột | Ý nghĩa / nguồn | Kiểu dữ liệu sau xử lý | Đơn vị | Miền giá trị, thiếu và ghi chú |
|---|---|---|---|---|
| `ma_tin` | Mã định danh tin rao; từ `ad_id` | Số nguyên | — | 32.795 giá trị, không thiếu; khoảng quan sát 78.071.922–180.415.931. Có 31 dòng dư theo mã tin trước khi khử trùng. |
| `thoi_diem_dang` | Thời điểm đăng tin; từ `list_time` | `datetime` UTC | Thời điểm | Nguồn lưu Unix timestamp mili-giây. Khoảng quan sát: 29/09/2026–28/11/2026 (UTC); không thiếu. |
| `loai_bds` | Loại bất động sản; từ `category_name` | Văn bản / danh mục | — | Ba giá trị: `Căn hộ/Chung cư`, `Nhà ở`, `Đất`; không thiếu trong tệp nguồn. Nhãn được chuẩn hóa theo cấu hình. |
| `gia_dong` | Giá rao bán; từ `price` | Số | Đồng (VND) | Quan sát: 1.360.000–561.600.000.000; không thiếu trong tệp nguồn. Cấu hình yêu cầu giá lớn hơn 0. |
| `dien_tich_m2` | Diện tích bất động sản; từ `size` | Số | m² | 320 giá trị thiếu; giá trị quan sát không thiếu: 0,3–1.200.000. Thiếu được giữ nguyên; giá trị không dương và diện tích vượt ngưỡng cấu hình bị loại. |
| `so_phong` | Số phòng được khai báo trong tin; từ `rooms` | `Int64` (số nguyên cho phép thiếu) | Phòng | 10.637 giá trị thiếu; giá trị quan sát: 1–11. Không điền giá trị thiếu. |
| `phuong_xa` | Tên phường/xã; từ `ward_name` | Văn bản | — | Tên địa bàn theo dữ liệu Nhà Tốt; không thiếu trong tệp nguồn. Không có danh mục chuẩn hóa riêng trong cấu hình TV2. |
| `quan_huyen` | Tên khu vực/quận/huyện; từ `area_name` | Văn bản | — | Nhãn địa bàn theo dữ liệu Nhà Tốt; không thiếu trong tệp nguồn. Giữ theo nguồn. |
| `ten_tinh` | Tên tỉnh/thành; từ `region_name` | Văn bản | — | Có 56 nhãn địa phương phân biệt trong tệp tin rao; không thiếu. Dùng để tạo `khoa_tinh`. |
| `khoa_tinh` | Khóa tỉnh được tạo từ `ten_tinh` để ghép các nguồn | Văn bản | — | Chữ thường, bỏ dấu, bỏ khoảng trắng/ký tự không phải chữ-số; áp dụng bảng bí danh trong cấu hình. Ví dụ khóa không dấu như `tphochiminh`. |
| `thu_nhap_nghin_dong_thang` | Thu nhập bình quân đầu người một tháng; từ tệp Excel thu nhập, cột “Bình quân chung” | Số | Nghìn đồng/người/tháng | Năm 2025, sơ bộ; 63/63 địa phương có giá trị. Quan sát: 2.552,32–9.393,98. |
| `dien_tich_km2` | Diện tích theo địa phương; từ tệp Excel dân số | Số | km² | Năm 2025; 63/63 địa phương có giá trị. Quan sát: 822,71–16.486,50. |
| `dan_so_nghin_nguoi` | Dân số trung bình; từ tệp Excel dân số | Số | Nghìn người | Năm 2025; 63/63 địa phương có giá trị. Quan sát: 331,50–9.690,83. |
| `mat_do_nguoi_km2` | Mật độ dân số; từ tệp Excel dân số | Số | Người/km² | Năm 2025; 63/63 địa phương có giá trị. Quan sát: 55–4.625. |

## 3. Quy tắc xử lý liên quan đến các cột

- **Giá trị thiếu:** `dien_tich_m2` và `so_phong` được giữ nguyên; không tự điền 0 hay giá trị ước lượng. Khi tính đơn giá, tin thiếu diện tích không có đơn giá hợp lệ.
- **Bản ghi trùng:** dùng `ma_tin` làm khóa; giữ tin có `thoi_diem_dang` mới nhất. Nếu thời điểm bằng nhau, giữ dòng xuất hiện sau trong nguồn.
- **Kiểu dữ liệu:** `thoi_diem_dang` được chuyển từ Unix mili-giây sang datetime UTC; `so_phong` chuyển sang `Int64`; `gia_dong` và `dien_tich_m2` được chuyển kiểu số.
- **Danh mục:** `loai_bds` được chuẩn hóa theo ba nhãn trong `cau_hinh.yaml`. Nhãn không nhận diện được được giữ nguyên.
- **Ngưỡng cấu hình:** `gia_dong > 0`, `dien_tich_m2 > 0`; diện tích tối đa theo loại lần lượt là 179,2 m² (Căn hộ/Chung cư), 642,116 m² (Nhà ở), 16.988,98 m² (Đất). Đơn giá được tính bằng `gia_dong / dien_tich_m2 / 1.000.000` và lọc trong khoảng 0,5214981818–383,89614035 triệu đồng/m². Đây là ngưỡng lọc do nhóm cấu hình, không phải giới hạn tự nhiên của bất động sản.

## 4. Ghi chú về ghép dữ liệu

- `ten_tinh` là tên hiển thị lấy từ tin rao; `khoa_tinh` là khóa kỹ thuật dùng để ghép với hai bảng thống kê.
- Hai bảng Excel có 63 địa phương, trong khi tệp tin rao có 56 nhãn tỉnh/thành. Vì vậy, một số địa phương có thống kê nhưng không có tin rao; phép ghép trái không tự tạo thêm tin rao cho các địa phương đó.
- Giá trị thiếu do không khớp khóa sau phép ghép (nếu có) khác với giá trị thiếu vốn có trong nguồn. Không tự thay các giá trị này bằng 0.
- `date`, `category`, `price_string`, `toilets`, `floors`, `direction`, `property_legal_document`, `furnishing_sell`, `ma_danh_muc_tai`, `ma_vung_tai` và `thoi_diem_tai` là các trường khác trong JSON gốc nhưng không nằm trong 9 trường được cấu hình giữ lại.

## 5. Nguồn và cách xây dựng

- Tin rao: [Nhà Tốt / Chợ Tốt](https://gateway.chotot.com/v1/public/ad-listing), tệp `nha_tot_bds_63_tinh.json`.
- Thu nhập và dân số: [Tổng cục Thống kê](https://www.nso.gov.vn/), hai tệp Excel năm 2025 đã nêu ở mục 1.
- Tên trường, kiểu, đơn vị, miền giá trị và quy ước giá trị thiếu được trình bày theo hướng dẫn lập data dictionary của [Smithsonian](https://library.si.edu/sites/default/files/datadictionaries_20210609.pdf) và [data.gouv.fr](https://recherche.data.gouv.fr/en/guide/readme-template).

**Lưu ý:** miền giá trị quan sát được sẽ thay đổi khi cập nhật dữ liệu nguồn. Khi thay tệp nguồn hoặc `cau_hinh.yaml`, cần chạy lại khâu khảo sát và cập nhật từ điển này. Tệp dữ liệu thô trong `data/raw/` được giữ nguyên, không chỉnh sửa thủ công.
