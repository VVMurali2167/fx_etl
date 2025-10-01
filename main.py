import os
from extract.ecb_rates import fetch_ecb_historical_zip,get_ecb_daily_rates
from extract.exchangerates_api import fetch_timeseries_rates,fetch_latest_rates
from transform.transformer import *
from load.db_loader import *
from config import DB_PATH, HISTORICAL_START_DATE, HISTORICAL_MARKER_FILE, BASE_CURRENCY
from utils.logging_utils import setup_logger
from datetime import datetime, timedelta
import sqlite3

logger = setup_logger(__name__)

def historical_etl(api_source_id, ecb_source_id):
    yesterday = (datetime.today() - timedelta(days=1)).strftime("%Y-%m-%d")
    logger.info(f"Starting historical ETL from {HISTORICAL_START_DATE} to {yesterday}")
    
    # ExchangeRatesAPI historical
    #Since we don't have permissions to get the historical data it is commented
    #to get the historical data we should pay
    #api_hist_payload = fetch_timeseries_rates(HISTORICAL_START_DATE, yesterday)
    
    #staore all extracted data in staging database i.e. stage_exchange_rates
    #df_api_stage = stage_api(api_hist_payload, api_source_id)
    #insert_stage_exchange_rates(DB_PATH, df_api_stage)

    #normalize the raw data and store the validated data in exchange_rates database 
    #df_api_hist = normalize_api(api_hist_payload, api_source_id)
    #insert_exchange_rates(DB_PATH, df_api_hist)

    # ECB historical
    ecb_hist_df = fetch_ecb_historical_zip()
    
    #logger.info("Historical ECB data : %s", ecb_hist_df)
    #staore all extracted data in staging database i.e. stage_exchange_rates
    df_ecb_stage = stage_ecb(ecb_hist_df, ecb_source_id, HISTORICAL_START_DATE)
    insert_stage_exchange_rates(DB_PATH, df_ecb_stage)

    #normalize the raw data and store the validated data in exchange_rates database 
    df_ecb_hist = normalize_ecb(ecb_hist_df, ecb_source_id, HISTORICAL_START_DATE)
    #logger.info("Normalize Historical ECB data : %s", df_ecb_hist)
    insert_exchange_rates(DB_PATH, df_ecb_hist)

    # Create marker file to identify historic data is loaded or not
    #marker file exists means it is loaded
    with open(HISTORICAL_MARKER_FILE, "w") as f:
        f.write("loaded")
    logger.info("Historical ETL completed and marker file created.")
    logger.info("Historical data loaded successfully till date: %s", yesterday)

def daily_etl(api_source_id, ecb_source_id):
    logger.info("Fetching today's API FX rates")
    api_today_payload = fetch_latest_rates()

    #staore all extracted data in staging database i.e. stage_exchange_rates
    df_api_stage = stage_api(api_today_payload, api_source_id)
    insert_stage_exchange_rates(DB_PATH, df_api_stage)

    #normalize the raw data and store the validated data in exchange_rates database
    df_api_today = normalize_api(api_today_payload, api_source_id)
    insert_exchange_rates(DB_PATH, df_api_today)
    logger.info("Daily ETL of Exchange Rates API completed successfully!, on date: %s", datetime.today())

    logger.info("Fetching today's ECB FX rates")
    ecb_today_payload = get_ecb_daily_rates()
   
    #staore all extracted data in staging database i.e. stage_exchange_rates
    df_ecb_stage = stage_ecb(ecb_today_payload, ecb_source_id, HISTORICAL_START_DATE)
    insert_exchange_rates(DB_PATH, df_ecb_stage)

    #normalize the raw data and store the validated data in exchange_rates database
    df_ecb_today = normalize_ecb(ecb_today_payload, ecb_source_id, HISTORICAL_START_DATE)
    insert_exchange_rates(DB_PATH, df_ecb_today)
    logger.info("Daily ETL of ECB completed successfully!, on date: %s", datetime.today())

def db_tables_exist(db_path: str, tables: list) -> bool:
    """
    Check if all tables in the list exist in the SQLite database.
    """
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
    existing_tables = {row[0] for row in cur.fetchall()}
    conn.close()
    return all(table in existing_tables for table in tables)

def load_currencies(db_path: str):
    atoday_api_payload = fetch_latest_rates()
    currency_codes = normalize_api_currency_codes(atoday_api_payload)
    logger.info("currency_codes dataframe:: %s", currency_codes)
    insert_currencies(db_path, currency_codes)
    logger.info("Loading Currencies completed successfully!")

if __name__ == "__main__":
    logger.info("Initializing database schema")
    todayDate = datetime.today().strftime("%Y-%m-%d")
    
    # Check if database tables exist, if not initialize schema
    required_tables = ["sources", "currencies", "exchange_rates", "stage_exchange_rates"]
    if not os.path.exists(DB_PATH) or not db_tables_exist(DB_PATH, required_tables):
        logger.info("Database or tables not found. Initializing schema.")
        init_schema(DB_PATH, schema_file="sql/schema.sql")
        load_currencies(DB_PATH)
    else:
        logger.info("Database and tables already exist. Skipping schema initialization.")

    # Ensure sources exist (insert only if missing)
    api_source_id = get_source_id(DB_PATH, "ExchangeRatesAPI")
    if not api_source_id:
        api_source_id = insert_source(
            DB_PATH, "ExchangeRatesAPI", "Public API", "https://api.exchangeratesapi.io"
        )
        logger.info("Inserted ExchangeRatesAPI source into DB %s", api_source_id)

    ecb_source_id = get_source_id(DB_PATH, "ECB")
    if not ecb_source_id:
        ecb_source_id = insert_source(
            DB_PATH, "ECB", "European Central Bank", "https://www.ecb.europa.eu"
        )
        logger.info("Inserted ECB source into DB %s", ecb_source_id)

    # Run historical ETL only if marker file not exists
    if not os.path.exists(HISTORICAL_MARKER_FILE):
        historical_etl(api_source_id, ecb_source_id)
    else:
        logger.info("Historical data already loaded. Skipping historical ETL.")

    # Daily Exchange Rates ETL (can create the scheduler)
    rowsExisting = get_exch_count(DB_PATH,todayDate)
    logger.info("Currently %s exchange rates rows are Exists for the Date %s", rowsExisting, todayDate)
    daily_etl(api_source_id, ecb_source_id)
    rowsExisting = get_exch_count(DB_PATH,todayDate)
    logger.info("Post ETL, %s exchange rates rows are Exists for the Date %s", rowsExisting, todayDate)
    
