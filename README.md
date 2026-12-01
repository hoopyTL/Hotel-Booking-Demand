# Hotel Booking Demand — Business Intelligence and AI Mini Project

An end-to-end Business Intelligence project built on the [Hotel Booking Demand dataset](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand). The project uses SQL Server for the warehouse, SSIS for full and incremental ETL, dbt for BI models and data tests, Power BI for analysis, and Streamlit with Gemini for evidence-based KPI explanations.

## Architecture

```text
Kaggle CSV
   │
   ▼
SSIS master package: full/incremental load and orchestration
   │
   ▼
SQL Server: raw staging → validation/cleaning → dimensional warehouse
   │
   ▼
dbt: BI schema models and data quality tests
   ├── Power BI semantic model and dashboards
   └── Streamlit + Gemini KPI summaries
```

The SSIS project is the primary ETL workflow. Its master package coordinates the ingestion, staging validation, dimension loading, and fact loading packages. Run dbt after SSIS to build the reporting models in the `bi` schema.

## Repository layout

| Path | Contents |
|---|---|
| `ssis/HotelBooking_ETL/` | SSIS project and master/child ETL packages |
| `sql/` | SQL Server database setup, metadata and staging DDL, dimensional warehouse DDL, and stored procedures |
| `dbt/` | SQL Server profile, BI models, model documentation, and data tests |
| `bi/` | DAX measure definitions, dashboard specification, and Power BI theme |
| `ai/` | Streamlit application for KPI exploration and Gemini-generated explanations |
| `docs/` | Project brief and discovery/data-modeling report |
| `scripts/` | Dataset profiling and full/incremental batch preparation utilities |
| `data/` | Local dataset and generated batches; CSV files are excluded from Git |

## Prerequisites

- Windows with Visual Studio and SQL Server Data Tools (SSIS Projects extension)
- SQL Server 2017 or later; the SSIS packages default to a local `SQLEXPRESS` instance
- Microsoft OLE DB Driver for SQL Server and Microsoft ODBC Driver 18 for SQL Server
- Python 3.10 or later for the profiling scripts, dbt, and Streamlit application
- Power BI Desktop to create the `.pbix` deliverable
- A Gemini API key for AI-generated insights
- The Kaggle CSV, which is not included in this repository

## Setup

1. Download `hotel_bookings.csv` from the [Kaggle dataset page](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand) and place it in `data/raw/`.

2. Create `.env` from the example and configure SQL Server, dbt, and Gemini settings:

   ```powershell
   Copy-Item .env.example .env
   ```

   Keep `.env` private; it is excluded from Git. The SSIS project uses package parameters for its source file and OLE DB connection string, so configure those separately in the master package.

3. In SQL Server Management Studio, run these scripts in order, then populate the date dimension:

   ```text
   sql/ddl/01_init_databases_and_schemas.sql
   sql/ddl/02_ddl_metadata.sql
   sql/ddl/03_ddl_staging.sql
   sql/ddl/04_ddl_dds_dw.sql
   sql/procedures/05_sp_etl_helpers.sql
   ```

   ```sql
   EXEC dw.sp_populate_dim_date;
   ```

4. Install the Python dependencies from the repository root:

   ```powershell
   py -3.10 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt

   py -3.10 -m venv .venv-dbt
   .\.venv-dbt\Scripts\pip.exe install -r dbt\requirements.txt
   ```

## Run the SSIS pipeline

1. Open `ssis/HotelBooking_ETL/HotelBooking_ETL.dtproj` in Visual Studio.
2. Set the `SourceFile`, `LoadType`, and `SqlConnectionString` package parameters on `00_Master_Orchestrator.dtsx`. The checked-in source path is only a sample from another Windows machine; replace it with the path on your computer. Use `FULL` for a rebuild and `INCREMENTAL` for a new batch.
3. To simulate incremental loading, create the two sample batches from the repository root:

   ```powershell
   python scripts/data_profiling.py --input data/raw/hotel_bookings.csv
   python scripts/split_incremental_batches.py --input data/raw/hotel_bookings.csv --out-dir data/batches
   ```

   Run the master package once with `data/batches/batch_01_initial_2015_2016.csv` and `FULL`, then with `data/batches/batch_02_incremental_2017.csv` and `INCREMENTAL`.

The master package coordinates `01_Ingest_CSV_To_RawStaging`, `02_Validate_And_Clean_Staging`, `03_Load_DDS_Dimensions`, and `04_Load_DDS_Fact`. Batch status, row counts, and errors are written to SQL Server metadata tables.

## Build the dbt BI models

After the SSIS load succeeds, set the `DBT_*` variables from `.env` in the current PowerShell session, then run:

```powershell
\.venv-dbt\Scripts\dbt.exe debug --project-dir dbt --profiles-dir dbt
\.venv-dbt\Scripts\dbt.exe build --project-dir dbt --profiles-dir dbt
\.venv-dbt\Scripts\dbt.exe docs generate --project-dir dbt --profiles-dir dbt
```

The dbt project publishes dimension views and booking/nightly fact models to `HotelBooking_DW.bi`. Run `dbt build` to execute both the models and their configured tests.

## Power BI and AI

Connect Power BI to SQL Server schema `bi`. Use the relationships and two-page design in [`bi/dashboard_spec.md`](bi/dashboard_spec.md), and add the measures from [`bi/dax_measures.md`](bi/dax_measures.md). Use `Fact_Hotel_Booking` for booking-level measures and `Fact_Daily_Stay_Snapshot` for occupied room nights and allocated revenue.

Once the BI schema is populated and `.env` contains `HOTELBOOKING_SQLALCHEMY_URL` and `GEMINI_API_KEY`, start the Streamlit app from the repository root:

```powershell
streamlit run ai/app.py
```

The app runs fixed, parameterized warehouse queries and sends aggregated KPIs and monthly trends to Gemini. It does not generate SQL from user questions or send raw booking rows. Set `BI_SCHEMA=dw` to read the dimensional tables directly instead of the dbt models in `bi`.

## Submission status

The repository contains the ETL project, SQL warehouse scripts, dbt models/tests, DAX measures, dashboard design, and AI application. The final submission still needs a successful run with the actual dataset, the finished Power BI `.pbix`, a results-based project report in PDF, and a demo video.
