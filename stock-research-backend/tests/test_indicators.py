import numpy as np
import pandas as pd
import pytest

from app.indicators.adx import adx
from app.indicators.atr import atr
from app.indicators.macd import macd
from app.indicators.moving_average import ema
from app.indicators.rsi import rsi


def ohlcv(close, spread=1.0) -> pd.DataFrame:
    close = np.asarray(close, dtype=float)
    dates = pd.date_range("2025-01-01", periods=len(close), freq="B")
    return pd.DataFrame(
        {"Open": close, "High": close + spread, "Low": close - spread, "Close": close, "Volume": 1000}, index=dates
    )


def random_bars(length=300) -> pd.DataFrame:
    return ohlcv(100 + np.random.default_rng(7).normal(0, 1, length).cumsum())


def test_rsi_matches_published_wilder_example():
    # Worked example published by StockCharts for Wilder's 14-period RSI.
    close = pd.Series([
        44.34, 44.09, 44.15, 43.61, 44.33, 44.83, 45.10, 45.42, 45.84, 46.08,
        45.89, 46.03, 45.61, 46.28, 46.28, 46.00, 46.03, 46.41, 46.22, 45.64,
    ])

    values = rsi(close)

    assert values.iloc[:14].isna().all()
    assert values.iloc[14:].tolist() == pytest.approx([70.53, 66.32, 66.55, 69.41, 66.36, 57.97], abs=0.1)


@pytest.mark.parametrize("close, expected", [
    (np.arange(30) + 100, 100), (200 - np.arange(30), 0), (np.full(30, 100), 50),
])
def test_rsi_is_defined_at_the_extremes(close, expected):
    assert rsi(pd.Series(close, dtype=float)).iloc[-1] == pytest.approx(expected)


def test_ema_is_seeded_with_the_simple_average():
    values = ema(pd.Series([1.0, 2, 3, 4, 5]), 3)

    assert values.iloc[:2].isna().all()
    assert values.iloc[2:].tolist() == [2.0, 3.0, 4.0]


def test_macd_is_zero_for_a_flat_series():
    assert macd(pd.Series(np.full(60, 10.0))).iloc[-1].tolist() == [0, 0, 0]


def test_atr_equals_a_constant_daily_range():
    assert atr(ohlcv(np.full(40, 100), spread=2)).iloc[-1] == pytest.approx(4)


def test_adx_reports_a_steady_uptrend_as_strong_and_bullish():
    last = adx(ohlcv(np.arange(60) + 100)).iloc[-1]

    assert last["adx"] == pytest.approx(100)
    assert last["plus_di"] > last["minus_di"] == 0


@pytest.mark.parametrize("indicator", [
    lambda bars: rsi(bars["Close"]),
    lambda bars: ema(bars["Close"], 50),
    lambda bars: macd(bars["Close"]),
    atr,
    adx,
])
def test_no_look_ahead(indicator):
    bars = random_bars()

    # A value for a date must not change when later bars arrive.
    past = indicator(bars.iloc[:250])

    pd.testing.assert_frame_equal(pd.DataFrame(past), pd.DataFrame(indicator(bars).iloc[:250]))
