"""Runtime configuration, read from environment variables (and an optional .env file)."""

from __future__ import annotations

import os
from functools import lru_cache
from datetime import time
from pathlib import Path

from pydantic import BaseModel, Field


def _load_dotenv(path: Path) -> None:
    """Minimal .env loader: KEY=VALUE lines; existing environment variables win."""
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


class Settings(BaseModel):
    database_url: str = Field(default="postgresql://aura:aura@localhost:5432/aura")
    data_dir: Path = Field(default=Path("./data"))
    request_delay_seconds: float = Field(default=1.5, ge=0)
    request_timeout_seconds: float = Field(default=30, gt=0)
    max_retries: int = Field(default=3, ge=0)
    # Bhavcopy series kept in the database. EQ = normal equity; BE/BZ = trade-for-trade
    # segments a stock can be moved into. The raw zip files keep every series.
    series_filter: tuple[str, ...] = ("EQ", "BE", "BZ")

    @property
    def raw_dir(self) -> Path:
        return self.data_dir / "raw"

    reports_dir: Path = Field(default=Path("./reports"))
    # Earliest IST time end-of-day data for a trade date may be used. An assumption to be
    # checked against real publication times: run `aura report publication-times`.
    eod_available_time: time = Field(default=time(23, 59))


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    _load_dotenv(Path.cwd() / ".env")
    env = os.environ
    kwargs: dict = {}
    if "AURA_DATABASE_URL" in env:
        kwargs["database_url"] = env["AURA_DATABASE_URL"]
    if "AURA_DATA_DIR" in env:
        kwargs["data_dir"] = Path(env["AURA_DATA_DIR"])
    if "AURA_REPORTS_DIR" in env:
        kwargs["reports_dir"] = Path(env["AURA_REPORTS_DIR"])
    if "AURA_EOD_AVAILABLE_TIME" in env:
        kwargs["eod_available_time"] = time.fromisoformat(env["AURA_EOD_AVAILABLE_TIME"])
    if "AURA_REQUEST_DELAY_SECONDS" in env:
        kwargs["request_delay_seconds"] = float(env["AURA_REQUEST_DELAY_SECONDS"])
    return Settings(**kwargs)


def reference_path(name: str, default: Path) -> Path:
    """Path of a reference CSV: ``$AURA_REFERENCE_DIR/name`` when that variable is set (used
    only for a sealed dataset's separate reference files), else ``default`` (the repository's
    reference/ directory). Read at call time."""
    d = os.environ.get("AURA_REFERENCE_DIR")
    return Path(d) / name if d else default
