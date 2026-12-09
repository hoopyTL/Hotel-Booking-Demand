# SSIS Solution Guide (`ssis/`)

Thư mục này chứa project **SQL Server Integration Services (SSIS)** (`HotelBooking_ETL`) thực hiện quy trình ETL chuẩn theo các giai đoạn:
1. **Data Modeling & Loading Data from Source to Staging** (`01_Ingest_CSV_To_RawStaging`, `02_Validate_And_Clean_Staging`)
2. **Loading Data from Staging to Dimensional Data Store — DDS** (`03_Load_DDS_Dimensions`, `04_Load_DDS_Fact`)
3. **Metadata for ETL Process & Audit** (`00_Master_Orchestrator` cùng 3 bảng `[meta].[etl_batch_log]`, `[meta].[etl_watermark]`, `[meta].[data_quality_log]`)

---

## Kiến trúc 5 SSIS Package (Pure SSIS Data Flow — Source $\rightarrow$ Staging $\rightarrow$ DDS)

1. **`00_Master_Orchestrator.dtsx`** — *Điều phối tổng thể (FULL / INCREMENTAL & Audit)*
   * **Control Flow:**
     1. `Start Pipeline`: Kiểm tra `LoadType` (`FULL` / `INCREMENTAL`, mã `50060`), kiểm tra `SourceFile` không rỗng (`50061`), chống nạp trùng file `INCREMENTAL` (`50062`) sau lần `FULL` gần nhất, khởi tạo `RunBatchId` trong `meta.etl_batch_log`.
     2. `Prepare Full Load`: Nếu `LoadType = 'FULL'`, mở **Transaction** xóa sạch `dw.Fact_Daily_Stay_Snapshot`, `dw.Fact_Hotel_Booking`, `stg.hotel_bookings_clean`, `stg.hotel_bookings_error`, `stg.hotel_bookings_raw` và đặt lại `meta.etl_watermark = '1900-01-01'` *(giữ nguyên 9 bảng `dw.Dim_*` để bảo toàn Surrogate Key và giữ nguyên lịch sử Audit `[meta]`)*.
     3. Gọi tuần tự **4 package con** qua `Execute Package Task` (`UseProjectReference = True`): `01` $\rightarrow$ `Get Source Batch (50063)` $\rightarrow$ `02` $\rightarrow$ `03` $\rightarrow$ `04`.
     4. `End Pipeline`: Cập nhật trạng thái `SUCCESS` cùng `rows_extracted`, `rows_inserted`, `rows_rejected` vào `meta.etl_batch_log`.
   * **Event Handler (`OnError`):** Tự động ghi `status = 'FAILED'` và giữ nguyên thông điệp lỗi gốc đầu tiên (`CASE WHEN error_message IS NULL THEN @Message ELSE error_message END`).

2. **`01_Ingest_CSV_To_RawStaging.dtsx`** — *Nạp dữ liệu thô CSV $\rightarrow$ Staging Raw*
   * **Start Batch:** Kiểm tra `LoadType` (`50001`), `SourceFile` (`50003`), chặn nạp trùng file `INCREMENTAL` theo cả đường dẫn lẫn tên file gốc (`50002`), tạo `BatchId` (`RUNNING`).
   * **Prepare Staging:** Nếu `LoadType = 'FULL'`, xóa `stg.hotel_bookings_raw`. *(Lưu ý: Luôn chạy chế độ `FULL` thông qua `00_Master_Orchestrator.dtsx` để xóa đồng bộ `dw.Fact_*` và `stg.*_clean`; không chạy lẻ `01` ở chế độ `FULL` khi bảng hạ nguồn đang có dữ liệu.)*
   * **Data Flow Task (`Load CSV to Staging`):**
     `Flat File Source (Read CSV — 32 cột VARCHAR)` $\rightarrow$ `Derived Column (Add Batch Info: batch_id, source_file_name)` $\rightarrow$ `Row Count (User::RowsRead)` $\rightarrow$ `OLE DB Destination FastLoad ([stg].[hotel_bookings_raw], TABLOCK, CHECK_CONSTRAINTS)`.
   * **End Batch:** Đối soát `rows_inserted > 0` (`50004`) và `rows_inserted = RowsRead` (`50005`) trước khi đóng batch `SUCCESS`.
   * **Event Handler (`OnError`):** Tự động dọn sạch các dòng dở dang của `@BatchId` trong `stg.hotel_bookings_raw` và ghi `FAILED`.

3. **`02_Validate_And_Clean_Staging.dtsx`** — *Kiểm định chất lượng & Làm sạch Staging*
   * **Prepare Clean Batch:** Xóa sạch dữ liệu cũ của riêng `@BatchId` trong `stg.hotel_bookings_clean`, `stg.hotel_bookings_error`, `meta.data_quality_log` bên trong Transaction để bảo đảm chạy lại **Idempotent 100%**.
   * **Data Flow Task (`DFT - Validate and Clean Staging`):**
     * `OLE DB Source (Read Raw Staging)`: Đọc lô `@BatchId`, xử lý bỏ ký tự `\r`, tính `SHA2_256 row_hash` & gắn cờ `is_exact_duplicate`, kiểm tra chặt chẽ toàn bộ 5 nhóm lỗi: `ERR_NEGATIVE_ADR`, `ERR_INVALID_DATE`, `ERR_INVALID_NUMBER` *(toàn bộ 11 cột số nguyên không âm, `adr`, cờ 0/1 `is_canceled` & `is_repeated_guest` không NULL, `children` nguyên không âm)*, `ERR_MISSING_VALUE`, `ERR_INVALID_LENGTH`.
     * $\rightarrow$ **`Conditional Split (Split Valid vs Error)`** tách thành 2 nhánh rõ ràng:
       * **Nhánh Lỗi (`Error Rows`):** `Derived Column (Add Error Reason)` $\rightarrow$ `Row Count (RowsRejected)` $\rightarrow$ `OLE DB Destination ([stg].[hotel_bookings_error] — Quarantine)`.
       * **Nhánh Hợp lệ (`Valid Rows`):** `Derived Column (Compute Metrics and DQ Flags: total_nights, total_guests, estimated_revenue, actual_revenue, lost_revenue, is_room_changed, is_adr_outlier, is_zero_guest)` $\rightarrow$ `Row Count (RowsClean)` $\rightarrow$ `OLE DB Destination ([stg].[hotel_bookings_clean])`.
   * **Audit & Đối soát:** Ghi chi tiết quy tắc vào `meta.data_quality_log`, chạy `Check Row Counts` khẳng định `Raw = Clean + Rejected` (`50022`) và không trùng chéo giữa Clean/Error (`50023`).

4. **`03_Load_DDS_Dimensions.dtsx`** — *Nạp 9 bảng Dimension DDS trực tiếp từ `stg.hotel_bookings_clean`*
   * `Load Date`: Thiết lập `SET LANGUAGE us_english; SET DATEFIRST 1;` (Thứ 2 = 1 .. Chủ nhật = 7), sinh dãy ngày liên tục vào `dw.Dim_Date` phủ kín mọi `booking_date`, `arrival_date`, `reservation_status_date` và ngày trả phòng (`arrival_date + total_nights`).
   * **8 Data Flow Tasks** (`Dim_Hotel`, `Dim_Country` *(làm giàu `country_name` & `region`)*, `Dim_Market_Segment`, `Dim_Distribution_Channel`, `Dim_Room_Type`, `Dim_Booking_Profile`, `Dim_Reservation_Status`, `Dim_Agent_Company`), mỗi bảng dùng mẫu **Idempotent Lookup Upsert**:
     `OLE DB Source (DISTINCT stg.hotel_bookings_clean)` $\rightarrow$ **`Lookup Existing Dimension` (`NoMatchBehavior = Redirect rows to no match output`)** $\rightarrow$ `Row Count` $\rightarrow$ `OLE DB Destination (dw.Dim_*)`.
   * `Check Dimension Keys`: Kiểm tra toàn vẹn 100% khóa cho cả 9 bảng Dimension (bao gồm cả ngày lưu trú cuối cùng) trước khi kết thúc (`50043`).

5. **`04_Load_DDS_Fact.dtsx`** — *Nạp 2 bảng Fact DDS trực tiếp từ `stg.hotel_bookings_clean`*
   * `Check Dimension Keys`: Kiểm tra trước sự tồn tại của mọi ngày lưu trú trong `dw.Dim_Date` (`50050`).
   * **Data Flow Task 1 (`DFT - Load Fact_Hotel_Booking`):**
     `OLE DB Source (stg.hotel_bookings_clean)` $\rightarrow$ **`Lookup Existing Fact` (`NoMatchBehavior = Redirect rows to no match output`, chống trùng `booking_source_id`)** $\rightarrow$ **chuỗi 9 `Lookup Transformation` (`Fail Component` nếu thiếu khóa)** tra Surrogate Keys (`Dim_Hotel`, `Dim_Country`, `Dim_Market_Segment`, `Dim_Distribution_Channel`, `Reserved Room`, `Assigned Room`, `Dim_Booking_Profile`, `Dim_Reservation_Status`, `Dim_Agent_Company`) $\rightarrow$ `Row Count` $\rightarrow$ `OLE DB Destination ([dw].[Fact_Hotel_Booking])`.
   * **Data Flow Task 2 (`DFT - Load Fact_Daily_Stay_Snapshot`):**
     `OLE DB Source (Expand Daily Stays từ dw.Fact_Hotel_Booking cho đơn Check-Out có total_nights > 0)` $\rightarrow$ **`Lookup Existing Daily Stay` (`NoMatchBehavior = Redirect rows to no match output`, chống trùng `(booking_source_id, night_index)`)** $\rightarrow$ `Row Count` $\rightarrow$ `OLE DB Destination ([dw].[Fact_Daily_Stay_Snapshot])`.
   * **Đối soát & Watermark:** `Check Fact Totals` đối soát toàn diện số dòng (`50051`), không trùng `booking_source_id` (`50052`), tổng `actual_revenue` & `lost_revenue` (`50053`), và khớp từng đêm/doanh thu giữa `Fact_Daily_Stay_Snapshot` với `stg.hotel_bookings_clean` (`50055`). Sau đó cập nhật `meta.etl_watermark` (`2017-08-31`) và đóng `meta.etl_batch_log` trong cùng Transaction.

---

## Hướng dẫn chạy & demo kịch bản FULL $\rightarrow$ INCREMENTAL

### Bước 1: Tạo 2 file batch mô phỏng
```powershell
python scripts\split_incremental_batches.py
# Tạo ra data\batches\batch_01_initial_2015_2016.csv (78,703 dòng)
# và     data\batches\batch_02_incremental_2017.csv (40,687 dòng)
```

### Bước 2: Chạy bằng `DTExec.exe` (SQL Server 2022 Integration Services 16.0 — chạy từ thư mục gốc repo)
```powershell
$repo   = (Get-Location).Path
$dtexec = 'C:\Program Files\Microsoft SQL Server\160\DTS\Binn\DTExec.exe'
$ispac  = Join-Path $repo 'ssis\HotelBooking_ETL\bin\Development\HotelBooking_ETL.ispac'

# 1. Chạy FULL Load với batch 2015-2016
& $dtexec /Project $ispac /Package '00_Master_Orchestrator.dtsx' `
  /SET '\Package.Variables[$Package::LoadType];FULL' `
  /SET ("\Package.Variables[`$Package::SourceFile];" + (Join-Path $repo 'data\batches\batch_01_initial_2015_2016.csv'))

# 2. Chạy INCREMENTAL Load với batch 2017 (nối tiếp vào DW & cập nhật Watermark)
& $dtexec /Project $ispac /Package '00_Master_Orchestrator.dtsx' `
  /SET '\Package.Variables[$Package::LoadType];INCREMENTAL' `
  /SET ("\Package.Variables[`$Package::SourceFile];" + (Join-Path $repo 'data\batches\batch_02_incremental_2017.csv'))
```

### Mở trong Visual Studio (chụp sơ đồ báo cáo)
Mở [HotelBooking_ETL.slnx](HotelBooking_ETL/HotelBooking_ETL.slnx) trong Visual Studio $\rightarrow$ mở từng package `.dtsx` $\rightarrow$ chọn menu **Format $\rightarrow$ Auto Layout $\rightarrow$ Diagram** để tự căn chỉnh bố cục các hộp Control Flow và Data Flow gọn đẹp.

---

## Lập lịch Chạy Tự Động SSIS (`Windows Task Scheduler`)

Để SSIS tự động nạp dữ liệu **không cần chạy thủ công** (và tương thích với `SQL Server Express` không có SQL Server Agent), thư mục [ssis/scripts/](scripts/) cung cấp 2 script PowerShell:

- [ssis/scripts/run_scheduled_ssis.ps1](scripts/run_scheduled_ssis.ps1): Quét thư mục `data/incoming/*.csv`. Nếu trống thì thoát ngay sau ~0,1s; nếu có file CSV mới thì tự chạy `00_Master_Orchestrator.dtsx` ở chế độ `INCREMENTAL` qua `DTExec 16.0`, chuyển file đã nạp sang `data/archive/` (hoặc `data/failed/` nếu lỗi) và ghi nhật ký vào `ssis/logs/`.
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
