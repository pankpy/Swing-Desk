import time

from app.market_data.provider import DailyHistory, MarketDataProvider


class CachedProvider:
    """Keep successful downloads for a while. Failures are not cached, so they are retried."""

    def __init__(self, inner: MarketDataProvider, ttl_seconds: int = 900, max_entries: int = 500) -> None:
        self.inner, self.ttl_seconds, self.max_entries = inner, ttl_seconds, max_entries
        self._entries: dict[str, tuple[float, DailyHistory]] = {}

    def daily_history(self, symbol: str) -> DailyHistory:
        entry = self._entries.get(symbol)
        if entry and time.monotonic() - entry[0] < self.ttl_seconds:
            return entry[1]
        history = self.inner.daily_history(symbol)
        self._entries.pop(symbol, None)
        if len(self._entries) >= self.max_entries:
            self._entries.pop(next(iter(self._entries)))
        self._entries[symbol] = (time.monotonic(), history)
        return history
