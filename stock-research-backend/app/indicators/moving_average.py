import pandas as pd

from app.indicators.smoothing import seeded_ewm


def sma(close: pd.Series, period: int) -> pd.Series:
    return close.rolling(period).mean()


def ema(close: pd.Series, period: int) -> pd.Series:
    return seeded_ewm(close, period, alpha=2 / (period + 1))
