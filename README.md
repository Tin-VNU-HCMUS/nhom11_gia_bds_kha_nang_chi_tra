<div align="center">

# Phân tích chênh lệch đơn giá bất động sản và khả năng chi trả theo thu nhập tại các tỉnh/thành phố Việt Nam

</div>


<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/pandas-Data%20Wrangling-150458?style=flat&logo=pandas&logoColor=white" alt="pandas">
  <img src="https://img.shields.io/badge/NumPy-Vectorized-013243?style=flat&logo=numpy&logoColor=white" alt="NumPy">
  <img src="https://img.shields.io/badge/Matplotlib-Visualization-11557C?style=flat" alt="Matplotlib">
  <img src="https://img.shields.io/badge/pytest-Testing-0A9EDC?style=flat&logo=pytest&logoColor=white" alt="pytest">
  <img src="https://img.shields.io/badge/Dataset-Nh%C3%A0%20T%E1%BB%91t%20%2B%20Th%E1%BB%91ng%20k%C3%AA%20t%E1%BB%89nh-0056D2?style=flat" alt="Dataset">
  <img src="https://img.shields.io/badge/status-Completed%20(Phase%204)-brightgreen" alt="Status">
</p>

<p align="center">
  <b>Đồ án cuối kỳ MTH10605 · Python cho Khoa học Dữ liệu</b><br>
  Khoa Toán — Tin học, Trường Đại học Khoa học Tự nhiên, ĐHQG-HCM · Nhóm 11 · Hướng đề tài 3.3 (số liệu hành chính theo đơn vị địa lý)
</p>

Chương trình phân tích tin rao bán bất động sản trên Nhà Tốt, đối chiếu với thu nhập bình quân đầu người và mật độ dân số cấp tỉnh. Chương trình được tổ chức bằng lớp và chạy lại được bằng một lệnh: từ một tệp JSON tin rao và hai tệp Excel thống kê, qua khâu nạp, hợp nhất, làm sạch, tổng hợp, đến bảng kết quả, biểu đồ và tệp tóm tắt `tom_tat.json`.

Mục tiêu của đồ án nhóm em là xây dựng **một quy trình phân tích hoàn chỉnh, tổng quát cho lược đồ cột**, không phải lời giải riêng cho một bộ dữ liệu. Mọi giá trị riêng của dữ liệu (tên tệp, số dòng tiêu đề, ngưỡng lọc, bảng bí danh tên tỉnh, quy tắc chuẩn hoá) nằm trong `cau_hinh.yaml`.

## Cau hoi phan tich

> **Câu hỏi trung tâm:**
> *Trên thị trường bất động sản Việt Nam hiện nay, người dân tại từng vùng kinh tế cần trung bình bao nhiêu năm thu nhập để mua một bất động sản tiêu chuẩn 60 m², và đơn giá nhà đất trung vị (triệu đồng/m²) cùng mật độ tin rao bán (số tin trên 100.000 dân) chênh bao nhiêu lần giữa các khu vực, cũng như tương quan ở mức nào với thu nhập bình quân đầu người và mật độ dân số cấp tỉnh?*

### Câu hỏi phụ

| # | Câu hỏi | Đầu ra |
|---|---|---|
| Q1 | Số năm thu nhập cần để mua bất động sản 60 m² ở từng vùng kinh tế | Biểu đồ cột ngang |
| Q2 | Đơn giá trung vị (triệu đồng/m²) chênh nhau bao nhiêu lần giữa vùng cao nhất và thấp nhất | Biểu đồ hộp theo vùng, bảng tỷ số |
| Q3 | Mật độ tin rao (số tin trên 100.000 dân) chênh bao nhiêu lần giữa các vùng | Bảng tổng hợp theo vùng (`b2_tong_hop_theo_vung.csv`), bảng tỷ số trong `tom_tat.json` |
| Q4 | Đơn giá trung vị tương quan thế nào với thu nhập bình quân đầu người cấp tỉnh | Biểu đồ tán xạ, hệ số Pearson và Spearman |
| Q5 | Mật độ tin rao tương quan thế nào với mật độ dân số cấp tỉnh | Biểu đồ tán xạ (thang log ghi rõ), hệ số Pearson và Spearman |

### Phạm vi

Đồ án thuộc loại **phân tích mô tả**. Tương quan được báo cáo bằng hệ số, không kèm kiểm định. Các nội dung sau nằm ngoài phạm vi: huấn luyện mô hình dự báo, phân loại, gom cụm, suy luận thống kê (kiểm định, khoảng tin cậy, bootstrap), triển khai và giao diện web.

## Nguon du lieu

Hai nguồn độc lập, ghép với nhau theo khoá tên tỉnh bằng `merge` (không phải `concat`):

**Nguồn 1: tin rao bán bất động sản**

| Tệp | Nội dung | Khoá ghép |
|---|---|---|
| `nha_tot_bds_63_tinh.json` | Tin rao bán nhà ở, căn hộ, đất trên Nhà Tốt: giá, diện tích, loại, địa chỉ, thời điểm đăng | `ten_tinh` (cột gốc `region_name`) |

- **Nguồn và giấy phép:** https://gateway.chotot.com/v1/public/ad-listing

**Nguồn 2: số liệu thống kê theo tỉnh/thành phố (năm 2025)**

| Tệp | Nội dung | Khoá ghép |
|---|---|---|
| `thu_nhap_binh_quan.xlsx` | Thu nhập bình quân đầu người một tháng, giá hiện hành, sơ bộ 2025 (nghìn đồng) | tên tỉnh (cột đầu) |
| `dan_so_mat_do.xlsx` | Diện tích (km²), dân số trung bình (nghìn người), mật độ dân số (người/km²) | tên tỉnh (cột đầu) |

- **Nguồn và giấy phép:** https://www.nso.gov.vn/

**Bảng tra cứu ngoài** (đặt ở `data/external/`): `vung_kinh_te.csv`, ánh xạ 63 tỉnh/thành sang 6 vùng kinh tế. Nguồn tham chiếu phân vùng: https://thuvienphapluat.vn/chinh-sach-phap-luat-moi/vn/ho-tro-phap-luat/tu-van-phap-luat/80739/cap-nhat-danh-sach-63-tinh-thanh-theo-06-vung-kinh-te-xa-hoi-cua-viet-nam-tai-nghi-quyet-81

### Đối chiếu điều kiện dữ liệu (mục 3.11 của đề)

| Điều kiện | Bằng chứng |
|---|---|
| Từ hai nguồn hợp nhất bằng mã | Bảng tin rao ghép cột thu nhập và dân số theo `khoa_tinh` (lược đồ khác nhau, khoá chung là tên tỉnh; thiếu nguồn 2 thì không tính được số năm thu nhập và mật độ tin) |
| Có tệp từ 5 MB hoặc API phân trang | `nha_tot_bds_63_tinh.json`, khoảng 16 MB |
| Từ 20.000 dòng sau hợp nhất | 32.795 dòng sau khi ghép (nạp xong, trước khi làm sạch) |
| Ít nhất ba trong bốn khuyết tật | Đủ bốn: giá trị thiếu (`size`, `rooms`), bản ghi trùng (`ad_id`), kiểu sai (`list_time` dạng mili-giây, tiêu đề Excel gộp ô), danh mục chưa chuẩn hoá (tên tỉnh, loại bất động sản). Xem mục *Quyet dinh lam sach du lieu* |
| Có cột ngày giờ, giấy phép cho phép học tập | Cột `list_time` (thời điểm đăng tin, từ 29/09/2026 đến 28/11/2026); giấy phép: dữ liệu công bố công khai trên Nhà Tốt (`gateway.chotot.com`) và Cục Thống kê (`nso.gov.vn`), phục vụ mục đích học tập, nghiên cứu học thuật và không chứa thông tin định danh cá nhân (PII) |

## Cach chay

### 1. Tải kho và dựng môi trường

```powershell
git clone https://github.com/Tin-VNU-HCMUS/nhom11_gia_bds_kha_nang_chi_tra.git
cd nhom11_gia_bds_kha_nang_chi_tra

python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Trên Linux hoặc macOS, kích hoạt môi trường bằng `source .venv/bin/activate`.

### 2. Dữ liệu đầu vào

Dữ liệu đầu vào đã được lưu sẵn trong kho GitHub.

| Thư mục | Tệp | Nội dung |
|---|---|---|
| `data/raw/` | `nha_tot_bds_63_tinh.json` | Tin rao bán nhà ở, căn hộ và đất trên Nhà Tốt, gồm giá bán, diện tích, địa điểm và thời điểm đăng tin. |
| `data/raw/` | `thu_nhap_binh_quan.xlsx` | Thu nhập bình quân đầu người mỗi tháng theo tỉnh, thành phố (nghìn đồng/người/tháng). |
| `data/raw/` | `dan_so_mat_do.xlsx` | Diện tích (km²), dân số trung bình (nghìn người) và mật độ dân số (người/km²) theo tỉnh, thành phố. |
| `data/external/` | `vung_kinh_te.csv` | Bảng phân loại 63 tỉnh, thành phố theo 6 vùng kinh tế. |

### 3. Chạy chương trình

```powershell
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

Chạy riêng từng giai đoạn:

```powershell
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do
```

Mỗi giai đoạn hoàn tất in ra một dòng dạng `[xong] nap` và ghi chi tiết vào `ket_qua/nhat_ky.log`. Chương trình không cần kết nối mạng sau khi đã có dữ liệu trong `data/raw/` và `data/external/`.

### 4. Kiểm thử

```powershell
pytest -q
```

Kiểm thử không cần mạng và không cần tệp nào trong `data/`; dữ liệu mẫu nằm trong `tests/du_lieu_mau/`.

## Cau truc thu muc

```text
nhom11_gia_bds_kha_nang_chi_tra/
├── README.md
├── PHAN_CONG.md              # bảng phân công và số commit từng thành viên
├── requirements.txt          # phụ thuộc, ghim phiên bản chính xác
├── cau_hinh.yaml             # mọi đường dẫn và tham số
├── chay.py                   # điểm vào duy nhất của chương trình
├── .gitignore
├── data/
│   ├── raw/                  # dữ liệu gốc, chỉ đọc
│   ├── external/             # bảng tra cứu từ nguồn ngoài (vùng kinh tế)
│   ├── interim/              # dữ liệu trung gian, sinh ra từ mã
│   └── processed/            # dữ liệu sạch cho khâu phân tích
├── src/
│   └── bds_chi_tra/
│       ├── __init__.py       # xuất sáu hàm công khai
│       ├── cau_hinh.py       # đọc và kiểm tra cau_hinh.yaml
│       ├── lop_co_so.py      # lớp trừu tượng, lớp dùng chung, ngoại lệ
│       ├── nap.py            # nạp và ghép nguồn dữ liệu
│       ├── lam_sach.py       # làm sạch
│       ├── phan_tich.py      # tổng hợp, trả lời câu hỏi
│       └── bieu_do.py        # vẽ biểu đồ
├── tests/
│   ├── du_lieu_mau/          # tệp nhỏ dùng cho kiểm thử, dưới 100 KB
│   ├── test_nap.py
│   ├── test_lam_sach.py
│   ├── test_phan_tich.py
│   └── test_bieu_do.py
├── notebooks/
│   └── 1.0-khao-sat-ban-dau.ipynb
├── ket_qua/                  # sinh ra từ mã
│   ├── hinh/                 # biểu đồ PNG
│   ├── bang/                 # bảng kết quả CSV
│   ├── tom_tat.json
│   └── nhat_ky.log
└── tai_lieu/
    ├── BAO_CAO.pdf
    ├── SLIDE.pdf
    └── tu_dien_du_lieu.md    # ý nghĩa, đơn vị, miền giá trị từng cột
```

### Luồng dữ liệu

Dữ liệu chảy **một chiều**: `raw` và `external` đi vào, `interim` giữ kết quả trung gian, `processed` là dữ liệu cuối cho phân tích. Mọi tệp trong `interim`, `processed` và `ket_qua` đều sinh ra từ mã; xoá sạch ba thư mục này rồi chạy lại một lệnh phải tạo lại được toàn bộ.
<h5 align="center">Luồng chạy tổng quát</h5>

```mermaid
flowchart LR
    RAW[("data/raw/")] --> NAP["nap_du_lieu<br/>(nap.py)"]
    EXT[("data/external/")] --> NAP
    NAP --> INT[("data/interim/")]
    INT --> LS["lam_sach<br/>thong_ke_lam_sach<br/>(lam_sach.py)"]
    LS --> PRO[("data/processed/")]
    PRO --> PT["tong_hop<br/>tra_loi_cau_hoi<br/>(phan_tich.py)"]
    PRO --> BD["ve_bieu_do<br/>(bieu_do.py)"]
    PT --> OUT["ket_qua/bang, tom_tat.json"]
    BD --> HINH["ket_qua/hinh"]
```

<h5 align="center">Luồng chạy chi tiết</h5>

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 700}}}%%

flowchart TB
    CFG["cau_hinh.yaml<br/>đường dẫn, ngưỡng, seed, bí danh tên tỉnh, quy tắc chuẩn hoá danh mục"]
    RAW[("data/raw/<br/>1 tệp JSON tin rao + 2 tệp Excel thống kê, chỉ đọc")]
    EXT[("data/external/<br/>bảng tra 63 tỉnh sang 6 vùng kinh tế, chỉ đọc")]

    CHAY["chay.py: điểm vào duy nhất<br/>argparse: --giai-doan, --cau-hinh<br/>điều phối giai đoạn, ghi tệp trung gian và kết quả,<br/>in dòng xong mỗi giai đoạn, ghi nhật ký"]

    subgraph GOI["src/bds_chi_tra: sáu hàm công khai (mỗi hàm tạo đối tượng của lớp rồi gọi phương thức)"]
        direction TB
        F1["nap_du_lieu<br/>(nap.py)<br/>không ghi tệp"]
        F2["lam_sach<br/>(lam_sach.py)<br/>không ghi tệp, không sửa df đầu vào"]
        F3["thong_ke_lam_sach<br/>(lam_sach.py)<br/>trả về từ điển bốn khoá"]
        F4["tong_hop<br/>(phan_tich.py)"]
        F5["tra_loi_cau_hoi<br/>(phan_tich.py)"]
        F6["ve_bieu_do<br/>(bieu_do.py)<br/>hàm duy nhất tự ghi tệp"]
    end

    INT[("data/interim/<br/>bảng tin rao đã ghép với thu nhập, dân số, vùng kinh tế")]
    PRO[("data/processed/<br/>bảng sạch cho phân tích")]
    BANG["ket_qua/bang/*.csv"]
    TOMTAT["ket_qua/tom_tat.json"]
    HINH["ket_qua/hinh/*.png<br/>từ 150 dpi"]
    LOG["ket_qua/nhat_ky.log<br/>số dòng vào, ra, bị loại, lý do"]

    CFG --> CHAY
    CHAY -.->|"gọi theo giai đoạn"| GOI

    RAW --> F1
    EXT --> F1
    F1 -->|"chay.py ghi"| INT
    INT -->|"chay.py đọc"| F2
    INT -->|"truoc"| F3
    F2 -->|"sau"| F3
    F2 -->|"chay.py ghi"| PRO
    F3 -->|"chay.py ghi"| TOMTAT

    PRO -->|"chay.py đọc"| F4
    PRO -->|"chay.py đọc"| F5
    PRO -->|"chay.py đọc"| F6
    F4 -->|"chay.py ghi"| BANG
    F5 -->|"chay.py ghi"| TOMTAT
    F6 -->|"tự ghi vào thu_muc_ra"| HINH
    F6 -->|"list[Path]"| TOMTAT

    CFG -.->|"nhom, thanh_vien, seed"| TOMTAT
    CHAY -.-> LOG
```

### Giao diện công khai

Gói `bds_chi_tra` xuất sáu hàm; mỗi hàm tạo đối tượng của lớp tương ứng rồi gọi phương thức, không chứa logic xử lý.

| Hàm | Tệp | Ghi tệp |
|---|---|---|
| `nap_du_lieu(duong_dan)` | `nap.py` | Không |
| `lam_sach(df)` | `lam_sach.py` | Không, không sửa `df` đầu vào |
| `thong_ke_lam_sach(truoc, sau)` | `lam_sach.py` | Không |
| `tong_hop(df, theo)` | `phan_tich.py` | Không |
| `tra_loi_cau_hoi(df)` | `phan_tich.py` | Không |
| `ve_bieu_do(df, thu_muc_ra)` | `bieu_do.py` | Chỉ vào `thu_muc_ra` |

## Danh sach lop

| Tên lớp | Tệp | Trách nhiệm |
|---|---|---|
| `LoiDuAn` và các lớp con (`ThieuCotError`, `DuLieuRongError`, `CauHinhError`, `NguonKhongDocDuocError`, `KhoaGhepError`) | `lop_co_so.py` | Các ngoại lệ do chương trình chủ động phát ra |
| `NguonDuLieu` (lớp trừu tượng) | `lop_co_so.py` | Quy định giao diện `doc()` chung cho mọi loại nguồn dữ liệu |
| `CauHinh` | `cau_hinh.py` | Đọc `cau_hinh.yaml`, kiểm tra các khối bắt buộc và trả về từng khối theo tên |
| `NguonJsonTinRao` | `nap.py` | Đọc tệp JSON tin rao và đổi tên cột theo hợp đồng cột |
| `NguonExcelBang` | `nap.py` | Đọc tệp Excel có nhiều dòng tiêu đề gộp ô và đặt tên cột theo cấu hình |
| `BoGhepNguon` | `nap.py` | Nhận một nguồn trái và các nguồn phải, ghép theo `khoa_tinh`, kiểm tra khoá trùng và số dòng sau ghép |
| `BoLamSach` | `lam_sach.py` | Áp dụng lần lượt các bước làm sạch trên bản sao của bảng |
| `ThongKeLamSach` | `lam_sach.py` | Giữ bốn bộ đếm của khâu làm sạch (thiếu, trùng, kiểu sai, danh mục) |
| `BangTraVung` | `phan_tich.py` | Đọc và kiểm tra bảng tra cứu 63 tỉnh/thành sang 6 vùng kinh tế từ `data/external/` |
| `PhanTichKhaNangChiTra` | `phan_tich.py` | Tính đơn giá, số năm thu nhập, mật độ tin, tỷ số giữa các vùng và hệ số tương quan |
| `NguoiVeBieuDo` | `bieu_do.py` | Dựng và lưu các biểu đồ PNG từ 150 dpi vào thư mục được chỉ định |

## Quyet dinh lam sach du lieu

Số liệu trước và sau xử lý khớp với `thong_ke_lam_sach` và `ket_qua/tom_tat.json` (`32.795` dòng thô $\rightarrow$ `31.855` dòng sạch; `gia_tri_thieu = 10.957`, `ban_ghi_trung = 31`, `kieu_sai = 54.953`, `danh_muc_chuan_hoa = 0`):

| Khuyết tật | Cách xử lý | Lý do chọn cách đó |
|---|---|---|
| Giá trị thiếu (`dien_tich_m2` thiếu khoảng 320 tin, `so_phong` thiếu hơn 10.000 tin) | Không điền giá trị giả; tin thiếu diện tích không được tính đơn giá; `so_phong` giữ nguyên vì không dùng trong câu hỏi | Đơn giá = giá / diện tích, điền diện tích sẽ suy ra đơn giá; loại cả tin vì thiếu `so_phong` làm mất dữ liệu không cần thiết |
| Bản ghi trùng (`ma_tin` lặp 31 dòng) | Giữ bản ghi có `thoi_diem_dang` mới nhất cho mỗi `ma_tin` | Một tin chỉ được đếm một lần, nếu không mật độ tin và trung vị đơn giá bị lệch |
| Kiểu dữ liệu sai (`thoi_diem_dang` là số mili-giây, `so_phong` là số thực, tiêu đề Excel gộp ô) | Đổi mili-giây sang kiểu ngày giờ, `so_phong` sang số nguyên cho phép thiếu; bỏ bốn dòng tiêu đề Excel và đặt tên cột theo cấu hình | Cần so sánh và tính theo thời gian; tiêu đề gộp ô làm pandas đọc sai tên cột |
| Danh mục chưa chuẩn hoá (tên tỉnh viết khác dấu: Hòa/Hoà, Tp/TP. Hồ Chí Minh; tên loại bất động sản) | Ghép bằng `khoa_tinh` (bỏ dấu, bỏ ký tự thừa, chữ thường, bảng bí danh trong cấu hình); tên hiển thị chuẩn lấy theo bảng thống kê | Ghép thẳng theo tên gốc làm một số tỉnh mất thu nhập và dân số mà chương trình không báo lỗi |
| Ngoại lệ về giá trị (đơn giá từ khoảng 0,0007 đến 26.000 triệu đồng/m², có tin diện tích trên 5.000 m²) | Loại tin ngoài ngưỡng đặt trong `cau_hinh.yaml`, ghi số dòng bị loại và lý do vào nhật ký | Trung vị chịu được ngoại lai nhưng các tin nhập sai đơn vị vẫn làm nhiễu nhóm có ít tin |
| Khoá không khớp (7 tỉnh có số liệu thống kê nhưng không có tin rao) | Ghép trái từ bảng tin rao: giữ nguyên số dòng, ghi danh sách khoá "mồ côi" vào nhật ký | Bỏ qua việc không khớp khóa sẽ làm cho dữ liệu bị mất mà không nhận ra; giới hạn này được nêu trong báo cáo |

## Ket qua chinh

| Khoá trong ket_qua | Ý nghĩa | Giá trị |
| :--- | :--- | :--- |
| `vung_so_nam_thu_nhap_cao_nhat`, `so_nam_thu_nhap_cao_nhat`, `vung_so_nam_thu_nhap_thap_nhat`, `so_nam_thu_nhap_thap_nhat`, `ty_so_so_nam_thu_nhap_cao_tren_thap` | Số năm thu nhập tích lũy để mua BĐS tiêu chuẩn 60 m²: cao nhất tại **Đồng bằng sông Hồng** (`59,12 năm`), thấp nhất tại **Tây Nguyên** (`9,42 năm`), chênh lệch **6,28 lần** | `59.12` năm / `9.42` năm (`6.28` lần) |
| `vung_don_gia_cao_nhat`, `don_gia_trung_vi_cao_nhat_trieu_m2`, `vung_don_gia_thap_nhat`, `don_gia_trung_vi_thap_nhat_trieu_m2`, `ty_so_don_gia_cao_tren_thap` | Đơn giá trung vị theo vùng: cao nhất tại **Đồng bằng sông Hồng** (`86,76 triệu đồng/m²`), thấp nhất tại **Tây Nguyên** (`8,98 triệu đồng/m²`), chênh lệch **9,67 lần** (tỉnh cao nhất là **Hưng Yên** với `93,27 triệu đồng/m²`) | `86.76` / `8.98` triệu đ/m² (`9.67` lần) |
| `vung_mat_do_tin_cao_nhat`, `mat_do_tin_cao_nhat_100k_dan`, `vung_mat_do_tin_thap_nhat`, `mat_do_tin_thap_nhat_100k_dan`, `ty_so_mat_do_tin_cao_tren_thap` | Mật độ tin rao trên 100.000 dân: cao nhất tại **Đông Nam Bộ** (`108,53 tin`), thấp nhất tại **Trung du và miền núi phía Bắc** (`0,60 tin`), chênh lệch **181,39 lần** | `108.53` / `0.60` tin (`181.39` lần) |
| `pearson_don_gia_thu_nhap`, `spearman_don_gia_thu_nhap` | Tương quan mô tả giữa đơn giá trung vị và thu nhập bình quân đầu người cấp tỉnh (đồng biến mức khá) | Pearson $r = 0.6442$, Spearman $\rho = 0.5935$ |
| `pearson_mat_do_tin_dan_so`, `spearman_mat_do_tin_dan_so` | Tương quan mô tả giữa mật độ tin rao và mật độ dân số cấp tỉnh (tuyến tính trung bình do tập trung ở vài đô thị lớn, xếp hạng yếu) | Pearson $r = 0.5189$, Spearman $\rho = 0.0877$ |

Biểu đồ nằm trong `ket_qua/hinh/` (`h1` đến `h4`) và bảng tổng hợp chi tiết nằm trong `ket_qua/bang/` (`b1_tong_hop_theo_tinh.csv`, `b2_tong_hop_theo_vung.csv`).

## Moi truong

| Thành phần | Giá trị |
|---|---|
| Phiên bản Python | Python 3.14.7 |
| Hệ điều hành | Windows 11 |
| Thư viện | Xem `requirements.txt` (ghim phiên bản bằng `pip freeze`) |
| Thời gian chạy `tat-ca` | 4.1 giây |
| Seed | 20262 (đặt trong `cau_hinh.yaml`) |
