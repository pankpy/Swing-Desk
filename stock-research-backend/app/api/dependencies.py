from app.market_data.cache import CachedProvider
from app.market_data.provider import MarketDataProvider
from app.market_data.yfinance_provider import YFinanceProvider

_provider = CachedProvider(YFinanceProvider())


def get_provider() -> MarketDataProvider:
    return _provider
