import pandas as pd

from app.indicators.smoothing import wilder


def rsi(close: pd.Series, period: int = 14) -> pd.Series:
    """Wilder RSI: 100 with no losses in the average, 50 for a completely flat series."""
    delta = close.diff()
    gains = wilder(delta.clip(lower=0), period)
    losses = wilder(-delta.clip(upper=0), period)
    movement = gains + losses
    return (100 * gains / movement).mask(movement == 0, 50.0)
