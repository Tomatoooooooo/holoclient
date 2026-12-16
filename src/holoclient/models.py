from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from holoclient.errors import HolodexParseError

REQUIRED = ("id", "title", "type", "status", "channel")


def _dt(s: str | None) -> datetime | None:
    """Turn '2026-12-01T12:00:00.000Z' into a timezone-aware datetime."""
    return datetime.fromisoformat(s) if s else None


@dataclass(frozen=True)
class Stream:
    id: str
    title: str
    type: str
    status: str
    channel_id: str
    channel_name: str
    topic_id: str | None = None
    duration: int | None = None
    published_at: datetime | None = None
    available_at: datetime | None = None
    start_actual: datetime | None = None
    end_actual: datetime | None = None

    @property
    def is_collab(self) -> bool:
        title = self.title.lower()
        return "collab" in title or "コラボ" in title


def parse_video(raw: dict[str, Any]) -> Stream:
    """Build a Stream from one Holodex video record."""
    missing = [k for k in REQUIRED if k not in raw]
    if missing:
        raise HolodexParseError(f"video {raw.get('id', '?')} missing {missing}")
    try:
        channel = raw["channel"]
        return Stream(
            id=raw["id"],
            title=raw["title"],
            type=raw["type"],
            status=raw["status"],
            channel_id=channel["id"],
            channel_name=channel.get("english_name") or channel["name"],
            topic_id=raw.get("topic_id"),
            duration=raw.get("duration"),
            published_at=_dt(raw.get("published_at")),
            available_at=_dt(raw.get("available_at")),
            start_actual=_dt(raw.get("start_actual")),
            end_actual=_dt(raw.get("end_actual")),
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise HolodexParseError(f"video {raw.get('id', '?')}: {exc!r}") from exc


def parse_videos(raws: Iterable[dict[str, Any]]) -> list[Stream]:
    return [parse_video(r) for r in raws]
