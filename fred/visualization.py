from typing import List, Optional
import pandas as pd
import plotly.graph_objects as go


COLOR_MAP = {
    "gdp": "#08519c",  # FRED-ish deep blue
    "unemployment_rate": "#ff7f0e",
    "inflation_rate": "#2ca02c",
    "federal_funds_rate": "#d62728",
    "federal_debt": "#756bb1",
    "federal_debt_foreign": "#8c564b",
    "trade_balance": "#17becf",
}

# Hard‑coded NBER recession periods (peak to trough) – extend as needed.
# Source: NBER (https://www.nber.org/research/data/us-business-cycle-expansions-and-contractions)
# Only keeping 1990+ for visual clarity and typical modern dashboards.
RECESSIONS = [
    ("1990-07-01", "1991-03-01"),
    ("2001-03-01", "2001-11-01"),
    ("2007-12-01", "2009-06-01"),
    ("2020-02-01", "2020-04-01"),
]


def _norm_key(name: str) -> str:
    return name.lower().replace("(", "").replace(")", "").replace("/", "_").replace(" ", "_")


def _apply_fred_style(fig: go.Figure, show_legend: bool = True):
    fig.update_layout(
        template="none",
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(family="Arial, Helvetica, sans-serif", size=12, color="#000"),
        margin=dict(l=60, r=30, t=55, b=45),
        hovermode="x unified",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            title=None,
            font=dict(size=11),
        ),
        showlegend=show_legend,
    )
    fig.update_xaxes(
        showgrid=False,
        showline=True,
        linecolor="#000",
        ticks="outside",
        tickcolor="#000",
        mirror=False,
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor="#e6e6e6",
        zeroline=False,
        showline=True,
        linecolor="#000",
        ticks="outside",
        tickcolor="#000",
    )
    return fig


def _add_recession_shading(fig: go.Figure, start: pd.Timestamp, end: pd.Timestamp):
    for rec_start, rec_end in RECESSIONS:
        rs = pd.to_datetime(rec_start)
        re = pd.to_datetime(rec_end)
        # Only add if overlaps visible window
        if re < start or rs > end:
            continue
        fig.add_vrect(
            x0=rs,
            x1=re,
            fillcolor="#d3d3d3",
            opacity=0.35,
            layer="below",
            line_width=0,
        )
    return fig


def line_chart(
    df: pd.DataFrame,
    title: str,
    yaxis_title: Optional[str] = None,
    show_recessions: bool = True,
    append_last_value_to_title: bool = True,
):
    fig = go.Figure()
    series_name = title
    color = COLOR_MAP.get(_norm_key(title), "#08519c")
    last_val = df["value"].dropna().iloc[-1] if not df.empty else None
    display_title = title
    if append_last_value_to_title and last_val is not None:
        display_title = f"{title} (Latest: {last_val:,.2f})"

    fig.add_trace(
        go.Scatter(
            x=df.index,
            y=df["value"],
            mode="lines",
            name=series_name,
            line=dict(color=color, width=2.25),
            hovertemplate="Date=%{x|%Y-%m-%d}<br>Value=%{y:,.2f}<extra></extra>",
        )
    )

    fig.update_layout(title=dict(text=display_title, x=0, xanchor="left"), yaxis_title=yaxis_title or "Value", xaxis_title="Date")
    _apply_fred_style(fig, show_legend=False)  # Legend often omitted for single series

    if show_recessions and len(df.index) > 0:
        _add_recession_shading(fig, df.index.min(), df.index.max())

    return fig


def multi_indicator_chart(
    dfs: List[pd.DataFrame],
    names: List[str],
    title: str,
    yaxis_title: Optional[str] = None,
    show_recessions: bool = True,
):
    fig = go.Figure()
    for df, name in zip(dfs, names):
        color = COLOR_MAP.get(_norm_key(name), None)
        fig.add_trace(
            go.Scatter(
                x=df.index,
                y=df["value"],
                mode="lines",
                name=name,
                line=dict(color=color, width=2),
                hovertemplate="%{x|%Y-%m-%d}<br>%{y:,.2f}<extra>" + name + "</extra>",
            )
        )

    fig.update_layout(
        title=dict(text=title, x=0, xanchor="left"),
        yaxis_title=yaxis_title or "Value",
        xaxis_title="Date",
    )

    _apply_fred_style(fig, show_legend=True)

    # Put latest values into legend names (optional FRED-like enhancement)
    for i, trace in enumerate(fig.data):
        df = dfs[i]
        if not df.empty:
            last_val = df["value"].dropna().iloc[-1]
            trace.name = f"{trace.name} ({last_val:,.2f})"

    if show_recessions and any(len(d.index) for d in dfs):
        # Use overall min/max
        all_idx = pd.Index([])
        for d in dfs:
            all_idx = all_idx.union(d.index)
        if len(all_idx):
            _add_recession_shading(fig, all_idx.min(), all_idx.max())

    return fig
