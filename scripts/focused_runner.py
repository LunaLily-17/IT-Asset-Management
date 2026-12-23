"""Collect pytest and unittest evidence without launching generation or mutation tools."""

import ast
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import coverage
import pytest

from story_scope import ROOT, STORIES, fingerprint


def assertion_lines(file):
    """Executable oracle locations, including assertions in shared test helpers."""
    lines = set()
    for node in ast.walk(ast.parse(Path(file).read_text())):
        if isinstance(node, ast.Assert):
            check = node.test
        elif isinstance(node, ast.Call):
            func = ast.unparse(node.func)
            if not (
                func.startswith(("self.assert", "case.assert", "pytest.raises"))
                or ".assert_called" in func
                or ".assert_not_called" in func
            ):
                continue
            if not node.args and not ".assert_" in func:
                continue
            if (
                len(node.args) >= 2
                and func.endswith(("Equal", "assertIs"))
                and ast.unparse(node.args[0]) == ast.unparse(node.args[1])
            ):
                continue
            if node.args and all(isinstance(a, ast.Constant) for a in node.args):
                continue
            check = node
        else:
            continue
        if isinstance(check, ast.Compare) and ast.unparse(check.left) == ast.unparse(
            check.comparators[0]
        ):
            continue
        if any(
            isinstance(v, (ast.Name, ast.Call, ast.Attribute)) for v in ast.walk(check)
        ):
            lines.add(node.lineno)
    return lines


class Observations:
    def __init__(self, cov):
        self.cov = cov
        self.cases = {}
        self.errors = []

    def pytest_collectreport(self, report):
        if report.failed or report.skipped:
            self.errors.append(str(report.longrepr))

    def pytest_collection_finish(self, session):
        for item in session.items:
            self.cases[item.nodeid] = {"status": "NOT RUN", "assertions": []}

    @pytest.hookimpl(wrapper=True)
    def pytest_runtest_call(self, item):
        # Exclude unittest setUp/tearDown from the measured test body.
        instance = item.instance
        if isinstance(instance, unittest.TestCase):
            original = instance._callTestMethod

            def observed(method):
                self.cov.switch_context(item.nodeid)
                try:
                    return original(method)
                finally:
                    self.cov.switch_context("")

            instance._callTestMethod = observed
        else:
            self.cov.switch_context(item.nodeid)
        try:
            return (yield)
        finally:
            if isinstance(instance, unittest.TestCase):
                instance._callTestMethod = original
            self.cov.switch_context("")

    def pytest_runtest_logreport(self, report):
        case = self.cases[report.nodeid]
        if report.failed or hasattr(report, "wasxfail") and report.passed:
            case.update(status="FAIL", error=str(report.longrepr)[-600:])
        elif report.when == "call" and report.passed and case["status"] != "FAIL":
            case["status"] = "PASS"


def run(issue, folder, paths):
    scope = STORIES[issue][1]
    manifest = {"hashes": fingerprint(issue, paths), "files": paths, "issue": issue}
    cov = coverage.Coverage(
        branch=True,
        config_file=False,
        data_file=str(folder / ".coverage"),
        include=[*scope, "wkpk1/test/*"],
    )
    plugin = Observations(cov)
    cov.start()
    try:
        code = pytest.main(["-q", "--tb=short", *paths], plugins=[plugin])
    finally:
        cov.stop()
    cov.save()
    manifest.update(exit=int(code), errors=plugin.errors, cases=plugin.cases)
    if plugin.cases:
        data = cov.get_data()
        for file in data.measured_files():
            if "/wkpk1/test/" not in file or not file.endswith(".py"):
                continue
            contexts = data.contexts_by_lineno(file)
            for line in sorted(assertion_lines(file)):
                for key in contexts.get(line, []):
                    if key in plugin.cases:
                        plugin.cases[key]["assertions"].append(
                            f"{Path(file).relative_to(ROOT)}:{line}"
                        )
        cov.json_report(
            morfs=list(scope),
            contexts=["^wkpk1/"],
            show_contexts=True,
            outfile=str(folder / "coverage.json"),
        )
    (folder / "observations.json").write_text(json.dumps(manifest, indent=2))
    return int(code)


def dispatch(issue, out, selected):
    failed = False
    for tech in sorted({tech for tech, _ in selected}):
        paths = [
            module.replace(".", "/") + ".py" for t, module in selected if t == tech
        ]
        folder = out / tech
        folder.mkdir()
        with tempfile.TemporaryDirectory() as tmp, (folder / "terminal.txt").open(
            "w"
        ) as log:
            code = subprocess.call(
                [sys.executable, __file__, str(issue), str(folder), *paths],
                env=dict(os.environ, ITAM_DATA_DIR=tmp),
                stdout=log,
                stderr=subprocess.STDOUT,
            )
        print(tech, "FAILED" if code else "completed", flush=True)
        failed |= bool(code)
    return int(failed)


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    sys.exit(run(int(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]))
