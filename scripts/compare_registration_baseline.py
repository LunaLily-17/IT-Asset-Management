"""Run a clean development archive and current checkout with isolated runtime data."""

from datetime import datetime
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BASE = "19902de"


def isolated():
    """Diagnostic process only. Exclude the employee router explicitly."""
    import types
    from contextlib import asynccontextmanager

    sys.path.insert(0, os.getcwd())
    import pytest
    from fastapi import FastAPI
    from routes.asset import router
    from database import db_json

    @asynccontextmanager
    async def lifespan(app):
        db_json.load_db()
        yield

    main = types.ModuleType("main")
    main.app = FastAPI(lifespan=lifespan)
    main.app.include_router(router)
    sys.modules["main"] = main
    return pytest.main(["-q", "--continue-on-collection-errors", "wkpk1/test"])


def compare():
    output = (
        ROOT
        / ".story-results/issue-2"
        / datetime.now().strftime("baseline-%Y%m%d-%H%M%S-%f")
    )
    output.mkdir(parents=True)
    print(output, flush=True)
    failed = False
    with tempfile.TemporaryDirectory() as directory:
        tree = Path(directory) / "tree"
        archive = Path(directory) / "base.tar"
        subprocess.run(
            ["git", "archive", BASE, "-o", str(archive)], cwd=ROOT, check=True
        )
        with tarfile.open(archive) as files:
            files.extractall(tree, filter="data")
        for name, cwd in (("base", tree), ("current", ROOT)):
            for label, command in (
                (
                    "tests",
                    ["-m", "pytest", "-q", "--continue-on-collection-errors", "tests"],
                ),
                (
                    "wkpk1",
                    [
                        "-m",
                        "pytest",
                        "-q",
                        "--continue-on-collection-errors",
                        "wkpk1/test",
                    ],
                ),
                ("asset-only", [str(Path(__file__).resolve()), "--isolated"]),
            ):
                log = output / f"{name}-{label}.log"
                with tempfile.TemporaryDirectory() as data, log.open("w") as stream:
                    code = subprocess.call(
                        [sys.executable, *command],
                        cwd=cwd,
                        env=dict(os.environ, PYTHONPATH=str(cwd), ITAM_DATA_DIR=data),
                        stdout=stream,
                        stderr=subprocess.STDOUT,
                    )
                print(log.name, code, log.read_text().splitlines()[-1], flush=True)
                failed |= bool(code)
    return int(failed)


if __name__ == "__main__":
    sys.exit(isolated() if sys.argv[1:] == ["--isolated"] else compare())
