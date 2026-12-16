import json
from pathlib import Path

import duckdb
import pytest

from holoclient.client import HolodexClient
from holoclient.http import make_session
from holoclient.models import parse_videos
from holoclient.warehouse import init_schema

DATA = Path(__file__).parent


@pytest.fixture
def raw_videos() -> list[dict]:
    # 3 real Holodex records, hand-edited into the cases the tests rely on
    return json.loads((DATA / "videos.json").read_text(encoding="utf-8"))


@pytest.fixture
def streams(raw_videos):
    return parse_videos(raw_videos)


@pytest.fixture
def con():
    con = duckdb.connect(":memory:")
    init_schema(con)
    yield con
    con.close()


@pytest.fixture
def client() -> HolodexClient:
    # no backoff sleeps and no rate-limit sleeps, so tests stay fast
    return HolodexClient(
        api_key="test-key", session=make_session(backoff_factor=0), min_interval=0
    )
