from datetime import datetime

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app.ai.brief import BriefService, get_brief_service
from app.analysis.swing_scanner import score
from app.api.dependencies import get_provider
from app.core.config import IST
from app.main import app
from app.market_data.cache import CachedProvider
from app.market_data.provider import DailyHistory, MarketDataError, SymbolNotFoundError


def rising(length=300) -> pd.DataFrame:
    close = 100 + np.arange(length, dtype=float)
    return pd.DataFrame(
        {"Open": close, "High": close + 1, "Low": close - 1, "Close": close, "Volume": 1000.0},
        index=pd.date_range("2025-01-01", periods=length, freq="B"),
    )


class FakeProvider:
    calls = 0

    def daily_history(self, symbol):
        self.calls += 1
        if symbol == "NOPE":
            raise SymbolNotFoundError(symbol)
        if symbol == "DOWN":
            raise MarketDataError(symbol)
        return DailyHistory(symbol, rising(100 if symbol == "NEW" else 300), "fake", datetime.now(IST))


@pytest.fixture
def client():
    app.dependency_overrides[get_provider] = FakeProvider
    app.dependency_overrides[get_brief_service] = lambda: BriefService(None, "test")
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_scores_a_steady_uptrend():
    result = score(rising())

    assert result["signal"] == "STRONG"
    assert result["short_score"] >= 7
    assert result["price"] == 399


def test_scan_ranks_results_and_reports_failures_per_symbol(client):
    rows = client.get("/api/v1/scan", params={"symbols": "nope, down, new, tcs, TCS.NS"}).json()["rows"]

    assert [row["symbol"] for row in rows] == ["TCS", "NOPE", "DOWN", "NEW"]
    assert [row["signal"] for row in rows] == ["STRONG", "NOT FOUND", "ERROR", "ERROR"]
    assert "220" in rows[3]["reason"]


@pytest.mark.parametrize("symbols", ["", "bad symbol", ",".join(f"S{i}" for i in range(26))])
def test_scan_rejects_bad_input(client, symbols):
    assert client.get("/api/v1/scan", params={"symbols": symbols}).status_code == 422


def test_history_returns_bars_oldest_first(client):
    bars = client.get("/api/v1/stocks/TCS/history").json()["bars"]

    assert len(bars) == 300
    assert bars[0]["time"] < bars[-1]["time"]


def test_brief_without_a_key_says_what_to_do(client):
    response = client.post("/api/v1/brief", json={"symbols": ["TCS"]})

    assert response.status_code == 503
    assert "GROQ_API_KEY" in response.json()["detail"]


def test_cache_reuses_successes_but_retries_failures():
    inner = FakeProvider()
    cached = CachedProvider(inner)
    cached.daily_history("TCS")
    cached.daily_history("TCS")
    for _ in range(2):
        with pytest.raises(MarketDataError):
            cached.daily_history("DOWN")

    assert inner.calls == 3
