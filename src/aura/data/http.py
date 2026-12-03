"""A polite HTTP client for exchange archives: rate limited, retried, cached on disk."""

from __future__ import annotations

import hashlib
import json
import logging
import time
from dataclasses import dataclass
from datetime import datetime
from email.utils import parsedate_to_datetime
from pathlib import Path

import requests

log = logging.getLogger(__name__)

# NSE's archive servers reject requests that do not look like a browser.
DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    ),
    "Accept": "*/*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.nseindia.com/",
}


@dataclass(frozen=True)
class FetchResult:
    url: str
    status: str  # "ok" | "not_found"
    path: Path | None = None
    sha256: str | None = None
    from_cache: bool = False
    # Server's Last-Modified time: evidence of when the exchange published the file.
    last_modified: datetime | None = None


class NotFound(Exception):
    pass


class PoliteClient:
    def __init__(
        self,
        delay_seconds: float = 1.5,
        timeout_seconds: float = 30,
        max_retries: int = 3,
        session: requests.Session | None = None,
    ):
        self.delay_seconds = delay_seconds
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self.session = session or requests.Session()
        self.session.headers.update(DEFAULT_HEADERS)
        self._last_request = 0.0
        self.last_headers: dict = {}

    def _wait(self) -> None:
        elapsed = time.monotonic() - self._last_request
        if elapsed < self.delay_seconds:
            time.sleep(self.delay_seconds - elapsed)
        self._last_request = time.monotonic()

    def get_bytes(self, url: str) -> bytes:
        """GET ``url``. Raises NotFound on 404. Other errors (including 403, which usually
        means the request was blocked) are retried with backoff and then raised."""
        attempt = 0
        while True:
            self._wait()
            try:
                resp = self.session.get(url, timeout=self.timeout_seconds)
            except requests.RequestException as exc:
                if attempt >= self.max_retries:
                    raise
                attempt += 1
                backoff = 2**attempt
                log.warning("request error %s (%s); retry %d in %ss", url, exc, attempt, backoff)
                time.sleep(backoff)
                continue
            if resp.status_code == 404:
                raise NotFound(url)
            if resp.status_code == 200:
                self.last_headers = dict(resp.headers)
                return resp.content
            if attempt >= self.max_retries:
                resp.raise_for_status()
                raise RuntimeError(f"unexpected status {resp.status_code} for {url}")
            attempt += 1
            backoff = 2**attempt
            log.warning("HTTP %s for %s; retry %d in %ss", resp.status_code, url, attempt, backoff)
            time.sleep(backoff)

    def fetch_to_cache(self, url: str, dest: Path, refresh: bool = False) -> FetchResult:
        """Download ``url`` to ``dest`` unless it is already cached."""
        meta_path = Path(str(dest) + ".meta.json")
        if dest.is_file() and not refresh:
            return FetchResult(url, "ok", dest, sha256_file(dest), from_cache=True,
                               last_modified=_read_last_modified(meta_path))
        self.last_headers = {}
        try:
            content = self.get_bytes(url)
        except NotFound:
            return FetchResult(url, "not_found")
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix(dest.suffix + ".part")
        tmp.write_bytes(content)
        tmp.replace(dest)
        last_modified = self.last_headers.get("Last-Modified")
        meta_path.write_text(json.dumps({"url": url, "last_modified": last_modified,
                                         "downloaded_at": datetime.now().astimezone().isoformat()}))
        return FetchResult(url, "ok", dest, hashlib.sha256(content).hexdigest(),
                           last_modified=_parse_http_date(last_modified))


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _parse_http_date(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return None


def _read_last_modified(meta_path: Path) -> datetime | None:
    try:
        return _parse_http_date(json.loads(meta_path.read_text()).get("last_modified"))
    except (OSError, ValueError):
        return None
