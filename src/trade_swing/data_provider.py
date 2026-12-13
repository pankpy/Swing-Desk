import logging
from datetime import datetime, time, timedelta, timezone

import numpy as np
import pandas as pd

LOGGER = logging.getLogger(__name__)

# India has no daylight saving, so a fixed offset is exact.
IST = timezone(timedelta(hours=5, minutes=30))
# NSE closes at 15:30 IST; the margin allows for Yahoo's delayed quotes.
SESSION_FINAL_AT = time(15, 45)


def parse_symbols(text: str) -> list[str]:
    """Split comma-separated input into unique NSE symbols, keeping their order."""
    symbols = (item.strip().upper().removesuffix(".NS") for item in text.split(","))
    return list(dict.fromkeys(symbol for symbol in symbols if symbol))


def drop_unfinished_session(frame: pd.DataFrame, now: datetime | None = None) -> pd.DataFrame:
    """Remove today's daily bar while it can still change.

    A partial bar has only part of the day's volume, which would distort the volume rule.
    """
    now = (now or datetime.now(IST)).astimezone(IST)
    if frame.empty or now.time() >= SESSION_FINAL_AT or frame.index[-1].date() != now.date():
        return frame
    return frame.iloc[:-1]


class MarketDataProvider:
    """Fetch NSE daily histories from Yahoo Finance."""

    def fetch(self, symbols: list[str], demo: bool = False) -> tuple[dict[str, pd.DataFrame], list[str]]:
        """Fetch market data for NSE symbols.

        Args:
            symbols: NSE ticker symbols, with or without the .NS suffix
            demo: Return synthetic data without any network request

        Returns:
            Histories by symbol, and the symbols for which no data was returned
        """
        if demo:
            names = [symbol.strip().upper().removesuffix(".NS") for symbol in symbols]
            return {name: self._demo_history(name) for name in names}, []
        return self._fetch_yahoo(symbols)

    @staticmethod
    def _yahoo_ticker(symbol: str) -> str:
        """Convert an NSE symbol to a Yahoo Finance ticker."""
        return f"{symbol.strip().upper().removesuffix('.NS')}.NS"

    def _fetch_yahoo(self, symbols: list[str]) -> tuple[dict[str, pd.DataFrame], list[str]]:
        import yfinance as yf

        histories: dict[str, pd.DataFrame] = {}
        not_found: list[str] = []

        for symbol in symbols:
            base_symbol = symbol.strip().upper().removesuffix(".NS")
            ticker = self._yahoo_ticker(symbol)

            try:
                frame = yf.download(ticker, period="3y", interval="1d", auto_adjust=True, progress=False)
                if not frame.empty:
                    if isinstance(frame.columns, pd.MultiIndex):
                        frame.columns = frame.columns.get_level_values(0)
                    frame = drop_unfinished_session(frame[["Open", "High", "Low", "Close", "Volume"]].dropna())
                if frame.empty:
                    LOGGER.warning("No Yahoo Finance data for %s", ticker)
                    not_found.append(base_symbol)
                    continue
                histories[base_symbol] = frame
                LOGGER.info("Loaded %s rows for %s", len(frame), base_symbol)
            except Exception:
                LOGGER.exception("Market data request failed for %s", ticker)
                not_found.append(base_symbol)

        return histories, not_found

    @staticmethod
    def _demo_history(symbol: str) -> pd.DataFrame:
        """Generate deterministic synthetic OHLCV data for testing.

        The end date is fixed and each symbol has its own seed, so results are reproducible.
        """
        seed = sum(ord(char) for char in symbol)
        rng = np.random.default_rng(seed)
        dates = pd.date_range(end=pd.Timestamp("2024-12-31"), periods=320, freq="B")
        drift = 0.0008 if seed % 3 else -0.0002
        close = 100 * np.exp(np.cumsum(rng.normal(drift, 0.018, len(dates))))
        spread = rng.uniform(0.005, 0.025, len(dates))
        return pd.DataFrame({
            "Open": close * (1 + rng.normal(0, 0.006, len(dates))),
            "High": close * (1 + spread), "Low": close * (1 - spread), "Close": close,
            "Volume": rng.integers(500_000, 5_000_000, len(dates)),
        }, index=dates)
