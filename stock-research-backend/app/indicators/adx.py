import pandas as pd

from app.indicators.atr import true_range
from app.indicators.smoothing import wilder


def adx(bars: pd.DataFrame, period: int = 14) -> pd.DataFrame:
    """Wilder's ADX with the +DI and -DI lines. ADX measures trend strength, not direction."""
    up = bars["High"].diff()
    down = -bars["Low"].diff()
    plus_dm = up.where((up > down) & (up > 0), 0.0).where(up.notna())
    minus_dm = down.where((down > up) & (down > 0), 0.0).where(down.notna())
    # The first bar has no directional movement, so leave its range out too.
    average_range = wilder(true_range(bars).where(up.notna()), period)

    plus_di = (100 * wilder(plus_dm, period) / average_range).mask(average_range == 0, 0.0)
    minus_di = (100 * wilder(minus_dm, period) / average_range).mask(average_range == 0, 0.0)
    total = plus_di + minus_di
    dx = (100 * (plus_di - minus_di).abs() / total).mask(total == 0, 0.0)
    return pd.DataFrame({"adx": wilder(dx, period), "plus_di": plus_di, "minus_di": minus_di})
