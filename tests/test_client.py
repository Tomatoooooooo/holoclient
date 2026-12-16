import pytest
import requests
import responses

from holoclient.client import BASE_URL, PAGE_LIMIT, HolodexClient
from holoclient.errors import MissingAPIKeyError

VIDEOS = f"{BASE_URL}/videos"


def fake_page(n: int, start: int = 0) -> list[dict]:
    return [{"id": f"v{start + i}"} for i in range(n)]


def test_missing_key_raises(monkeypatch):
    monkeypatch.delenv("HOLODEX_API_KEY", raising=False)
    with pytest.raises(MissingAPIKeyError):
        HolodexClient()


def test_key_read_from_env(monkeypatch):
    monkeypatch.setenv("HOLODEX_API_KEY", "from-env")
    assert HolodexClient().session.headers["X-APIKEY"] == "from-env"


@responses.activate
def test_pagination_stops_on_short_page(client):
    responses.get(VIDEOS, json=fake_page(PAGE_LIMIT))
    responses.get(VIDEOS, json=fake_page(3, start=PAGE_LIMIT))
    vids = list(client.iter_videos(channel_id="UC1"))
    assert len(vids) == PAGE_LIMIT + 3
    assert len(responses.calls) == 2
    assert "offset=50" in responses.calls[1].request.url


@responses.activate
def test_max_pages_caps_requests(client):
    responses.get(VIDEOS, json=fake_page(PAGE_LIMIT))
    list(client.iter_videos(max_pages=1))
    assert len(responses.calls) == 1


@responses.activate
def test_retries_429_then_succeeds(client):
    responses.get(VIDEOS, status=429)
    responses.get(VIDEOS, json=fake_page(2))
    assert len(list(client.iter_videos())) == 2
    assert len(responses.calls) == 2


@responses.activate
def test_gives_up_after_repeated_500s(client):
    responses.get(VIDEOS, status=500)
    with pytest.raises(requests.exceptions.RetryError):
        list(client.iter_videos())
