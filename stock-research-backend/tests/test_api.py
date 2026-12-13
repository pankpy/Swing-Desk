from datetime import datetime

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app.api.dependencies import get_provider
from app.core.config import IST
from app.main import app
from app.market_data.provider import DailyHistory, MarketDataError, SymbolNotFoundError


class FakeProvider:
    def __init__(self, length=300, error=None):
        self.length, self.error = length, error

    def daily_history(self, symbol):
        if self.error:
            raise self.error(symbol)
        close = 100 + np.arange(self.length, dtype=float)
        frame = pd.DataFrame(
            {"Open": close, "High": close + 1, "Low": close - 1, "Close": close, "Volume": 1000},
            index=pd.date_range("2025-01-01", periods=self.length, freq="B"),
        )
        return DailyHistory(symbol, frame, "fake", datetime.now(IST))


@pytest.fixture
def client():
    yield TestClient(app)
    app.dependency_overrides.clear()


def use(provider):
    app.dependency_overrides[get_provider] = lambda: provider


def test_indicator_report(client):
    use(FakeProvider())

    body = client.get("/api/v1/stocks/tcs.ns/indicators").json()

    assert body["symbol"] == "TCS"
    assert body["latest_bar"]["close"] == 399
    assert body["indicators"]["rsi_14"] == 100
    assert body["warnings"] == []


def test_short_history_gives_nulls_and_a_warning(client):
    use(FakeProvider(length=60))

    body = client.get("/api/v1/stocks/TCS/indicators").json()

    assert body["indicators"]["ema_200"] is None
    assert body["indicators"]["ema_50"] is not None
    assert "ema_200" in body["warnings"][0]


@pytest.mark.parametrize("error, status", [(SymbolNotFoundError, 404), (MarketDataError, 502)])
def test_provider_errors(client, error, status):
    use(FakeProvider(error=error))

    assert client.get("/api/v1/stocks/TCS/indicators").status_code == status


def test_invalid_symbol(client):
    use(FakeProvider())

    assert client.get("/api/v1/stocks/bad%20symbol/indicators").status_code == 422


def test_health(client):
    assert client.get("/health").json() == {"status": "ok", "version": "1.2.0"}
