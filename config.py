import os

DB_PATH = os.getenv("FX_DB_PATH", "fx_rates.db") #SQLIte Dabase
FX_API_KEY = os.getenv("FX_API_KEY", "0050f2acdc06d3b38ffa0be498b6eb00")  #Exchange Rates API Key
BASE_CURRENCY = os.getenv("BASE_CURRENCY", "EUR") # Default base currency
MAX_RETRIES = int(os.getenv("MAX_RETRIES", 3))  # Default to 3 if not set
HISTORICAL_START_DATE = os.getenv("HISTORICAL_START_DATE", "2025-01-01") # Default historic start date as 1st Jan 2025
HISTORICAL_MARKER_FILE = os.getenv("HISTORICAL_MARKER_FILE", "historical_loaded.marker") #Not to run the historic data daily
ECB_BASE_URL = os.getenv("ECB_BASE_URL", "https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html")
API_V1_BASE_URL = os.getenv("API_V1_BASE_URL","https://api.exchangeratesapi.io/v1")
STAGE_TABLE_NAME = os.getenv("STAGE_TABLE_NAME","stage_exchange_rates")
API_SOURCE_NAME = os.getenv("API_SOURCE_NAME","ExchangeRatesAPI")
ECB_SOURCE_NAME = os.getenv("ECB_SOURCE_NAME","ECB")
API_BASE_URL = os.getenv("API_BASE_URL","https://api.exchangeratesapi.io")