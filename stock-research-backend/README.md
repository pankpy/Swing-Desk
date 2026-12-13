# Swing Desk API

FastAPI backend for the React interface. Setup is in the [main README](../README.md). **Python calculates; the LLM only explains.**

## Endpoints

```
GET  /health
GET  /api/v1/scan?symbols=RELIANCE,TCS        # up to 25 symbols
GET  /api/v1/stocks/TCS/indicators
GET  /api/v1/stocks/TCS/history
POST /api/v1/brief        {"symbols": ["TCS"]}
```

Interactive documentation is at http://localhost:8000/docs.

## Behaviour

- Uses 3 years of completed daily bars. Today's bar is excluded until 15:45 IST.
- Indicators: EMA 20/50/200, RSI 14, MACD 12/26/9, ATR 14, ADX 14 with +DI/-DI, 20-day average volume. The scan scores also use SMA 50/200.
- RSI, ATR and ADX use Wilder smoothing. Exponential averages are seeded with a simple average.
- Indicators without enough history are `null`, and `warnings` reports this and any excluded or stale bars.
- Downloads are cached for 15 minutes. An unknown symbol returns 404, and a data provider failure returns 502.
- The AI brief needs `GROQ_API_KEY`, read from `.env` here or else in the repository root.

## Test

```powershell
python -m pytest
```

The tests run offline.
