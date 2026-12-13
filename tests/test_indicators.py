import numpy as np
import pandas as pd
import pytest

from trade_swing.indicators import add_indicators


def ohlcv(close) -> pd.DataFrame:
    close = np.asarray(close, dtype=float)
    dates = pd.date_range("2025-01-01", periods=len(close), freq="B")
    return pd.DataFrame({"Open": close, "High": close + 1, "Low": close - 1, "Close": close, "Volume": 1000}, index=dates)


@pytest.mark.parametrize("close, expected", [
    (np.arange(30) + 100, 100),
    (200 - np.arange(30), 0),
    (np.full(30, 100), 50),
])
def test_rsi_is_defined_at_the_extremes(close, expected):
    assert add_indicators(ohlcv(close))["RSI14"].iloc[-1] == pytest.approx(expected)


def test_rsi_uses_wilder_smoothing():
    # 14 alternating moves, then one gain: Wilder weights the new move by 1/14.
    close = 100 + np.cumsum([0] + [1, -1] * 20 + [2])
    frame = add_indicators(ohlcv(close))
    before, after = frame["RSI14"].iloc[-2] / 100, frame["RSI14"].iloc[-1] / 100
    # Average gain + average loss is 1 before the final move.
    assert after == pytest.approx((before * 13 + 2) / (13 + 2))
