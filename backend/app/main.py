from __future__ import annotations

from datetime import datetime

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .schemas import (
    EvaluationRequest,
    EvaluationResponse,
    PredictionRequest,
    PredictionResponse,
)
from .service import evaluate_model, generate_forecast

app = FastAPI(title="InvestIQ Stock Forecaster", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok"}


@app.post("/predict", response_model=PredictionResponse)
def predict(request: PredictionRequest) -> PredictionResponse:
    try:
        forecast = generate_forecast(
            symbol=request.symbol,
            horizon=request.horizon,
            sequence_length=request.sequence_length,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    history_payload = [
        {
            "date": idx.strftime("%Y-%m-%d"),
            "close": float(row["close"]),
            "volume": float(row["volume"]),
            "sma_20": float(row["sma_20"]),
            "sma_50": float(row["sma_50"]),
            "ema_20": float(row["ema_20"]),
            "ema_50": float(row["ema_50"]),
            "rsi_14": float(row["rsi_14"]),
            "macd": float(row["macd"]),
            "macd_signal": float(row["macd_signal"]),
            "bollinger_upper": float(row["bollinger_upper"]),
            "bollinger_lower": float(row["bollinger_lower"]),
            "atr_14": float(row["atr_14"]),
        }
        for idx, row in forecast.history.tail(500).iterrows()
    ]

    return PredictionResponse(
        symbol=forecast.symbol,
        history=history_payload,
        predictions=forecast.predictions,
        indicators=forecast.indicator_snapshot,
    )


@app.post("/evaluate", response_model=EvaluationResponse)
def evaluate(request: EvaluationRequest) -> EvaluationResponse:
    try:
        result = evaluate_model(
            symbol=request.symbol,
            anchor_date=datetime.combine(request.anchor_date, datetime.min.time()),
            horizon=request.horizon,
            sequence_length=request.sequence_length,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return EvaluationResponse(
        symbol=result.symbol,
        anchor_date=result.anchor_date.strftime("%Y-%m-%d"),
        horizon=result.horizon,
        actual=result.actual,
        predicted=result.predicted,
        metrics=result.metrics,
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
