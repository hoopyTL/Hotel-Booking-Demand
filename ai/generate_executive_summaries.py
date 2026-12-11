"""
Generate grounded Vietnamese executive summaries for all 4 Power BI dashboard pages
using Google Gemini API and persist them into [dw].[AI_Executive_Summary] so
Power BI can display real, page-specific Gemini summaries directly on every page
via DAX LOOKUPVALUE (without creating Many-to-Many relationships).

Summary key namespaces stored in [dw].[AI_Executive_Summary]:
  - Page 1 (OverviewPage, 12 slices):          <year>|<hotel>          e.g. ALL|ALL, 2016|City Hotel
  - Page 2 (MarketAndChannelPage, 12 slices):  P2|<year>|<hotel>       e.g. P2|ALL|ALL, P2|2016|City Hotel
  - Page 3 (DiagnosticAndStayPage, 3 slices):  P3|ALL|<hotel>          e.g. P3|ALL|ALL, P3|ALL|City Hotel
  - Page 4 (BehaviorAndRiskPage, 1 slice):     P4|ALL|ALL

Usage:
    # Default: call Gemini API (reads GEMINI_API_KEY & HOTELBOOKING_SQLALCHEMY_URL from .env)
    python ai/generate_executive_summaries.py

    # Offline / dry-fallback mode (deterministic Vietnamese summaries without calling API)
    python ai/generate_executive_summaries.py --offline
"""

from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path
from typing import Any

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

REPO_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(REPO_ROOT / ".env")


def _bi_schema() -> str:
    schema = os.getenv("BI_SCHEMA", "dw").strip()
    if schema not in {"bi", "dw"}:
        raise ValueError("BI_SCHEMA must be either 'bi' or 'dw'.")
    return schema


def _engine():
    url = os.getenv("HOTELBOOKING_SQLALCHEMY_URL", "").strip()
    if not url:
        raise RuntimeError("Set HOTELBOOKING_SQLALCHEMY_URL in .env before running.")
    return create_engine(url, pool_pre_ping=True)


def _ensure_table(engine, schema: str) -> None:
    ddl = f"""
    IF OBJECT_ID(N'{schema}.AI_Executive_Summary', N'U') IS NULL
    BEGIN
        CREATE TABLE [{schema}].[AI_Executive_Summary] (
            [summary_key]       VARCHAR(64)    NOT NULL PRIMARY KEY,
            [arrival_year]      VARCHAR(10)    NOT NULL,
            [hotel_name]        VARCHAR(100)   NOT NULL,
            [total_bookings]    INT            NOT NULL,
            [canceled_bookings] INT            NOT NULL,
            [cancel_rate_pct]   DECIMAL(6,2)   NOT NULL,
            [actual_revenue]    DECIMAL(16,2)  NOT NULL,
            [lost_revenue]      DECIMAL(16,2)  NOT NULL,
            [weighted_adr]      DECIMAL(10,2)  NOT NULL,
            [ai_summary]        NVARCHAR(MAX)  NOT NULL,
            [source_mode]       VARCHAR(30)    NOT NULL,
            [model_name]        VARCHAR(100)   NOT NULL,
            [generated_at]      DATETIME2(3)   NOT NULL DEFAULT SYSDATETIME()
        );
    END
    """
    with engine.begin() as conn:
        conn.execute(text(ddl))


def _load_base_kpis(
    engine,
    schema: str,
    year: int | None,
    hotel: str | None,
) -> dict[str, Any] | None:
    kpi_sql = f"""
        SELECT
            COUNT_BIG(*) AS total_bookings,
            SUM(CASE WHEN s.reservation_status = 'Check-Out' THEN 1 ELSE 0 END) AS completed_bookings,
            SUM(CASE WHEN s.is_canceled = 1 THEN 1 ELSE 0 END) AS total_canceled_bookings,
            SUM(CASE WHEN s.reservation_status = 'Canceled' THEN 1 ELSE 0 END) AS canceled_only,
            SUM(CASE WHEN s.reservation_status = 'No-Show' THEN 1 ELSE 0 END) AS no_show_bookings,
            SUM(CASE WHEN s.reservation_status = 'Check-Out' THEN f.actual_revenue ELSE 0 END) AS actual_revenue,
            SUM(CASE WHEN s.is_canceled = 1 THEN f.lost_revenue ELSE 0 END) AS total_lost_revenue,
            SUM(CASE WHEN s.reservation_status = 'Check-Out' AND f.is_adr_outlier = 0 THEN f.actual_revenue ELSE 0 END) AS valid_actual_revenue,
            SUM(CASE WHEN s.reservation_status = 'Check-Out' AND f.is_adr_outlier = 0 THEN f.total_nights ELSE 0 END) AS valid_room_nights
        FROM [{schema}].[Fact_Hotel_Booking] f
        INNER JOIN [{schema}].[Dim_Reservation_Status] s ON s.reservation_status_key = f.reservation_status_key
        INNER JOIN [{schema}].[Dim_Date] d ON d.date_key = f.arrival_date_key
        INNER JOIN [{schema}].[Dim_Hotel] h ON h.hotel_key = f.hotel_key
        WHERE (:year IS NULL OR d.[year] = :year)
          AND (:hotel IS NULL OR h.hotel_name = :hotel)
    """
    kpi_df = pd.read_sql_query(text(kpi_sql), engine, params={"year": year, "hotel": hotel})
    if kpi_df.empty or int(kpi_df.loc[0, "total_bookings"] or 0) == 0:
        return None

    row = kpi_df.iloc[0]
    total = int(row["total_bookings"] or 0)
    canceled_all = int(row["total_canceled_bookings"] or 0)
    valid_rev = float(row["valid_actual_revenue"] or 0.0)
    valid_nights = int(row["valid_room_nights"] or 0)
    return {
        "arrival_year": "ALL" if year is None else str(year),
        "hotel_name": "ALL" if hotel is None else hotel,
        "total_bookings": total,
        "completed_bookings": int(row["completed_bookings"] or 0),
        "canceled_bookings": canceled_all,
        "canceled_only": int(row["canceled_only"] or 0),
        "no_show_bookings": int(row["no_show_bookings"] or 0),
        "cancel_rate_pct": round(100.0 * canceled_all / total, 2) if total else 0.0,
        "actual_revenue": round(float(row["actual_revenue"] or 0.0), 2),
        "lost_revenue": round(float(row["total_lost_revenue"] or 0.0), 2),
        "weighted_adr": round(valid_rev / valid_nights, 2) if valid_nights else 0.0,
    }


def _load_page1_context(
    engine,
    schema: str,
    year: int | None,
    hotel: str | None,
) -> dict[str, Any] | None:
    base = _load_base_kpis(engine, schema, year, hotel)
    if base is None:
        return None
    params = {"year": year, "hotel": hotel}

    peak_month_sql = f"""
        SELECT TOP 1
            CONCAT(d.[year], '-', RIGHT('0' + CAST(d.month_number AS VARCHAR(2)), 2)) AS year_month,
            SUM(f.actual_revenue) AS actual_revenue,
            COUNT_BIG(*) AS bookings
        FROM [{schema}].[Fact_Hotel_Booking] f
        INNER JOIN [{schema}].[Dim_Date] d ON d.date_key = f.arrival_date_key
        INNER JOIN [{schema}].[Dim_Hotel] h ON h.hotel_key = f.hotel_key
        WHERE (:year IS NULL OR d.[year] = :year)
          AND (:hotel IS NULL OR h.hotel_name = :hotel)
        GROUP BY d.[year], d.month_number
        ORDER BY SUM(f.actual_revenue) DESC
    """
    peak_df = pd.read_sql_query(text(peak_month_sql), engine, params=params)
    peak_month = (
        {
            "year_month": str(peak_df.loc[0, "year_month"]),
            "actual_revenue_eur": round(float(peak_df.loc[0, "actual_revenue"] or 0.0), 2),
            "bookings": int(peak_df.loc[0, "bookings"] or 0),
        }
        if not peak_df.empty
        else None
    )

    top_seg_sql = f"""
        SELECT TOP 1
            ms.market_segment_name,
            COUNT_BIG(*) AS bookings,
            SUM(f.actual_revenue) AS actual_revenue,
            CAST(100.0 * SUM(CASE WHEN s.is_canceled = 1 THEN 1 ELSE 0 END) / COUNT_BIG(*) AS DECIMAL(6,2)) AS cancel_rate_pct
        FROM [{schema}].[Fact_Hotel_Booking] f
        INNER JOIN [{schema}].[Dim_Market_Segment] ms ON ms.market_segment_key = f.market_segment_key
        INNER JOIN [{schema}].[Dim_Reservation_Status] s ON s.reservation_status_key = f.reservation_status_key
        INNER JOIN [{schema}].[Dim_Date] d ON d.date_key = f.arrival_date_key
        INNER JOIN [{schema}].[Dim_Hotel] h ON h.hotel_key = f.hotel_key
        WHERE (:year IS NULL OR d.[year] = :year)
          AND (:hotel IS NULL OR h.hotel_name = :hotel)
        GROUP BY ms.market_segment_name
        ORDER BY SUM(f.actual_revenue) DESC
    """
    seg_df = pd.read_sql_query(text(top_seg_sql), engine, params=params)
    top_segment = (
        {
            "market_segment": str(seg_df.loc[0, "market_segment_name"]),
            "bookings": int(seg_df.loc[0, "bookings"] or 0),
            "actual_revenue_eur": round(float(seg_df.loc[0, "actual_revenue"] or 0.0), 2),
            "cancel_rate_pct": float(seg_df.loc[0, "cancel_rate_pct"] or 0.0),
        }
        if not seg_df.empty
        else None
    )

    branch_comparison = None
    if hotel is None:
        br_sql = f"""
            SELECT
                h.hotel_name,
                COUNT_BIG(*) AS bookings,
                SUM(f.actual_revenue) AS actual_revenue,
                SUM(f.lost_revenue) AS lost_revenue,
                CAST(100.0 * SUM(CASE WHEN s.is_canceled = 1 THEN 1 ELSE 0 END) / COUNT_BIG(*) AS DECIMAL(6,2)) AS cancel_rate_pct
            FROM [{schema}].[Fact_Hotel_Booking] f
            INNER JOIN [{schema}].[Dim_Hotel] h ON h.hotel_key = f.hotel_key
            INNER JOIN [{schema}].[Dim_Reservation_Status] s ON s.reservation_status_key = f.reservation_status_key
            INNER JOIN [{schema}].[Dim_Date] d ON d.date_key = f.arrival_date_key
            WHERE (:year IS NULL OR d.[year] = :year)
            GROUP BY h.hotel_name
            ORDER BY h.hotel_name
        """
        br_df = pd.read_sql_query(text(br_sql), engine, params={"year": year})
        if len(br_df) >= 2:
            branches = {
                str(r["hotel_name"]): {
                    "bookings": int(r["bookings"] or 0),
                    "actual_revenue_eur": round(float(r["actual_revenue"] or 0.0), 2),
                    "lost_revenue_eur": round(float(r["lost_revenue"] or 0.0), 2),
                    "cancel_rate_pct": float(r["cancel_rate_pct"] or 0.0),
                }
                for _, r in br_df.iterrows()
            }
            if "City Hotel" in branches and "Resort Hotel" in branches:
                branches["city_minus_resort_cancel_pp"] = round(
                    branches["City Hotel"]["cancel_rate_pct"] - branches["Resort Hotel"]["cancel_rate_pct"], 2
                )
            branch_comparison = branches

    return {
        **base,
        "page_code": "P1",
        "summary_key": f"{base['arrival_year']}|{base['hotel_name']}",
        "peak_month": peak_month,
        "top_segment": top_segment,
        "branch_comparison": branch_comparison,
    }


def _load_page2_context(
    engine,
    schema: str,
    year: int | None,
    hotel: str | None,
) -> dict[str, Any] | None:
    base = _load_base_kpis(engine, schema, year, hotel)
    if base is None:
        return None
    params = {"year": year, "hotel": hotel}

    seg_sql = f"""
        SELECT
            ms.market_segment_name,
            COUNT_BIG(*) AS bookings,
            SUM(f.actual_revenue) AS actual_revenue,
            SUM(f.lost_revenue) AS lost_revenue,
            CAST(100.0 * SUM(CASE WHEN s.is_canceled = 1 THEN 1 ELSE 0 END) / COUNT_BIG(*) AS DECIMAL(6,2)) AS cancel_rate_pct
        FROM [{schema}].[Fact_Hotel_Booking] f
        INNER JOIN [{schema}].[Dim_Market_Segment] ms ON ms.market_segment_key = f.market_segment_key
        INNER JOIN [{schema}].[Dim_Reservation_Status] s ON s.reservation_status_key = f.reservation_status_key
        INNER JOIN [{schema}].[Dim_Date] d ON d.date_key = f.arrival_date_key
        INNER JOIN [{schema}].[Dim_Hotel] h ON h.hotel_key = f.hotel_key
        WHERE (:year IS NULL OR d.[year] = :year)
          AND (:hotel IS NULL OR h.hotel_name = :hotel)
        GROUP BY ms.market_segment_name
        ORDER BY SUM(f.actual_revenue) DESC
    """
    seg_df = pd.read_sql_query(text(seg_sql), engine, params=params)
    top_segments = [
        {
            "market_segment": str(r["market_segment_name"]),
            "bookings": int(r["bookings"] or 0),
            "actual_revenue_eur": round(float(r["actual_revenue"] or 0.0), 2),
            "lost_revenue_eur": round(float(r["lost_revenue"] or 0.0), 2),
            "cancel_rate_pct": float(r["cancel_rate_pct"] or 0.0),
        }
        for _, r in seg_df.head(3).iterrows()
    ]
    major_segs = seg_df[seg_df["bookings"] >= 100]
    highest_cancel_segment = None
    if not major_segs.empty:
        hr = major_segs.sort_values("cancel_rate_pct", ascending=False).iloc[0]
        highest_cancel_segment = {
            "market_segment": str(hr["market_segment_name"]),
            "bookings": int(hr["bookings"] or 0),
            "cancel_rate_pct": float(hr["cancel_rate_pct"] or 0.0),
            "lost_revenue_eur": round(float(hr["lost_revenue"] or 0.0), 2),
        }

    ch_sql = f"""
        SELECT TOP 3
            dc.distribution_channel_name,
            COUNT_BIG(*) AS bookings,
            SUM(f.actual_revenue) AS actual_revenue,
            CAST(100.0 * SUM(CASE WHEN s.is_canceled = 1 THEN 1 ELSE 0 END) / COUNT_BIG(*) AS DECIMAL(6,2)) AS cancel_rate_pct
        FROM [{schema}].[Fact_Hotel_Booking] f
        INNER JOIN [{schema}].[Dim_Distribution_Channel] dc ON dc.distribution_channel_key = f.distribution_channel_key
        INNER JOIN [{schema}].[Dim_Reservation_Status] s ON s.reservation_status_key = f.reservation_status_key
        INNER JOIN [{schema}].[Dim_Date] d ON d.date_key = f.arrival_date_key
        INNER JOIN [{schema}].[Dim_Hotel] h ON h.hotel_key = f.hotel_key
        WHERE (:year IS NULL OR d.[year] = :year)
          AND (:hotel IS NULL OR h.hotel_name = :hotel)
        GROUP BY dc.distribution_channel_name
        ORDER BY COUNT_BIG(*) DESC
    """
    ch_df = pd.read_sql_query(text(ch_sql), engine, params=params)
    channels = [
        {
            "channel": str(r["distribution_channel_name"]),
            "bookings": int(r["bookings"] or 0),
            "booking_share_pct": round(100.0 * int(r["bookings"] or 0) / base["total_bookings"], 1),
            "actual_revenue_eur": round(float(r["actual_revenue"] or 0.0), 2),
            "cancel_rate_pct": float(r["cancel_rate_pct"] or 0.0),
        }
        for _, r in ch_df.iterrows()
    ]

    ctry_sql = f"""
        SELECT TOP 3
            c.country_name,
            COUNT_BIG(*) AS bookings,
            SUM(f.actual_revenue) AS actual_revenue,
            SUM(f.lost_revenue) AS lost_revenue,
            CAST(100.0 * SUM(CASE WHEN s.is_canceled = 1 THEN 1 ELSE 0 END) / COUNT_BIG(*) AS DECIMAL(6,2)) AS cancel_rate_pct
        FROM [{schema}].[Fact_Hotel_Booking] f
        INNER JOIN [{schema}].[Dim_Country] c ON c.country_key = f.country_key
        INNER JOIN [{schema}].[Dim_Reservation_Status] s ON s.reservation_status_key = f.reservation_status_key
        INNER JOIN [{schema}].[Dim_Date] d ON d.date_key = f.arrival_date_key
        INNER JOIN [{schema}].[Dim_Hotel] h ON h.hotel_key = f.hotel_key
        WHERE (:year IS NULL OR d.[year] = :year)
          AND (:hotel IS NULL OR h.hotel_name = :hotel)
        GROUP BY c.country_name
        ORDER BY SUM(f.actual_revenue) DESC
    """
    ctry_df = pd.read_sql_query(text(ctry_sql), engine, params=params)
    top_countries = [
        {
            "country": str(r["country_name"]),
            "bookings": int(r["bookings"] or 0),
            "actual_revenue_eur": round(float(r["actual_revenue"] or 0.0), 2),
            "lost_revenue_eur": round(float(r["lost_revenue"] or 0.0), 2),
            "cancel_rate_pct": float(r["cancel_rate_pct"] or 0.0),
        }
        for _, r in ctry_df.iterrows()
    ]

    return {
        **base,
        "page_code": "P2",
        "summary_key": f"P2|{base['arrival_year']}|{base['hotel_name']}",
        "top_segments": top_segments,
        "highest_cancel_segment": highest_cancel_segment,
        "channels": channels,
        "top_countries": top_countries,
    }


def _load_page3_context(
    engine,
    schema: str,
    hotel: str | None,
) -> dict[str, Any] | None:
    base = _load_base_kpis(engine, schema, None, hotel)
    if base is None:
        return None
    params = {"hotel": hotel}

    diag_sql = f"""
        SELECT
            AVG(CASE WHEN s.is_canceled = 1 THEN CAST(f.lead_time AS FLOAT) END) AS avg_lead_canceled,
            AVG(CASE WHEN s.is_canceled = 0 THEN CAST(f.lead_time AS FLOAT) END) AS avg_lead_checkout,
            SUM(CASE WHEN f.is_room_changed = 1 THEN 1 ELSE 0 END) AS room_change_count,
            CAST(100.0 * SUM(CASE WHEN f.is_room_changed = 1 THEN 1 ELSE 0 END) / COUNT_BIG(*) AS DECIMAL(6,2)) AS room_change_rate_pct,
            CAST(100.0 * SUM(CASE WHEN f.is_room_changed = 1 AND s.is_canceled = 1 THEN 1 ELSE 0 END)
                / NULLIF(SUM(CASE WHEN f.is_room_changed = 1 THEN 1 ELSE 0 END), 0) AS DECIMAL(6,2)) AS cancel_rate_room_changed_pct,
            CAST(100.0 * SUM(CASE WHEN f.is_room_changed = 0 AND s.is_canceled = 1 THEN 1 ELSE 0 END)
                / NULLIF(SUM(CASE WHEN f.is_room_changed = 0 THEN 1 ELSE 0 END), 0) AS DECIMAL(6,2)) AS cancel_rate_room_unchanged_pct
        FROM [{schema}].[Fact_Hotel_Booking] f
        INNER JOIN [{schema}].[Dim_Reservation_Status] s ON s.reservation_status_key = f.reservation_status_key
        INNER JOIN [{schema}].[Dim_Hotel] h ON h.hotel_key = f.hotel_key
        WHERE (:hotel IS NULL OR h.hotel_name = :hotel)
    """
    d_row = pd.read_sql_query(text(diag_sql), engine, params=params).iloc[0]
    lead_canceled = round(float(d_row["avg_lead_canceled"] or 0.0), 1)
    lead_checkout = round(float(d_row["avg_lead_checkout"] or 0.0), 1)

    dep_sql = f"""
        SELECT
            bp.deposit_type,
            COUNT_BIG(*) AS bookings,
            SUM(f.lost_revenue) AS lost_revenue,
            CAST(100.0 * SUM(CASE WHEN s.is_canceled = 1 THEN 1 ELSE 0 END) / COUNT_BIG(*) AS DECIMAL(6,2)) AS cancel_rate_pct
        FROM [{schema}].[Fact_Hotel_Booking] f
        INNER JOIN [{schema}].[Dim_Booking_Profile] bp ON bp.booking_profile_key = f.booking_profile_key
        INNER JOIN [{schema}].[Dim_Reservation_Status] s ON s.reservation_status_key = f.reservation_status_key
        INNER JOIN [{schema}].[Dim_Hotel] h ON h.hotel_key = f.hotel_key
        WHERE (:hotel IS NULL OR h.hotel_name = :hotel)
        GROUP BY bp.deposit_type
        ORDER BY COUNT_BIG(*) DESC
    """
    dep_df = pd.read_sql_query(text(dep_sql), engine, params=params)
    deposits = [
        {
            "deposit_type": str(r["deposit_type"]),
            "bookings": int(r["bookings"] or 0),
            "cancel_rate_pct": float(r["cancel_rate_pct"] or 0.0),
            "lost_revenue_eur": round(float(r["lost_revenue"] or 0.0), 2),
        }
        for _, r in dep_df.iterrows()
    ]

    stay_sql = f"""
        SELECT
            SUM(fs.night_count) AS total_room_nights,
            SUM(fs.daily_revenue) AS total_allocated_revenue,
            SUM(CASE WHEN fs.is_weekend_night = 1 THEN fs.night_count ELSE 0 END) AS weekend_nights,
            SUM(CASE WHEN fs.is_weekend_night = 0 THEN fs.night_count ELSE 0 END) AS weekday_nights,
            SUM(CASE WHEN fs.is_weekend_night = 1 THEN fs.daily_revenue ELSE 0 END) AS weekend_revenue,
            SUM(CASE WHEN fs.is_weekend_night = 0 THEN fs.daily_revenue ELSE 0 END) AS weekday_revenue
        FROM [{schema}].[Fact_Daily_Stay_Snapshot] fs
        INNER JOIN [{schema}].[Dim_Hotel] h ON h.hotel_key = fs.hotel_key
        WHERE (:hotel IS NULL OR h.hotel_name = :hotel)
    """
    s_row = pd.read_sql_query(text(stay_sql), engine, params=params).iloc[0]
    total_alloc = float(s_row["total_allocated_revenue"] or 0.0)
    weekend_rev = float(s_row["weekend_revenue"] or 0.0)
    weekday_rev = float(s_row["weekday_revenue"] or 0.0)

    return {
        **base,
        "page_code": "P3",
        "summary_key": f"P3|ALL|{base['hotel_name']}",
        "lead_time_diagnostic": {
            "avg_lead_time_canceled_days": lead_canceled,
            "avg_lead_time_checkout_days": lead_checkout,
            "lead_time_gap_days": round(lead_canceled - lead_checkout, 1),
            "room_change_count": int(d_row["room_change_count"] or 0),
            "room_change_rate_pct": float(d_row["room_change_rate_pct"] or 0.0),
            "cancel_rate_when_room_changed_pct": float(d_row["cancel_rate_room_changed_pct"] or 0.0),
            "cancel_rate_when_room_unchanged_pct": float(d_row["cancel_rate_room_unchanged_pct"] or 0.0),
        },
        "deposit_diagnostic": deposits,
        "daily_stay_snapshot": {
            "total_room_nights_occupied": int(s_row["total_room_nights"] or 0),
            "total_allocated_revenue_eur": round(total_alloc, 2),
            "weekday_nights": int(s_row["weekday_nights"] or 0),
            "weekend_nights": int(s_row["weekend_nights"] or 0),
            "weekday_revenue_eur": round(weekday_rev, 2),
            "weekend_revenue_eur": round(weekend_rev, 2),
            "weekday_revenue_share_pct": round(100.0 * weekday_rev / total_alloc, 1) if total_alloc else 0.0,
            "weekend_revenue_share_pct": round(100.0 * weekend_rev / total_alloc, 1) if total_alloc else 0.0,
        },
    }


def _load_page4_context(engine, schema: str) -> dict[str, Any] | None:
    base = _load_base_kpis(engine, schema, None, None)
    if base is None:
        return None

    models_df = pd.read_sql_query(
        text(
            "SELECT model_name, accuracy, [precision], recall, f1_score, roc_auc, train_rows, test_rows "
            "FROM [mining].[model_evaluation_metrics] ORDER BY roc_auc DESC"
        ),
        engine,
    )
    models = [
        {
            "model_name": str(r["model_name"]),
            "accuracy_pct": round(100.0 * float(r["accuracy"] or 0.0), 2),
            "precision_pct": round(100.0 * float(r["precision"] or 0.0), 2),
            "recall_pct": round(100.0 * float(r["recall"] or 0.0), 2),
            "f1_pct": round(100.0 * float(r["f1_score"] or 0.0), 2),
            "roc_auc": round(float(r["roc_auc"] or 0.0), 4),
            "test_rows": int(r["test_rows"] or 0),
        }
        for _, r in models_df.iterrows()
    ]

    risk_df = pd.read_sql_query(
        text(
            """
            SELECT
                risk_tier,
                COUNT_BIG(*) AS booking_count,
                CAST(100.0 * AVG(CAST(actual_canceled AS FLOAT)) AS DECIMAL(6,2)) AS actual_cancel_rate_pct
            FROM [mining].[booking_cancellation_predictions]
            GROUP BY risk_tier
            ORDER BY COUNT_BIG(*) DESC
            """
        ),
        engine,
    )
    total_pred = int(risk_df["booking_count"].sum()) if not risk_df.empty else 0
    risk_tiers = [
        {
            "risk_tier": str(r["risk_tier"]),
            "bookings": int(r["booking_count"] or 0),
            "share_pct": round(100.0 * int(r["booking_count"] or 0) / total_pred, 1) if total_pred else 0.0,
            "actual_cancel_rate_pct": float(r["actual_cancel_rate_pct"] or 0.0),
        }
        for _, r in risk_df.iterrows()
    ]

    feat_df = pd.read_sql_query(
        text(
            "SELECT TOP 4 rank_no, feature_name, importance "
            "FROM [mining].[feature_importance] ORDER BY rank_no ASC"
        ),
        engine,
    )
    top_features = [
        {
            "rank": int(r["rank_no"]),
            "feature": str(r["feature_name"]),
            "importance_pct": round(100.0 * float(r["importance"] or 0.0), 1),
        }
        for _, r in feat_df.iterrows()
    ]

    clus_df = pd.read_sql_query(
        text(
            "SELECT cluster_label, booking_count, cancel_rate_pct, avg_lead_time, avg_adr, total_actual_revenue "
            "FROM [mining].[customer_clusters_summary] ORDER BY cancel_rate_pct DESC"
        ),
        engine,
    )
    clusters = [
        {
            "cluster_label": str(r["cluster_label"]),
            "bookings": int(r["booking_count"] or 0),
            "cancel_rate_pct": round(float(r["cancel_rate_pct"] or 0.0), 1),
            "avg_lead_time_days": round(float(r["avg_lead_time"] or 0.0), 1),
            "avg_adr_eur": round(float(r["avg_adr"] or 0.0), 2),
            "actual_revenue_eur": round(float(r["total_actual_revenue"] or 0.0), 2),
        }
        for _, r in clus_df.iterrows()
    ]

    rules_df = pd.read_sql_query(
        text(
            "SELECT TOP 2 antecedent, consequent, support, confidence, lift "
            "FROM [mining].[association_rules] ORDER BY lift DESC, confidence DESC"
        ),
        engine,
    )
    top_rules = [
        {
            "antecedent": str(r["antecedent"]),
            "consequent": str(r["consequent"]),
            "support_pct": round(100.0 * float(r["support"] or 0.0), 1),
            "confidence_pct": round(100.0 * float(r["confidence"] or 0.0), 1),
            "lift": round(float(r["lift"] or 0.0), 2),
        }
        for _, r in rules_df.iterrows()
    ]

    return {
        **base,
        "page_code": "P4",
        "summary_key": "P4|ALL|ALL",
        "best_model": models[0] if models else None,
        "models_comparison": models,
        "risk_tiers": risk_tiers,
        "top_features": top_features,
        "clusters": clusters,
        "top_association_rules": top_rules,
    }


def _deterministic_summary(ctx: dict[str, Any]) -> str:
    page = ctx.get("page_code", "P1")
    scope_hotel = "toàn chuỗi (Resort & City Hotel)" if ctx["hotel_name"] == "ALL" else ctx["hotel_name"]
    scope_year = "giai đoạn 2015–2017" if ctx["arrival_year"] == "ALL" else f"năm {ctx['arrival_year']}"

    if page == "P2":
        seg = ctx["top_segments"][0] if ctx.get("top_segments") else None
        ch = ctx["channels"][0] if ctx.get("channels") else None
        ctry = ctx["top_countries"][0] if ctx.get("top_countries") else None
        seg_str = f"Phân khúc dẫn đầu là {seg['market_segment']} (€{seg['actual_revenue_eur']:,.0f}, hủy {seg['cancel_rate_pct']:.1f}%)." if seg else ""
        ch_str = f" Kênh {ch['channel']} chiếm {ch['booking_share_pct']:.1f}% lượng đơn." if ch else ""
        ctry_str = f" Thị trường {ctry['country']} dẫn đầu doanh thu (€{ctry['actual_revenue_eur']:,.0f}) nhưng thất thoát €{ctry['lost_revenue_eur']:,.0f}." if ctry else ""
        return f"Tại {scope_hotel} ({scope_year}): {seg_str}{ch_str}{ctry_str} Cần đẩy mạnh chuyển đổi khách Direct để giảm phụ thuộc OTA."

    if page == "P3":
        ld = ctx["lead_time_diagnostic"]
        st = ctx["daily_stay_snapshot"]
        return (
            f"Tại {scope_hotel}, đơn hủy có Lead Time trung bình {ld['avg_lead_time_canceled_days']:.1f} ngày, "
            f"cao hơn {ld['lead_time_gap_days']:.1f} ngày so với khách Check-Out ({ld['avg_lead_time_checkout_days']:.1f} ngày), "
            f"tỷ lệ đổi phòng đạt {ld['room_change_rate_pct']:.1f}%. "
            f"Công suất thực tế đạt {st['total_room_nights_occupied']:,} đêm phòng (€{st['total_allocated_revenue_eur']:,.0f}, "
            f"ngày thường chiếm {st['weekday_revenue_share_pct']:.1f}%). Cần áp dụng nhắc xác nhận và kiểm soát cọc sớm cho đơn đặt xa ngày."
        )

    if page == "P4":
        bm = ctx.get("best_model") or {}
        hi = next((r for r in ctx.get("risk_tiers", []) if r["risk_tier"] == "High Risk"), None)
        hi_str = f"{hi['bookings']:,} đơn High Risk ({hi['share_pct']:.1f}%)" if hi else "nhóm High Risk"
        top_c = ctx["clusters"][0] if ctx.get("clusters") else None
        c_str = f" Cụm {top_c['cluster_label']} có tỷ lệ hủy cao nhất ({top_c['cancel_rate_pct']:.1f}%)." if top_c else ""
        return (
            f"Mô hình {bm.get('model_name', 'Random Forest')} đạt Accuracy {bm.get('accuracy_pct', 0):.2f}% "
            f"và ROC-AUC {bm.get('roc_auc', 0):.4f}, khoanh vùng {hi_str} trên tập kiểm thử.{c_str} "
            f"Nên gắn cảnh báo điểm rủi ro hủy ngay khi đặt phòng để chủ động giữ khách hoặc điều chỉnh overbooking."
        )

    peak_part = ""
    if ctx.get("peak_month"):
        pm = ctx["peak_month"]
        peak_part = f" Đỉnh doanh thu rơi vào {pm['year_month']} (€{pm['actual_revenue_eur']:,.0f})."
    seg_part = ""
    if ctx.get("top_segment"):
        ts = ctx["top_segment"]
        seg_part = (
            f" Phân khúc dẫn đầu là {ts['market_segment']} "
            f"(€{ts['actual_revenue_eur']:,.0f}, tỷ lệ hủy {ts['cancel_rate_pct']:.1f}%)."
        )
    return (
        f"Tại {scope_hotel} ({scope_year}), ghi nhận {ctx['total_bookings']:,} đơn đặt phòng "
        f"với doanh thu thực tế €{ctx['actual_revenue']:,.0f} (Weighted ADR €{ctx['weighted_adr']:,.2f}). "
        f"Tỷ lệ hủy & No-Show đạt {ctx['cancel_rate_pct']:.1f}% ({ctx['canceled_bookings']:,} đơn), "
        f"tương ứng €{ctx['lost_revenue']:,.0f} giá trị thất thoát.{peak_part}{seg_part}"
    )


def _build_prompt(ctx: dict[str, Any]) -> str:
    page = ctx.get("page_code", "P1")
    scope_note = (
        "Lưu ý: năm 2015 chỉ có dữ liệu tháng 7–12; năm 2017 chỉ có tháng 1–8."
        if ctx["arrival_year"] in {"ALL", "2015", "2017"} and page in {"P1", "P2"}
        else ""
    )
    fmt_rules = (
        "BẮT BUỘC viết tiếng Việt CÓ ĐẦY ĐỦ DẤU thanh điệu (tuyệt đối không viết tiếng Việt không dấu), "
        "KHÔNG viết tên cột kỹ thuật có dấu gạch dưới (như lead_time hay deposit_type_No Deposit — hãy diễn đạt tự nhiên như Lead Time, loại đặt cọc No Deposit).\n"
        "Định dạng số gọn đẹp kiểu báo cáo điều hành: tiền tệ dùng ký hiệu € có phân tách hàng nghìn hoặc rút gọn triệu € "
        "(vd: €1,97 triệu hoặc €16,73 triệu; KHÔNG viết số nguyên thô dài như 16727237.12 EUR); "
        "tỷ lệ dùng ký hiệu % làm tròn 1 chữ số thập phân (vd: 41,7% hoặc 14,0 điểm %; KHÔNG viết chữ 'phần trăm').\n"
        "Tuyệt đối chỉ trích số liệu có thật trong JSON, không bịa đặt."
    )

    if page == "P2":
        return (
            "Bạn là chuyên gia phân tích BI khách sạn. Hãy viết ĐÚNG 1 đoạn nhận định điều hành ngắn gọn, sắc bén "
            "(2–3 câu, tối đa 70 từ, văn bản thuần tiếng Việt, KHÔNG dùng dấu đầu dòng hay ký hiệu markdown **/#) "
            "cho Trang 2 Power BI: Phân tích Thị trường, Kênh phân phối & Quốc gia (Q3).\n"
            "Tập trung đúng 3 ý:\n"
            "1) Phân khúc dẫn đầu doanh thu (top_segments) và mức độ tập trung vào kênh phân phối chính (channels, ví dụ TA/TO so với Direct).\n"
            "2) Điểm nóng rủi ro thị trường: quốc gia có doanh thu/thất thoát lớn nhất (top_countries) hoặc phân khúc có tỷ lệ hủy cao nhất (highest_cancel_segment).\n"
            "3) Đúng 1 khuyến nghị chiến lược kênh bán/thị trường cụ thể cho bộ phận Sales & Marketing.\n"
            f"{fmt_rules}\n{scope_note}\n\n"
            f"PAGE2_MARKET_JSON:\n{json.dumps(ctx, ensure_ascii=False)}"
        )

    if page == "P3":
        return (
            "Bạn là chuyên gia phân tích BI khách sạn. Hãy viết ĐÚNG 1 đoạn nhận định điều hành ngắn gọn, sắc bén "
            "(2–3 câu, tối đa 70 từ, văn bản thuần tiếng Việt, KHÔNG dùng dấu đầu dòng hay ký hiệu markdown **/#) "
            "cho Trang 3 Power BI: Chẩn đoán Nguyên nhân Hủy (Q4) & Công suất Lưu trú theo ngày (Q5).\n"
            "Tập trung đúng 3 ý:\n"
            "1) Tín hiệu nguyên nhân hủy nổi bật nhất: chênh lệch Lead Time giữa đơn hủy và Check-Out (lead_time_diagnostic) và bất thường cọc Non Refund (deposit_diagnostic) hoặc tỷ lệ đổi phòng.\n"
            "2) Cấu trúc công suất lưu trú thực tế từ daily_stay_snapshot (tổng đêm phòng, doanh thu phân bổ, tỷ trọng ngày thường so với cuối tuần).\n"
            "3) Đúng 1 khuyến nghị vận hành/chính sách cọc hoặc định giá cuối tuần cụ thể.\n"
            f"{fmt_rules}\n\n"
            f"PAGE3_DIAGNOSTIC_STAY_JSON:\n{json.dumps(ctx, ensure_ascii=False)}"
        )

    if page == "P4":
        return (
            "Bạn là chuyên gia Data Mining & BI khách sạn. Hãy viết ĐÚNG 1 đoạn nhận định điều hành ngắn gọn, sắc bén "
            "(2–3 câu, tối đa 70 từ, văn bản thuần tiếng Việt, KHÔNG dùng dấu đầu dòng hay ký hiệu markdown **/#) "
            "cho Trang 4 Power BI: Khai phá Dữ liệu — Dự báo hủy, Phân cụm K-Means & Luật kết hợp FP-Growth (Q6).\n"
            "Tập trung đúng 3 ý:\n"
            "1) Hiệu năng mô hình tốt nhất (best_model: Accuracy, ROC-AUC), số lượng đơn High Risk (risk_tiers) và 1–2 yếu tố dự báo quan trọng nhất (top_features).\n"
            "2) Điểm nổi bật từ phân cụm khách hàng (clusters — cụm rủi ro hủy cao nhất hoặc doanh thu lớn nhất) hoặc luật kết hợp FP-Growth có Lift cao (top_association_rules).\n"
            "3) Đúng 1 khuyến nghị ứng dụng mô hình chấm điểm rủi ro vào quy trình đặt phòng.\n"
            f"{fmt_rules}\n\n"
            f"PAGE4_MINING_JSON:\n{json.dumps(ctx, ensure_ascii=False)}"
        )

    return (
        "Bạn là chuyên gia phân tích BI khách sạn. Hãy viết ĐÚNG 1 đoạn nhận định điều hành ngắn gọn, sắc bén "
        "(2–3 câu, tối đa 70 từ, văn bản thuần tiếng Việt, KHÔNG dùng dấu đầu dòng hay ký hiệu markdown **/#) "
        "cho Trang 1 Power BI: Tổng quan Điều hành (Q1–Q2).\n"
        "KHÔNG đọc lặp lại khô khan cả 5 thẻ KPI. Hãy tập trung đúng 3 ý:\n"
        "1) Điểm nhấn chênh lệch hoặc đỉnh nổi bật (nếu có branch_comparison thì nêu chênh lệch hủy giữa City Hotel và Resort Hotel; hoặc nêu tháng đỉnh doanh thu peak_month).\n"
        "2) Rủi ro trọng tâm (phân khúc top_segment, tỷ lệ hủy % hoặc giá trị thất thoát EUR).\n"
        "3) Đúng 1 khuyến nghị hành động cụ thể, ngắn gọn cho Revenue Manager bám sát số liệu.\n"
        f"{fmt_rules}\n{scope_note}\n\n"
        f"KPI_SLICE_JSON:\n{json.dumps(ctx, ensure_ascii=False)}"
    )


def _gemini_summary(ctx: dict[str, Any], api_key: str, model: str, max_retries: int = 5) -> str:
    from google import genai
    from google.genai import types

    prompt = _build_prompt(ctx)
    config_kwargs: dict[str, Any] = {
        "temperature": 0.2,
        "max_output_tokens": 768,
        "system_instruction": (
            "You are a precise hotel BI analyst. Output natural Vietnamese WITH FULL DIACRITICS (có dấu đầy đủ), "
            "plain text only (no markdown bullets, asterisks, or raw snake_case column names), strictly grounded in the provided JSON."
        ),
    }
    if "2.5" in model and hasattr(types, "ThinkingConfig"):
        config_kwargs["thinking_config"] = types.ThinkingConfig(thinking_budget=0)

    last_err: Exception | None = None
    for attempt in range(1, max_retries + 1):
        try:
            with genai.Client(api_key=api_key) as client:
                response = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config=types.GenerateContentConfig(**config_kwargs),
                )
            text_out = (response.text or "").strip()
            text_out = " ".join(text_out.replace("**", "").replace("##", "").split())
            if not text_out:
                raise RuntimeError("Gemini returned an empty summary.")
            return text_out
        except Exception as err:
            last_err = err
            err_str = str(err)
            is_transient = any(code in err_str for code in ("503", "429", "UNAVAILABLE", "RESOURCE_EXHAUSTED", "500"))
            if not is_transient or attempt == max_retries:
                raise
            wait_s = min(30.0, 3.0 * (2 ** (attempt - 1)))
            print(f"    [RETRY {attempt}/{max_retries - 1}] {ctx['summary_key']} hit transient API error; waiting {wait_s:.0f}s...")
            time.sleep(wait_s)
    assert last_err is not None
    raise last_err


def _upsert_record(engine, schema: str, rec: dict[str, Any]) -> None:
    upsert_sql = text(
        f"""
        MERGE [{schema}].[AI_Executive_Summary] AS tgt
        USING (SELECT :summary_key AS summary_key) AS src
          ON tgt.summary_key = src.summary_key
        WHEN MATCHED THEN
            UPDATE SET
                arrival_year      = :arrival_year,
                hotel_name        = :hotel_name,
                total_bookings    = :total_bookings,
                canceled_bookings = :canceled_bookings,
                cancel_rate_pct   = :cancel_rate_pct,
                actual_revenue    = :actual_revenue,
                lost_revenue      = :lost_revenue,
                weighted_adr      = :weighted_adr,
                ai_summary        = :ai_summary,
                source_mode       = :source_mode,
                model_name        = :model_name,
                generated_at      = SYSDATETIME()
        WHEN NOT MATCHED THEN
            INSERT (
                summary_key, arrival_year, hotel_name,
                total_bookings, canceled_bookings, cancel_rate_pct,
                actual_revenue, lost_revenue, weighted_adr,
                ai_summary, source_mode, model_name
            ) VALUES (
                :summary_key, :arrival_year, :hotel_name,
                :total_bookings, :canceled_bookings, :cancel_rate_pct,
                :actual_revenue, :lost_revenue, :weighted_adr,
                :ai_summary, :source_mode, :model_name
            );
        """
    )
    with engine.begin() as conn:
        conn.execute(upsert_sql, rec)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate grounded Gemini executive summaries for all 4 Power BI pages into [dw].[AI_Executive_Summary]."
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Generate deterministic KPI summaries without calling Gemini API (for offline testing).",
    )
    parser.add_argument(
        "--allow-fallback",
        action="store_true",
        help="Fallback to deterministic KPI summary if a Gemini API call fails (e.g., quota/network).",
    )
    parser.add_argument(
        "--only-missing",
        action="store_true",
        help="Skip slices that already have a live GEMINI summary stored in SQL Server.",
    )
    parser.add_argument(
        "--delay-sec",
        type=float,
        default=1.0,
        help="Seconds to pause between Gemini API requests to stay within rate limits (default: 1.0).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    schema = _bi_schema()
    engine = _engine()
    _ensure_table(engine, schema)

    api_key = (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or "").strip()
    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"

    if not args.offline and not api_key:
        if args.allow_fallback:
            print("[WARN] GEMINI_API_KEY not found; running in deterministic fallback mode.")
            args.offline = True
        else:
            raise RuntimeError(
                "Set GEMINI_API_KEY in .env (or pass --offline to test without calling Gemini API)."
            )

    years_df = pd.read_sql_query(
        text(
            f"SELECT DISTINCT d.[year] FROM [{schema}].[Fact_Hotel_Booking] f "
            f"INNER JOIN [{schema}].[Dim_Date] d ON d.date_key = f.arrival_date_key "
            "ORDER BY d.[year]"
        ),
        engine,
    )
    hotels_df = pd.read_sql_query(
        text(f"SELECT DISTINCT hotel_name FROM [{schema}].[Dim_Hotel] ORDER BY hotel_name"),
        engine,
    )
    years: list[int | None] = [None, *[int(y) for y in years_df["year"].tolist()]]
    hotels: list[str | None] = [None, *[str(h) for h in hotels_df["hotel_name"].tolist()]]

    contexts: list[dict[str, Any]] = []
    # Page 1: 12 slices (Year x Hotel)
    for yr in years:
        for ht in hotels:
            ctx = _load_page1_context(engine, schema, yr, ht)
            if ctx is not None:
                contexts.append(ctx)

    # Page 2: 12 slices (Year x Hotel) for Market, Channel & Country
    for yr in years:
        for ht in hotels:
            ctx = _load_page2_context(engine, schema, yr, ht)
            if ctx is not None:
                contexts.append(ctx)

    # Page 3: 3 slices (ALL + Hotel Drill-Through) for Diagnostic & Daily Stay
    for ht in hotels:
        ctx = _load_page3_context(engine, schema, ht)
        if ctx is not None:
            contexts.append(ctx)

    # Page 4: 1 slice (ALL) for Data Mining & Risk Prediction
    ctx_p4 = _load_page4_context(engine, schema)
    if ctx_p4 is not None:
        contexts.append(ctx_p4)

    existing_gemini_keys: set[str] = set()
    if args.only_missing and not args.offline:
        ex_df = pd.read_sql_query(
            text(
                f"SELECT summary_key FROM [{schema}].[AI_Executive_Summary] "
                "WHERE source_mode = 'GEMINI'"
            ),
            engine,
        )
        existing_gemini_keys = set(ex_df["summary_key"].astype(str).tolist())

    target_contexts = [c for c in contexts if c["summary_key"] not in existing_gemini_keys]
    print(
        f"[1/2] Generating executive summaries for {len(target_contexts)}/{len(contexts)} slices "
        f"across 4 pages (schema=[{schema}], skipped_existing={len(existing_gemini_keys)})..."
    )

    written = 0
    for idx, ctx in enumerate(target_contexts, start=1):
        if args.offline:
            summary_text = _deterministic_summary(ctx)
            source_mode = "DETERMINISTIC_FALLBACK"
            used_model = "rule-based-kpi"
        else:
            try:
                summary_text = _gemini_summary(ctx, api_key, model)
                source_mode = "GEMINI"
                used_model = model
            except Exception as err:
                if not args.allow_fallback:
                    raise
                print(f"  [WARN] Gemini failed for {ctx['summary_key']} ({err}); using fallback.")
                summary_text = _deterministic_summary(ctx)
                source_mode = "DETERMINISTIC_FALLBACK"
                used_model = "rule-based-kpi"

        rec = {
            "summary_key": ctx["summary_key"],
            "arrival_year": ctx["arrival_year"],
            "hotel_name": ctx["hotel_name"],
            "total_bookings": ctx["total_bookings"],
            "canceled_bookings": ctx["canceled_bookings"],
            "cancel_rate_pct": ctx["cancel_rate_pct"],
            "actual_revenue": ctx["actual_revenue"],
            "lost_revenue": ctx["lost_revenue"],
            "weighted_adr": ctx["weighted_adr"],
            "ai_summary": summary_text,
            "source_mode": source_mode,
            "model_name": used_model,
        }
        _upsert_record(engine, schema, rec)
        written += 1
        print(f"  [{idx:02d}/{len(target_contexts):02d}] {ctx['summary_key']:<24} ({source_mode}) -> {summary_text[:86]}...")
        if not args.offline and args.delay_sec > 0 and idx < len(target_contexts):
            time.sleep(args.delay_sec)

    total_rows = int(
        pd.read_sql_query(text(f"SELECT COUNT(*) AS cnt FROM [{schema}].[AI_Executive_Summary]"), engine).loc[0, "cnt"]
    )
    engine.dispose()
    print(
        f"[OK] Upserted {written} slices; [{schema}].[AI_Executive_Summary] now holds {total_rows} total rows across 4 pages."
    )


if __name__ == "__main__":
    main()
