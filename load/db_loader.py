import sqlite3
import os
from utils.logging_utils import setup_logger
import pandas as pd

logger = setup_logger(__name__)

def init_schema(db_path: str, schema_file: str = "schema.sql"):
    """
    Initialize SQLite database schema from external .sql file.
    
    Args:
        db_path: Path to SQLite database file.
        schema_file: Path to the SQL file containing CREATE TABLE statements.
    """
    logger.info("Inside the init schema method to create the database objects...")
    if not os.path.exists(schema_file):
        raise FileNotFoundError(f"Schema file not found: {schema_file}")

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    with open(schema_file, "r", encoding="utf-8") as f:
        sql_script = f.read()

    cur.executescript(sql_script)
    conn.commit()
    conn.close()

def insert_source(db_path, source_name, description="", endpoint="", freq=""):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT OR IGNORE INTO sources (source_name, source_url, description)
            VALUES (?, ?, ?)
        """, (source_name, endpoint, description))
    except sqlite3.IntegrityError:
    # Ignore the error
        pass
    conn.commit()
    cur.execute("SELECT source_id FROM sources WHERE source_name=?", (source_name,))
    source_id = cur.fetchone()[0]
    conn.close()
    return source_id

def insert_exchange_rates(db_path, df):
    conn = sqlite3.connect(db_path)
    try:
        df.to_sql("exchange_rates", conn, if_exists="append", index=False)
    except sqlite3.IntegrityError:
    # Ignore the error
     pass
    conn.close()

def insert_stage_exchange_rates(db_path, df):
    conn = sqlite3.connect(db_path)
    try:
        df.to_sql("stage_exchange_rates", conn, if_exists="append", index=False)
    except sqlite3.IntegrityError:
    # Ignore the error
     pass
    conn.close()

def get_source_id(db_path: str, name: str):
    """Return source_id if source exists, else None."""
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("SELECT source_id FROM sources WHERE source_name = ?", (name,))
    row = cur.fetchone()
    conn.close()
    return row[0] if row else None

def get_exch_count(db_path: str, datefrmt: str):
    """Return source_id if source exists, else None."""
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("SELECT count(*) FROM exchange_rates WHERE rate_date = ?", (datefrmt,))
    row = cur.fetchone()
    conn.close()
    return row[0] if row else None

def insert_currencies(db_path, df):
    conn = sqlite3.connect(db_path)
    print("inserting currency codes:: %s",df)
    currencies_df = pd.DataFrame(
        [(curr, curr) for curr in df["currency_code"].unique()]
        + [("EUR", "Euro")],  #Adding EUR explicitly
        columns=["currency_code", "currency_name"]
    ).drop_duplicates(subset=["currency_code"])
    try:
        currencies_df.to_sql("currencies", conn, if_exists="append", index=False)
    except sqlite3.IntegrityError:
    # Ignore the error
        pass
    conn.close()