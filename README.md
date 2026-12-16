# holoclient

Pulls past streams from the Holodex API and view/like/comment counts from
the YouTube Data API into a DuckDB warehouse. Safe to run repeatedly.

## Setup
1. Install [uv](https://docs.astral.sh/uv/), then run `uv sync`.
2. Create `.env` (never commit it):

   ```
   HOLODEX_API_KEY=...   # holodex.net account settings
   YOUTUBE_API_KEY=...   # Google Cloud console, YouTube Data API v3
   ```

## Refresh the warehouse

```
uv run --env-file .env holoclient refresh --channel UC1DCedRgGHBdm81E1llLhOQ --db holo.duckdb
```

Options: `--channel` (repeatable), `--db PATH` (default `holo.duckdb`),
`--pages N` (50 streams per page, default 2, `0` for all), `--no-youtube`.

## View the warehouse

```
uv run holoclient view
```

Opens `holo.duckdb` read-only in your web browser. Press Enter in the terminal
to stop it, and do that before the next refresh. Use `--db PATH` for another
file.

## Develop

```
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run mypy --strict src
```