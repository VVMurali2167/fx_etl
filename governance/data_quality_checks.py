import logging
import sqlite3
import pandas as pd
from datetime import datetime
import great_expectations as ge
from great_expectations.core.batch import RuntimeBatchRequest
from config import HISTORICAL_START_DATE, BASE_CURRENCY, DB_PATH, STAGE_TABLE_NAME
from utils.logging_utils import setup_logger

logger = logging.getLogger(__name__)

class DataQualityChecker:

    @staticmethod
    def validate_exchange_rates(source_id):
        """
        Fetch data from SQLite, run Great Expectations in-memory validation,
        log errors, and continue ETL without raising exceptions.
        """

        # --- Step 1: Connect to SQLite and read data ---
        conn = sqlite3.connect(DB_PATH)
        
        df = pd.read_sql_query(f"SELECT * FROM {STAGE_TABLE_NAME} where source_id={source_id}", conn)
        conn.close()
        logger.info("Fetched %d rows from SQLite table '%s'", len(df), STAGE_TABLE_NAME)

        # --- Step 2: Get a GE DataContext ---
        context = ge.get_context()

        # --- Step 3: Create a temporary suite ---
        suite_name = "temp_suite"
        suite = context.create_expectation_suite(suite_name, overwrite_existing=True)

        # --- Step 4: Define a runtime batch request ---
        batch_request = RuntimeBatchRequest(
            datasource_name="my_sqlite_datasource",  # must be configured in GE project
            data_connector_name="default_runtime_data_connector_name",
            data_asset_name="ecb_rates_asset",
            runtime_parameters={"batch_data": df},
            batch_identifiers={"default_identifier_name": "ecb_rates_batch"},
        )

        # --- Step 5: Get a Validator ---
        validator = context.get_validator(
            batch_request=batch_request,
            expectation_suite_name=suite_name
        )

        # --- Step 6: Add expectations ---
        try:
            # Column names
            validator.expect_table_columns_to_match_set(
                column_set=["source_id", "base_currency", "target_currency", "rate", "rate_date"]
            )

            # Not null checks
            for col in ["source_id", "base_currency", "target_currency", "rate", "rate_date"]:
                validator.expect_column_values_to_not_be_null(col)

            # Base currency
            validator.expect_column_values_to_equal("base_currency", BASE_CURRENCY)

            # Target currency length
            validator.expect_column_value_lengths_to_be_between("target_currency", 3, 3)

            # Rates positive
            validator.expect_column_values_to_be_between("rate", min_value=0, strictly=True)

            # Date checks
            validator.expect_column_values_to_match_strftime_format("rate_date", "%Y-%m-%d")
            validator.expect_column_values_to_be_between(
                "rate_date", min_value=HISTORICAL_START_DATE.strftime("%Y-%m-%d")
            )

            # Primary key uniqueness
            validator.expect_compound_columns_to_be_unique(
                ["source_id", "base_currency", "target_currency", "rate_date"]
            )

        except Exception as e:
            logger.error("Error adding expectations: %s", e)

        # --- Step 7: Run validation ---
        results = validator.validate()

        # --- Step 8: Log summary ---
        logger.info("=== Data Quality Report ===")
        pass_count = 0
        fail_count = 0

        for r in results["results"]:
            col = r["expectation_config"]["kwargs"].get("column", "TABLE")
            exp = r["expectation_config"]["expectation_type"]
            success = r["success"]
            if success:
                pass_count += 1
            else:
                fail_count += 1
            logger.info("%s: %s -> %s", col, exp, "✅ PASS" if success else "❌ FAIL")

        logger.info("Total Passed: %d | Total Failed: %d", pass_count, fail_count)
        #print("Total Passed: %d | Total Failed: %d", pass_count, fail_count)
        # --- Step 9: Return the DataFrame for ETL ---
        return fail_count


if __name__ == "__main__":
    
    qtyCheck = DataQualityChecker()
    df = qtyCheck.validate_exchange_rates()
