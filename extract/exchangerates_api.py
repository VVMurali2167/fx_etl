import requests
from config import FX_API_KEY, BASE_CURRENCY
from utils.logging_utils import setup_logger
from utils.retry_utils import retry
from datetime import datetime
from config import *

logger = setup_logger(__name__)


@retry()
def fetch_latest_rates():
    """Fetch latest exchange rates from the API."""
    url = f"{API_V1_BASE_URL}/latest"
    params = {"access_key": FX_API_KEY, "base": BASE_CURRENCY}
    logger.info(f"Fetching latest rates from {url}")
    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    return resp.json()


@retry()
def fetch_historical_rates(date_str):
    """Fetch historical rates for a specific date (YYYY-MM-DD)."""
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        raise ValueError("Invalid date format. Use YYYY-MM-DD.")

    url = f"{API_V1_BASE_URL}/{date_str}"
    params = {"access_key": FX_API_KEY, "base": BASE_CURRENCY}
    logger.info(f"Fetching historical rates for {date_str} from {url}")
    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    return resp.json()


@retry()
def fetch_timeseries_rates(start_date, end_date):
    """Fetch time series rates between two dates (YYYY-MM-DD)."""
    try:
        datetime.strptime(start_date, "%Y-%m-%d")
        datetime.strptime(end_date, "%Y-%m-%d")
    except ValueError:
        raise ValueError("Invalid date format. Use YYYY-MM-DD.")

    if start_date > end_date:
        raise ValueError("Start date must be earlier than or equal to end date.")

    url = f"{API_V1_BASE_URL}/timeseries"
    params = {
        "access_key": FX_API_KEY,
        "base": BASE_CURRENCY,
        "start_date": start_date,
        "end_date": end_date
    }
    logger.info(f"Fetching time series rates from {start_date} to {end_date}")
    logger.info("","")
    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    return resp.json()
