# Swing Desk web interface

React interface for the [Swing Desk API](../stock-research-backend/README.md). Setup is in the [main README](../README.md).

Built with React, TypeScript, Vite, Tailwind CSS, shadcn/ui and TradingView Lightweight Charts.

The development server forwards `/api` calls to http://127.0.0.1:8000. If the backend uses another port, set it before starting:

```powershell
$env:BACKEND_URL = "http://127.0.0.1:8001"
```

## Check

```powershell
npm run lint
npm run build
```
