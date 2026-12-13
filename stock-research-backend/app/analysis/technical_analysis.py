import pandas as pd

from app.indicators.adx import adx
from app.indicators.atr import atr
from app.indicators.macd import macd
from app.indicators.moving_average import ema, sma
from app.indicators.rsi import rsi


def latest_indicators(bars: pd.DataFrame) -> dict[str, float | None]:
    """Indicator values on the latest bar; None where there is not enough history."""
    close = bars["Close"]
    macd_frame = macd(close)
    adx_frame = adx(bars)
    series = {
        "ema_20": ema(close, 20),
        "ema_50": ema(close, 50),
        "ema_200": ema(close, 200),
        "rsi_14": rsi(close),
        "macd": macd_frame["macd"],
        "macd_signal": macd_frame["signal"],
        "macd_histogram": macd_frame["histogram"],
        "atr_14": atr(bars),
        "adx_14": adx_frame["adx"],
        "plus_di_14": adx_frame["plus_di"],
        "minus_di_14": adx_frame["minus_di"],
        "volume_sma_20": sma(bars["Volume"], 20),
    }
    # Always the last bar: an older value must never stand in for the current one.
    return {name: None if pd.isna(values.iloc[-1]) else round(float(values.iloc[-1]), 4) for name, values in series.items()}
