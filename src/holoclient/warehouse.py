from collections.abc import Iterable
from dataclasses import asdict

import duckdb

from holoclient.models import Stream

SCHEMA = """
CREATE TABLE IF NOT EXISTS streams (
    id            VARCHAR PRIMARY KEY,
    title         VARCHAR NOT NULL,
    type          VARCHAR,
    status        VARCHAR,
    channel_id    VARCHAR,
    channel_name  VARCHAR,
    topic_id      VARCHAR,
    duration      INTEGER,
    published_at  TIMESTAMPTZ,
    available_at  TIMESTAMPTZ,
    start_actual  TIMESTAMPTZ,
    end_actual    TIMESTAMPTZ
);
CREATE TABLE IF NOT EXISTS video_stats (
    video_id      VARCHAR PRIMARY KEY,
    view_count    BIGINT,
    like_count    BIGINT,
    comment_count BIGINT,
    fetched_at    TIMESTAMPTZ DEFAULT current_timestamp
);
"""

COLS = [
    "id",
    "title",
    "type",
    "status",
    "channel_id",
    "channel_name",
    "topic_id",
    "duration",
    "published_at",
    "available_at",
    "start_actual",
    "end_actual",
]


def init_schema(con: duckdb.DuckDBPyConnection) -> None:
    con.execute(SCHEMA)


def upsert_streams(con: duckdb.DuckDBPyConnection, streams: Iterable[Stream]) -> int:
    # De-duplicate by id first: DuckDB won't promise which of two
    # same-key rows in ONE insert wins.
    unique = {s.id: s for s in streams}
    rows = [tuple(asdict(s)[c] for c in COLS) for s in unique.values()]
    if not rows:
        return 0
    updates = ", ".join(f"{c} = EXCLUDED.{c}" for c in COLS if c != "id")
    con.executemany(
        f"INSERT INTO streams ({', '.join(COLS)}) "
        f"VALUES ({', '.join('?' * len(COLS))}) "
        f"ON CONFLICT (id) DO UPDATE SET {updates}",
        rows,
    )
    return len(rows)


def upsert_stats(con: duckdb.DuckDBPyConnection, stats: Iterable[dict]) -> int:
    rows = [
        (s["video_id"], s["view_count"], s["like_count"], s["comment_count"])
        for s in stats
    ]
    if not rows:
        return 0
    con.executemany(
        "INSERT INTO video_stats (video_id, view_count, like_count, comment_count) "
        "VALUES (?, ?, ?, ?) ON CONFLICT (video_id) DO UPDATE SET "
        "view_count = EXCLUDED.view_count, like_count = EXCLUDED.like_count, "
        "comment_count = EXCLUDED.comment_count, fetched_at = now()",
        rows,
    )
    return len(rows)
