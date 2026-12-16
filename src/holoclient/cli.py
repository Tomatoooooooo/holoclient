import argparse
import sys
from pathlib import Path

import duckdb
import requests

from holoclient.errors import HolodexError
from holoclient.refresh import refresh_warehouse
from holoclient.youtube import YouTubeClient


def view_warehouse(db_path: str) -> int:
    """Open the warehouse in DuckDB's browser viewer until Enter is pressed."""
    # connect() would silently create an empty database for a wrong path
    if not Path(db_path).exists():
        print(f"error: {db_path} not found, run refresh first", file=sys.stderr)
        return 1
    try:
        with duckdb.connect(db_path, read_only=True) as con:
            row = con.execute("CALL start_ui()").fetchone()
            message = row[0] if row else ""
            # an older viewer on the same port would show its data, not ours
            if "already running" in message:
                print(f"error: {message}. Close it and try again.", file=sys.stderr)
                return 1
            print(message)
            try:
                input("Press Enter to stop the viewer.")
            except EOFError, KeyboardInterrupt:
                print()
    except duckdb.Error as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


def _non_negative_int(value: str) -> int:
    n = int(value)
    if n < 0:
        raise argparse.ArgumentTypeError(f"must be 0 or more, got {n}")
    return n


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="holoclient")
    sub = parser.add_subparsers(dest="command", required=True)
    ref = sub.add_parser("refresh", help="refresh the DuckDB warehouse")
    ref.add_argument(
        "--db", default="holo.duckdb", help="DuckDB file (default: %(default)s)"
    )
    ref.add_argument(
        "--channel",
        action="append",
        required=True,
        help="YouTube channel id (repeatable)",
    )
    ref.add_argument(
        "--pages",
        type=_non_negative_int,
        default=2,
        help="pages of 50 streams per channel, 0 for all (default: %(default)s)",
    )
    ref.add_argument(
        "--no-youtube",
        action="store_true",
        help="skip YouTube view/like/comment counts",
    )
    view = sub.add_parser("view", help="browse the warehouse in your web browser")
    view.add_argument(
        "--db", default="holo.duckdb", help="DuckDB file (default: %(default)s)"
    )
    args = parser.parse_args(argv)

    if args.command == "view":
        return view_warehouse(args.db)

    try:
        yt = None if args.no_youtube else YouTubeClient()
        counts = refresh_warehouse(
            args.db, args.channel, youtube=yt, max_pages=args.pages
        )
    except (HolodexError, requests.RequestException, duckdb.Error) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"upserted {counts['streams']} streams, {counts['stats']} stat rows")
    return 0
