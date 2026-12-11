import json
import os
import time
from typing import Any

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types
from sqlalchemy import create_engine, text


load_dotenv()


def _bi_schema() -> str:
    schema = os.getenv("BI_SCHEMA", "dw").strip()
    if schema not in {"bi", "dw"}:
        raise ValueError("BI_SCHEMA must be either 'bi' or 'dw'.")
    return schema


def _engine():
    url = os.getenv("HOTELBOOKING_SQLALCHEMY_URL")
    if not url:
        raise RuntimeError("Set HOTELBOOKING_SQLALCHEMY_URL in .env.")
    return create_engine(url, pool_pre_ping=True)


def _read_frame(engine, query: str, params: dict[str, Any] | None = None) -> pd.DataFrame:
    return pd.read_sql_query(text(query), engine, params=params or {})


def _filter_options(engine, schema: str) -> tuple[list[int], list[str]]:
    years = _read_frame(
        engine,
        f"SELECT DISTINCT arrival_date.[year] "
        f"FROM [{schema}].[Fact_Hotel_Booking] AS booking "
        f"INNER JOIN [{schema}].[Dim_Date] AS arrival_date "
        "ON arrival_date.date_key=booking.arrival_date_key "
        "ORDER BY arrival_date.[year]",
    )["year"].astype(int).tolist()
    hotels = _read_frame(
        engine,
        f"SELECT DISTINCT hotel_name FROM [{schema}].[Dim_Hotel] ORDER BY hotel_name",
    )["hotel_name"].astype(str).tolist()
    return years, hotels


def _load_kpis(engine, schema: str, year: int | None, hotel: str | None) -> pd.DataFrame:
    query = f"""
        SELECT
            COUNT_BIG(*) AS total_bookings,
            SUM(CASE WHEN status.reservation_status='Check-Out' THEN 1 ELSE 0 END) AS completed_bookings,
            SUM(CASE WHEN status.is_canceled=1 THEN 1 ELSE 0 END) AS total_canceled_bookings,
            SUM(CASE WHEN status.reservation_status='Canceled' THEN 1 ELSE 0 END) AS canceled_bookings,
            SUM(CASE WHEN status.reservation_status='No-Show' THEN 1 ELSE 0 END) AS no_show_bookings,
            SUM(CASE WHEN status.reservation_status='Check-Out' THEN booking.actual_revenue ELSE 0 END) AS actual_revenue,
            SUM(CASE WHEN status.is_canceled=1 THEN booking.lost_revenue ELSE 0 END) AS total_lost_revenue,
            SUM(CASE WHEN status.is_canceled=1 AND booking.is_adr_outlier=0 THEN booking.lost_revenue ELSE 0 END) AS estimated_revenue_at_risk,
            SUM(CASE WHEN status.reservation_status='Check-Out' THEN booking.total_nights ELSE 0 END) AS room_nights_sold,
            SUM(CASE WHEN status.reservation_status='Check-Out' AND booking.is_adr_outlier=0 THEN booking.actual_revenue ELSE 0 END) AS valid_actual_revenue,
            SUM(CASE WHEN status.reservation_status='Check-Out' AND booking.is_adr_outlier=0 THEN booking.total_nights ELSE 0 END) AS valid_room_nights,
            SUM(CASE WHEN booking.is_room_changed=1 THEN 1 ELSE 0 END) AS room_changes
        FROM [{schema}].[Fact_Hotel_Booking] AS booking
        INNER JOIN [{schema}].[Dim_Reservation_Status] AS status
            ON status.reservation_status_key=booking.reservation_status_key
        INNER JOIN [{schema}].[Dim_Date] AS arrival_date
            ON arrival_date.date_key=booking.arrival_date_key
        INNER JOIN [{schema}].[Dim_Hotel] AS hotel
            ON hotel.hotel_key=booking.hotel_key
        WHERE (:year IS NULL OR arrival_date.[year]=:year)
          AND (:hotel IS NULL OR hotel.hotel_name=:hotel)
    """
    return _read_frame(engine, query, {"year": year, "hotel": hotel})


def _load_monthly(engine, schema: str, year: int | None, hotel: str | None) -> pd.DataFrame:
    query = f"""
        SELECT
            arrival_date.[year] AS arrival_year,
            arrival_date.month_number,
            arrival_date.month_name,
            COUNT_BIG(*) AS total_bookings,
            SUM(CASE WHEN status.reservation_status='Canceled' THEN 1 ELSE 0 END) AS canceled_bookings,
            SUM(CASE WHEN status.reservation_status='No-Show' THEN 1 ELSE 0 END) AS no_show_bookings,
            SUM(CASE WHEN status.reservation_status='Check-Out' THEN booking.actual_revenue ELSE 0 END) AS actual_revenue
        FROM [{schema}].[Fact_Hotel_Booking] AS booking
        INNER JOIN [{schema}].[Dim_Reservation_Status] AS status
            ON status.reservation_status_key=booking.reservation_status_key
        INNER JOIN [{schema}].[Dim_Date] AS arrival_date
            ON arrival_date.date_key=booking.arrival_date_key
        INNER JOIN [{schema}].[Dim_Hotel] AS hotel
            ON hotel.hotel_key=booking.hotel_key
        WHERE (:year IS NULL OR arrival_date.[year]=:year)
          AND (:hotel IS NULL OR hotel.hotel_name=:hotel)
        GROUP BY arrival_date.[year], arrival_date.month_number, arrival_date.month_name
        ORDER BY arrival_date.[year], arrival_date.month_number
    """
    return _read_frame(engine, query, {"year": year, "hotel": hotel})


def _load_breakdowns(
    engine, schema: str, year: int | None, hotel: str | None
) -> dict[str, list[dict[str, Any]]]:
    params = {"year": year, "hotel": hotel}

    by_hotel_df = _read_frame(
        engine,
        f"""
        SELECT
            hotel.hotel_name,
            COUNT_BIG(*) AS total_bookings,
            SUM(CASE WHEN status.reservation_status='Check-Out' THEN 1 ELSE 0 END) AS completed_bookings,
            SUM(CASE WHEN status.is_canceled=1 THEN 1 ELSE 0 END) AS canceled_bookings,
            CAST(100.0 * SUM(CASE WHEN status.is_canceled=1 THEN 1 ELSE 0 END) / COUNT_BIG(*) AS DECIMAL(6,2)) AS cancel_rate_pct,
            CAST(SUM(CASE WHEN status.reservation_status='Check-Out' THEN booking.actual_revenue ELSE 0 END) AS DECIMAL(16,2)) AS actual_revenue_eur,
            CAST(SUM(CASE WHEN status.is_canceled=1 THEN booking.lost_revenue ELSE 0 END) AS DECIMAL(16,2)) AS lost_revenue_eur,
            CAST(
                SUM(CASE WHEN status.reservation_status='Check-Out' AND booking.is_adr_outlier=0 THEN booking.actual_revenue ELSE 0 END)
                / NULLIF(SUM(CASE WHEN status.reservation_status='Check-Out' AND booking.is_adr_outlier=0 THEN booking.total_nights ELSE 0 END), 0)
            AS DECIMAL(10,2)) AS weighted_adr_eur,
            CAST(AVG(CAST(booking.lead_time AS FLOAT)) AS DECIMAL(8,1)) AS avg_lead_time_days
        FROM [{schema}].[Fact_Hotel_Booking] AS booking
        INNER JOIN [{schema}].[Dim_Reservation_Status] AS status ON status.reservation_status_key=booking.reservation_status_key
        INNER JOIN [{schema}].[Dim_Date] AS arrival_date ON arrival_date.date_key=booking.arrival_date_key
        INNER JOIN [{schema}].[Dim_Hotel] AS hotel ON hotel.hotel_key=booking.hotel_key
        WHERE (:year IS NULL OR arrival_date.[year]=:year)
          AND (:hotel IS NULL OR hotel.hotel_name=:hotel)
        GROUP BY hotel.hotel_name
        ORDER BY hotel.hotel_name
        """,
        params,
    )

    by_segment_df = _read_frame(
        engine,
        f"""
        SELECT
            ms.market_segment_name,
            COUNT_BIG(*) AS total_bookings,
            SUM(CASE WHEN status.is_canceled=1 THEN 1 ELSE 0 END) AS canceled_bookings,
            CAST(100.0 * SUM(CASE WHEN status.is_canceled=1 THEN 1 ELSE 0 END) / COUNT_BIG(*) AS DECIMAL(6,2)) AS cancel_rate_pct,
            CAST(SUM(CASE WHEN status.reservation_status='Check-Out' THEN booking.actual_revenue ELSE 0 END) AS DECIMAL(16,2)) AS actual_revenue_eur,
            CAST(SUM(CASE WHEN status.is_canceled=1 THEN booking.lost_revenue ELSE 0 END) AS DECIMAL(16,2)) AS lost_revenue_eur
        FROM [{schema}].[Fact_Hotel_Booking] AS booking
        INNER JOIN [{schema}].[Dim_Market_Segment] AS ms ON ms.market_segment_key=booking.market_segment_key
        INNER JOIN [{schema}].[Dim_Reservation_Status] AS status ON status.reservation_status_key=booking.reservation_status_key
        INNER JOIN [{schema}].[Dim_Date] AS arrival_date ON arrival_date.date_key=booking.arrival_date_key
        INNER JOIN [{schema}].[Dim_Hotel] AS hotel ON hotel.hotel_key=booking.hotel_key
        WHERE (:year IS NULL OR arrival_date.[year]=:year)
          AND (:hotel IS NULL OR hotel.hotel_name=:hotel)
        GROUP BY ms.market_segment_name
        ORDER BY SUM(booking.actual_revenue) DESC
        """,
        params,
    )

    by_deposit_df = _read_frame(
        engine,
        f"""
        SELECT
            bp.deposit_type,
            COUNT_BIG(*) AS total_bookings,
            SUM(CASE WHEN status.is_canceled=1 THEN 1 ELSE 0 END) AS canceled_bookings,
            CAST(100.0 * SUM(CASE WHEN status.is_canceled=1 THEN 1 ELSE 0 END) / COUNT_BIG(*) AS DECIMAL(6,2)) AS cancel_rate_pct,
            CAST(SUM(CASE WHEN status.is_canceled=1 THEN booking.lost_revenue ELSE 0 END) AS DECIMAL(16,2)) AS lost_revenue_eur
        FROM [{schema}].[Fact_Hotel_Booking] AS booking
        INNER JOIN [{schema}].[Dim_Booking_Profile] AS bp ON bp.booking_profile_key=booking.booking_profile_key
        INNER JOIN [{schema}].[Dim_Reservation_Status] AS status ON status.reservation_status_key=booking.reservation_status_key
        INNER JOIN [{schema}].[Dim_Date] AS arrival_date ON arrival_date.date_key=booking.arrival_date_key
        INNER JOIN [{schema}].[Dim_Hotel] AS hotel ON hotel.hotel_key=booking.hotel_key
        WHERE (:year IS NULL OR arrival_date.[year]=:year)
          AND (:hotel IS NULL OR hotel.hotel_name=:hotel)
        GROUP BY bp.deposit_type
        ORDER BY COUNT_BIG(*) DESC
        """,
        params,
    )

    top_countries_df = _read_frame(
        engine,
        f"""
        SELECT TOP 5
            c.country_name,
            COUNT_BIG(*) AS total_bookings,
            CAST(100.0 * SUM(CASE WHEN status.is_canceled=1 THEN 1 ELSE 0 END) / COUNT_BIG(*) AS DECIMAL(6,2)) AS cancel_rate_pct,
            CAST(SUM(CASE WHEN status.reservation_status='Check-Out' THEN booking.actual_revenue ELSE 0 END) AS DECIMAL(16,2)) AS actual_revenue_eur,
            CAST(SUM(CASE WHEN status.is_canceled=1 THEN booking.lost_revenue ELSE 0 END) AS DECIMAL(16,2)) AS lost_revenue_eur
        FROM [{schema}].[Fact_Hotel_Booking] AS booking
        INNER JOIN [{schema}].[Dim_Country] AS c ON c.country_key=booking.country_key
        INNER JOIN [{schema}].[Dim_Reservation_Status] AS status ON status.reservation_status_key=booking.reservation_status_key
        INNER JOIN [{schema}].[Dim_Date] AS arrival_date ON arrival_date.date_key=booking.arrival_date_key
        INNER JOIN [{schema}].[Dim_Hotel] AS hotel ON hotel.hotel_key=booking.hotel_key
        WHERE (:year IS NULL OR arrival_date.[year]=:year)
          AND (:hotel IS NULL OR hotel.hotel_name=:hotel)
        GROUP BY c.country_name
        ORDER BY SUM(booking.actual_revenue) DESC
        """,
        params,
    )

    mining_models: list[dict[str, Any]] = []
    mining_clusters: list[dict[str, Any]] = []
    try:
        mining_models = _read_frame(
            engine,
            "SELECT model_name, CAST(100.0 * accuracy AS DECIMAL(6,2)) AS accuracy_pct, "
            "CAST(roc_auc AS DECIMAL(6,4)) AS roc_auc FROM [mining].[model_evaluation_metrics] ORDER BY roc_auc DESC",
        ).to_dict(orient="records")
        mining_clusters = _read_frame(
            engine,
            "SELECT cluster_label, booking_count, CAST(cancel_rate_pct AS DECIMAL(6,2)) AS cancel_rate_pct, "
            "CAST(total_actual_revenue AS DECIMAL(16,2)) AS actual_revenue_eur "
            "FROM [mining].[customer_clusters_summary] ORDER BY cancel_rate_pct DESC",
        ).to_dict(orient="records")
    except Exception:
        pass

    return {
        "by_hotel": by_hotel_df.to_dict(orient="records"),
        "by_market_segment": by_segment_df.to_dict(orient="records"),
        "by_deposit_type": by_deposit_df.to_dict(orient="records"),
        "top_5_countries": top_countries_df.to_dict(orient="records"),
        "data_mining_models": mining_models,
        "data_mining_clusters": mining_clusters,
    }


def _generate_insight(question: str, context: dict[str, Any]) -> str:
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Set GEMINI_API_KEY in .env to enable AI insights.")

    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    prompt = (
        "Dữ liệu KPI và bảng tổng hợp theo chiều dưới đây được truy vấn trực tiếp từ data warehouse HotelBooking_DW. "
        "Hãy trả lời bằng tiếng Việt CÓ ĐẦY ĐỦ DẤU, trình bày mạch lạc dạng báo cáo quản trị, trích dẫn số liệu cụ thể "
        "(dùng định dạng € gọn đẹp như €16,73 triệu hoặc €101,93 và tỷ lệ %, KHÔNG viết tên cột kỹ thuật có dấu gạch dưới), "
        "phân biệt tương quan với nguyên nhân, và nói rõ nếu dữ liệu không đủ để kết luận.\n\n"
        f"KPI_CONTEXT_JSON:\n{json.dumps(context, ensure_ascii=False, default=str)}\n\n"
        f"Câu hỏi: {question}"
    )
    config_kwargs: dict[str, Any] = {
        "temperature": 0.2,
        "max_output_tokens": 1024,
        "system_instruction": (
            "You are a careful hotel BI analyst. Output natural Vietnamese with full diacritics, "
            "strictly grounded in the provided KPI_CONTEXT_JSON. Never invent numbers not present in the JSON."
        ),
    }
    if "2.5" in model and hasattr(types, "ThinkingConfig"):
        config_kwargs["thinking_config"] = types.ThinkingConfig(thinking_budget=0)

    last_err: Exception | None = None
    for attempt in range(1, 4):
        try:
            with genai.Client(api_key=api_key) as client:
                response = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config=types.GenerateContentConfig(**config_kwargs),
                )
            return response.text or "Mô hình không trả về nội dung."
        except Exception as err:
            last_err = err
            if attempt < 3 and any(c in str(err) for c in ("503", "429", "UNAVAILABLE")):
                time.sleep(2.5 * attempt)
                continue
            raise
    assert last_err is not None
    raise last_err


st.set_page_config(page_title="Hotel Booking BI + AI", page_icon="🏨", layout="wide")
st.title("Hotel Booking Demand — BI & AI Insights")
st.caption("Số liệu được truy vấn từ SQL Server; Gemini chỉ nhận KPI tổng hợp, không nhận dữ liệu booking thô.")

try:
    schema = _bi_schema()
    engine = _engine()
    years, hotels = _filter_options(engine, schema)
except Exception as error:
    st.error(f"Chưa kết nối được BI mart: {error}")
    st.info("Chạy SQL setup (sql/ddl/01..04), SSIS master package (00_Master_Orchestrator.dtsx) và cấu hình HOTELBOOKING_SQLALCHEMY_URL trong .env trước.")
    st.stop()

if not years or not hotels:
    st.warning("Data warehouse chưa có dimension để phân tích. Hãy nạp dữ liệu rồi mở lại ứng dụng.")
    st.stop()

filter_col1, filter_col2 = st.columns(2)
year_options: list[str | int] = ["All years", *years]
selected_year = filter_col1.selectbox("Năm nhận phòng", year_options, index=0)
year_filter = None if selected_year == "All years" else int(selected_year)
selected_hotel = filter_col2.selectbox("Khách sạn", ["All hotels", *hotels])
hotel_filter = None if selected_hotel == "All hotels" else selected_hotel

try:
    kpi_frame = _load_kpis(engine, schema, year_filter, hotel_filter)
    monthly = _load_monthly(engine, schema, year_filter, hotel_filter)
    breakdowns = _load_breakdowns(engine, schema, year_filter, hotel_filter)
except Exception as error:
    st.error(f"Không đọc được KPI từ schema [{schema}]: {error}")
    st.stop()
finally:
    engine.dispose()

if kpi_frame.empty or int(kpi_frame.loc[0, "total_bookings"] or 0) == 0:
    st.info("Không có booking phù hợp với bộ lọc hiện tại.")
    st.stop()

kpi = kpi_frame.iloc[0]
total = int(kpi["total_bookings"] or 0)
total_canceled = int(kpi["total_canceled_bookings"] or 0)
canceled = int(kpi["canceled_bookings"] or 0)
no_show = int(kpi["no_show_bookings"] or 0)
completed = int(kpi["completed_bookings"] or 0)
actual_revenue = float(kpi["actual_revenue"] or 0)
total_lost_revenue = float(kpi["total_lost_revenue"] or 0)
revenue_at_risk = float(kpi["estimated_revenue_at_risk"] or 0)
room_nights = int(kpi["room_nights_sold"] or 0)
valid_room_nights = int(kpi["valid_room_nights"] or 0)
valid_revenue = float(kpi["valid_actual_revenue"] or 0)
weighted_adr = valid_revenue / valid_room_nights if valid_room_nights else 0.0

# 5 executive KPI cards aligned 1-to-1 with Power BI Page 1 (Single Source of Truth)
cards = st.columns(5)
cards[0].metric("Total Bookings", f"{total:,}")
cards[1].metric("Canceled & No-Show", f"{total_canceled:,}", f"{total_canceled / total:.1%}")
cards[2].metric("Actual Revenue", f"€{actual_revenue:,.0f}")
cards[3].metric("Total Lost Revenue", f"€{total_lost_revenue:,.0f}")
cards[4].metric("Weighted ADR", f"€{weighted_adr:,.2f}")

left, right = st.columns([1, 1])
with left:
    st.subheader("Booking outcomes by arrival month")
    if not monthly.empty:
        # Prefix with sortable YYYY-MM or MM key so Streamlit renders months chronologically
        if year_filter is None:
            period_label = monthly.apply(
                lambda r: f"{int(r['arrival_year'])}-{int(r['month_number']):02d}",
                axis=1,
            )
        else:
            period_label = monthly.apply(
                lambda r: f"{int(r['month_number']):02d} - {r['month_name']}",
                axis=1,
            )
        trend = monthly.assign(period_label=period_label).set_index("period_label")[
            ["canceled_bookings", "no_show_bookings"]
        ]
        trend.columns = ["Canceled", "No-show"]
        st.bar_chart(trend)
    else:
        st.info("Không có dữ liệu theo tháng cho bộ lọc này.")
with right:
    st.subheader("Operational & breakdown KPIs")
    st.write(f"Completed bookings (`Check-Out`): **{completed:,}** ({completed / total:.1%})")
    st.write(
        f"Cancellation breakdown: **Canceled {canceled:,}** ({canceled / total:.1%}) "
        f"· **No-Show {no_show:,}** ({no_show / total:.1%})"
    )
    st.write(f"Room nights sold: **{room_nights:,}**")
    st.write(f"Revenue at risk* (excl. flagged ADR outliers): **€{revenue_at_risk:,.0f}**")
    st.write(f"Bookings with room changes: **{int(kpi['room_changes'] or 0):,}**")
    st.caption(
        "*Total Lost Revenue khớp 100% với Power BI (ADR × nights cho is_canceled = 1). "
        "Revenue at risk* loại các bản ghi gắn cờ is_adr_outlier = 1 để tham khảo bổ sung."
    )

st.subheader("Ask for a grounded explanation")
question = st.text_input(
    "Câu hỏi",
    value="So sánh tỷ lệ hủy giữa City Hotel và Resort Hotel và phân khúc nào gây thất thoát nhiều nhất?",
)
if st.button("Generate AI insight", type="primary"):
    context = {
        "filters": {"arrival_year": selected_year, "hotel": selected_hotel},
        "kpis": {
            "total_bookings": total,
            "completed_bookings": completed,
            "total_canceled_and_no_show_bookings": total_canceled,
            "total_cancellation_rate_pct": round(100.0 * total_canceled / total, 2),
            "canceled_bookings": canceled,
            "canceled_rate_pct": round(100.0 * canceled / total, 2),
            "no_show_bookings": no_show,
            "no_show_rate_pct": round(100.0 * no_show / total, 2),
            "actual_revenue_eur": round(actual_revenue, 2),
            "total_lost_revenue_eur": round(total_lost_revenue, 2),
            "estimated_revenue_at_risk_excl_outlier_eur": round(revenue_at_risk, 2),
            "room_nights_sold": room_nights,
            "weighted_adr_eur": round(weighted_adr, 2),
            "room_change_bookings": int(kpi["room_changes"] or 0),
        },
        "breakdowns": breakdowns,
        "monthly_trend": monthly.to_dict(orient="records"),
    }
    try:
        with st.spinner("Đang phân tích dữ liệu với Gemini AI..."):
            st.markdown(_generate_insight(question, context))
    except Exception as error:
        st.error(f"Không tạo được AI insight: {error}")
