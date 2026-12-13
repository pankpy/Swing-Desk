# NSE Swing Desk

Research tool for swing traders on NSE stocks. It scores a symbol list with transparent technical rules, shows daily charts and can write an optional AI summary. It does not recommend trades or place orders.

Since v1.2.0 it has two interfaces:

| Interface | Folder | Built with |
|-----------|--------|------------|
| **Web app** (new) | `stock-research-frontend` + `stock-research-backend` | React, TypeScript, FastAPI |
| **Streamlit app** | repository root | Streamlit |

Both use the same scoring rules. To run a release from before v1.2.0, see [Older versions](#older-versions).

## How it works

Daily prices are fetched from Yahoo Finance, indicators are computed in Python, each stock is scored, and the results are ranked. The optional AI brief summarizes the results and never changes a score.

- **Data**: 3 years of daily bars. Today's bar is ignored until 15:45 IST. Downloads are cached for 15 minutes.
- **History**: a stock needs 220 daily bars to be scored; otherwise, it is shown as `ERROR`.
- **Signal**: set by the 9-point short score (7+ `STRONG`, 5-6 `WATCH`, else `SKIP`). The 10-point positional score breaks ties in the ranking.
- **Horizons**: the short score targets 1-5 day trades. The positional score adds trend slope, breakout and volatility checks for 1-3 month candidates.
- **Indicators**: EMA20, SMA50, SMA200, Wilder RSI14, MACD 12/26/9, ATR14, 20-day average volume.

The two interfaces calculate ATR differently (Wilder in the web app, simple average in Streamlit), so their ATR % values differ. EMA seeding also differs slightly.

## Setup

You need Python 3.11+, and Node.js 22.12+ for the web app. Commands are for Windows PowerShell, starting in the repository folder.

The AI brief is optional. To use it, copy `.env.example` to `.env` and add your `GROQ_API_KEY`. Both interfaces read this file.

## Run the web app

Terminal 1, the API:

```powershell
cd stock-research-backend
python -m venv venv                  # first time only
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

Terminal 2, the interface:

```powershell
cd stock-research-frontend
npm install                          # first time only
npm run dev
```

Open http://localhost:5173.

## Run the Streamlit app

```powershell
python -m venv venv                  # first time only
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

Enter NSE symbols separated by commas (for example, `RELIANCE, TCS, INFY, HDFCBANK`). Symbols with no data appear as `NOT FOUND`.

## Older versions

The Streamlit releases remain available as tags. `git worktree` puts one in its own folder, leaving your current copy unchanged.

```powershell
git fetch --tags
git worktree add ..\swing-desk-v1.1.0 v1.1.0
cd ..\swing-desk-v1.1.0
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

For **v1.0.0**, use `v1.0.0` in place of `v1.1.0`, and set the import path before starting:

```powershell
$env:PYTHONPATH = ".\src"
streamlit run app.py
```

For the AI brief, copy your `.env` file into the new folder. Delete the folder and run `git worktree prune` when you no longer need it.

## Test

Each command starts in the repository folder, with that part's virtual environment active.

```powershell
python -m pytest                                  # Streamlit app
cd stock-research-backend; python -m pytest       # API
cd stock-research-frontend; npm run build         # web interface
```

## Project structure

```
├── app.py                      # Streamlit entry point
├── src/trade_swing/            # Streamlit app logic and UI
├── tests/                      # Streamlit app tests
├── stock-research-backend/     # FastAPI: data, indicators, scan, AI brief
├── stock-research-frontend/    # React web interface
├── requirements.txt            # Streamlit app dependencies
├── .env.example                # Environment variable template
└── LICENSE.md                  # MIT License
```

## Version history

- **v1.2.0**: adds the React web app and FastAPI backend, with ADX and price history endpoints. The Streamlit app is unchanged.
- **v1.1.0**: fixes stale prices for steadily rising stocks, switches to Wilder RSI, ignores today's unfinished candle, adds an "As of" column, reorganizes the UI code and upgrades dependencies.
- **v1.0.0**: initial stable version.

Planned next: chart pattern detection, then an AI research report built with LangGraph and Gemini, then Docker Compose packaging.

## AI-assisted development

AI tools were used for architecture brainstorming, code scaffolding, implementation, documentation, refactoring suggestions and unit tests. The project owner is responsible for architecture decisions, code review, testing, debugging and the final implementation.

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
