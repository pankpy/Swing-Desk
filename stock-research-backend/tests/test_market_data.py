from datetime import datetime
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import pandas as pd
import pytest
from curl_cffi.requests.exceptions import HTTPError
from yfinance.exceptions import YFTzMissingError

from app.core.config import IST
from app.market_data.provider import MarketDataError, SymbolNotFoundError
from app.market_data.yfinance_provider import YFinanceProvider, clean_bars


def bars(*dates) -> pd.DataFrame:
    return pd.DataFrame(1.0, index=pd.to_datetime(list(dates)), columns=["Open", "High", "Low", "Close", "Volume"])


def test_todays_bar_is_excluded_until_the_session_is_final():
    raw = bars("2026-03-02", "2026-03-03")

    during, warnings = clean_bars(raw, datetime(2026, 3, 3, 11, 0, tzinfo=IST))
    after, _ = clean_bars(raw, datetime(2026, 3, 3, 16, 0, tzinfo=IST))

    assert len(during) == 1 and "not final" in warnings[0]
    assert len(after) == 2


def test_dropped_and_stale_bars_are_disclosed():
    raw = bars("2026-03-02", "2026-03-03")
    raw.iloc[-1, 3] = np.nan

    cleaned, warnings = clean_bars(raw, datetime(2026, 3, 20, 16, 0, tzinfo=IST))

    assert len(cleaned) == 1
    assert "incomplete" in warnings[0] and "stale" in warnings[1]


@pytest.mark.parametrize("failure, expected", [
    (YFTzMissingError("NOPE.NS"), SymbolNotFoundError),
    (ConnectionError("offline"), MarketDataError),
    (HTTPError("HTTP Error 404", response=SimpleNamespace(status_code=404)), SymbolNotFoundError),
    (HTTPError("HTTP Error 500", response=SimpleNamespace(status_code=500)), MarketDataError),
])
def test_unknown_symbol_and_outage_are_told_apart(failure, expected):
    with patch("yfinance.Ticker.history", side_effect=failure), pytest.raises(expected):
        YFinanceProvider().daily_history("NOPE")
