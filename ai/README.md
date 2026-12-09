# AI-assisted Hotel Booking Analytics

`app.py` is a Streamlit interface connected to the SQL Server Data Warehouse (`HotelBooking_DW`). It reads fixed, parameterized KPI queries from `dw.Fact_Hotel_Booking` and related dimensions, then sends only aggregated KPI values and monthly trends to Gemini. The model cannot create or execute SQL.

## Run

1. Install the root requirements (`pip install -r requirements.txt`) and copy `.env.example` to `.env`.
2. Configure `HOTELBOOKING_SQLALCHEMY_URL`, `GEMINI_API_KEY`, and `GEMINI_MODEL` in `.env` (`BI_SCHEMA` defaults to `dw`; `GEMINI_MODEL` defaults to `gemini-2.5-flash`).
3. Ensure the SSIS pipeline (`00_Master_Orchestrator.dtsx`) has loaded the `dw` schema in `HotelBooking_DW`.
4. Start the app from the repository root (supports `"All years"` or single-year filtering and chronological monthly charts):

   ```powershell
   streamlit run ai/app.py
   ```

The top 5 KPI cards align 1-to-1 with Power BI Page 1 (`Total Bookings`, `Canceled & No-Show`, `Actual Revenue`, `Total Lost Revenue`, `Weighted ADR`). The detail panel also breaks down `Canceled` vs `No-Show` separately and reports `Revenue at risk*` (excluding flagged ADR outliers) as a supplemental reference.
