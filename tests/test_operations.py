import runpy
import sqlite3
import tempfile
from contextlib import closing

import pytest

from app import config, db


def test_config_defaults_and_environment_overrides(monkeypatch):
    monkeypatch.delenv("SPLITBILL_DB", raising=False)
    monkeypatch.delenv("SPLITBILL_CURRENCY", raising=False)
    assert config.database_path() == "splitbill.db"
    assert config.currency_label() == "Rs"

    monkeypatch.setenv("SPLITBILL_DB", "dinner.db")
    monkeypatch.setenv("SPLITBILL_CURRENCY", "INR")
    assert config.database_path() == "dinner.db"
    assert config.currency_label() == "INR"


def test_database_initialization_closes_connection_on_error(tmp_path, monkeypatch):
    db_path = tmp_path / "unreadable.db"
    db_path.write_bytes(b"This file is not a SQLite database.")
    with closing(sqlite3.connect(db_path)) as conn:
        monkeypatch.setattr(db.sqlite3, "connect", lambda _path: conn)

        with pytest.raises(sqlite3.DatabaseError, match="not a database"):
            db.get_conn()

        with pytest.raises(sqlite3.ProgrammingError, match="closed"):
            conn.execute("SELECT 1")


def test_demo_prints_the_dinner_settlement(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    monkeypatch.setenv("SPLITBILL_DB", str(tmp_path / "original.db"))

    runpy.run_module("app.demo", run_name="__main__")

    introduction, *payments = capsys.readouterr().out.splitlines()
    assert introduction.startswith("Asha paid ₹100.00 for dinner.")
    assert sorted(payments) == ["Dev pays Asha ₹34.00", "Rhea pays Asha ₹33.00"]
