# fred

Utilities and Streamlit app for fetching and visualizing macroeconomic indicators from the Federal Reserve Economic Data (FRED) API.

## Features
- Fetch GDP, Unemployment Rate, CPI (Inflation Index), Federal Funds Rate, Federal Debt, Foreign Held Federal Debt, Trade Balance.
- Convert raw FRED JSON observations into tidy pandas DataFrames.
- Reusable indicator functions with consistent interface and optional date range filtering.
- Plotly line charts (single and multi-indicator).
- Streamlit dashboard with configurable date range, selectable indicators, optional raw data display, CSV download, and documentation section.

## Installation
Set your FRED API key in a `.env` file (auto-loaded) or environment:
```
# .env
FRED_API_KEY=your_key_here
```
If exporting directly:
```
export FRED_API_KEY=your_key_here
```

### Using uv (recommended)
Install uv if not already installed (macOS):
```
brew install uv   # or: curl -LsSf https://astral.sh/uv/install.sh | sh
```
Create / update a virtual environment and install in editable (dev) mode with dev extras:
```
uv venv .venv
source .venv/bin/activate
uv pip install -e '.[dev]'
```
Run the Streamlit app via uv:
```
uv run streamlit run fred/app.py
```
Run tests / lint (examples):
```
uv run pytest
uv run black --check .
uv run flake8
```
Add a new dependency (example plotly already included):
```
uv add numpy
```
(This updates the lock file automatically if present.)

### Using pip (alternative)
```
pip install -e .[dev]
streamlit run fred/app.py
```

## Package Structure
```
fred/
  __init__.py
  client.py          # API client
  indicators.py      # Indicator-specific fetch helpers
  visualization.py   # Plotly chart helpers
  app.py             # Streamlit dashboard
```

## Usage Example (Python)
```python
from fred import FredClient, get_gdp
client = FredClient()  # loads FRED_API_KEY from .env or environment
gdp_df = get_gdp(client, observation_start="2015-01-01")
print(gdp_df.head())
```

## Notes
- CPI series is an index; convert to YoY % change if needed: `cpi_df['value'].pct_change(12) * 100`.
- No business thresholds or interpretations are imposed.
- Extend by adding new series IDs to `SERIES` in `indicators.py` and creating a wrapper function.
