from datetime import date, datetime

from pydantic import BaseModel


class Bar(BaseModel):
    open: float
    high: float
    low: float
    close: float
    volume: int


class IndicatorReport(BaseModel):
    symbol: str
    exchange: str = "NSE"
    as_of: date
    source: str
    fetched_at: datetime
    bars_used: int
    latest_bar: Bar
    indicators: dict[str, float | None]
    warnings: list[str]


class PriceBar(Bar):
    time: date


class HistoryResponse(BaseModel):
    symbol: str
    source: str
    bars: list[PriceBar]
    warnings: list[str]
