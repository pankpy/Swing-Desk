from fastapi import APIRouter, Depends, HTTPException

from app.analysis.technical_analysis import latest_indicators
from app.api.dependencies import get_provider
from app.api.symbols import clean_symbol
from app.market_data.provider import DailyHistory, MarketDataError, MarketDataProvider, SymbolNotFoundError
from app.schemas.stock import Bar, HistoryResponse, IndicatorReport, PriceBar

router = APIRouter(prefix="/api/v1/stocks", tags=["stocks"])


def load_history(symbol: str, provider: MarketDataProvider) -> DailyHistory:
    try:
        return provider.daily_history(symbol)
    except SymbolNotFoundError:
        raise HTTPException(404, f"No market data for {symbol}")
    except MarketDataError:
        raise HTTPException(502, "The market data provider is unavailable")


@router.get("/{symbol}/history", response_model=HistoryResponse)
def history(symbol: str, provider: MarketDataProvider = Depends(get_provider)) -> HistoryResponse:
    symbol = clean_symbol(symbol)
    data = load_history(symbol, provider)
    bars = [
        PriceBar(time=day.date(), open=round(row.Open, 2), high=round(row.High, 2),
                 low=round(row.Low, 2), close=round(row.Close, 2), volume=int(row.Volume))
        for day, row in zip(data.bars.index, data.bars.itertuples())
    ]
    return HistoryResponse(symbol=symbol, source=data.source, bars=bars, warnings=data.warnings)


@router.get("/{symbol}/indicators", response_model=IndicatorReport)
def indicators(symbol: str, provider: MarketDataProvider = Depends(get_provider)) -> IndicatorReport:
    symbol = clean_symbol(symbol)
    data = load_history(symbol, provider)

    values = latest_indicators(data.bars)
    warnings = list(data.warnings)
    missing = [name for name, value in values.items() if value is None]
    if missing:
        warnings.append(f"Not enough history ({len(data.bars)} bars) for: {', '.join(missing)}")

    last = data.bars.iloc[-1]
    return IndicatorReport(
        symbol=symbol,
        as_of=data.bars.index[-1].date(),
        source=data.source,
        fetched_at=data.fetched_at,
        bars_used=len(data.bars),
        latest_bar=Bar(
            open=round(last.Open, 2), high=round(last.High, 2), low=round(last.Low, 2),
            close=round(last.Close, 2), volume=int(last.Volume),
        ),
        indicators=values,
        warnings=warnings,
    )
