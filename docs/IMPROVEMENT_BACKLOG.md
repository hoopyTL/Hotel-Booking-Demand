# Danh mục Hạng mục Nâng cấp & Nợ kỹ thuật Có chủ đích (Improvement Backlog)

Tài liệu này ghi nhận các đề xuất kỹ thuật phát sinh trong quá trình kiểm toán và rà soát thiết kế của hệ thống **Hotel Booking Demand** mà nhóm chủ động **chưa triển khai trong phiên bản nộp hiện tại** nhằm giữ kiến trúc **đơn giản, dễ trình bày, ổn định và không phát sinh rủi ro cấu trúc** trên các gói SSIS (`.dtsx`) và Power BI (`.pbip`).

Mỗi hạng mục nêu rõ lý do kỹ thuật ở phạm vi hiện hành (`119.390` bản ghi lịch sử snapshot `2015–2017`) và phương án triển khai cụ thể khi mở rộng sang môi trường vận hành thực tế.

---

## 1. Bảng tổng hợp Backlog (`BL-01` → `BL-07`)

| Mã | Tầng | Hạng mục đề xuất từ rà soát | Trạng thái hiện tại | Ưu tiên mở rộng |
| :---: | :--- | :--- | :--- | :---: |
| **BL-01** | SQL Server DW | Bổ sung Non-Clustered Indexes, `UNIQUE` Constraints & Columnstore Index trên Staging/Fact | Hoãn (đã có cổng đối soát `50051`–`50055`) | Cao |
| **BL-02** | Metadata (`[meta]`) | Ghi vết cửa sổ `LSET`/`CET` theo từng batch và phân thang `Severity 1–5` (Reject vs Suspect) | Hoãn (đã có `etl_watermark` + `WARNING`/`ERROR`) | Trung bình |
| **BL-03** | ETL SSIS | Tập trung tham số vào `Project.params`, clean-slate `DELETE` theo `@BatchId` ở Package `04` & micro-batch demo cài lỗi | Hoãn (tránh sửa tay XML `.dtsx`, giữ recovery an toàn) | Trung bình |
| **BL-04** | Dimensional Model | Nâng cấp SCD Type 2 chọn lọc và tách `Dim_Agent` vs `Dim_Company` | Hoãn (phù hợp dataset lịch sử snapshot ẩn danh) | Thấp |
| **BL-05** | Power BI Semantic Model | Nối quan hệ `Mining_Cancellation_Predictions[booking_sk]`, Slicer Sync, DAX Time Intelligence & hiển thị Role-Playing inactive | Hoãn (giữ mô hình đơn giản, tránh nhầm mẫu số & năm thiếu tháng) | Trung bình |
| **BL-06** | Data Mining (`CRISP-DM`) | Đánh giá Temporal Split (`2015–2016 → 2017`) chống trùng lặp tập test và hiệu chỉnh phân phối lệch cho K-Means | Hoãn (đã có `--feature-set booking-time` & ghi nhận rõ hạn chế) | Cao |
| **BL-07** | Generative AI (`ai/app.py`) | Mở rộng `KPI_CONTEXT_JSON` đa chiều (`segment`, `deposit`, `country`, `[mining].*`) và cache DB engine (`@st.cache_resource`) | Hoãn (đã đồng bộ 5 thẻ KPI chính khớp 100% Power BI) | Trung bình |

---

## 2. Chi tiết kỹ thuật & Lý do giữ nguyên từng hạng mục

### BL-01 — Chỉ mục vật lý (Indexes) & Ràng buộc duy nhất (`UNIQUE` Constraints) ở SQL Server DDL
- **Tệp liên quan:** `sql/ddl/03_ddl_staging.sql`, `sql/ddl/04_ddl_dds_dw.sql`.
- **Nội dung đề xuất:** Thêm `UNIQUE` constraint cho `dw.Fact_Hotel_Booking(booking_source_id)` và `dw.Fact_Daily_Stay_Snapshot(booking_source_id, night_index)`; đánh Non-Clustered Index trên `batch_id` (Staging & Fact) và các khóa ngoại phổ biến; cân nhắc Clustered Columnstore Index cho truy vấn OLAP.
- **Lý do giữ nguyên ở phiên bản hiện tại:** Ở quy mô `119.389` dòng Booking và `255.030` dòng Daily Stay, toàn bộ truy vấn OLAP và ETL hoàn tất trong vài giây; tính duy nhất đã được bảo vệ ở tầng ETL bằng `Lookup (NoMatch Redirect)` kết hợp cổng kiểm toán SQL `50052` và `50055`.
- **Phương án nâng cấp:** Bổ sung script `sql/ddl/04b_indexes_and_constraints.sql` chạy độc lập sau `04_ddl_dds_dw.sql` khi khối lượng vượt mốc hàng triệu dòng.

### BL-02 — Mở rộng Metadata Audit (`LSET`/`CET` theo batch & Thang `Severity 1–5`)
- **Tệp liên quan:** `sql/ddl/02_ddl_metadata.sql`, các package SSIS `00`–`04`.
- **Nội dung đề xuất:** Thêm cột `lset`/`cet` vào `meta.etl_batch_log` để lưu vết cửa sổ trích xuất của từng lượt chạy, và chuyển `meta.data_quality_log.severity` sang thang số `1–5` kèm phân loại tường minh `Reject` vs `Suspect`.
- **Lý do giữ nguyên ở phiên bản hiện tại:** Dataset tĩnh gồm 2 batch theo năm đã được giám sát đầy đủ qua `meta.etl_watermark` (cập nhật đơn điệu ở cuối Package `04`) cùng cơ chế tách vật lý `stg.hotel_bookings_error` (Reject) và 4 cờ `is_*` trên `stg.hotel_bookings_clean` (Suspect). Thay đổi cấu trúc bảng `[meta]` đòi hỏi chỉnh sửa SQL trong toàn bộ 5 tệp `.dtsx` và tái kiểm thử toàn tuyến.
- **Phương án nâng cấp:** Thực hiện khi kết nối hệ thống PMS phát sinh dữ liệu tăng dần theo khung giờ/ngày (CDC hoặc watermark theo `updated_at`).

### BL-03 — `Project.params`, Clean-slate Recovery cho Package `04` & Micro-batch Demo
- **Tệp liên quan:** `ssis/HotelBooking_ETL/Project.params`, `00_Master_Orchestrator.dtsx`, `04_Load_DDS_Fact.dtsx`, `data/batches/`.
- **Nội dung đề xuất:** Đưa chuỗi kết nối dùng chung vào `Project.params`; bổ sung `DELETE` theo `@BatchId` trước Data Flow của `04_Load_DDS_Fact`; tạo thêm một micro-batch `10–15` dòng có cài lỗi để minh họa trực tiếp Quarantine và Task Scheduler.
- **Lý do giữ nguyên ở phiên bản hiện tại:**
  1. Đặt tham số theo từng package cho phép chạy độc lập từng package (`01`–`04`) khi gỡ lỗi.
  2. **Lưu ý kỹ thuật quan trọng về Guard `50062`:** Không đổi Guard `50062` trên `00_Master_Orchestrator` sang kiểm tra `'00_Master_Orchestrator'` khi `01_Ingest_CSV_To_RawStaging` vẫn giữ Guard `50002` — vì rerun Master sẽ hoặc vẫn bị chặn ở `50002`, hoặc nếu tắt `50002` sẽ sinh `BatchId` mới nạp trùng `40.687` dòng. Trong trường hợp `04_Load_DDS_Fact` lỗi giữa chừng, quy trình khôi phục an toàn đã có sẵn là chạy lại trực tiếp `04_Load_DDS_Fact.dtsx` (hai `Lookup` đều cấu hình `NoMatchBehavior = 1` *Redirect*, tự động bỏ qua dòng đã nạp).
  3. Micro-batch cài lỗi nếu nạp vào `HotelBooking_DW` thật sẽ làm lệch mốc đối soát `119.389`, nên chỉ dùng để demo riêng sau khi đã chốt ảnh và `.pbix`.
- **Phương án nâng cấp:** Khi làm việc trực tiếp trong Visual Studio (SSDT), cấu hình Project Connection Manager trên `Project.params` và tạo cơ chế *Resume-from-BatchId* trong Master Orchestrator thay vì nạp lại tệp CSV từ Package `01`.

### BL-04 — SCD Type 2 chọn lọc & Tách riêng `Dim_Agent` / `Dim_Company`
- **Tệp liên quan:** `sql/ddl/04_ddl_dds_dw.sql`, `ssis/HotelBooking_ETL/03_Load_DDS_Dimensions.dtsx`.
- **Nội dung đề xuất:** Bổ sung `effective_from`, `effective_to`, `is_current` (SCD Type 2) cho các Dimension có thể thay đổi theo thời gian và tách `Dim_Agent_Company` thành 2 bảng độc lập.
- **Lý do giữ nguyên ở phiên bản hiện tại:** Dữ liệu Kaggle 2015–2017 là snapshot lịch sử đã ẩn danh, chỉ chứa mã số nguyên `agent`/`company` mà không có tên đối tác, tỷ lệ hoa hồng hay lịch sử thay đổi thuộc tính. Giữ SCD Type 0/1 và `Dim_Agent_Company` gộp giúp giảm số phép `JOIN` và tránh các cột hiệu lực rỗng.
- **Phương án nâng cấp:** Áp dụng khi tích hợp danh mục CRM/PMS có thông tin mô tả đối tác và lịch sử thay đổi chính sách theo thời gian.

### BL-05 — Mở rộng Power BI Semantic Model & Trải nghiệm Dashboard
- **Tệp liên quan:** `bi/dashboards/HotelBooking_BI.SemanticModel/definition/relationships.tmdl`, `tables/_Measures.tmdl`, `HotelBooking_BI.Report/`.
- **Nội dung đề xuất:** Nối quan hệ `1:1` giữa `Mining_Cancellation_Predictions[booking_sk]` và `Fact_Hotel_Booking[booking_sk]`; đồng bộ Slicer giữa Trang 1 và Trang 2 (`syncGroup`); bổ sung DAX Time Intelligence (`YTD`, `SPLY`, `YoY %`); đưa measure Role-Playing inactive (`Bookings by Booking Date`) lên visual thực tế và dọn gọn các measure phụ chưa xuất hiện trên báo cáo.
- **Lý do giữ nguyên ở phiên bản hiện tại:**
  - Tách độc lập 5 bảng `[mining].*` giúp người xem không nhầm lẫn giữa tập kiểm thử dự báo `20%` (`23.878` đơn) với tập toàn bộ `100%` (`119.389` đơn) khi cắt lát theo bộ lọc toàn cục.
  - Dữ liệu năm `2015` chỉ có 6 tháng (`T7–T12`) và năm `2017` chỉ có 8 tháng (`T1–T8`), nên đặt chỉ số `YoY %` theo năm rất dễ gây diễn giải sai lệch; các chỉ số `YTD` và `MoM %` đã được trình bày rõ qua truy vấn SQL OLAP #8.
- **Phương án nâng cấp:** Thêm các measure `Same-Month YoY %` (chỉ so sánh trên các tháng giao nhau) và dựng thêm một trang phân tích theo `Booking Date` (`USERELATIONSHIP`) khi có dữ liệu đủ nhiều năm tròn.

### BL-06 — Data Mining: Kiểm định Temporal Split & Hiệu chỉnh Phân phối K-Means
- **Tệp liên quan:** `mining/run_data_mining.py`.
- **Nội dung đề xuất:**
  1. Bổ sung kịch bản **Temporal Split (`2015–2016 → 2017`)** hoặc **Group-aware Split** để đánh giá độ tổng quát hóa ngoài mẫu hoàn toàn không có bản sao trùng lặp liên tập *(ở cách chia ngẫu nhiên 80/20 hiện tại, khoảng `31,98%` tập kiểm thử có bản sao trùng 32 cột trong tập huấn luyện do `31.994` dòng đặt đoàn trùng lặp; ở Temporal Split tỷ lệ này là `0%`)*.
  2. Loại biến `booking_changes` khỏi K-Means và áp dụng `log1p`/winsorize cho `previous_cancellations` để khắc phục tình trạng cụm `High-Risk Repeat Cancellers` chỉ chiếm `180` đơn (`0,15%`).
- **Lý do giữ nguyên ở phiên bản hiện tại:** Script đã khóa tính tất định (`ORDER BY`), tách mặc định `--feature-set booking-time` kèm bảng đối chiếu độ nhạy, và báo cáo Chương 7 đã trình bày trung thực các giới hạn trên nhằm giữ khớp số liệu với tài liệu & 4 biểu đồ đã kiểm định.
- **Phương án nâng cấp:** Thêm tùy chọn `--split-strategy temporal` và biến đổi `FunctionTransformer(np.log1p)` cho các đặc trưng phân phối lệch nặng trong `run_data_mining.py`.

### BL-07 — Mở rộng Ngữ cảnh Phân tích & Caching cho `ai/app.py`
- **Tệp liên quan:** `ai/app.py`.
- **Nội dung đề xuất:** Bổ sung truy vấn phân rã theo `market_segment`, `deposit_type`, `top_countries` và bảng `[mining].[customer_clusters_summary]` vào `KPI_CONTEXT_JSON` để Gemini trả lời sâu hơn câu hỏi nguyên nhân hủy; dùng `@st.cache_resource` cho SQLAlchemy engine và `@st.cache_data` cho truy vấn bộ lọc thay vì khởi tạo/đóng lại sau mỗi tương tác.
- **Lý do giữ nguyên ở phiên bản hiện tại:** `ai/app.py` đã đạt trọn vẹn mục tiêu grounded KPI, khớp 100% 5 thẻ KPI điều hành với Trang 1 Power BI và giữ thời gian phản hồi nhanh, mã nguồn gọn nhẹ (~250 dòng) dễ giải thích khi vấn đáp.
- **Phương án nâng cấp:** Tách tầng truy vấn sang module `ai/queries.py` có cache TTL và bổ sung thêm nút tóm tắt điều hành theo 4 góc nhìn (Tổng quan, Kênh bán, Đặt cọc, Cụm hành vi).
