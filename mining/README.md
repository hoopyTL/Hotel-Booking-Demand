# Báo cáo Kết quả Data Mining — Hotel Booking Demand (`mining/`)

Dữ liệu đầu vào được trích xuất trực tiếp từ kho dữ liệu **SQL Server `HotelBooking_DW` (`dw.Fact_Hotel_Booking` JOIN `dw.Dim_*`, `119,389` giao dịch)** và kết quả khai phá được lưu ngược về schema **`[mining]`** trên SQL Server.

---

## 1. Classification — Dự đoán Hủy phòng (`is_canceled`)

* **Tập dữ liệu:** 80% Train (`95,511` dòng) / 20% Test (`23,878` dòng), chia tầng (Stratified) theo `is_canceled`, loại bỏ các cột rò rỉ đích (`reservation_status`, `actual_revenue`, `lost_revenue`).
* **Ghi chú kiểm toán rò rỉ thời điểm:** Bảng kết quả bên dưới ghi nhận từ đợt chạy `operational` trước khi tách 3 biến hậu-đặt phòng (`booking_changes`, `required_car_parking_spaces`, `is_room_changed`). Mã nguồn `mining/run_data_mining.py` đã bổ sung `ORDER BY f.booking_source_id, f.booking_sk` và mặc định chế độ **`--feature-set booking-time`** (loại 3 biến hậu-đặt phòng) kèm bảng kiểm định độ nhạy *Booking-Time vs Operational* — hãy chạy lại `python mining/run_data_mining.py` trên máy Windows có SQL Server để làm mới đồng bộ `[mining].*`, `mining/outputs/*.png` và tệp báo cáo này.
* **Mô hình tốt nhất:** **`Random Forest (150 trees)`**

| model_name | accuracy | precision | recall | f1_score | roc_auc | train_rows | test_rows |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Logistic Regression | 0.816 | 0.8171 | 0.6484 | 0.723 | 0.8953 | 95511 | 23878 |
| Decision Tree (max_depth=10) | 0.8402 | 0.8083 | 0.7454 | 0.7756 | 0.919 | 95511 | 23878 |
| Random Forest (150 trees) | 0.861 | 0.8663 | 0.7387 | 0.7975 | 0.9374 | 95511 | 23878 |

### Top 10 yếu tố quyết định khả năng hủy phòng (Feature Importance)

| rank_no | feature_name | importance |
| --- | --- | --- |
| 1 | deposit_type_No Deposit | 0.1423298011121026 |
| 2 | deposit_type_Non Refund | 0.1354468333331695 |
| 3 | is_portugal | 0.11128749053363517 |
| 4 | lead_time | 0.09583473171870516 |
| 5 | total_of_special_requests | 0.06763335298586091 |
| 6 | is_room_changed | 0.056345045315784374 |
| 7 | previous_cancellations | 0.051031558982191264 |
| 8 | market_segment_name_Online TA | 0.04588691892933178 |
| 9 | required_car_parking_spaces | 0.03324387530185991 |
| 10 | adr | 0.031055127403388116 |

* Biểu đồ: `mining/outputs/01_classification_roc_and_cm.png`, `mining/outputs/02_feature_importance.png`
* Bảng SQL kết quả: `[mining].[model_evaluation_metrics]`, `[mining].[feature_importance]`, `[mining].[booking_cancellation_predictions]` (`23,878` bản ghi test kèm xác suất hủy & nhãn `Low / Medium / High Risk`).

---

## 2. Clustering — Phân cụm Khách hàng (`K-Means`, K = 4)

* **Chỉ số Silhouette theo số cụm K:** `{3: 0.2277, 4: 0.2015, 5: 0.2151, 6: 0.2165}`

| cluster_id | cluster_label | booking_count | avg_lead_time | avg_total_nights | avg_adr | cancel_rate_pct | total_actual_revenue | total_lost_revenue |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | Early-Bird & Group Planners | 29399 | 245.99 | 4.66 | 86.87 | 55.21 | 5939844.15 | 5815050.25 |
| 1 | Short-Stay & Last-Minute | 59313 | 46.73 | 2.59 | 83.57 | 31.53 | 8223692.32 | 4680546.21 |
| 2 | High-Risk Repeat Cancellers | 180 | 193.96 | 3.47 | 62.05 | 85.56 | 4385.65 | 27023.6 |
| 3 | Premium & Leisure Long-Stay | 30496 | 78.03 | 3.87 | 151.84 | 29.95 | 11828402.09 | 6199217.06 |

* Biểu đồ: `mining/outputs/03_customer_clusters.png`
* Bảng SQL kết quả: `[mining].[customer_clusters_summary]`

---

## 3. Association Rules — Khai phá Luật kết hợp (`FP-Growth`)

Tìm các tổ hợp thuộc tính có mối liên hệ mạnh (`Lift > 1.15`, `Min Support >= 5%`) dẫn đến kết cục `Outcome:Canceled` hoặc `Outcome:Check-Out`:

| antecedent_str | consequent_str | support | confidence | lift |
| --- | --- | --- | --- | --- |
| Customer:Transient + Deposit:Non Refund | Outcome:Canceled | 0.1081 | 1.0 | 2.6996 |
| Customer:Transient + Deposit:Non Refund + SpecialReq:None | Outcome:Canceled | 0.108 | 1.0 | 2.6996 |
| Customer:Transient + Deposit:Non Refund + Room:Same | Outcome:Canceled | 0.1075 | 1.0 | 2.6996 |
| Customer:Transient + Deposit:Non Refund + Segment:Groups | Outcome:Canceled | 0.0667 | 1.0 | 2.6996 |
| Customer:Transient + Deposit:Non Refund + Lead:Long(>90d) | Outcome:Canceled | 0.0841 | 1.0 | 2.6996 |
| Customer:Transient + Deposit:Non Refund + Hotel:City Hotel | Outcome:Canceled | 0.0946 | 1.0 | 2.6996 |
| Deposit:Non Refund + Hotel:City Hotel + Segment:Groups | Outcome:Canceled | 0.0641 | 0.9995 | 2.6982 |
| Deposit:Non Refund + Hotel:City Hotel + Lead:Long(>90d) | Outcome:Canceled | 0.0848 | 0.999 | 2.697 |
| Deposit:Non Refund + Hotel:City Hotel + SpecialReq:None | Outcome:Canceled | 0.1074 | 0.9984 | 2.6952 |
| Deposit:Non Refund + Hotel:City Hotel + Room:Same | Outcome:Canceled | 0.1073 | 0.9984 | 2.6952 |
| Deposit:Non Refund + Hotel:City Hotel | Outcome:Canceled | 0.1076 | 0.9981 | 2.6946 |
| Deposit:Non Refund + Lead:Long(>90d) + Room:Same | Outcome:Canceled | 0.0961 | 0.9957 | 2.6882 |
| Deposit:No Deposit + Room:Changed + SpecialReq:HasReq | Outcome:Check-Out | 0.0522 | 0.9605 | 1.5256 |
| Room:Changed + SpecialReq:HasReq | Outcome:Check-Out | 0.0522 | 0.9604 | 1.5254 |
| Deposit:No Deposit + Room:Changed + Segment:Travel Agency / Operator | Outcome:Check-Out | 0.073 | 0.9558 | 1.5181 |
| Deposit:No Deposit + Hotel:Resort Hotel + Room:Changed | Outcome:Check-Out | 0.0611 | 0.9557 | 1.5181 |
| Room:Changed + Segment:Travel Agency / Operator | Outcome:Check-Out | 0.073 | 0.9539 | 1.5151 |
| Customer:Transient + Room:Changed + Segment:Travel Agency / Operator | Outcome:Check-Out | 0.0547 | 0.9532 | 1.514 |
| Customer:Transient + Deposit:No Deposit + Room:Changed | Outcome:Check-Out | 0.0814 | 0.9526 | 1.513 |
| Deposit:No Deposit + Room:Changed | Outcome:Check-Out | 0.1178 | 0.9511 | 1.5106 |

* Biểu đồ: `mining/outputs/04_association_rules_cancel.png`
* Bảng SQL kết quả: `[mining].[association_rules]`

---

## Cách chạy lại toàn bộ pipeline
```bash
# Mặc định: chuẩn Booking-Time (không rò rỉ thời điểm hậu-đặt phòng) + bảng đối chiếu độ nhạy
python mining/run_data_mining.py

# Tùy chọn: chế độ giám sát tiền nhận phòng (giữ booking_changes, required_car_parking_spaces, is_room_changed)
python mining/run_data_mining.py --feature-set operational
```
