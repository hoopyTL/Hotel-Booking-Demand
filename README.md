# Hotel Booking Demand — Business Intelligence, OLAP, Data Mining & AI Project

An end-to-end Business Intelligence platform built on the [Hotel Booking Demand dataset](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand) (119,390 hotel bookings across Resort Hotel and City Hotel, July 2015 – August 2017). The project integrates **SQL Server** (Staging, 3NF NDS, Star/Galaxy DDS, Metadata Audit, Mining), **Pure SSIS Data Flow** (6 packages + Windows Task Scheduler automation), **SSAS Multidimensional OLAP** (MOLAP Cube + 14 MDX + 8 SQL OLAP), **Power BI Desktop** (`.pbip` + `.pbix`, 4 pure-business pages aligned to `Q1`–`Q6`, 40 DAX measures), **Data Mining** (Classification, Clustering, FP-Growth Association Rules), **dbt** reporting models, and **Streamlit + Gemini** KPI explanations.

## Architecture

```text
Kaggle CSV (119,390 rows × 32 cols: FULL 2015–2016 & INCREMENTAL 2017)
   │
   ▼
Pure SSIS Data Flow (6 Packages: 00 → 05) + Windows Task Scheduler Auto-ETL
   │
   ▼
SQL Server (HotelBooking_DW):
   [stg] Raw / Clean / Error Quarantine
      ──► [nds] 3NF Normalized Data Store (10 Entities + nds.Booking)
      ──► [dw]  DDS Star / Galaxy Schema (9 Dimensions + 2 Facts)
      ──► [meta] Batch Audit, Data Quality Log & Watermark
   │
   ├──► Power BI Desktop (.pbip / .pbix — 17 Tables, 40 DAX, 6 Hierarchies, 4 Pages)
   ├──► SSAS Multidimensional MOLAP Cube (HotelBooking_OLAP — 14 MDX + 8 SQL OLAP)
   ├──► Python Data Mining (Random Forest, K-Means, FP-Growth ──► [mining].*)
   └──► dbt BI Models + Streamlit & Gemini KPI App (ai/app.py)
```

## Repository layout

| Path | Contents |
|---|---|
| `ssis/HotelBooking_ETL/` | Pure SSIS Data Flow project (`00_Master_Orchestrator`, `01_Ingest_CSV_To_RawStaging`, `02_Validate_And_Clean_Staging`, `03_Load_NDS`, `04_Load_DDS_Dimensions`, `05_Load_DDS_Fact`) |
| `ssis/scripts/` | Automated incremental runner (`run_scheduled_ssis.ps1`) and Windows Task Scheduler manager (`manage_ssis_schedule.ps1`) with automatic SSAS `ProcessFull` |
| `sql/` | SQL Server DDL (`meta`, `stg`, `nds`, `dw`), helper stored procedures, and 8 SQL Extension for OLAP queries (`sql/olap/`) |
| `ssas/` | SSAS Multidimensional MOLAP Cube deployment (`deploy_ssas_cube.ps1`), XMLA definition (`HotelBooking_OLAP.xmla`), 14 MDX queries, and execution results |
| `bi/` | Completed Power BI Project (`HotelBooking_BI.pbip`) & packaged report (`HotelBooking_BI.pbix`), 4 pure-business Vietnamese dashboard pages (`Q1`–`Q6`), 40 DAX measures, dashboard spec, and theme |
| `mining/` | CRISP-DM Python Data Mining (`run_data_mining.py`: Classification, K-Means Clustering, FP-Growth Rules), 4 visual outputs (`mining/outputs/`), and 5 `[mining].*` SQL tables |
| `dbt/` | Optional dbt SQL Server profile, BI schema models, documentation, and automated tests |
| `ai/` | Streamlit application (`ai/app.py`) for KPI exploration and Gemini-generated explanations |
| `docs/` | Discovery & dimensional modeling report (`phase1_discovery_and_modeling.md`) |
| `scripts/` | Dataset profiling (`data_profiling.py`) and FULL/INCREMENTAL batch splitter (`split_incremental_batches.py`) |
| `data/` | Local CSV source and batch folders (`raw/`, `batches/`, `incoming/`, `archive/`, `failed/`; CSVs excluded from Git) |

## Prerequisites

- Windows with Visual Studio / SQL Server Data Tools (SSIS Projects extension) and `DTExec.exe` (SQL Server 2022 Integration Services 16.0)
- SQL Server (`.\SQLEXPRESS`) and SQL Server Analysis Services Multidimensional (`.\SSAS`)
- Microsoft OLE DB Driver for SQL Server (`MSOLEDBSQL`) and Microsoft ODBC Driver 18 for SQL Server
- Python 3.10+ for profiling, Data Mining (`scikit-learn`, `mlxtend`, `pyodbc`), dbt, and Streamlit
- Power BI Desktop to open/refresh `bi/dashboards/HotelBooking_BI.pbip` or `.pbix`
- A Gemini API key in `.env` for the AI Streamlit app
- The Kaggle CSV (`hotel_bookings.csv`), placed locally in `data/raw/`

## Setup

1. Download `hotel_bookings.csv` from the [Kaggle dataset page](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand) and place it in `data/raw/`.

2. Create `.env` from the template and configure SQL Server, dbt, and Gemini settings:

   ```powershell
   Copy-Item .env.example .env
   ```

3. In SQL Server Management Studio (against `.\SQLEXPRESS`), execute the DDL & helper scripts in order:

   ```text
   sql/ddl/01_init_databases_and_schemas.sql
   sql/ddl/02_ddl_metadata.sql
   sql/ddl/03_ddl_staging.sql
   sql/ddl/03b_ddl_nds.sql
   sql/ddl/04_ddl_dds_dw.sql
   sql/procedures/05_sp_etl_helpers.sql
   ```

4. Install Python dependencies:

   ```powershell
   py -3.10 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt

   # Optional dbt environment
   py -3.10 -m venv .venv-dbt
   .\.venv-dbt\Scripts\pip.exe install -r dbt\requirements.txt
   ```

## Run the ETL, OLAP, Mining, Power BI & AI Workflows

### 1. Pure SSIS ETL Pipeline (`FULL` → `INCREMENTAL` + Auto Scheduler)

Generate the two simulated batches (`batch_01_initial_2015_2016.csv` with 78,703 rows and `batch_02_incremental_2017.csv` with 40,687 rows):

```powershell
python scripts/data_profiling.py --input data/raw/hotel_bookings.csv
python scripts/split_incremental_batches.py --input data/raw/hotel_bookings.csv --out-dir data/batches
```

Run `00_Master_Orchestrator.dtsx` (which orchestrates `01_Ingest_CSV_To_RawStaging` → `02_Validate_And_Clean_Staging` → `03_Load_NDS` → `04_Load_DDS_Dimensions` → `05_Load_DDS_Fact`) via Visual Studio or `DTExec.exe`:

```powershell
$dtexec = 'C:\Program Files\Microsoft SQL Server\160\DTS\Binn\DTExec.exe'
$ispac  = '.\ssis\HotelBooking_ETL\bin\Development\HotelBooking_ETL.ispac'

# 1. FULL load (2015–2016)
& $dtexec /Proj $ispac /Pack '00_Master_Orchestrator.dtsx' `
  /SET '\Package.Variables[$Package::LoadType];FULL' `
  /SET '\Package.Variables[$Package::SourceFile];C:\Users\ADMIN\Desktop\Hotel-Booking-Demand\data\batches\batch_01_initial_2015_2016.csv'

# 2. INCREMENTAL load (2017) — or drop into data/incoming/ for automatic scheduled loading
& $dtexec /Proj $ispac /Pack '00_Master_Orchestrator.dtsx' `
  /SET '\Package.Variables[$Package::LoadType];INCREMENTAL' `
  /SET '\Package.Variables[$Package::SourceFile];C:\Users\ADMIN\Desktop\Hotel-Booking-Demand\data\batches\batch_02_incremental_2017.csv'
```

Manage the Windows Task Scheduler job (`HotelBooking_SSIS_AutoETL` — polls `data/incoming/*.csv`, runs `INCREMENTAL` SSIS, moves files to `data/archive/` or `data/failed/`, and triggers SSAS `ProcessFull`):

```powershell
powershell -ExecutionPolicy Bypass -File ssis\scripts\manage_ssis_schedule.ps1 -Action Install -ScheduleType Demo -IntervalMinutes 1
powershell -ExecutionPolicy Bypass -File ssis\scripts\manage_ssis_schedule.ps1 -Action Enable   # or Disable / Status / RunNow
```

See [ssis/README.md](ssis/README.md) for full details.

### 2. SSAS Multidimensional OLAP Cube & MDX / SQL OLAP

Deploy and process the MOLAP cube `HotelBooking_OLAP` on `.\SSAS` and execute all 14 MDX queries:

```powershell
powershell -ExecutionPolicy Bypass -File ssas\scripts\deploy_ssas_cube.ps1
powershell -ExecutionPolicy Bypass -File ssas\scripts\run_mdx_queries.ps1
```

SQL OLAP queries (`ROLLUP`, `DRILL-DOWN`, `GROUPING SETS`, `CUBE`, `SLICE`, `DICE`, `PIVOT`, Window Functions) are located in [sql/olap/01_sql_olap_queries.sql](sql/olap/01_sql_olap_queries.sql). See [ssas/README.md](ssas/README.md) for SSMS / Excel PivotTable demo steps.

### 3. Data Mining (CRISP-DM)

Run Classification (Logistic Regression, Decision Tree, Random Forest), Clustering (K-Means `K=4`), and Association Rules (FP-Growth) directly on `dw.Fact_Hotel_Booking` and persist results to 5 `[mining].*` tables in SQL Server:

```powershell
python mining/run_data_mining.py
```

See [mining/README.md](mining/README.md) for detailed metrics and visualizations.

### 4. Power BI Desktop

Open `bi/dashboards/HotelBooking_BI.pbip` (or `bi/dashboards/HotelBooking_BI.pbix`) in Power BI Desktop. The model connects directly to `HotelBooking_DW` (`dw` & `mining` schemas — 17 tables, 17 relationships, 6 hierarchies, 40 DAX measures) with 4 interactive pure-business Vietnamese dashboard pages aligned 1-to-1 to the 6 Business Questions (`Q1`–`Q6`):

1. `1. Tổng quan & Chi nhánh` (`Q1`, `Q2`)
2. `2. Thị trường & Kênh bán` (`Q3`)
3. `3. Chẩn đoán Hủy & Lưu trú ngày` (`Q4`, `Q5`)
4. `4. Nhóm hành vi & Nguy cơ hủy` (`Q6`)

See [bi/README.md](bi/README.md) and [bi/dax_measures.md](bi/dax_measures.md).

### 5. Optional dbt Models & Streamlit + Gemini AI App

```powershell
# Optional: build dbt reporting views in schema [bi]
\.venv-dbt\Scripts\dbt.exe build --project-dir dbt --profiles-dir dbt

# Launch Streamlit + Gemini KPI summary app (set BI_SCHEMA=dw to read [dw] directly)
streamlit run ai/app.py
```

## Verified End-to-End Results

| Layer / Component | Verified Result |
|---|---|
| **Staging (`[stg]`)** | `119,390` raw rows → `119,389` clean rows + `1` quarantined row (`ERR_NEGATIVE_ADR`, `adr = -6.38`) |
| **NDS 3NF (`[nds]`)** | `10` normalized entity tables + `119,389` rows in `nds.Booking` (`11` 3NF FKs) |
| **DDS (`[dw]`)** | `9` Dimensions + `119,389` rows in `dw.Fact_Hotel_Booking` (`€25,996,324.21` actual revenue, `€16,727,237.12` lost revenue, `37.04%` cancellation rate) + `255,030` rows in `dw.Fact_Daily_Stay_Snapshot` |
| **SSIS & Metadata (`[meta]`)** | `6/6` packages validated (`DTExec 16.0`), `12` `SUCCESS` batch logs (`FULL` + `INCREMENTAL`), Watermark `2017-08-31`, duplicate file guard (`50062`) verified |
| **SSAS OLAP (`.\SSAS`)** | `HotelBooking_OLAP` MOLAP Cube (`ProcessFull` OK), `14/14` MDX & `8/8` SQL OLAP passing (`100%` reconciled) |
| **Data Mining (`[mining]`)** | Random Forest ROC-AUC `0.9354` (`85.85%` accuracy), K-Means `K=4` customer segments, FP-Growth strong rules (`Lift 2.70`), `5` SQL tables persisted |
