import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent / "src"))

from trade_swing.config import DEFAULT_CONFIG
from trade_swing.data_provider import MarketDataProvider, parse_symbols
from trade_swing.llm import TradeBriefingService
from trade_swing.logging_config import configure_logging
from trade_swing.scanner import SwingScanner
from trade_swing.ui.components import apply_styles, price_chart, signal_board, summary_metrics


@st.cache_data(ttl=DEFAULT_CONFIG.cache_ttl_seconds, max_entries=500, show_spinner=False)
def load_history(symbol: str) -> pd.DataFrame:
    histories, _ = MarketDataProvider().fetch([symbol])
    if symbol not in histories:
        # Raising keeps failures out of the cache, so the next scan retries them.
        raise LookupError(symbol)
    return histories[symbol]


def run(symbols: list[str]) -> None:
    histories, not_found = {}, []
    for symbol in symbols:
        try:
            histories[symbol] = load_history(symbol)
        except LookupError:
            not_found.append(symbol)
    st.session_state.results = SwingScanner().scan_many(histories, not_found)
    st.session_state.histories = histories


configure_logging()
st.set_page_config(page_title="NSE Swing Desk", page_icon="S", layout="wide", initial_sidebar_state="expanded")
apply_styles()

st.markdown('<div class="eyebrow">NSE / SYSTEMATIC SWING RESEARCH</div>', unsafe_allow_html=True)
st.title("Swing Desk")
st.caption("A repeatable daily scan for 1-5 day trades and 1-3 month positions.")

with st.sidebar:
    st.markdown("### Scan controls")
    symbols_text = st.text_area("NSE symbols", "RELIANCE, TCS, INFY, HDFCBANK")
    run_scan = st.button("Run scan", type="primary", width="stretch")
    st.divider()
    st.markdown("**Rules**")
    st.caption("EMA20 / SMA50 / SMA200\n\nRSI14 / MACD 12,26,9\n\nVolume vs 20-day average\n\nATR14 volatility context")

if run_scan or "results" not in st.session_state:
    with st.spinner("Reading the market..."):
        run(parse_symbols(symbols_text))

results: pd.DataFrame = st.session_state.results
valid = results[results.signal.isin(["STRONG", "WATCH", "SKIP"])]
summary_metrics(results, valid.iloc[0].symbol if not valid.empty else "-")

st.markdown("## Signal board")
signal_board(results)

if not valid.empty:
    selected = st.selectbox("Inspect a symbol", valid.symbol.tolist(), index=0)
    price_chart(selected, st.session_state.histories[selected])
    if st.button("Generate AI desk brief"):
        service = TradeBriefingService(DEFAULT_CONFIG.groq_api_key, DEFAULT_CONFIG.groq_model)
        st.info(service.explain(results.head(8).to_dict("records")))

st.caption("Research tool only. Signals use completed daily bars and are rule-based screening outputs, not investment advice. Validate liquidity, news, levels, and risk before acting.")
