from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List

import numpy as np
import pandas as pd
import torch

from .data import (
    build_feature_matrix,
    cached_price_history,
    create_sequences,
    describe_indicators,
    normalize_features,
)
from .model import PriceLSTM, train_model


FEATURE_COLUMNS = [
    "close",
    "volume",
    "sma_20",
    "sma_50",
    "ema_20",
    "ema_50",
    "rsi_14",
    "macd",
    "macd_signal",
    "bollinger_upper",
    "bollinger_lower",
    "atr_14",
]


@dataclass
class ForecastResult:
    symbol: str
    history: pd.DataFrame
    predictions: List[Dict[str, float]]
    indicator_snapshot: Dict[str, float]


@dataclass
class EvaluationResult:
    symbol: str
    anchor_date: datetime
    horizon: int
    actual: List[Dict[str, float]]
    predicted: List[Dict[str, float]]
    metrics: Dict[str, float]


def generate_forecast(symbol: str, horizon: int = 14, sequence_length: int = 30) -> ForecastResult:
    dataset = cached_price_history(symbol)
    history = dataset.prices

    features, targets = build_feature_matrix(history, FEATURE_COLUMNS)
    features, mean, std = normalize_features(features)
    sequences, y = create_sequences(features, targets, sequence_length)

    model = PriceLSTM(feature_size=features.shape[1])
    model, _ = train_model(model, (sequences, y))

    recent_seq = sequences[-1]
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    model.eval()
    with torch.no_grad():
        seq_tensor = torch.tensor(recent_seq, dtype=torch.float32).unsqueeze(0).to(device)
        preds = []
        current_seq = seq_tensor.clone()
        for _ in range(horizon):
            out = model(current_seq).squeeze().item()
            preds.append(out)
            last_step = current_seq[:, -1, :].clone()
            last_step[:, 0] = (out - mean[0, 0]) / std[0, 0]
            current_seq = torch.cat([current_seq[:, 1:, :], last_step.unsqueeze(1)], dim=1)

    prediction_dates = pd.date_range(history.index[-1] + pd.Timedelta(days=1), periods=horizon, freq="B")
    predictions = [
        {"date": date.strftime("%Y-%m-%d"), "predicted_close": float(price)}
        for date, price in zip(prediction_dates, preds)
    ]

    indicator_snapshot = describe_indicators(history)

    return ForecastResult(
        symbol=dataset.symbol,
        history=history,
        predictions=predictions,
        indicator_snapshot=indicator_snapshot,
    )


def evaluate_model(symbol: str, anchor_date: datetime, horizon: int = 10, sequence_length: int = 30) -> EvaluationResult:
    dataset = cached_price_history(symbol)
    history = dataset.prices
    anchor_mask = history.index <= anchor_date
    if anchor_mask.sum() <= sequence_length + horizon:
        raise ValueError("Not enough historical data before the anchor date to evaluate the model.")

    training_history = history.loc[anchor_mask]
    testing_history = history.loc[~anchor_mask]

    features, targets = build_feature_matrix(training_history, FEATURE_COLUMNS)
    features, mean, std = normalize_features(features)
    sequences, y = create_sequences(features, targets, sequence_length)

    model = PriceLSTM(feature_size=features.shape[1])
    model, _ = train_model(model, (sequences, y))

    model.eval()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    with torch.no_grad():
        seq_tensor = torch.tensor(sequences[-1], dtype=torch.float32).unsqueeze(0).to(device)
        preds = []
        current_seq = seq_tensor.clone()
        for _ in range(horizon):
            out = model(current_seq).squeeze().item()
            preds.append(out)
            last_step = current_seq[:, -1, :].clone()
            last_step[:, 0] = (out - mean[0, 0]) / std[0, 0]
            current_seq = torch.cat([current_seq[:, 1:, :], last_step.unsqueeze(1)], dim=1)

    actual_section = testing_history.head(horizon)
    if actual_section.empty:
        raise ValueError("Not enough future data after the anchor date to compute evaluation metrics.")
    actual = [
        {"date": idx.strftime("%Y-%m-%d"), "actual_close": float(row["close"])}
        for idx, row in actual_section.iterrows()
    ]
    predicted = [
        {"date": date, "predicted_close": float(value)}
        for date, value in zip([item["date"] for item in actual], preds)
    ]

    actual_values = np.array([item["actual_close"] for item in actual], dtype=np.float32)
    predicted_values = np.array([item["predicted_close"] for item in predicted], dtype=np.float32)

    metrics = compute_metrics(actual_values, predicted_values)

    return EvaluationResult(
        symbol=dataset.symbol,
        anchor_date=anchor_date,
        horizon=horizon,
        actual=actual,
        predicted=predicted,
        metrics=metrics,
    )


def compute_metrics(actual: np.ndarray, predicted: np.ndarray) -> Dict[str, float]:
    mae = float(np.mean(np.abs(actual - predicted)))
    rmse = float(np.sqrt(np.mean((actual - predicted) ** 2)))
    mape = float(np.mean(np.abs((actual - predicted) / (actual + 1e-9))) * 100)
    direction_accuracy = float(np.mean(np.sign(np.diff(actual)) == np.sign(np.diff(predicted))) * 100)
    return {
        "mae": mae,
        "rmse": rmse,
        "mape": mape,
        "direction_accuracy": direction_accuracy,
    }
