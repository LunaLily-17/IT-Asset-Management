"""Terminal tests for the System Administrator stories (#20-#28).

Keyboard input is simulated by the `cli` fixture (see tests/conftest.py).
These tests pass after all SA patches have been applied, because login (#25)
and the later menu actions are added in later patches.
"""
import pytest

from database.user_repository import UserRepository
from services.user_service import UserService
from terminal import app
from tests_support import PASSWORD

ADMIN = ("tino", PASSWORD)
EMPLOYEE = ("franklin", PASSWORD)


def users():
    return UserService(UserRepository())


def test_no_users_tells_you_to_seed(data_dir, monkeypatch, capsys, rec):
    monkeypatch.setattr("builtins.input", lambda prompt="": (_ for _ in ()).throw(EOFError))
    code = app.main()
    out = capsys.readouterr().out
    rec("terminal/app.py::main", "empty data folder", "exit code 1 + seed hint", (code, "database.seed" in out))
    assert code == 1 and "python -m database.seed --reset" in out


def test_end_of_input_exits_cleanly(cli, rec):
    code, out = cli()
    rec("terminal/ui.py::raw", "EOF at login prompt", "Goodbye, exit 0", (code, "Goodbye." in out))
    assert code == 0 and "Goodbye." in out
