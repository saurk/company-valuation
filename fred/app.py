import os
from typing import Optional
import streamlit as st
import pandas as pd
from fred.client import FredClient
from fred import indicators
from fred import visualization

INDICATOR_FUNCTIONS = {
    # Reordered so Federal Funds Rate appears first, followed by Trade Balance
    "Federal Funds Rate": indicators.get_federal_funds_rate,
    "Trade Balance": indicators.get_trade_balance,
    "GDP": indicators.get_gdp,
    "Unemployment Rate": indicators.get_unemployment_rate,
    "Inflation (CPI Index)": indicators.get_inflation_rate,
    "Federal Debt": indicators.get_federal_debt,
    "Federal Debt (Foreign Held)": indicators.get_federal_debt_foreign,
}


def load_indicator(name: str, client: FredClient, start: Optional[str], end: Optional[str]) -> Optional[pd.DataFrame]:
    func = INDICATOR_FUNCTIONS[name]
    try:
        return func(client, observation_start=start, observation_end=end)
    except Exception as e:
        st.error(f"Failed to load {name}: {e}")
        return None


def main():
    st.title("Federal Reserve Bank St Louis Macroeconomic Indicators")
    st.write("Interactive dashboard for selected macroeconomic indicators fetched from FRED.")

    api_key = os.getenv("FRED_API_KEY")
    # Allow runtime entry if not provided
    if not api_key:
        st.sidebar.warning("FRED_API_KEY not set in environment.")
        entered = st.sidebar.text_input("Enter FRED API Key", type="password")
        if entered:
            api_key = entered.strip()
    if not api_key:
        st.info("Provide a FRED API key in the sidebar to load data.")
        return  # Avoid blank page while keeping header rendered
    # Log (stdout) a minimal debug line without exposing full key
    try:
        print(f"[app] Using FRED_API_KEY length={len(api_key)}")
    except Exception:
        pass

    client = FredClient(api_key=api_key)

    st.sidebar.header("Configuration")
    start_date = st.sidebar.date_input("Start Date", value=pd.to_datetime("2000-01-01"))
    end_date = st.sidebar.date_input("End Date", value=pd.to_datetime("today"))

    selected = st.sidebar.multiselect("Select Indicators", list(INDICATOR_FUNCTIONS.keys()), default=list(INDICATOR_FUNCTIONS.keys()))

    show_raw = st.sidebar.checkbox("Show Raw Data", value=True)
    download = st.sidebar.checkbox("Enable Download", value=True)

    for name in selected:
        df = load_indicator(name, client, start_date.isoformat(), end_date.isoformat())
        if df is None or df.empty:
            st.info(f"No data for {name} in selected range.")
            continue
        fig = visualization.line_chart(df, title=name)
        st.plotly_chart(fig, use_container_width=True)

        if show_raw:
            st.write(df.tail())
        if download:
            csv = df.to_csv().encode('utf-8')
            st.download_button(
                label=f"Download {name} CSV",
                data=csv,
                file_name=f"{name.replace(' ', '_').lower()}.csv",
                mime="text/csv",
            )

    st.header("Documentation")
    st.write("""This dashboard retrieves data from the Federal Reserve Economic Data (FRED) API.
Each indicator is displayed as a time series. Adjust the date range in the sidebar to analyze different periods.
Interpretation is left to the user; no thresholds or business rules are applied.
""")


if __name__ == "__main__":
    main()
