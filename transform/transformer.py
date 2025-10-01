import pandas as pd
from utils.logging_utils import setup_logger
from governance.data_quality_checks import DataQualityChecker
from config import HISTORICAL_START_DATE, BASE_CURRENCY

logger = setup_logger(__name__)

def normalize_api(api_payload, source_id):
    """
    Normalize API payload into a fact table DataFrame.
    Includes data quality validation and filtering.
    """
    rows = []
    date = api_payload["date"]
    base = api_payload["base"]

    for code, rate in api_payload["rates"].items():
        rows.append({
            "source_id": source_id,
            "base_currency": base,
            "target_currency": code,
            "rate": rate,
            "rate_date": date
        })

    fact_df = pd.DataFrame(rows)
    logger.info("normalize_api: Created DataFrame with %d rows", len(fact_df))

    # --- Run data quality checks Report---
    failedCount = DataQualityChecker.validate_exchange_rates(source_id)
    if failedCount > 1:
        logger.warning("Data Quality validation failed for API data. Check logs.")

    # --- Filter invalid rows ---
    fact_df = filter_exchange_rates(fact_df, HISTORICAL_START_DATE)

    return fact_df


def normalize_ecb(df, source_id, startDate):
    """
    Normalize ECB DataFrame into a fact table DataFrame.
    Includes data quality validation and filtering.
    """
    rows = []
    for _, row in df.iterrows():
        rows.append({
            "source_id": source_id,
            "base_currency": "EUR",
            "target_currency": row.get("target_currency"),
            "rate": row.get("Rate"),
            "rate_date": row["Date"]
        })

    fact_df = pd.DataFrame(rows)
    logger.info("normalize_ecb: Created DataFrame with %d rows", len(fact_df))

    # --- Run data quality checks Report---
    failedCount = DataQualityChecker.validate_exchange_rates(source_id)
    if failedCount > 1:
        logger.warning("Data Quality validation failed for ECB data. Check logs.")

    # --- Filter invalid rows ---
    fact_df = filter_exchange_rates(fact_df, startDate)

    return fact_df


def normalize_ecb_currency_codes(df):
    rows = []
    for _, row in df.iterrows():
        rows.append({
            "currency_code": row.get("Currency_Code"),
            "currency_name": row.get("Currency_Descr")
        })
    return pd.DataFrame(rows)


def normalize_api_currency_codes(api_payload):
    rows = []
    for code, rate in api_payload["rates"].items():
        rows.append({
            "currency_code": code,
            "currency_name": "default"
        })
    return pd.DataFrame(rows)


def filter_exchange_rates(fact_df: pd.DataFrame, startDate: str) -> pd.DataFrame:
    """
    Apply filters to the exchange rates DataFrame:
      1. Remove null or empty rates
      2. Keep only rows with rate_date > startDate
    """
    # --- Remove null/empty rates ---
    before_count = len(fact_df)
    fact_df = fact_df.dropna(subset=["rate"])
    fact_df = fact_df[fact_df["rate"] != ""]
    after_count = len(fact_df)
    logger.info(
        "Rate Filter: Removed %d invalid rows, kept %d valid rows",
        before_count - after_count, after_count
    )

    # --- Filter by startDate ---
    before_count = after_count
    fact_df = fact_df[pd.to_datetime(fact_df["rate_date"]) > pd.to_datetime(startDate)]
    after_count = len(fact_df)
    logger.info(
        "Date Filter: Removed %d invalid rows, kept %d valid rows",
        before_count - after_count, after_count
    )

    logger.info("Final dataset contains %d rows", after_count)
    return fact_df

def stage_ecb(df, source_id, startDate):
    """
    Normalize ECB DataFrame into a fact table DataFrame.
    Includes data quality validation and filtering.
    """
    rows = []
    for _, row in df.iterrows():
        rows.append({
            "source_id": source_id,
            "base_currency": "EUR",
            "target_currency": row.get("target_currency"),
            "rate": row.get("Rate"),
            "rate_date": row["Date"]
        })

    fact_df = pd.DataFrame(rows)
    logger.info("stage_ecb: Created DataFrame with %d rows", len(fact_df))

    return fact_df

def stage_api(api_payload, source_id):
    """
    Normalize API payload into a fact table DataFrame.
    Includes data quality validation and filtering.
    """
    rows = []
    date = api_payload["date"]
    base = api_payload["base"]

    for code, rate in api_payload["rates"].items():
        rows.append({
            "source_id": source_id,
            "base_currency": base,
            "target_currency": code,
            "rate": rate,
            "rate_date": date
        })

    fact_df = pd.DataFrame(rows)
    logger.info("stage_api: Created DataFrame with %d rows", len(fact_df))

    return fact_df
