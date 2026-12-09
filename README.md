# Hotel Booking Demand — Business Intelligence, OLAP & Data Mining Project

An end-to-end Business Intelligence system built on the [Hotel Booking Demand dataset](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand) (119,390 hotel bookings across Resort Hotel and City Hotel, July 2015 – August 2017), structured cleanly around the 5 core BI stages:

1. **Data Modeling and Loading Data from Source to Staging** (`sql/ddl/03_ddl_staging.sql`, SSIS Packages `01` & `02`)
2. **Loading Data from Staging to the Dimensional Data Store (DDS)** (`sql/ddl/04_ddl_dds_dw.sql`, SSIS Packages `03` & `04`)
3. **Design Metadata for ETL Process & Audit** (`sql/ddl/02_ddl_metadata.sql`, SSIS Package `00_Master_Orchestrator` & `OnError` audit handlers)
4. **Reporting & Dashboard** (`bi/dashboards/HotelBooking_BI.pbip` + `.pbix`, 4 Vietnamese dashboard pages aligned 1-to-1 to `Q1`–`Q6`)
5. **OLAP & Data Mining** (Power BI Tabular OLAP Semantic Model with 6 hierarchies & 42 DAX measures + `sql/olap/01_sql_olap_queries.sql` + CRISP-DM Python Data Mining persisted to `[mining].*`)

## Architecture

```text
Kaggle CSV (119,390 rows × 32 cols: FULL 2015–2016 & INCREMENTAL 2017)
   │
   ▼
Pure SSIS Data Flow (5 Packages: 00 → 04) + Windows Task Scheduler Auto-ETL
   │
   ▼
SQL Server (HotelBooking_DW):
   [stg]  Raw / Clean / Error Quarantine
      ──► [dw]   DDS Star / Galaxy Schema (9 Dimensions + 2 Facts)
      ──► [meta] Batch Audit, Data Quality Log & Watermark
   │
   ├──► Power BI Desktop (.pbip / .pbix — Tabular OLAP Semantic Model: 18 Tables, 6 Hierarchies, 42 DAX, 4 Pages + In-Dashboard AI Summary)
   ├──► SQL Extension for OLAP (sql/olap/01_sql_olap_queries.sql — ROLLUP, CUBE, GROUPING SETS, PIVOT)
   ├──► Python Data Mining (Random Forest, K-Means, FP-Growth ──► [mining].*)
   └──► Streamlit + Gemini AI Analytics App (ai/app.py ──► reads [dw].*)
```

## Technology Stack Alignment (Pure SSIS vs Original PDF Brief)

While the original project handout (`docs/requirements/2627. Yêu cầu_unlocked.pdf`) suggested Mage.ai and dbt for Sections 3.1–3.2, this implementation intentionally standardizes on a cohesive **Microsoft BI Pure SSIS** stack covering every functional requirement 1-to-1:

| Original Brief Requirement | Implemented Equivalent in This Repository |
|---|---|
| **3.1 Ingestion, Full/Incremental & Logging (Mage.ai)** | `00_Master_Orchestrator.dtsx` + `01_Ingest_CSV_To_RawStaging.dtsx` + Windows Task Scheduler (`ssis/scripts/`) + `meta.etl_batch_log` / `meta.etl_watermark` + duplicate-file guard (`50062` / `50002`, checks full path & filename) |
| **3.2 Cleaning, Lineage & Data Quality Tests (dbt)** | `02_Validate_And_Clean_Staging.dtsx` (5-rule Conditional Split Quarantine + `meta.data_quality_log`) → `03_Load_DDS_Dimensions.dtsx` → `04_Load_DDS_Fact.dtsx` + automated SQL audit gates (`50004–50055`) reconciling `Raw = Clean + Error` and cent-exact Fact totals |
| **3.3 SQL Server Data Warehouse** | `HotelBooking_DW` (`[stg]`, `[dw]` 9 Dims + 2 Facts Galaxy Schema, `[meta]`, `[mining]`) |
| **3.4 Power BI Semantic Model & Dashboards** | `HotelBooking_BI.pbip` / `.pbix` (VertiPaq Tabular OLAP: 18 tables, 17 relationships, 6 hierarchies, 42 DAX, 4 pages `Q1`–`Q6` + In-Dashboard Gemini AI Summary + Drill-Through) |
| **3.5 Generative AI Analytics** | `ai/generate_executive_summaries.py` (pre-generates grounded Gemini summaries into `dw.AI_Executive_Summary` surfaced on Power BI Page 1 via DAX `LOOKUPVALUE` + dynamic fallback) + `ai/app.py` (Streamlit + Gemini `gemini-2.5-flash` Q&A on `[dw].*`, zero LLM SQL generation) |

## Repository layout

| Path | Contents |
|---|---|
| `ssis/HotelBooking_ETL/` | Pure SSIS Data Flow project (`00_Master_Orchestrator`, `01_Ingest_CSV_To_RawStaging`, `02_Validate_And_Clean_Staging`, `03_Load_DDS_Dimensions`, `04_Load_DDS_Fact`) |
| `ssis/scripts/` | Automated incremental runner (`run_scheduled_ssis.ps1`) and Windows Task Scheduler manager (`manage_ssis_schedule.ps1`) |
| `sql/` | SQL Server DDL (`meta`, `stg`, `dw`, `mining`), helper stored procedures (`05_sp_etl_helpers.sql`), and 8 SQL Extension for OLAP queries (`sql/olap/`) |
| `bi/` | Completed Power BI Project (`HotelBooking_BI.pbip`) & packaged report (`HotelBooking_BI.pbix`), Tabular OLAP Semantic Model (18 tables, 6 hierarchies, 42 DAX measures), 4 pure-business Vietnamese dashboard pages (`Q1`–`Q6`) with in-dashboard Gemini AI summary, dashboard spec, and theme |
| `mining/` | CRISP-DM Python Data Mining (`run_data_mining.py`: Classification, K-Means Clustering, FP-Growth Rules), 4 visual outputs (`mining/outputs/`), and 5 `[mining].*` SQL tables |
| `ai/` | Gemini executive summary generator (`ai/generate_executive_summaries.py` → `dw.AI_Executive_Summary` for Power BI) and Streamlit + Gemini Q&A app (`ai/app.py`) directly on `[dw].*` |
| `docs/` | Project requirements (`docs/requirements/`) and Discovery & Dimensional Modeling specification (`phase1_discovery_and_modeling.md`) |
| `scripts/` | Dataset profiling (`data_profiling.py`) and FULL/INCREMENTAL batch splitter (`split_incremental_batches.py`) |
| `data/` | Local CSV source and batch folders (`raw/`, `batches/`, `incoming/`, `archive/`, `failed/`; CSVs excluded from Git) |

## Prerequisites

- Windows with Visual Studio / SQL Server Data Tools (SSIS Projects extension) and `DTExec.exe` (SQL Server 2022 Integration Services 16.0)
- SQL Server (`.\SQLEXPRESS`, Windows Integrated Authentication)
- Microsoft OLE DB Driver for SQL Server (`MSOLEDBSQL`) and Microsoft ODBC Driver 18 for SQL Server
- Python 3.10+ for Data Profiling, batch splitting, and Data Mining (`pandas`, `numpy`, `pyodbc`, `scikit-learn`, `mlxtend`, `matplotlib`)
- Power BI Desktop to open/refresh `bi/dashboards/HotelBooking_BI.pbip` or `.pbix`
- The Kaggle CSV (`hotel_bookings.csv`), placed locally in `data/raw/`

## Setup

1. Download `hotel_bookings.csv` from the [Kaggle dataset page](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand) and place it in `data/raw/`.

2. In SQL Server Management Studio (against `.\SQLEXPRESS`), execute the DDL scripts in order (`05_sp_etl_helpers.sql` is an optional T-SQL reference/fallback — Pure SSIS packages `00`–`04` do not depend on it):

   ```text
   sql/ddl/01_init_databases_and_schemas.sql
   sql/ddl/02_ddl_metadata.sql
   sql/ddl/03_ddl_staging.sql
   sql/ddl/04_ddl_dds_dw.sql
   # Optional reference stored procedures:
   # sql/procedures/05_sp_etl_helpers.sql
   ```

3. Install Python dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

## Run the 5-Stage BI Workflow

### Stage 1–3: Pure SSIS ETL Pipeline (`FULL` → `INCREMENTAL` + Metadata Audit & Auto Scheduler)

Generate the two simulated batches (`batch_01_initial_2015_2016.csv` with 78,703 rows and `batch_02_incremental_2017.csv` with 40,687 rows):

```powershell
python scripts/data_profiling.py --input data/raw/hotel_bookings.csv
python scripts/split_incremental_batches.py --input data/raw/hotel_bookings.csv --out-dir data/batches
```

Run `00_Master_Orchestrator.dtsx` (`01_Ingest_CSV_To_RawStaging` → `02_Validate_And_Clean_Staging` → `03_Load_DDS_Dimensions` → `04_Load_DDS_Fact`) via Visual Studio or `DTExec.exe`:

```powershell
$repo   = (Get-Location).Path
$dtexec = 'C:\Program Files\Microsoft SQL Server\160\DTS\Binn\DTExec.exe'
$ispac  = Join-Path $repo 'ssis\HotelBooking_ETL\bin\Development\HotelBooking_ETL.ispac'

# 1. FULL load (2015–2016)
& $dtexec /Proj $ispac /Pack '00_Master_Orchestrator.dtsx' `
  /SET '\Package.Variables[$Package::LoadType];FULL' `
  /SET ("\Package.Variables[`$Package::SourceFile];" + (Join-Path $repo 'data\batches\batch_01_initial_2015_2016.csv'))

# 2. INCREMENTAL load (2017) — or drop into data/incoming/ for automatic scheduled loading
& $dtexec /Proj $ispac /Pack '00_Master_Orchestrator.dtsx' `
  /SET '\Package.Variables[$Package::LoadType];INCREMENTAL' `
  /SET ("\Package.Variables[`$Package::SourceFile];" + (Join-Path $repo 'data\batches\batch_02_incremental_2017.csv'))
```

Manage the Windows Task Scheduler job (`HotelBooking_SSIS_AutoETL` — polls `data/incoming/*.csv`, runs `INCREMENTAL` SSIS, moves files to `data/archive/` or `data/failed/`):

```powershell
powershell -ExecutionPolicy Bypass -File ssis\scripts\manage_ssis_schedule.ps1 -Action Install -ScheduleType Demo -IntervalMinutes 1
powershell -ExecutionPolicy Bypass -File ssis\scripts\manage_ssis_schedule.ps1 -Action Enable   # or Disable / Status / RunNow
```

See [ssis/README.md](ssis/README.md) for full details.

### Stage 4–5a: Data Mining (CRISP-DM)

Run Classification (Logistic Regression, Decision Tree, Random Forest), Clustering (K-Means `K=4`), and Association Rules (FP-Growth) directly on `dw.Fact_Hotel_Booking` and persist results to 5 `[mining].*` tables in SQL Server:

```powershell
python mining/run_data_mining.py
```

See [mining/README.md](mining/README.md) for detailed metrics and visualizations.

### Stage 4–5b: Reporting, Dashboard & Tabular OLAP (Power BI Desktop + SQL OLAP)

Open `bi/dashboards/HotelBooking_BI.pbip` (or `bi/dashboards/HotelBooking_BI.pbix`) in Power BI Desktop. The Semantic Model (VertiPaq Tabular OLAP engine) connects directly to `HotelBooking_DW` (`dw` & `mining` schemas — 18 tables, 17 relationships, 6 hierarchies, 42 DAX measures) supporting Drill-down, Roll-up, Slice, Dice, Pivot, Drill-through, and live Gemini/DAX executive summary across 4 pure-business Vietnamese dashboard pages (`Q1`–`Q6`):

1. `1. Tổng quan & Chi nhánh` (`Q1`, `Q2`)
2. `2. Thị trường & Kênh bán` (`Q3`)
3. `3. Chẩn đoán Hủy & Lưu trú ngày` (`Q4`, `Q5`)
4. `4. Nhóm hành vi & Nguy cơ hủy` (`Q6`)

See [bi/README.md](bi/README.md) and [bi/dax_measures.md](bi/dax_measures.md). SQL Extension for OLAP queries (`ROLLUP`, `CUBE`, `GROUPING SETS`, `PIVOT`, Window Functions) are also available in [sql/olap/01_sql_olap_queries.sql](sql/olap/01_sql_olap_queries.sql).

### Generative AI Assistant (Streamlit + Gemini)

Copy `.env.example` to `.env`, set `GEMINI_API_KEY`, pre-generate grounded Gemini summaries into `dw.AI_Executive_Summary` (displayed directly on Power BI Page 1), and launch the interactive KPI Q&A web app:

```powershell
Copy-Item .env.example .env
python ai/generate_executive_summaries.py   # optional --offline for deterministic fallback test
streamlit run ai/app.py
```

See [ai/README.md](ai/README.md) for details.

## Verified End-to-End Results

| Stage / Component | Verified Result |
|---|---|
| **Stage 1: Staging (`[stg]`)** | `119,390` raw rows → `119,389` clean rows + `1` quarantined row (`ERR_NEGATIVE_ADR`, `adr = -6.38`) |
| **Stage 2: DDS (`[dw]`)** | `9` Dimensions (`Dim_Date` `2,191`, `Dim_Country` `178` enriched, `Dim_Agent_Company` `713`, `Dim_Booking_Profile` `49`, etc.) + `119,389` rows in `dw.Fact_Hotel_Booking` (`€25,996,324.21` actual revenue, `€16,727,237.12` lost revenue, `37.04%` cancellation rate) + `255,030` rows in `dw.Fact_Daily_Stay_Snapshot` (`€25,996,324.21` reconciled to the cent) |
| **Stage 3: SSIS & Metadata (`[meta]`)** | `5/5` packages built (`devenv` 0 errors) & verified (`DTExec 16.0`), `10` `SUCCESS` batch logs (`FULL` Batch 1 + `INCREMENTAL` Batch 2), Watermark `2017-08-31`, duplicate file guard (`50062`), standalone Dim/Fact re-run idempotency (`0` duplicates), and dirty-data quarantine rules verified |
| **Stage 4–5: Power BI Dashboard & Tabular OLAP** | `18` tables (incl. `AI_Executive_Summary`), `17` relationships (`1:*` Star/Galaxy, no M:M), `6` hierarchies, `42` DAX measures, `4` interactive pages (44 visuals with in-dashboard Gemini/DAX summary + Drill-down / Roll-up / Slice / Dice / Pivot / Drill-through) + `8/8` SQL OLAP queries passing |
| **Stage 5: Data Mining (`[mining]`)** | Random Forest ROC-AUC `0.9374` (`86.10%` accuracy), K-Means `K=4` customer segments, FP-Growth strong rules (`Lift 2.70`), `5` SQL tables persisted (`23,878/23,878` `booking_sk` matched to live DDS) |
