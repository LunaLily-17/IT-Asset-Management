"""Run Pynguin against disposable copies of the project's Python files."""

import argparse
import os
from datetime import datetime
import shutil
import signal
import subprocess
import sys
from importlib.metadata import version
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


RUN = datetime.now().strftime("%Y%m%d-%H%M%S-%f")


def generate(module, mode, metric, story=2, seed=0, test_timeout=None):
    out = (
        ROOT / f".story-results/issue-{story}" / ("generation-" + RUN) / mode / module / metric
    )
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        for package in ("database", "models", "services", "terminal"):
            (work / package).mkdir()
            for source in (ROOT / package).glob("*.py"):
                shutil.copy(source, work / package)
        env = dict(
            PATH=os.environ["PATH"],
            HOME=directory,
            TMPDIR=directory,
            ITAM_DATA_DIR=str(work / "data"),
            PYTHONHASHSEED="0",
            PYNGUIN_DANGER_AWARE="1",
        )
        print(out, flush=True)
        cmd = [
            str(Path(sys.executable).with_name("pynguin")),
            "--project-path",
            ".",
            "--output-path",
            str(out / "generated"),
            "--module-name",
            module,
            "--algorithm",
            "RANDOM",
            "--assertion-generation",
            mode,
            "--seed",
            str(seed),
            "--coverage-metrics",
            metric,
            "--create-coverage-report",
            "True",
            "--report-dir",
            str(out / "report"),
            "--maximum-search-time",
            "5",
            "--maximum-test-executions",
            "30",
            # Avoid zero-statement reduction trials with a zero execution budget.
            "--post-process",
            "False",
            "--maximum-mutants",
            "12",
            "-v",
        ]
        if test_timeout is not None:
            cmd.extend(["--maximum-test-execution-timeout", str(test_timeout)])
        with (out / "generation.log").open("w") as log:
            print(version("pynguin"), file=log)
            print(cmd, file=log, flush=True)
            with subprocess.Popen(
                cmd,
                cwd=work,
                env=env,
                stdout=log,
                stderr=subprocess.STDOUT,
                start_new_session=True,
            ) as result:
                try:
                    result.wait(timeout=240)
                except subprocess.TimeoutExpired:
                    os.killpg(result.pid, signal.SIGKILL)
                    print("Timeout", file=log)
                    return 124
                print(module, mode, metric, result.returncode, flush=True)
                return result.returncode


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--story", type=int, choices=[2, 3, 4, 7, 8, 9, 10], default=2)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("modules", nargs="*")
    args = parser.parse_args()
    codes = [
        generate(module, mode, metric, args.story, args.seed)
        for module in args.modules or ["services.asset_service"]
        for mode in ("NONE", "MUTATION_ANALYSIS")
        for metric in ("BRANCH", "LINE")
    ]
    sys.exit(int(any(codes)))
