from datetime import date, time

import pandas as pd
import pytest

from aura.calendar import IST, eod_available_at
from aura.data.bhavcopy import UDIFF_START, parse_csv
from aura.data.continuity import Continuity, classify_days, compute_continuity
from synthetic import HOLIDAY, TRADING_DAYS, legacy_csv, udiff_csv


def prices(days=TRADING_DAYS):
    return pd.concat([parse_csv(udiff_csv(d) if d >= UDIFF_START else legacy_csv(d)) for d in days],
                     ignore_index=True)


def test_continuous_across_a_real_holiday():
    cont = compute_continuity(prices())
    assert all(c.continuous for c in cont), [(c.trade_date, c.match_rate) for c in cont]
    across = next(c for c in cont if c.trade_date == date(2024, 7, 8))
    assert across.prev_date == date(2024, 7, 4)  # 5 July (holiday) skipped, prices still line up


def test_detects_a_missing_session():
    days = [d for d in TRADING_DAYS if d != date(2024, 7, 10)]
    gap = next(c for c in compute_continuity(prices(days)) if c.trade_date == date(2024, 7, 11))
    assert gap.prev_date == date(2024, 7, 9) and not gap.continuous and gap.match_rate < 0.5


def C(prev, d, compared=50, matched=50):
    return Continuity(prev, d, compared, matched)


def test_classify_days():
    d = [date(2024, 1, k) for k in range(1, 9)]
    attempts = {d[0]: "ok", d[1]: "not_found", d[2]: "ok", d[3]: "not_found", d[4]: "ok",
                d[5]: "not_found", d[6]: "ok", d[7]: "not_found"}
    cont = [C(d[0], d[2]), C(d[2], d[4], matched=3), C(d[4], d[6], compared=5, matched=5)]
    out = classify_days(attempts, cont)
    assert out[d[0]] == "trading"
    assert out[d[1]] == "holiday_verified"
    assert out[d[3]] == "missing_suspected"
    assert out[d[5]] == "unverified"  # too few stocks to judge
    assert out[d[7]] == "unverified"  # no later session yet
    assert classify_days({d[0]: "not_found", d[1]: "ok"}, [])[d[0]] == "unverified"  # nothing before


def test_eod_time_is_configurable(monkeypatch):
    assert eod_available_at(HOLIDAY, time(19, 30)).hour == 19
    assert eod_available_at(HOLIDAY).tzinfo == IST
    from aura import config

    monkeypatch.setenv("AURA_EOD_AVAILABLE_TIME", "20:15")
    config.get_settings.cache_clear()
    try:
        assert config.get_settings().eod_available_time == time(20, 15)
    finally:
        config.get_settings.cache_clear()


def test_last_modified_is_captured_and_survives_cache(tmp_path):
    from aura.data.http import PoliteClient

    class Resp:
        status_code = 200
        content = b"zipbytes"
        headers = {"Last-Modified": "Mon, 01 Jul 2024 12:45:10 GMT"}

    class Session:
        headers: dict = {}

        def get(self, url, timeout):
            return Resp()

    client = PoliteClient(delay_seconds=0, session=Session())
    dest = tmp_path / "f.zip"
    first = client.fetch_to_cache("https://x/f.zip", dest)
    assert first.last_modified.astimezone(IST).strftime("%H:%M") == "18:15"
    again = client.fetch_to_cache("https://x/f.zip", dest)
    assert again.from_cache and again.last_modified == first.last_modified


def test_migrations_are_discoverable():
    from aura.db.connection import migrations

    assert [v for v, _, _ in migrations()][:1] == [2]
