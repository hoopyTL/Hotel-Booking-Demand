# Hướng dẫn thuyết trình — Hotel Booking Demand (17 slide)

Tài liệu gợi ý lời dẫn cho bài trình bày khoảng **12–15 phút** theo đúng 17 slide của [hotel_booking_demand.html](hotel_booking_demand.html). Các điểm nhấn đều gắn trực tiếp với số liệu đã đối soát trong kho dữ liệu và báo cáo.

## Slide 1 — Trang bìa (~30 giây)
Giới thiệu tổng quan đề tài xây dựng hệ thống Business Intelligence tích hợp OLAP, Data Mining và Generative AI trên bộ dữ liệu *Hotel Booking Demand* (`119.390` bản ghi, giai đoạn `07/2015–08/2017`). Nêu khái quát 4 khối chính: Pure SSIS 5 packages + SQL Server DDS, Power BI Tabular OLAP 4 trang (`Q1`–`Q6`), SQL OLAP + CRISP-DM Data Mining và Streamlit + Gemini AI.

## Slide 2 — Bài toán & 6 câu hỏi nghiệp vụ `Q1`–`Q6` (~45 giây)
Nhấn mạnh bài toán cốt lõi: tỷ lệ hủy và No-Show đạt **`37,04%`** (`44.224 / 119.389` booking), tương ứng **`€16,73M`** giá trị booking hủy. Hệ thống tập trung trả lời 6 câu hỏi thuần nghiệp vụ khách sạn (`Q1`–`Q6`), tách biệt các bảng kỹ thuật ETL khỏi giao diện người dùng cuối.

## Slide 3 — Dữ liệu nguồn (~45 giây)
Trình bày quy mô bộ dữ liệu Kaggle (António et al., 2019): `119.390` dòng × `32` thuộc tính của `Resort Hotel` (`H1`, Algarve, `40.060` dòng) và `City Hotel` (`H2`, Lisbon, `79.330` dòng). Lưu ý đặc thù dữ liệu đã ẩn danh PII (không có `booking_id`/`customer_id` tự nhiên) và phạm vi không đủ 12 tháng ở năm 2015 (`T7–T12`) và 2017 (`T1–T8`).

## Slide 4 — Kiến trúc tổng thể (~1 phút)
Đọc sơ đồ từ trái sang phải: CSV nguồn (`FULL` 2015–2016 và `INCREMENTAL` 2017 / `data/incoming/`) đi qua **5 package Pure SSIS Data Flow (`00`–`04`)** cùng **Windows Task Scheduler** vào SQL Server `HotelBooking_DW` theo kiến trúc Kimball `Staging → DDS` (`[stg]`, `[dw]`, `[meta]`, `[mining]`). Từ `[dw]` cấp trực tiếp dữ liệu cho 4 tầng khai thác: Power BI Tabular OLAP 4 trang, 8 truy vấn SQL OLAP, Python Data Mining và Streamlit + Gemini AI. *(Nếu hội đồng hỏi về Mage.ai/dbt theo đề gốc, trích bảng ánh xạ 1-1: điều phối/lịch/log bằng SSIS + Task Scheduler + `[meta]`; làm sạch/test/đối soát bằng Package 02 + cổng kiểm toán SQL `50004–50055`.)*

## Slide 5 — Kho dữ liệu đa chiều DDS (~1 phút)
Giải thích thiết kế **Galaxy Schema** gồm **9 Dimension** và **2 Fact**: `Fact_Hotel_Booking` (`119.389` dòng, grain = 1 đơn đặt phòng) và `Fact_Daily_Stay_Snapshot` (`255.030` dòng, grain = 1 đêm thực lưu trú của đơn `Check-Out`), dùng chung 5 Conformed Dimensions (`Dim_Date` 4 vai trò, `Dim_Hotel`, `Dim_Room_Type` 2 vai trò, `Dim_Market_Segment`, `Dim_Booking_Profile`). Nhấn mạnh lý do không nạp qua tầng trung gian 3NF (nguồn duy nhất từ 1 PMS, nạp trực tiếp Staging → DDS gọn và giữ nguyên 100% độ chính xác đối soát).

## Slide 6 — Ví dụ phân bổ lưu trú `BK001` (~45 giây)
Dùng ví dụ giả định `BK001` (`30/07/2016 → 02/08/2016`, `3` đêm × `€120 = €360`) để minh họa sự cần thiết của bảng Fact thứ hai: `Fact_Hotel_Booking` giữ nguyên 1 đơn (`€360`) nhằm tránh double-counting số đơn/số khách và giữ `715` đơn day-use `0` đêm; `Fact_Daily_Stay_Snapshot` phân bổ đúng `€240` cho tháng 7 và `€120` cho tháng 8 theo từng đêm lịch thực tế.

## Slide 7 — Kiểm soát chất lượng dữ liệu (~45 giây)
Trình bày 3 nguyên tắc xử lý trong Package `02` (`Conditional Split` + `Derived Column`): (1) chuẩn hóa `NA`/`NULL`/`Undefined` về `0`/`UNK`/`SC`/`Unknown`; (2) cách ly đúng **`1`** dòng `ERR_NEGATIVE_ADR` (`adr = -6,38`) sang `stg.hotel_bookings_error`; (3) bảo toàn **`31.994`** dòng trùng lặp, `1` dòng `adr = 5400` và `180` dòng `0` khách kèm cờ DQ minh bạch để lọc động ở tầng BI/Mining thay vì xóa mù quáng.

## Slide 8 — Pure SSIS 5 packages & Lập lịch tự động (~1 phút)
Trình bày chuỗi điều phối `00_Master_Orchestrator` → `01_Ingest` → `02_Validate_Clean` → `03_Load_DDS_Dimensions` → `04_Load_DDS_Fact` (`5/5` package chuẩn `SQLServer2022` / `DontSaveSensitive`, `10` log `SUCCESS`, watermark `2017-08-31`). Nêu rõ cơ chế `FULL` (`78.703` dòng) → `INCREMENTAL` (`40.687` dòng), Duplicate Guard `50062`/`50002` kiểm tra cả đường dẫn lẫn tên tệp gốc, và Windows Task Scheduler tự động quét `data/incoming/` chuyển sang `archive/` hoặc `failed/`.

## Slide 9 — Tổng quan Power BI 4 trang (`Q1`–`Q6`) (~45 giây)
Giới thiệu Semantic Model thuần nghiệp vụ (`18` bảng `[dw]`+`[mining]`+`AI_Executive_Summary`, `17` quan hệ `1:*` không M:M, `6` hierarchies, `42` DAX measures trong đúng `7` Display Folders, `44` visuals trên `4` trang, đã tách sạch bảng log kỹ thuật ETL/DQ khỏi giao diện kinh doanh).

## Slide 10 — Power BI Trang 1: Tổng quan & Chi nhánh (`Q1`, `Q2`) (~1 phút)
Bấm phóng to ảnh khi trình bày. Chỉ ra 5 thẻ KPI điều hành (`119K` đơn, `€26M` doanh thu thực tế, `€17M` thất thoát hủy, `37,0%` hủy, `€101,93` Weighted ADR), khung **Tóm tắt Điều hành AI** ngay dưới 5 thẻ KPI (đọc nhận định Gemini từ `dw.AI_Executive_Summary` qua `LOOKUPVALUE` và tự fallback về DAX khi lọc thêm Mùa/Trạng thái), tính mùa vụ đỉnh tháng 7–8 (Mùa Hạ), và bảng đối chiếu chi tiết hai chi nhánh: `City Hotel` (`79.330` đơn, hủy `41,7%`, `€14,39M`) vs `Resort Hotel` (`40.059` đơn, hủy `27,8%`, `€11,60M`, lưu trú dài hơn `4,14` đêm).

## Slide 11 — Power BI Trang 2: Thị trường & Kênh bán (`Q3`) (~45 giây)
Bấm phóng to ảnh. Chỉ ra `Online TA` dẫn đầu cả doanh thu thực và thất thoát; `Groups` có tỷ lệ hủy vượt `60%`; kênh `TA/TO` áp đảo sản lượng trong khi `Direct` và `Corporate` hủy thấp hơn hẳn. Nhấn mạnh Top 10 quốc gia động (`RANKX`): Bồ Đào Nha (`PRT`) có thất thoát `€8,6M` cao gấp hơn 1,5 lần doanh thu thực (`€5,5M`), theo sau là `GBR`, `FRA`, `ESP`, `DEU`.

## Slide 12 — Power BI Trang 3: Chẩn đoán Hủy & Lưu trú ngày (`Q4`, `Q5`) (~1 phút)
Bấm phóng to ảnh. Nửa trên chẩn đoán nguyên nhân hủy: `Lead Time` trung bình của đơn hủy (`144,8` ngày) cao gần gấp đôi đơn hoàn tất (`80,0` ngày); chính sách `Non Refund` hủy gần `100%` (gắn với nhóm đoàn/đại lý đặt sớm). Nửa dưới minh họa `Fact_Daily_Stay_Snapshot` (`255.030` đêm thực ở): trục thời gian kéo sang tận **`2017-09`** nhờ phân bổ qua ranh giới tháng, và doanh thu ngày thường vượt trội cuối tuần ở cả hai khách sạn. Giới thiệu tính năng chuột phải **Drill-Through** từ Trang 1 & 2.

## Slide 13 — Power BI Trang 4: Nhóm hành vi & Nguy cơ hủy (`Q6`) (~45 giây)
Bấm phóng to ảnh. Giới thiệu việc đưa trực tiếp 5 bảng `[mining].*` lên Power BI: 4 thẻ KPI đọc động, 4 cụm K-Means kèm tỷ lệ hủy gia quyền (`Cluster Cancel Rate`), phân tầng `High / Medium / Low Risk`, Top Feature Importance và bảng luật kết hợp `FP-Growth` (`Lift 2,70`).

## Slide 14 — Phân tích đa chiều OLAP (~45 giây)
Giải thích mô hình OLAP kép: **Power BI Tabular (VertiPaq)** đảm nhiệm tương tác đa chiều thời gian thực (`Roll-up`, `Drill-down`, `Slice`, `Dice`, `Pivot`, `Drill-through`) kết hợp bộ **`8/8` truy vấn SQL Extension for OLAP** (`ROLLUP`, `CUBE`, `GROUPING SETS`, `PIVOT`, Window `LAG`/`YTD`) đối soát khớp từng cent (`€25.996.324,21`, `City €14,39M` vs `Resort €11,60M`, `Non Refund 99,36%`).

## Slide 15 — Khai phá dữ liệu CRISP-DM (`Q6`) (~1 phút)
Trình bày 3 bài toán trong `mining/run_data_mining.py`: (1) Phân lớp Random Forest đạt `ROC-AUC 0,9374` / `Accuracy 86,10%` trên đợt chạy lưu gần nhất, đồng thời nêu bật bước kiểm định rò rỉ thời điểm (**mặc định `--feature-set booking-time`** loại 3 biến hậu-đặt phòng `required_car_parking_spaces`, `is_room_changed`, `booking_changes` + bảng đối chiếu độ nhạy); (2) Phân cụm K-Means (`K=4`, `119.388` đơn, `Silhouette 0,2015`); (3) Luật kết hợp `FP-Growth` (`Min Support >= 5%`, `Lift 2,70`).

## Slide 16 — Ứng dụng Generative AI (`Power BI + Streamlit + Gemini`) (~45 giây)
Trình bày kiến trúc AI hai lớp an toàn trên `[dw]`: (1) `ai/generate_executive_summaries.py` sinh trước 12 nhận định Gemini vào `dw.AI_Executive_Summary` để hiển thị trực tiếp trên Power BI Trang 1 qua `LOOKUPVALUE` (không tạo quan hệ M:M, tự fallback về DAX khi lọc đa chiều); (2) `ai/app.py` (Streamlit + `gemini-2.5-flash`, `temperature = 0,2`) đồng bộ 5 thẻ KPI chính khớp 100% Power BI và cho phép hỏi đáp tiếng Việt tự do chỉ dựa trên `KPI_CONTEXT_JSON` — LLM không bao giờ thấy dữ liệu thô và không được sinh SQL.

## Slide 17 — Kết luận & Hỏi đáp (~30 giây)
Chốt lại 3 trụ cột giá trị của hệ thống: (1) Pure SSIS 5 packages + Galaxy Schema giữ đúng grain & kiểm toán tự động; (2) Power BI Tabular OLAP 4 trang + SQL OLAP khớp 100%; (3) Data Mining (có kiểm soát rò rỉ thời điểm) + Generative AI giải thích KPI an toàn. Mời hội đồng đặt câu hỏi.

## Gợi ý trả lời nhanh 5 câu hỏi hội đồng dễ gặp
1. **Vì sao dùng Pure SSIS 5 packages thay cho Mage.ai + dbt (và bỏ NDS 3NF / SSAS)?**
   Dữ liệu đến từ một nguồn PMS duy nhất nên kiến trúc Kimball `Staging → DDS` gọn, dễ bảo trì và tránh thừa tầng; mọi yêu cầu chức năng của đề bài (Full/Incremental, lập lịch, Audit Log, DQ tests, Lineage, Tabular OLAP) đều ánh xạ 1–1 vào 5 package SSIS + Windows Task Scheduler + `[meta]` + Power BI VertiPaq + 8 SQL OLAP (xem Bảng 1.3 báo cáo).
2. **Vì sao 9 bảng Dimension dùng SCD Type 0/1 mà không dùng SCD Type 2?**
   Bộ dữ liệu Kaggle 2015–2017 là tập lịch sử snapshot đã ẩn danh, không có định danh khách hàng duy nhất hay bảng danh mục thay đổi thuộc tính theo thời gian; dùng SCD Type 0/1 (bổ sung thành viên mới qua Surrogate Key) giúp lược đồ gọn và tránh các cột hiệu lực rỗng.
3. **Vì sao tổng đêm cuối tuần ở `Fact_Hotel_Booking` (`69.823`) khác `Fact_Daily_Stay_Snapshot` (`72.718`)?**
   Tổng số đêm thực tế (`255.030`) và tổng doanh thu (`€25.996.324,21`) khớp tuyệt đối từng cent; riêng nhãn cuối tuần trong cột gốc CSV của PMS bị lệch thứ (đếm đêm CN & T2 thay vì T7 & CN), còn `Fact_Daily_Stay_Snapshot` dùng lịch chuẩn ISO T7/CN từ `Dim_Date` nên đúng hơn cho báo cáo theo ngày lịch.
4. **Chỉ số trên Power BI và ứng dụng Streamlit AI có khớp nhau không?**
   Khớp tuyệt đối trên cả 5 thẻ KPI điều hành ở đầu trang (`119.389` đơn, `44.224` đơn hủy & No-Show = `37,0%`, `€25.996.324` doanh thu thực tế, `€16.727.237` tổng thất thoát và `€101,93` Weighted ADR). Ngoài ra khung phân rã bên phải của Streamlit hiển thị thêm tách riêng `Canceled` (`43.017`) với `No-Show` (`1.207`) và chỉ số tham khảo `Revenue at risk*` (`€16.721.837`, loại 1 đơn ngoại lai `adr = 5400`).
5. **Mô hình dự đoán hủy có bị rò rỉ dữ liệu không, và nếu SSIS lỗi ở bước Fact thì khôi phục thế nào?**
   - *Data Mining:* Đã loại sạch cột kết cục (`reservation_status`, doanh thu) và đặt mặc định `--feature-set booking-time` loại 3 biến hậu-đặt phòng (`required_car_parking_spaces`, `is_room_changed`, `booking_changes`); đồng thời ghi nhận rõ `31,98%` tập kiểm thử ngẫu nhiên trùng 32 cột do đặt đoàn (`31.994` dòng trùng) và đề xuất kiểm thử theo lát cắt thời gian (`2015–2016 → 2017`).
   - *SSIS Recovery:* Nếu `01`–`03` thành công mà `04_Load_DDS_Fact` lỗi, chỉ cần sửa nguyên nhân rồi chạy lại lẻ `04_Load_DDS_Fact.dtsx` với đúng `SourceBatchId` (nhờ `Lookup NoMatch Redirect` chống trùng khóa nên không bị nhân đôi dòng; cột `rows_inserted` là tổng bản ghi vật lý nạp vào cả hai bảng Fact).

## Phím hỗ trợ trình chiếu
`→` / `←` chuyển slide · `O` mở mục lục · `N` mở/tắt ghi chú · `F` toàn màn hình · Bấm ảnh (slide 10–13) để phóng to (`+`/`−`/`Esc`).
