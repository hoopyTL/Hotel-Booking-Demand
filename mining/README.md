# Báo cáo Kết quả Data Mining — Hotel Booking Demand (`mining/`)

Dữ liệu đầu vào được trích xuất trực tiếp từ kho dữ liệu **SQL Server `HotelBooking_DW` (`dw.Fact_Hotel_Booking` JOIN `dw.Dim_*`, `ORDER BY f.booking_source_id, f.booking_sk`, `119,389` giao dịch)** và kết quả khai phá được lưu ngược về schema **`[mining]`** trên SQL Server.

---

## 1. Classification — Dự đoán Hủy phòng (`is_canceled`)

* **Tập dữ liệu:** 80% Train (`95,511` dòng) / 20% Test (`23,878` dòng), chia tầng (Stratified, `random_state=42`) theo `is_canceled`, loại bỏ hoàn toàn các cột rò rỉ đích (`reservation_status`, `actual_revenue`, `lost_revenue`) và 3 cột hậu-đặt phòng (`booking_changes`, `required_car_parking_spaces`, `is_room_changed` — chế độ **`booking-time`**).
* **Mô hình tốt nhất:** **`Random Forest (150 trees)`**

| model_name | accuracy | precision | recall | f1_score | roc_auc | train_rows | test_rows |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Logistic Regression | 0.7937 | 0.8005 | 0.5902 | 0.6794 | 0.8648 | 95511 | 23878 |
| Decision Tree (max_depth=10) | 0.8236 | 0.7801 | 0.7295 | 0.7539 | 0.9009 | 95511 | 23878 |
| Random Forest (150 trees) | 0.8476 | 0.8602 | 0.7029 | 0.7736 | 0.9227 | 95511 | 23878 |

### Kiểm định độ nhạy Rò rỉ Thời điểm (`Booking-Time` vs `Pre-Arrival Operational`)

Do `required_car_parking_spaces` (`0/7,416` đơn hủy), `is_room_changed` (thường gán khi check-in) và `booking_changes` có thể phát sinh sau thời điểm đặt phòng, bảng dưới đối chiếu trực tiếp Random Forest trên cùng tập Train/Test:

| scenario | feature_count | accuracy | f1_score | roc_auc |
| --- | --- | --- | --- | --- |
| Booking-Time (Leakage-Free) | 22 | 0.8476 | 0.7736 | 0.9227 |
| Pre-Arrival Operational (+parking, room_changed, booking_changes) | 25 | 0.8584 | 0.7932 | 0.9354 |

### Top 10 yếu tố quyết định khả năng hủy phòng (Feature Importance)

| rank_no | feature_name | importance |
| --- | --- | --- |
| 1 | deposit_type_No Deposit | 0.17097038127299383 |
| 2 | is_portugal | 0.11908038646012613 |
| 3 | deposit_type_Non Refund | 0.11686487623308169 |
| 4 | lead_time | 0.10650758143071705 |
| 5 | total_of_special_requests | 0.07744286558241927 |
| 6 | previous_cancellations | 0.06269942215743293 |
| 7 | adr | 0.04210794861774346 |
| 8 | market_segment_name_Online TA | 0.04090000334520373 |
| 9 | customer_type_Transient | 0.02723976573795744 |
| 10 | market_segment_name_Groups | 0.02646251416439446 |

* Biểu đồ: `mining/outputs/01_classification_roc_and_cm.png`, `mining/outputs/02_feature_importance.png`
* Bảng SQL kết quả: `[mining].[model_evaluation_metrics]`, `[mining].[feature_importance]`, `[mining].[booking_cancellation_predictions]` (`23,878` bản ghi test kèm xác suất hủy & nhãn `Low / Medium / High Risk`).

---

## 2. Clustering — Phân cụm Khách hàng (`K-Means`, K = 4)

* **Chỉ số Silhouette theo số cụm K:** `{3: 0.2287, 4: 0.1989, 5: 0.1984, 6: 0.2122}`

| cluster_id | cluster_label | booking_count | avg_lead_time | avg_total_nights | avg_adr | cancel_rate_pct | total_actual_revenue | total_lost_revenue |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | Premium & Leisure Long-Stay | 30494 | 78.05 | 3.87 | 151.84 | 29.95 | 11827761.3 | 6201220.26 |
| 1 | Short-Stay & Last-Minute | 59345 | 46.71 | 2.59 | 83.57 | 31.52 | 8229574.0 | 4680877.01 |
| 2 | Early-Bird & Group Planners | 29404 | 245.97 | 4.66 | 86.86 | 55.23 | 5938514.79 | 5813946.25 |
| 3 | High-Risk Repeat Cancellers | 145 | 229.7 | 3.87 | 58.15 | 99.31 | 474.12 | 25793.6 |

* Biểu đồ: `mining/outputs/03_customer_clusters.png`
* Bảng SQL kết quả: `[mining].[customer_clusters_summary]`

---

## 3. Association Rules — Khai phá Luật kết hợp (`FP-Growth`)

Tìm các tổ hợp thuộc tính có mối liên hệ mạnh (`Lift > 1.15`, `Min Support >= 5%`) dẫn đến kết cục `Outcome:Canceled` hoặc `Outcome:Check-Out`:

| antecedent_str | consequent_str | support | confidence | lift |
| --- | --- | --- | --- | --- |
| Customer:Transient + Deposit:Non Refund | Outcome:Canceled | 0.1081 | 1.0 | 2.6996 |
| Customer:Transient + Deposit:Non Refund + SpecialReq:None | Outcome:Canceled | 0.108 | 1.0 | 2.6996 |
| Customer:Transient + Deposit:Non Refund + Segment:Groups | Outcome:Canceled | 0.0667 | 1.0 | 2.6996 |
| Customer:Transient + Deposit:Non Refund + Lead:Long(>90d) | Outcome:Canceled | 0.0841 | 1.0 | 2.6996 |
| Customer:Transient + Deposit:Non Refund + Hotel:City Hotel | Outcome:Canceled | 0.0946 | 1.0 | 2.6996 |
| Deposit:Non Refund + Hotel:City Hotel + Segment:Groups | Outcome:Canceled | 0.0641 | 0.9995 | 2.6982 |
| Deposit:Non Refund + Hotel:City Hotel + Lead:Long(>90d) | Outcome:Canceled | 0.0848 | 0.999 | 2.697 |
| Deposit:Non Refund + Hotel:City Hotel + SpecialReq:None | Outcome:Canceled | 0.1074 | 0.9984 | 2.6952 |
| Deposit:Non Refund + Hotel:City Hotel | Outcome:Canceled | 0.1076 | 0.9981 | 2.6946 |
| Deposit:Non Refund + Lead:Long(>90d) + SpecialReq:None | Outcome:Canceled | 0.0964 | 0.9957 | 2.688 |
| Deposit:Non Refund + Lead:Long(>90d) | Outcome:Canceled | 0.0964 | 0.9954 | 2.6873 |
| Deposit:Non Refund + Lead:Long(>90d) + Segment:Groups | Outcome:Canceled | 0.0621 | 0.9944 | 2.6844 |
| Customer:Transient-Party + Deposit:No Deposit + SpecialReq:HasReq | Outcome:Check-Out | 0.0516 | 0.9404 | 1.4937 |
| Customer:Transient-Party + SpecialReq:HasReq | Outcome:Check-Out | 0.0516 | 0.9404 | 1.4936 |
| Deposit:No Deposit + Hotel:Resort Hotel + Lead:Short(<=14d) | Outcome:Check-Out | 0.0868 | 0.9161 | 1.4551 |
| Customer:Transient + Hotel:Resort Hotel + Lead:Short(<=14d) | Outcome:Check-Out | 0.0738 | 0.9132 | 1.4504 |
| Hotel:Resort Hotel + Lead:Short(<=14d) | Outcome:Check-Out | 0.0871 | 0.9126 | 1.4496 |
| Deposit:No Deposit + Lead:Short(<=14d) + SpecialReq:HasReq | Outcome:Check-Out | 0.087 | 0.9087 | 1.4433 |
| Lead:Short(<=14d) + SpecialReq:HasReq | Outcome:Check-Out | 0.087 | 0.9079 | 1.4421 |
| Customer:Transient + Lead:Short(<=14d) + SpecialReq:HasReq | Outcome:Check-Out | 0.075 | 0.9058 | 1.4387 |

* Biểu đồ: `mining/outputs/04_association_rules_cancel.png`
* Bảng SQL kết quả: `[mining].[association_rules]`

---

## Cách chạy lại toàn bộ pipeline
```bash
# Mặc định: chuẩn Booking-Time (không rò rỉ thời điểm hậu-đặt phòng)
python mining/run_data_mining.py

# Tùy chọn: chế độ giám sát tiền nhận phòng (gồm booking_changes, required_car_parking_spaces, is_room_changed)
python mining/run_data_mining.py --feature-set operational
```
