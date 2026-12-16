import responses

from holoclient.http import make_session
from holoclient.youtube import YT_URL, YouTubeClient


@responses.activate
def test_video_stats_batches_50_ids_and_converts_counts():
    responses.get(
        YT_URL,
        json={
            "items": [
                {"id": "a", "statistics": {"viewCount": "100", "commentCount": "5"}}
            ]
        },
    )
    yt = YouTubeClient(api_key="k", session=make_session(backoff_factor=0))
    rows = list(yt.video_stats(f"id{i}" for i in range(120)))
    assert len(responses.calls) == 3  # 50 + 50 + 20
    assert rows[0] == {
        "video_id": "a",
        "view_count": 100,
        "like_count": None,
        "comment_count": 5,
    }
