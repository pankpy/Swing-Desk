import pandas as pd

from app.indicators.smoothing import wilder


def true_range(bars: pd.DataFrame) -> pd.Series:
    previous_close = bars["Close"].shift()
    return pd.concat(
        [bars["High"] - bars["Low"], (bars["High"] - previous_close).abs(), (bars["Low"] - previous_close).abs()],
        axis=1,
    ).max(axis=1)


def atr(bars: pd.DataFrame, period: int = 14) -> pd.Series:
    return wilder(true_range(bars), period)
