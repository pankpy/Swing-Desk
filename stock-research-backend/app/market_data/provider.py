from dataclasses import dataclass, field
from datetime import datetime
from typing import Protocol

import pandas as pd


class SymbolNotFoundError(Exception):
    """The provider has no data for this symbol."""


class MarketDataError(Exception):
    """The provider could not be reached or returned an unusable response."""


@dataclass(frozen=True)
class DailyHistory:
    """Completed daily bars, oldest first, with anything the reader should know about them."""

    symbol: str
    bars: pd.DataFrame  # Open, High, Low, Close, Volume
    source: str
    fetched_at: datetime
    warnings: list[str] = field(default_factory=list)


class MarketDataProvider(Protocol):
    def daily_history(self, symbol: str) -> DailyHistory: ...
