from datetime import datetime
import zipfile
import io
from utils.logging_utils import setup_logger
from utils.retry_utils import retry
import requests
from bs4 import BeautifulSoup
import pandas as pd
from config import *
logger = setup_logger(__name__)


@retry()
def get_ecb_daily_rates():
    """Fetch latest ECB daily FX rates."""
    logger.info(f"Fetching ECB daily rates from {ECB_BASE_URL}")
    resp = requests.get(ECB_BASE_URL, timeout=10)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    h3 = soup.find("h3")
    date_text = h3.get_text(strip=True) if h3 else None
    formatted_date = datetime.strptime(date_text, "%d %B %Y").strftime("%Y-%m-%d")

    table = soup.find("table")
    rows = []
    if table:
        for tr in table.find_all("tr"):
            cols = [td.get_text(strip=True) for td in tr.find_all("td")]
            if cols:
                rows.append(cols)

    df = pd.DataFrame(rows, columns=["Currency_Code", "Currency_Descr", "Rate", "Inverse"])
    df = df.drop(columns=["Inverse"])
    df["Rate"] = pd.to_numeric(df["Rate"].str.replace(",", ""), errors="coerce")
    df.insert(0, "Date", formatted_date)
    df["base_currency"] = BASE_CURRENCY
    df["target_currency"] = df["Currency_Code"]
    return df


@retry()
def fetch_ecb_historical_zip():
    """Fetch historical ECB rates from eurofxref-hist.zip and convert to long format."""
    resp = requests.get(ECB_BASE_URL, timeout=10)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    zip_link = None
    for a_tag in soup.find_all("a", href=True):
        if "eurofxref-hist.zip" in a_tag["href"]:
            zip_link = a_tag["href"]
            break
    if not zip_link:
        raise ValueError("eurofxref-hist.zip link not found on ECB page.")

    if not zip_link.startswith("http"):
        zip_link = "https://www.ecb.europa.eu" + zip_link

    zip_resp = requests.get(zip_link, timeout=10)
    zip_resp.raise_for_status()

    with zipfile.ZipFile(io.BytesIO(zip_resp.content)) as z:
        csv_filename = z.namelist()[0]
        with z.open(csv_filename) as f:
            df = pd.read_csv(f)

    # Convert wide to long
    df_long = df.melt(id_vars=["Date"], var_name="Field", value_name="Value")
    df_long["base_currency"] = BASE_CURRENCY
    df_long["Date"] = pd.to_datetime(df_long["Date"]).dt.strftime("%Y-%m-%d")
    df_long["Rate"] = pd.to_numeric(df_long["Value"], errors="coerce")
    df_long["target_currency"] = df_long["Field"]
    df_long = df_long[["Date", "base_currency", "target_currency", "Rate"]]
    #logger.info("Original ECB Historical Dataset:: %s", df_long)
    return df_long
