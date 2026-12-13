# NSE Swing Desk

Production-oriented Streamlit scanner for NSE stocks. It evaluates a symbol list using EMA20, SMA50, SMA200, RSI14, MACD, volume participation, and ATR volatility context.

## How it works

Symbols are fetched from Yahoo Finance, indicators are computed, each stock is scored, and the results are ranked. The optional AI brief summarizes the results and never changes a score.

- **Data**: 3 years of daily bars. Today's bar is ignored until 15:45 IST. Downloads are cached for 15 minutes.
- **History**: a stock needs 220 daily bars; otherwise, it is shown as `ERROR`.
- **Signal**: set by the 9-point short score (7+ `STRONG`, 5-6 `WATCH`, else `SKIP`). The 10-point positional score breaks ties in the ranking.
- **Indicators**: EMA20, SMA50, SMA200, Wilder RSI14, MACD 12/26/9, ATR14 (simple average), 20-day average volume.
- **Horizons**: the short score targets 1-5 day trades. The positional score adds longer-horizon trend slope, breakout, and volatility checks for 1-3 month candidates.

These outputs are screening research, not trade instructions.

## Project structure

```
TRADE_swing/
├── app.py                  # Streamlit entry point
├── README.md               # This file
├── LICENSE.md              # MIT License
├── pyproject.toml          # Pytest settings
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variable template
├── src/trade_swing/
│   ├── config.py           # Settings
│   ├── models.py           # Signal enum and ScanResult dataclass
│   ├── data_provider.py    # Yahoo Finance fetcher and demo data
│   ├── indicators.py       # Technical indicators
│   ├── scanner.py          # Scoring and ranking
│   ├── llm.py              # Groq desk brief
│   ├── logging_config.py   # Console and file logging
│   └── ui/                 # Page components and styles
└── tests/                  # Pytest suite, runs offline
```

## Tech stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | Streamlit ≥1.50 | Interactive web interface, real-time updates |
| **Data Processing** | pandas ≥2.2, NumPy ≥2.0 | Time-series analysis, indicator computation |
| **Data Source** | yfinance ≥0.2.40 | NSE OHLCV data retrieval |
| **Visualization** | Plotly ≥5.24 | Interactive charts and technical analysis plots |
| **AI/LLM** | Groq ≥0.11 | Optional AI summary of scan results (needs an API key) |
| **Configuration** | python-dotenv ≥1.0 | Environment variable management |
| **Testing** | pytest ≥8 | Unit test framework |
| **Language** | Python 3.11+ | Core application |

## Run

```powershell
python -m venv venv                  # first time only
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

To use the optional AI desk brief, copy `.env.example` to `.env` and add your `GROQ_API_KEY`.

Enter NSE symbols separated by commas (for example, `RELIANCE, TCS, INFY, HDFCBANK`). Data comes from Yahoo Finance. Symbols for which it returns no data appear as `NOT FOUND` in the results table.

## Test

```powershell
python -m pytest
```

## Version history

- **v1.1.0**: fixes stale prices for steadily rising stocks, switches to Wilder RSI, ignores today's unfinished candle, adds an "As of" column, reorganizes the UI code and upgrades dependencies.
- **v1.0.0**: initial stable version.

## Disclaimer

**⚠️ IMPORTANT LEGAL NOTICE**

This tool is provided for **educational and research purposes only**. It is not financial advice, and it does not constitute a recommendation to buy, sell, or hold any security.

- **No Guarantee of Accuracy** - The technical indicators, scores, and signals are generated algorithmically based on historical price data. Past performance does not guarantee future results. Market conditions change rapidly and unpredictably.

- **Not Investment Advice** - The output should never be used as the sole basis for investment decisions. Always consult with a licensed financial advisor before making any trades or investment decisions.

- **Risk Disclaimer** - Trading and investing in securities involves substantial risk of loss. You could lose part or all of your investment. Only invest money you can afford to lose completely.

- **Data Quality** - This application relies on third-party data sources (Yahoo Finance). Errors, delays, or gaps in data may affect analysis accuracy.

- **Use at Your Own Risk** - Users assume full responsibility for any decisions made based on information provided by this tool. The developers and maintainers are not liable for any losses or damages resulting from its use.

- **Regulatory Compliance** - Users are responsible for complying with all applicable laws and regulations in their jurisdiction regarding securities trading and investment.

By using this application, you acknowledge that you have read, understood, and agree to these terms.
