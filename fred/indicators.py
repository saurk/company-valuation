from typing import Optional
import pandas as pd
from .client import FredClient

# Mapping of indicator names to FRED series IDs
SERIES = {
    "gdp": "GDP",  # Quarterly, billions of chained 2017 dollars (real GDP) or nominal? Using GDP.
    "unemployment_rate": "UNRATE",  # Civilian Unemployment Rate
    "inflation_rate": "CPIAUCSL",  # CPI for All Urban Consumers: All Items in U.S. City Average (Index)
    "federal_funds_rate": "FEDFUNDS",  # Effective Federal Funds Rate
    "federal_debt": "GFDEBTN",  # Federal Debt: Total Public Debt
    "federal_debt_foreign": "FDHBFRBN",  # Federal Debt Held by Foreign and International Investors
    "trade_balance": "BOPGSTB",  # Balance on Goods and Services (Trade Balance)
}


def _series_to_dataframe(raw_json) -> pd.DataFrame:
    observations = raw_json.get("observations", [])
    df = pd.DataFrame(observations)
    if df.empty:
        return df
    df = df.rename(columns={"date": "date", "value": "value"})
    # FRED uses "." for missing values
    df = df[df["value"] != "."].copy()
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df["date"] = pd.to_datetime(df["date"])
    df = df.set_index("date").sort_index()
    return df


def fetch_indicator(client: FredClient, key: str, observation_start: Optional[str] = None, observation_end: Optional[str] = None) -> pd.DataFrame:
    series_id = SERIES[key]
    data = client.get_series(series_id, observation_start=observation_start, observation_end=observation_end)
    df = _series_to_dataframe(data)
    df.name = key
    return df


def get_gdp(client: FredClient, observation_start: Optional[str] = None, observation_end: Optional[str] = None) -> pd.DataFrame:
    return fetch_indicator(client, "gdp", observation_start, observation_end)


def get_unemployment_rate(client: FredClient, observation_start: Optional[str] = None, observation_end: Optional[str] = None) -> pd.DataFrame:
    return fetch_indicator(client, "unemployment_rate", observation_start, observation_end)


def get_inflation_rate(client: FredClient, observation_start: Optional[str] = None, observation_end: Optional[str] = None) -> pd.DataFrame:
    # CPI is an index; caller can compute YoY if desired
    return fetch_indicator(client, "inflation_rate", observation_start, observation_end)


def get_federal_funds_rate(client: FredClient, observation_start: Optional[str] = None, observation_end: Optional[str] = None) -> pd.DataFrame:
    return fetch_indicator(client, "federal_funds_rate", observation_start, observation_end)


def get_federal_debt(client: FredClient, observation_start: Optional[str] = None, observation_end: Optional[str] = None) -> pd.DataFrame:
    return fetch_indicator(client, "federal_debt", observation_start, observation_end)


def get_federal_debt_foreign(client: FredClient, observation_start: Optional[str] = None, observation_end: Optional[str] = None) -> pd.DataFrame:
    return fetch_indicator(client, "federal_debt_foreign", observation_start, observation_end)


def get_trade_balance(client: FredClient, observation_start: Optional[str] = None, observation_end: Optional[str] = None) -> pd.DataFrame:
    return fetch_indicator(client, "trade_balance", observation_start, observation_end)
