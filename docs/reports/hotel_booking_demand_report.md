# BÁO CÁO ĐỒ ÁN BUSINESS INTELLIGENCE

## Hệ thống phân tích nhu cầu đặt phòng khách sạn Hotel Booking Demand

**Trường:** Trường Đại học Khoa học Tự nhiên - Đại học Quốc gia TPHCM  
**Khoa:** Khoa Công nghệ Thông tin  
**Môn học:** Hệ thống thông tin phục vụ trí tuệ kinh doanh  
**Giảng viên hướng dẫn:** Hồ Thị Hoàng Vy, Tiết Gia Hồng  
**Nhóm thực hiện:** 08  
**Sinh viên thực hiện:** 22127107 Nguyễn Thế Hiển; 23127182 Nguyễn Trường Duy; 23127192 Nguyễn Văn Hộp; 23127328 Nguyễn Quốc Bảo  
**Thời gian:** TP. Hồ Chí Minh, tháng 11 năm 2026

## Tóm tắt

Đề tài xây dựng hệ thống Business Intelligence phục vụ phân tích nhu cầu đặt phòng, tình trạng hủy phòng và doanh thu quy ước của hai khách sạn tại Bồ Đào Nha trên bộ dữ liệu Hotel Booking Demand. Hệ thống sử dụng SQL Server Integration Services (SSIS) với 5 package Pure SSIS Data Flow (`00`–`04`) kết hợp lập lịch tự động Windows Task Scheduler để thu thập, kiểm định chất lượng và nạp dữ liệu trực tiếp từ Staging vào kho dữ liệu đa chiều DDS trên SQL Server. Power BI đảm nhiệm đồng thời vai trò Semantic Model Tabular OLAP (VertiPaq) và trực quan hóa 4 trang thuần nghiệp vụ (`Q1`–`Q6`), kết hợp bộ 8 truy vấn SQL Extension for OLAP, pipeline Python Data Mining (CRISP-DM) và ứng dụng Generative AI (`Streamlit + Gemini`) diễn giải KPI tổng hợp trực tiếp từ schema `dw`.

Trên 119.390 dòng dữ liệu nguồn, thiết kế kho dữ liệu gồm 9 Dimension và 2 Fact (Galaxy Schema) nhằm bảo toàn grain giao dịch đặt phòng, đồng thời hỗ trợ phân bổ doanh thu và công suất phòng theo từng đêm lưu trú thực tế. Kết quả SQL OLAP và đối soát DW đã xác nhận 119.389 booking hợp lệ (cách ly 1 dòng ADR âm), 44.224 booking bị hủy hoặc No-Show (`37,04%`), 255.030 đêm lưu trú thực tế, doanh thu quy ước `25.996.324,21 EUR` và giá trị kỳ vọng của booking hủy `16.727.237,12 EUR`. Trên đợt chạy Data Mining thực tế ở chế độ chuẩn không rò rỉ thời điểm (`booking-time`, 22 đặc trưng), Random Forest đạt Accuracy `84,76%` và ROC-AUC `0,9227` (đối chiếu kiểm định độ nhạy chế độ `operational` 25 đặc trưng đạt `85,84%` và `0,9354`).

Báo cáo trình bày đầy đủ quá trình khảo sát dữ liệu, thiết kế kho dữ liệu, triển khai 5 package SSIS, lập lịch nạp tự động, phân tích Power BI Tabular OLAP / SQL OLAP, Data Mining và Generative AI. Toàn bộ pipeline 5 package SSIS (biên dịch `.ispac` 0 lỗi, xác nhận 16/16 bản ghi `SUCCESS` trong `meta.etl_batch_log`), kiểm định Data Mining `booking-time`, sinh live `12/12` tóm tắt `gemini-3.5-flash-lite` vào `dw.AI_Executive_Summary` và 4 trang Power BI (`45` visuals) đã được chạy kiểm chứng hoàn chỉnh trên môi trường Windows.

**Từ khóa:** Business Intelligence, SSIS, SQL Server, Data Warehouse, Galaxy Schema, Power BI, Tabular OLAP, SQL OLAP, Data Mining, Generative AI, Hotel Booking Demand.

## Mục lục

1. [Tổng quan đề tài và yêu cầu phân tích](#chuong-1)
2. [Khảo sát và đánh giá chất lượng dữ liệu](#chuong-2)
3. [Thiết kế kho dữ liệu đa chiều](#chuong-3)
4. [Thiết kế và triển khai quy trình ETL bằng SSIS](#chuong-4)
5. [Xây dựng ứng dụng phân tích trên Power BI](#chuong-5)
6. [Phân tích đa chiều OLAP với Power BI Tabular và SQL OLAP](#chuong-6)
7. [Khai phá dữ liệu và diễn giải kết quả](#chuong-7)
8. [Ứng dụng Generative AI trong phân tích KPI](#chuong-8)
9. [Đánh giá hệ thống và kết luận](#chuong-9)
10. [Tài liệu tham khảo](#tai-lieu-tham-khao)
11. [Phụ lục triển khai và minh chứng](#phu-luc)

## Danh mục từ viết tắt

| Từ viết tắt | Diễn giải |
| --- | --- |
| BI | Business Intelligence, hệ thống hỗ trợ phân tích và ra quyết định |
| ETL | Extract, Transform, Load, trích xuất, chuyển đổi và nạp dữ liệu |
| SSIS | SQL Server Integration Services |
| DW / DDS | Data Warehouse / Dimensional Data Store |
| DQ | Data Quality, chất lượng dữ liệu |
| KPI | Key Performance Indicator, chỉ số phục vụ đánh giá |
| DAX | Data Analysis Expressions, ngôn ngữ công thức của Semantic Model |
| OLAP | Online Analytical Processing, phân tích dữ liệu đa chiều |
| ADR | Average Daily Rate, đơn giá bình quân theo đêm |
| ALOS | Average Length of Stay, thời gian lưu trú trung bình |
| LLM | Large Language Model, mô hình ngôn ngữ lớn |
| ROC-AUC | Diện tích dưới đường cong ROC đánh giá phân biệt hai lớp |

## Danh mục bảng

- Bảng 0.1. Phân công nhiệm vụ và đánh giá mức độ hoàn thành từng thành viên Nhóm 08
- Bảng 0.2. Đánh giá tổng thể hiệu quả làm việc của toàn Nhóm 08
- Bảng 1.1. Nhóm thuộc tính của dữ liệu nguồn
- Bảng 1.2. Dữ liệu mẫu thực tế (5 dòng đầu tiên trích từ `hotel_bookings.csv`)
- Bảng 1.3. Các câu hỏi nghiệp vụ khách sạn
- Bảng 1.4. Công cụ sử dụng và phiên bản môi trường triển khai
- Bảng 1.5. Đối chiếu phạm vi công nghệ triển khai với yêu cầu đề bài gốc
- Bảng 2.1. Ma trận chất lượng dữ liệu và phương án xử lý
- Bảng 3.1. Base measures và tính chất tổng hợp
- Bảng 3.2. Calculated measures phục vụ phân tích
- Bảng 3.3. Ví dụ booking trước khi phân bổ theo đêm
- Bảng 3.4. Kết quả phân bổ một booking theo ngày
- Bảng 3.5. Khóa và grain trong mô hình vật lý
- Bảng 3.6. So sánh quyết định nạp trực tiếp Staging sang DDS theo kiến trúc Kimball
- Bảng 4.1. Vận hành mốc Watermark (`meta.etl_watermark`) và so sánh chiến lược quản lý mốc nạp
- Bảng 4.2. Năm package SSIS và trách nhiệm
- Bảng 4.3. Hai batch mô phỏng nạp dữ liệu
- Bảng 4.4. Trích xuất Nhật ký thực thi ETL thực tế (`meta.etl_batch_log`) trên SQL Server
- Bảng 4.5. Bằng chứng kiểm soát chất lượng (`meta.data_quality_log` và `stg.hotel_bookings_error`, Batch #13)
- Bảng 5.1. Các hierarchy của Semantic Model
- Bảng 6.1. Thao tác OLAP và ứng dụng trong đề tài
- Bảng 6.2. Kết quả theo năm nhận phòng
- Bảng 6.3. So sánh hai khách sạn
- Bảng 6.4. So sánh các kênh phân phối toàn tập
- Bảng 7.1. Kết quả các mô hình phân lớp (chế độ chuẩn `booking-time`, 22 đặc trưng không rò rỉ)
- Bảng 7.2. Mười đặc trưng có importance cao trong Random Forest (chế độ `booking-time` không rò rỉ)
- Bảng 7.2b. Kiểm định độ nhạy rò rỉ thời điểm (`Booking-Time` vs `Pre-Arrival Operational`)
- Bảng 7.3. Đặc trưng bốn cụm booking (`K = 4`, `119.388` dòng)
- Bảng 7.4. Một số luật kết hợp tiêu biểu đã lưu (`Min Support >= 5%`, `Lift > 1.15`)
- Bảng 8.1. Tiêu chí cho chức năng Generative AI
- Bảng 9.1. Phạm vi đánh giá các thành phần
- Bảng B.1. Danh mục 45 DAX measures
- Bảng D.1. Minh chứng và vị trí đối chiếu

## Danh mục hình

- Hình 1.1. Kiến trúc tổng thể hệ thống BI
- Hình 3.1. Lược đồ sao bảng dữ kiện giao dịch đặt phòng (`Fact_Hotel_Booking`)
- Hình 3.2. Lược đồ sao bảng dữ kiện phân bổ lưu trú theo ngày (`Fact_Daily_Stay_Snapshot`)
- Hình 3.3. Sơ đồ quan hệ thực thể vật lý (Physical ERD) của DDS Galaxy Schema
- Hình 4.1. Luồng tổng thể Source → Staging → DDS và trụ Metadata
- Hình 4.2. Kiến trúc điều phối Control Flow 5 package Pure SSIS
- Hình 4.3. Sơ đồ Control Flow và Data Flow chi tiết giai đoạn Staging & Kiểm định chất lượng (`01` → `02`)
- Hình 4.4. Sơ đồ Data Flow chi tiết nạp 9 Dimension (`03`) và 2 bảng Fact (`04`)
- Hình 5.1. Ảnh chụp Power BI Trang 1 — Tổng quan & So sánh chi nhánh (`Q1`, `Q2`)
- Hình 5.2. Ảnh chụp Power BI Trang 2 — Thị trường, Kênh phân phối & Quốc gia (`Q3`)
- Hình 5.3. Ảnh chụp Power BI Trang 3 — Chẩn đoán Hủy phòng & Lưu trú theo ngày (`Q4`, `Q5`)
- Hình 5.4. Ảnh chụp Power BI Trang 4 — Nhóm hành vi & Dự báo nguy cơ hủy (`Q6`)
- Hình 7.1. ROC và confusion matrix của các mô hình phân lớp
- Hình 7.2. Silhouette và tỷ lệ hủy theo cụm booking
- Hình 8.1. Luồng kiến trúc Generative AI hai lớp an toàn với Gemini (`gemini-3.5-flash-lite`)

<a id="chuong-1"></a>

## Chương 1 Tổng quan đề tài và yêu cầu phân tích

### 1.1. Nguồn dữ liệu & Công ty lưu trữ

- **Tên bộ dữ liệu:** Hotel Booking Demand
- **Đường dẫn Kaggle:** `https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand`
- **Công bố khoa học gốc:** Nuno António, Ana de Almeida, Luís Nunes (2019), *"Hotel booking demand datasets"*, tạp chí *Data in Brief* (Elsevier), Vol. 22, trang 41–49.
- **Công ty / Đơn vị lưu trữ dữ liệu:**
  Dữ liệu công bố mô tả các booking từ hệ thống **PMS (Property Management System)** của **hai khách sạn tại Bồ Đào Nha** (tên thương hiệu và thông tin định danh cá nhân PII của khách hàng đã được ẩn danh trong dữ liệu công bố):
  1. **Resort Hotel (`H1`):** Khách sạn nghỉ dưỡng tọa lạc tại vùng biển **Algarve** (miền Nam Bồ Đào Nha) — gồm **`40.060` giao dịch đặt phòng** (`33,55%`). Phân tích tập trung vào thời lượng lưu trú, mùa vụ và cơ cấu booking của khách sạn nghỉ dưỡng.
  2. **City Hotel (`H2`):** Khách sạn đô thị tọa lạc tại trung tâm thủ đô **Lisbon** (Bồ Đào Nha) — gồm **`79.330` giao dịch đặt phòng** (`66,45%`). Phân tích tập trung vào cơ cấu kênh bán, phân khúc và biến động booking của khách sạn đô thị.

### 1.2. Quy mô & Mô tả sơ lược 32 thuộc tính của Dataset

- **Quy mô:** **`119.390` bản ghi** × **`32` cột**, ghi nhận các đơn đặt phòng có ngày đến dự kiến (`arrival_date`) từ **01/07/2015 đến 31/08/2017**.
- **Phân nhóm 32 thuộc tính nguồn ([hotel_bookings.csv](../../data/raw/hotel_bookings.csv)):**

<a id="bang-1-1"></a>

**Bảng 1.1. Nhóm thuộc tính của dữ liệu nguồn**

| Nhóm thông tin | Các cột thuộc tính trong Dataset | Ý nghĩa nghiệp vụ sơ lược |
| :--- | :--- | :--- |
| **1. Khách sạn & Thời gian** (7 cột) | `hotel`, `lead_time`, `arrival_date_year`, `arrival_date_month`, `arrival_date_week_number`, `arrival_date_day_of_month`, `days_in_waiting_list` | Loại khách sạn (`Resort Hotel`/`City Hotel`), số ngày đặt trước (`lead_time`), ngày/tuần/tháng/năm nhận phòng dự kiến và số ngày nằm trong danh sách chờ xác nhận. |
| **2. Thời lượng lưu trú & Số khách** (5 cột) | `stays_in_weekend_nights`, `stays_in_week_nights`, `adults`, `children`, `babies` | Số đêm nghỉ cuối tuần (Thứ 7, CN), số đêm nghỉ trong tuần (Thứ 2 – Thứ 6), số lượng người lớn, trẻ em và em bé đi cùng. |
| **3. Khách hàng, Kênh bán & Đối tác** (7 cột) | `country`, `market_segment`, `distribution_channel`, `customer_type`, `is_repeated_guest`, `agent`, `company` | Quốc tịch khách (mã ISO-3), phân khúc thị trường (`Online TA`, `Groups`, `Direct`...), kênh phân phối (`TA/TO`, `Direct`, `Corporate`, `GDS`), loại khách, cờ khách quay lại, mã đại lý (`agent`) và mã công ty (`company`). |
| **4. Phòng, Dịch vụ & Giá** (6 cột) | `reserved_room_type`, `assigned_room_type`, `meal`, `adr`, `required_car_parking_spaces`, `total_of_special_requests` | Mã hạng phòng khách đặt (`A`–`P`), mã hạng phòng thực tế khách sạn giao, gói bữa ăn (`BB`, `HB`, `FB`, `SC`), giá phòng bình quân mỗi đêm (`adr` - Average Daily Rate), số chỗ đậu xe và số yêu cầu đặc biệt. |
| **5. Trạng thái, Đặt cọc & Lịch sử** (7 cột) | `is_canceled`, `reservation_status`, `reservation_status_date`, `deposit_type`, `booking_changes`, `previous_cancellations`, `previous_bookings_not_canceled` | Cờ hủy phòng (`0`/`1`), trạng thái cuối (`Check-Out`, `Canceled`, `No-Show`), ngày cập nhật trạng thái cuối, loại đặt cọc (`No Deposit`, `Non Refund`, `Refundable`), số lần sửa đổi booking và lịch sử hủy trước đó của khách. |

<a id="bang-1-2"></a>

**Bảng 1.2. Dữ liệu mẫu thực tế (5 dòng đầu tiên trích từ `hotel_bookings.csv`)**

| Dòng | Khách sạn | Hủy | Lead Time | Ngày nhận phòng | Đêm (CT/T) | Khách (NL/TE) | Quốc gia | Phân khúc | Đặt cọc | ADR (€) | Trạng thái |
| ---: | :--- | ---: | ---: | :--- | :---: | :---: | :---: | :--- | :--- | ---: | :--- |
| 1 | Resort Hotel | 0 | 342 | 2015-07-01 | 0 / 0 | 2 / 0 | PRT | Direct | No Deposit | 0,00 | Check-Out |
| 2 | Resort Hotel | 0 | 737 | 2015-07-01 | 0 / 0 | 2 / 0 | PRT | Direct | No Deposit | 0,00 | Check-Out |
| 3 | Resort Hotel | 0 | 7 | 2015-07-01 | 0 / 1 | 1 / 0 | GBR | Direct | No Deposit | 75,00 | Check-Out |
| 4 | Resort Hotel | 0 | 13 | 2015-07-01 | 0 / 1 | 1 / 0 | GBR | Corporate | No Deposit | 75,00 | Check-Out |
| 5 | Resort Hotel | 0 | 14 | 2015-07-01 | 0 / 2 | 2 / 0 | GBR | Online TA | No Deposit | 98,00 | Check-Out |

### 1.3. Bối cảnh nghiệp vụ, Đối tượng sử dụng & Mục tiêu phân tích BI

- **Bối cảnh bài toán:** Dữ liệu lịch sử của hai khách sạn ghi nhận **tỷ lệ hủy phòng (`37,04%` — `44.224` đơn bị hủy/No-Show)** cho thấy cần phân tích rủi ro hủy và ảnh hưởng tới doanh thu kỳ vọng, kế hoạch đêm phòng. Ngoài ra, việc phụ thuộc vào kênh đại lý trực tuyến (`Online TA` chiếm `47,3%` tổng đặt phòng) và tình trạng phải đổi hạng phòng khi khách đến (`12,49%` số đơn) đòi hỏi một hệ thống Business Intelligence tập trung.
- **Đối tượng sử dụng:**
  - **Ban Giám đốc (General Managers):** Theo dõi KPI tổng quan (Doanh thu quy ước, Giá trị booking hủy, Số đêm phòng, ADR) giữa Resort Hotel và City Hotel.
  - **Bộ phận Quản lý Doanh thu (Revenue Management):** Phân tích chính sách giá (`ADR`), thời gian đặt trước (`lead_time`), chính sách đặt cọc (`deposit_type`) và bài toán phân bổ doanh thu theo từng ngày/mùa.
  - **Bộ phận Kinh doanh & Vận hành (Sales & Operations):** Đánh giá hiệu quả từng kênh phân phối, đại lý (`agent`), thị trường khách (`country`), nhu cầu bữa ăn/đậu xe và tỷ lệ đổi phòng.
- **Phân biệt chỉ số theo dõi và KPI quản trị:** Trong hệ thống BI, tổng số đơn hay tổng số đêm lưu trú là các chỉ số theo dõi hoạt động (metrics); khi các chỉ số này được gắn với ngưỡng cảnh báo hoặc mục tiêu cụ thể (ví dụ giữ tỷ lệ hủy phòng dưới ngưỡng kiểm soát, tối đa hóa doanh thu phòng thực tế theo mùa và kiểm soát tỷ lệ đổi hạng phòng), chúng trở thành chỉ số hiệu suất chính (KPI) phục vụ trực tiếp việc ra quyết định của ban quản trị.

---

### 1.4. Mục tiêu và câu hỏi nghiệp vụ

Mục tiêu của hệ thống là tạo một nguồn dữ liệu phân tích nhất quán từ dữ liệu đặt phòng lịch sử, hỗ trợ các bộ phận nghiệp vụ khách sạn theo dõi tình hình kinh doanh, phát hiện nguyên nhân thất thoát do hủy phòng và nhận diện các nhóm khách hàng trọng tâm. Các câu hỏi nghiệp vụ dưới đây tập trung thuần túy vào bài toán quản trị khách sạn, tách biệt với yêu cầu kỹ thuật vận hành hệ thống.

<a id="bang-1-3"></a>

**Bảng 1.3. Các câu hỏi nghiệp vụ khách sạn**

| Mã | Câu hỏi nghiệp vụ khách sạn | Đối tượng sử dụng | Quyết định quản trị hỗ trợ |
| :--- | :--- | :--- | :--- |
| **Q1** | Nhu cầu đặt phòng, doanh thu thực tế và tỷ lệ hủy biến động thế nào theo tháng, quý, năm và mùa du lịch? | Ban Giám đốc, Quản lý Doanh thu | Chuẩn bị nhân sự mùa cao điểm và khuyến mãi mùa thấp điểm. |
| **Q2** | Resort Hotel và City Hotel khác nhau ra sao về số đơn đặt phòng, giá phòng bình quân đêm (ADR), doanh thu thực tế và tỷ lệ hủy? | Ban Giám đốc | Đặt chỉ tiêu và phân bổ ngân sách phù hợp cho từng khách sạn. |
| **Q3** | Phân khúc thị trường, kênh phân phối và thị trường khách (quốc gia) nào mang lại nhiều doanh thu nhất, và nhóm nào có tỷ lệ hủy cao nhất? | Kinh doanh & Tiếp thị | Tối ưu cơ cấu kênh bán, tập trung thị trường trọng điểm và giảm phụ thuộc nhóm có tỷ lệ hủy cao. |
| **Q4** | Thời gian đặt trước, chính sách đặt cọc, loại khách và tình trạng đổi hạng phòng có liên quan thế nào tới tỷ lệ hủy phòng? | Quản lý Doanh thu, Vận hành / Lễ tân | Điều chỉnh quy định đặt cọc, thời hạn hủy miễn phí và rà soát khâu xếp phòng tránh đổi hạng ngoài ý muốn. |
| **Q5** | Số đêm phòng thực tế có khách và doanh thu phát sinh theo từng ngày/tháng thực lưu trú (cuối tuần so với ngày thường) biến động ra sao? | Quản lý Doanh thu, Buồng phòng | Theo dõi công suất thực từng ngày để điều chỉnh giá và sắp xếp ca trực. |
| **Q6** | Khách đặt phòng chia thành những nhóm hành vi tiêu biểu nào, và nhóm nào có nguy cơ hủy cao nhất? | Quản lý Doanh thu, CSKH | Chủ động xác nhận đơn rủi ro cao và chăm sóc nhóm khách giá trị cao. |

*Ghi chú phạm vi và quy ước:*
- **Cách đáp ứng:** Các câu hỏi **Q1–Q5** được trả lời trực tiếp bằng Power BI (Tabular OLAP VertiPaq) và bộ truy vấn SQL Extension for OLAP; **Q6** được trả lời bằng khai phá dữ liệu (Data Mining, trình bày tại Chương 7) và trực quan hóa trực tiếp trên **Trang 4** của Power BI từ 5 bảng `[mining].*`. Các yêu cầu kỹ thuật của hệ thống như theo dõi batch nạp dữ liệu, kiểm soát chất lượng dữ liệu (Chương 4) và diễn giải KPI bằng ngôn ngữ tự nhiên với Generative AI (Chương 8) thuộc phạm vi yêu cầu hệ thống, được tách khỏi giao diện Dashboard người dùng cuối.
- **Quy ước doanh thu:** Cụm từ *"doanh thu thực tế"* trong bảng được hiểu là **doanh thu phòng quy ước** (`ADR × số đêm lưu trú` của các đơn ở trạng thái `Check-Out`), không phải doanh thu kế toán đã đối soát hóa đơn.
- **Giới hạn diễn giải:** Dữ liệu lịch sử phản ánh mối **liên hệ/tương quan** giữa các yếu tố (như đặt cọc, thời gian đặt trước, đổi hạng phòng) với việc hủy phòng, không khẳng định quan hệ nhân quả trực tiếp.

### 1.5. Phạm vi công nghệ và kiến trúc

SSIS là công cụ ETL duy nhất và thống nhất toàn tuyến. Project gồm một Master (`00_Master_Orchestrator`) và bốn package con (`01`–`04`), thực hiện luồng trực tiếp theo kiến trúc Kimball `CSV → Raw Staging → Clean/Error Staging → DDS`. Các Data Flow sử dụng Flat File Source, OLE DB Source, Conditional Split, Derived Column, Lookup (NoMatch Redirect), Row Count và OLE DB Destination FastLoad. Execute SQL Task phụ trách khởi tạo batch, chuẩn bị Full Load trong transaction, sinh lịch ngày `Dim_Date`, đối soát tự động (`50004–50055`), ghi log và cập nhật watermark đơn điệu.

Windows Task Scheduler tự động kích hoạt Incremental Load khi có tệp CSV mới thả vào `data/incoming/`. Toàn bộ các tầng khai thác — gồm **Power BI Tabular OLAP** (4 trang thuần nghiệp vụ `Q1`–`Q6`), **SQL Extension for OLAP** (8 truy vấn), **Python Data Mining** và **Streamlit + Gemini AI** — đều đọc trực tiếp từ kho dữ liệu chuẩn `HotelBooking_DW` (schema `dw` và `mining`). Các Stored Procedure trong `sql/procedures/05_sp_etl_helpers.sql` chỉ đóng vai trò tham khảo T-SQL dự phòng, không nằm trên đường chạy chính của SSIS.

<a id="bang-1-4"></a>

**Bảng 1.4. Công cụ sử dụng và phiên bản môi trường triển khai**

| Công cụ | Phiên bản sử dụng | Vai trò và ví dụ sử dụng |
| :--- | :--- | :--- |
| **SQL Server và SSMS** | SQL Server Express (`2022` trở lên; chạy thử trên `2025` — `17.0.1000.7`), SSMS `22.11.2`, ODBC Driver `18.6` | Lưu trữ kho dữ liệu khách sạn (`HotelBooking_DW`), chạy các tệp SQL tạo bảng, đối soát số liệu và thực thi 8 truy vấn SQL OLAP. |
| **SSIS và Visual Studio** | Visual Studio Community `2022/2026` (`18.11.2`), tiện ích SSIS Projects (`TargetServerVersion = SQLServer2022`), `DTExec 16.0` | Trích xuất dữ liệu từ tệp CSV, kiểm tra lọc bỏ dòng lỗi và nạp tự động vào các bảng Dimension và Fact qua 5 gói SSIS (`00–04`). |
| **Windows Task Scheduler** | Có sẵn trên Windows 10/11 (PowerShell `5.1`) | Lập lịch tự động quét thư mục `data/incoming/` và chạy gói SSIS nạp thêm dữ liệu mới mà không cần thao tác tay. |
| **Power BI Desktop** | Power BI Desktop `2.160.1233.0` (64-bit, hỗ trợ `.pbip` và `.pbix`) | Xây dựng mô hình dữ liệu đa chiều (Tabular OLAP), viết 45 công thức DAX và thiết kế 4 trang báo cáo tương tác (`Q1–Q6`). |
| **Python (Khai phá dữ liệu)** | Python `3.10+` (`3.14.3`), `pandas 3.0`, `scikit-learn 1.9`, `mlxtend 0.25`, `sqlalchemy 2.1`, `pyodbc 5.5` | Khảo sát dữ liệu ban đầu, chạy 3 bài toán khai phá dữ liệu (dự đoán hủy phòng, phân nhóm khách, luật kết hợp) và lưu kết quả vào SQL Server. |
| **Streamlit và Gemini API** | `streamlit 1.68.0`, `google-genai 3.8.0`, `python-dotenv 1.2`, model `gemini-3.5-flash-lite` | Sinh tóm tắt điều hành tiếng Việt nhúng trên Trang 1 Power BI và chạy ứng dụng web hỏi đáp tự do theo số liệu tổng hợp từ SQL Server. |

<a id="bang-1-5"></a>

**Bảng 1.5. Đối chiếu phạm vi công nghệ triển khai với yêu cầu đề bài gốc**

| Yêu cầu theo đề bài gốc | Giải pháp tương đương đã triển khai trong hệ thống |
| :--- | :--- |
| **3.1. Thu thập dữ liệu, Full/Incremental & Logging** *(gợi ý Mage.ai)* | `00_Master_Orchestrator.dtsx` + `01_Ingest_CSV_To_RawStaging.dtsx` + Windows Task Scheduler (`ssis/scripts/`) + bảng `meta.etl_batch_log`, `meta.etl_watermark` và cơ chế chặn nạp trùng theo đường dẫn lẫn tên tệp (`50062`/`50002`). |
| **3.2. Làm sạch, chuyển đổi & kiểm thử dữ liệu** *(gợi ý dbt)* | `02_Validate_And_Clean_Staging.dtsx` (5 nhóm luật Quarantine + `meta.data_quality_log`) → `03_Load_DDS_Dimensions.dtsx` → `04_Load_DDS_Fact.dtsx`, kèm cổng kiểm toán SQL tự động (`50004–50055`) đối soát `Raw = Clean + Error`, khóa ngoại và tổng doanh thu khớp từng cent. |
| **3.3. Kho dữ liệu SQL Server** | Cơ sở dữ liệu `HotelBooking_DW` gồm 4 schema: `[stg]`, `[dw]` (Galaxy Schema: 9 Dimension + 2 Fact), `[meta]` và `[mining]`. |
| **3.4. Semantic Model & Dashboard Power BI** | `HotelBooking_BI.pbip` / `.pbix` (mô hình Tabular OLAP VertiPaq: 18 bảng, 17 quan hệ `1:*`, 6 hierarchies, 45 DAX measures, 4 trang thuần nghiệp vụ `Q1`–`Q6` kèm khung Tóm tắt Điều hành AI & Drill-Through). |
| **3.5. Ứng dụng Generative AI** | `ai/generate_executive_summaries.py` (sinh trước 12 tóm tắt Gemini vào `dw.AI_Executive_Summary` hiển thị trực tiếp trên Trang 1 Power BI qua `LOOKUPVALUE` + fallback DAX) kết hợp `ai/app.py` (Streamlit + Gemini `gemini-3.5-flash-lite` hỏi đáp tự do trên `[dw]`, không cho phép LLM sinh/chạy SQL). |

<a id="hinh-1-1"></a>

**Hình 1.1. Kiến trúc tổng thể hệ thống BI**

![Kiến trúc tổng thể hệ thống BI](figures/fig_1_1_architecture.png)

Các sơ đồ phản ánh trực tiếp cấu trúc mã nguồn hiện hành; Power BI đọc trực tiếp hai schema `dw` và `mining` (tách hoàn toàn các bảng log kỹ thuật `meta` khỏi giao diện nghiệp vụ).

### 1.6. Phương pháp thực hiện

Quy trình thực hiện gồm khảo sát nguồn, profiling, xác định business process và grain, thiết kế Dimension/Fact, xây dựng 5 package SSIS, xây dựng Semantic Model Tabular và dashboard Power BI, truy vấn SQL OLAP, sau đó khai phá dữ liệu và diễn giải KPI bằng Generative AI. Phần đánh giá sử dụng trực tiếp dữ liệu nguồn, định nghĩa mô hình và các kết quả SQL OLAP, Data Mining đã lưu cùng mã nguồn.

Số liệu trình bày dùng dấu chấm phân tách hàng nghìn và dấu phẩy cho phần thập phân. Các giá trị trong mã nguồn, công thức DAX và chỉ số ML giữ theo định dạng dấu chấm thập phân để thuận tiện đối chiếu.

<a id="chuong-2"></a>

## Chương 2 Khảo sát và đánh giá chất lượng dữ liệu

Kết quả chạy script [data_profiling.py](../../scripts/data_profiling.py) trực tiếp trên `119.390` bản ghi của file `data/raw/hotel_bookings.csv` cho thấy **9 nhóm tình huống dữ liệu** cần xem xét trong quá trình ETL bằng SSIS:

### 2.1. Bảng tổng hợp các tình huống xử lý dữ liệu (Data Quality & Profiling Matrix)

<a id="bang-2-1"></a>

**Bảng 2.1. Ma trận chất lượng dữ liệu và phương án xử lý**

| STT | Tình huống dữ liệu (Data Issue) | Số liệu Profiling thực tế trên 119.390 dòng | Nguyên nhân / Bản chất nghiệp vụ | Phương án xử lý khi đưa vào Staging & DW (SSIS ETL) |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Thiếu khóa chính tự nhiên (`booking_id`) & Bản ghi trùng lặp hoàn toàn** | - Không có cột ID giao dịch.<br>- Có **`31.994` dòng trùng lặp hoàn toàn** trên cả 32 cột (`26,80%`), còn **`87.396` dòng duy nhất**. | Do dữ liệu không có thông tin định danh cá nhân của khách. Các dòng giống hệt nhau có thể là khách đoàn (`Group`/`Transient-Party`) hoặc đại lý đặt nhiều phòng cùng lúc với thông số y hệt. | - **Không loại toàn bộ dòng trùng bằng `DISTINCT`** để tránh làm lệch tổng số phòng và doanh thu.<br>- Sinh khóa kỹ thuật `staging_row_id` làm `MaDatPhongNguon` (Degenerate Dimension).<br>- Tính `row_hash` (SHA-256 trên 32 cột) và gắn cờ `is_exact_duplicate = 1` (cho 31.994 dòng) để hỗ trợ phân tích có hoặc không tính các dòng trùng theo nhu cầu. |
| **2** | **Chuỗi `'NA'` và `'NULL'` không đồng nhất trong các cột thiếu dữ liệu** | - `children`: **`4` dòng** lưu chuỗi `'NA'` (`0,003%`).<br>- `country`: **`488` dòng** lưu chuỗi `'NULL'` (`0,409%`).<br>- `agent`: **`16.340` dòng** lưu chuỗi `'NULL'` (`13,686%`).<br>- `company`: **`112.593` dòng** lưu chuỗi `'NULL'` (`94,307%`). | Khi xuất từ PMS ra CSV, giá trị rỗng ở cột `children` được ghi là `'NA'`, còn ở `country`, `agent`, `company` lại ghi thành chuỗi chữ `'NULL'`. Nếu SSIS đọc trực tiếp kiểu số sẽ báo lỗi ép kiểu. | - Bảng `stg.hotel_bookings_raw` dùng kiểu `VARCHAR` cho toàn bộ cột.<br>- Trong bước Clean: kiểm tra `IN ('NA', 'NULL', '')`:<br>  + `children` → gán `0` (kiểu `INT`).<br>  + `country` → gán `'UNK'` (Unknown).<br>  + `agent`, `company` → gán `'0'` (đại diện cho *Đặt trực tiếp / Không qua đại lý hoặc công ty*). |
| **3** | **Giá trị `'Undefined'` trong các cột phân loại** | - `meal`: **`1.169` dòng** `'Undefined'` (`0,979%`), bên cạnh `10.650` dòng `'SC'`.<br>- `market_segment`: **`2` dòng** `'Undefined'` (`0,002%`).<br>- `distribution_channel`: **`5` dòng** `'Undefined'` (`0,004%`). | Theo bài báo gốc của António et al., trong cột `meal`, cả `'Undefined'` và `'SC'` (Self Catering) đều mang nghĩa **khách không đặt gói ăn**. Ở 2 cột kênh bán là thiếu thông tin phân loại. | - Cột `meal`: Chuẩn hóa `'Undefined'` → `'SC'` (`Self Catering / No Meal Package`).<br>- Cột `market_segment` và `distribution_channel`: Chuẩn hóa `'Undefined'` → `'Unknown'` để map vào phần tử Unknown trong bảng Dimension. |
| **4** | **Giá phòng bình quân (`ADR`) bị âm (Data Error)** | - Có **`1` dòng `ADR < 0`**: Dòng thứ `14.970` có `adr = -6.38` (`Resort Hotel`, trạng thái `Check-Out`). | Giá trị bất thường cần cách ly theo quy tắc chất lượng dữ liệu của project; nguồn không cung cấp chứng từ để xác định nguyên nhân. | - Cô lập (Quarantine) dòng này sang bảng lỗi `stg.hotel_bookings_error` với mã `ERR_NEGATIVE_ADR`.<br>- Ghi nhận vào `meta.data_quality_log` và **không nạp vào bảng Fact**. |
| **5** | **Giá phòng `ADR` ngoại lai cực đại (Extreme Outlier) & `ADR = 0`** | - `Min = -6.38`, `Max = 5400.00`, `Mean = 101.83`, `Median = 94.58`.<br>- Có **`1` dòng `ADR = 5400.00`** (dòng `48.516`, `City Hotel`, trạng thái `Canceled`).<br>- Có **`1.959` dòng `ADR = 0`** (`1,64%`). | - Dòng `5400.00` gấp ~53 lần mức trung bình (chưa xác định nguyên nhân), làm lệch trung bình `AVG(ADR)`.<br>- Các dòng `ADR = 0` có thể liên quan tới phòng miễn phí hoặc chính sách bán; giữ nguyên khi chưa có bằng chứng lỗi. | - Giữ lại dòng `ADR = 5400.00` (để không mất lịch sử hủy phòng) nhưng gắn cờ `is_adr_outlier = 1` để loại trừ khi tính ADR bình quân.<br>- Giữ nguyên các dòng `ADR = 0` vì hợp lệ về mặt nghiệp vụ. |
| **6** | **Đặt phòng có tổng số khách bằng 0 (`Zero Guests`)** | - Có **`180` dòng** có `adults + children + babies = 0`. | Có thể là đặt giữ chỗ, lỗi nhập liệu hoặc xử lý vận hành; chưa đủ dữ liệu để kết luận nguyên nhân. | - Gắn cờ `is_zero_guest = 1` trong Staging & Fact.<br>- Ghi cảnh báo `WARN_ZERO_GUESTS` vào bảng `meta.data_quality_log`. |
| **7** | **Phòng chỉ có trẻ em/em bé (`adults = 0` & `kids > 0`) & Số khách cực đại** | - Có **`223` dòng** có `adults = 0` nhưng `children > 0` hoặc `babies > 0`.<br>- Giá trị lớn nhất: `max(adults) = 55` (dòng `2174`), `max(children) = 10` (dòng `329`), `max(babies) = 10` (dòng `46620`). | - Các dòng `adults = 0` có thể liên quan tới cách phân bổ phòng cho đoàn hoặc gia đình; chưa có thông tin xác minh.<br>- Các dòng có số khách lớn được giữ để phân tích riêng, không mặc định coi là lỗi chỉ vì số lượng cao. | - Giữ nguyên bản ghi để bảo toàn thống kê đặt phòng, xem xét cảnh báo bổ sung; code hiện chưa có quy tắc log riêng cho nhóm này. |
| **8** | **Tổng số đêm lưu trú bằng 0 (`total_nights = 0`)** | - Có **`715` dòng** có `stays_in_weekend_nights + stays_in_week_nights = 0` (trong đó **`680` dòng** có trạng thái `Check-Out`). | Có thể liên quan đến sử dụng phòng trong ngày (**Day-use**); dữ liệu không đủ để xác nhận nguyên nhân của từng booking. | - Hợp lệ về nghiệp vụ.<br>- Khi tính doanh thu theo đêm: `DoanhThu = ADR * TongSoDem = 0`.<br>- Khi viết công thức chia cho số đêm phải dùng `NULLIF(TongSoDem, 0)` hoặc `DIVIDE(..., ..., 0)` để tránh lỗi chia cho 0. |
| **9** | **Tách rời thành phần ngày nhận phòng & Khác biệt hạng phòng** | - Ngày nhận phòng bị tách thành 3 cột: `arrival_date_year` (số), `arrival_date_month` (tên tháng tiếng Anh `"July"`), `arrival_date_day_of_month` (số). (`0` dòng lỗi ngày).<br>- Có **`14.917` dòng (`12,49%`)** có `reserved_room_type <> assigned_room_type`. | - Cấu trúc xuất báo cáo của PMS tách rời năm/tháng/ngày.<br>- Khách sạn nâng hạng phòng (upgrade) hoặc điều chuyển phòng khi hết hạng phòng khách đặt. | - Ghép 3 cột thành kiểu `DATE` chuẩn (`arrival_date`).<br>- Tính thêm ngày đặt phòng: `booking_date = DATEADD(DAY, -lead_time, arrival_date)`.<br>- Thiết kế Role-playing Dimension cho cả phòng đặt (`MaPhongDatSK`) và phòng nhận (`MaPhongNhanSK`), kèm cờ `is_room_changed`. |

### 2.2. Thống kê phân bố các thuộc tính phân loại (Kiểm chứng từ Dataset)

- **Khách sạn (`hotel`):** `City Hotel`: `79.330` (`66,45%`) | `Resort Hotel`: `40.060` (`33,55%`).
- **Trạng thái (`is_canceled` & `reservation_status`):** Khớp 100% không có mâu thuẫn:
  - `is_canceled = 0` → `Check-Out`: `75.166` dòng (`62,96%`).
  - `is_canceled = 1` → `Canceled`: `43.017` dòng (`36,03%`) và `No-Show`: `1.207` dòng (`1,01%`).
- **Gói ăn (`meal`):** `BB`: `92.310` | `HB`: `14.463` | `SC`: `10.650` | `Undefined`: `1.169` (gộp vào `SC` thành `11.819`) | `FB`: `798`.
- **Phân khúc (`market_segment`):** `Online TA`: `56.477` | `Offline TA/TO`: `24.219` | `Groups`: `19.811` | `Direct`: `12.606` | `Corporate`: `5.295` | `Complementary`: `743` | `Aviation`: `237` | `Undefined`: `2`.
- **Kênh phân phối (`distribution_channel`):** `TA/TO`: `97.870` | `Direct`: `14.645` | `Corporate`: `6.677` | `GDS`: `193` | `Undefined`: `5`.
- **Loại đặt cọc (`deposit_type`):** `No Deposit`: `104.641` | `Non Refund`: `14.587` | `Refundable`: `162`.
- **Loại khách (`customer_type`):** `Transient`: `89.613` | `Transient-Party`: `25.124` | `Contract`: `4.076` | `Group`: `577`.

---

### 2.3. Nguyên tắc bảo toàn dữ liệu và giới hạn diễn giải

Dòng trùng hoàn toàn trên các thuộc tính công bố không đồng nghĩa chắc chắn với cùng một giao dịch. Hệ thống giữ các dòng này và gắn cờ để tránh xóa nhầm booking hợp lệ. Cờ trùng được xác định theo hash và thứ tự dòng trong batch; đó không phải định danh khách hàng và không thay thế cơ chế kiểm soát nạp lại file.

Các giải thích về Zero Guests, chỉ có trẻ em hoặc lưu trú bằng 0 là giả thuyết nghiệp vụ giúp chọn cách xử lý dữ liệu, không phải nguyên nhân đã được xác minh từ PMS. Code hiện ghi log riêng cho ADR âm, số/ngày không hợp lệ, ngoại lai ADR, Zero Guests và dòng trùng; nhóm không có người lớn nhưng có trẻ em chưa có quy tắc log riêng.

Kiểm tra trực tiếp CSV trong đợt hoàn thiện báo cáo xác nhận 31.994 dòng trùng hoàn toàn, 180 booking không có khách, 715 booking có số đêm bằng 0, 14.917 booking đổi mã phòng và 1 dòng ADR âm. Nguồn có 177 mã quốc gia khác rỗng; khi bổ sung thành viên Unknown, Dimension có thể biểu diễn 178 mã.

<a id="chuong-3"></a>

## Chương 3 Thiết kế kho dữ liệu đa chiều

### 3.1. Xác định Business Process / Business Event

**Sự kiện đặt phòng và lưu trú của chuỗi khách sạn:** Mỗi giao dịch đặt phòng phát sinh khi một khách hàng (cá nhân, nhóm hoặc hợp đồng) đặt một hạng phòng với gói bữa ăn và chính sách đặt cọc cụ thể, thông qua một kênh phân phối / đại lý cụ thể, tại một chi nhánh khách sạn (`Resort Hotel` hoặc `City Hotel`), cho một kỳ lưu trú xác định và kết thúc ở một trạng thái cuối cùng (`Check-Out`, `Canceled` hoặc `No-Show`).

- **Nguồn:** Hệ thống PMS khách sạn → Bảng giao dịch đặt phòng (`hotel_bookings.csv`).

### 3.2. Xác định mức chi tiết của dữ kiện – Grain

- **Bảng Fact chính (`FactDatPhong` / `Fact_Hotel_Booking`):**
  Một dòng trong bảng fact tương ứng với **một dòng giao dịch đặt phòng (`booking record`)** trong dữ liệu nguồn (`~ 1 đơn đặt phòng cho 1 kỳ lưu trú tại 1 khách sạn`).
  - *Ví dụ:* Đơn đặt phòng tại `Resort Hotel`, nhận phòng ngày `01/07/2015`, khách từ Bồ Đào Nha (`PRT`) đặt phòng hạng `A` qua kênh `Direct` cho `2` người lớn, lưu trú `2` đêm cuối tuần và `3` đêm trong tuần (`5` đêm) với giá `ADR = 110 EUR/đêm`, trạng thái `Check-Out` → tạo thành **1 dòng** trong `FactDatPhong`.
- **Bảng Fact bổ trợ phân bổ (`FactPhanBoLuuTruNgay` / `Fact_Daily_Stay_Snapshot`):**
  Một dòng trong bảng fact phân bổ tương ứng với **1 đêm lưu trú thực tế được sinh ra từ 1 đơn đặt phòng** (phục vụ bài toán phân bổ doanh thu và đếm đêm phòng sử dụng theo từng ngày lịch — xem chi tiết tại mục 3.6).

### 3.3. Xác định các bảng Dimension & Degenerate Dimension

1. **DimDate** (<u>**DateSK**</u>, FullDate, Day, DayOfWeek, DayName, IsWeekend, WeekOfYear, Month, MonthName, Quarter, Year, Season)
   - *Role-playing Dimension đóng 3 vai trò trên bảng Fact:* Ngày nhận phòng (`ArrivalDateSK`), Ngày đặt phòng (`BookingDateSK`), Ngày cập nhật trạng thái (`StatusDateSK`).
   - `IsWeekend` `{0: Ngày trong tuần, 1: Ngày cuối tuần}`
   - `Season` `{Spring, Summer, Autumn, Winter}`
   - **Phân cấp:**
     - `Date` → `Month` → `Quarter` → `Year`
     - `Date` → `WeekOfYear` → `Year`
     - `Date` → `Season` → `Year`

2. **DimKhachSan (`Dim_Hotel`)** (<u>**MaKSSK**</u>, MaKSNK, TenKS, ThanhPho, QuocGia)
   - `MaKSNK` `{H1, H2}`
   - `TenKS` `{Resort Hotel, City Hotel}`
   - `ThanhPho` `{Algarve, Lisbon}`
   - **Phân cấp:** `KhachSan (TenKS)` → `ThanhPho` → `QuocGia`

3. **DimQuocGia (`Dim_Country`)** (<u>**MaQGSK**</u>, MaQGNK_ISO3, TenQuocGia, KhuVuc)
   - `MaQGNK_ISO3` `{PRT, GBR, FRA, ESP, DEU, ..., UNK}` (177 mã quốc gia có dữ liệu nguồn; thêm `UNK` cho giá trị thiếu)
   - **Phân cấp:** `QuocGia` → `KhuVuc`

4. **DimKenhPhanPhoi (`Dim_Market_Segment` & `Dim_Distribution_Channel`)**
   *Triển khai hiện tại dùng hai bảng độc lập để phân biệt phân khúc và kênh bán*:
   - **DimPhanKhuc (`Dim_Market_Segment`)** (<u>**MaPhanKhucSK**</u>, TenPhanKhucNK, NhomPhanKhuc)
     - `TenPhanKhucNK` `{Online TA, Offline TA/TO, Groups, Direct, Corporate, Complementary, Aviation, Unknown}`
     - `NhomPhanKhuc` `{Travel Agency / Operator, Direct, B2B / Corporate, Groups, Other / Complementary}`
     - **Phân cấp:** `TenPhanKhucNK` → `NhomPhanKhuc`
   - **DimKenhBan (`Dim_Distribution_Channel`)** (<u>**MaKenhSK**</u>, TenKenhNK)
     - `TenKenhNK` `{TA/TO, Direct, Corporate, GDS, Unknown}`

5. **DimLoaiPhong (`Dim_Room_Type`)** (<u>**MaLoaiPhongSK**</u>, MaLoaiPhongNK)
   - `MaLoaiPhongNK` `{A, B, C, D, E, F, G, H, I, K, L, P}`
   - *Role-playing Dimension đóng 2 vai trò:* Hạng phòng khách đặt (`MaPhongDatSK`) và Hạng phòng khách nhận thực tế (`MaPhongNhanSK`).

6. **DimHoSoDatPhong (`Dim_Booking_Profile` — Junk Dimension)** (<u>**MaHoSoSK**</u>, LoaiKhachHang, LoaiDatCoc, MaGoiAn, TenGoiAn, LaKhachQuayLai)
   - `LoaiKhachHang` `{Transient, Transient-Party, Contract, Group}`
   - `LoaiDatCoc` `{No Deposit, Non Refund, Refundable}`
   - `MaGoiAn` `{BB, HB, FB, SC}` (trong đó `'Undefined'` đã được chuẩn hóa về `'SC'`)
   - `LaKhachQuayLai` `{0: Khách mới, 1: Khách quay lại}`

7. **DimDoiTac (`Dim_Agent_Company`)** (<u>**MaDoiTacSK**</u>, MaDaiLyNK, MaCongTyNK, CoQuaDaiLy, CoQuaCongTy)
   - `MaDaiLyNK` `{Mã Agent hoặc '0' nếu đặt trực tiếp}`
   - `MaCongTyNK` `{Mã Company hoặc '0' nếu không qua công ty}`
   - **Phân cấp:** `DoiTac` → `NhomDoiTac {Qua đại lý, Qua công ty, Tự đặt}`

8. **DimTrangThai (`Dim_Reservation_Status`)** (<u>**MaTrangThaiSK**</u>, TenTrangThaiNK, BiHuy)
   - `TenTrangThaiNK` `{Check-Out, Canceled, No-Show}`
   - `BiHuy` `{0: Không hủy (Check-Out), 1: Bị hủy (Canceled / No-Show)}`
   - **Phân cấp:** `TenTrangThaiNK` → `BiHuy`

9. **Degenerate Dimensions (DD — Chiều suy biến lưu trực tiếp trên Fact):**
   - `MaDatPhongNguon` (`booking_source_id`): Mã định danh dòng giao dịch sinh từ Staging.
   - `BatchID` (`batch_id`): Mã lô nạp dữ liệu của SSIS.

### 3.4. Xác định Bảng Fact, Base Measures & Calculated Measures

#### 3.4.1. Cấu trúc 2 bảng Fact (Galaxy Schema)

1. **FactDatPhong (`Fact_Hotel_Booking` — Transaction Fact Table):**
   **FactDatPhong** (**booking_sk** là khóa chính; ArrivalDateSK, BookingDateSK, StatusDateSK, MaKSSK, MaQGSK, MaPhanKhucSK, MaKenhSK, MaPhongDatSK, MaPhongNhanSK, MaHoSoSK, MaDoiTacSK, MaTrangThaiSK là các khóa ngoại, MaDatPhongNguon, BatchID, LeadTime, SoDemCuoiTuan, SoDemTrongTuan, TongSoDem, SoNguoiLon, SoTreEm, SoEmBe, TongSoKhach, ADR, DoanhThuDuKien, DoanhThuThucTe, DoanhThuMatDoHuy, SoLanDoiBooking, SoNgayChoWaitingList, SoChoDauXe, SoYeuCauDacBiet, SoLanHuyTruocDo, SoLanKhongHuyTruocDo, CoDoiPhong, LaNgoaiLaiADR, LaKhongCoKhach, LaBanGhiTrung)

2. **FactPhanBoLuuTruNgay (`Fact_Daily_Stay_Snapshot` — Periodic Snapshot / Fact phân bổ theo đêm):**
   **FactPhanBoLuuTruNgay** (**daily_stay_sk** là khóa chính; StayDateSK, MaKSSK, MaPhongNhanSK, MaPhanKhucSK, MaHoSoSK là các khóa ngoại, MaDatPhongNguon, BatchID, NightIndex, NightCount, IsWeekendNight, DailyRevenue)
   - *Mối liên kết:* Dùng chung các Conformed Dimensions (`DimDate`, `DimKhachSan`, `DimLoaiPhong`, `DimPhanKhuc`, `DimHoSoDatPhong`) với `FactDatPhong`.
   - *Measures:* `NightCount (= 1)`, `DailyRevenue (= ADR)` → **Additive** theo từng ngày lịch, khách sạn, hạng phòng nhận, phân khúc.

#### 3.4.2. Danh mục Base Measures (Lưu vật lý trong bảng Fact)

<a id="bang-3-1"></a>

**Bảng 3.1. Base measures và tính chất tổng hợp**

| Tên Base Measure | Cột vật lý trong DW | Công thức tại tầng ETL | Tính chất cộng dồn (Additivity) |
| :--- | :--- | :--- | :--- |
| Số đêm cuối tuần | `stays_in_weekend_nights` | Từ nguồn | **Additive** (Cộng dồn theo mọi chiều) |
| Số đêm trong tuần | `stays_in_week_nights` | Từ nguồn | **Additive** |
| Tổng số đêm lưu trú | `total_nights` | `weekend_nights + week_nights` | **Additive** |
| Số người lớn / trẻ em / em bé | `adults`, `children`, `babies` | Từ nguồn (đã xử lý `'NA'` → `0`) | **Additive** |
| Tổng số khách | `total_guests` | `adults + children + babies` | **Additive** |
| Đơn giá bình quân đêm (`ADR`) | `adr` | Từ nguồn (`DECIMAL(12,2)`) | **Non-Additive** (Không được `SUM`, chỉ dùng `AVG` hoặc tính qua Doanh thu / Số đêm) |
| Doanh thu dự kiến | `estimated_revenue` | `adr * total_nights` | **Additive** |
| Doanh thu thực tế | `actual_revenue` | `BiHuy = 0 ? adr * total_nights : 0` | **Additive** |
| Doanh thu mất do hủy | `lost_revenue` | `BiHuy = 1 ? adr * total_nights : 0` | **Additive** |
| Thời gian đặt trước | `lead_time` | Từ nguồn (số ngày) | **Non-Additive** (Thường phân tích bằng `AVG` hoặc chia nhóm) |
| Số ngày chờ Waiting List | `days_in_waiting_list` | Từ nguồn (số ngày) | **Non-Additive** |
| Số lần chỉnh sửa booking | `booking_changes` | Từ nguồn | **Additive** |
| Số chỗ đậu xe yêu cầu | `required_car_parking_spaces` | Từ nguồn | **Additive** |
| Số yêu cầu đặc biệt | `total_of_special_requests` | Từ nguồn | **Additive** |
| Lịch sử hủy / không hủy | `previous_cancellations`, `previous_bookings_not_canceled` | Từ nguồn | Chỉ số lịch sử tại mỗi booking; không cộng để suy ra số khách hoặc số sự kiện duy nhất |

#### 3.4.3. Danh mục Calculated Measures (Tính toán trên tầng BI / DAX)

<a id="bang-3-2"></a>

**Bảng 3.2. Calculated measures phục vụ phân tích**

| Tên chỉ số (Calculated Measure) | Ý nghĩa phân tích | Công thức tính / Biểu thức DAX |
| :--- | :--- | :--- |
| **Tổng số đặt phòng (`Total Bookings`)** | Tổng số giao dịch đặt phòng phát sinh | `COUNTROWS(Fact_Hotel_Booking)` |
| **Số đặt phòng hoàn tất (`Completed Bookings`)** | Số đơn khách đã đến ở và Check-Out | `CALCULATE([Total Bookings], Dim_Reservation_Status[is_canceled] = FALSE())` |
| **Số đặt phòng bị hủy (`Canceled Bookings`)** | Tổng số đơn Canceled + No-Show | `CALCULATE([Total Bookings], Dim_Reservation_Status[is_canceled] = TRUE())` |
| **Tỷ lệ hủy phòng (`Cancellation Rate (%)`)** | Tỷ trọng đơn bị hủy trên tổng số đơn | `DIVIDE([Canceled Bookings], [Total Bookings], 0)` |
| **Tỷ lệ khách không đến (`No-Show Rate (%)`)** | Tỷ trọng đơn No-Show trên tổng số đơn | `DIVIDE(CALCULATE([Total Bookings], Dim_Reservation_Status[reservation_status] = "No-Show"), [Total Bookings], 0)` |
| **Tổng đêm phòng bán được (`Total Room Nights Sold`)** | Tổng số đêm phòng thực tế của khách Check-Out | `CALCULATE(SUM(Fact_Hotel_Booking[total_nights]), Dim_Reservation_Status[is_canceled] = FALSE())` |
| **Giá ADR bình quân gia quyền (`Weighted ADR`)** | Doanh thu thực tế chia cho tổng số đêm phòng thực bán (loại trừ outlier) | `CALCULATE(DIVIDE(SUM(Fact_Hotel_Booking[actual_revenue]), [Total Room Nights Sold], 0), Fact_Hotel_Booking[is_adr_outlier] = FALSE())` |
| **Tỷ lệ thất thoát doanh thu (`Revenue Loss Ratio (%)`)** | Phần trăm doanh thu kỳ vọng bị mất do hủy phòng | `DIVIDE(SUM(Fact_Hotel_Booking[lost_revenue]), SUM(Fact_Hotel_Booking[estimated_revenue]), 0)` |
| **Thời gian lưu trú TB (`Avg Length of Stay (ALOS)`)** | Số đêm ở trung bình của 1 đơn thành công | `CALCULATE(AVERAGE(Fact_Hotel_Booking[total_nights]), Dim_Reservation_Status[is_canceled] = FALSE())` |
| **Thời gian đặt trước TB (`Avg Lead Time (Days)`)** | Số ngày đặt trước trung bình | `AVERAGE(Fact_Hotel_Booking[lead_time])` |
| **Tỷ lệ đổi hạng phòng (`Room Change Rate (%)`)** | Tỷ lệ đơn có phòng thực nhận khác phòng đặt | `DIVIDE(CALCULATE([Total Bookings], Fact_Hotel_Booking[is_room_changed] = TRUE()), [Total Bookings], 0)` |
| **Tỷ lệ khách quay lại (`Repeat Guest Rate (%)`)** | Tỷ lệ đơn từ khách hàng cũ | `DIVIDE(CALCULATE([Total Bookings], Dim_Booking_Profile[is_repeated_guest] = TRUE()), [Total Bookings], 0)` |
| **Đêm phòng sử dụng theo ngày (`Daily Room Nights Occupied`)** | Tổng số đêm phòng thực tế theo từng ngày lịch (từ Fact 2) | `SUM(Fact_Daily_Stay_Snapshot[night_count])` |
| **Doanh thu phân bổ theo ngày (`Daily Allocated Revenue`)** | Doanh thu thực tế phân bổ theo từng ngày lịch (từ Fact 2) | `SUM(Fact_Daily_Stay_Snapshot[daily_revenue])` |

### 3.5. Vẽ Lược Đồ Sao (DDS Star Schema) & Minh Họa Truy Vấn

Hai bảng Fact hợp thành mô hình **Galaxy Schema (Fact Constellation)** dùng chung **5 Conformed Dimensions** (`Dim_Date`, `Dim_Hotel`, `Dim_Market_Segment`, `Dim_Room_Type`, `Dim_Booking_Profile`) với tên cột vật lý khớp hoàn toàn với [04_ddl_dds_dw.sql](../../sql/ddl/04_ddl_dds_dw.sql):

<a id="hinh-3-1"></a>

**Hình 3.1. Lược đồ sao bảng dữ kiện giao dịch đặt phòng (`Fact_Hotel_Booking`)**

![Lược đồ sao bảng dữ kiện Fact_Hotel_Booking](figures/schema_fact_hotel_booking.png)

<a id="hinh-3-2"></a>

**Hình 3.2. Lược đồ sao bảng dữ kiện phân bổ lưu trú theo ngày (`Fact_Daily_Stay_Snapshot`)**

![Lược đồ sao bảng dữ kiện Fact_Daily_Stay_Snapshot](figures/schema_fact_daily_stay.png)

Để minh họa rõ cấu trúc cột vật lý, kiểu dữ liệu (`PK`, `UK`, `FK`) và 5 chiều dùng chung (Conformed Dimensions) nối giữa hai bảng Fact trong cùng lược đồ Galaxy Schema, Hình 3.3 trình bày sơ đồ quan hệ thực thể vật lý (Physical ERD) của toàn bộ schema `[dw]`.

<a id="hinh-3-3"></a>

**Hình 3.3. Sơ đồ quan hệ thực thể vật lý (Physical ERD) của DDS Galaxy Schema**

![Sơ đồ quan hệ thực thể vật lý DDS Galaxy Schema](figures/fig_3_3_physical_erd.png)

**Minh họa các thao tác OLAP (Slice / Dice / Roll-up) trên Lược đồ sao:**
- **Doanh thu thực tế theo ngày/tháng/quý/năm nhận phòng** → `SUM(DoanhThuThucTe)`, tổng hợp (Roll-up) theo phân cấp `DimDate (ArrivalDateSK)`.
- **Doanh thu thực tế & Doanh thu mất do hủy theo khách sạn / thành phố** → `SUM(DoanhThuThucTe)`, `SUM(DoanhThuMatDoHuy)`, tổng hợp theo `DimKhachSan`.
- **Doanh thu & Số lượng đặt phòng theo kênh phân phối và phân khúc** → `SUM(DoanhThuThucTe)`, `COUNT(MaDatPhongNguon)`, tổng hợp theo `DimKenhBan` và `DimPhanKhuc`.
- **Số đêm phòng thực bán của khách đặt trực tiếp (`Direct`)** → Slice `BiHuy = 0` và `TenKenhNK = "Direct"`, tổng hợp `SUM(TongSoDem)` theo `DimKhachSan`.
- **Tỷ lệ hủy của chính sách đặt cọc không hoàn tiền (`Non Refund`)** → Slice `LoaiDatCoc = "Non Refund"`, tính `SUM(BiHuy) / COUNT(MaDatPhongNguon)` theo từng `DimPhanKhuc`.

### 3.6. Xử lý yêu cầu phân bổ Doanh thu & Đêm lưu trú theo từng ngày thực tế (TH1 vs TH2)

Trong nguồn `hotel_bookings.csv`, mỗi dòng lưu **cả một kỳ nghỉ** bắt đầu từ `ArrivalDate` kéo dài `TongSoDem` (`= SoDemCuoiTuan + SoDemTrongTuan`) với đơn giá `ADR`. Khi báo cáo doanh thu theo tháng hoặc theo ngày lịch:
- **→ TH1: Ghi nhận toàn bộ doanh thu kỳ nghỉ vào Ngày nhận phòng (`ArrivalDate`)** → Thiết kế `FactDatPhong` ở trên là **đủ**.
- **→ TH2: Phân bổ doanh thu và đêm phòng của kỳ nghỉ cho từng ngày lịch thực tế khách lưu trú (đặc biệt khi kỳ nghỉ vắt qua 2 tháng/quý)**

**Ví dụ minh họa:**
Giả sử đơn đặt phòng `BK001` tại `Resort Hotel` (trạng thái `Check-Out`) nhận phòng ngày **`30/07/2016`**, lưu trú **`3` đêm** (gồm `2` đêm cuối tuần `30/07`, `31/07` và `1` đêm trong tuần `01/08/2016`), đơn giá `ADR = 120 EUR/đêm`, tổng thành tiền = 360 EUR:

**Dữ liệu nguồn — `hotel_bookings`**

<a id="bang-3-3"></a>

**Bảng 3.3. Ví dụ booking trước khi phân bổ theo đêm**

| MaDatPhongNguon | KhachSan | ArrivalDate | SoDemCuoiTuan | SoDemTrongTuan | TongSoDem | ADR | DoanhThuThucTe |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| BK001 | Resort Hotel | 2016-07-30 | 2 | 1 | 3 | 120,00 | 360,00 |

**Dữ liệu sau ETL phân rã theo từng đêm — `FactPhanBoLuuTruNgay`**

<a id="bang-3-4"></a>

**Bảng 3.4. Kết quả phân bổ một booking theo ngày**

| MaDatPhongNguon | NgayLuuTru (StayDateSK) | ThangLuuTru | LoaiNgay | SoDem | DoanhThuPhanBo |
| :--- | :--- | :--- | :--- | :--- | :--- |
| BK001 | 2016-07-30 | Tháng 07/2016 | Cuối tuần | 1 | 120,00 |
| BK001 | 2016-07-31 | Tháng 07/2016 | Cuối tuần | 1 | 120,00 |
| BK001 | 2016-08-01 | Tháng 08/2016 | Trong tuần | 1 | 120,00 |
| **Tổng** | | | | **3** | **360,00** |

**Phân tích hệ quả thiết kế:**
- **Grain của `FactPhanBoLuuTruNgay`:** Một dòng fact tương ứng với **1 đêm lưu trú thực tế được phân rã từ 1 đơn đặt phòng**.
- Nếu **chỉ** lưu bảng đã phân rã `FactPhanBoLuuTruNgay` mà bỏ `FactDatPhong`, hệ thống sẽ gặp vấn đề khi trả lời:
  1. *Tổng số đơn đặt phòng là bao nhiêu?* Không được dùng `COUNT(*)` vì đơn `BK001` xuất hiện ở 3 dòng (phải dùng `COUNT(DISTINCT MaDatPhongNguon)`).
  2. *Các đơn đặt phòng trong ngày (`TongSoDem = 0` — có `715` dòng trong nguồn) sẽ đi đâu?* Nếu phân rã theo số đêm `1..TongSoDem`, 715 dòng này sẽ biến mất hoặc có `DoanhThuPhanBo = 0`.
  3. *Tổng số khách (`TongSoKhach`), số xe (`SoChoDauXe`), số yêu cầu đặc biệt (`SoYeuCauDacBiet`) là bao nhiêu?* Nếu `SUM` trực tiếp trên bảng phân rã theo đêm, một đoàn 4 khách ở 5 đêm sẽ bị cộng thành `20` khách (lỗi **Double Counting**).
- **Giải pháp kiến trúc được triển khai:**
  - Giữ bảng **`FactDatPhong`** làm bảng Fact trung tâm để bảo toàn giao dịch đặt phòng gốc và trả lời chính xác mọi câu hỏi về số lượng booking, tỷ lệ hủy, `LeadTime`, số lượng khách, yêu cầu đặc biệt.
  - Triển khai bảng **`FactPhanBoLuuTruNgay`** với các khóa chiều, định danh booking/batch, `NightIndex`, `SoDem = 1` và `DoanhThuPhanBo = ADR` để chuyên phục vụ báo cáo số đêm phòng sử dụng và doanh thu quy ước theo từng ngày lịch.

### 3.7. Xác thực thiết kế với nguồn

- **Đảm bảo đầy đủ thuộc tính phân tích:** Nguồn có cả `reserved_room_type` và `assigned_room_type` (`14.917` dòng khác nhau) → thiết kế giữ cả 2 khóa ngoại Role-playing (`MaPhongDatSK`, `MaPhongNhanSK`) thay vì chỉ giữ 1 cột phòng, nhờ đó phân tích được cả nhu cầu đặt ban đầu lẫn tỷ lệ đổi/nâng hạng phòng thực tế.
- **Xử lý đếm số lượng giao dịch khi không có khóa tự nhiên:** Do nguồn không có `booking_id` và có `31.994` dòng trùng lặp, `staging_row_id` được dùng làm `MaDatPhongNguon` kết hợp cờ `is_exact_duplicate` để vừa không làm mất giao dịch đặt đoàn vừa hỗ trợ đếm `DISTINCT` khi cần.
- **Độ chính xác kiểu số thập phân:** Cột `adr` trong nguồn có 2 chữ số thập phân (vd: `94.58`, `-6.38`) → thiết kế dùng `DECIMAL(12,2)` cho `adr` và `DECIMAL(14,2)` cho `estimated_revenue`, `actual_revenue`, `lost_revenue` để không xảy ra sai số làm tròn tiền tệ.
- **Đối soát đêm cuối tuần giữa hai bảng Fact:** Tổng số đêm lưu trú thực (`255.030` đêm) và tổng doanh thu quy ước (`€25.996.324,21`) khớp tuyệt đối giữa `Fact_Hotel_Booking` và `Fact_Daily_Stay_Snapshot`. Riêng phần phân tách ngày thường / cuối tuần, cột `stays_in_weekend_nights` trong CSV gốc (tổng `69.823` đêm cho đơn `Check-Out`) bị lệch thứ từ PMS nguồn (đánh dấu đêm Chủ Nhật và Thứ Hai thay vì Thứ Bảy và Chủ Nhật), trong khi `Fact_Daily_Stay_Snapshot` xác định `is_weekend_night` theo lịch chuẩn ISO Thứ 7/Chủ Nhật của `Dim_Date` (tổng `72.718` đêm, chênh `2.895` đêm) và được dùng làm chuẩn chính thức cho báo cáo theo ngày lịch (`Q5`).
- **Chiến lược Slowly Changing Dimension (SCD Type 0/1):** Cả 9 bảng Dimension được thiết kế theo hướng **SCD Type 0/1** (chỉ nạp bổ sung thành viên mới qua Surrogate Key, không lưu các cột hiệu lực `effective_from`/`effective_to`/`is_current`). Quyết định này phù hợp trực tiếp với đặc thù tập dữ liệu Kaggle 2015–2017 là dữ liệu lịch sử snapshot đã ẩn danh (không có định danh khách hàng duy nhất hay bảng danh mục có lịch sử thay đổi thuộc tính theo thời gian), giúp lược đồ gọn nhẹ, dễ truy vấn và tránh dư thừa cột hiệu lực rỗng. Nếu mở rộng sang hệ thống PMS sản xuất có thay đổi thông tin đại lý/hạng phòng theo thời gian, có thể nâng cấp chọn lọc sang SCD Type 2.

---

### 3.8. Ánh xạ mô hình logic sang mô hình vật lý

Các tên tiếng Việt trong sơ đồ biểu diễn mô hình logic kế thừa từ giai đoạn 1. Triển khai thực tế dùng tên bảng và cột tiếng Anh theo [SQL DDL](../../sql/ddl/04_ddl_dds_dw.sql). Những tổ hợp khóa Dimension trong sơ đồ là khóa ngoại để phân tích; khóa chính vật lý của hai Fact là khóa thay thế tự tăng.

<a id="bang-3-5"></a>

**Bảng 3.5. Khóa và grain trong mô hình vật lý**

| Đối tượng | Khóa chính hoặc khóa tự nhiên | Grain và ràng buộc phân tích |
| --- | --- | --- |
| `dw.Fact_Hotel_Booking` | `booking_sk` là PK; `booking_source_id` giữ định danh dòng từ Staging Clean | Một dòng nguồn hợp lệ; không được đếm khách duy nhất từ số booking |
| `dw.Fact_Daily_Stay_Snapshot` | `daily_stay_sk` là PK | Một đêm của booking không hủy, có `total_nights > 0`; grain nghiệp vụ gồm `booking_source_id`, `night_index` |
| `dw.Dim_Date` | `date_key` dạng YYYYMMDD; `full_date` unique | Dùng chung cho Arrival, Booking, Status và Stay Date |
| `dw.Dim_Booking_Profile` | `booking_profile_key` là PK | Unique theo customer type, deposit type, meal code và repeated guest |
| `dw.Dim_Agent_Company` | `agent_company_key` là PK | Unique theo cặp agent ID và company ID |

Trong `03_Load_DDS_Dimensions.dtsx`, bảng `Dim_Country` đã được làm giàu `country_name` và `region` cho 27 quốc gia trọng điểm (chiếm trên 95% tổng lượng đặt phòng, đồng thời gộp mã `CN` và `CHN` về `China`); 151 mã ít xuất hiện còn lại giữ nguyên mã ISO-3 và nhóm `Other`. Địa điểm Algarve/Lisbon ở `Dim_Hotel` được gán theo bối cảnh nghiên cứu công bố, không phải địa chỉ chi tiết trên từng dòng giao dịch.

Các trường `actual_revenue` và `lost_revenue` là doanh thu **quy ước phục vụ phân tích**, tính từ ADR, số đêm và trạng thái hủy. Dữ liệu không có giao dịch thanh toán, tiền đặt cọc thực thu, hoàn tiền, phí hủy hay thuế. Vì vậy, `lost_revenue` là giá trị phòng kỳ vọng của booking hủy, không phải số lỗ kế toán đã xác nhận. Tương tự, `Daily Room Nights Occupied` là số đêm phòng sử dụng; muốn có tỷ lệ lấp đầy (occupancy %) phải bổ sung số phòng khả dụng làm mẫu số.

### 3.9. Quyết định kiến trúc nạp trực tiếp Staging sang DDS (Kimball)

Hệ thống áp dụng kiến trúc **Kimball 2 tầng cốt lõi (`Staging → DDS`)**, nạp thẳng 9 bảng Dimension và 2 bảng Fact từ `stg.hotel_bookings_clean` thay vì dựng thêm một tầng dữ liệu chuẩn hóa trung gian 3NF (Enterprise Normalized Data Store).

<a id="bang-3-6"></a>

**Bảng 3.6. So sánh quyết định nạp trực tiếp Staging sang DDS theo kiến trúc Kimball**

| Tiêu chí đánh giá | Nạp trực tiếp `Staging → DDS` (Kimball — đã chọn) | Thêm tầng trung gian 3NF trước DDS |
| :--- | :--- | :--- |
| **Đặc thù nguồn dữ liệu** | Chỉ có 1 hệ thống nguồn duy nhất (PMS xuất CSV `hotel_bookings.csv`), không cần hợp nhất danh mục chủ từ nhiều hệ nguồn khác nhau. | Phù hợp khi tích hợp nhiều hệ thống tác nghiệp (ERP, CRM, PMS) có khóa trùng chéo. |
| **Độ gọn & bảo trì ETL** | Rút gọn còn **5 package SSIS** (`00`–`04`), loại bỏ 11 bảng trung gian và bước tra cứu khóa ngoại lặp lại. | Tăng độ phức tạp pipeline, tốn thêm IO đọc/ghi và bảo trì thêm 11 bảng vật lý. |
| **Độ tin cậy đối soát** | Giữ nguyên định danh dòng `booking_source_id = staging_row_id` xuyên suốt từ Staging sang cả 2 bảng Fact; đối soát `119.389` dòng và `255.030` đêm đạt độ chính xác tuyệt đối. | Tăng thêm số bước đối soát trung gian giữa các tầng. |

Hai Fact DDS dùng khóa thay thế tự tăng riêng và chia sẻ 5 Conformed Dimensions, không tạo khóa ngoại trực tiếp giữa hai Fact. Kiểm soát nạp lặp ở grain `booking_source_id` và `(booking_source_id, night_index)` được thực hiện bằng Lookup (`NoMatch Redirect`) kết hợp truy vấn kiểm định trùng khóa (`50052`) trong package `04_Load_DDS_Fact.dtsx`.

<a id="chuong-4"></a>

## Chương 4 Thiết kế và triển khai quy trình ETL bằng SSIS

Quy trình ETL gồm **5 package** trong [project HotelBooking_ETL](../../ssis/HotelBooking_ETL/), kết hợp Pure SSIS Data Flow để chuyển đổi/nạp dữ liệu và Execute SQL Task để điều phối, kiểm soát batch và đối soát tự động. Các bảng đích được khởi tạo bằng 4 script [SQL DDL](../../sql/ddl/) (`01` đến `04`) theo thứ tự database/schema, metadata, Staging và DDS.

<a id="hinh-4-1"></a>

**Hình 4.1. Luồng tổng thể Source → Staging → DDS và trụ Metadata**

![Luồng tổng thể Source Staging DDS và trụ Metadata](figures/fig_4_1_etl_overview.png)

### 4.1. Thiết kế Staging Schema (`stg`)

1. **`stg.hotel_bookings_raw`:** Lưu 32 cột CSV dưới kiểu `VARCHAR`, cùng `staging_row_id` tự tăng, `batch_id`, `source_file_name`, `loaded_at` và `row_hash`. Package `01` đọc CSV, bổ sung thông tin batch/tệp và nạp Raw bằng FastLoad; package `02` loại bỏ ký tự `\r` và tính hash SHA-256 trên 32 thuộc tính nguồn khi đọc dữ liệu làm sạch.
2. **`stg.hotel_bookings_clean`:** Lưu dữ liệu đã ép kiểu `DATE`, `INT`, `DECIMAL`, `BIT`; giữ `staging_row_id`, `batch_id`, `row_hash`. Các giá trị thiếu (`NA`/`NULL`) và `Undefined` được chuẩn hóa, ngày nhận phòng được ghép, ngày đặt phòng được suy ra; các chỉ số và cờ chất lượng được tính sẵn trước khi nạp thẳng vào DDS.
3. **`stg.hotel_bookings_error`:** Cách ly dòng lỗi với `error_code`, `error_reason`, giá trị nguồn phục vụ kiểm tra và `logged_at`. Năm nhóm quy tắc kiểm định gồm `ERR_NEGATIVE_ADR`, `ERR_INVALID_DATE`, `ERR_INVALID_NUMBER`, `ERR_MISSING_VALUE` và `ERR_INVALID_LENGTH`. Dòng ADR âm trong bộ dữ liệu được gán `ERR_NEGATIVE_ADR`.

### 4.2. Thiết kế Metadata Schema (`meta`)

- **`meta.etl_batch_log`:** Mỗi package có bản ghi thực thi, gồm tên package, loại nạp, tệp nguồn, thời gian, trạng thái `RUNNING/SUCCESS/FAILED`, số dòng đọc/nạp/từ chối và thông báo lỗi. `SourceBatchId` truyền giữa các package là ID của lượt ingest; mỗi package còn có ID log thực thi riêng.
- **`meta.etl_watermark`:** Lưu ngày nhận phòng lớn nhất đã xử lý thành công cho `hotel_bookings` và batch tương ứng. Watermark được cập nhật sau khi nạp Fact và đối soát, đồng thời kiểm tra điều kiện đơn điệu không lùi mốc khi gặp batch có ngày nhỏ hơn mốc hiện tại.
- **`meta.data_quality_log`:** Ghi số dòng theo từng quy tắc kiểm định lỗi (`ERR_*`) và cảnh báo (`WARN_ADR_OUTLIER`, `WARN_ZERO_GUESTS`, `INFO_EXACT_DUPLICATE`).

Về cơ chế vận hành mốc thời gian (**Watermark**), bảng `meta.etl_watermark` đóng vai trò tương đương cặp mốc `LSET` (mốc lần trích xuất thành công trước đó) và `CET` (mốc trích xuất của lượt chạy hiện tại): mốc mới chỉ được ghi nhận sau khi toàn bộ các bước nạp Staging, Dimension, Fact và cổng đối soát tự động hoàn tất không lỗi. Nếu xảy ra sự cố giữa chừng, hệ thống giữ nguyên mốc cũ để lần chạy tiếp theo khôi phục theo đúng `SourceBatchId` mà không mất dữ liệu và không nạp trùng.

<a id="bang-4-1"></a>

**Bảng 4.1. Vận hành mốc Watermark (`meta.etl_watermark`) và so sánh chiến lược quản lý mốc nạp**

| Khía cạnh / Chiến lược | Nội dung áp dụng hoặc điều kiện phù hợp | Điểm cần lưu ý khi triển khai thực tế |
| :--- | :--- | :--- |
| **Mốc thực tế `batch_01` (FULL)** | `entity_name = hotel_bookings`, `watermark_column = arrival_date`: trước lượt chạy `1900-01-01` → sau lượt chạy `2016-12-31` (`78.703` đơn). | Đặt lại mốc trong transaction Full Load; chỉ chốt mốc mới sau khi đối soát `Clean = Fact` thành công. |
| **Mốc thực tế `batch_02` (INCR)** | Trước lượt chạy `2016-12-31` → sau lượt chạy `2017-08-31` (`40.686` đơn sạch, cách ly `1` đơn `ADR < 0`). | Kiểm tra tính đơn điệu (`MAX(arrival_date) > last_watermark_value`) để không bị lùi mốc nếu nhận lô bổ sung cũ hơn. |
| **Quản lý mốc theo từng bảng/luồng** | Phù hợp hệ đa bảng OLTP có chu kỳ cập nhật khác nhau (ví dụ hóa đơn nạp mỗi giờ, danh mục sản phẩm nạp mỗi ngày). | Dễ chạy lại riêng từng luồng gặp lỗi nhưng số bản ghi metadata và lịch giám sát tăng theo số bảng. |
| **Dùng chung mốc theo lô thực thể (đã chọn)** | Phù hợp bài toán Hotel Booking có 1 nguồn CSV đồng nhất, mọi bảng Dim/Fact cùng xuất phát từ một lô đặt phòng. | Control Flow `00_Master_Orchestrator` điều phối tuần tự `01 → 04` và chỉ xác nhận mốc mới khi toàn bộ lô nạp DDS thành công. |

### 4.3. Tổ chức project SSIS và điều phối

Master (`00_Master_Orchestrator.dtsx`) gọi tuần tự bốn package con (`01`–`04`) bằng `Execute Package Task` (`UseProjectReference = True`). Project `HotelBooking_ETL.dtproj` và toàn bộ 5 file `.dtsx` được đồng bộ ở mức `ProtectionLevel = DontSaveSensitive` (`0`) cùng `TargetServerVersion = SQLServer2022` (tương thích `DTExec 16.0`) và đã biên dịch kiểm chứng sạch bằng Visual Studio (`0 failed`).

<a id="bang-4-2"></a>

**Bảng 4.2. Năm package SSIS và trách nhiệm**

| Package | Nhiệm vụ triển khai |
| --- | --- |
| `00_Master_Orchestrator.dtsx` | Kiểm tra tham số (`50060`/`50061`) và chặn nạp trùng tệp (`50062`), mở log pipeline, chuẩn bị Full Load trong transaction, gọi tuần tự `01`–`04`, đóng log hoặc ghi lỗi qua `OnError` |
| `01_Ingest_CSV_To_RawStaging.dtsx` | Kiểm tra tham số & chặn nạp trùng (`50001`–`50003`); Data Flow `Flat File Source → Derived Column → Row Count → OLE DB Destination FastLoad` nạp Raw; đối soát số dòng (`50004`–`50005`) và tự dọn dòng dở dang khi `OnError` |
| `02_Validate_And_Clean_Staging.dtsx` | Xóa sạch dữ liệu cũ của `@BatchId` trong transaction để bảo đảm idempotent; `OLE DB Source` kiểm định 5 nhóm lỗi & tính `row_hash` → `Conditional Split` tách Clean / Quarantine; ghi `meta.data_quality_log` và đối soát `Raw = Clean + Error` (`50022`–`50023`) |
| `03_Load_DDS_Dimensions.dtsx` | Thiết lập `SET DATEFIRST 1`, tự động sinh/mở rộng `dw.Dim_Date` phủ kín mọi ngày lưu trú; 8 Data Flow dùng `Lookup (NoMatch Redirect)` nạp idempotent 8 Dimension còn lại (kèm làm giàu `Dim_Country`); kiểm tra toàn vẹn khóa (`50043`) |
| `04_Load_DDS_Fact.dtsx` | Kiểm tra khóa ngày (`50050`); Data Flow 1 nạp `dw.Fact_Hotel_Booking` (Lookup chống trùng + 9 Lookup khóa Dimension); Data Flow 2 bung `dw.Fact_Daily_Stay_Snapshot` cho đơn Check-Out `total_nights > 0`; đối soát tổng dòng/khóa/doanh thu (`50051`–`50055`) và cập nhật watermark đơn điệu |

<a id="hinh-4-2"></a>

**Hình 4.2. Kiến trúc điều phối Control Flow 5 package Pure SSIS**

![Kiến trúc điều phối Control Flow 5 package Pure SSIS](figures/fig_4_2_ssis_control_flow.png)

Master và Ingest dùng package parameters `SourceFile` (đường dẫn đầy đủ mặc định trên môi trường triển khai và nhận truyền động qua `/SET` từ script PowerShell theo `$PSScriptRoot` để tránh lệch thư mục làm việc của `DTExec`), `LoadType`, `SqlConnectionString`; các package `02`–`04` nhận `SourceBatchId` và `SqlConnectionString` từ Master qua parameter binding.

### 4.4. Full Load và Incremental Load

<a id="bang-4-3"></a>

**Bảng 4.3. Hai batch mô phỏng nạp dữ liệu**

| Lượt nạp | Tệp dữ liệu | Số dòng nguồn | Cấu hình |
| --- | --- | ---: | --- |
| Khởi tạo | `batch_01_initial_2015_2016.csv` | 78.703 | `LoadType = FULL` |
| Tăng dần | `batch_02_incremental_2017.csv` | 40.687 | `LoadType = INCREMENTAL` |

Với **Full Load** (luôn khởi chạy qua `00_Master_Orchestrator.dtsx`), Master xóa sạch `dw.Fact_Daily_Stay_Snapshot`, `dw.Fact_Hotel_Booking`, `stg.hotel_bookings_clean`, `stg.hotel_bookings_error`, `stg.hotel_bookings_raw` và đặt lại watermark về `1900-01-01` trong cùng transaction. Chín bảng Dimension được giữ nguyên và chỉ bổ sung thành viên mới qua Lookup để bảo toàn Surrogate Key và lịch sử Audit.

Với **Incremental Load**, Master chặn tệp đã nạp thành công sau lượt Full gần nhất bằng mã lỗi `50062` (và package `01` kiểm tra độc lập bằng `50002`). Điều kiện đối chiếu kiểm tra đồng thời cả đường dẫn đầy đủ lẫn **tên tệp gốc (basename, không phân biệt hoa thường)** trong `meta.etl_batch_log`, giúp ngăn chặn nạp trùng ngay cả khi cùng tệp batch được sao chép từ `data/batches/` sang `data/incoming/`. Sau khi ingest, Master xác định duy nhất `SourceBatchId` (`50063`) và truyền xuyên suốt `02 → 03 → 04`, kết hợp Lookup chống trùng tại `booking_source_id` và `(booking_source_id, night_index)`.

Watermark ghi nhận mốc `arrival_date` lớn nhất đã nạp thành công (`2017-08-31`) để phục vụ giám sát tiến độ; các lượt nạp bổ sung vận hành theo lô tệp (`SourceBatchId`) trên dữ liệu tĩnh, chưa bao gồm cơ chế CDC cập nhật vòng đời booking theo mã giao dịch PMS.

### 4.5. Các phép chuyển đổi trọng tâm

Ở package `02`, `OLE DB Source` sử dụng `TRY_CAST`/`TRY_CONVERT`, chuẩn hóa giá trị thiếu, loại ký tự `\r`, tính hash SHA-256 và gắn cờ trùng trong lô; `Conditional Split` tách hai nhánh hợp lệ và cách ly; `Derived Column` tính `total_nights`, `total_guests`, `estimated_revenue`, `actual_revenue`, `lost_revenue`, `is_room_changed`, `is_adr_outlier` và `is_zero_guest`.

Ở package `03`, `dw.Dim_Date` tự động sinh liên tục theo chuẩn `SET DATEFIRST 1` phủ kín biên ngày đặt, ngày đến, ngày trạng thái và ngày trả phòng cuối cùng; 8 Data Flow tiếp theo dùng `Lookup (NoMatch Redirect)` để nạp trực tiếp từ `stg.hotel_bookings_clean`.

Ở package `04`, mỗi dòng sạch sinh đúng một dòng trong `dw.Fact_Hotel_Booking` (sau khi tra cứu đủ 9 Surrogate Keys), và mỗi đơn `Check-Out` có `total_nights > 0` được bung thành `total_nights` dòng trong `dw.Fact_Daily_Stay_Snapshot` (`night_count = 1`, `daily_revenue = adr`) thông qua phép join dải ngày trên `dw.Dim_Date`.

Hai sơ đồ chi tiết dưới đây minh họa trực quan kiến trúc bên trong các Data Flow Task (kèm ký hiệu chuẩn SSIS, nhánh đỏ xử lý lỗi/No Match và ghi chú vận hành):

<a id="hinh-4-3"></a>

**Hình 4.3. Sơ đồ Control Flow và Data Flow chi tiết giai đoạn Staging & Kiểm định chất lượng (`01` → `02`)**

![Sơ đồ Control Flow và Data Flow Staging và Kiểm định chất lượng](figures/fig_4_3_ssis_staging_dq_flow.png)

<a id="hinh-4-4"></a>

**Hình 4.4. Sơ đồ Data Flow chi tiết nạp 9 Dimension (`03`) và 2 bảng Fact (`04`)**

![Sơ đồ Data Flow nạp Dimension và hai bảng Fact](figures/fig_4_4_ssis_dds_load_flow.png)

### 4.6. Đối soát và xử lý lỗi

Pipeline tích hợp chuỗi cổng kiểm toán tự động ở mọi chặng: đối soát `RowsRead = rows_inserted` (`50004`–`50005`), `Raw = Clean + Error` và không giao nhau (`50022`–`50023`), đầy đủ 100% khóa Dimension bao gồm ngày lưu trú cuối cùng (`50043`, `50050`), đối soát số dòng, không trùng `booking_source_id`, tổng `actual_revenue` / `lost_revenue` và đối soát khớp tuyệt đối số đêm lẫn doanh thu của `Fact_Daily_Stay_Snapshot` (`50051`–`50055`).

Mỗi package gắn Event Handler `OnError` ghi trạng thái `FAILED` và bảo toàn thông điệp lỗi đầu tiên; riêng package `01` tự động xóa dòng Raw dở dang của `@BatchId` khi xảy ra lỗi. Các đợt chạy kiểm chứng thực tế trên SQL Server (gồm kịch bản tách 2 batch `FULL` 2015–2016 + `INCREMENTAL` 2017, kịch bản chạy lại kiểm định tính idempotent của `04_Load_DDS_Fact`, và kịch bản `FULL` toàn tệp `hotel_bookings.csv`) ghi nhận **16/16 bản ghi `SUCCESS`** trong `meta.etl_batch_log` với đúng `119.389` booking, `255.030` đêm lưu trú, `1` bản ghi cách ly (`ERR_NEGATIVE_ADR`) và mốc watermark chốt tại `2017-08-31`.

<a id="bang-4-4"></a>

**Bảng 4.4. Trích xuất Nhật ký thực thi ETL thực tế (`meta.etl_batch_log`) trên SQL Server**

| Batch ID | Package SSIS | Chế độ | Tệp nguồn | Trạng thái | Dòng trích | Dòng nạp | Dòng cách ly | Ghi chú đối soát |
| ---: | :--- | :--- | :--- | :---: | ---: | ---: | ---: | :--- |
| 1 | `00_Master_Orchestrator` | FULL | `batch_01_initial_2015_2016.csv` | SUCCESS | 78.703 | 246.804 | 0 | Tổng 2 Fact (`78.703` booking + `168.101` đêm) |
| 2–3 | `01_Ingest` & `02_Validate` | FULL | `batch_01_initial_2015_2016.csv` | SUCCESS | 78.703 | 78.703 | 0 | `Raw = Clean + Error` (`78.703 = 78.703 + 0`) |
| 4 | `03_Load_DDS_Dimensions` | FULL | `batch_01_initial_2015_2016.csv` | SUCCESS | 78.703 | 3.023 | 0 | Khởi tạo 9 Dim & seed `Dim_Date` / `Dim_Country` |
| 6 | `00_Master_Orchestrator` | INCR | `batch_02_incremental_2017.csv` | SUCCESS | 40.687 | 127.615 | 1 | Cộng dồn (`40.686` booking + `86.929` đêm) |
| 8 | `02_Validate_And_Clean` | INCR | `batch_02_incremental_2017.csv` | SUCCESS | 40.687 | 40.686 | 1 | Cách ly `ERR_NEGATIVE_ADR` (`adr = -6,38`) |
| 9 | `03_Load_DDS_Dimensions` | INCR | `batch_02_incremental_2017.csv` | SUCCESS | 40.686 | 138 | 0 | Chỉ thêm 138 thành viên Dim mới phát sinh năm 2017 |
| 11 | `04_Load_DDS_Fact` (Re-run) | INCR | `batch_02_incremental_2017.csv` | SUCCESS | 40.686 | 0 | 0 | Kiểm chứng idempotent: chạy lại 0 bản ghi trùng |
| 12 | `00_Master_Orchestrator` | FULL | `hotel_bookings.csv` | SUCCESS | 119.390 | 374.419 | 1 | Toàn tập (`119.389` booking + `255.030` đêm) |

<a id="bang-4-5"></a>

**Bảng 4.5. Bằng chứng kiểm soát chất lượng (`meta.data_quality_log` và `stg.hotel_bookings_error`, Batch #13)**

| Mã quy tắc | Mức độ | Số dòng | Bằng chứng đối soát thực tế từ SQL Server | Hành động xử lý trong ETL |
| :--- | :---: | ---: | :--- | :--- |
| `ERR_NEGATIVE_ADR` | ERROR | 1 | `staging_row_id = 134365`, Resort Hotel, `2017-03-05`, `adr = -6,38`, `adults = 2` | Cách ly sang `stg.hotel_bookings_error`, không nạp vào DDS |
| `WARN_ADR_OUTLIER` | WARNING | 1 | 1 đơn City Hotel có `adr = 5.400 EUR/đêm` (vượt ngưỡng `1.000`) | Giữ lại bảo toàn sản lượng, gắn cờ `is_adr_outlier = 1` để loại khỏi `Weighted ADR` |
| `WARN_ZERO_GUESTS` | WARNING | 180 | 180 đơn có tổng `adults + children + babies = 0` | Giữ lại trong DDS, gắn cờ `is_zero_guest = 1` phục vụ lọc phân tích |
| `INFO_EXACT_DUPLICATE` | WARNING | 31.994 | Bản ghi trùng cả 32 cột nguồn (ví dụ đặt phòng theo đoàn `Groups`) | Bảo toàn 100%, gắn cờ `is_exact_duplicate = 1` qua SHA-256 `row_hash` |

*Quy ước ghi log và khôi phục sự cố (Recovery):* Cột `rows_inserted` của `00_Master_Orchestrator` và `04_Load_DDS_Fact` lưu **tổng số bản ghi vật lý nạp vào tầng Fact** (`RowsFactBooking + RowsDailyStay`, tổng `374.419` dòng trên toàn tập) để phục vụ giám sát lưu lượng ETL, còn đối soát nghiệp vụ luôn tách riêng hai grain qua Phụ lục C. Trong trường hợp `01`–`03` chạy thành công nhưng `04_Load_DDS_Fact` gặp lỗi giữa chừng ở chế độ `INCREMENTAL`, Guard `50062` trên Master sẽ ngăn nạp lại cùng tệp CSV từ đầu; quy trình khôi phục là khắc phục lỗi và chạy lại trực tiếp package `04_Load_DDS_Fact.dtsx` với đúng `SourceBatchId` của lô lỗi — hai bước `Lookup (NoMatch Redirect)` trên `booking_source_id` và `(booking_source_id, night_index)` đảm bảo nạp tiếp phần còn thiếu mà không gây trùng lặp dữ liệu.

### 4.7. Lập lịch nạp tự động bằng Windows Task Scheduler

Do môi trường sử dụng SQL Server Express (không có SQL Server Agent), hệ thống cung cấp hai script PowerShell có đường dẫn động theo `$PSScriptRoot`:

- [run_scheduled_ssis.ps1](../../ssis/scripts/run_scheduled_ssis.ps1): Quét `data/incoming/*.csv`. Khi thư mục trống, script thoát ngay trong dưới 0,2 giây mà không ghi nhật ký rác; khi có tệp mới, script khóa tiến trình bằng tệp `.etl.lock`, chạy `00_Master_Orchestrator.dtsx` ở chế độ `INCREMENTAL` qua `DTExec 16.0`, chuyển tệp thành công sang `data/archive/` (hoặc `data/failed/` khi lỗi) và ghi log ngày tại `ssis/logs/`.
- [manage_ssis_schedule.ps1](../../ssis/scripts/manage_ssis_schedule.ps1): Quản lý tác vụ `HotelBooking_SSIS_AutoETL` với đầy đủ hành động `Install`, `Enable`, `Disable`, `Status`, `RunNow`, `Uninstall` (hỗ trợ lịch `Demo` theo phút hoặc `Daily` lúc `02:00`), đồng thời truyền tường minh tham số `-ProjectRoot` vào hành động chạy của Task Scheduler để bảo đảm chạy ổn định ở bất kỳ thư mục triển khai nào.

<a id="chuong-5"></a>

## Chương 5 Xây dựng ứng dụng phân tích trên Power BI

### 5.1. Kết nối Data Warehouse và Semantic Model

Dự án Power BI được lưu dưới hai dạng: [PBIP](../../bi/dashboards/HotelBooking_BI.pbip) để quản lý definitions (TMDL/PBIR v4.0) cùng mã nguồn và [PBIX](../../bi/dashboards/HotelBooking_BI.pbix) để mở trực tiếp trong Power BI Desktop. Mô hình sử dụng Import mode; nguồn SQL được cấu hình qua hai Power Query parameters `SqlServerName` và `DatabaseName`, mặc định lần lượt là `.\SQLEXPRESS` và `HotelBooking_DW`.

Ở phiên bản hiện hành, Semantic Model được tổ chức theo hướng **thuần nghiệp vụ khách sạn**, gồm **18 bảng**: **9 Dimension** và **2 Fact** từ schema `dw`, **5 bảng kết quả khai phá dữ liệu** từ schema `mining` (`Mining_Customer_Clusters`, `Mining_Cancellation_Predictions`, `Mining_Feature_Importance`, `Mining_Association_Rules`, `Mining_Model_Metrics`), bảng tóm tắt điều hành AI **`AI_Executive_Summary`** (`dw.AI_Executive_Summary`) cùng bảng `_Measures`. Các bảng log kỹ thuật (`ETL_Batch_Log`, `Data_Quality_Log`) và các bảng ngày local tự sinh (`LocalDateTable_*`, `DateTableTemplate_*`) đã được loại bỏ khỏi mô hình báo cáo người dùng cuối. File relationships khai báo **17 quan hệ `1:*` một chiều** đầy đủ theo Star/Galaxy Schema giữa các Dimension và hai bảng Fact; năm bảng `Mining_*` phục vụ trực quan hóa `Q6`, còn `AI_Executive_Summary` được tra cứu bằng DAX `LOOKUPVALUE` (không tạo quan hệ Many-to-Many với `Dim_Date[year]`) và tự động chuyển sang tóm tắt động DAX khi người dùng lọc thêm Mùa, Trạng thái hoặc nhiều năm.

Ngày nhận phòng là quan hệ active của booking Fact với `Dim_Date`; ngày đặt phòng và ngày trạng thái là quan hệ inactive, được kích hoạt bằng DAX khi phân tích theo vai trò tương ứng. Phòng đặt và phòng nhận cũng là hai vai trò của `Dim_Room_Type`. Cách tổ chức này tránh nhân bản Dimension nhưng yêu cầu chọn đúng vai trò trong từng measure.

### 5.2. Measures và phân cấp

Mô hình có **45 DAX measures**, tổ chức thống nhất thành đúng **7 Display Folders**: `01. Sản lượng đặt phòng` (6), `02. Doanh thu & Giá phòng` (9), `03. Vận hành & Khách hàng` (7), `04. Công suất lưu trú theo ngày` (6), `05. Chẩn đoán & Role-Playing` (3), `06. Khai phá & Nguy cơ hủy` (9) và `07. Tóm tắt AI điều hành` (2). Toàn bộ các chỉ số tỷ lệ và giá bình quân (kể cả `Weighted ADR` và `Cluster Cancel Rate`) đều được tính bằng công thức gia quyền từ tử số/mẫu số trong filter context hiện tại, không cộng hoặc lấy trung bình cộng đơn thuần các tỷ lệ con. Sáu hierarchy nghiệp vụ được khai báo trên các bảng Dimension (tắt Auto Date/Time).

Ví dụ measure từ [bảng `_Measures`](../../bi/dashboards/HotelBooking_BI.SemanticModel/definition/tables/_Measures.tmdl):

```dax
Total Bookings = COUNTROWS('Fact_Hotel_Booking')

Canceled Bookings =
    CALCULATE(
        [Total Bookings],
        'Dim_Reservation_Status'[is_canceled] = TRUE()
    )

Cancellation Rate (%) =
    DIVIDE([Canceled Bookings], [Total Bookings], 0)

Top 10 Country Actual Revenue =
    VAR _Rank = RANKX(ALLSELECTED('Dim_Country'[country_name]), [Total Actual Revenue], , DESC, Dense)
    RETURN IF(_Rank <= 10, [Total Actual Revenue], BLANK())

Mining High Risk Bookings =
    CALCULATE(
        COUNTROWS('Mining_Cancellation_Predictions'),
        'Mining_Cancellation_Predictions'[risk_tier] = "High Risk"
    )
```

Để chuyển góc nhìn từ ngày nhận phòng sang ngày đặt phòng, measure dùng quan hệ inactive đã khai báo:

```dax
Bookings by Booking Date =
    CALCULATE(
        [Total Bookings],
        USERELATIONSHIP(
            'Fact_Hotel_Booking'[booking_date_key],
            'Dim_Date'[date_key]
        )
    )
```

Các đoạn DAX minh họa definitions đã có trong model, không phải lệnh tạo measure hàng loạt. Danh sách đầy đủ **45 measures** được tổng hợp tại Phụ lục B và [bi/dax_measures.md](../../bi/dax_measures.md).

<a id="bang-5-1"></a>

**Bảng 5.1. Các hierarchy của Semantic Model**

| Hierarchy | Mục đích phân tích |
| --- | --- |
| Date Hierarchy | Tổng hợp từ năm tới quý, tháng và ngày |
| Season Hierarchy | So sánh theo năm, mùa và ngày |
| Hotel Hierarchy | Tổ chức theo quốc gia, địa điểm và khách sạn |
| Geography Hierarchy | Tổ chức theo khu vực và quốc gia của khách |
| Market Segment Hierarchy | Từ nhóm phân khúc tới phân khúc chi tiết |
| Booking Profile Hierarchy | Phân tích các thuộc tính hồ sơ đặt phòng |

### 5.3. Trang 1 — Tổng quan & Chi nhánh (`Q1`, `Q2`)

Trang **1. Tổng quan & Chi nhánh** (`OverviewPage`, khung `1280×800` chống cắt mép slicer và mở rộng vùng hiển thị văn bản) gồm **16 visual definitions** (4 bộ lọc cao `60px`, 5 thẻ KPI điều hành cao `80px`, 1 khung **Tóm tắt Điều hành AI** cao `112px` đọc `AI Executive Summary` qua `LOOKUPVALUE` + fallback DAX, 1 nút **`Hỏi đáp sâu với Gemini AI ↗`** gắn `WebUrl` sang `http://localhost:8501`, 3 biểu đồ đã chuẩn hóa tiêu đề trục tiếng Việt và 1 bảng ma trận chi tiết kèm tiêu đề). Nội dung tập trung trả lời **Q1** (xu hướng đặt phòng, doanh thu thực tế, doanh thu thất thoát và tỷ lệ hủy theo thời gian/mùa du lịch) và **Q2** (so sánh trực tiếp Resort Hotel với City Hotel về sản lượng, ADR, doanh thu, tỷ lệ hủy và số đêm lưu trú trung bình).

<a id="hinh-5-1"></a>

**Hình 5.1. Ảnh chụp Power BI Trang 1 — Tổng quan & So sánh chi nhánh (`Q1`, `Q2`)**

![Power BI Trang 1 Tổng quan và So sánh chi nhánh](figures/powerbi_01_overview_branch.jpg)

Ảnh chụp thực tế sau khi làm mới (Hình 5.1) thể hiện 4 bộ lọc đa chiều (`Năm nhận phòng`, `Mùa du lịch`, `Khách sạn`, `Trạng thái đặt phòng`), khung **Tóm tắt Điều hành AI** hiển thị trực tiếp ngay dưới dải KPI kèm nút **`Hỏi đáp sâu với Gemini AI ↗`** ở góc trên phải — nạp trực tiếp nhận định sinh từ Gemini API thật (`[Gemini AI (gemini-3.5-flash-lite)]`) chẩn đoán chênh lệch tỷ lệ hủy giữa City Hotel và Resort Hotel (`14,0 điểm %`), rủi ro thất thoát `€16,73 triệu` tập trung ở `Online TA` kèm khuyến nghị siết điều kiện đặt cọc/hoàn hủy cùng **5 thẻ KPI điều hành**: `119K` tổng đơn đặt phòng, `€26M` doanh thu thực tế, `€17M` thất thoát do hủy, `37,0%` tỷ lệ hủy phòng và `€101,93` giá phòng bình quân đêm (Weighted ADR). K và M là đơn vị rút gọn trên thẻ KPI; bảng đối chiếu chi tiết phía dưới bên phải hiển thị số chính xác đến đơn vị EUR và hỗ trợ Drill-down từ Khách sạn xuống từng Năm:

- **City Hotel:** `79.330` đơn | ADR TB `€106,50` | Doanh thu thực tế `€14.394.410` (thất thoát `€11M` trên biểu đồ cột) | Tỷ lệ hủy `41,7%` | Đêm lưu trú TB `2,92` đêm.
- **Resort Hotel:** `40.059` đơn | ADR TB `€96,78` | Doanh thu thực tế `€11.601.914` (thất thoát `€6M`) | Tỷ lệ hủy `27,8%` | Đêm lưu trú TB `4,14` đêm.
- **Tổng toàn hệ thống:** `119.389` đơn | ADR TB `€101,93` | Doanh thu thực tế `€25.996.324` | Tỷ lệ hủy `37,0%` | Đêm lưu trú TB `3,39` đêm — khớp hoàn toàn với kết quả SQL OLAP ở Chương 6.

Biểu đồ xu hướng theo tháng (`2015-07` đến `2017-08`) cho thấy tính mùa vụ mạnh, đạt đỉnh doanh thu vào tháng 7–8 hằng năm và chạm đáy vào tháng 11–1; biểu đồ theo 4 mùa xác nhận **Mùa Hạ** dẫn đầu cả về số đơn hoàn tất, số đơn bị hủy lẫn tỷ lệ hủy (tiệm cận `40%`), trong khi **Mùa Đông** thấp nhất. Biểu đồ so sánh 2 chi nhánh ở góc dưới trái hỗ trợ chuột phải **Drill-through** sang Trang 3 để đi sâu nguyên nhân hủy theo từng khách sạn.

### 5.4. Trang 2 — Thị trường & Kênh bán (`Q3`)

Trang **2. Thị trường & Kênh bán** (`MarketAndChannelPage`) gồm **9 visual definitions** (4 bộ lọc, 3 biểu đồ, 1 ma trận địa lý và tiêu đề), trả lời trực tiếp câu hỏi **Q3** cho bộ phận Kinh doanh & Tiếp thị.

<a id="hinh-5-2"></a>

**Hình 5.2. Ảnh chụp Power BI Trang 2 — Thị trường, Kênh phân phối & Quốc gia (`Q3`)**

![Power BI Trang 2 Thị trường Kênh phân phối và Quốc gia](figures/powerbi_02_market_channel.jpg)

Các phát hiện định lượng nổi bật trên Hình 5.2:

- **Theo phân khúc thị trường:** `Online TA` dẫn đầu tuyệt đối cả doanh thu thực tế lẫn giá trị thất thoát do hủy; `Offline TA/TO` đứng thứ hai về doanh thu thực tế. Đáng chú ý, phân khúc **`Groups`** có giá trị thất thoát vượt doanh thu thực tế với tỷ lệ hủy vượt mức `60%`; ngược lại `Direct` và `Corporate` có tỷ lệ hủy thấp hơn rõ rệt (`Unknown` có tỷ lệ hủy `100%` nhưng quy mô rất nhỏ).
- **Theo kênh phân phối:** `TA/TO` chiếm tỷ trọng áp đảo (~`58K` đơn hoàn tất và ~`40K` đơn hủy), trong khi `Direct` và `Corporate` duy trì tỷ lệ hủy thấp hơn nhiều so với trung bình chung.
- **Top 10 quốc gia dẫn đầu (DAX `RANKX` động):** Bồ Đào Nha (`PRT`) đứng đầu về doanh thu thực tế (`€5,5M`) nhưng có giá trị thất thoát do hủy lên tới **`€8,6M`** — cao gấp hơn 1,5 lần doanh thu thực thu; các thị trường quốc tế trọng điểm tiếp theo gồm Anh (`GBR`: `€4,1M` thực tế vs `€1,2M` thất thoát), Pháp (`FRA`: `€3,1M` vs `€0,9M`), Tây Ban Nha (`ESP`: `€2,2M` vs `€1,1M`), Đức (`DEU`: `€2,1M` vs `€0,6M`), Ireland (`IRL`: `€1,2M` vs `€0,4M`) và Ý (`ITA`: `€0,9M`).
- **Ma trận Thị trường Địa lý (`Khu vực → Quốc gia`):** Tổng hợp chính xác `119.389` đơn, `€25.996.324` doanh thu thực tế, `€16.727.237` thất thoát, tỷ lệ hủy `37,0%` và ADR TB `€101,93`. Ảnh chụp thực tế sau khi làm mới (Hình 5.2) hiển thị đầy đủ 6 nhóm Khu vực đã được làm giàu từ `03_Load_DDS_Dimensions.dtsx` (không còn `Unclassified`): **`Europe`** (`107.690` đơn, `€23.435.136`, hủy `37,7%`), **`Americas`** (`4.870` đơn, `€1.098.290`, hủy `30,2%`, ADR `€112,44`), **`Asia-Pacific`** (`4.517` đơn, `€967.746`, hủy `30,8%`), **`Africa`** (`1.006` đơn, `€223.026`, hủy `44,7%`), **`Other`** (`818` đơn, `€184.831`) và **`Unknown`** (`488` đơn, `€87.296`).

### 5.5. Trang 3 — Chẩn đoán Hủy & Lưu trú ngày (`Q4`, `Q5`)

Trang **3. Chẩn đoán Hủy & Lưu trú ngày** (`DiagnosticAndStayPage`) gồm **11 visual definitions** (5 thẻ KPI, 3 biểu đồ chẩn đoán ở nửa trên cho **Q4**, 2 biểu đồ lưu trú thực tế ở nửa dưới cho **Q5** và tiêu đề), đồng thời cấu hình **Drill-Through** (`DiagnosticDrillthrough`) theo `Dim_Hotel[hotel_name]` và `Dim_Market_Segment[market_segment_name]` từ Trang 1 và Trang 2.

<a id="hinh-5-3"></a>

**Hình 5.3. Ảnh chụp Power BI Trang 3 — Chẩn đoán Hủy phòng & Lưu trú theo ngày (`Q4`, `Q5`)**

![Power BI Trang 3 Chẩn đoán Hủy phòng và Phân bổ lưu trú theo ngày](figures/powerbi_03_diagnostic_stay.jpg)

Năm thẻ KPI ở đầu trang cho thấy bức tranh kết hợp giữa rủi ro hủy và công suất thực:
- **Lead Time TB — Hủy:** `144,8` ngày so với **Lead Time TB — Ở thật:** `80,0` ngày (chênh lệch mô tả `64,8` ngày).
- **Tỷ lệ đổi hạng phòng:** `12,5%`.
- **Đêm phòng thực lưu trú:** `255K` (`255.030` đêm thực ở từ `Fact_Daily_Stay_Snapshot`) và **Doanh thu phân bổ ngày:** `€26M` (`€25.996.324,21`).

Phân tích chi tiết hai nửa trang trên Hình 5.3:
- **Nửa trên — Chẩn đoán hủy phòng (`Q4`):** Tỷ lệ hủy tăng đơn điệu qua 5 nhóm Lead Time từ `01. 0–7 ngày` đến `05. Trên 180 ngày` (vượt ngưỡng `50%`). Ở biểu đồ **Chính sách đặt cọc × Loại khách**, nhóm `Non Refund` có tỷ lệ hủy xấp xỉ `100,0%` ở `Contract`/`Transient` và trên `90%` ở `Transient-Party`, còn `No Deposit` dao động `20,3%` (`Contract`) đến `30,8%` (`Transient`); `Refundable` có `Transient-Party` ở mức `10,6%` nhưng quy mô mẫu nhỏ. Biểu đồ hạng phòng cho thấy hạng `A` chiếm áp đảo sản lượng (~`86K` đơn) với tỷ lệ đổi phòng vừa phải, trong khi hạng `L` có tỷ lệ đổi cao đột biến trên số đơn rất nhỏ.
- **Nửa dưới — Lưu trú theo ngày thực tế (`Q5`):** Biểu đồ theo tháng thực lưu trú kéo dài từ `2015-07` đến **`2017-09`** — xuất hiện thêm tháng `2017-09` (trong khi ngày nhận phòng cuối cùng là `31/08/2017`) là minh chứng trực quan rõ nét cho việc `Fact_Daily_Stay_Snapshot` đã phân bổ chính xác các đêm lưu trú vắt qua ranh giới tháng theo đúng thiết kế mục 3.6. Biểu đồ cột **Ngày thường vs Cuối tuần** cho thấy doanh thu ngày thường vượt trội ở cả hai chi nhánh: **City Hotel** đạt `€10,3M` ngày thường vs `€4,1M` cuối tuần; **Resort Hotel** đạt `€8,3M` ngày thường vs `€3,3M` cuối tuần.

*Ghi chú về log kỹ thuật ETL/DQ:* Ở bản 3 trang trước khi tái cấu trúc, nhật ký SSIS và bảng DQ (`ERR_NEGATIVE_ADR`: 1, `INFO_EXACT_DUPLICATE`: 31.994, `WARN_ADR_OUTLIER`: 1, `WARN_ZERO_GUESTS`: 180) từng hiển thị chung trên trang này. Ở phiên bản thuần nghiệp vụ hiện hành, toàn bộ log kỹ thuật đã được tách khỏi Dashboard người dùng cuối và theo dõi trực tiếp tại schema `[meta]` trên SQL Server.

### 5.6. Trang 4 — Nhóm hành vi & Nguy cơ hủy (`Q6`)

Trang **4. Nhóm hành vi & Nguy cơ hủy** (`BehaviorAndRiskPage`) gồm **9 visual definitions** (4 thẻ KPI khai phá động, 3 biểu đồ trực quan, 1 bảng luật kết hợp FP-Growth và tiêu đề), kết nối trực tiếp 5 bảng `[mining].*` trong SQL Server để đưa toàn bộ kết quả Data Mining (Chương 7) lên cùng giao diện Power BI phục vụ câu hỏi **Q6**.

<a id="hinh-5-4"></a>

**Hình 5.4. Ảnh chụp Power BI Trang 4 — Nhóm hành vi & Dự báo nguy cơ hủy (`Q6`)**

![Power BI Trang 4 Nhóm hành vi khách hàng và Dự báo nguy cơ hủy Data Mining](figures/powerbi_04_behavior_risk.jpg)

Ảnh chụp thực tế Trang 4 sau khi làm mới theo đợt chạy Data Mining `booking-time` mới nhất (Hình 5.4) hiển thị đồng bộ bốn khối phân tích đọc động hoàn toàn từ `[mining].*`:

- **4 thẻ KPI khai phá động:** `Mining Cluster Count` (`4` nhóm hành vi K-Means), `Mining Best Accuracy` (`84,76%`), `Mining Best ROC-AUC` (`0,9227` — chế độ `booking-time` không rò rỉ hậu-đặt phòng) và `Mining High Risk Bookings` (**`4.357`** đơn nguy cơ cao trong `23.878` đơn tập kiểm thử).
- **4 Nhóm hành vi tiêu biểu (K-Means — `119.388` đơn, tỷ lệ hủy gia quyền `Cluster Cancel Rate`):** `Short-Stay & Last-Minute` (`59.345` đơn, hủy `31,5%`), `Premium & Leisure Long-Stay` (`30.494` đơn, hủy `30,0%`), `Early-Bird & Group Planners` (`29.404` đơn, hủy `55,2%`) và `High-Risk Repeat Cancellers` (`145` đơn, hủy `99,3%`).
- **Phân bố theo mức nguy cơ hủy (Random Forest — Donut chart):** Chia `23.878` đơn tập Test thành **`Nguy cơ thấp`** (`13K` đơn, `53,57%`), **`Nguy cơ trung bình`** (`7K` đơn, `28,18%`) và **`Nguy cơ cao`** (`4.357` đơn, `18,25%`).
- **Feature Importance & Luật kết hợp FP-Growth:** Biểu đồ cột ngang xếp hạng các yếu tố hợp lệ ngay tại thời điểm đặt phòng: `deposit_type_No Deposit` (`17,1%`), `is_portugal` (`11,9%`), `deposit_type_Non Refund` (`11,7%`), `lead_time` (`10,7%`), `total_of_special_requests` (`7,7%`), `previous_cancellations` (`6,3%`), `adr` (`4,2%`) và `market_segment_name_Online TA` (`4,1%`); bảng góc dưới phải liệt kê các tổ hợp rủi ro cao nhất dẫn tới `Outcome:Canceled` (ví dụ `Customer:Transient + Deposit:Non Refund` với Support `10,81%`, Confidence `100,00%`, Lift `2,70`).

### 5.7. Trình tự khai thác và kiểm tra

Tổng cộng **4 trang Power BI** gồm **51 thành phần trực quan (visuals)** (`16 + 11 + 13 + 11`), ánh xạ 1–1 vào 6 câu hỏi nghiệp vụ (`Q1`–`Q6`). Người dùng bắt đầu từ Trang 1 (`Tổng quan & Chi nhánh`) để theo dõi KPI, khung Tóm tắt Điều hành AI và mùa vụ, sang Trang 2 (`Thị trường & Kênh bán`) để khoanh vùng kênh/quốc gia trọng điểm, chuột phải **Drill-Through** sang Trang 3 (`Chẩn đoán Hủy & Lưu trú ngày`) để phân tích hành vi hủy và công suất theo ngày, sau đó xem Trang 4 (`Nhóm hành vi & Nguy cơ hủy`) để ưu tiên nhóm đơn rủi ro cao.

Các số liệu tổng hợp (`119.389` booking, `€25.996.324` doanh thu thực tế, `€16.727.237` thất thoát, `37,0%` hủy, `255.030` đêm phòng) đối chiếu khớp tuyệt đối với kết quả SQL OLAP (Chương 6). Toàn bộ 4 ảnh chụp Hình 5.1–5.4 đều đã được làm mới trực tiếp từ Power BI Desktop sau khi chạy xong `mining/run_data_mining.py` (chế độ `booking-time`) và `ai/generate_executive_summaries.py`, hiển thị đồng bộ khung Tóm tắt Điều hành AI (Trang 1), 6 nhóm Khu vực đã làm giàu (Trang 2) và các chỉ số khai phá không rò rỉ (Trang 4).

<a id="chuong-6"></a>

## Chương 6 Phân tích đa chiều OLAP với Power BI Tabular và SQL OLAP

### 6.1. Mô hình OLAP Tabular trên Power BI (VertiPaq)

Thay vì duy trì một máy chủ đa chiều tách rời, tầng OLAP của hệ thống được triển khai thống nhất trên **Power BI Tabular Semantic Model (VertiPaq in-memory engine)** kết hợp trực tiếp với bộ truy vấn **SQL Extension for OLAP** trên SQL Server `HotelBooking_DW`. Mô hình Tabular gồm **18 bảng** (`9` Dimension, `2` Fact và `1` bảng `AI_Executive_Summary` từ `dw`, `5` bảng `mining.*`, `1` bảng `_Measures`), **17 quan hệ** (bao gồm 3 quan hệ inactive role-playing cho `booking_date_key`, `status_date_key` và `assigned_room_type_key`), **6 hierarchies** và **45 DAX measures**.

Kiến trúc này tận dụng nén cột trong bộ nhớ (in-memory columnar storage), hỗ trợ tức thời toàn bộ các thao tác OLAP chuẩn (Roll-up, Drill-down, Slice, Dice, Pivot, Drill-through) trên giao diện Power BI Desktop mà không phát sinh thêm chi phí đồng bộ đa máy chủ sau mỗi lượt nạp SSIS.

### 6.2. Các thao tác phân tích đa chiều và bộ 8 truy vấn SQL OLAP

Bộ [8 truy vấn SQL Extension for OLAP](../../sql/olap/01_sql_olap_queries.sql) được thực thi trực tiếp trên `HotelBooking_DW` (lưu kết quả tại [sql_olap_output.txt](../../sql/olap/sql_olap_output.txt)), minh họa đầy đủ `ROLLUP`, Drill-down đa cấp, `GROUPING SETS`, `CUBE`, Slice, Dice, `PIVOT` và Window Functions (`LAG`, tổng lũy kế `YTD`), đồng thời đóng vai trò tầng đối soát độc lập với Semantic Model Power BI.

<a id="bang-6-1"></a>

**Bảng 6.1. Thao tác OLAP và ứng dụng trong đề tài**

| Thao tác | Triển khai trên Power BI Tabular & SQL OLAP |
| --- | --- |
| Roll-up | Tổng hợp booking/doanh thu từ tháng lên quý và năm (`Date Hierarchy` & `GROUP BY ROLLUP`) |
| Drill-down | Từ khách sạn tới nhóm phân khúc và phân khúc chi tiết (`Market Segment Hierarchy`, `Geography Hierarchy`) |
| Slice | Lọc theo một năm, một khách sạn hoặc trạng thái (`Slicers` & `WHERE`) |
| Dice | Kết hợp đồng thời năm, chính sách đặt cọc, loại khách và phân khúc (`CUBE` / `GROUPING SETS`) |
| Pivot | Biểu diễn doanh thu bốn mùa thành các cột theo từng khách sạn (`Matrix` & `SQL PIVOT`) |
| Window functions | Tính doanh thu lũy kế YTD và tốc độ tăng trưởng so với tháng trước MoM (`SUM() OVER`, `LAG()`) |
| Role-playing | Phân tích theo ngày đặt / nhận phòng / trạng thái / lưu trú (`USERELATIONSHIP`) và phòng đặt / phòng nhận |

Ví dụ truy vấn SQL OLAP (`ROLLUP`) tổng hợp sản lượng, tỷ lệ hủy và doanh thu theo năm nhận phòng:

```sql
SELECT
    d.[year] AS arrival_year,
    COUNT_BIG(*) AS total_bookings,
    SUM(CAST(rs.is_canceled AS INT)) AS canceled_bookings,
    CAST(100.0 * SUM(CAST(rs.is_canceled AS INT)) / COUNT_BIG(*) AS DECIMAL(5,2)) AS cancel_rate_pct,
    SUM(f.actual_revenue) AS actual_revenue_eur,
    SUM(f.lost_revenue) AS lost_revenue_eur
FROM dw.Fact_Hotel_Booking f
JOIN dw.Dim_Date d ON f.arrival_date_key = d.date_key
JOIN dw.Dim_Reservation_Status rs ON f.reservation_status_key = rs.reservation_status_key
GROUP BY ROLLUP (d.[year]);
```

### 6.3. Kết quả tổng hợp và theo thời gian

Nguồn số liệu của mục 6.3–6.5 được trích xuất trực tiếp từ [output SQL OLAP](../../sql/olap/sql_olap_output.txt) đã kiểm chứng trên SQL Server. Tổng số booking là `119.389`; số booking hoàn tất (`Check-Out`) là `75.165` và số booking hủy/No-Show (`is_canceled = 1`) là `44.224` (`37,04%`).

<a id="bang-6-2"></a>

**Bảng 6.2. Kết quả theo năm nhận phòng**

| Năm | Booking | Booking hủy | Tỷ lệ hủy | Doanh thu quy ước EUR | Giá trị booking hủy EUR |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2015 | 21.996 | 8.142 | 37,02% | 4.511.559,11 | 2.306.557,45 |
| 2016 | 56.707 | 20.337 | 35,86% | 11.673.501,43 | 7.197.099,77 |
| 2017 | 40.686 | 15.745 | 38,70% | 9.811.263,67 | 7.223.579,90 |
| Tổng | 119.389 | 44.224 | 37,04% | 25.996.324,21 | 16.727.237,12 |

Dữ liệu 2015 chỉ từ tháng 7 đến tháng 12, còn 2017 chỉ từ tháng 1 đến tháng 8. Do đó, không kết luận tăng/giảm hoạt động kinh doanh giữa các năm chỉ từ tổng doanh thu hoặc booking. Phân tích xu hướng nên so sánh các tháng tương ứng hoặc các khoảng thời gian có cùng phạm vi quan sát.

Trong năm 2016, doanh thu quy ước tháng 8 đạt 1.809.324,75 EUR, cao hơn tháng 7 là 18,64% theo output window functions. Đây là biến động mô tả theo ngày nhận phòng; cần xem thêm giá, số đêm và cơ cấu booking để diễn giải phần đóng góp của từng yếu tố.

### 6.4. Khác biệt theo khách sạn và kênh bán

<a id="bang-6-3"></a>

**Bảng 6.3. So sánh hai khách sạn**

| Khách sạn | Booking | Tỷ lệ hủy | Doanh thu quy ước EUR | Giá trị booking hủy EUR |
| --- | ---: | ---: | ---: | ---: |
| City Hotel | 79.330 | 41,73% | 14.394.410,18 | 10.885.059,78 |
| Resort Hotel | 40.059 | 27,76% | 11.601.914,03 | 5.842.177,34 |

City Hotel có số booking và doanh thu quy ước cao hơn, đồng thời tỷ lệ hủy cao hơn Resort Hotel khoảng 13,97 điểm phần trăm theo số liệu làm tròn. Trong City Hotel, phân khúc Groups có tỷ lệ hủy 68,86% trên 13.975 booking, là một nhóm cần đi sâu trên trang Diagnostic.

<a id="bang-6-4"></a>

**Bảng 6.4. So sánh các kênh phân phối toàn tập**

| Kênh | Booking | Tỷ lệ hủy | Doanh thu quy ước EUR |
| --- | ---: | ---: | ---: |
| TA/TO | 97.870 | 41,03% | 20.809.562,35 |
| Direct | 14.644 | 17,46% | 4.325.305,48 |
| Corporate | 6.677 | 22,08% | 827.884,92 |
| GDS | 193 | 19,17% | 33.007,96 |
| Unknown | 5 | 80,00% | 563,50 |

TA/TO là kênh có quy mô lớn nhất và tỷ lệ hủy cao hơn Direct. Đây là cơ sở ưu tiên phân tích từng phân khúc, chính sách đặt cọc và lead time của TA/TO. Chênh lệch quan sát không chứng minh đổi kênh sẽ tự động làm giảm hủy phòng; các nhóm có thể khác nhau về cơ cấu khách và điều kiện đặt.

### 6.5. Chính sách đặt cọc và diễn giải kết quả

Output SQL ghi nhận 14.587 booking Non Refund với tỷ lệ hủy 99,36%, so với 28,38% của 104.640 booking No Deposit. Kết quả cần được đọc cùng cơ cấu Groups, Transient và thời gian đặt trước. Dataset không cho biết đầy đủ thời điểm áp dụng chính sách hay quá trình thu tiền, vì vậy không suy ra chính sách không hoàn tiền gây ra hủy phòng hoặc toàn bộ doanh thu của nhóm hủy đều không thu được.

Các kết quả OLAP hỗ trợ khoanh vùng vấn đề và kiểm chứng số liệu từ nhiều góc nhìn. Một khuyến nghị vận hành phải dựa thêm vào dữ liệu cập nhật, điều kiện bán và đánh giá hiệu quả thực tế; phạm vi đề tài hiện cung cấp bằng chứng mô tả và mô hình thử nghiệm.

<a id="chuong-7"></a>

## Chương 7 Khai phá dữ liệu và diễn giải kết quả

### 7.1. Dữ liệu đầu vào và quy trình xử lý

Script [run_data_mining.py](../../mining/run_data_mining.py) đọc trực tiếp từ `HotelBooking_DW` (`dw.Fact_Hotel_Booking` JOIN 8 bảng `dw.Dim_*`, sắp xếp tất định `ORDER BY f.booking_source_id, f.booking_sk`), sử dụng đường dẫn tương đối theo `Path(__file__).resolve().parent` và cấu hình kết nối đọc từ `.env`. Pipeline thực hiện ba bài toán theo quy trình CRISP-DM: dự đoán hủy phòng, phân cụm hồ sơ booking và khai phá luật kết hợp, lưu kết quả vào 5 bảng schema `mining` và xuất 4 biểu đồ tại [thư mục đầu ra mining](../../mining/outputs/).

Các bảng đầu ra gồm `model_evaluation_metrics`, `feature_importance`, `booking_cancellation_predictions`, `customer_clusters_summary` và `association_rules`. Toàn bộ bảng số liệu và biểu đồ bên dưới trích trực tiếp từ đợt chạy kiểm chứng thực tế trên SQL Server theo chế độ mặc định **`--feature-set booking-time`** ([mining/README.md](../../mining/README.md), loại bỏ hoàn toàn 3 biến hậu-đặt phòng) kèm bảng kiểm định độ nhạy đối chiếu trực tiếp với chế độ `operational` trên cùng tập Train/Test.

### 7.2. Phân lớp dự đoán hủy phòng

Biến mục tiêu là `is_canceled`. Mẫu được chia 80% train (`95.511` dòng) và 20% test (`23.878` dòng) bằng `train_test_split` có `stratify=y` và `random_state=42`. Các biến số được chuẩn hóa bằng `StandardScaler`, biến phân loại được `OneHotEncoder` trong `Pipeline`. Các cột phản ánh trực tiếp kết cục (`reservation_status`, `reservation_status_date`, `actual_revenue`, `lost_revenue`, `estimated_revenue`) luôn bị loại bỏ.

Ba mô hình được so sánh gồm Logistic Regression, Decision Tree (`max_depth=10`) và Random Forest (`150` cây, `max_depth=16`), chọn mô hình tối ưu theo chỉ số ROC-AUC.

<a id="bang-7-1"></a>

**Bảng 7.1. Kết quả các mô hình phân lớp (chế độ chuẩn `booking-time`, 22 đặc trưng không rò rỉ)**

| Mô hình | Accuracy | Precision | Recall | F1 | ROC-AUC |
| --- | ---: | ---: | ---: | ---: | ---: |
| Logistic Regression | 0.7937 | 0.8005 | 0.5902 | 0.6794 | 0.8648 |
| Decision Tree (max_depth=10) | 0.8236 | 0.7801 | 0.7295 | 0.7539 | 0.9009 |
| Random Forest (150 trees) | 0.8476 | 0.8602 | 0.7029 | 0.7736 | 0.9227 |

<a id="hinh-7-1"></a>

**Hình 7.1. ROC và confusion matrix của các mô hình phân lớp**

![ROC và confusion matrix đã lưu](../../mining/outputs/01_classification_roc_and_cm.png)

Ở chế độ không rò rỉ `booking-time`, Random Forest đạt kết quả cao nhất với Accuracy `84,76%`, Precision `86,02%`, Recall `70,29%`, F1 `0,7736` và ROC-AUC `0,9227` (`4.357` đơn `High Risk`, `18,25%` tập Test). Mức Recall `70,3%` cho thấy mô hình vẫn bỏ sót một phần đơn hủy; khi triển khai vận hành cần hiệu chỉnh ngưỡng xác suất dựa trên chi phí giữa bỏ sót đơn hủy và tác động nhầm tới khách không hủy.

<a id="bang-7-2"></a>

**Bảng 7.2. Mười đặc trưng có importance cao trong Random Forest (chế độ `booking-time` không rò rỉ)**

| Thứ hạng | Đặc trưng | Importance |
| --- | --- | ---: |
| 1 | `deposit_type_No Deposit` | 0.1710 |
| 2 | `is_portugal` | 0.1191 |
| 3 | `deposit_type_Non Refund` | 0.1169 |
| 4 | `lead_time` | 0.1065 |
| 5 | `total_of_special_requests` | 0.0774 |
| 6 | `previous_cancellations` | 0.0627 |
| 7 | `adr` | 0.0421 |
| 8 | `market_segment_name_Online TA` | 0.0409 |
| 9 | `customer_type_Transient` | 0.0272 |
| 10 | `market_segment_name_Groups` | 0.0265 |

**Phân tích rò rỉ thời điểm (Temporal Leakage Audit):** Kiểm tra trực tiếp trên `119.389` dòng sạch cho thấy ba biến hậu-đặt phòng mang tính rò rỉ thời điểm nếu dùng để dự đoán ngay lúc tạo đơn: `required_car_parking_spaces > 0` có **`0 / 7.416` (`0,00%`)** đơn hủy, `is_room_changed = 1` chỉ có **`5,38%`** đơn hủy (`802 / 14.916`) do đổi hạng phòng thường diễn ra tại quầy check-in, và `booking_changes` tích lũy trong suốt thời gian chờ đến ngày nhận phòng. Vì vậy, `mining/run_data_mining.py` sử dụng mặc định chế độ **`--feature-set booking-time`** (22 đặc trưng) và chạy kiểm định độ nhạy trực tiếp với chế độ `Pre-Arrival Operational` (25 đặc trưng) trên cùng tập Train/Test:

<a id="bang-7-2b"></a>

**Bảng 7.2b. Kiểm định độ nhạy rò rỉ thời điểm (`Booking-Time` vs `Pre-Arrival Operational`)**

| Kịch bản đặc trưng (Random Forest — cùng tập Train/Test) | Số đặc trưng | Accuracy | F1 | ROC-AUC |
| --- | ---: | ---: | ---: | ---: |
| **Booking-Time (Leakage-Free — Mặc định)** | 22 | 0.8476 | 0.7736 | 0.9227 |
| Pre-Arrival Operational (+parking, room_changed, booking_changes) | 25 | 0.8584 | 0.7932 | 0.9354 |

Đồng thời, do tập dữ liệu gốc có `31.994` dòng trùng lặp đặt đoàn/đại lý (khiến khoảng `31,98%` tập kiểm thử ngẫu nhiên có bản sao trùng 32 cột trong tập huấn luyện), hướng mở rộng tiếp theo là tách tập validation độc lập để chọn siêu tham số và đánh giá theo lát cắt thời gian (temporal split: huấn luyện 2015–2016, kiểm thử 2017 — nơi tỷ lệ trùng hoàn toàn liên tập bằng `0%`) nhằm kiểm soát hoàn toàn độ ổn định ngoài mẫu.

### 7.3. Phân cụm hồ sơ booking bằng K-Means

K-Means sử dụng 7 đặc trưng đã chuẩn hóa (`lead_time`, `total_nights`, `adr`, `total_guests`, `total_of_special_requests`, `booking_changes`, `previous_cancellations`), loại `1` booking ngoại lai ADR (`adr = 5400`) còn `119.388` dòng. Thuật toán phân nhóm theo hồ sơ booking (không phải định danh khách hàng duy nhất).

Các giá trị Silhouette thực tế (trên thứ tự truy vấn tất định `ORDER BY`) cho `K = 3, 4, 5, 6` lần lượt là **`0.2287`, `0.1989`, `0.1984`, `0.2122`** (tính trên mẫu `6.000` dòng). Hệ thống chọn `K = 4` để đạt bốn chân dung nghiệp vụ rõ nghĩa phục vụ quản trị doanh thu.

<a id="bang-7-3"></a>

**Bảng 7.3. Đặc trưng bốn cụm booking (`K = 4`, `119.388` dòng)**

| Cụm | Nhãn diễn giải | Booking | Lead time TB (ngày) | Số đêm TB | ADR TB (EUR) | Tỷ lệ hủy | Doanh thu thực (EUR) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | Premium & Leisure Long-Stay | 30.494 | 78,05 | 3,87 | 151,84 | 29,95% | 11.827.761,30 |
| 1 | Short-Stay & Last-Minute | 59.345 | 46,71 | 2,59 | 83,57 | 31,52% | 8.229.574,00 |
| 2 | Early-Bird & Group Planners | 29.404 | 245,97 | 4,66 | 86,86 | 55,23% | 5.938.514,79 |
| 3 | High-Risk Repeat Cancellers | 145 | 229,70 | 3,87 | 58,15 | 99,31% | 474,12 |

<a id="hinh-7-2"></a>

**Hình 7.2. Silhouette và tỷ lệ hủy theo cụm booking**

![Phân cụm K-Means và tỷ lệ hủy đã lưu](../../mining/outputs/03_customer_clusters.png)

Cụm `Early-Bird & Group Planners` có thời gian đặt trước rất dài (`245,97` ngày) và tỷ lệ hủy cao (`55,23%`), chiếm `5,81` triệu EUR thất thoát kỳ vọng. Cụm `Premium & Leisure Long-Stay` mang lại doanh thu thực lớn nhất (`11,83` triệu EUR, ADR `151,84` EUR) với tỷ lệ hủy thấp nhất (`29,95%`). Cụm `High-Risk Repeat Cancellers` có tỷ lệ hủy `99,31%` trên quy mô nhỏ (`145` đơn), nên được xem là phân khúc cảnh báo đặc thù thay vì khái quát hóa cho toàn bộ khách quay lại.

### 7.4. Luật kết hợp

Pipeline sử dụng thuật toán **FP-Growth** với ngưỡng **`min_support = 0.05` (`5%`)**, `max_len = 4` và lọc luật theo **`Lift > 1.15`** với vế phải là `Outcome:Canceled` hoặc `Outcome:Check-Out`. Ở chế độ mặc định `--feature-set booking-time`, thuộc tính `Room:Changed` được loại khỏi ma trận giao dịch để tránh tạo các luật tương quan hậu-nghiệp vụ lúc check-in.

Support là tỷ lệ booking chứa cả vế trái và vế phải; Confidence là xác suất có điều kiện xuất hiện vế phải khi thỏa vế trái; Lift đo độ mạnh tương quan dương so với xác suất nền (`Lift > 1`).

<a id="bang-7-4"></a>

**Bảng 7.4. Một số luật kết hợp tiêu biểu đã lưu (`Min Support >= 5%`, `Lift > 1.15`)**

| Vế trái | Kết quả | Support | Confidence | Lift |
| --- | --- | ---: | ---: | ---: |
| `Customer:Transient + Deposit:Non Refund` | `Outcome:Canceled` | 0.1081 | 1.0000 | 2.6996 |
| `Deposit:Non Refund + Hotel:City Hotel` | `Outcome:Canceled` | 0.1076 | 0.9981 | 2.6946 |
| `Deposit:Non Refund + Lead:Long(>90d) + SpecialReq:None` | `Outcome:Canceled` | 0.0964 | 0.9957 | 2.6880 |
| `Customer:Transient-Party + Deposit:No Deposit + SpecialReq:HasReq` | `Outcome:Check-Out` | 0.0516 | 0.9404 | 1.4937 |
| `Deposit:No Deposit + Hotel:Resort Hotel + Lead:Short(<=14d)` | `Outcome:Check-Out` | 0.0868 | 0.9161 | 1.4551 |

Các luật `Non Refund → Canceled` phản ánh đặc thù tập dữ liệu Bồ Đào Nha (đặt cọc không hoàn tiền gắn chặt với khối đặt đoàn/đại lý đặt rất sớm rồi hủy hàng loạt), trong khi nhóm luật `No Deposit + SpecialReq:HasReq` và `Resort Hotel + Lead:Short(<=14d) → Check-Out` (Confidence `91,6%–94,0%`, Lift `1,46–1,49`) phản ánh mức độ cam kết thực tế của khách đặt gần ngày và có yêu cầu cụ thể ngay từ lúc đặt phòng (đã loại bỏ hoàn toàn `Room:Changed` ở chế độ `booking-time`).

### 7.5. Khả năng ứng dụng và giới hạn

Kết quả khai phá bổ sung trực tiếp cho Dashboard (Trang 4 Power BI) bằng cách khoanh vùng phân khúc rủi ro cao (`Early-Bird & Group Planners`, `High Risk`) để bộ phận quản trị doanh thu ưu tiên xác nhận đơn đặt sớm và điều chỉnh hạn mức đặt phòng dự phòng.

Hạn chế gồm phạm vi dữ liệu lịch sử 2015–2017, thiếu định danh khách hàng duy nhất và thời điểm cập nhật từng thuộc tính; trước khi áp dụng sản xuất cần kiểm định theo lát cắt thời gian (temporal split) và đo lường hiệu quả vận hành thực tế.

<a id="chuong-8"></a>

## Chương 8 Ứng dụng Generative AI trong phân tích KPI

### 8.1. Mục tiêu và chức năng đã triển khai

Tầng Generative AI của hệ thống được triển khai theo **kiến trúc hai lớp bổ trợ**, cùng kết nối trực tiếp tới SQL Server `HotelBooking_DW` (`dw.*`) và gọi Gemini API (`gemini-3.5-flash-lite`):

1. **Tóm tắt AI tích hợp ngay trên Power BI Trang 1 ([generate_executive_summaries.py](../../ai/generate_executive_summaries.py)):** Truy vấn trước 12 lát cắt `(ALL / 2015 / 2016 / 2017) × (ALL / City Hotel / Resort Hotel)`, gửi KPI tổng hợp sang Gemini để sinh nhận định tiếng Việt ngắn gọn lưu vào bảng `[dw].[AI_Executive_Summary]`. Power BI đọc bảng này qua DAX `LOOKUPVALUE` (không tạo quan hệ Many-to-Many với `Dim_Date[year]`) và **tự động chuyển về tóm tắt động bằng DAX** ngay khi người dùng lọc thêm Mùa, Trạng thái hoặc nhiều năm để số liệu trên Dashboard không bao giờ lệch nhau.
2. **Ứng dụng hỏi đáp tự do ([ai/app.py](../../ai/app.py)):** Sử dụng Streamlit kết nối trực tiếp tới `HotelBooking_DW` (`dw.*`) để người dùng chọn **tất cả các năm (`All years`) hoặc một năm nhận phòng cụ thể**, chọn tất cả hoặc từng khách sạn, quan sát 5 thẻ KPI cùng biểu đồ tháng sắp xếp đúng trình tự thời gian (`YYYY-MM` / `MM - Month`), sau đó đặt câu hỏi nghiệp vụ tự do và bấm **Generate AI insight**.

Giao diện hiển thị 5 thẻ KPI chính khớp 1–1 với Trang 1 Power BI (`Total Bookings`, `Canceled & No-Show`, `Actual Revenue`, `Total Lost Revenue`, `Weighted ADR`), biểu đồ `Canceled` vs `No-show` theo tháng, cùng khối chỉ số vận hành & phân rã chi tiết (`Completed bookings`, `Canceled` vs `No-Show`, `Room nights sold`, `Revenue at risk*` loại ngoại lai `adr`, `Bookings with room changes`). Lớp tóm tắt nhúng Dashboard (`generate_executive_summaries.py`) đã chạy trực tiếp với `GEMINI_API_KEY` thật trên model `gemini-3.5-flash-lite`, ghi thành công `12/12` lát cắt (`source_mode = 'GEMINI'`) vào `[dw].[AI_Executive_Summary]` và hiển thị live ở cuối cả 4 trang Power BI cùng nút **`Hỏi đáp sâu với Gemini AI ↗`** trỏ thẳng sang `http://localhost:8501`.

### 8.2. Truy vấn dữ liệu và tạo ngữ cảnh cho mô hình

Ứng dụng dùng SQLAlchemy với các truy vấn SQL cố định có tham số (`:year`, `:hotel`) và chỉ cho phép đọc schema hợp lệ (mặc định **`BI_SCHEMA=dw`**, đọc trực tiếp DDS do SSIS nạp). Chuỗi kết nối được nạp qua `.env` (`HOTELBOOKING_SQLALCHEMY_URL`).

LLM chỉ nhận gói `KPI_CONTEXT_JSON` tổng hợp (bộ lọc, KPI và xu hướng theo tháng) — **tuyệt đối không có quyền sinh/chạy SQL và không nhận dữ liệu booking thô**.

<a id="hinh-8-1"></a>

**Hình 8.1. Luồng kiến trúc Generative AI hai lớp an toàn với Gemini (`gemini-3.5-flash-lite`)**

![Luồng kiến trúc Generative AI hai lớp với Gemini](figures/fig_8_1_gemini_ai_flow.png)

Gemini được gọi qua thư viện `google-genai`, sử dụng `GEMINI_API_KEY` (hoặc `GOOGLE_API_KEY`) và model mặc định **`gemini-3.5-flash-lite`** (cấu hình linh hoạt qua `GEMINI_MODEL` trong `.env`). Tham số sinh văn bản đặt `temperature = 0.2`, `max_output_tokens = 900`, kèm system instruction buộc mô hình chỉ bám số liệu trong `KPI_CONTEXT_JSON`, phân biệt tương quan với nhân quả và từ chối suy diễn khi thiếu dữ liệu.

### 8.3. Thống nhất định nghĩa KPI giữa AI và Power BI

Năm thẻ KPI điều hành ở đầu trang Streamlit khớp tuyệt đối (Single Source of Truth) với Trang 1 Power BI và SQL OLAP: **`119.389`** tổng đơn, **`44.224`** đơn hủy & No-Show (`is_canceled = 1`, `37,04%`), **`€25.996.324`** doanh thu thực tế, **`€16.727.237`** tổng thất thoát (`Total Lost Revenue`) và **`€101,93`** Weighted ADR.

Bên cạnh đó, khối phân rã vận hành hiển thị bổ sung tách riêng **Canceled** (`43.017` đơn, `36,0%`) với **No-Show** (`1.207` đơn, `1,0%`) và chỉ số tham khảo **Revenue at risk\*** lọc cờ ngoại lai `is_adr_outlier = 0` (`€16.721.837`, chênh đúng `€5.400` từ 1 đơn ngoại lai `adr = 5400`). Cả hai nhóm chỉ số đều được gửi vào `KPI_CONTEXT_JSON` để Gemini diễn giải nhất quán tuyệt đối với Dashboard.

Ví dụ đầu ra thực tế đã sinh live vào bảng `[dw].[AI_Executive_Summary]` cho lát cắt tổng `ALL|ALL` (`source_mode = 'GEMINI'`, `model_name = 'gemini-3.5-flash-lite'`) và hiển thị trực tiếp ở cuối cả 4 trang Power BI: *"City Hotel có tỷ lệ hủy cao hơn Resort Hotel tới 14,0 điểm %, kéo theo rủi ro lớn từ phân khúc Online TA với tổn thất doanh thu lên tới €16,73 triệu. Quản lý doanh thu cần siết chặt chính sách đặt phòng và thắt chặt điều kiện hoàn hủy của nhóm Online TA để tối ưu dòng tiền."* Đối chiếu trực tiếp với bảng SQL OLAP và Power BI cho thấy chênh lệch hủy đúng bằng `41,73% - 27,76% = 13,97 điểm %` (làm tròn `14,0 điểm %`) và tổng thất thoát đúng bằng `€16.727.237,12` (`€16,73 triệu`), xác nhận mô hình bám sát 100% ngữ cảnh JSON và không ảo giác số liệu.

Bộ lọc hỗ trợ cả tổng toàn giai đoạn (`All years`) lẫn từng năm/khách sạn; ngữ cảnh của `ai/app.py` hiện tập trung vào KPI tổng hợp và xu hướng tháng, có thể mở rộng thêm chiều bảng `[mining].*` ở giai đoạn tiếp theo.

### 8.4. Kiểm tra chất lượng và phạm vi hoàn thiện

<a id="bang-8-1"></a>

**Bảng 8.1. Tiêu chí cho chức năng Generative AI**

| Nội dung | Triển khai hiện có | Kiểm tra cần thực hiện trên Windows |
| --- | --- | --- |
| Truy vấn KPI | SQL cố định có tham số (`:year`, `:hotel`), mặc định `BI_SCHEMA=dw`, hỗ trợ `All years` | Đối chiếu kết quả `All years` khớp `119.389` đơn & `€25.996.324` trên SQL/Power BI |
| Phạm vi ngữ cảnh | JSON tổng hợp và xu hướng tháng sắp xếp đúng trình tự thời gian | Kiểm tra tính đầy đủ của JSON truyền vào Gemini |
| Diễn giải | Prompt tiếng Việt `temperature=0.2` yêu cầu trích số liệu cụ thể | So sánh câu trả lời Gemini với `KPI_CONTEXT_JSON` để xác nhận không ảo giác |
| Định nghĩa KPI | 5 thẻ chính khớp 100% Power BI; khối chi tiết tách Canceled/No-Show & Revenue at risk* (loại outlier `€5.400`) | Đối chiếu đặt song song màn hình Power BI và Streamlit trong video demo |
| Kết nối LLM | Mặc định `gemini-3.5-flash-lite`, đọc khóa từ `.env`, bắt lỗi rõ ràng | Đã chạy thực tế live `12/12` lát cắt với `GEMINI_API_KEY` (`source_mode = 'GEMINI'`) hiển thị trên Hình 5.1; có thể chụp bổ sung giao diện hỏi đáp `streamlit run ai/app.py` khi quay demo |

<a id="chuong-9"></a>

## Chương 9 Đánh giá hệ thống và kết luận

### 9.1. Tổng hợp kết quả đạt được

Đề tài đã triển khai hoàn chỉnh hệ thống BI theo 5 giai đoạn chuẩn: từ CSV nguồn (`119.390` dòng) qua Staging (`Raw / Clean / Quarantine`) vào thẳng DDS Galaxy Schema (`9` Dimension + `2` Fact) bằng **5 package Pure SSIS Data Flow (`00`–`04`)** cùng cơ chế kiểm toán `[meta]` và lập lịch tự động **Windows Task Scheduler**.

Ở tầng phân tích và AI, **Power BI** (VertiPaq Tabular OLAP) cung cấp **18 bảng thuần nghiệp vụ**, **17 quan hệ `1:*`**, **6 hierarchies**, **45 DAX measures** (tổ chức đúng 7 Display Folders, tính gia quyền đầy đủ và tích hợp khung **Tóm tắt Điều hành AI** qua `LOOKUPVALUE` + fallback DAX) trên **4 trang (`Q1`–`Q6`, 51 visuals)**, đối chiếu song song với **8/8 truy vấn SQL Extension for OLAP**. Pipeline **Python Data Mining** (`CRISP-DM`) sinh 5 bảng `[mining].*` tích hợp thẳng lên Trang 4 Power BI, và tầng Generative AI (`ai/generate_executive_summaries.py` + `Streamlit/Gemini` `gemini-3.5-flash-lite`) cung cấp cả tóm tắt ngay trên Dashboard lẫn hỏi đáp tự do an toàn đọc trực tiếp từ `[dw]`.

### 9.2. Kiểm chứng số liệu và phạm vi kết quả

Kiểm chứng trực tiếp trên dữ liệu nguồn `119.390` dòng xác nhận `119.389` booking hợp lệ, `1` dòng cách ly (`ERR_NEGATIVE_ADR`, `adr = -6,38`), `44.224` booking hủy/No-Show (`37,04%`), `255.030` đêm lưu trú thực tế (`Fact_Daily_Stay_Snapshot`), `€25.996.324,21` doanh thu quy ước và `€16.727.237,12` giá trị booking hủy — khớp tuyệt đối từng cent giữa CSV gốc, SQL Server DW, SQL OLAP (`sql_olap_output.txt`) và Power BI.

<a id="bang-9-1"></a>

**Bảng 9.1. Phạm vi đánh giá các thành phần**

| Thành phần | Bằng chứng hiện có | Việc kiểm chứng cuối trên máy Windows |
| --- | --- | --- |
| Nguồn và Profiling | CSV local (`119.390` dòng), script profiling/tách batch và Chương 2 | Đã hoàn tất 100% |
| Staging, DDS & 5-Package SSIS | DDL (`01`–`04`), 5 `.dtsx` + `.dtproj` (`DontSaveSensitive`, `SQLServer2022`), duplicate guard theo đường dẫn & basename, `10` log `SUCCESS` đã ghi nhận | Đã đồng bộ `ProtectionLevel = 0` cả 5 `.dtsx`, build sạch `.ispac` (`0 failed`) & xác nhận `16/16` log `SUCCESS`; chỉ cần chụp bổ sung ảnh Visual Studio nếu muốn đưa thêm vào phụ lục |
| Lập lịch tự động | `run_scheduled_ssis.ps1` & `manage_ssis_schedule.ps1` dùng `$PSScriptRoot` và truyền đủ `-ProjectRoot` | Cài thử task và chụp ảnh trạng thái `Status` / thư mục `archive` |
| Power BI Tabular OLAP & 4 Trang | `.pbip`/`.pbix` (18 bảng, 45 DAX, 7 folders, 51 visuals, có khung Tóm tắt Điều hành AI), 4 ảnh thực tế (Hình 5.1–5.4); đã gỡ số cứng trên banner Trang 4 và sửa `Cluster Cancel Rate` gia quyền | Đã hoàn tất: chỉnh Trang 1 `1280×800` (slicer `60px`, khung AI `112px`), Refresh thành công với `dw.AI_Executive_Summary` & `booking-time` mining, đã cập nhật đủ 4 ảnh mới (Hình 5.1–5.4) |
| SQL Extension for OLAP | `01_sql_olap_queries.sql` và `sql_olap_output.txt` (`8/8` truy vấn đạt, khớp từng cent) | Đã hoàn tất 100% |
| Data Mining (CRISP-DM) | `run_data_mining.py` (portable, `ORDER BY` tất định, mặc định `booking-time` + bảng kiểm định rò rỉ, `FP-Growth` `5%`), `requirements.txt` đủ 10/10 thư viện | Đã hoàn tất trên Windows: Random Forest `booking-time` đạt `84,76%` / `AUC 0,9227` (khớp `23.878/23.878` khóa `booking_sk`), đã cập nhật biểu đồ & Chương 7 |
| Generative AI (`Streamlit + Gemini`) | `ai/app.py` (`BI_SCHEMA=dw`, `gemini-3.5-flash-lite`, `All years`, biểu đồ tháng theo thứ tự thời gian) | Đã hoàn tất sinh live `12/12` tóm tắt `GEMINI` vào `dw.AI_Executive_Summary` hiển thị ở cuối cả 4 trang Power BI kèm nút mở `http://localhost:8501`; chạy `streamlit run ai/app.py` khi trình diễn hỏi đáp trong video demo |

### 9.3. Hạn chế

- **Giới hạn dữ liệu nguồn:** Tập dữ liệu lịch sử giai đoạn 2015–2017 đã ẩn danh mã booking và định danh khách hàng, không có số liệu thanh toán/hoàn cọc thực tế cũng như tổng số phòng khả dụng để tính tỷ lệ lấp đầy (occupancy %).
- **Phạm vi nạp tăng dần:** Cơ chế `INCREMENTAL` vận hành theo lô tệp tĩnh (`SourceBatchId`) có chặn nạp trùng theo đường dẫn và tên tệp; chưa xử lý CDC cập nhật trạng thái trên cùng một booking do thiếu khóa tự nhiên PMS.
- **Đánh giá mô hình khai phá:** Dù đã loại trừ 3 biến hậu-đặt phòng ở chế độ mặc định `booking-time`, đánh giá hiện dùng Stratified split ngẫu nhiên; cần bổ sung kiểm thử theo lát cắt thời gian (temporal validation) khi triển khai thực tế.

### 9.4. Hướng hoàn thiện

Các hạng mục kỹ thuật cốt lõi trên Windows đã hoàn tất 100% (biên dịch `.ispac` 0 lỗi, chạy lại Data Mining `booking-time`, nạp đủ 12 lát cắt `dw.AI_Executive_Summary`, Refresh Power BI và cập nhật đủ 4 ảnh chụp Hình 5.1–5.4). Bảng `dw.AI_Executive_Summary` cũng đã được sinh live đầy đủ `12/12` lát cắt bằng `gemini-3.5-flash-lite` và hiển thị trực tiếp trên Hình 5.1 cùng nút liên kết tới Streamlit Q&A. Các bước đóng gói cuối trước khi nộp chỉ còn: (1) điền thông tin trang bìa, xuất bản Word/PDF hoàn chỉnh; và (2) quay Video Demo toàn luồng (kèm màn hình hỏi đáp `streamlit run ai/app.py`).

### 9.5. Kết luận

Đề tài đã xây dựng thành công một hệ thống Business Intelligence tích hợp Data Mining và Generative AI gọn gàng, nhất quán trên nền tảng **Microsoft BI Pure SSIS (5 packages) + SQL Server Galaxy Schema + Power BI Tabular OLAP (4 trang `Q1`–`Q6`) + SQL OLAP + Python CRISP-DM + Streamlit Gemini**. Hai bảng Fact giải quyết trọn vẹn bài toán giữ nguyên grain giao dịch và phân bổ công suất theo đêm lưu trú thực tế; mọi chỉ số lõi đều đối chiếu khớp tuyệt đối giữa dữ liệu gốc, kho dữ liệu, SQL OLAP và Dashboard.

<a id="tai-lieu-tham-khao"></a>

## Tài liệu tham khảo

1. **Đề bài học phần.** *Mini Project: Xây dựng hệ thống Business Intelligence tích hợp AI.* Bản PDF lưu tại [docs/requirements](../requirements/).
2. **Công bố dữ liệu gốc.** N. António, A. de Almeida, and L. Nunes, *"Hotel booking demand datasets,"* *Data in Brief*, vol. 22, pp. 41–49, 2019; bản phân phối trên [Kaggle](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand).
3. **Tài liệu khám phá và thiết kế nền.** [Khám phá bài toán, Data Profiling và thiết kế Data Warehouse](../phase1_discovery_and_modeling.md).
4. **Thiết kế vật lý và ETL.** [SQL DDL](../../sql/ddl/), [SQL Helpers tham khảo](../../sql/procedures/05_sp_etl_helpers.sql), [project SSIS](../../ssis/HotelBooking_ETL/) và [hướng dẫn SSIS](../../ssis/README.md).
5. **Mô hình và báo cáo Power BI.** [Semantic Model](../../bi/dashboards/HotelBooking_BI.SemanticModel/), [Report definitions](../../bi/dashboards/HotelBooking_BI.Report/), [tài liệu Power BI](../../bi/README.md), [đặc tả Dashboard](../../bi/dashboard_spec.md) và [ảnh Power BI](figures/).
6. **SQL Extension for OLAP.** [8 truy vấn SQL OLAP](../../sql/olap/01_sql_olap_queries.sql) và [kết quả thực thi](../../sql/olap/sql_olap_output.txt).
7. **Data Mining.** [Mã nguồn pipeline](../../mining/run_data_mining.py), [báo cáo kết quả](../../mining/README.md) và [biểu đồ đầu ra](../../mining/outputs/).
8. **Tự động hóa SSIS.** [Runner Incremental](../../ssis/scripts/run_scheduled_ssis.ps1) và [quản lý lịch Windows](../../ssis/scripts/manage_ssis_schedule.ps1).
9. **Ứng dụng Generative AI.** [Ứng dụng Streamlit/Gemini](../../ai/app.py), [hướng dẫn AI](../../ai/README.md) và [mẫu cấu hình](../../.env.example).

<a id="phu-luc"></a>

## Phụ lục triển khai và minh chứng

### Phụ lục A Hướng dẫn tái lập

Môi trường triển khai gồm Windows, SQL Server 2022 (`.\SQLEXPRESS`), Visual Studio / SSDT (SSIS Projects + `DTExec 16.0`), Power BI Desktop và Python 3.10+.

1. Tải `hotel_bookings.csv` từ Kaggle đặt vào `data/raw/hotel_bookings.csv`. Từ thư mục gốc repo, tạo môi trường ảo, cài đầy đủ 10 thư viện trong `requirements.txt`, chạy profiling và tách 2 batch:

   ```powershell
   py -3.10 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   python scripts/data_profiling.py --input data/raw/hotel_bookings.csv
   python scripts/split_incremental_batches.py --input data/raw/hotel_bookings.csv --out-dir data/batches
   Copy-Item .env.example .env
   ```

2. Khởi tạo cơ sở dữ liệu và các bảng trên SQL Server (`.\SQLEXPRESS`) theo thứ tự 4 script DDL bắt buộc (`05_sp_etl_helpers.sql` là tùy chọn tham khảo):

   ```text
   sql/ddl/01_init_databases_and_schemas.sql
   sql/ddl/02_ddl_metadata.sql
   sql/ddl/03_ddl_staging.sql
   sql/ddl/04_ddl_dds_dw.sql
   ```

3. Mở `ssis/HotelBooking_ETL/HotelBooking_ETL.slnx` trong Visual Studio (SSDT 2022), build `.ispac` và chạy tuần tự `FULL` (batch 2015–2016) → `INCREMENTAL` (batch 2017) bằng lệnh tương đối không phụ thuộc đường dẫn máy:

   ```powershell
   $repo   = (Get-Location).Path
   $dtexec = 'C:\Program Files\Microsoft SQL Server\160\DTS\Binn\DTExec.exe'
   $ispac  = Join-Path $repo 'ssis\HotelBooking_ETL\bin\Development\HotelBooking_ETL.ispac'

   # FULL Load (2015–2016)
   & $dtexec /Proj $ispac /Pack '00_Master_Orchestrator.dtsx' `
     /SET '\Package.Variables[$Package::LoadType];FULL' `
     /SET ("\Package.Variables[`$Package::SourceFile];" + (Join-Path $repo 'data\batches\batch_01_initial_2015_2016.csv'))

   # INCREMENTAL Load (2017)
   & $dtexec /Proj $ispac /Pack '00_Master_Orchestrator.dtsx' `
     /SET '\Package.Variables[$Package::LoadType];INCREMENTAL' `
     /SET ("\Package.Variables[`$Package::SourceFile];" + (Join-Path $repo 'data\batches\batch_02_incremental_2017.csv'))
   ```

4. Kiểm thử lập lịch tự động Windows Task Scheduler (tự nhận `$ProjectRoot` theo vị trí script):

   ```powershell
   powershell -ExecutionPolicy Bypass -File ssis\scripts\manage_ssis_schedule.ps1 -Action Install -ScheduleType Demo -IntervalMinutes 1
   powershell -ExecutionPolicy Bypass -File ssis\scripts\manage_ssis_schedule.ps1 -Action Status
   powershell -ExecutionPolicy Bypass -File ssis\scripts\manage_ssis_schedule.ps1 -Action Disable
   ```

5. Chạy pipeline Data Mining CRISP-DM và sinh 28 bản tóm tắt Gemini cho cả 4 trang Power BI vào `[dw].[AI_Executive_Summary]` trước khi Refresh Power BI:

   ```powershell
   python mining/run_data_mining.py
   python ai/generate_executive_summaries.py
   ```

6. Mở `bi/dashboards/HotelBooking_BI.pbip` trong Power BI Desktop (chỉnh `SqlServerName` nếu khác `.\SQLEXPRESS`), bấm **Refresh**, kiểm tra đủ 4 trang (`Q1`–`Q6`), Drill-down và Drill-Through, sau đó **File → Save As** thành `bi/dashboards/HotelBooking_BI.pbix`.

7. Cấu hình `GEMINI_API_KEY` trong `.env` (`BI_SCHEMA=dw`, `GEMINI_MODEL=gemini-3.5-flash-lite`) và khởi chạy ứng dụng Generative AI từ thư mục gốc:

   ```powershell
   streamlit run ai/app.py
   ```

### Phụ lục B Danh mục DAX measures

<a id="bang-b-1"></a>

**Bảng B.1. Danh mục 45 DAX measures**

| STT | Measure | Nhóm hiển thị |
| --- | --- | --- |
| 1 | `Total Bookings` | 01. Sản lượng đặt phòng |
| 2 | `Completed Bookings` | 01. Sản lượng đặt phòng |
| 3 | `Canceled Bookings` | 01. Sản lượng đặt phòng |
| 4 | `Cancellation Rate (%)` | 01. Sản lượng đặt phòng |
| 5 | `No-Show Bookings` | 01. Sản lượng đặt phòng |
| 6 | `No-Show Rate (%)` | 01. Sản lượng đặt phòng |
| 7 | `Total Estimated Revenue` | 02. Doanh thu & Giá phòng |
| 8 | `Total Actual Revenue` | 02. Doanh thu & Giá phòng |
| 9 | `Total Lost Revenue` | 02. Doanh thu & Giá phòng |
| 10 | `Revenue Loss Ratio (%)` | 02. Doanh thu & Giá phòng |
| 11 | `Total Room Nights Sold` | 02. Doanh thu & Giá phòng |
| 12 | `Weighted ADR` | 02. Doanh thu & Giá phòng |
| 13 | `Avg Booking Value` | 02. Doanh thu & Giá phòng |
| 14 | `Top 10 Country Actual Revenue` | 02. Doanh thu & Giá phòng |
| 15 | `Top 10 Country Lost Revenue` | 02. Doanh thu & Giá phòng |
| 16 | `Avg Lead Time (Days)` | 03. Vận hành & Khách hàng |
| 17 | `Avg Length of Stay (ALOS)` | 03. Vận hành & Khách hàng |
| 18 | `Total Guests Checked-In` | 03. Vận hành & Khách hàng |
| 19 | `Room Change Count` | 03. Vận hành & Khách hàng |
| 20 | `Room Change Rate (%)` | 03. Vận hành & Khách hàng |
| 21 | `Repeat Guest Bookings` | 03. Vận hành & Khách hàng |
| 22 | `Repeat Guest Rate (%)` | 03. Vận hành & Khách hàng |
| 23 | `Daily Room Nights Occupied` | 04. Công suất lưu trú theo ngày |
| 24 | `Daily Allocated Revenue` | 04. Công suất lưu trú theo ngày |
| 25 | `Weekend Allocated Revenue` | 04. Công suất lưu trú theo ngày |
| 26 | `Weekday Allocated Revenue` | 04. Công suất lưu trú theo ngày |
| 27 | `Weekend Room Nights` | 04. Công suất lưu trú theo ngày |
| 28 | `Weekday Room Nights` | 04. Công suất lưu trú theo ngày |
| 29 | `Avg Lead Time (Canceled)` | 05. Chẩn đoán & Role-Playing |
| 30 | `Avg Lead Time (Check-Out)` | 05. Chẩn đoán & Role-Playing |
| 31 | `Bookings by Booking Date` | 05. Chẩn đoán & Role-Playing |
| 32 | `Mining Cluster Count` | 06. Khai phá & Nguy cơ hủy |
| 33 | `Mining Best Accuracy` | 06. Khai phá & Nguy cơ hủy |
| 34 | `Mining Best ROC-AUC` | 06. Khai phá & Nguy cơ hủy |
| 35 | `Mining High Risk Bookings` | 06. Khai phá & Nguy cơ hủy |
| 36 | `Mining Predicted Bookings` | 06. Khai phá & Nguy cơ hủy |
| 37 | `Cluster Bookings` | 06. Khai phá & Nguy cơ hủy |
| 38 | `Cluster Cancel Rate` | 06. Khai phá & Nguy cơ hủy |
| 39 | `Cluster Actual Revenue` | 06. Khai phá & Nguy cơ hủy |
| 40 | `Feature Importance Score` | 06. Khai phá & Nguy cơ hủy |
| 41 | `AI Summary Source` | 07. Tóm tắt AI điều hành |
| 42 | `AI Executive Summary` | 07. Tóm tắt AI điều hành |

### Phụ lục C Các phép đối soát đề nghị

Các truy vấn sau dùng để đối soát trực tiếp toàn chuỗi `Raw → Clean/Error → DDS Fact` trên SQL Server sau mỗi lượt nạp:

```sql
USE HotelBooking_DW;

-- 1. Kiểm tra số dòng theo batch, tách riêng hai grain Fact.
SELECT batch_id, COUNT_BIG(*) AS raw_rows
FROM stg.hotel_bookings_raw GROUP BY batch_id;
SELECT batch_id, COUNT_BIG(*) AS clean_rows
FROM stg.hotel_bookings_clean GROUP BY batch_id;
SELECT batch_id, COUNT_BIG(*) AS error_rows
FROM stg.hotel_bookings_error GROUP BY batch_id;
SELECT batch_id, COUNT_BIG(*) AS booking_rows
FROM dw.Fact_Hotel_Booking GROUP BY batch_id;
SELECT batch_id, COUNT_BIG(*) AS stay_nights,
       SUM(daily_revenue) AS allocated_revenue
FROM dw.Fact_Daily_Stay_Snapshot GROUP BY batch_id;

-- 2. Staging Clean và dw.Fact_Hotel_Booking phải khớp 100% tập định danh dòng nguồn.
SELECT COALESCE(c.staging_row_id, f.booking_source_id) AS source_row_id
FROM stg.hotel_bookings_clean c
FULL OUTER JOIN dw.Fact_Hotel_Booking f
    ON f.booking_source_id = c.staging_row_id
WHERE c.staging_row_id IS NULL OR f.booking_source_id IS NULL;

-- 3. Đảm bảo không có trùng lặp khóa nghiệp vụ ở cả 2 bảng Fact.
SELECT booking_source_id, COUNT_BIG(*) AS occurrences
FROM dw.Fact_Hotel_Booking
GROUP BY booking_source_id HAVING COUNT_BIG(*) > 1;
SELECT booking_source_id, night_index, COUNT_BIG(*) AS occurrences
FROM dw.Fact_Daily_Stay_Snapshot
GROUP BY booking_source_id, night_index HAVING COUNT_BIG(*) > 1;

-- 4. Kiểm tra nhật ký Audit, Watermark và chất lượng dữ liệu.
SELECT * FROM meta.etl_batch_log ORDER BY batch_id;
SELECT * FROM meta.etl_watermark;
SELECT * FROM meta.data_quality_log ORDER BY batch_id, rule_name;
```

Trên mỗi batch nguồn, hệ thống yêu cầu `Raw = Clean + Error` và `Clean = Fact_Hotel_Booking` theo cả số dòng lẫn tập định danh `booking_source_id`; đồng thời tổng số đêm và `daily_revenue` của `Fact_Daily_Stay_Snapshot` phải khớp tuyệt đối với tổng `total_nights` và `actual_revenue` của các đơn `Check-Out` có `total_nights > 0`.

### Phụ lục D Danh mục minh chứng khi nộp

<a id="bang-d-1"></a>

**Bảng D.1. Minh chứng và vị trí đối chiếu**

| Minh chứng | Tình trạng trong repo | Vị trí đối chiếu trong báo cáo |
| --- | --- | --- |
| Profiling và sơ đồ mô hình | Đầy đủ tài liệu và 2 ảnh lược đồ sao vật lý (`schema_fact_hotel_booking.png`, `schema_fact_daily_stay.png`) | Chương 2 và 3 (Hình 3.1–3.2) |
| Control Flow và Data Flow SSIS (5 packages) | Đầy đủ 5 `.dtsx` + `.dtproj` chuẩn `SQLServer2022` và sơ đồ `figures/ssis_control_data_flow.png`; bổ sung ảnh chụp Visual Studio sau rebuild | Chương 4 |
| Log Full, Incremental, Duplicate Guard & DQ | Đã xác nhận `10` log `SUCCESS`, watermark `2017-08-31`; bổ sung ảnh trích xuất bảng `meta.etl_batch_log` mới nhất | Chương 4 và Phụ lục C |
| Lịch nạp tự động Windows Task Scheduler | Đầy đủ 2 script PowerShell di động (`$PSScriptRoot`); bổ sung ảnh trạng thái `Status` và thư mục `archive` | Mục 4.7 và Phụ lục A |
| Power BI 4 trang thuần nghiệp vụ (`Q1`–`Q6`) | Đã hoàn tất: `.pbip`/`.pbix` (18 bảng, 45 DAX, 7 folders, 51 visuals, khung Tóm tắt AI `112px`) và đủ 4 ảnh chụp mới nhất sau Refresh (Hình 5.1–5.4) | Chương 5 (Hình 5.1–5.4) |
| SQL Extension for OLAP (`8/8` truy vấn) | Đầy đủ mã nguồn và file kết quả thực thi khớp từng cent (`sql_olap_output.txt`) | Chương 6 |
| Data Mining (CRISP-DM & kiểm định rò rỉ) | Đã chạy chốt trên Windows: `booking-time` đạt `84,76% / AUC 0,9227`, bảng đối chiếu `operational` (`85,84% / 0,9354`), 5 bảng SQL & 4 biểu đồ mới nhất | Chương 7 |
| Ứng dụng Generative AI (`Streamlit + Gemini`) | Đã chạy live `12/12` lát cắt `gemini-3.5-flash-lite` vào `dw.AI_Executive_Summary` hiển thị trên Hình 5.1 và gắn nút mở `http://localhost:8501`; đầy đủ mã nguồn `ai/app.py` (`BI_SCHEMA=dw`, `All years`) phục vụ demo hỏi đáp trực tiếp | Chương 8 |
| Video demo toàn luồng | Quay hoàn thiện sau khi thực thi các bước trên Windows | Bộ sản phẩm nộp kèm |

Báo cáo đã tích hợp đủ 4 ảnh chụp Power BI mới nhất (Hình 5.1–5.4) và biểu đồ Data Mining `booking-time` mới nhất (Hình 7.1–7.2). Khi hoàn thiện bản nộp cuối, chỉ cần điền thông tin trang bìa và xuất Word/PDF kiểm tra đánh số trang (bộ 4 ảnh Power BI kèm tóm tắt Gemini live `gemini-3.5-flash-lite` và biểu đồ Data Mining `booking-time` đã tích hợp đầy đủ).
