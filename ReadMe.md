# FX Rates Data Ingestion and Quality Checks

This project ingests historical foreign exchange rates into a SQLite database and performs data quality checks using Great Expectations.

---

## Prerequisites

- Python 3.12.x installed on your system
- SQLite installed and its path added to the system environment variables

---

## Setting Up Python Environment

1. Create a Python virtual environment and activate it:

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

2. Install required Python packages:
pip install -r requirements.txt


3. Setting Up Great Expectations

3.1. Initialize the Great Expectations environment:

great_expectations init

3.2. Configure the datasource in great_expectations.yml:
datasources: 
  my_sqlite_datasource:
    class_name: Datasource
    execution_engine:
      class_name: PandasExecutionEngine
    data_connectors:
      default_runtime_data_connector_name:
        class_name: RuntimeDataConnector
        batch_identifiers:
          - default_identifier_name


4. atabase Setup

4.1. Connect to the SQLite database:
sqlite3 fx_rates.db

4.2. Verify the database tables and content:
-- View historical exchange rates
SELECT * FROM exchange_rates LIMIT 10;

-- Check sources and currencies
SELECT * FROM sources;
SELECT * FROM currencies;

-- Check today's exchange rates ingestion
SELECT count(*) FROM exchange_rates WHERE DATE(rate_date) = DATE('now');

--check stage exchange rates ingestion
SELECT count(*) FROM stage_exchange_rates ;

5. Data Quality Checks

Review Great Expectations validation reports to ensure data quality.

Check logs for any warnings or exceptions during the process.

Verify data ingestion by inspecting the SQLite tables.


Project: FX Exchange Rates ETL & Data Quality
Project Overview:

This project is designed to extract, transform, and load (ETL) foreign exchange rates from multiple sources (e.g., ECB and external APIs) into a structured fact table in a database (SQLite or any SQL DB). The system includes robust data quality checks using Great Expectations 1.6.3 to ensure data reliability and correctness.

Key objectives:

Ingest exchange rates from external APIs and ECB historical files.

Storing all the exchange rates data into stage table.

Normalize data into a consistent format for analytics.

Validate data quality using automated rules.

Filter and store valid data into a database.

Maintain historical data integrity using date filters and primary key uniqueness.








