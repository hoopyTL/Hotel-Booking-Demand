# Tài liệu Bàn giao Kiểm thử & Đóng gói trên Windows — Hotel Booking Demand

Tài liệu này hướng dẫn thành viên tiếp nhận thực thi kiểm thử toàn trình (end-to-end) trên môi trường **Windows** cho hệ thống Business Intelligence **Hotel Booking Demand** (kiến trúc 5-package Pure SSIS `00`–`04` → SQL Server Galaxy Schema → Power BI Tabular 4 trang + SQL OLAP + Python Data Mining + Streamlit Gemini), đồng thời thu thập ảnh minh chứng và đóng gói bộ sản phẩm nộp bài.

---

## 1. Tóm tắt hiện trạng & Mục tiêu kiểm thử (BLUF)

- **Trạng thái mã nguồn & tài liệu:** Toàn bộ SQL DDL, 5 package SSIS (`00`–`04`), kịch bản lập lịch PowerShell, Power BI Project (`.pbip`), Data Mining (`run_data_mining.py`), ứng dụng Generative AI (`ai/app.py`), báo cáo (`docs/reports/hotel_booking_demand_report.md` & `.html`) và bộ 17 slide (`docs/slides/hotel_booking_demand.html`) đã được rà soát và đồng bộ nhất quán.
- **Thời lượng dự kiến trên Windows:** 20–30 phút để chạy sạch 6 chặng kiểm thử và xuất đầy đủ minh chứng.
- **Mục tiêu đầu ra sau khi chạy xong trên Windows:**
  1. Tệp `ssis/HotelBooking_ETL/bin/Development/HotelBooking_ETL.ispac` được build mới với `0` lỗi và xác minh đủ `FULL` → `INCREMENTAL` → Duplicate Guard `50062` → Windows Task Scheduler.
  2. Năm bảng `[mining].*`, 4 biểu đồ `mining/outputs/*.png`, `mining/README.md` (chế độ `--feature-set booking-time`) và bảng `[dw].[AI_Executive_Summary]` (`12` lát cắt `(Năm × Khách sạn)` sinh bằng Gemini AI cho Trang 1 Power BI) được cập nhật đồng bộ.
  3. Tệp `bi/dashboards/HotelBooking_BI.pbix` được **Refresh** và lưu mới từ `.pbip`, cùng ảnh chụp cập nhật **Hình 5.1 (Trang 1 có khung Tóm tắt AI)**, **Hình 5.2 (Trang 2)** và **Hình 5.4 (Trang 4)**.
  4. Ứng dụng `ai/app.py` chạy trực tiếp với `GEMINI_API_KEY`, đối chiếu khớp số liệu và có ảnh chụp minh chứng.
  5. Báo cáo PDF xuất từ bản báo cáo đã điền thông tin trang bìa, kèm gói `.zip` sạch không chứa tệp cấu hình cục bộ.

---

## 2. Yêu cầu môi trường & Cấu hình

### 2.1. Phần mềm cần cài đặt trên Windows

| Thành phần | Phiên bản khuyến nghị | Mục đích |
| :--- | :--- | :--- |
| **SQL Server** | SQL Server 2022 Express (`.\SQLEXPRESS`, Windows Authentication) | Lưu trữ `HotelBooking_DW` (`[meta]`, `[stg]`, `[dw]`, `[mining]`) |
| **Visual Studio / SSDT** | Visual Studio 2022 + SQL Server Integration Services Projects + `DTExec.exe` (v16.0) | Build `.ispac` và chạy 5 package SSIS |
| **Database Drivers** | Microsoft OLE DB Driver (`MSOLEDBSQL`) & ODBC Driver 18 for SQL Server | Kết nối SSIS, `pyodbc` và `SQLAlchemy` |
| **Power BI Desktop** | Bản mới nhất (hỗ trợ định dạng `.pbip` / TMDL) | Mở, Refresh và xuất `HotelBooking_BI.pbix` |
| **Python** | Python 3.10+ | Chạy profiling, tách batch, Data Mining và Streamlit AI |

### 2.2. Biến môi trường (`.env`)

Sao chép `.env.example` thành `.env` tại thư mục gốc dự án và điền giá trị thực tế *(không commit tệp `.env` lên Git và không ghi API key vào báo cáo)*:

| Biến môi trường | Giá trị mặc định / mẫu | Ghi chú |
| :--- | :--- | :--- |
| `HOTELBOOKING_SQLALCHEMY_URL` | `mssql+pyodbc://localhost\SQLEXPRESS/HotelBooking_DW?driver=ODBC+Driver+18+for+SQL+Server&Trusted_Connection=yes&TrustServerCertificate=yes` | Đổi tên instance nếu không dùng `.\SQLEXPRESS` |
| `BI_SCHEMA` | `dw` | Bắt buộc giữ `dw` để đọc trực tiếp DDS |
| `GEMINI_API_KEY` | *(lấy từ Google AI Studio)* | Bắt buộc để chạy nút **Generate AI insight** |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Model Gemini hợp lệ mặc định |

---

## 3. Quy trình kiểm thử toàn trình (6 bước)

Mở **PowerShell** tại thư mục gốc dự án (`Hotel-Booking-Demand`) và thực hiện tuần tự từ Bước 1 đến Bước 6.

### Bước 1 — Chuẩn bị dữ liệu nguồn, Python `.venv` và 2 batch mô phỏng

1. Tải tệp `hotel_bookings.csv` từ [Kaggle — Hotel Booking Demand](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand) và đặt tại `data/raw/hotel_bookings.csv` *(nếu chưa có)*.
2. Khởi tạo môi trường Python, chạy profiling và tách 2 batch:

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env

python scripts/data_profiling.py --input data/raw/hotel_bookings.csv
python scripts/split_incremental_batches.py --input data/raw/hotel_bookings.csv --out-dir data/batches
```

- **Tiêu chí PASS:**
  - `data_profiling.py` ghi nhận đúng `119,390` dòng × `32` cột, `1` dòng `ADR < 0` (`-6.38`), `1` dòng `ADR > 1000` (`5400.00`).
  - Tạo thành công `data/batches/batch_01_initial_2015_2016.csv` (**`78,703`** dòng) và `data/batches/batch_02_incremental_2017.csv` (**`40,687`** dòng).

---

### Bước 2 — Khởi tạo Database & Schema trên SQL Server

Trong **SSMS** (kết nối `.\SQLEXPRESS`) hoặc qua `sqlcmd`, thực thi lần lượt đúng 4 script DDL bắt buộc:

```powershell
sqlcmd -S .\SQLEXPRESS -E -i sql\ddl\01_init_databases_and_schemas.sql
sqlcmd -S .\SQLEXPRESS -E -i sql\ddl\02_ddl_metadata.sql
sqlcmd -S .\SQLEXPRESS -E -i sql\ddl\03_ddl_staging.sql
sqlcmd -S .\SQLEXPRESS -E -i sql\ddl\04_ddl_dds_dw.sql
```

*(Ghi chú: `sql/procedures/05_sp_etl_helpers.sql` chỉ là Stored Procedures tham khảo dự phòng; pipeline SSIS không phụ thuộc vào tệp này.)*

- **Tiêu chí PASS:** Database `HotelBooking_DW` có đủ 4 schema `[meta]`, `[stg]`, `[dw]`, `[mining]`, không có lỗi T-SQL.

---

### Bước 3 — Build & Kiểm thử 5 Package SSIS + Duplicate Guard + Task Scheduler

#### 3.1. Rebuild `.ispac` trong Visual Studio
1. Mở `ssis/HotelBooking_ETL/HotelBooking_ETL.slnx` bằng **Visual Studio 2022** (SSDT).
2. Kiểm tra đủ 5 package `00_Master_Orchestrator.dtsx` → `04_Load_DDS_Fact.dtsx`.
3. Chọn **Build → Rebuild Solution** và xác nhận `0 Errors` (sinh tệp `ssis/HotelBooking_ETL/bin/Development/HotelBooking_ETL.ispac`).
   - *Lưu ý đường dẫn khi chạy thử bằng F5 trong Visual Studio:* Lệnh `DTExec` ở mục 3.2 luôn truyền đường dẫn tuyệt đối qua `/SET` nên không phụ thuộc thư mục làm việc. Nếu bấm **Start (F5)** chạy trực tiếp trong Visual Studio mà không truyền tham số, giá trị mặc định `..\..\data\raw\hotel_bookings.csv` có thể lệch cấp thư mục tùy working directory của SSDT — khi chạy F5 nên kiểm tra hoặc điền đường dẫn tệp CSV trực tiếp vào Package Parameter `SourceFile`.
4. *(Minh chứng)* Chụp ảnh Control Flow của `00_Master_Orchestrator.dtsx` và Data Flow của `02_Validate_And_Clean_Staging.dtsx`.

#### 3.2. Kiểm thử kịch bản `FULL` → `INCREMENTAL` → Chặn trùng `50062`

```powershell
$repo   = (Get-Location).Path
$dtexec = 'C:\Program Files\Microsoft SQL Server\160\DTS\Binn\DTExec.exe'
$ispac  = Join-Path $repo 'ssis\HotelBooking_ETL\bin\Development\HotelBooking_ETL.ispac'

# Test 3A — FULL Load (Batch 1: 2015–2016, 78,703 dòng)
& $dtexec /Proj $ispac /Pack '00_Master_Orchestrator.dtsx' `
  /SET '\Package.Variables[$Package::LoadType];FULL' `
  /SET ("\Package.Variables[`$Package::SourceFile];" + (Join-Path $repo 'data\batches\batch_01_initial_2015_2016.csv'))

# Test 3B — INCREMENTAL Load (Batch 2: 2017, 40,687 dòng)
& $dtexec /Proj $ispac /Pack '00_Master_Orchestrator.dtsx' `
  /SET '\Package.Variables[$Package::LoadType];INCREMENTAL' `
  /SET ("\Package.Variables[`$Package::SourceFile];" + (Join-Path $repo 'data\batches\batch_02_incremental_2017.csv'))

# Test 3C — Duplicate File Guard (Bắt buộc bị chặn bằng mã lỗi 50062)
& $dtexec /Proj $ispac /Pack '00_Master_Orchestrator.dtsx' `
  /SET '\Package.Variables[$Package::LoadType];INCREMENTAL' `
  /SET ("\Package.Variables[`$Package::SourceFile];" + (Join-Path $repo 'data\batches\batch_02_incremental_2017.csv'))
```

#### 3.3. Kiểm thử lập lịch tự động Windows Task Scheduler

```powershell
# Cài đặt & kiểm tra trạng thái tác vụ
powershell -ExecutionPolicy Bypass -File ssis\scripts\manage_ssis_schedule.ps1 -Action Install -ScheduleType Demo -IntervalMinutes 1
powershell -ExecutionPolicy Bypass -File ssis\scripts\manage_ssis_schedule.ps1 -Action Status

# (Tùy chọn kiểm thử chặn trùng qua thư mục incoming/)
# Copy-Item data\batches\batch_02_incremental_2017.csv data\incoming\
# powershell -ExecutionPolicy Bypass -File ssis\scripts\manage_ssis_schedule.ps1 -Action RunNow
# Kỳ vọng: file trùng bị chặn mã 50062 và tự chuyển sang data\failed\ kèm log trong ssis\logs\

# Tắt lịch sau khi kiểm thử/chụp ảnh xong để máy rảnh tài nguyên
powershell -ExecutionPolicy Bypass -File ssis\scripts\manage_ssis_schedule.ps1 -Action Disable
```

#### 3.4. Chạy SQL đối soát bắt buộc sau ETL

Thực thi truy vấn đối soát sau trong SSMS và kiểm tra khớp 100% bảng chuẩn:

```sql
USE HotelBooking_DW;

SELECT 'stg.raw' AS layer, COUNT_BIG(*) AS row_cnt, NULL AS actual_rev, NULL AS lost_rev FROM stg.hotel_bookings_raw
UNION ALL
SELECT 'stg.clean', COUNT_BIG(*), SUM(actual_revenue), SUM(lost_revenue) FROM stg.hotel_bookings_clean
UNION ALL
SELECT 'stg.error', COUNT_BIG(*), NULL, NULL FROM stg.hotel_bookings_error
UNION ALL
SELECT 'dw.Fact_Hotel_Booking', COUNT_BIG(*), SUM(actual_revenue), SUM(lost_revenue) FROM dw.Fact_Hotel_Booking
UNION ALL
SELECT 'dw.Fact_Daily_Stay_Snapshot', COUNT_BIG(*), SUM(daily_revenue), NULL FROM dw.Fact_Daily_Stay_Snapshot;

SELECT * FROM meta.etl_watermark;
SELECT TOP 15 batch_id, package_name, load_type, status, rows_extracted, rows_inserted, rows_rejected, error_message
FROM meta.etl_batch_log ORDER BY batch_id DESC;
SELECT * FROM meta.data_quality_log ORDER BY batch_id, rule_name;
```

- **Bảng tiêu chí PASS (mốc số liệu bất biến):**

| Chỉ tiêu đối soát | Giá trị chuẩn bắt buộc |
| :--- | ---: |
| `stg.hotel_bookings_raw` | `119,390` dòng |
| `stg.hotel_bookings_clean` & `dw.Fact_Hotel_Booking` | `119,389` dòng |
| `stg.hotel_bookings_error` (Quarantine) | `1` dòng (`ERR_NEGATIVE_ADR`, `adr = -6.38`) |
| `dw.Fact_Daily_Stay_Snapshot` | `255,030` dòng |
| `Actual Revenue` (`Fact_Hotel_Booking` & `Fact_Daily_Stay_Snapshot`) | `25,996,324.21` EUR |
| `Lost Revenue` (`Fact_Hotel_Booking`) | `16,727,237.12` EUR |
| `meta.etl_watermark` (`hotel_bookings`) | `2017-08-31` |
| Test 3A + 3B `meta.etl_batch_log` | `10` bản ghi `SUCCESS` (5 package × 2 batch) |
| Test 3C (Duplicate Guard) | Bị chặn mã `50062`, không tăng số dòng ở Staging/Fact |

---

### Bước 4 — Kiểm chứng SQL OLAP (`8/8`), Data Mining (`booking-time`) & Sinh tóm tắt Gemini cho Power BI

```powershell
# 4.1. Chạy lại 8 truy vấn SQL OLAP (đối chiếu khớp với sql/olap/sql_olap_output.txt)
sqlcmd -S .\SQLEXPRESS -E -i sql\olap\01_sql_olap_queries.sql

# 4.2. Chạy Data Mining (mặc định --feature-set booking-time, tự ghi 5 bảng [mining].*, 4 PNG và mining/README.md)
python mining/run_data_mining.py

# 4.3. Sinh 12 bản tóm tắt điều hành bằng Gemini AI vào [dw].[AI_Executive_Summary] cho Power BI Trang 1
# (Đảm bảo đã điền GEMINI_API_KEY trong .env; có thể truyền --offline nếu muốn chạy thử không cần API)
python ai/generate_executive_summaries.py
```

- **Tiêu chí PASS:**
  - In ra bảng đối chiếu độ nhạy *Booking-Time (Leakage-Free) vs Pre-Arrival Operational* trên console và ghi vào `mining/README.md`.
  - Tạo mới đủ 4 biểu đồ trong `mining/outputs/` và lưu đủ 5 bảng trong schema `[mining]`.
  - Bảng `dw.AI_Executive_Summary` có đủ **`12`** dòng (`4` mốc năm `ALL/2015/2016/2017` × `3` mức khách sạn `ALL/City Hotel/Resort Hotel`) với `source_mode = 'GEMINI'` (khi chạy online có API key).
  - Kiểm tra khớp khóa trên SQL Server:
    ```sql
    SELECT COUNT(*) AS matched_rows
    FROM mining.booking_cancellation_predictions p
    INNER JOIN dw.Fact_Hotel_Booking f ON f.booking_sk = p.booking_sk;
    -- Kỳ vọng: 23,878

    SELECT summary_key, source_mode, model_name, LEFT(ai_summary, 90) AS preview
    FROM dw.AI_Executive_Summary ORDER BY summary_key;
    -- Kỳ vọng: 12 dòng
    ```

---

### Bước 5 — Refresh & Xuất mới Power BI (`.pbip` → `.pbix`)

> **Thứ tự bắt buộc:** Phải chạy xong Bước 4.3 (`python ai/generate_executive_summaries.py` — tự tạo bảng `[dw].[AI_Executive_Summary]` nếu DB cũ chưa chạy lại `04_ddl_dds_dw.sql`) **TRƯỚC** khi mở `HotelBooking_BI.pbip` bấm **Refresh**; nếu không Power Query sẽ báo lỗi thiếu bảng `dw.AI_Executive_Summary`.

1. Mở `bi/dashboards/HotelBooking_BI.pbip` trong **Power BI Desktop**.
2. Nếu tên SQL Server khác `.\SQLEXPRESS`, vào **Transform data → Edit parameters** để cập nhật `SqlServerName`.
3. Bấm **Refresh** (chọn **Windows → Use my current credentials → Connect**, chấp nhận kết nối nội bộ không mã hóa nếu Power BI hỏi).
4. Kiểm tra lần lượt 4 trang:
   - **Trang 1 (`1. Tổng quan & Chi nhánh`):** 5 thẻ KPI khớp `119K` đơn, `€26M` doanh thu thực, `€17M` thất thoát, `37,0%` hủy, `€101,93` Weighted ADR. Kiểm tra hộp **Tóm tắt Điều hành AI** ngay dưới 5 thẻ KPI:
     - Mặc định (hoặc chọn `1` Năm / `1` Khách sạn): hiển thị đoạn văn do **Gemini AI** viết có tiền tố `[Gemini AI (gemini-2.5-flash)] ...` và tự đổi ngay khi bấm chuyển `City Hotel` / `Resort Hotel` / `2015–2017`.
     - Bấm thêm Slicer **Mùa** (vd. `Mùa Hạ`) hoặc **Trạng thái** (vd. `Check-Out`): tự động chuyển mượt sang `[Tóm tắt động DAX] Phạm vi đang lọc (..., lọc chi tiết): ...` khớp 100% số liệu 5 thẻ KPI phía trên (không bao giờ lệch số). Kiểm tra trực quan độ cao khung AI (`98px`) hiển thị trọn vẹn 2–3 dòng chữ không bị cắt hay tràn thanh cuộn.
     - *(Tùy chọn 30 giây trên Power BI Desktop: vào **Insert → Buttons → Blank** đặt 1 nút nhỏ ở góc phải thanh tiêu đề Trang 1 với nhãn `"Hỏi đáp Gemini AI"` và bật **Action → Type: Web URL → `http://localhost:8501`** để mở liền mạch sang Streamlit.)*
   - **Trang 2 (`2. Thị trường & Kênh bán`):** Ma trận `Khu vực → Quốc gia` đã hiển thị nhóm châu lục (`Europe`, `Americas`, `Asia-Pacific`, `Africa`, `Unknown`, `Other`) — không còn hiển thị `Unclassified`.
   - **Trang 3 (`3. Chẩn đoán Hủy & Lưu trú ngày`):** Biểu đồ lưu trú theo tháng kéo dài đến `2017-09`; thử chuột phải một cột khách sạn ở Trang 1 chọn **Drill through → 3. Chẩn đoán Hủy & Lưu trú ngày** hoạt động mượt.
   - **Trang 4 (`4. Nhóm hành vi & Nguy cơ hủy`):** Banner trên cùng không còn số cứng, 4 thẻ KPI đọc động từ `[mining].*`, tỷ lệ hủy cụm gia quyền và bảng luật FP-Growth khớp `mining/README.md` mới nhất.
5. Vào **File → Save As** chọn định dạng `.pbix` và lưu đè vào `bi/dashboards/HotelBooking_BI.pbix`.
6. *(Minh chứng)* Chụp lại **Trang 1** (`powerbi_01_overview_branch.jpg` — thấy rõ hộp Tóm tắt AI), **Trang 2** (`powerbi_02_market_channel.jpg`) và **Trang 4** (`powerbi_04_behavior_risk.jpg`) lưu đè vào `docs/reports/figures/`.

---

### Bước 6 — Kiểm thử ứng dụng Generative AI (`Streamlit + Gemini`)

Đảm bảo `.env` đã có `GEMINI_API_KEY` hợp lệ, sau đó chạy từ thư mục gốc:

```powershell
streamlit run ai/app.py
```

- **Tiêu chí PASS:**
  - Chọn `Năm nhận phòng = All years` và `Khách sạn = All hotels`:
    - 5 thẻ KPI đầu trang khớp 100% với Trang 1 Power BI: `Total Bookings` = `119,389`, `Canceled & No-Show` = `44,224` (`37.0%`), `Actual Revenue` = `€25,996,324`, `Total Lost Revenue` = `€16,727,237`, `Weighted ADR` = `€101.93`.
    - Khung chi tiết bên phải hiển thị đầy đủ phân rã: `Completed` = `75,165` (`63.0%`), `Canceled` = `43,017` (`36.0%`), `No-Show` = `1,207` (`1.0%`), `Revenue at risk*` (loại 1 outlier `adr = 5400`) = `€16,721,837`, `Room nights sold` = `255,030`.
  - Biểu đồ cột tháng hiển thị đúng thứ tự thời gian (`2015-07` → `2017-08` khi chọn `All years`; `01 - January` → `12 - December` khi chọn năm lẻ).
  - Bấm **Generate AI insight**: Gemini trả lời bằng tiếng Việt, trích đúng các con số hiển thị trên màn hình và không bịa đặt dữ liệu ngoài ngữ cảnh.
  - *(Minh chứng)* Chụp toàn màn hình giao diện kèm kết quả trả lời của Gemini.

---

## 4. Danh mục minh chứng cần cập nhật vào Báo cáo PDF cuối

| STT | Minh chứng cần thu thập trên Windows | Tệp đích / Vị trí chèn |
| :---: | :--- | :--- |
| 1 | Ảnh chụp Power BI Trang 1 & Trang 2 sau Refresh (có hộp Tóm tắt AI trên Trang 1 & Khu vực châu lục trên Trang 2) | Ghi đè `docs/reports/figures/powerbi_01_overview_branch.jpg` (Hình 5.1) & `powerbi_02_market_channel.jpg` (Hình 5.2) |
| 2 | Ảnh chụp Power BI Trang 4 sau Refresh Mining mới (banner động) | Ghi đè `docs/reports/figures/powerbi_04_behavior_risk.jpg` (Hình 5.4) |
| 3 | Ảnh chụp SSIS Control Flow (`00_Master_Orchestrator`) & bảng `meta.etl_batch_log` (`10` dòng `SUCCESS` + `50062`) | Lưu vào `docs/reports/figures/` và chèn Chương 4 |
| 4 | Ảnh chụp kết quả `manage_ssis_schedule.ps1 -Action Status` | Lưu vào `docs/reports/figures/` và chèn Mục 4.7 |
| 5 | Ảnh chụp giao diện `streamlit run ai/app.py` kèm câu trả lời Gemini | Lưu vào `docs/reports/figures/` và chèn Chương 8 |
| 6 | Đồng bộ bảng kết quả `booking-time` từ `mining/README.md` mới vào Chương 7 báo cáo & Slide 15 (nếu chỉ số thay đổi sau khi chạy lại) | `docs/reports/hotel_booking_demand_report.md` & `.html`, `docs/slides/hotel_booking_demand.html` |
| 7 | Điền thông tin trang bìa (Trường, Khoa, Học phần, GVHD, Nhóm, MSSV) và xuất PDF | Mở `hotel_booking_demand_report.html` bằng Chrome/Edge → **Print → Save as PDF** (bật Background graphics) |

---

## 5. Xử lý sự cố thường gặp & Quy trình khôi phục

| Tình huống gặp phải | Nguyên nhân & Cách xử lý nhanh |
| :--- | :--- |
| **ODBC Driver 18 báo lỗi chứng chỉ SSL (`certificate verify failed`)** | Đảm bảo chuỗi `HOTELBOOKING_SQLALCHEMY_URL` trong `.env` có `&TrustServerCertificate=yes` (đã có sẵn trong `.env.example`). |
| **`DTExec.exe` không tìm thấy ở đường dẫn `160\DTS\Binn`** | Kiểm tra lại phiên bản SQL Server SSIS đã cài (`150` cho 2019, `160` cho 2022) hoặc chạy trực tiếp trong Visual Studio (chuột phải package → Execute Package). |
| **`01`–`03` thành công nhưng `04_Load_DDS_Fact` lỗi giữa chừng ở chế độ `INCREMENTAL`** | Không chạy lại Master từ đầu (sẽ bị chặn bởi Guard `50062`). Sửa nguyên nhân lỗi, lấy `@BatchId` của lượt `01_Ingest_CSV_To_RawStaging` từ `meta.etl_batch_log`, rồi chạy lại lẻ `04_Load_DDS_Fact.dtsx` với tham số `SourceBatchId = @BatchId` — cơ chế `Lookup (NoMatch Redirect)` sẽ tự bỏ qua dòng đã nạp và chèn nốt phần còn thiếu. |
| **Power BI Desktop báo lỗi `Unable to connect` hoặc sai tên máy chủ** | Vào **Transform data → Edit parameters** chỉnh `SqlServerName` đúng tên SQL Server instance trên máy (vd. `localhost\SQLEXPRESS` hoặc `.`), sau đó bấm **Apply changes** và **Refresh**. |
| **Gemini API báo lỗi `404 model not found` hoặc `429 quota`** | Xác nhận `GEMINI_MODEL=gemini-2.5-flash` và `GEMINI_API_KEY` còn hạn mức trong `.env`, sau đó khởi động lại `streamlit run ai/app.py`. |

---

## 6. Checklist đóng gói bản nộp sạch (`.zip`)

Trước khi nén thư mục dự án để nộp bài, loại bỏ toàn bộ tệp cấu hình cục bộ, môi trường ảo, cache và bí mật (`.env`, `.git`, `.venv`, `__pycache__`, `.DS_Store`, thư mục cấu hình ẩn `.*`, `AGENTS.md`, `GEMINI.md`). Có thể dùng lệnh PowerShell sau tại thư mục gốc để tạo gói nộp sạch tại thư mục cha:

```powershell
$repo = (Get-Location).Path
$staging = Join-Path $env:TEMP 'HotelBookingDemand_Submit'
$zipOut  = Join-Path (Split-Path $repo -Parent) 'HotelBookingDemand_Submission.zip'

if (Test-Path $staging) { Remove-Item $staging -Recurse -Force }
if (Test-Path $zipOut)  { Remove-Item $zipOut -Force }

robocopy $repo $staging /E `
  /XD .git .venv __pycache__ .agents .codex .gemini .vs obj logs `
  /XF .env .DS_Store AGENTS.md GEMINI.md *.user *.suo | Out-Null

Compress-Archive -Path (Join-Path $staging '*') -DestinationPath $zipOut -Force
Remove-Item $staging -Recurse -Force
Write-Host "[OK] Created clean submission archive: $zipOut"
```

*(Ghi chú: Tệp `data/raw/hotel_bookings.csv` có dung lượng ~16 MB; giữ hoặc bỏ khỏi gói `.zip` tùy giới hạn dung lượng nộp bài của hệ thống học phần, vì link Kaggle và lệnh tải đã có trong `README.md`.)*
