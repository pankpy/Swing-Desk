import logging
from datetime import datetime

import pandas as pd
import yfinance as yf
from yfinance.exceptions import YFTickerMissingError

from app.core.config import IST, settings
from app.market_data.provider import DailyHistory, MarketDataError, SymbolNotFoundError

LOGGER = logging.getLogger(__name__)
COLUMNS = ["Open", "High", "Low", "Close", "Volume"]

# By default yfinance logs errors and returns an empty frame, which hides outages.
yf.config.debug.hide_exceptions = False


def clean_bars(raw: pd.DataFrame, now: datetime) -> tuple[pd.DataFrame, list[str]]:
    """Keep only complete, final daily bars and say what was left out."""
    warnings: list[str] = []
    now = now.astimezone(IST)
    bars = raw[COLUMNS].sort_index()

    if not bars.empty and bars.index[-1].date() == now.date() and now.time() < settings.session_final_at:
        bars = bars.iloc[:-1]
        warnings.append("Today's session is not final, so its bar is excluded.")

    complete = bars.dropna()
    if not bars.empty and (complete.empty or complete.index[-1] != bars.index[-1]):
        warnings.append(f"The bar for {bars.index[-1]:%Y-%m-%d} is incomplete and is excluded.")

    if not complete.empty and (now.date() - complete.index[-1].date()).days > settings.stale_after_days:
        warnings.append(f"Data may be stale: the latest bar is from {complete.index[-1]:%Y-%m-%d}.")
    return complete, warnings


class YFinanceProvider:
    source = "Yahoo Finance via yfinance (unofficial), prices adjusted for splits and dividends"

    def daily_history(self, symbol: str) -> DailyHistory:
        try:
            raw = yf.Ticker(f"{symbol}.NS").history(period=settings.history_period, interval="1d", auto_adjust=True)
        except YFTickerMissingError as exc:
            raise SymbolNotFoundError(symbol) from exc
        except Exception as exc:
            # Yahoo answers an unknown symbol with a plain HTTP 404.
            if getattr(getattr(exc, "response", None), "status_code", None) == 404:
                raise SymbolNotFoundError(symbol) from exc
            LOGGER.exception("Market data request failed for %s", symbol)
            raise MarketDataError(symbol) from exc

        if raw.empty:
            raise SymbolNotFoundError(symbol)
        now = datetime.now(IST)
        bars, warnings = clean_bars(raw, now)
        if bars.empty:
            raise SymbolNotFoundError(symbol)
        return DailyHistory(symbol, bars, self.source, now, warnings)
