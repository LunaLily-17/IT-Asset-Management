"""Shared fixtures for the Auditor (rrm29) tests.

Copied from tests/conftest.py so this folder works on its own: every test gets
its own temporary data folder, so the real database/ files are never touched.
"""
import copy

import pytest

from database import db_json

PASSWORD = "Passw0rd!23"


@pytest.fixture
def data_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("ITAM_DATA_DIR", str(tmp_path))
    monkeypatch.setattr(db_json, "DB_FILE_PATH", tmp_path / "itam_db.json")
    original = copy.deepcopy(db_json.DB)
    with db_json.DB_LOCK:
        db_json.DB.clear()
        db_json.DB.update({name: {} for name in db_json.COLLECTIONS})
    yield tmp_path
    with db_json.DB_LOCK:
        db_json.DB.clear()
        db_json.DB.update(original)


@pytest.fixture
def seeded(data_dir, monkeypatch):
    monkeypatch.setenv("ITAM_SEED_PASSWORD", PASSWORD)
    from database.seed import seed
    seed(PASSWORD)
    return data_dir


@pytest.fixture
def rec(record_property):
    """Attach the columns used in the report tables to the JUnit XML."""
    def _rec(function, test_input, expected, actual):
        record_property("function", function)
        record_property("input", str(test_input))
        record_property("expected", str(expected))
        record_property("actual", str(actual))
    return _rec


@pytest.fixture
def cli(seeded, monkeypatch, capsys):
    """Run the terminal app with scripted keyboard answers against a temporary seed."""
    from terminal import app

    def run(*answers):
        feed = iter(answers)

        def fake_input(prompt=""):
            print(prompt, end="")
            try:
                return next(feed)
            except StopIteration:
                raise EOFError from None

        monkeypatch.setattr("builtins.input", fake_input)
        code = app.main()
        return code, capsys.readouterr().out

    return run
