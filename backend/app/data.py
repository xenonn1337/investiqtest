from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from functools import lru_cache
from typing import Dict, Iterable, Tuple

import numpy as np
import pandas as pd
import yfinance as yf


@dataclass
class PriceDataset:
    symbol: str
    prices: pd.DataFrame


MIN_HISTORY_DAYS = 365 * 5


def download_price_history(symbol: str, start: datetime | None = None, end: datetime | None = None) -> PriceDataset:
    if end is None:
        end = datetime.utcnow()
    if start is None:
        start = end - timedelta(days=MIN_HISTORY_DAYS)

    ticker = yf.Ticker(symbol)
    prices = ticker.history(start=start, end=end)

    if prices.empty:
        raise ValueError(f"No pricing data returned for symbol {symbol}.")

    prices = prices.rename(columns=str.lower)
    prices.index = prices.index.tz_localize(None)

    prices = enrich_with_indicators(prices)

    return PriceDataset(symbol=symbol.upper(), prices=prices)


def enrich_with_indicators(prices: pd.DataFrame) -> pd.DataFrame:
    closes = prices["close"]
    highs = prices["high"]
    lows = prices["low"]

    prices["sma_20"] = closes.rolling(window=20).mean()
    prices["sma_50"] = closes.rolling(window=50).mean()
    prices["ema_20"] = closes.ewm(span=20, adjust=False).mean()
    prices["ema_50"] = closes.ewm(span=50, adjust=False).mean()

    delta = closes.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(window=14).mean()
    avg_loss = loss.rolling(window=14).mean()
    rs = avg_gain / (avg_loss + 1e-9)
    prices["rsi_14"] = 100 - (100 / (1 + rs))

    ema_12 = closes.ewm(span=12, adjust=False).mean()
    ema_26 = closes.ewm(span=26, adjust=False).mean()
    prices["macd"] = ema_12 - ema_26
    prices["macd_signal"] = prices["macd"].ewm(span=9, adjust=False).mean()

    rolling_mean = closes.rolling(window=20).mean()
    rolling_std = closes.rolling(window=20).std()
    prices["bollinger_upper"] = rolling_mean + 2 * rolling_std
    prices["bollinger_lower"] = rolling_mean - 2 * rolling_std

    atr = _average_true_range(highs, lows, closes)
    prices["atr_14"] = atr

    prices = prices.dropna()
    return prices


def _average_true_range(highs: pd.Series, lows: pd.Series, closes: pd.Series, period: int = 14) -> pd.Series:
    high_low = highs - lows
    high_close = (highs - closes.shift()).abs()
    low_close = (lows - closes.shift()).abs()
    true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    return true_range.rolling(window=period).mean()


def split_train_test(prices: pd.DataFrame, horizon: int, test_ratio: float = 0.2) -> Tuple[pd.DataFrame, pd.DataFrame]:
    split_index = int(len(prices) * (1 - test_ratio))
    train = prices.iloc[:split_index]
    test = prices.iloc[split_index - horizon :]
    return train, test


def build_feature_matrix(prices: pd.DataFrame, feature_columns: Iterable[str]) -> Tuple[np.ndarray, np.ndarray]:
    feature_data = prices.loc[:, feature_columns]
    target = prices["close"].values
    return feature_data.values.astype(np.float32), target.astype(np.float32)


def normalize_features(features: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    mean = features.mean(axis=0, keepdims=True)
    std = features.std(axis=0, keepdims=True) + 1e-9
    normalized = (features - mean) / std
    return normalized, mean, std


def create_sequences(features: np.ndarray, targets: np.ndarray, sequence_length: int) -> Tuple[np.ndarray, np.ndarray]:
    xs: list[np.ndarray] = []
    ys: list[np.ndarray] = []
    for i in range(sequence_length, len(features)):
        xs.append(features[i - sequence_length : i])
        ys.append(targets[i])
    return np.stack(xs), np.stack(ys)


@lru_cache(maxsize=32)
def cached_price_history(symbol: str) -> PriceDataset:
    return download_price_history(symbol)


def describe_indicators(prices: pd.DataFrame) -> Dict[str, float]:
    latest = prices.iloc[-1]
    return {
        "close": float(latest["close"]),
        "sma_20": float(latest["sma_20"]),
        "sma_50": float(latest["sma_50"]),
        "ema_20": float(latest["ema_20"]),
        "ema_50": float(latest["ema_50"]),
        "rsi_14": float(latest["rsi_14"]),
        "macd": float(latest["macd"]),
        "macd_signal": float(latest["macd_signal"]),
        "bollinger_upper": float(latest["bollinger_upper"]),
        "bollinger_lower": float(latest["bollinger_lower"]),
        "atr_14": float(latest["atr_14"]),
    }
