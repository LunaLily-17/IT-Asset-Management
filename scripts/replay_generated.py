"""Replay reviewed Pynguin files separately, never in the checkout."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def replay(path):
    out = path.parent.parent
    module = out.parent.name
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        for name in ("database", "models", "services", "terminal"):
            (work / name).mkdir()
            for source in (ROOT / name).glob("*.py"):
                shutil.copy(source, work / name)
        shutil.copy(path, work / path.name)
        env = dict(
            PATH=os.environ["PATH"],
            HOME=directory,
            TMPDIR=directory,
            ITAM_DATA_DIR=str(work / "data"),
            PYTHONHASHSEED="0",
            COVERAGE_FILE=str(out / ".coverage"),
        )

        def execute(*args):
            return subprocess.call(
                [sys.executable, "-m", "coverage", *args],
                cwd=work,
                stdout=log,
                stderr=subprocess.STDOUT,
                env=env,
                timeout=180,
            )

        with (out / "replay.log").open("w") as log:
            code = execute(
                "run",
                "--branch",
                "--include=" + module.replace(".", "/") + ".py",
                "-m",
                "pytest",
                "-q",
                "--tb=short",
                "--junitxml=" + str(out / "cases.xml"),
                "--durations=5",
                path.name,
            )
            for args in [
                ("report", "-m"),
                ("json", "-o", str(out / "coverage.json")),
                ("html", "-d", str(out / "html")),
            ]:
                code |= execute(*args)
        # A separate diagnostic run exposes exceptions hidden by strict xfail.
        with (out / "diagnostic.log").open("w") as log:
            subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "pytest",
                    "--runxfail",
                    "--tb=line",
                    "-q",
                    "--junitxml=" + str(out / "diagnostic.xml"),
                    path.name,
                ],
                cwd=work,
                env=dict(env, ITAM_DATA_DIR=str(work / "diagnostic-data")),
                stdout=log,
                stderr=subprocess.STDOUT,
                timeout=180,
            )
        print(path, code, flush=True)
        return code


if __name__ == "__main__":
    files = [Path(p).resolve() for p in sys.argv[1:]]
    if not files:
        sys.exit("Supply reviewed generated test file paths")
    sys.exit(int(any([replay(file) for file in files])))
