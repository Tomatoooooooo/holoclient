import duckdb

from holoclient.client import HolodexClient
from holoclient.warehouse import init_schema, upsert_stats, upsert_streams
from holoclient.youtube import YouTubeClient


def refresh_warehouse(
    db_path: str,
    channel_ids: list[str],
    *,
    holodex: HolodexClient | None = None,
    youtube: YouTubeClient | None = None,
    max_pages: int | None = 2,
) -> dict[str, int]:
    """Pull recent streams + their YouTube stats into DuckDB. Safe to re-run."""
    holodex = holodex or HolodexClient()
    counts = {"streams": 0, "stats": 0}
    with duckdb.connect(db_path) as con:
        init_schema(con)
        streams = [
            s for cid in channel_ids for s in holodex.streams(cid, max_pages=max_pages)
        ]
        counts["streams"] = upsert_streams(con, streams)
        if youtube is not None:
            stats = youtube.video_stats(s.id for s in streams)
            counts["stats"] = upsert_stats(con, stats)
    return counts
