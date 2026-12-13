import pandas as pd


def seeded_ewm(series: pd.Series, period: int, alpha: float) -> pd.Series:
    """Exponential average seeded with the simple average of the first `period` values.

    This is the convention used by most charting platforms. Values before the seed are NaN.
    """
    values = series.dropna()
    if len(values) < period:
        return pd.Series(float("nan"), index=series.index)
    seeded = values.iloc[period - 1:].astype(float)
    seeded.iloc[0] = values.iloc[:period].mean()
    return seeded.ewm(alpha=alpha, adjust=False).mean().reindex(series.index)


def wilder(series: pd.Series, period: int) -> pd.Series:
    return seeded_ewm(series, period, alpha=1 / period)
