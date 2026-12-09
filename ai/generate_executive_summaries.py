"""
Generate grounded Vietnamese executive summaries for every (Year x Hotel) slice
using Google Gemini API and persist them into [dw].[AI_Executive_Summary] so
Power BI can display real Gemini summaries directly on OverviewPage via DAX
LOOKUPVALUE (without creating Many-to-Many relationships).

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


def _load_slice_context(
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
    params = {"year": year, "hotel": hotel}
    kpi_df = pd.read_sql_query(text(kpi_sql), engine, params=params)
    if kpi_df.empty or int(kpi_df.loc[0, "total_bookings"] or 0) == 0:
        return None

    row = kpi_df.iloc[0]
    total = int(row["total_bookings"] or 0)
    canceled_all = int(row["total_canceled_bookings"] or 0)
    canceled_only = int(row["canceled_only"] or 0)
    no_show = int(row["no_show_bookings"] or 0)
    completed = int(row["completed_bookings"] or 0)
    actual_rev = float(row["actual_revenue"] or 0.0)
    lost_rev = float(row["total_lost_revenue"] or 0.0)
    valid_rev = float(row["valid_actual_revenue"] or 0.0)
    valid_nights = int(row["valid_room_nights"] or 0)
    weighted_adr = round(valid_rev / valid_nights, 2) if valid_nights else 0.0
    cancel_rate_pct = round(100.0 * canceled_all / total, 2) if total else 0.0

    # Top peak month and top market segment to enrich executive insight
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

    return {
        "arrival_year": "ALL" if year is None else str(year),
        "hotel_name": "ALL" if hotel is None else hotel,
        "summary_key": f"{'ALL' if year is None else year}|{'ALL' if hotel is None else hotel}",
        "total_bookings": total,
        "completed_bookings": completed,
        "canceled_bookings": canceled_all,
        "canceled_only": canceled_only,
        "no_show_bookings": no_show,
        "cancel_rate_pct": cancel_rate_pct,
        "actual_revenue": round(actual_rev, 2),
        "lost_revenue": round(lost_rev, 2),
        "weighted_adr": weighted_adr,
        "peak_month": peak_month,
        "top_segment": top_segment,
    }


def _deterministic_summary(ctx: dict[str, Any]) -> str:
    scope_hotel = "toàn chuỗi (Resort & City Hotel)" if ctx["hotel_name"] == "ALL" else ctx["hotel_name"]
    scope_year = "giai đoạn 2015–2017" if ctx["arrival_year"] == "ALL" else f"năm {ctx['arrival_year']}"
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


def _gemini_summary(ctx: dict[str, Any], api_key: str, model: str) -> str:
    from google import genai
    from google.genai import types

    scope_note = (
        "Lưu ý: năm 2015 chỉ có dữ liệu tháng 7–12; năm 2017 chỉ có tháng 1–8."
        if ctx["arrival_year"] in {"ALL", "2015", "2017"}
        else ""
    )
    prompt = (
        "Bạn là chuyên gia phân tích BI khách sạn. Hãy viết ĐÚNG 1 đoạn tóm tắt điều hành ngắn gọn "
        "(2–3 câu, tối đa 75 từ, văn bản thuần không dùng dấu đầu dòng hay ký hiệu markdown **/#) "
        "bằng tiếng Việt để hiển thị trực tiếp trên thẻ tóm tắt Power BI.\n"
        "Bắt buộc trích đúng số liệu trong JSON (tổng đơn, doanh thu thực tế EUR, tỷ lệ hủy %, thất thoát EUR, Weighted ADR) "
        "và nêu 1 điểm nhấn về tháng đỉnh hoặc phân khúc dẫn đầu. Tuyệt đối không suy diễn nguyên nhân ngoài dữ liệu.\n"
        f"{scope_note}\n\n"
        f"KPI_SLICE_JSON:\n{json.dumps(ctx, ensure_ascii=False)}"
    )
    config_kwargs: dict[str, Any] = {
        "temperature": 0.2,
        "max_output_tokens": 512,
        "system_instruction": (
            "You are a precise hotel BI analyst. Output plain Vietnamese text only "
            "(no markdown bullets or asterisks), strictly grounded in the provided JSON."
        ),
    }
    if "2.5" in model and hasattr(types, "ThinkingConfig"):
        config_kwargs["thinking_config"] = types.ThinkingConfig(thinking_budget=0)

    with genai.Client(api_key=api_key) as client:
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(**config_kwargs),
        )
    text_out = (response.text or "").strip()
    # Clean any accidental markdown symbols or newlines so Power BI renders a crisp paragraph
    text_out = " ".join(text_out.replace("**", "").replace("##", "").split())
    if not text_out:
        raise RuntimeError("Gemini returned an empty summary.")
    return text_out


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate grounded Gemini executive summaries into [dw].[AI_Executive_Summary]."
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
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip() or "gemini-2.5-flash"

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

    slices = [(y, h) for y in years for h in hotels]
    records: list[dict[str, Any]] = []
    print(f"[1/2] Generating executive summaries for {len(slices)} slices (schema=[{schema}])...")

    for idx, (yr, ht) in enumerate(slices, start=1):
        ctx = _load_slice_context(engine, schema, yr, ht)
        if ctx is None:
            continue

        if args.offline:
            summary_text = _deterministic_summary(ctx)
            source_mode = "DETERMINISTIC_FALLBACK"
            used_model = "rule-based-kpi"
        else:
            try:
                summary_text = _gemini_summary(ctx, api_key, model)
                source_mode = "GEMINI"
                used_model = model
                if args.delay_sec > 0 and idx < len(slices):
                    time.sleep(args.delay_sec)
            except Exception as err:
                if not args.allow_fallback:
                    raise
                print(f"  [WARN] Gemini failed for {ctx['summary_key']} ({err}); using fallback.")
                summary_text = _deterministic_summary(ctx)
                source_mode = "DETERMINISTIC_FALLBACK"
                used_model = "rule-based-kpi"

        records.append(
            {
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
        )
        print(f"  [{idx:02d}/{len(slices):02d}] {ctx['summary_key']:<22} ({source_mode}) -> {summary_text[:90]}...")

    print(f"[2/2] Writing {len(records)} rows into [{schema}].[AI_Executive_Summary]...")
    insert_sql = text(
        f"""
        INSERT INTO [{schema}].[AI_Executive_Summary] (
            summary_key, arrival_year, hotel_name,
            total_bookings, canceled_bookings, cancel_rate_pct,
            actual_revenue, lost_revenue, weighted_adr,
            ai_summary, source_mode, model_name
        ) VALUES (
            :summary_key, :arrival_year, :hotel_name,
            :total_bookings, :canceled_bookings, :cancel_rate_pct,
            :actual_revenue, :lost_revenue, :weighted_adr,
            :ai_summary, :source_mode, :model_name
        )
        """
    )
    with engine.begin() as conn:
        conn.execute(text(f"DELETE FROM [{schema}].[AI_Executive_Summary]"))
        conn.execute(insert_sql, records)

    engine.dispose()
    print(f"[OK] Persisted {len(records)} executive summaries to [{schema}].[AI_Executive_Summary].")


if __name__ == "__main__":
    main()
