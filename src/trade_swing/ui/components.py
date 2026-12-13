from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

STYLESHEET = Path(__file__).with_name("styles.css")

COLUMNS = {
    "symbol": "Symbol", "signal": "Signal", "short_score": "1-5 day /9",
    "positional_score": "1-3 month /10", "price": "Price", "change_pct": "Day %", "rsi": "RSI",
    "atr_pct": "ATR %", "volume_ratio": "Vol x", "as_of": "As of", "reason": "Read",
}
FORMATS = {"Price": "₹{:,.2f}", "Day %": "{:+.2f}%", "RSI": "{:.1f}", "ATR %": "{:.2f}%", "Vol x": "{:.2f}x"}


def apply_styles() -> None:
    st.html(STYLESHEET)


def summary_metrics(results: pd.DataFrame, top_symbol: str) -> None:
    values = {
        "Strong setups": int((results.signal == "STRONG").sum()),
        "Watchlist": int((results.signal == "WATCH").sum()),
        "Stocks scanned": len(results),
        "Top ranked": top_symbol,
    }
    for column, (label, value) in zip(st.columns(len(values)), values.items()):
        column.markdown(
            f'<div class="metric"><div class="metric-label">{label}</div><div class="metric-value">{value}</div></div>',
            unsafe_allow_html=True,
        )


def signal_board(results: pd.DataFrame) -> None:
    display = results[list(COLUMNS)].rename(columns=COLUMNS)
    st.dataframe(display.style.format(FORMATS, na_rep="-"), width="stretch", hide_index=True)


def price_chart(symbol: str, history: pd.DataFrame) -> None:
    chart = go.Figure(go.Candlestick(
        x=history.index, open=history.Open, high=history.High,
        low=history.Low, close=history.Close, name=symbol,
    ))
    chart.update_layout(height=430, template="simple_white", margin=dict(l=10, r=10, t=20, b=10), xaxis_rangeslider_visible=False)
    st.plotly_chart(chart, width="stretch")
