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
