"""Experiment configuration (TOML), validated, with a content hash for reproducibility."""
from __future__ import annotations

import hashlib
import tomllib
from dataclasses import dataclass
from datetime import date
from pathlib import Path

# The six accepted ranges of the restricted Phase 1 approval. A configuration may run a
# subset, but never a range that is not one of these.
ACCEPTED_RANGES = (
    (date(2023, 1, 2), date(2024, 1, 9)), (date(2024, 1, 10), date(2025, 1, 3)),
    (date(2025, 1, 6), date(2025, 10, 13)), (date(2025, 10, 14), date(2025, 11, 14)),
    (date(2025, 11, 17), date(2025, 12, 4)), (date(2025, 12, 5), date(2026, 12, 3)),
)


@dataclass(frozen=True)
class ExperimentConfig:
    raw: dict
    path: Path
    sha256: str

    @property
    def ranges(self) -> list[tuple[date, date]]:
        return [(date.fromisoformat(a), date.fromisoformat(b)) for a, b in self.raw["ranges"]]

    @property
    def holdout(self) -> int:
        return int(self.raw["holdout_range"])

    def __getitem__(self, key):
        return self.raw[key]


def load(path: Path) -> ExperimentConfig:
    text = Path(path).read_bytes()
    raw = tomllib.loads(text.decode())
    cfg = ExperimentConfig(raw, Path(path), hashlib.sha256(text).hexdigest())
    if raw.get("index") != "NIFTY 50":
        raise ValueError("Phase 2 is restricted to the NIFTY 50 universe")
    for r in cfg.ranges:
        if r not in ACCEPTED_RANGES:
            raise ValueError(f"range {r[0]}..{r[1]} is not one of the six accepted ranges")
    if len(set(cfg.ranges)) != len(cfg.ranges):
        raise ValueError("duplicate range")
    if not 1 <= cfg.holdout <= len(cfg.ranges) or cfg.holdout != len(cfg.ranges):
        raise ValueError("the holdout must be the last (most recent) configured range")
    return cfg


PHASE3_MODELS = ("linear", "mlp", "xgboost_excess", "gru", "lstm")


def load_phase3(path: Path) -> ExperimentConfig:
    """Phase 3 configuration. Every accepted range has already been examined in Phase 2, so a
    Phase 3 configuration must declare itself exploratory and may not name a holdout: no
    result on these ranges can be presented as independent out-of-sample validation."""
    text = Path(path).read_bytes()
    raw = tomllib.loads(text.decode())
    cfg = ExperimentConfig(raw, Path(path), hashlib.sha256(text).hexdigest())
    if raw.get("index") != "NIFTY 50":
        raise ValueError("Phase 3 is restricted to the NIFTY 50 universe")
    if raw.get("validation_status") != "exploratory":
        raise ValueError('Phase 3 results on the accepted ranges are exploratory: set validation_status = "exploratory"')
    if any("holdout" in k for k in raw) or any("holdout" in k for f in raw.get("folds", []) for k in f):
        raise ValueError("a Phase 3 configuration may not declare a holdout: every accepted range was examined in Phase 2")
    for r in cfg.ranges:
        if r not in ACCEPTED_RANGES:
            raise ValueError(f"range {r[0]}..{r[1]} is not one of the six accepted ranges")
    if len(set(cfg.ranges)) != len(cfg.ranges):
        raise ValueError("duplicate range")
    n = len(cfg.ranges)
    for f in raw.get("folds", []):
        train, test = [int(k) for k in f["train"]], int(f["test"])
        if not train or not all(1 <= k <= n for k in [*train, test]):
            raise ValueError(f"fold {f.get('name')}: range number out of bounds")
        if max(cfg.ranges[k - 1][1] for k in train) >= cfg.ranges[test - 1][0]:
            raise ValueError(f"fold {f.get('name')}: training ranges must all end before the test range starts")
    unknown = set(raw.get("models", {})) - set(PHASE3_MODELS)
    if unknown:
        raise ValueError(f"models not authorised in Phase 3 stages 3.1-3.3: {sorted(unknown)}")
    return cfg
