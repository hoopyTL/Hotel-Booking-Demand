# Power BI Reporting & Dashboard (`bi/`)

Thư mục này chứa trọn bộ **Power BI Project (`.pbip`)** thuần nghiệp vụ khách sạn kết nối trực tiếp tới Data Warehouse **`HotelBooking_DW`** trên SQL Server (`.\SQLEXPRESS`), trả lời trọn vẹn **6 câu hỏi nghiệp vụ (`Q1`–`Q6`)** cho Ban Giám đốc, Phòng Kinh doanh & Bộ phận Quản trị Doanh thu.

## Cấu trúc thư mục

* [bi/dashboards/HotelBooking_BI.pbip](dashboards/HotelBooking_BI.pbip): File dự án Power BI chính — mở trực tiếp bằng **Power BI Desktop**.
* `bi/dashboards/HotelBooking_BI.SemanticModel/`: Mô hình ngữ nghĩa (**TMDL v4.0**) gồm:
  * **Power Query Parameters:** `SqlServerName` (`.\SQLEXPRESS`), `DatabaseName` (`HotelBooking_DW`) — dễ dàng đổi server khi chấm bài trên máy khác.
  * **17 bảng dữ liệu thuần nghiệp vụ:** 9 bảng `dw.Dim_*`, 2 bảng Fact (`dw.Fact_Hotel_Booking`, `dw.Fact_Daily_Stay_Snapshot`), 5 bảng kết quả khai phá dữ liệu (`mining.customer_clusters_summary`, `mining.booking_cancellation_predictions`, `mining.feature_importance`, `mining.association_rules`, `mining.model_evaluation_metrics`) và bảng measure `_Measures`. *(Đã loại bỏ hoàn toàn các bảng log kỹ thuật ETL/DQ khỏi giao diện Dashboard người dùng cuối.)*
  * **17 Relationships:** Đầy đủ Star / Galaxy Schema cho 2 bảng Fact (bao gồm Role-playing `Dim_Date` cho Arrival/Booking/Status/Stay Date và `Dim_Room_Type` cho Reserved/Assigned Room Type).
  * **6 Hierarchies:** `Date Hierarchy`, `Season Hierarchy`, `Hotel Hierarchy`, `Geography Hierarchy`, `Market Segment Hierarchy`, `Booking Profile Hierarchy`.
  * **40 DAX Measures:** Chia 6 Display Folders (`01. Booking Volume`, `02. Revenue & Pricing`, `03. Operational & Guest`, `04. Daily Occupancy`, `05. Diagnostic & Role-Playing`, `06. Khai phá & Nguy cơ hủy`).
* `bi/dashboards/HotelBooking_BI.Report/`: Báo cáo (**PBIR v4.0**) gồm **4 trang Dashboard tiếng Việt ánh xạ 1–1 với `Q1`–`Q6`**:
  1. **`1. Tổng quan & Chi nhánh` (`Q1`, `Q2`)** — 6 thẻ KPI điều hành, xu hướng doanh thu thực tế vs thất thoát & tỷ lệ hủy theo tháng/quý/năm (Drill-down `Date Hierarchy`), biến động theo mùa du lịch, so sánh trực tiếp Resort Hotel vs City Hotel (số đơn, ADR, doanh thu, tỷ lệ hủy) và bộ lọc đa chiều.
  2. **`2. Thị trường & Kênh bán` (`Q3`)** — So sánh doanh thu thực tế & tỷ lệ hủy theo phân khúc thị trường (Drill-down), kênh phân phối, Top 10 thị trường khách (quốc gia) động theo DAX `RANKX`, và ma trận phân cấp `Khu vực → Quốc gia`.
  3. **`3. Chẩn đoán Hủy & Lưu trú ngày` (`Q4`, `Q5`)** — Phân tích nguyên nhân hủy phòng theo nhóm Lead Time, chính sách đặt cọc × loại khách hàng, tình trạng đổi hạng phòng (`is_room_changed`), kết hợp biến động số đêm phòng có khách & doanh thu thực lưu trú theo ngày/tháng (Cuối tuần vs Ngày thường) từ `Fact_Daily_Stay_Snapshot`; hỗ trợ **Drill-Through** từ Trang 1 & 2.
  4. **`4. Nhóm hành vi & Nguy cơ hủy` (`Q6`)** — Trực quan hóa trực tiếp 5 bảng kết quả Data Mining (`[mining].*`): 4 cụm hành vi khách hàng (K-Means), phân tầng rủi ro hủy (`High / Medium / Low Risk`), Top yếu tố chi phối hủy phòng (Feature Importance), bảng đối chiếu hiệu năng mô hình & luật kết hợp (Apriori) có độ nâng (Lift) cao nhất.
* [bi/dax_measures.md](dax_measures.md): Tài liệu công thức DAX tham khảo.

---

## Hướng dẫn mở & xuất file `.pbix` để nộp

1. Đảm bảo SQL Server (`.\SQLEXPRESS`) đang chạy và database `HotelBooking_DW` đã có dữ liệu (`dw.*` từ SSIS và `mining.*` từ Data Mining).
2. Mở file [bi/dashboards/HotelBooking_BI.pbip](dashboards/HotelBooking_BI.pbip) bằng **Power BI Desktop**.
3. Bấm nút **Refresh** trên thanh Home để nạp dữ liệu từ `HotelBooking_DW` vào mô hình.
   * *(Nếu Power BI hỏi quyền kết nối SQL Server, chọn **Windows → Use my current credentials → Connect**, và chấp nhận kết nối không mã hóa nếu dùng `.\SQLEXPRESS` nội bộ.)*
   * *(Nếu máy khác dùng tên SQL Server khác `.\SQLEXPRESS`, vào **Transform data → Edit parameters** để sửa `SqlServerName`.)*
4. Kiểm tra đủ 4 trang Dashboard, thử thao tác lọc (Slicers), Drill-down trên biểu đồ/ma trận và chuột phải **Drill-through** sang trang 3.
5. Vào **File → Save As**, chọn định dạng **Power BI files (`.pbix`)** và lưu thành `bi/dashboards/HotelBooking_BI.pbix` để nộp bài theo yêu cầu đề.
