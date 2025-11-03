# InvestIQ Forecasting Studio

InvestIQ is a full-stack reference implementation of a professional-grade stock prediction dashboard. The project couples a FastAPI backend that trains a deep-learning forecaster with a modern React + Material UI frontend for interactive exploration.

## Features

- **LSTM price forecaster** trained on Yahoo Finance OHLCV data augmented with SMA, EMA, RSI, MACD, Bollinger Bands, and ATR indicators.
- **Interactive forecasts** with split historical/predicted Chart.js visualisations and embedded TradingView mini chart widgets.
- **Backtesting lab** that replays forecasts from an arbitrary anchor date and reports MAE, RMSE, MAPE, and directional accuracy.
- **Technical indicator snapshot** for at-a-glance market context.

## Project structure

```
backend/
  app/
    data.py          # Data acquisition + feature engineering helpers
    model.py         # PyTorch LSTM definition and training utilities
    service.py       # Forecasting/backtesting orchestration
    schemas.py       # FastAPI request/response models
    main.py          # FastAPI entry point
  requirements.txt
frontend/
  src/
    components/      # Reusable chart, metrics, and widget components
    hooks/           # API client hooks
    pages/           # Forecast and backtest screens
    theme/           # Material UI design tokens
  package.json
```

## Getting started

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The Vite dev server runs on <http://localhost:5173> and expects the API at <http://localhost:8000>.

## Production build

```bash
cd frontend
npm run build
```

## Testing the API

```bash
curl -X POST http://localhost:8000/predict \
  -H 'Content-Type: application/json' \
  -d '{"symbol": "AAPL", "horizon": 14, "sequence_length": 30}'
```

The response contains the trailing 500 historical data points, the forecast horizon, and the indicator snapshot consumed by the UI.
