# AI-assisted Hotel Booking Analytics

This folder provides two grounded Generative AI layers on top of `HotelBooking_DW` (`[dw].*`) without letting the LLM generate or execute SQL:

1. **`generate_executive_summaries.py` (In-Dashboard Power BI Summaries):** Queries fixed KPI slices (`ALL / 2015 / 2016 / 2017 × ALL / City Hotel / Resort Hotel`), calls Gemini (`gemini-3.5-flash-lite`) to generate concise Vietnamese executive summaries, and persists them into `[dw].[AI_Executive_Summary]`. Power BI reads them via DAX `LOOKUPVALUE` (zero Many-to-Many relationships) and automatically falls back to a live DAX summary whenever extra slicers (Season, Status, multi-year, etc.) are applied.
2. **`app.py` (Interactive Q&A Web App):** A Streamlit interface reading fixed, parameterized KPI queries from `dw.Fact_Hotel_Booking` and related dimensions, then sending only aggregated KPI JSON and monthly trends to Gemini for free-form Vietnamese Q&A.

## Run

1. Install the root requirements (`pip install -r requirements.txt`) and copy `.env.example` to `.env`.
2. Configure `HOTELBOOKING_SQLALCHEMY_URL`, `GEMINI_API_KEY`, and `GEMINI_MODEL` in `.env` (`BI_SCHEMA` defaults to `dw`; `GEMINI_MODEL` defaults to `gemini-3.5-flash-lite`).
3. Ensure the SSIS pipeline (`00_Master_Orchestrator.dtsx`) has loaded the `dw` schema in `HotelBooking_DW`.
4. Pre-generate the 12 executive summaries for Power BI Page 1, then start the Q&A web app from the repository root:

   ```powershell
   python ai/generate_executive_summaries.py          # use --offline to test without calling API
   streamlit run ai/app.py
   ```

The top 5 KPI cards align 1-to-1 with Power BI Page 1 (`Total Bookings`, `Canceled & No-Show`, `Actual Revenue`, `Total Lost Revenue`, `Weighted ADR`). The detail panel also breaks down `Canceled` vs `No-Show` separately and reports `Revenue at risk*` (excluding flagged ADR outliers) as a supplemental reference.
