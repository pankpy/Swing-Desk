import numpy as np
import pandas as pd

from trade_swing.data_provider import MarketDataProvider
from trade_swing.models import Signal
from trade_swing.scanner import SwingScanner


def test_scan_many_preserves_schema_when_no_histories_are_loaded():
    results = SwingScanner().scan_many({})

    assert "short_score" in results.columns
    assert "positional_score" in results.columns


def test_demo_history_scans_to_a_valid_signal():
    result = SwingScanner().scan("RELIANCE", MarketDataProvider._demo_history("RELIANCE"))

    assert result.signal in (Signal.STRONG, Signal.WATCH, Signal.SKIP)
    assert 0 <= result.short_score <= result.short_max_score
    assert result.price is not None


def test_short_history_returns_error_instead_of_crashing():
    history = MarketDataProvider._demo_history("TCS").tail(219)

    result = SwingScanner().scan("TOO_SHORT", history)

    assert result.signal == Signal.ERROR
    assert "220" in result.reason


def test_steady_rally_reports_the_latest_bar():
    close = 100 + np.sin(np.arange(300)) * 2
    close[-20:] = 110 + np.arange(20)
    dates = pd.date_range("2025-01-01", periods=300, freq="B")
    history = pd.DataFrame({"Open": close, "High": close + 1, "Low": close - 1, "Close": close, "Volume": 1000}, index=dates)

    result = SwingScanner().scan("RALLY", history)

    assert result.price == close[-1]
    assert result.as_of == f"{dates[-1]:%Y-%m-%d}"


def test_unusable_latest_bar_is_an_error_not_an_older_price():
    history = MarketDataProvider._demo_history("INFY")
    history.loc[history.index[-1], "Close"] = np.nan

    result = SwingScanner().scan("INFY", history)

    assert result.signal == Signal.ERROR
    assert result.price is None
