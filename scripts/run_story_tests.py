"""Run individual story techniques in separate processes, preserving raw coverage and observed results."""

import argparse
import csv
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime

import coverage

ROOT = Path(__file__).resolve().parents[1]
REGISTRATION = {
    "services/asset_service.py": "_normalise _generate_asset_id _save_registration register_asset register_hardware register_software",
    "terminal/asset_manager.py": "AssetManagerMenu.__init__ AssetManagerMenu.run AssetManagerMenu._common_fields AssetManagerMenu.register_hardware AssetManagerMenu.register_software",
    "models/asset_request.py": "HardwareRegistrationRequest.validate_hardware",
    "models/asset_schema.py": "BaseAsset.to_dict HardwareAsset.to_dict",
    "database/db_json.py": "_empty_db load_db save_db transaction",
    "services/audit_service.py": "new_audit_entry utc_now",
    "routes/asset.py": "create_asset",
}
DISCOVERY = {
    "services/asset_service.py": "get_asset list_assets search_assets search_assets.contains",
    "terminal/asset_manager.py": "all_assets page_size AssetManagerMenu.run AssetManagerMenu.list_assets AssetManagerMenu.search_assets AssetManagerMenu.view_asset",
    "routes/asset.py": "get_assets get_asset_by_id",
}
STORIES = {
    2: ("test_us01_asset_registration.py", REGISTRATION),
    4: ("test_us03_asset_search.py", DISCOVERY),
}
RESEARCH = {"symbolic_execution", "concolic_testing"}


class Evidence(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.rows = []
        self.traces = {}

    def stopTest(self, test):
        if isinstance(test, unittest.loader._FailedTest):
            return super().stopTest(test)
        super().stopTest(test)
        method = getattr(test, test._testMethodName)
        doc = method.__doc__ or test.id()
        key = getattr(method, "case_id", doc.split()[0])
        path = test.__module__.replace(".", "/") + ".py"
        failure = next(
            (text for case, text in self.errors + self.failures if case is test), ""
        )
        skipped = next((text for case, text in self.skipped if case is test), "")
        outcome = "FAILED" if failure else "NOT RUN" if skipped else "COMPLETED"
        inputs = getattr(method, "inputs", {})
        category = inputs.get("category") if isinstance(inputs, dict) else None
        target = "services/asset_service.py"
        cls = "module"
        function = "register_asset"
        if key.startswith("US01-ST"):
            target, cls, function = (
                "terminal/asset_manager.py",
                "AssetManagerMenu",
                "run",
            )
        elif key.startswith(("US01-SE", "US01-CO", "US01-CT")):
            target, cls, function = (
                "models/asset_request.py",
                "HardwareRegistrationRequest",
                "validate_hardware",
            )
        elif key.startswith("US01-L-"):
            function = (
                "_generate_asset_id"
                if key.endswith("015")
                else "register_" + key.split("-")[2]
            )
        elif key.startswith("US01-BR"):
            function = doc.split()[3]
        elif getattr(method, "expected", None) == "ValidationError":
            target, cls, function = (
                "models/asset_request.py",
                ("Software" if category == "Software" else "Hardware")
                + "RegistrationRequest",
                "__init__",
            )
        if key in {"US01-ST-003", "US01-BR-004"}:
            target, cls, function = "database/db_json.py", "module", "load_db"
        elif key in {"US01-BR-006", "US01-CO-002", "US01-SE-002"}:
            target, cls, function = (
                "terminal/asset_manager.py",
                "AssetManagerMenu",
                "run",
            )
        elif key == "US01-BR-005":
            target, cls, function = "routes/asset.py", "module", "create_asset"
        elif key == "US01-ST-002":
            target, cls, function = (
                "services/asset_service.py",
                "module",
                "register_asset",
            )
        if key.startswith("US01-M-") and key != "US01-M-004":
            target, cls, function = (
                "models/asset_request.py",
                "HardwareRegistrationRequest",
                "validate_hardware",
            )
        if key in {
            "US01-L-016",
            "US01-CT-033",
            "US01-BV-052",
            "US01-CP-015",
            "US01-EP-055",
            "US01-M-005",
            "US01-R-009",
        }:
            target, cls, function = (
                "terminal/asset_manager.py",
                "AssetManagerMenu",
                "run",
            )
        elif key in {"US01-CT-034", "US01-EP-056", "US01-L-017"}:
            target, cls, function = "database/db_json.py", "module", "load_db"
        elif key == "US01-BV-053":
            target, cls, function = (
                "models/asset_request.py",
                "HardwareRegistrationRequest",
                "validate_hardware",
            )
        elif key in {"US01-SE-003", "US01-CO-003"}:
            target, cls, function = (
                "services/asset_service.py",
                "module",
                "register_asset and helpers (see trace calls)",
            )
        if key.startswith("US03-"):
            target,cls,function=method.target
        if hasattr(test, "trace"):
            self.traces[key] = test.trace
        self.rows.append(
            dict(
                story="US-03 #4" if key.startswith("US03-") else "US-01 #2",
                id=key,
                category=path.split("/")[2],
                technique=path.split("/")[3],
                tool=(
                    "unittest + Z3"
                    if path.split("/")[3] in RESEARCH
                    else (
                        "unittest + TSLGenerator"
                        if key.startswith(("US01-CP","US03-CP"))
                        else "unittest"
                    )
                ),
                source=target,
                production_class=cls,
                function=function,
                test_file=path,
                test_function=method.__name__,
                prior=getattr(method, "precondition", "empty inventory"),
                inputs=inputs or doc,
                expected=getattr(method, "expected", doc),
                actual=failure
                or skipped
                or (
                    f"{len(test.trace)} trace entries"
                    if hasattr(test, "trace")
                    else getattr(test, "actual", "assertions passed")
                ),
                status=outcome,
                reason=failure or skipped,
            )
        )


def run_module(module, out, scope):
    out.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(ROOT))
    cov = coverage.Coverage(
        branch=True,
        include=list(scope),
        data_file=str(out / ".coverage"),
        config_file=False,
    )
    cov.start()
    suite = unittest.defaultTestLoader.loadTestsFromName(module)
    result = unittest.TextTestRunner(resultclass=Evidence, verbosity=2).run(suite)
    cov.stop()
    cov.save()
    if not result.rows or any(
        isinstance(t, unittest.loader._FailedTest) for t, _ in result.errors
    ):
        return 1
    (out / "cases.json").write_text(json.dumps(result.rows, default=str, indent=2))
    (out / "traces.json").write_text(json.dumps(result.traces, indent=2))
    # Include uncalled production modules even if Python never imported them.
    files = list(scope)
    cov.report(morfs=files, show_missing=True)
    cov.json_report(morfs=files, outfile=str(out / "coverage.json"))
    cov.html_report(morfs=files, directory=str(out / "html"))
    return int(not result.wasSuccessful())


def summarize(out, scope):
    rows = []
    table = [
        "|Technique|Tests|Pass|Fail|Skip|Statements|Pure branches|Missing branches|Partial|",
        "|---|---:|---:|---:|---:|---|---|---:|---:|",
    ]
    measurements = {}
    for folder in sorted(out.iterdir()):
        if not (folder / "coverage.json").exists():
            continue
        data = json.loads((folder / "coverage.json").read_text())["files"]
        cases = json.loads((folder / "cases.json").read_text())
        rows.extend(cases)
        details = {
            f"{path}:{fn}": data[path]["functions"][fn]
            for path, names in scope.items()
            for fn in names.split()
        }
        (folder / "functions.json").write_text(json.dumps(details, indent=2))

        def total(key):
            return sum(d["summary"][key] for d in details.values())

        def ratio(hit, count):
            return f"{hit}/{count} ({hit/count:.1%})" if count else "N/A"

        measurements[folder.name] = {
            "lines": total("covered_lines"),
            "statements": total("num_statements"),
            "branches": total("covered_branches"),
            "opportunities": total("num_branches"),
            "category": cases[0]["category"],
        }
        counts = [
            sum(r["status"] == s for r in cases)
            for s in ("COMPLETED", "FAILED", "NOT RUN")
        ]
        table.append(
            "|"
            + "|".join(
                map(
                    str,
                    [
                        folder.name,
                        len(cases),
                        *counts,
                        ratio(total("covered_lines"), total("num_statements")),
                        ratio(total("covered_branches"), total("num_branches")),
                        total("missing_branches"),
                        total("num_partial_branches"),
                    ],
                )
            )
            + "|"
        )
    if rows:
        with (out / "14_test_execution_results.csv").open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        table.extend(
            [
                "",
                "|Equal-weight group|Methods|Mean statements|Mean pure branches|Mean combined opportunities|",
                "|---|---:|---:|---:|---:|",
            ]
        )
        for name, choose in [
            ("Black-box", lambda t: measurements[t]["category"] == "blackbox"),
            (
                "White-box excluding research",
                lambda t: measurements[t]["category"] == "whitebox"
                and t not in RESEARCH,
            ),
            ("Black-box and white-box", lambda t: t not in RESEARCH),
            ("Research", lambda t: t in RESEARCH),
            ("All", lambda t: True),
        ]:
            group = [v for t, v in measurements.items() if choose(t)]
            if not group:
                continue
            lines = sum(v["lines"] / v["statements"] for v in group) / len(group)
            branches = sum(v["branches"] / v["opportunities"] for v in group) / len(
                group
            )
            combined = sum(
                (v["lines"] + v["branches"]) / (v["statements"] + v["opportunities"])
                for v in group
            ) / len(group)
            table.append(
                f"|{name}|{len(group)}|{lines:.2%}|{branches:.2%}|{combined:.2%}|"
            )
        from coverage import CoverageData

        merged = CoverageData(no_disk=True)
        for tech in measurements:
            raw = CoverageData(basename=str(out / tech / ".coverage"))
            raw.read()
            merged.update(raw)
        union = coverage.Coverage(
            branch=True, config_file=False, data_file=str(out / ".coverage")
        )
        union.get_data().update(merged)
        union.save()
        union.json_report(morfs=list(scope), outfile=str(out / "union.json"))
        (out / "13_coverage_summary.md").write_text("\n".join(table) + "\n")
        print("\n".join(table))


def main():
    os.chdir(ROOT)
    parser = argparse.ArgumentParser()
    parser.add_argument("--story", type=int, choices=sorted(STORIES), default=2)
    parser.add_argument("--technique")
    parser.add_argument("--group", choices=["blackbox", "whitebox", "research"])
    parser.add_argument(
        "--all", action="store_true", help="Include existing regression suites"
    )
    parser.add_argument("--worker", nargs=2, help=argparse.SUPPRESS)
    args = parser.parse_args()
    filename,scope=STORIES[args.story]
    if args.worker:
        return run_module(args.worker[0], Path(args.worker[1]),scope)
    out = ROOT / f".story-results/issue-{args.story}" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    out.mkdir(parents=True)
    print(out, flush=True)
    failed = False
    selected = []
    for path in sorted(Path("wkpk1/test").glob(f"*/*/{filename}")):
        tech = path.parent.name
        if args.technique and tech != args.technique:
            continue
        if args.group and not (
            tech in RESEARCH
            if args.group == "research"
            else args.group == path.parts[2]
        ):
            continue
        selected.append((tech, ".".join(path.with_suffix("").parts)))
    if not selected:
        parser.error("No matching test package")
    for tech, module in selected:
        folder = out / tech
        folder.mkdir()
        with tempfile.TemporaryDirectory() as tmp, (folder / "terminal.txt").open(
            "w"
        ) as log:
            code = subprocess.call(
                [sys.executable, __file__, "--story",str(args.story),"--worker", module, str(folder)],
                env=dict(os.environ, ITAM_DATA_DIR=tmp),
                stdout=log,
                stderr=subprocess.STDOUT,
            )
        if tech == "mutation_testing" and not code:
            with (folder / "mutants.csv").open("w") as report:
                code = subprocess.call(
                    [sys.executable, "scripts/check_registration_mutants.py" if args.story==2 else "scripts/check_search_mutants.py"],
                    stdout=report,
                )
        print(tech, "FAILED" if code else "COMPLETED", flush=True)
        failed |= bool(code)
    summarize(out,scope)
    if args.all:
        for package in ("tests", "wkpk1/test"):
            with tempfile.TemporaryDirectory() as tmp, (
                out / (package.replace("/", "-") + ".log")
            ).open("w") as log:
                failed |= bool(
                    subprocess.call(
                        [
                            sys.executable,
                            "-m",
                            "pytest",
                            "--continue-on-collection-errors",
                            "-q",
                            package,
                        ],
                        env=dict(os.environ, ITAM_DATA_DIR=tmp),
                        stdout=log,
                        stderr=subprocess.STDOUT,
                    )
                )
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
