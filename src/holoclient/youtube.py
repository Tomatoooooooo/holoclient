import os
from collections.abc import Iterable, Iterator
from itertools import batched
from typing import Any

import requests

from holoclient.errors import MissingAPIKeyError
from holoclient.http import RateLimiter, make_session

YT_URL = "https://www.googleapis.com/youtube/v3/videos"
MAX_IDS = 50  # videos.list accepts up to 50 ids per call, 1 quota unit each


def _int(value: str | None) -> int | None:
    return int(value) if value is not None else None


class YouTubeClient:
    def __init__(
        self, api_key: str | None = None, *, session: requests.Session | None = None
    ) -> None:
        self.key = api_key or os.environ.get("YOUTUBE_API_KEY")
        if not self.key:
            raise MissingAPIKeyError("Set the YOUTUBE_API_KEY environment variable")
        self.session = session or make_session()
        self.limiter = RateLimiter(0.1)

    def video_stats(self, video_ids: Iterable[str]) -> Iterator[dict[str, Any]]:
        for chunk in batched(video_ids, MAX_IDS, strict=False):
            self.limiter.wait()
            resp = self.session.get(
                YT_URL,
                params={"part": "statistics", "id": ",".join(chunk)},
                # key goes in a header: URLs show up in error messages
                headers={"X-goog-api-key": self.key},
                timeout=30,
            )
            resp.raise_for_status()
            for item in resp.json().get("items", []):
                # counts arrive as strings; statistics can be absent entirely
                s = item.get("statistics", {})
                yield {
                    "video_id": item["id"],
                    "view_count": _int(s.get("viewCount")),
                    "like_count": _int(s.get("likeCount")),  # absent if hidden
                    "comment_count": _int(s.get("commentCount")),
                }
