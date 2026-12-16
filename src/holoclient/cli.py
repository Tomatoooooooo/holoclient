import argparse
import sys

import requests

from holoclient.errors import HolodexError
from holoclient.refresh import refresh_warehouse
from holoclient.youtube import YouTubeClient


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="holoclient")
    sub = parser.add_subparsers(dest="command", required=True)
    ref = sub.add_parser("refresh", help="refresh the DuckDB warehouse")
    ref.add_argument("--db", default="holo.duckdb")
    ref.add_argument(
        "--channel",
        action="append",
        required=True,
        help="YouTube channel id (repeatable)",
    )
    ref.add_argument("--pages", type=int, default=2)
    ref.add_argument("--no-youtube", action="store_true")
    args = parser.parse_args(argv)

    try:
        yt = None if args.no_youtube else YouTubeClient()
        counts = refresh_warehouse(
            args.db, args.channel, youtube=yt, max_pages=args.pages
        )
    except (HolodexError, requests.RequestException) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"upserted {counts['streams']} streams, {counts['stats']} stat rows")
    return 0