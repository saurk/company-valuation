"""fred package: Fetch and visualize macroeconomic indicators from FRED."""

from .client import FredClient
from .indicators import (
    get_gdp,
    get_unemployment_rate,
    get_inflation_rate,
    get_federal_funds_rate,
    get_federal_debt,
    get_federal_debt_foreign,
    get_trade_balance,
)

__all__ = [
    "FredClient",
    "get_gdp",
    "get_unemployment_rate",
    "get_inflation_rate",
    "get_federal_funds_rate",
    "get_federal_debt",
    "get_federal_debt_foreign",
    "get_trade_balance",
]
