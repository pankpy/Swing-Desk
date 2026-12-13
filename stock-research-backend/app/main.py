from fastapi import FastAPI

from app import __version__
from app.api.analysis import router as analysis_router
from app.api.stock import router as stock_router
from app.core.logging import configure_logging

configure_logging()
app = FastAPI(title="Stock Research API", version=__version__)
app.include_router(stock_router)
app.include_router(analysis_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": __version__}
