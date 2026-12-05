"""
Explore the FRED API before building ADF pipelines on it.
Answers: what fields come back, how much data, what missing values look like,
and whether we can request only new data (for incremental loads).
"""
import os

import requests
from dotenv import load_dotenv

load_dotenv()  # reads the .env file into environment variables
API_KEY = os.getenv("FRED_API_KEY")
BASE_URL = "https://api.stlouisfed.org/fred"

SERIES = [
    "DEXINUS",          # target: INR per USD
    "DGS10", "DGS2", "FEDFUNDS",   # US interest rates
    "CPIAUCSL",         # US inflation
    "DCOILBRENTEU",     # Brent crude oil
    "DTWEXBGS",         # broad US dollar index
    "VIXCLS",           # global risk sentiment
    "INDCPIALLMINMEI",  # India CPI (candidate - verifying)
    "IRSTCI01INM156N",  # India interest rate (candidate - verifying)
]

if not API_KEY:
    raise SystemExit("FRED_API_KEY not found. Check your .env file.")


def fred_get(endpoint, **params):
    """Call a FRED endpoint and return the JSON response."""
    params.update({"api_key": API_KEY, "file_type": "json"})
    response = requests.get(f"{BASE_URL}/{endpoint}", params=params, timeout=30)
    response.raise_for_status()  # stop with an error if the call failed
    return response.json()


def explore_series(series_id):
    # 1. Metadata: what is this series?
    info = fred_get("series", series_id=series_id)["seriess"][0]

    # 2. The actual data points
    data = fred_get("series/observations", series_id=series_id)
    observations = data["observations"]
    missing = [o for o in observations if o["value"] == "."]

    print(f"\n=== {series_id}: {info['title']} ===")
    print(f"Frequency     : {info['frequency']}")
    print(f"Units         : {info['units']}")
    print(f"Last updated  : {info['last_updated']}")
    print(f"Total rows    : {data['count']}")
    print(f"First row     : {observations[0]}")
    print(f"Latest row    : {observations[-1]}")
    print(f"Missing ('.') : {len(missing)} rows")


def test_incremental(series_id, start_date):
    """Can we ask for only recent data? (Key question for incremental loads.)"""
    data = fred_get("series/observations", series_id=series_id,
                    observation_start=start_date)
    print(f"\n=== Incremental test: {series_id} since {start_date} ===")
    print(f"Rows returned : {data['count']}")


if __name__ == "__main__":
    for s in SERIES:
        try:
            explore_series(s)
        except requests.HTTPError as e:
            print(f"\n=== {s}: NOT AVAILABLE (HTTP {e.response.status_code}) ===")
    test_incremental("DGS10", "2026-11-01")