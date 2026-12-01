# SSIS Solution Guide (`ssis/`)

Thư mục này chứa project **SQL Server Integration Services (SSIS)** (`HotelBooking_ETL`) thực hiện quy trình ETL chuẩn 3 tầng (theo kiến trúc Rainardi: **Source CSV $\rightarrow$ Staging $\rightarrow$ NDS 3NF (`[nds]`) $\rightarrow$ DDS Star Schema (`[dw]`)**) trên SQL Server (`HotelBooking_DW`), kết hợp kiểm soát Metadata, Watermark và Audit chất lượng dữ liệu.

---

## Kiến trúc 6 SSIS Package (Pure SSIS Data Flow — qua tầng NDS 3NF)

1. **`00_Master_Orchestrator.dtsx`** — *Điều phối tổng thể (FULL / INCREMENTAL)*
   * **Control Flow:**
     1. `Start Pipeline`: Kiểm tra `LoadType` (`FULL` / `INCREMENTAL`), chống nạp trùng file `INCREMENTAL` (`50062`) sau lần `FULL` gần nhất, khởi tạo `batch_id` trong `meta.etl_batch_log`.
     2. `Prepare Full Load`: Nếu `LoadType = 'FULL'`, xóa sạch các bảng Fact (`dw.Fact_*`), bảng giao dịch NDS (`nds.Booking`), Staging Clean/Error và reset `meta.etl_watermark` trong cùng Transaction.
     3. Gọi tuần tự **5 package con** qua `Execute Package Task` (`UseProjectReference = True`): `01` $\rightarrow$ `02` $\rightarrow$ `03 (NDS)` $\rightarrow$ `04 (DDS Dim)` $\rightarrow$ `05 (DDS Fact)`.
     4. `End Pipeline`: Ghi nhận trạng thái `SUCCESS` và tổng hợp `rows_extracted`, `rows_inserted`, `rows_rejected`.
   * **Event Handler (`OnError`):** Tự động cập nhật `status = 'FAILED'` + `System::ErrorDescription` vào `meta.etl_batch_log`.

2. **`01_Ingest_CSV_To_RawStaging.dtsx`** — *Nạp dữ liệu thô CSV $\rightarrow$ Staging Raw*
   * **Data Flow Task (`Load CSV to Staging`):**
     `Flat File Source (Read CSV — 32 cột VARCHAR)` $\rightarrow$ `Derived Column (Add Batch Info: batch_id, source_file_name)` $\rightarrow$ `Row Count (User::RowsRead)` $\rightarrow$ `OLE DB Destination FastLoad ([stg].[hotel_bookings_raw])`.

3. **`02_Validate_And_Clean_Staging.dtsx`** — *Kiểm định chất lượng & Làm sạch Staging*
   * **Data Flow Task (`DFT - Validate and Clean Staging`):**
     * `OLE DB Source (Read Raw Staging)`: Đọc lô dữ liệu `@BatchId`, xử lý bỏ ký tự `\r`, tính `SHA2_256 row_hash` & gắn cờ `is_exact_duplicate`, kiểm tra lỗi kiểu dữ liệu / ngày tháng / `ADR < 0`.
     * $\rightarrow$ **`Conditional Split (Split Valid vs Error)`** tách thành 2 nhánh rõ ràng:
       * **Nhánh Lỗi (`Error Rows`):** `Derived Column (Add Error Reason)` $\rightarrow$ `Row Count (RowsRejected)` $\rightarrow$ `OLE DB Destination ([stg].[hotel_bookings_error] — Quarantine)`.
       * **Nhánh Hợp lệ (`Valid Rows`):** `Derived Column (Compute Metrics and DQ Flags: total_nights, total_guests, estimated_revenue, actual_revenue, lost_revenue, is_room_changed, is_adr_outlier, is_zero_guest)` $\rightarrow$ `Row Count (RowsClean)` $\rightarrow$ `OLE DB Destination ([stg].[hotel_bookings_clean])`.
   * **Audit & Đối soát:** Ghi chi tiết quy tắc vào `meta.data_quality_log`, chạy `Check Row Counts` khẳng định `Raw = Clean + Rejected` và cập nhật `meta.etl_batch_log`.

4. **`03_Load_NDS.dtsx`** — *Chuẩn hóa 3NF từ Staging $\rightarrow$ NDS (`[nds]` — 11 bảng)*
   * **10 Data Flow Tasks nạp 10 bảng Thực thể 3NF** (`nds.Hotel`, `nds.Country`, `nds.Market_Segment`, `nds.Distribution_Channel`, `nds.Room_Type`, `nds.Meal_Plan`, `nds.Deposit_Policy`, `nds.Customer_Category`, `nds.Reservation_Status`, `nds.Partner`):
     `OLE DB Source (DISTINCT stg.hotel_bookings_clean)` $\rightarrow$ **`Lookup Transformation` (`NoMatchBehavior = Redirect rows to no match output`)** $\rightarrow$ `Row Count` $\rightarrow$ `OLE DB Destination ([nds].*)`.
   * **Data Flow Task 11 (`DFT - Load NDS_Booking`):**
     `OLE DB Source (stg.hotel_bookings_clean)` $\rightarrow$ `Lookup Existing NDS Booking` *(chống trùng `booking_source_id`)* $\rightarrow$ **chuỗi 11 `Lookup Transformation`** tra khóa ngoại 3NF (`Hotel`, `Country`, `Market_Segment`, `Distribution_Channel`, `Reserved Room`, `Assigned Room`, `Meal_Plan`, `Deposit_Policy`, `Customer_Category`, `Reservation_Status`, `Partner`) $\rightarrow$ `Row Count` $\rightarrow$ `OLE DB Destination ([nds].[Booking])`.
   * `Check NDS Counts`: Đối soát khớp 100% số dòng giữa `stg.hotel_bookings_clean` và `nds.Booking` (`119,389` dòng).

5. **`04_Load_DDS_Dimensions.dtsx`** — *Nạp 9 bảng Dimension DDS từ tầng NDS (`[nds].*`)*
   * `Load Date`: Sinh dãy ngày liên tục vào `dw.Dim_Date` dựa theo biên ngày từ `nds.Booking`.
   * **8 Data Flow Tasks** (`Dim_Hotel`, `Dim_Country`, `Dim_Market_Segment`, `Dim_Distribution_Channel`, `Dim_Room_Type`, `Dim_Booking_Profile` *(gộp `Meal_Plan + Deposit_Policy + Customer_Category + is_repeated_guest` thành Junk Dimension)*, `Dim_Reservation_Status`, `Dim_Agent_Company`), mỗi bảng gồm:
     `OLE DB Source (DISTINCT từ [nds].*)` $\rightarrow$ **`Lookup Transformation` (`NoMatchBehavior = Redirect rows to no match output`)** $\rightarrow$ `Row Count` $\rightarrow$ `OLE DB Destination (dw.Dim_*)`.
   * `Check Dimension Keys`: Kiểm tra toàn vẹn 100% khóa trước khi sang bước nạp Fact.

6. **`05_Load_DDS_Fact.dtsx`** — *Nạp 2 bảng Fact DDS từ tầng NDS (`nds.Booking JOIN nds.*`)*
   * **Data Flow Task 1 (`DFT - Load Fact_Hotel_Booking`):**
     `OLE DB Source (nds.Booking JOIN nds.*)` $\rightarrow$ `Lookup Existing Fact` *(chống trùng `booking_source_id`)* $\rightarrow$ **chuỗi 9 `Lookup Transformation`** tra Surrogate Keys (`Dim_Hotel`, `Dim_Country`, `Dim_Market_Segment`, `Dim_Distribution_Channel`, `Reserved Room`, `Assigned Room`, `Dim_Booking_Profile`, `Dim_Reservation_Status`, `Dim_Agent_Company`) $\rightarrow$ `Row Count` $\rightarrow$ `OLE DB Destination ([dw].[Fact_Hotel_Booking])`.
   * **Data Flow Task 2 (`DFT - Load Fact_Daily_Stay_Snapshot`):**
     `OLE DB Source (Expand Daily Stays từ nds.Booking)` $\rightarrow$ `Lookup Existing Daily Stay` *(chống trùng)* $\rightarrow$ `Row Count` $\rightarrow$ `OLE DB Destination ([dw].[Fact_Daily_Stay_Snapshot])`.
   * **Đối soát & Watermark:** `Check Fact Totals` đối soát số dòng/đêm/doanh thu giữa `nds.Booking` và 2 bảng Fact (`119,389` bookings / `€25,996,324.21` / `255,030` daily stays), sau đó cập nhật `meta.etl_watermark` (`2017-08-31`) và đóng `meta.etl_batch_log`.

---

## Hướng dẫn chạy & demo kịch bản FULL $\rightarrow$ INCREMENTAL

### Bước 1: Tạo 2 file batch mô phỏng
```powershell
python scripts\split_incremental_batches.py
# Tạo ra data\batches\batch_01_initial_2015_2016.csv (78,703 dòng)
# và     data\batches\batch_02_incremental_2017.csv (40,687 dòng)
```

### Bước 2: Chạy bằng `DTExec.exe` (SQL Server 2022 Integration Services)
```powershell
$dtexec = 'C:\Program Files\Microsoft SQL Server\160\DTS\Binn\DTExec.exe'
$ispac  = 'C:\Users\ADMIN\Desktop\Hotel-Booking-Demand\ssis\HotelBooking_ETL\bin\Development\HotelBooking_ETL.ispac'

# 1. Chạy FULL Load với batch 2015-2016
& $dtexec /Project $ispac /Package '00_Master_Orchestrator.dtsx' `
  /SET '\Package.Variables[$Package::LoadType];FULL' `
  /SET '\Package.Variables[$Package::SourceFile];C:\Users\ADMIN\Desktop\Hotel-Booking-Demand\data\batches\batch_01_initial_2015_2016.csv'

# 2. Chạy INCREMENTAL Load với batch 2017 (nối tiếp vào DW & cập nhật Watermark)
& $dtexec /Project $ispac /Package '00_Master_Orchestrator.dtsx' `
  /SET '\Package.Variables[$Package::LoadType];INCREMENTAL' `
  /SET '\Package.Variables[$Package::SourceFile];C:\Users\ADMIN\Desktop\Hotel-Booking-Demand\data\batches\batch_02_incremental_2017.csv'
```

### Mở trong Visual Studio (chụp sơ đồ báo cáo)
Mở [HotelBooking_ETL.slnx](HotelBooking_ETL/HotelBooking_ETL.slnx) trong Visual Studio $\rightarrow$ mở từng package `.dtsx` $\rightarrow$ chọn menu **Format $\rightarrow$ Auto Layout $\rightarrow$ Diagram** để tự căn chỉnh bố cục các hộp Control Flow và Data Flow gọn đẹp.

---

## Lập lịch Chạy Tự Động SSIS (`Windows Task Scheduler`)

Để SSIS tự động nạp dữ liệu **không cần chạy thủ công** (và tương thích với `SQL Server Express` không có SQL Server Agent), thư mục [ssis/scripts/](scripts/) cung cấp 2 script PowerShell:

- [ssis/scripts/run_scheduled_ssis.ps1](scripts/run_scheduled_ssis.ps1): Quét thư mục `data/incoming/*.csv`. Nếu trống thì thoát ngay sau ~0,1s (không tốn tài nguyên); nếu có file CSV mới thì tự chạy `00_Master_Orchestrator.dtsx` ở chế độ `INCREMENTAL` qua `DTExec 16.0`, chuyển file đã nạp sang `data/archive/` (hoặc `data/failed/` nếu lỗi), ghi nhật ký vào `ssis/logs/` và tự động chạy `ProcessFull` cho SSAS Cube `HotelBooking_OLAP` trên `.\SSAS`.
- [ssis/scripts/manage_ssis_schedule.ps1](scripts/manage_ssis_schedule.ps1): Cài đặt / Bật / Tắt / Kiểm tra trạng thái Windows Scheduled Task **`HotelBooking_SSIS_AutoETL`**.

### Lệnh quản lý nhanh (PowerShell tại thư mục gốc dự án)

```powershell
# 1. Cài đặt lịch (Demo: chạy mỗi 1 phút; Production: -ScheduleType Daily -DailyTime 02:00)
powershell -ExecutionPolicy Bypass -File ssis\scripts\manage_ssis_schedule.ps1 -Action Install -ScheduleType Demo -IntervalMinutes 1

# 2. Bật lịch tự động (dùng trước buổi demo)
powershell -ExecutionPolicy Bypass -File ssis\scripts\manage_ssis_schedule.ps1 -Action Enable

# 3. Kiểm tra trạng thái & lần chạy gần nhất
powershell -ExecutionPolicy Bypass -File ssis\scripts\manage_ssis_schedule.ps1 -Action Status

# 4. Tắt lịch tự động (khi không demo để máy rảnh hoàn toàn)
powershell -ExecutionPolicy Bypass -File ssis\scripts\manage_ssis_schedule.ps1 -Action Disable
```
