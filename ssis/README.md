# SSIS ETL Project

`HotelBooking_ETL` is the project's primary ETL workflow. The master package coordinates source ingestion, staging validation, dimensional loading, and fact loading. SQL Server stores the batch history, data quality results, watermark, staging data, and dimensional warehouse.

## Packages

| Package | Responsibility |
|---|---|
| `00_Master_Orchestrator.dtsx` | Validates the load type/source file, handles full-load reset, and runs the child packages in sequence |
| `01_Ingest_CSV_To_RawStaging.dtsx` | Reads the configured CSV and writes its rows to `stg.hotel_bookings_raw` |
| `02_Validate_And_Clean_Staging.dtsx` | Calls `stg.sp_clean_and_validate_staging` and records accepted/rejected counts |
| `03_Load_DDS_Dimensions.dtsx` | Loads or updates the warehouse dimensions from clean staging |
| `04_Load_DDS_Fact.dtsx` | Loads booking and nightly-stay facts and advances the watermark |

## Configure and run

1. Run the SQL files listed in the root [README](../README.md), including `05_sp_etl_helpers.sql`, and populate `dw.Dim_Date`.
2. Open `HotelBooking_ETL/HotelBooking_ETL.dtproj` in Visual Studio with SQL Server Data Tools and the SSIS Projects extension installed.
3. In `00_Master_Orchestrator.dtsx`, set these package parameters for your machine:
   - `SourceFile`: full path to the CSV batch. The checked-in default points to a different Windows user's desktop and must be changed.
   - `LoadType`: `FULL` or `INCREMENTAL`.
   - `SqlConnectionString`: SQL Server instance and database connection string.
4. Run `00_Master_Orchestrator.dtsx`. It passes the run settings to the child packages and records the outcome in `meta.etl_batch_log`.

For the sample incremental-load demonstration, run `scripts/split_incremental_batches.py` from the repository root. Load `data/batches/batch_01_initial_2015_2016.csv` with `FULL`, then load `data/batches/batch_02_incremental_2017.csv` with `INCREMENTAL`. The same incremental source file is blocked after a successful load.

## After the SSIS run

Run `dbt build` from the repository root to publish the reporting models in schema `bi` and execute dbt tests. Power BI connects to `bi`; the AI app can use `bi` or the underlying `dw` schema.

## Environment notes

- The package defaults use `.\SQLEXPRESS`, Windows Integrated Security, and the `HotelBooking_DW` database. Update `SqlConnectionString` if your SQL Server instance differs.
- The flat-file connection uses the `SourceFile` parameter. Keep the CSV column order and headers consistent with the 32-column source schema.
- SSIS packages require Windows and Visual Studio/SSDT; SQL scripts and dbt models are maintained separately in the repository.
