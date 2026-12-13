"""The rule-based swing scores from Swing Desk. Python calculates; nothing here uses an LLM."""

import pandas as pd

from app.indicators.atr import atr
from app.indicators.macd import macd
from app.indicators.moving_average import ema, sma
from app.indicators.rsi import rsi

SHORT_MAX = 9
POSITIONAL_MAX = 10
MIN_BARS = 220


def score(bars: pd.DataFrame) -> dict:
    """Score the latest bar. Raises ValueError when it cannot be scored."""
    if len(bars) < MIN_BARS:
        raise ValueError(f"needs {MIN_BARS} daily bars, got {len(bars)}")
    close = bars["Close"]
    macd_frame = macd(close)
    frame = pd.DataFrame({
        "close": close, "volume": bars["Volume"],
        "ema20": ema(close, 20), "sma50": sma(close, 50), "sma200": sma(close, 200),
        "volume_sma20": sma(bars["Volume"], 20), "rsi": rsi(close),
        "macd": macd_frame["macd"], "macd_signal": macd_frame["signal"], "atr": atr(bars),
        "prior_high": close.rolling(20).max().shift(1),
    })
    row, previous = frame.iloc[-1], frame.iloc[-2]
    # Never fall back to an older bar: that would report a stale price as current.
    missing = [name for name in frame.columns if pd.isna(row[name])]
    if missing:
        raise ValueError(f"latest bar is missing: {', '.join(missing)}")

    short_score = int(sum([
        row.close > row.ema20, row.ema20 > row.sma50, row.sma50 > row.sma200,
        row.rsi > 50, row.rsi > 60, row.macd > row.macd_signal,
        row.macd > 0, row.volume > row.volume_sma20, row.close > previous.close,
    ]))
    positional_score = int(sum([
        row.close > row.ema20, row.ema20 > row.sma50, row.sma50 > row.sma200,
        row.sma50 > previous.sma50, row.rsi > 50, row.macd > row.macd_signal,
        row.macd > 0, row.volume > row.volume_sma20,
        row.close > row.prior_high, row.atr / row.close > 0.01,
    ]))
    if short_score >= 7:
        signal, reason = "STRONG", "Trend, momentum and participation align"
    elif short_score >= 5:
        signal, reason = "WATCH", "Partial alignment; confirm price action"
    else:
        signal, reason = "SKIP", "Trend or momentum confirmation is missing"

    return {
        "signal": signal, "reason": reason,
        "short_score": short_score, "positional_score": positional_score,
        "price": round(float(row.close), 2),
        "change_pct": float((row.close / previous.close - 1) * 100),
        "rsi": float(row.rsi), "atr_pct": float(row.atr / row.close * 100),
        "volume_ratio": float(row.volume / row.volume_sma20) if row.volume_sma20 else None,
    }
