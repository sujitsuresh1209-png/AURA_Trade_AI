"""Phase 3 networks and the model fitter (SYNTHETIC data; needs the optional torch extra)."""
from pathlib import Path

import numpy as np
import pytest

torch = pytest.importorskip("torch")

from test_features_strategies import walk

from aura.experiments import configuration
from aura.experiments import deep_walk_forward as D
from aura.models import sequences as S
from aura.models.deep import base, networks
from aura.models.scaling import RobustScaler

ROOT = Path(__file__).resolve().parents[1]
F = len(S.INPUT_FEATURES)
FAST = base.TrainConfig(max_epochs=6, patience=3, batch_size=64, threads=1)


def arch(kind, window=8, hidden=8, layers=1):
    return {"kind": kind, "n_features": F, "window": window, "hidden": hidden, "layers": layers, "dropout": 0.2}


def toy(n=400, window=8, seed=0):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, window, F)).astype(np.float32)
    y = X[:, -1, 0] - 0.5 * X[:, -3, 1] + 0.1 * rng.normal(size=n)
    return X, y, np.repeat(np.arange(n // 20), 20)


@pytest.mark.parametrize("kind", ["mlp", "gru", "lstm"])
def test_forward_shapes(kind):
    m = networks.build(arch(kind, layers=2))
    assert m(torch.zeros(5, 8, F)).shape == (5,)


@pytest.mark.parametrize("kind", ["mlp", "gru", "lstm"])
def test_same_seed_gives_identical_weights_and_another_seed_does_not(kind):
    X, y, _ = toy()

    def fit(seed):
        base.seed_everything(seed, 1)
        m = networks.build(arch(kind))
        base.train(m, X, y, FAST, seed, epochs=3)
        return base.weights_sha256(m)

    assert fit(0) == fit(0) != fit(1)


@pytest.mark.parametrize("kind", ["mlp", "gru", "lstm"])
def test_a_small_network_learns_a_toy_signal(kind):
    X, y, d = toy(800)
    base.seed_everything(0, 1)
    m = networks.build(arch(kind, hidden=16))
    h = base.train(m, X, y, base.TrainConfig(batch_size=64, lr=3e-3, threads=1), 0, epochs=25)
    assert h.epochs[-1][1] < 0.5 * h.epochs[0][1]
    ic = base.daily_rank_ic(d, base._predict(m, X), y)
    assert ic.mean() > 0.8


def test_early_stopping_restores_the_best_validation_epoch():
    X, y, _days = toy(600)
    Xv, yv, dv = toy(200, seed=1)
    base.seed_everything(0, 1)
    m = networks.build(arch("gru"))
    h = base.train(m, X, y, base.TrainConfig(max_epochs=15, patience=3, batch_size=64, threads=1), 0, Xv, yv, dv)
    ics = [e[2] for e in h.epochs]
    assert h.best_epoch == 1 + int(np.nanargmax(ics)) and h.best_val_ic == pytest.approx(max(ics))
    now = base.daily_rank_ic(dv, base._predict(m, Xv), yv).mean()
    assert now == pytest.approx(h.best_val_ic)
    assert len(h.epochs) < 15 or h.best_epoch >= 12


def test_checkpoint_round_trip_with_hashes(tmp_path):
    X, y, _days = toy()
    base.seed_everything(0, 1)
    a = arch("lstm")
    m = networks.build(a)
    base.train(m, X, y, FAST, 0, epochs=2)
    sc = RobustScaler(S.MARKET_CHANNELS).fit(np.random.default_rng(0).normal(size=(50, 3)))
    p = base.TorchPredictor(m, sc, 8, a, "lstm", 0)
    sha = p.save(tmp_path / "m.pt")
    q = base.load(tmp_path / "m.pt", networks.build)
    import hashlib
    assert sha == hashlib.sha256((tmp_path / "m.pt").read_bytes()).hexdigest()
    assert q.weights_sha256() == p.weights_sha256()
    np.testing.assert_array_equal(q.predict(X), p.predict(X))


def test_model_fitter_end_to_end_on_synthetic_ranges(tmp_path):
    cfg = configuration.load_phase3(ROOT / "experiments" / "phase3.toml")
    raw = dict(cfg.raw)
    raw["training"] = {**raw["training"], "seeds": [0, 1], "max_epochs": 3, "patience": 2, "threads": 1}
    raw["models"] = {"linear": {"windows": [20], "alpha": [1.0, 100.0]}, "mlp": {"windows": [20], "hidden": [8]},
                     "gru": {"windows": [20], "hidden": [8], "layers": [1]},
                     "xgboost_excess": {"windows": [20]}}
    cfg = configuration.ExperimentConfig(raw, cfg.path, "test")
    train = {20: S.concat([S.samples(S.range_steps(walk(160, 8, seed=s), k, 10), 20).labelled()
                           for k, s in ((1, 50), (2, 51))])}
    fitter = D.ModelFitter(cfg, tmp_path)
    test = S.samples(S.range_steps(walk(120, 8, seed=52), 3, 10), 20)
    for kind in ("linear", "mlp", "gru", "xgboost_excess"):
        pred, info, refit = fitter.fit(kind, train, "T")
        assert len(info["checkpoints"]) == (1 if kind == "linear" else 2)
        assert all(Path(c["path"]).exists() and len(c["file_sha256"]) == 64 for c in info["checkpoints"])
        s = D.predict_by_date(pred, test)
        assert np.isfinite(s).all() and len(s) == len(test)
        # Selection never saw the test range: the split ends inside the training sessions.
        assert info["split"]["validation_start"] <= str(max(train[20].dates))
        assert np.isfinite(D.predict_by_date(refit(D.shuffled_within_dates(train[20], 1)), test)).all()
