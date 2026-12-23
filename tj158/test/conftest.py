"""Gives each System Admin test its own temporary data."""
import copy

import pytest

from database import db_json
from database.seed import seed
from database.user_repository import UserRepository
from services import audit_service
from services.user_service import UserService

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
    seed(PASSWORD)
    return data_dir


@pytest.fixture
def users(seeded):
    return UserService(UserRepository(), audit_logger=audit_service.record_event)


@pytest.fixture
def cli(seeded, monkeypatch, capsys):
    """Run the terminal app with a list of prepared answers and temporary demo data."""
    from terminal import app

    def run(*answers, login=("tino", PASSWORD)):
        feed = iter([*login, *answers])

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
