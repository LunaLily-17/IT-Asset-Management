"""Replay Pynguin first-order comparison and connector mutants in disposable processes."""

import ast
import csv
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from pynguin.assertion.mutation_analysis.mutators import FirstOrderMutator
from pynguin.assertion.mutation_analysis.operators.logical import (
    LogicalConnectorReplacement,
    RelationalOperatorReplacement,
)
from pynguin.assertion.mutation_analysis.transformer import ParentNodeTransformer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from services import asset_service, asset_lifecycle_service

TARGETS = {
    5: (
        asset_service,
        {
            "find_assignment_asset",
            "find_active_assignment",
            "assign_asset",
            "get_current_asset_assignment",
        },
    ),
    6: (
        asset_lifecycle_service,
        {
            "record_return",
            "transfer_asset",
            "_check_transfer_target",
            "validate_return",
            "status_after_return",
            "_require_asset",
        },
    ),
}

# Import real service dependencies first. Replace one function only in the child.
CHILD = """
import importlib, pytest, sys
module = importlib.import_module(sys.argv[1])
exec(sys.stdin.read(), vars(module))
raise SystemExit(pytest.main(["-q", "-x", "--tb=short", "-p", "no:cacheprovider", sys.argv[2]]))
"""


def replay(module, path, source):
    with tempfile.TemporaryDirectory() as folder:
        process = subprocess.run(
            [sys.executable, "-c", CHILD, module.__name__, str(path)],
            input=source,
            text=True,
            capture_output=True,
            cwd=ROOT,
            env=dict(os.environ, ITAM_DATA_DIR=folder, PYTHONDONTWRITEBYTECODE="1"),
            timeout=30,
        )
    if process.returncode == 0:
        return "survived", ""
    for line in process.stdout.splitlines():
        if process.returncode == 1 and line.startswith("FAILED "):
            return "killed", line.split("::")[-1].split(" - ")[0]
    raise RuntimeError(process.stdout[-1000:] + process.stderr[-500:])


def analyse(issue):
    module, names = TARGETS[issue]
    (path,) = ROOT.glob(f"wkpk1/test/whitebox/mutation_testing/test_us0{issue-1}_*.py")
    if replay(module, path, "")[0] != "survived":
        raise RuntimeError("Unmutated baseline failed")
    engine = FirstOrderMutator([RelationalOperatorReplacement, LogicalConnectorReplacement])
    tree = ParentNodeTransformer.create_ast(Path(module.__file__).read_text())
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["id", "function", "line", "operator", "replacement", "result", "detected_by"])
    count = 0
    for function in tree.body:
        if not isinstance(function, ast.FunctionDef) or function.name not in names:
            continue
        for mutations, mutant in engine.mutate(function, module):
            (change,) = mutations
            count += 1
            result, case = replay(module, path, ast.unparse(mutant))
            writer.writerow(
                [
                    count,
                    function.name,
                    change.node.lineno,
                    change.operator.__name__,
                    type(change.replacement_node).__name__,
                    result,
                    case,
                ]
            )


if __name__ == "__main__":
    analyse(int(sys.argv[1]))
