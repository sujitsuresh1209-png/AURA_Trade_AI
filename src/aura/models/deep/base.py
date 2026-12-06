"""Training, prediction and checkpoints for the Phase 3 networks.

Reproducibility: ``seed_everything`` seeds Python, NumPy and torch, turns on torch's
deterministic algorithms and fixes the CPU thread count; mini-batches are drawn from a
NumPy generator seeded per run (no DataLoader workers). On the same machine, library
versions and thread count, the same data and seed give bit-identical weights
(``weights_sha256``; tests/test_deep_models.py). Backtest inference always runs on the CPU.

Training: Huber loss on the standardised excess-return target, AdamW, gradient clipping.
With a validation set, training stops early on the mean daily rank IC of the validation
predictions (the quantity the trading rule uses) and the best epoch's weights are
restored. Without one, it trains for a fixed number of epochs (the refit on all training
data uses the epoch count chosen on validation).
"""
from __future__ import annotations

import hashlib
import io
import random
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import torch
from torch import nn

from aura.models.evaluation import daily_rank_ic
from aura.models.scaling import RobustScaler


@dataclass(frozen=True)
class TrainConfig:
    max_epochs: int = 60
    patience: int = 8
    batch_size: int = 512
    lr: float = 1e-3
    weight_decay: float = 1e-4
    grad_clip: float = 1.0
    huber_delta: float = 1.0
    threads: int = 4


def seed_everything(seed: int, threads: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.use_deterministic_algorithms(True)
    torch.set_num_threads(threads)


def weights_sha256(model: nn.Module) -> str:
    h = hashlib.sha256()
    for k, v in sorted(model.state_dict().items()):
        h.update(k.encode())
        h.update(v.detach().cpu().contiguous().numpy().tobytes())
    return h.hexdigest()


def _predict(model: nn.Module, Z: np.ndarray, batch: int = 8192) -> np.ndarray:
    model.eval()
    out = []
    with torch.no_grad():
        for i in range(0, len(Z), batch):
            out.append(model(torch.from_numpy(np.ascontiguousarray(Z[i:i + batch]))).numpy())
    return np.concatenate(out).astype(float) if out else np.zeros(0)


@dataclass
class History:
    epochs: list = field(default_factory=list)   # (epoch, train_loss, val_rank_ic or None)
    best_epoch: int = 0
    best_val_ic: float = float("nan")


def train(model: nn.Module, Zfit: np.ndarray, yfit: np.ndarray, cfg: TrainConfig, seed: int,
          Zval: np.ndarray | None = None, yval: np.ndarray | None = None, val_dates=None,
          epochs: int | None = None) -> History:
    """Train ``model`` in place on scaled inputs ``Zfit`` (n, L, F) and targets ``yfit``."""
    rng = np.random.default_rng(seed)
    opt = torch.optim.AdamW(model.parameters(), lr=cfg.lr, weight_decay=cfg.weight_decay)
    loss_fn = nn.HuberLoss(delta=cfg.huber_delta)
    X = torch.from_numpy(np.ascontiguousarray(Zfit, dtype=np.float32))
    y = torch.from_numpy(np.asarray(yfit, dtype=np.float32))
    hist = History()
    best_state, best, stale = None, -np.inf, 0
    n_epochs = epochs if epochs is not None else cfg.max_epochs
    for ep in range(1, n_epochs + 1):
        model.train()
        perm = rng.permutation(len(X))
        total = 0.0
        for i in range(0, len(perm), cfg.batch_size):
            idx = torch.from_numpy(perm[i:i + cfg.batch_size])
            opt.zero_grad()
            loss = loss_fn(model(X[idx]), y[idx])
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), cfg.grad_clip)
            opt.step()
            total += loss.detach().item() * len(idx)
        ic = None
        if epochs is None and Zval is not None:
            ic_series = daily_rank_ic(val_dates, _predict(model, Zval), yval)
            ic = float(ic_series.mean()) if len(ic_series) else float("nan")
            if np.isfinite(ic) and ic > best + 1e-12:
                best, stale, hist.best_epoch = ic, 0, ep
                best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
            else:
                stale += 1
        hist.epochs.append((ep, total / len(X), ic))
        if epochs is None and Zval is not None and stale >= cfg.patience:
            break
    if best_state is not None:
        model.load_state_dict(best_state)
        hist.best_val_ic = best
    elif epochs is not None:
        hist.best_epoch = epochs
    return hist


@dataclass
class TorchPredictor:
    """A trained network with its scaler; ``predict`` takes raw windows."""
    module: nn.Module
    scaler: RobustScaler
    window: int
    arch: dict
    name: str
    seed: int = 0
    history: History | None = None

    def predict(self, X: np.ndarray) -> np.ndarray:
        return _predict(self.module, self.scaler.transform(X))

    def weights_sha256(self) -> str:
        return weights_sha256(self.module)

    def save(self, path: Path) -> str:
        """Write a checkpoint; returns the file's SHA-256."""
        path.parent.mkdir(parents=True, exist_ok=True)
        buf = io.BytesIO()
        torch.save({"state_dict": self.module.state_dict(), "scaler": self.scaler.state(), "window": self.window,
                    "arch": self.arch, "name": self.name, "seed": self.seed}, buf)
        data = buf.getvalue()
        path.write_bytes(data)
        return hashlib.sha256(data).hexdigest()


def load(path: Path, build) -> TorchPredictor:
    """Rebuild a predictor from a checkpoint; ``build(arch)`` makes the empty module."""
    ck = torch.load(io.BytesIO(Path(path).read_bytes()), weights_only=True)
    module = build(ck["arch"])
    module.load_state_dict(ck["state_dict"])
    module.eval()
    return TorchPredictor(module, RobustScaler.from_state(ck["scaler"]), int(ck["window"]), ck["arch"], ck["name"],
                          int(ck["seed"]))
