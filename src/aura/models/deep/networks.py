"""Network architectures: the MLP control (Stage 3.1) and GRU / LSTM (Stages 3.2-3.3).

All map a window (batch, L, F) to one score per sample (predicted standardised excess
return). Weights are shared across securities and there is no security embedding, so the
networks cannot memorise identities (or survivors).
"""
from __future__ import annotations

import torch
from torch import nn


class MLP(nn.Module):
    """Control: the flattened window through one hidden layer."""

    def __init__(self, n_features: int, window: int, hidden: int = 64, dropout: float = 0.2):
        super().__init__()
        self.net = nn.Sequential(nn.Flatten(), nn.Linear(n_features * window, hidden), nn.ReLU(), nn.Dropout(dropout),
                                 nn.Linear(hidden, 1))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x).squeeze(-1)


class Recurrent(nn.Module):
    """GRU or LSTM over the window; the last step's hidden state feeds a linear head."""

    def __init__(self, n_features: int, cell: str = "gru", hidden: int = 64, layers: int = 1, dropout: float = 0.2):
        super().__init__()
        rnn = {"gru": nn.GRU, "lstm": nn.LSTM}[cell]
        self.rnn = rnn(n_features, hidden, num_layers=layers, batch_first=True,
                       dropout=dropout if layers > 1 else 0.0)
        self.drop = nn.Dropout(dropout)
        self.head = nn.Linear(hidden, 1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        out, _ = self.rnn(x)
        return self.head(self.drop(out[:, -1, :])).squeeze(-1)


def build(arch: dict) -> nn.Module:
    """Module from an architecture dict (as stored in checkpoints)."""
    kind = arch["kind"]
    if kind == "mlp":
        return MLP(arch["n_features"], arch["window"], arch["hidden"], arch["dropout"])
    if kind in ("gru", "lstm"):
        return Recurrent(arch["n_features"], kind, arch["hidden"], arch["layers"], arch["dropout"])
    raise ValueError(f"unknown architecture {kind!r}")


def n_parameters(m: nn.Module) -> int:
    return sum(p.numel() for p in m.parameters())
