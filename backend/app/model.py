from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

import numpy as np
import torch
from torch import nn


@dataclass
class SequenceModelArtifacts:
    model_state: dict
    input_mean: np.ndarray
    input_std: np.ndarray


class PriceLSTM(nn.Module):
    def __init__(self, feature_size: int, hidden_size: int = 128, num_layers: int = 2, dropout: float = 0.2):
        super().__init__()
        self.lstm = nn.LSTM(
            input_size=feature_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout,
        )
        self.regressor = nn.Sequential(
            nn.Linear(hidden_size, hidden_size // 2),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_size // 2, 1),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        output, _ = self.lstm(x)
        last_output = output[:, -1, :]
        return self.regressor(last_output)


def train_model(
    model: PriceLSTM,
    train_data: Tuple[np.ndarray, np.ndarray],
    val_split: float = 0.1,
    epochs: int = 50,
    lr: float = 1e-3,
    device: torch.device | None = None,
) -> Tuple[PriceLSTM, list[float]]:
    device = device or torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = model.to(device)

    x, y = train_data
    split_index = int(len(x) * (1 - val_split))
    x_train, x_val = x[:split_index], x[split_index:]
    y_train, y_val = y[:split_index], y[split_index:]

    train_ds = torch.utils.data.TensorDataset(torch.tensor(x_train), torch.tensor(y_train))
    val_ds = torch.utils.data.TensorDataset(torch.tensor(x_val), torch.tensor(y_val))

    train_loader = torch.utils.data.DataLoader(train_ds, batch_size=64, shuffle=True)
    val_loader = torch.utils.data.DataLoader(val_ds, batch_size=64, shuffle=False)

    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    criterion = nn.MSELoss()

    history: list[float] = []
    best_val = float("inf")
    best_state = None

    for epoch in range(epochs):
        model.train()
        total_loss = 0.0
        for batch_x, batch_y in train_loader:
            batch_x = batch_x.to(device)
            batch_y = batch_y.to(device)
            optimizer.zero_grad()
            preds = model(batch_x).squeeze(-1)
            loss = criterion(preds, batch_y)
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), max_norm=5.0)
            optimizer.step()
            total_loss += loss.item() * len(batch_x)

        model.eval()
        val_loss = 0.0
        with torch.no_grad():
            for batch_x, batch_y in val_loader:
                batch_x = batch_x.to(device)
                batch_y = batch_y.to(device)
                preds = model(batch_x).squeeze(-1)
                loss = criterion(preds, batch_y)
                val_loss += loss.item() * len(batch_x)

        avg_train = total_loss / max(1, len(train_loader.dataset))
        avg_val = val_loss / max(1, len(val_loader.dataset))
        history.append(avg_val)

        if avg_val < best_val:
            best_val = avg_val
            best_state = model.state_dict()

    if best_state is not None:
        model.load_state_dict(best_state)

    return model, history


def predict_future(model: PriceLSTM, recent_sequence: np.ndarray, steps: int, device: torch.device | None = None) -> np.ndarray:
    device = device or torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = model.to(device)
    model.eval()

    seq = torch.tensor(recent_sequence, dtype=torch.float32).unsqueeze(0).to(device)
    preds: list[float] = []
    current_seq = seq.clone()

    with torch.no_grad():
        for _ in range(steps):
            out = model(current_seq).squeeze().item()
            preds.append(out)
            new_value = torch.tensor(out, dtype=torch.float32, device=device)
            repeated_value = new_value.repeat(current_seq.size(1), current_seq.size(2))
            current_seq = torch.cat([current_seq[:, 1:, :], repeated_value.view(1, current_seq.size(1), current_seq.size(2))], dim=1)

    return np.array(preds, dtype=np.float32)
