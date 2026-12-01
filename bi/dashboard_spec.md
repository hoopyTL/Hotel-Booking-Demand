# Đặc tả Dashboard Power BI (`bi/dashboard_spec.md`)

Tài liệu mô tả kiến trúc Semantic Model và bố cục **4 trang Dashboard thuần nghiệp vụ** trong [HotelBooking_BI.pbip](dashboards/HotelBooking_BI.pbip) kết nối trực tiếp tới SQL Server **`HotelBooking_DW`** (hai schema `[dw]` và `[mining]`), trả lời trọn vẹn **6 câu hỏi nghiệp vụ (`Q1`–`Q6`)**.

---

## 1. Semantic Model (17 bảng, 17 quan hệ, 6 Hierarchies, 40 DAX Measures)

### 1.1. Tầng Data Warehouse (`[dw].*` — Galaxy / Star Schema)

| Dimension | Key | Fact column | Fact table |
|---|---|---|---|
| `Dim_Date` | `date_key` | `arrival_date_key` *(active)*, `booking_date_key`, `status_date_key` *(inactive)* | `Fact_Hotel_Booking` |
| `Dim_Date` | `date_key` | `stay_date_key` *(active)* | `Fact_Daily_Stay_Snapshot` |
| `Dim_Hotel` | `hotel_key` | `hotel_key` | Cả 2 Fact |
| `Dim_Country` | `country_key` | `country_key` | `Fact_Hotel_Booking` |
| `Dim_Market_Segment` | `market_segment_key` | `market_segment_key` | Cả 2 Fact |
| `Dim_Distribution_Channel` | `distribution_channel_key` | `distribution_channel_key` | `Fact_Hotel_Booking` |
| `Dim_Room_Type` | `room_type_key` | `reserved_room_type_key` *(active)*, `assigned_room_type_key` *(inactive)* | `Fact_Hotel_Booking` |
| `Dim_Room_Type` | `room_type_key` | `assigned_room_type_key` *(active)* | `Fact_Daily_Stay_Snapshot` |
| `Dim_Booking_Profile` | `booking_profile_key` | `booking_profile_key` | Cả 2 Fact |
| `Dim_Reservation_Status` | `reservation_status_key` | `reservation_status_key` | `Fact_Hotel_Booking` |
| `Dim_Agent_Company` | `agent_company_key` | `agent_company_key` | `Fact_Hotel_Booking` |

### 1.2. Tầng Khai phá dữ liệu (`[mining].*` — Standalone Analytical Tables cho Q6)
* `Mining_Customer_Clusters` (`mining.customer_clusters_summary`)
* `Mining_Cancellation_Predictions` (`mining.booking_cancellation_predictions`)
* `Mining_Feature_Importance` (`mining.feature_importance`)
* `Mining_Association_Rules` (`mining.association_rules`)
* `Mining_Model_Metrics` (`mining.model_evaluation_metrics`)

---

## 2. Ánh xạ 4 trang Dashboard với 6 câu hỏi nghiệp vụ (`Q1`–`Q6`)

### Trang 1 — `1. Tổng quan & Chi nhánh` (`Q1`, `Q2`)
* **Mục tiêu:** Theo dõi diễn biến nhu cầu, doanh thu thực tế, tỷ lệ hủy theo thời gian/mùa vụ và so sánh hiệu quả hai chi nhánh Resort Hotel vs City Hotel.
* **Nội dung chính:** 6 thẻ KPI điều hành (`Total Bookings`, `Total Actual Revenue`, `Total Lost Revenue`, `Cancellation Rate (%)`, `Weighted ADR`, `Total Room Nights Sold`); biểu đồ đường-cột xu hướng doanh thu thực tế, thất thoát & tỷ lệ hủy theo tháng/quý/năm (Drill-down `Date Hierarchy`); biến động theo mùa du lịch; so sánh trực tiếp Resort Hotel vs City Hotel (số đơn, ADR, doanh thu, tỷ lệ hủy); bộ lọc đa chiều (Năm, Khách sạn, Mùa, Phân khúc).

### Trang 2 — `2. Thị trường & Kênh bán` (`Q3`)
* **Mục tiêu:** Xác định phân khúc thị trường, kênh phân phối và thị trường khách (quốc gia) đóng góp doanh thu cao nhất và có tỷ lệ hủy cao nhất.
* **Nội dung chính:** Biểu đồ cột-đường so sánh doanh thu thực tế & tỷ lệ hủy theo Phân khúc thị trường (Drill-down `Market Segment Hierarchy`) và Kênh phân phối; Top 10 quốc gia dẫn đầu doanh thu thực tế vs doanh thu thất thoát bằng DAX `RANKX` động; ma trận chi tiết có Drill-down `Khu vực → Quốc gia`.

### Trang 3 — `3. Chẩn đoán Hủy & Lưu trú ngày` (`Q4`, `Q5`)
* **Mục tiêu:** Chẩn đoán nguyên nhân hủy phòng theo hành vi đặt phòng và theo dõi công suất đêm phòng thực tế theo ngày/tháng lưu trú (cuối tuần vs ngày thường).
* **Nội dung chính:** Tỷ lệ hủy & số đơn theo nhóm Lead Time (`0–7`, `8–30`, `31–90`, `91–180`, `181+` ngày); ma trận chính sách đặt cọc × loại khách hàng; so sánh tỷ lệ hủy khi có/không đổi hạng phòng (`is_room_changed`); biểu đồ đêm phòng & doanh thu phân bổ theo tháng/ngày thực lưu trú (`Fact_Daily_Stay_Snapshot`) tách rõ Đêm cuối tuần vs Đêm ngày thường; hỗ trợ **Drill-Through** từ Trang 1 & Trang 2.

### Trang 4 — `4. Nhóm hành vi & Nguy cơ hủy` (`Q6`)
* **Mục tiêu:** Phân khúc hành vi khách đặt phòng bằng K-Means và nhận diện nhóm đơn có nguy cơ hủy cao nhất từ mô hình học máy.
* **Nội dung chính:** 4 thẻ KPI khai phá (`4` cụm hành vi, `4.757` đơn `High Risk`, `Accuracy 85,85%`, `ROC-AUC 0,9354`); bộ lọc tương tác theo Chi nhánh, Phân khúc, Chính sách cọc; biểu đồ quy mô & tỷ lệ hủy của 4 cụm K-Means; phân tầng rủi ro (`High / Medium / Low Risk`); Top yếu tố chi phối hủy phòng (Feature Importance); bảng đối chiếu hiệu năng 3 mô hình & luật kết hợp rủi ro cao (Apriori/FP-Growth).
