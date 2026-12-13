from datetime import date
from typing import Literal

from pydantic import BaseModel

from app.analysis.swing_scanner import POSITIONAL_MAX, SHORT_MAX


class ScanRow(BaseModel):
    symbol: str
    signal: Literal["STRONG", "WATCH", "SKIP", "ERROR", "NOT FOUND"]
    reason: str
    short_score: int = 0
    short_max_score: int = SHORT_MAX
    positional_score: int = 0
    positional_max_score: int = POSITIONAL_MAX
    price: float | None = None
    change_pct: float | None = None
    rsi: float | None = None
    atr_pct: float | None = None
    volume_ratio: float | None = None
    as_of: date | None = None
    warnings: list[str] = []


class ScanResponse(BaseModel):
    rows: list[ScanRow]


class BriefRequest(BaseModel):
    symbols: list[str]


class BriefResponse(BaseModel):
    brief: str
    model: str
