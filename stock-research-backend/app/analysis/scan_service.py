from app.analysis.swing_scanner import score
from app.market_data.provider import MarketDataError, MarketDataProvider, SymbolNotFoundError
from app.schemas.scan import ScanRow


def scan_symbols(symbols: list[str], provider: MarketDataProvider) -> list[ScanRow]:
    """One row per symbol, best first. A failing symbol does not fail the scan."""
    rows = []
    for symbol in symbols:
        try:
            history = provider.daily_history(symbol)
            rows.append(ScanRow(
                symbol=symbol, as_of=history.bars.index[-1].date(), warnings=history.warnings, **score(history.bars)
            ))
        except SymbolNotFoundError:
            rows.append(ScanRow(symbol=symbol, signal="NOT FOUND", reason="No data returned by Yahoo Finance"))
        except MarketDataError:
            rows.append(ScanRow(symbol=symbol, signal="ERROR", reason="The market data provider is unavailable"))
        except ValueError as exc:
            rows.append(ScanRow(symbol=symbol, signal="ERROR", reason=str(exc)))
    return sorted(rows, key=lambda row: (row.short_score, row.positional_score), reverse=True)
