import re

from fastapi import HTTPException

SYMBOL_PATTERN = re.compile(r"[A-Z0-9&-]{1,20}")
MAX_SYMBOLS = 25


def clean_symbol(text: str) -> str:
    symbol = text.strip().upper().removesuffix(".NS")
    if not SYMBOL_PATTERN.fullmatch(symbol):
        raise HTTPException(422, f"Not a valid NSE symbol: {text.strip()[:30]!r}")
    return symbol


def clean_symbols(items: list[str]) -> list[str]:
    """Validate, de-duplicate and keep the order."""
    symbols = list(dict.fromkeys(clean_symbol(item) for item in items if item.strip()))
    if not symbols:
        raise HTTPException(422, "Enter at least one symbol")
    if len(symbols) > MAX_SYMBOLS:
        raise HTTPException(422, f"Scan at most {MAX_SYMBOLS} symbols at a time")
    return symbols
