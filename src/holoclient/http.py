import time

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

RETRY_STATUSES = (429, 500, 502, 503, 504)


def make_session(total: int = 5, backoff_factor: float = 1.0) -> requests.Session:
    """A requests Session that retries 429/5xx with exponential backoff."""
    retry = Retry(
        total=total,
        backoff_factor=backoff_factor,  # sleeps 0s, 2s, 4s, 8s... (factor=1)
        status_forcelist=RETRY_STATUSES,
        allowed_methods=frozenset({"GET"}),
        respect_retry_after_header=True,
    )
    session = requests.Session()
    session.mount("https://", HTTPAdapter(max_retries=retry))
    return session


class RateLimiter:
    """Make sure at least `min_interval` seconds pass between calls."""

    def __init__(self, min_interval: float) -> None:
        self.min_interval = min_interval
        self._last = 0.0

    def wait(self) -> None:
        elapsed = time.monotonic() - self._last
        if elapsed < self.min_interval:
            time.sleep(self.min_interval - elapsed)
        self._last = time.monotonic()
