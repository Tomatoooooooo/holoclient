import duckdb
import responses

from holoclient.client import BASE_URL
from holoclient.refresh import refresh_warehouse
from holoclient.youtube import YT_URL, YouTubeClient


@responses.activate
def test_refresh_end_to_end_twice(tmp_path, client, raw_videos):
    responses.get(f"{BASE_URL}/videos", json=raw_videos)  # short page -> stop
    responses.get(
        YT_URL,
        json={
            "items": [
                {
                    "id": raw_videos[0]["id"],
                    "statistics": {"viewCount": "1000", "likeCount": "90"},
                }
            ]
        },
    )
    yt = YouTubeClient(api_key="k")
    db = str(tmp_path / "holo.duckdb")

    first = refresh_warehouse(db, ["UC1"], holodex=client, youtube=yt)
    second = refresh_warehouse(db, ["UC1"], holodex=client, youtube=yt)

    assert first == second == {"streams": 3, "stats": 1}
    with duckdb.connect(db) as con:
        assert con.execute("SELECT count(*) FROM streams").fetchone()[0] == 3
        assert con.execute("SELECT count(*) FROM video_stats").fetchone()[0] == 1
