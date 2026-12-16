import logging
import os
from collections.abc import Iterator
from typing import Any

import requests

from holoclient.errors import HolodexParseError, MissingAPIKeyError
from holoclient.http import RateLimiter, make_session
from holoclient.models import Stream, parse_video

logger = logging.getLogger(__name__)

BASE_URL = "https://holodex.net/api/v2"
PAGE_LIMIT = 50  # Holodex's max page size

class HolodexClient:
    def __init__(
            self,
            api_key: str | None = None,
            *,
            session: requests.Session | None = None,
            min_interval: float = 0.5,
    ) -> None:
        key = api_key or os.environ.get("HOLODEX_API_KEY")
        if not key:
            raise MissingAPIKeyError("Set the HOLODEX_API_KEY environment variable")
        self.session = session or make_session()
        self.session.headers.update({"X-APIKEY": key})
        self.limiter = RateLimiter(min_interval)

    def _get(self, path: str, **params: Any) -> Any:
        self.limiter.wait()
        resp = self.session.get(f"{BASE_URL}{path}",params = params, timeout = 30)
        resp.raise_for_status()

        return resp.json()

    def iter_videos(
        self, *, max_pages: int | None = None, **filters: Any
    ) -> Iterator[dict]:
        """Yield raw video dicts page by page until a page comes back short."""
        offset, pages = 0, 0
        while True:
            page = self._get("/videos", limit=PAGE_LIMIT, offset=offset, **filters)
            yield from page
            pages += 1
            if len(page) < PAGE_LIMIT or (max_pages and pages >= max_pages):
                return
            offset += PAGE_LIMIT

    def streams(self, channel_id: str, **kw: Any) -> Iterator[Stream]:
        raws = self.iter_videos(
            channel_id=channel_id,
            type="stream",
            status="past",
            include="live_info",
            **kw,
        )
        for raw in raws:
            try:
                stream = parse_video(raw)
            except HolodexParseError as exc:
                logger.warning("skipping record: %s", exc)
                continue
            yield stream