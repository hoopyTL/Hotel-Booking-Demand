# Power BI Reporting & Dashboard (`bi/`)

Thư mục này chứa trọn bộ **Power BI Project (`.pbip`)** thuần nghiệp vụ khách sạn kết nối trực tiếp tới Data Warehouse **`HotelBooking_DW`** trên SQL Server (`.\SQLEXPRESS`), trả lời trọn vẹn **6 câu hỏi nghiệp vụ (`Q1`–`Q6`)** cho Ban Giám đốc, Phòng Kinh doanh & Bộ phận Quản trị Doanh thu.

## Cấu trúc thư mục

* [bi/dashboards/HotelBooking_BI.pbip](dashboards/HotelBooking_BI.pbip): File dự án Power BI chính — mở trực tiếp bằng **Power BI Desktop**.
* `bi/dashboards/HotelBooking_BI.SemanticModel/`: Mô hình ngữ nghĩa (**TMDL v4.0**) gồm:
  * **Power Query Parameters:** `SqlServerName` (`.\SQLEXPRESS`), `DatabaseName` (`HotelBooking_DW`) — dễ dàng đổi server khi chấm bài trên máy khác.
  * **18 bảng dữ liệu thuần nghiệp vụ:** 9 bảng `dw.Dim_*`, 2 bảng Fact (`dw.Fact_Hotel_Booking`, `dw.Fact_Daily_Stay_Snapshot`), 5 bảng kết quả khai phá dữ liệu (`mining.customer_clusters_summary`, `mining.booking_cancellation_predictions`, `mining.feature_importance`, `mining.association_rules`, `mining.model_evaluation_metrics`), bảng tóm tắt AI (`dw.AI_Executive_Summary`, tra cứu qua DAX `LOOKUPVALUE` không tạo quan hệ M:M) và bảng measure `_Measures`. *(Đã loại bỏ hoàn toàn các bảng log kỹ thuật ETL/DQ khỏi giao diện Dashboard người dùng cuối.)*
  * **17 Relationships:** Đầy đủ Star / Galaxy Schema `1:*` một chiều cho 2 bảng Fact (bao gồm Role-playing `Dim_Date` cho Arrival/Booking/Status/Stay Date và `Dim_Room_Type` cho Reserved/Assigned Room Type).
  * **6 Hierarchies:** `Date Hierarchy`, `Season Hierarchy`, `Hotel Hierarchy`, `Geography Hierarchy`, `Market Segment Hierarchy`, `Booking Profile Hierarchy`.
  * **42 DAX Measures:** Chia đúng 7 Display Folders (`01. Sản lượng đặt phòng`, `02. Doanh thu & Giá phòng`, `03. Vận hành & Khách hàng`, `04. Công suất lưu trú theo ngày`, `05. Chẩn đoán & Role-Playing`, `06. Khai phá & Nguy cơ hủy`, `07. Tóm tắt AI điều hành`).
* `bi/dashboards/HotelBooking_BI.Report/`: Báo cáo (**PBIR v4.0**) gồm **4 trang Dashboard (44 visuals) tiếng Việt ánh xạ 1–1 với `Q1`–`Q6`**:
  1. **`1. Tổng quan & Chi nhánh` (`Q1`, `Q2` — 15 visuals)** — 5 thẻ KPI điều hành (`Total Bookings`, `Total Actual Revenue`, `Total Lost Revenue`, `Cancellation Rate`, `Weighted ADR`), khung **Tóm tắt Điều hành AI** (hiển thị nhận định từ Gemini qua `LOOKUPVALUE` và tự động fallback DAX khi lọc thêm Mùa/Trạng thái), xu hướng doanh thu thực tế vs thất thoát & tỷ lệ hủy theo tháng/quý/năm (Drill-down `Date Hierarchy`), biến động theo mùa du lịch, so sánh trực tiếp Resort Hotel vs City Hotel và 4 bộ lọc (`Năm`, `Mùa`, `Khách sạn`, `Trạng thái`).
  2. **`2. Thị trường & Kênh bán` (`Q3` — 9 visuals)** — So sánh doanh thu thực tế & tỷ lệ hủy theo phân khúc thị trường (Drill-down), kênh phân phối, Top 10 thị trường khách (quốc gia) động theo DAX `RANKX`, và ma trận phân cấp `Khu vực → Quốc gia`.
  3. **`3. Chẩn đoán Hủy & Lưu trú ngày` (`Q4`, `Q5` — 11 visuals)** — Phân tích nguyên nhân hủy phòng theo nhóm Lead Time, chính sách đặt cọc × loại khách hàng, tỷ lệ đổi hạng phòng theo hạng phòng, kết hợp công suất đêm phòng thực lưu trú theo tháng & doanh thu phân bổ Đêm cuối tuần vs Đêm ngày thường từ `Fact_Daily_Stay_Snapshot`; hỗ trợ **Drill-Through** theo `Khách sạn` & `Phân khúc` từ Trang 1 & 2.
  4. **`4. Nhóm hành vi & Nguy cơ hủy` (`Q6` — 9 visuals)** — Trực quan hóa trực tiếp 5 bảng kết quả Data Mining (`[mining].*`): 4 thẻ KPI khai phá động, 4 cụm hành vi khách hàng (K-Means + tỷ lệ hủy gia quyền), phân tầng rủi ro hủy (`High / Medium / Low Risk`), Top yếu tố chi phối hủy phòng (Feature Importance) và bảng luật kết hợp (`FP-Growth`) có độ nâng (`Lift`) cao nhất.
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
