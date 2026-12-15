import json
from pathlib import Path

import pytest

from holoclient.models import parse_videos

DATA = Path(__file__).parent


@pytest.fixture
def raw_videos() -> list[dict]:
    return json.loads((DATA / "videos.json").read_text(encoding="utf-8"))


@pytest.fixture
def streams(raw_videos):
    return parse_videos(raw_videos)
