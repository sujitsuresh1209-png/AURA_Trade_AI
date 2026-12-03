import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))


@pytest.fixture
def db_url():
    url = os.environ.get("AURA_TEST_DATABASE_URL")
    if not url:
        pytest.skip("AURA_TEST_DATABASE_URL not set")
    # The test wipes the database: refuse anything that is not clearly a test database.
    from psycopg.conninfo import conninfo_to_dict

    if "test" not in (conninfo_to_dict(url).get("dbname") or ""):
        pytest.fail("AURA_TEST_DATABASE_URL must point at a database whose name contains 'test'")
    return url
