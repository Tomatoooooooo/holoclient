import dataclasses

from holoclient.warehouse import upsert_streams


def count(con) -> int:
    return con.execute("SELECT count(*) FROM streams").fetchone()[0]


def test_upsert_is_idempotent(con, streams):
    upsert_streams(con, streams)
    upsert_streams(con, streams)
    assert count(con) == 3


def test_upsert_updates_changed_rows(con, streams):
    upsert_streams(con, streams)
    renamed = dataclasses.replace(streams[0], title="new title")
    upsert_streams(con, [renamed])
    title = con.execute(
        "SELECT title FROM streams WHERE id = ?", [streams[0].id]
    ).fetchone()[0]
    assert title == "new title"
    assert count(con) == 3


def test_duplicate_ids_in_one_batch(con, streams):
    upsert_streams(con, [streams[0], streams[0]])
    assert count(con) == 1
