# Bộ slide thuyết trình — Hotel Booking Demand

[Bộ slide HTML](hotel_booking_demand.html) gồm **17 slide tiếng Việt**, tỷ lệ **16:9** (`1600×900`), phù hợp cho bài thuyết trình khoảng **12–15 phút**. Nội dung đồng bộ hoàn toàn với Chương 1 đến Chương 9 của [báo cáo đồ án](../reports/hotel_booking_demand_report.md): bài toán nghiệp vụ (`Q1`–`Q6`), dữ liệu nguồn, kiến trúc 5 package Pure SSIS (`00`–`04`), kho dữ liệu Galaxy Schema (`9` Dim + `2` Fact), Power BI Tabular OLAP 4 trang, 8 truy vấn SQL OLAP, Data Mining (CRISP-DM) và Generative AI (`Streamlit + Gemini`).

## Mở và trình chiếu

Mở trực tiếp `hotel_booking_demand.html` bằng Chrome, Edge hoặc Safari. Trên macOS, từ thư mục gốc dự án:

```bash
open docs/slides/hotel_booking_demand.html
```

Tệp HTML độc lập đã nhúng sẵn CSS, JavaScript và đủ **4 ảnh chụp Power BI thuần nghiệp vụ** (`powerbi_01_overview_branch.jpg` đến `powerbi_04_behavior_risk.jpg`) ở dạng base64; không cần cài đặt gói ngoài hay chạy bước build.

| Thao tác | Điều khiển |
| --- | --- |
| Slide tiếp / trước | `→` / `←`, `PageDown` / `PageUp`, nút điều hướng |
| Đầu / cuối bộ slide | `Home` / `End` |
| Mục lục có thumbnail | `O` hoặc nút `☰` |
| Toàn màn hình | `F` hoặc nút `⛶` |
| Ghi chú thuyết trình | `N` hoặc nút `N`; bấm lại để đóng |
| Phóng to ảnh Dashboard | Bấm vào ảnh tại các slide 10, 11, 12 hoặc 13 |
| Điều chỉnh ảnh phóng to | `+` / `−`, nút Vừa khung; cuộn khi phóng lớn |
| Đóng ảnh / ghi chú | `Esc` hoặc nút đóng |
| Mở thẳng một slide | Thêm `#s10` vào URL để mở slide 10 |

*(Ghi chú thuyết trình nằm trong cùng tệp HTML; tắt khung ghi chú trước khi chia sẻ toàn màn hình nếu không muốn hiển thị trước người nghe.)*

## Mạch trình bày (17 slide)

1. **Trang bìa** — Hệ thống BI, OLAP, Data Mining & Generative AI (`Hotel Booking Demand`)
2. **Bài toán & `Q1`–`Q6`** — Tỷ lệ hủy `37,04%` (`44.224` đơn, `€16,73M` giá trị hủy)
3. **Dữ liệu nguồn** — `119.390` bản ghi × `32` cột (`Resort H1` & `City H2`, `07/2015–08/2017`)
4. **Kiến trúc tổng thể** — Pure SSIS 5 packages → SQL Server DW → Power BI Tabular / SQL OLAP / Mining / Gemini AI
5. **Kho dữ liệu đa chiều (DDS)** — Galaxy Schema `9` Dimension và `2` Fact (`Fact_Hotel_Booking` & `Fact_Daily_Stay_Snapshot`)
6. **Ví dụ phân bổ lưu trú** — Minh họa `BK001` đi qua ranh giới hai tháng (`€240` tháng 7 + `€120` tháng 8)
7. **Kiểm soát chất lượng dữ liệu** — `119.390` → `119.389` sạch + `1` Quarantine (`ERR_NEGATIVE_ADR`), gắn cờ DQ minh bạch
8. **Pure SSIS 5 packages & Lập lịch tự động** — `00`→`04`, `FULL` (`78.703`) → `INCREMENTAL` (`40.687`), Duplicate Guard `50062` & Task Scheduler
9. **Tổng quan Power BI 4 trang (`Q1`–`Q6`)** — `18` bảng (`[dw]`+`[mining]`+`AI_Executive_Summary`), `42` DAX (`7` folders), `6` hierarchies, `44` visuals
10. **Power BI Trang 1** — Tổng quan, So sánh chi nhánh (`Q1`, `Q2`) & Khung Tóm tắt Điều hành AI
11. **Power BI Trang 2** — Thị trường, Kênh phân phối & Top 10 Quốc gia (`Q3`)
12. **Power BI Trang 3** — Chẩn đoán Hủy phòng & Công suất lưu trú theo ngày (`Q4`, `Q5`, Drill-Through)
13. **Power BI Trang 4** — Nhóm hành vi & Dự báo nguy cơ hủy (`Q6`, tích hợp `[mining].*`)
14. **Phân tích đa chiều OLAP** — Power BI Tabular (VertiPaq) & `8/8` truy vấn SQL Extension for OLAP
15. **Khai phá dữ liệu (CRISP-DM)** — Random Forest (`0,9374` + kiểm định rò rỉ `booking-time`), K-Means (`K=4`), FP-Growth (`Lift 2,70`)
16. **Ứng dụng Generative AI** — Streamlit + Gemini (`gemini-2.5-flash`) truy vấn KPI cố định trên `[dw]`
17. **Kết luận & Hướng hoàn thiện** — Tổng kết 3 trụ cột và hỏi đáp

Xem [hướng dẫn thuyết trình chi tiết](huong_dan_trinh_bay.md) để chuẩn bị lời nói cho từng slide.

## Nguồn dữ liệu và hình ảnh

- Phân tích, kiến trúc và số liệu: [báo cáo đồ án Chương 1–9](../reports/hotel_booking_demand_report.md), [SQL DDL](../../sql/ddl/), [SSIS 5 packages](../../ssis/HotelBooking_ETL/), [SQL OLAP](../../sql/olap/sql_olap_output.txt), [Data Mining](../../mining/README.md) và [Generative AI](../../ai/app.py).
- Giao diện Dashboard: 4 ảnh chụp Power BI thực tế trong [docs/reports/figures/](../reports/figures/), nhúng nguyên bản ở dạng base64.
- Lưu ý diễn giải: Doanh thu là giá trị phòng quy ước (`ADR × số đêm`), không thay thế số liệu kế toán hóa đơn; ví dụ `BK001` trên slide 6 là ví dụ giả định minh họa thiết kế phân bổ.
