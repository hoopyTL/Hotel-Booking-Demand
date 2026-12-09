# Danh mục 42 DAX Measures cho Power BI (`bi/dax_measures.md`)

Tất cả 42 công thức DAX dưới đây đã được nhúng sẵn trong bảng `_Measures` của dự án [HotelBooking_BI.pbip](dashboards/HotelBooking_BI.pbip) (`HotelBooking_BI.SemanticModel/definition/tables/_Measures.tmdl`), phân nhóm thành 7 Display Folders phục vụ trọn vẹn 6 câu hỏi nghiệp vụ (`Q1`–`Q6`) và khung Tóm tắt Điều hành AI trên Trang 1:

```dax
// =========================================================
// 01. SẢN LƯỢNG ĐẶT PHÒNG (6 measures)
// =========================================================
Total Bookings = COUNTROWS('Fact_Hotel_Booking')

Completed Bookings =
CALCULATE(
    [Total Bookings],
    'Dim_Reservation_Status'[is_canceled] = FALSE()
)

Canceled Bookings =
CALCULATE(
    [Total Bookings],
    'Dim_Reservation_Status'[is_canceled] = TRUE()
)

Cancellation Rate (%) = DIVIDE([Canceled Bookings], [Total Bookings], 0)

No-Show Bookings =
CALCULATE(
    [Total Bookings],
    'Dim_Reservation_Status'[reservation_status] = "No-Show"
)

No-Show Rate (%) = DIVIDE([No-Show Bookings], [Total Bookings], 0)

// =========================================================
// 02. DOANH THU & GIÁ PHÒNG (9 measures)
// =========================================================
Total Estimated Revenue = SUM('Fact_Hotel_Booking'[estimated_revenue])

Total Actual Revenue = SUM('Fact_Hotel_Booking'[actual_revenue])

Total Lost Revenue = SUM('Fact_Hotel_Booking'[lost_revenue])

Revenue Loss Ratio (%) = DIVIDE([Total Lost Revenue], [Total Estimated Revenue], 0)

Total Room Nights Sold =
CALCULATE(
    SUM('Fact_Hotel_Booking'[total_nights]),
    'Dim_Reservation_Status'[is_canceled] = FALSE()
)

Weighted ADR =
CALCULATE(
    DIVIDE([Total Actual Revenue], [Total Room Nights Sold], 0),
    'Fact_Hotel_Booking'[is_adr_outlier] = FALSE()
)

Avg Booking Value = DIVIDE([Total Actual Revenue], [Completed Bookings], 0)

Top 10 Country Actual Revenue =
VAR _Rank = RANKX(ALLSELECTED('Dim_Country'[country_name]), [Total Actual Revenue], , DESC, Dense)
RETURN IF(_Rank <= 10, [Total Actual Revenue], BLANK())

Top 10 Country Lost Revenue =
VAR _Rank = RANKX(ALLSELECTED('Dim_Country'[country_name]), [Total Actual Revenue], , DESC, Dense)
RETURN IF(_Rank <= 10, [Total Lost Revenue], BLANK())

// =========================================================
// 03. VẬN HÀNH & KHÁCH HÀNG (7 measures)
// =========================================================
Avg Lead Time (Days) = AVERAGE('Fact_Hotel_Booking'[lead_time])

Avg Length of Stay (ALOS) =
CALCULATE(
    AVERAGE('Fact_Hotel_Booking'[total_nights]),
    'Dim_Reservation_Status'[is_canceled] = FALSE()
)

Total Guests Checked-In =
CALCULATE(
    SUM('Fact_Hotel_Booking'[total_guests]),
    'Dim_Reservation_Status'[is_canceled] = FALSE()
)

Room Change Count =
CALCULATE(
    [Total Bookings],
    'Fact_Hotel_Booking'[is_room_changed] = TRUE()
)

Room Change Rate (%) = DIVIDE([Room Change Count], [Total Bookings], 0)

Repeat Guest Bookings =
CALCULATE(
    [Total Bookings],
    'Dim_Booking_Profile'[is_repeated_guest] = TRUE()
)

Repeat Guest Rate (%) = DIVIDE([Repeat Guest Bookings], [Total Bookings], 0)

// =========================================================
// 04. CÔNG SUẤT LƯU TRÚ THEO NGÀY (6 measures)
// =========================================================
Daily Room Nights Occupied = SUM('Fact_Daily_Stay_Snapshot'[night_count])

Daily Allocated Revenue = SUM('Fact_Daily_Stay_Snapshot'[daily_revenue])

Weekend Allocated Revenue =
CALCULATE(
    [Daily Allocated Revenue],
    'Fact_Daily_Stay_Snapshot'[is_weekend_night] = TRUE()
)

Weekday Allocated Revenue =
CALCULATE(
    [Daily Allocated Revenue],
    'Fact_Daily_Stay_Snapshot'[is_weekend_night] = FALSE()
)

Weekend Room Nights =
CALCULATE(
    [Daily Room Nights Occupied],
    'Fact_Daily_Stay_Snapshot'[is_weekend_night] = TRUE()
)

Weekday Room Nights =
CALCULATE(
    [Daily Room Nights Occupied],
    'Fact_Daily_Stay_Snapshot'[is_weekend_night] = FALSE()
)

// =========================================================
// 05. CHẨN ĐOÁN & ROLE-PLAYING (3 measures)
// =========================================================
Avg Lead Time (Canceled) =
CALCULATE(
    AVERAGE('Fact_Hotel_Booking'[lead_time]),
    'Dim_Reservation_Status'[is_canceled] = TRUE()
)

Avg Lead Time (Check-Out) =
CALCULATE(
    AVERAGE('Fact_Hotel_Booking'[lead_time]),
    'Dim_Reservation_Status'[is_canceled] = FALSE()
)

Bookings by Booking Date =
CALCULATE(
    [Total Bookings],
    USERELATIONSHIP('Fact_Hotel_Booking'[booking_date_key], 'Dim_Date'[date_key])
)

// =========================================================
// 06. KHAI PHÁ DỮ LIỆU & NGUY CƠ HỦY (9 measures — Q6)
// =========================================================
Mining Cluster Count = COUNTROWS('Mining_Customer_Clusters')

Mining Best Accuracy = MAX('Mining_Model_Metrics'[accuracy])

Mining Best ROC-AUC = MAX('Mining_Model_Metrics'[roc_auc])

Mining High Risk Bookings =
CALCULATE(
    COUNTROWS('Mining_Cancellation_Predictions'),
    'Mining_Cancellation_Predictions'[risk_tier] = "High Risk"
)

Mining Predicted Bookings = COUNTROWS('Mining_Cancellation_Predictions')

Cluster Bookings = SUM('Mining_Customer_Clusters'[booking_count])

Cluster Cancel Rate =
DIVIDE(
    SUMX(
        'Mining_Customer_Clusters',
        'Mining_Customer_Clusters'[booking_count] * 'Mining_Customer_Clusters'[cancel_rate_pct] / 100
    ),
    SUM('Mining_Customer_Clusters'[booking_count]),
    0
)

Cluster Actual Revenue = SUM('Mining_Customer_Clusters'[total_actual_revenue])

Feature Importance Score = SUM('Mining_Feature_Importance'[importance])

// =========================================================
// 07. TÓM TẮT AI ĐIỀU HÀNH (2 measures — Gemini LOOKUPVALUE + DAX Fallback)
// =========================================================
AI Summary Source =
VAR _HasExtraFilter =
    ISFILTERED('Dim_Date'[Mùa (VN)])
        || ISFILTERED('Dim_Date'[season])
        || ISFILTERED('Dim_Date'[Quarter Label])
        || ISFILTERED('Dim_Date'[quarter])
        || ISFILTERED('Dim_Date'[Year-Month])
        || ISFILTERED('Dim_Date'[month_name])
        || ISFILTERED('Dim_Date'[month_number])
        || ISFILTERED('Dim_Date'[week_of_year])
        || ISFILTERED('Dim_Date'[day_of_month])
        || ISFILTERED('Dim_Date'[day_of_week])
        || ISFILTERED('Dim_Date'[day_name])
        || ISFILTERED('Dim_Date'[is_weekend])
        || ISFILTERED('Dim_Date'[full_date])
        || ISFILTERED('Dim_Reservation_Status')
        || ISFILTERED('Dim_Country')
        || ISFILTERED('Dim_Market_Segment')
        || ISFILTERED('Dim_Distribution_Channel')
        || ISFILTERED('Dim_Room_Type')
        || ISFILTERED('Dim_Booking_Profile')
        || ISFILTERED('Dim_Agent_Company')
VAR _YearCount = COUNTROWS(VALUES('Dim_Date'[year]))
VAR _HotelCount = COUNTROWS(VALUES('Dim_Hotel'[hotel_name]))
VAR _CanUseGemini =
    NOT _HasExtraFilter
        && NOT (ISFILTERED('Dim_Date'[year]) && _YearCount > 1)
        && NOT (ISFILTERED('Dim_Hotel'[hotel_name]) && _HotelCount > 1)
VAR _YearKey = IF(ISFILTERED('Dim_Date'[year]) && _YearCount = 1, FORMAT(SELECTEDVALUE('Dim_Date'[year]), "0"), "ALL")
VAR _HotelKey = IF(ISFILTERED('Dim_Hotel'[hotel_name]) && _HotelCount = 1, SELECTEDVALUE('Dim_Hotel'[hotel_name]), "ALL")
VAR _SummaryKey = _YearKey & "|" & _HotelKey
VAR _Mode = IF(_CanUseGemini, LOOKUPVALUE('AI_Executive_Summary'[source_mode], 'AI_Executive_Summary'[summary_key], _SummaryKey), BLANK())
VAR _Model = IF(_CanUseGemini, LOOKUPVALUE('AI_Executive_Summary'[model_name], 'AI_Executive_Summary'[summary_key], _SummaryKey), BLANK())
RETURN
    IF(
        _Mode = "GEMINI",
        "Gemini AI (" & _Model & ")",
        IF(NOT ISBLANK(_Mode), "Tóm tắt chuẩn hóa (" & _Model & ")", "Tóm tắt động DAX (lọc đa chiều)")
    )

AI Executive Summary =
VAR _HasExtraFilter =
    ISFILTERED('Dim_Date'[Mùa (VN)])
        || ISFILTERED('Dim_Date'[season])
        || ISFILTERED('Dim_Date'[Quarter Label])
        || ISFILTERED('Dim_Date'[quarter])
        || ISFILTERED('Dim_Date'[Year-Month])
        || ISFILTERED('Dim_Date'[month_name])
        || ISFILTERED('Dim_Date'[month_number])
        || ISFILTERED('Dim_Date'[week_of_year])
        || ISFILTERED('Dim_Date'[day_of_month])
        || ISFILTERED('Dim_Date'[day_of_week])
        || ISFILTERED('Dim_Date'[day_name])
        || ISFILTERED('Dim_Date'[is_weekend])
        || ISFILTERED('Dim_Date'[full_date])
        || ISFILTERED('Dim_Reservation_Status')
        || ISFILTERED('Dim_Country')
        || ISFILTERED('Dim_Market_Segment')
        || ISFILTERED('Dim_Distribution_Channel')
        || ISFILTERED('Dim_Room_Type')
        || ISFILTERED('Dim_Booking_Profile')
        || ISFILTERED('Dim_Agent_Company')
VAR _YearCount = COUNTROWS(VALUES('Dim_Date'[year]))
VAR _HotelCount = COUNTROWS(VALUES('Dim_Hotel'[hotel_name]))
VAR _CanUseGemini =
    NOT _HasExtraFilter
        && NOT (ISFILTERED('Dim_Date'[year]) && _YearCount > 1)
        && NOT (ISFILTERED('Dim_Hotel'[hotel_name]) && _HotelCount > 1)
VAR _YearKey = IF(ISFILTERED('Dim_Date'[year]) && _YearCount = 1, FORMAT(SELECTEDVALUE('Dim_Date'[year]), "0"), "ALL")
VAR _HotelKey = IF(ISFILTERED('Dim_Hotel'[hotel_name]) && _HotelCount = 1, SELECTEDVALUE('Dim_Hotel'[hotel_name]), "ALL")
VAR _SummaryKey = _YearKey & "|" & _HotelKey
VAR _GeminiText =
    IF(
        _CanUseGemini,
        LOOKUPVALUE(
            'AI_Executive_Summary'[ai_summary],
            'AI_Executive_Summary'[summary_key],
            _SummaryKey
        ),
        BLANK()
    )
VAR _Total = [Total Bookings]
VAR _Completed = [Completed Bookings]
VAR _Canceled = [Canceled Bookings]
VAR _CancelRate = [Cancellation Rate (%)]
VAR _ActualRev = [Total Actual Revenue]
VAR _LostRev = [Total Lost Revenue]
VAR _WAdr = [Weighted ADR]
VAR _ScopeHotel = IF(_HotelCount = 1, SELECTEDVALUE('Dim_Hotel'[hotel_name]), "toàn chuỗi khách sạn")
VAR _ScopeYear = IF(_YearCount = 1, "năm " & FORMAT(SELECTEDVALUE('Dim_Date'[year]), "0"), "giai đoạn đang lọc")
VAR _ExtraLabel = IF(_HasExtraFilter, ", lọc chi tiết", "")
VAR _DaxFallback =
    IF(
        ISBLANK(_Total) || _Total = 0,
        "Không có dữ liệu đặt phòng phù hợp với tổ hợp bộ lọc hiện tại.",
        "Phạm vi đang lọc (" & _ScopeHotel & ", " & _ScopeYear & _ExtraLabel & "): ghi nhận "
            & FORMAT(_Total, "#,0") & " đơn đặt phòng ("
            & FORMAT(_Completed, "#,0") & " hoàn tất, "
            & FORMAT(_Canceled, "#,0") & " hủy & No-Show — tỷ lệ hủy "
            & FORMAT(_CancelRate, "0.0%") & "). Doanh thu thực tế đạt "
            & FORMAT(_ActualRev, "€#,0") & " (Weighted ADR "
            & FORMAT(_WAdr, "€#,0.00") & "), giá trị thất thoát "
            & FORMAT(_LostRev, "€#,0") & "."
    )
RETURN
    IF(
        NOT ISBLANK(_GeminiText),
        "[" & [AI Summary Source] & "] " & _GeminiText,
        "[Tóm tắt động DAX] " & _DaxFallback
    )
```
