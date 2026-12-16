from holoclient import cli


def test_cli_refresh_calls_warehouse(monkeypatch, capsys):
    seen = {}

    def fake_refresh(db, channels, **kw):
        seen.update(db=db, channels=channels, **kw)
        return {"streams": 7, "stats": 0}

    monkeypatch.setattr(cli, "refresh_warehouse", fake_refresh)
    code = cli.main(["refresh", "--channel", "UC1", "--no-youtube", "--db", "x.duckdb"])
    assert code == 0
    assert seen["channels"] == ["UC1"] and seen["db"] == "x.duckdb"
    assert "upserted 7 streams" in capsys.readouterr().out
