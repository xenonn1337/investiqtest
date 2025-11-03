from __future__ import annotations

from datetime import date
from typing import List

from pydantic import BaseModel, Field


class PredictionRequest(BaseModel):
    symbol: str = Field(..., description="Ticker symbol supported by Yahoo Finance")
    horizon: int = Field(14, ge=1, le=90, description="Number of business days to forecast")
    sequence_length: int = Field(30, ge=10, le=120, description="LSTM look-back window")


class PredictionPoint(BaseModel):
    date: str
    predicted_close: float


class IndicatorSnapshot(BaseModel):
    close: float
    sma_20: float
    sma_50: float
    ema_20: float
    ema_50: float
    rsi_14: float
    macd: float
    macd_signal: float
    bollinger_upper: float
    bollinger_lower: float
    atr_14: float


class PredictionResponse(BaseModel):
    symbol: str
    history: List[dict]
    predictions: List[PredictionPoint]
    indicators: IndicatorSnapshot


class EvaluationRequest(BaseModel):
    symbol: str
    anchor_date: date
    horizon: int = Field(10, ge=3, le=60)
    sequence_length: int = Field(30, ge=10, le=120)


class EvaluationPoint(BaseModel):
    date: str
    actual_close: float | None = None
    predicted_close: float | None = None


class EvaluationResponse(BaseModel):
    symbol: str
    anchor_date: str
    horizon: int
    actual: List[EvaluationPoint]
    predicted: List[EvaluationPoint]
    metrics: dict
