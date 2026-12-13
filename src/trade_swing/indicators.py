import pandas as pd

RSI_PERIOD = 14


def _rsi(close: pd.Series, period: int = RSI_PERIOD) -> pd.Series:
    """Wilder RSI: 100 with no losses in the average, 50 for a completely flat series."""
    delta = close.diff()
    smoothing = {"alpha": 1 / period, "adjust": False, "min_periods": period}
    gains = delta.clip(lower=0).ewm(**smoothing).mean()
    losses = (-delta.clip(upper=0)).ewm(**smoothing).mean()
    movement = gains + losses
    return (100 * gains / movement).mask(movement == 0, 50.0)


def add_indicators(data: pd.DataFrame) -> pd.DataFrame:
    """Add the indicators used by both horizons to an OHLCV frame."""
    frame = data.copy().sort_index()
    close = frame["Close"]
    frame["EMA20"] = close.ewm(span=20, adjust=False).mean()
    frame["SMA50"] = close.rolling(50).mean()
    frame["SMA200"] = close.rolling(200).mean()
    frame["VolumeSMA20"] = frame["Volume"].rolling(20).mean()
    frame["RSI14"] = _rsi(close)
    fast = close.ewm(span=12, adjust=False).mean()
    slow = close.ewm(span=26, adjust=False).mean()
    frame["MACD"] = fast - slow
    frame["MACDSignal"] = frame["MACD"].ewm(span=9, adjust=False).mean()
    true_range = pd.concat(
        [frame["High"] - frame["Low"], (frame["High"] - close.shift()).abs(),
         (frame["Low"] - close.shift()).abs()], axis=1
    ).max(axis=1)
    frame["ATR14"] = true_range.rolling(14).mean()
    return frame
