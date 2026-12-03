from datetime import date

import pytest

from aura import config
from aura.cli import main
from synthetic import CORPORATE_ACTIONS_CSV, NIFTY_CHANGES_CSV, NIFTY_SNAPSHOT_CSV, url_map


@pytest.fixture
def files(tmp_path):
    for url, content in url_map().items():
        (tmp_path / url.rsplit("/", 1)[-1]).write_bytes(content)
    (tmp_path / "ca.csv").write_text(CORPORATE_ACTIONS_CSV)
    (tmp_path / "snap.csv").write_text(NIFTY_SNAPSHOT_CSV)
    (tmp_path / "chg.csv").write_text(NIFTY_CHANGES_CSV)
    # In the synthetic index there are only 2 members before XYZ joins on 2024-07-03.
    (tmp_path / "exc.csv").write_text("index_name,start_date,end_date,size,source\n"
                                      "NIFTY 50,2024-07-01,2024-07-03,2,synthetic test\n")
    return tmp_path


def test_inspect_bhavcopy_needs_no_database(files, capsys):
    zips = sorted(str(p) for p in files.glob("*.zip"))
    assert main(["inspect", "bhavcopy", *zips, "--show", "RELIANCE"]) == 0
    out = capsys.readouterr().out
    assert "format=legacy" in out and "format=udiff" in out and "issues=0" in out
    (files / "bad.csv").write_text("not,a,bhavcopy\n1,2,3\n")
    assert main(["inspect", "bhavcopy", str(files / "bad.csv")]) == 1
    assert "PARSE FAILED" in capsys.readouterr().out


@pytest.mark.db
def test_full_cli_flow(db_url, files, monkeypatch, capsys):
    from aura.db.connection import connect

    with connect(db_url) as c:
        c.execute("DROP SCHEMA public CASCADE; CREATE SCHEMA public;")
        c.commit()
    monkeypatch.setenv("AURA_DATABASE_URL", db_url)
    monkeypatch.setenv("AURA_REPORTS_DIR", str(files / "reports"))
    config.get_settings.cache_clear()
    try:
        zips = sorted(str(p) for p in files.glob("*.zip"))
        steps = [
            ["db", "init"],
            ["ingest", "bhavcopy", "--files", *zips],
            ["build", "calendar"],
            ["ingest", "corporate-actions", str(files / "ca.csv")],
            ["build", "securities"],
            ["ingest", "index", "--snapshot", str(files / "snap.csv"), "--as-of", "2024-07-12",
             "--changes", str(files / "chg.csv")],
            ["build", "membership", "--coverage-start", "2024-07-01", "--expected-size", "3",
             "--exceptions", str(files / "exc.csv")],
            ["universe", "2024-07-04"],
            ["prices", "ABC", "--adjust", "split", "--csv", str(files / "abc.csv")],
            ["report", "publication-times"],
            ["quality"],
        ]
        for argv in steps:
            assert main(argv) == 0, (argv, capsys.readouterr())
        out = capsys.readouterr().out
        assert "Applied migration 0002_day_verification.sql" in out
        assert "ABC, RELIANCE, XYZ" in out
        assert "Verified window: 2024-07-01 to 2024-07-12" in out
        assert "1 explained by official announcements, 0 unexplained" in out
        # Without the exception file the same size warning is unexplained: build fails, gate refuses.
        assert main(["build", "membership", "--coverage-start", "2024-07-01", "--expected-size", "3",
                     "--exceptions", str(files / "none.csv")]) == 1
        assert "UNEXPLAINED" in capsys.readouterr().out
        assert main(["check", "universe", "--start", "2024-07-01", "--end", "2024-07-12",
                     "--expected-size", "3", "--exceptions", str(files / "none.csv")]) == 1
        assert "unexplained membership size" in capsys.readouterr().err
        assert main(["check", "universe", "--start", "2024-07-01", "--end", "2024-07-12",
                     "--expected-size", "3", "--exceptions", str(files / "exc.csv")]) == 0
        assert main(["check", "universe", "--start", "2024-06-01", "--end", "2024-07-12",
                     "--expected-size", "3", "--exceptions", str(files / "exc.csv")]) == 1
        assert "PASSED" in out
        assert (files / "abc.csv").is_file()
        # Expected failures return non-zero with a readable message, not a traceback.
        assert main(["universe", "2020-01-01"]) == 1
        assert "membership unknown before" in capsys.readouterr().err
    finally:
        config.get_settings.cache_clear()
