"""Small, explicit US-01 fault sample. Independent of Pynguin assertion generation."""

import csv
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
MODULE = "wkpk1.test.whitebox.mutation_testing.test_us01_asset_registration"
CASES = [
    (
        "COR",
        "self.serial_number or self.unique_identifier",
        "self.serial_number and self.unique_identifier",
    ),
    ("COR", "self.manufacturer and self.model", "self.manufacturer or self.model"),
    (
        "ROR",
        'self.asset_type != "Virtual Machine"',
        'self.asset_type == "Virtual Machine"',
    ),
    ("UOI", "if not (self.serial_number", "if (self.serial_number"),
    (
        "SVR",
        "self.serial_number or self.unique_identifier",
        "self.serial_number or self.serial_number",
    ),
]


SERVICE_CASES = [
    ("COR", "identifiers & existing_ids", "identifiers | existing_ids"),
    (
        "ROR",
        '_normalise(asset.get("installation_id")) == installation_id',
        '_normalise(asset.get("installation_id")) != installation_id',
    ),
    (
        "SVR",
        '"ASSET_REGISTERED", performed_by',
        '"ASSET_REGISTERED", record["asset_id"]',
    ),
]


def main():
    run_mutations(MODULE, "models/asset_request.py", CASES, SERVICE_CASES)


def run_mutations(module, first_file, cases, service_cases):
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        for package in (
            "models",
            "services",
            "database",
            "wkpk1",
            "routes",
            "terminal",
        ):
            for source in (ROOT / package).rglob("*.py"):
                destination = work / source.relative_to(ROOT)
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, destination)
        target = work / first_file
        original = target.read_text()
        rows = []
        for number, (operator, before, after) in enumerate(
            [("baseline", "", "")] + cases + service_cases
        ):
            if number == len(cases) + 1:
                target.write_text(original)
                target = work / "services/asset_service.py"
                original = target.read_text()
            if number and original.count(before) != 1:
                raise ValueError(f"Expected one occurrence of {before}")
            target.write_text(original.replace(before, after, 1))
            run = subprocess.run(
                [sys.executable, "-B", "-m", "unittest", module],
                cwd=work,
                env={"ITAM_DATA_DIR": str(work / "data")},
                capture_output=True,
                text=True,
                timeout=30,
            )
            failures = re.findall(r"^FAIL: (test_\w+)", run.stderr, re.MULTILINE)
            if (
                (not number and run.returncode)
                or "ERROR" in run.stderr
                or (run.returncode and not failures)
            ):
                raise RuntimeError(run.stderr)
            rows.append(
                [
                    number,
                    operator,
                    before,
                    after,
                    "KILLED" if failures else ("SURVIVED" if number else "PASS"),
                    " ".join(failures),
                ]
            )
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(
            ["id", "operator", "original", "replacement", "result", "detected_by"]
        )
        writer.writerows(rows)


if __name__ == "__main__":
    main()
