from fastapi import APIRouter, Depends, HTTPException, Query

from app.ai.brief import BriefError, BriefService, BriefUnavailableError, get_brief_service
from app.analysis.scan_service import scan_symbols
from app.api.dependencies import get_provider
from app.api.symbols import clean_symbols
from app.market_data.provider import MarketDataProvider
from app.schemas.scan import BriefRequest, BriefResponse, ScanResponse

router = APIRouter(prefix="/api/v1", tags=["analysis"])


@router.get("/scan", response_model=ScanResponse)
def scan(
    symbols: str = Query(description="Comma-separated NSE symbols"),
    provider: MarketDataProvider = Depends(get_provider),
) -> ScanResponse:
    return ScanResponse(rows=scan_symbols(clean_symbols(symbols.split(",")), provider))


@router.post("/brief", response_model=BriefResponse)
def brief(
    request: BriefRequest,
    provider: MarketDataProvider = Depends(get_provider),
    service: BriefService = Depends(get_brief_service),
) -> BriefResponse:
    # Scan again here so the LLM only ever sees numbers calculated by this server.
    rows = scan_symbols(clean_symbols(request.symbols), provider)[:8]
    try:
        return BriefResponse(brief=service.explain(rows), model=service.model)
    except BriefUnavailableError as exc:
        raise HTTPException(503, str(exc))
    except BriefError:
        raise HTTPException(502, "The AI provider could not produce a brief")
