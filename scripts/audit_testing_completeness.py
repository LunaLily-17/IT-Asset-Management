"""Audit existing evidence. Run from the project with python scripts/audit_testing_completeness.py.
Use --story 5 (repeatable) to restrict scope. No test execution or generation.
"""

import argparse
import ast
import csv
import json
import os
from collections import Counter, defaultdict
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from xml.etree import ElementTree

from story_scope import NODES, ROOT, STORIES, TECHNIQUES, TITLES, fingerprint, modules

RESULTS = Path(".story-results")
DOCS = Path("docs/testing")
TARGET = 0.85
WORK = {
    "EP": "Link valid, invalid and relevant input classes to expected effects.",
    "BV": "Identify limits and assert adjacent values, or document why no boundary exists.",
    "CP": "Reconcile TSLGenerator input, constrained frames, case IDs and expected outcomes.",
    "R": "Link Pynguin RANDOM configuration, generated assertions and clean replay to this revision and function.",
    "C": "Map each atomic predicate to observed true and false outcomes.",
    "L": "Show feasible zero, one and multiple trips with observed iteration counts.",
    "S": "Exercise uncovered statements with oracles or justify unreachable lines.",
    "B": "Exercise both destinations of each reachable branch and justify exclusions.",
    "M": "Link Pynguin mutants to the function and detecting assertions. Review survivors and equivalents.",
    "SE": "Link solved guards to concrete replays and expected results.",
    "CO": "Link observed prefixes, flips, solver results and concrete reruns.",
    "DT": "Supplementary decision-table cases. Map partitions and boundaries individually.",
}
CODES = {v: k for k, v in TECHNIQUES.items()}
CODES["decision_table"] = "DT"
STATUS = {
    "P": "PASS",
    "F": "FAIL",
    "N": "NOT RUN",
    "M": "MISSING",
    "~": "PARTIAL",
    "–": "NOT APPLICABLE WITH JUSTIFICATION",
}
PROBLEMS = []
# Existing decision rows include real partitions and boundary checks outside
# the named technique directories. Require runtime function and oracle links.
ALSO = {
    (5, "BV", "AssetAssignmentRequest.validate_assignment_dates"): [
        (
            "EP",
            "invalid_ids_eligibility_and_date_order|terminal_hardware_and_software_persist",
        )
    ],
    (5, "C", "assign_asset"): [("B", "independent_conflict_guards")],
    (6, "BV", "validate_return"): [
        ("DT", "return_before_on|software_return_after|transfer_dates")
    ],
    (6, "BV", "AssetTransferRequest.check_dates"): [
        ("B", "invalid_due_date"),
        ("DT", "transfer_dates"),
    ],
    (6, "EP", "status_after_return"): [("B", "condition_partitions")],
    (6, "EP", "record_return"): [
        ("DT", "missing_asset|return_before_on|software_return_after|terminal_transfer")
    ],
    (6, "EP", "transfer_asset"): [
        ("DT", "missing_asset|rejected_recipients|transfer_dates")
    ],
    (6, "EP", "_check_transfer_target"): [("DT", "rejected_recipients|transfer_dates")],
}


def read(path):
    return path.read_text(errors="replace") if path.is_file() else ""


def load(path):
    try:
        return json.loads(read(path)) if path.is_file() else {}
    except ValueError:
        PROBLEMS.append(f"Unreadable JSON in {path}")
        return {}


def collect():
    with tempfile.TemporaryDirectory() as folder:
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                "--collect-only",
                "--continue-on-collection-errors",
                "-q",
                "tests",
                "wkpk1/test",
            ],
            env=dict(os.environ, ITAM_DATA_DIR=folder, PYTHONDONTWRITEBYTECODE="1"),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
    nodes = defaultdict(set)
    for line in result.stdout.splitlines():
        if re.match(r"^(?:tests|wkpk1/test)/.*\.py::", line):
            nodes[line.partition("::")[0]].add(line)
        if line.startswith(("ERROR ", "E   ")):
            PROBLEMS.append(line.split(" (/", 1)[0][:200])
    if "get_employee_return_information" in result.stdout:
        PROBLEMS.append(
            "[Employee API blocker and reproduction in the original report](regression.zip)"
        )
    if result.returncode:
        PROBLEMS.append(
            f"Collection exited {result.returncode}. Resolve collection errors before full regression."
        )
    if "wkpk1" not in read(Path("pytest.ini")).partition("testpaths")[2].split("\n")[0]:
        PROBLEMS.append(
            "Default pytest discovery excludes wkpk1/test. Pass both suite paths explicitly."
        )
    return nodes


def ranges(numbers):
    result = []
    last = None
    for n in sorted(set(numbers)):
        if last is None or n != last + 1:
            result.append(str(n))
        else:
            result[-1] = result[-1].split("–")[0] + "–" + str(n)
        last = n
    return ",".join(result)


def applicable(key, code, stats):
    # Nested functions receive separate scope entries.
    def local(n):
        yield n
        for child in ast.iter_child_nodes(n):
            if not isinstance(
                child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)
            ):
                yield from local(child)

    nodes = list(local(NODES[key]))
    loops = any(
        isinstance(n, (ast.For, ast.While, ast.comprehension, ast.AsyncFor))
        for n in nodes
    )
    decisions = any(
        isinstance(
            n,
            (
                ast.If,
                ast.IfExp,
                ast.While,
                ast.BoolOp,
                ast.Match,
                ast.Assert,
                ast.Compare,
            ),
        )
        for n in nodes
    )
    if code == "L" and not loops:
        return False
    if code == "C" and not decisions:
        return False
    if code == "B" and not (
        loops
        or decisions
        or any(isinstance(n, ast.Try) for n in nodes)
        or stats.get("num_branches")
    ):
        return False
    return True


def pynguin(root, docs):
    replay_counts = Counter()
    flagged = []
    runs = Counter()
    for file in sorted(root.glob("**/report/statistics.csv")):
        folder = file.parent.parent
        log = read(folder / "generation.log")
        replay = read(folder / "replay.log")
        if "RANDOM" not in log or "pynguin" not in log.lower():
            continue
        for row in csv.DictReader(read(file).splitlines()):
            if row.get("TargetModule") != folder.parent.name or not row.get("Coverage"):
                continue
            runs["stats"] += 1
        if "MUTATION_ANALYSIS" in log:
            runs["mutation"] += 1
            runs["kills"] += len(set(re.findall(r"Mutant (\d+) killed", log)))
        xml = folder / "cases.xml"
        if xml.exists():
            try:
                for node in ElementTree.parse(xml).iter("testcase"):
                    outcome = next(
                        (
                            tag
                            for tag in ("failure", "error", "skipped")
                            if node.find(tag) is not None
                        ),
                        "passed",
                    )
                    replay_counts[outcome] += 1
            except ElementTree.ParseError:
                PROBLEMS.append(f"Malformed replay log {xml}")
        for test in sorted((folder / "generated").glob("test*.py")):
            missing = []
            try:
                tree = ast.parse(read(test))
            except SyntaxError:
                PROBLEMS.append(f"Generated file has syntax errors in {test}")
                continue
            for method in tree.body:
                if isinstance(method, ast.FunctionDef) and method.name.startswith(
                    "test_"
                ):
                    runs["methods"] += 1
                    if not any(
                        isinstance(n, ast.Assert)
                        or isinstance(n, ast.Call)
                        and ast.unparse(n.func) == "pytest.raises"
                        for n in ast.walk(method)
                    ):
                        runs["no oracle"] += 1
                        missing.append(method.name)
            if missing:
                numbered = [int(n[5:]) for n in missing if n[5:].isdigit()]
                names = ["test_" + ranges(numbered)] if numbered else []
                names += [n for n in missing if not n[5:].isdigit()]
                flagged.append(f"- `{test.relative_to(root)}` {', '.join(names)}")
        if re.search(r"\d+ passed", replay):
            runs["replays"] += 1
        if re.search(r"\d+ (?:failed|xfailed|errors?)", replay):
            runs["exceptions"] += 1
    outcomes = Counter(
        r.get("replay")
        for r in csv.DictReader(read(docs / "generated_cases.csv").splitlines())
    )
    manual = read(docs / "mutants.csv") or read(root / "functional/mutants")
    kills = sum(
        r.get("result") == "KILLED" and bool(r.get("detected_by"))
        for r in csv.DictReader(manual.splitlines())
    )
    if not runs:
        return "No Pynguin run or replay evidence found.", []
    return (
        f"Pynguin RANDOM stats {runs['stats']}, generated methods {runs['methods']}, "
        f"no explicit assert/raises {runs['no oracle']}, logs with passes {runs['replays']}, "
        f"logs with failures or xfails {runs['exceptions']}. "
        f"Mutation runs {runs['mutation']}, logged mutant kills {runs['kills']}. "
        f"Manual kills with detector names {kills} (separate). "
        f"Replay CSV {dict(outcomes) or 'missing'}. JUnit outcomes {dict(replay_counts) or 'missing'}. No verified current per-function tool links."
    ), flagged


def frames(docs, cases):
    details = []
    for path in sorted(docs.glob("*.tsl")):
        source = read(path.with_suffix(".txt"))
        blocks = re.split(r"Test Case\s+", read(path))[1:]
        ids = [
            int(b.split()[0]) for b in blocks if b.split() and b.split()[0].isdigit()
        ]
        valid = bool(source and ids and ids == list(range(1, len(blocks) + 1)))
        for b in blocks:
            choices = re.findall(r"^\s*([\w ]+?)\s*:\s*([^\n]+)", b, re.M)
            valid &= bool(choices) and all(
                k.strip() + ":" in source and v.strip() + "." in source
                for k, v in choices
            )
        linked = {
            int(m[1]) for name in cases if (m := re.search(r"_frame_(\d+)", name))
        }
        if path.stem == "channels":
            traces = load(docs / "workflow_traces.json")
            linked = {
                r["frame"] for rows in traces.values() for r in rows if "frame" in r
            }
        details.append(
            f"{path.name} {len(blocks)} frames, input/number checks {'OK' if valid else 'incomplete'}, "
            f"{len(linked.intersection(ids))} numbered links"
        )
    report = read(docs / "04_category_partition.md")
    if (docs / "registration.tsl").exists():
        published = [
            line.strip("|").split("|")
            for line in report.partition("## Channel interactions")[0].splitlines()
            if re.match(r"^\|\d+\|", line)
        ]
        recorded = {
            row["id"]: row
            for row in csv.DictReader(
                read(docs / "14_test_execution_results.csv").splitlines()
            )
            if row.get("technique") == "category_partition"
        }
        passed = {
            key.split("::")[-1]
            for key, case in cases.items()
            if case["status"] == "PASS"
        }
        blocks = re.split(r"Test Case\s+", read(docs / "registration.tsl"))[1:]
        mismatches = []
        for frame, block in enumerate(blocks, 1):
            case_id = f"US01-CP-{frame:03d}"
            record = recorded.get(case_id, {})
            method = record.get("test_function", "")
            choices = " / ".join(re.findall(r"^\s*[\w ]+?\s*:\s*([^\n]+)", block, re.M))
            expected = [
                str(frame),
                choices,
                case_id,
                method,
                record.get("expected"),
                record.get("actual"),
            ]
            if (
                published.count(expected) != 1
                or method not in passed
                or f"_frame_{frame}_" not in method
                or record.get("status") != "COMPLETED"
            ):
                mismatches.append(frame)
        if mismatches or len(published) != len(blocks):
            details.append(
                f"Registration frame mapping inconsistent. Review rows {ranges(mismatches)} and table length"
            )
        else:
            details.append(
                f"Verified {len(blocks)} registration mappings against frame choices, method IDs and outcomes"
            )
    return "; ".join(details) or "No TSL input/output pair found"


def research(traces, code):
    counts = Counter()
    for rows in traces.values():
        for row in rows:
            path = row.get("trace") or row.get("condition") or row.get("conditions")
            if not path or "inputs" not in row or "observed" not in row:
                continue
            if code == "SE" and row.get("result") == "sat" and "expected" in row:
                counts["models"] += 1
                counts["non-identical representations to review"] += (
                    row["expected"] != row["observed"]
                )
            if code == "CO":
                counts["observed"] += 1
                for flip in row.get("flips", []):
                    prefix = flip.get("constraints") or flip.get("prefix", [])
                    if not prefix or not flip.get("negated"):
                        continue
                    if (
                        isinstance(path, list)
                        and path[: len(prefix) - 1] != prefix[:-1]
                    ):
                        continue
                    if (
                        flip.get("result", flip.get("status")) in ("sat", "unsat")
                        and "Not(" in prefix[-1]
                    ):
                        counts["prefix reversals"] += 1
    return dict(counts)


def summary(data):
    keys = ("covered_lines", "num_statements", "covered_branches", "num_branches")
    return tuple(
        sum(record.get("summary", {}).get(key, 0) for record in data) for key in keys
    )


def rate(hit, total):
    return ("!" if hit / total < TARGET else "") + f"{hit/total:.1%}" if total else "—"


def fraction(hit, total):
    return ("!" if hit / total < TARGET else "") + f"{hit}/{total}" if total else "—"


def status_for(code, record, stats, links, cases):
    if record["failed"] or any(cases[k]["status"] == "FAIL" for k in links):
        return "F"
    if record["stale"]:
        return "~"
    if not record["data"] and record["paths"]:
        return "N"
    if not record["cases"]:
        return "N" if record["paths"] else "M"
    if not links:
        return "M"
    if all(cases[k]["status"] == "NOT RUN" for k in links):
        return "N"
    if any(cases[k]["status"] != "PASS" or not cases[k]["assertions"] for k in links):
        return "~"
    # Structural execution can be checked mechanically. A test's intent cannot
    # be inferred from execution in a given folder.
    if code == "S" and stats.get("num_statements") and not stats["missing_lines"]:
        return "P"
    if code == "B" and stats.get("num_branches") and not stats["missing_branches"]:
        return "P"
    return "~"


def evidence(issue, code, paths, discovered, root, docs, notes):
    tech = TECHNIQUES.get(code, "decision_table")
    folders = sorted(p for p in root.glob("20*/" + tech) if p.is_dir())
    folder = folders[-1] if folders else root / "unavailable" / tech
    observation = load(folder / "observations.json")
    cases = observation.get("cases", {})
    files = set(map(str, paths))
    expected = {n for f in files for n in discovered[f]}
    failed = bool(
        observation.get("errors")
        or observation.get("exit") not in (0, None, 1)
        or (
            folder.exists()
            and re.search(
                r"ERROR collecting|FAILED \(|ModuleNotFoundError|no tests ran",
                read(folder / "terminal.txt"),
            )
        )
    )
    stale = False
    if observation:
        stale = observation.get("hashes") != fingerprint(issue, paths)
        if expected != set(cases):
            notes.append(
                f"{code} discovery and execution differ by {len(expected ^ set(cases))} node IDs."
            )
            stale = True
        if not (folder / "coverage.json").exists():
            notes.append(f"{code} missing coverage export.")
            stale = True
    else:
        old = load(folder / "cases.json")
        if not old and (docs / "14_test_execution_results.csv").exists():
            old = [
                row
                for row in csv.DictReader(
                    (docs / "14_test_execution_results.csv").read_text().splitlines()
                )
                if row.get("technique") == tech
            ]
        for row in old or []:
            name = row["test_function"]
            key = next(
                (n for n in expected if n.endswith("::" + name)),
                row["test_file"] + "::" + name,
            )
            cases[key] = dict(
                status={"COMPLETED": "PASS", "FAILED": "FAIL"}.get(
                    row["status"], "NOT RUN"
                ),
                assertions=[],
                target=(
                    row["source"],
                    ".".join(
                        v
                        for v in (row["production_class"], row["function"])
                        if v != "module"
                    ),
                ),
            )
        stale = bool(cases)
        if folder.exists() and not cases:
            notes.append(
                f"{code} incomplete worker record. Inspect {folder}/terminal.txt."
            )
            failed = True
    if code in ("SE", "CO"):
        traces = load(folder / "traces.json") or load(docs / f"{tech}.json")
        notes.append(
            f"{code} recorded trace checks {research(traces,code) or 'missing'}. "
            "Check solver scope, path completeness and replay against current sources."
        )
    if stale:
        notes.append(
            f"{code} stale or unverifiable evidence. Source hashes or matching discovery missing."
        )
    if failed:
        notes.append(
            f"{code} worker or collection failure in {folder}. Inspect terminal.txt."
        )
    for key in expected - set(cases):
        cases[key] = dict(status="NOT RUN", assertions=[])
    data = load(folder / "coverage.json").get("files", {})
    if code == "CP":
        notes.append(frames(docs, cases))
    valid = [
        k
        for k, c in cases.items()
        if c["status"] == "PASS" and c["assertions"] and not stale
    ]
    if code == "C" and valid:
        vectors = {m[1] for k in valid if (m := re.search(r"_truth_([01]+)$", k))}
        if vectors:
            notes.append(
                f"Condition suite executed {len(vectors)} distinct named Boolean vectors. Verify predicate mapping."
            )
    if code == "L" and valid:
        trips = {
            int(m[1])
            for k in valid
            if (m := re.search(r"test_(?:hardware|software|visit)_(\d+)_", k))
        }
        if trips:
            notes.append(
                f"Loop suite executed named sizes {sorted(trips)}. Verify each loop's observed trip counts."
            )
    if paths and not expected:
        notes.append(f"{code} no discovered cases. Check imports and test naming.")
    return dict(
        paths=paths, cases=cases, data=data, stale=stale, failed=failed, folder=folder
    )


def aggregate(values):
    values = set(values) - {"–"}
    if not values:
        return STATUS["–"]
    if "F" in values:
        return "FAIL"
    if len(values) == 1:
        return STATUS[values.pop()]
    return "NOT RUN" if values <= {"M", "N"} else "PARTIAL"


def combined(key, records):
    """Count a line or branch only once across current techniques."""
    file, name = key
    selected = [
        r["data"].get(file, {}).get("functions", {}).get(name)
        for r in records.values()
        if not r["stale"]
    ]
    selected = [item for item in selected if item]
    if not selected:
        return None
    stats = []
    for kind in ("lines", "branches"):

        def items(prefix):
            return {
                tuple(x) if isinstance(x, list) else x
                for result in selected
                for x in result[prefix + "_" + kind]
            }

        executed = items("executed")
        possible = executed | items("missing")
        stats.extend((len(executed & possible), len(possible)))
    return stats


def story(issue, discovered):
    scope = STORIES[issue][1]
    keys = [(file, n) for file, names in scope.items() for n in names.split()]
    root = RESULTS / f"issue-{issue}"
    docs = DOCS / f"issue-{issue}"
    paths = defaultdict(list)
    notes = []
    for path in modules(issue):
        code = CODES.get(path.parent.name)
        if not code:
            notes.append(f"Unmapped technique for {path}")
            continue
        paths[code].append(path)
        if not discovered[str(path)]:
            notes.append(f"Discovery missing for {path}")
    codes = list(TECHNIQUES) + (["DT"] if paths["DT"] else [])
    records = {
        c: evidence(issue, c, paths[c], discovered, root, docs, notes) for c in codes
    }
    missing = set(range(1, 16)) - {
        int(p.name[:2]) for p in docs.glob("[0-9][0-9]_*") if p.stat().st_size
    }
    notes.append(
        f"Missing numbered evidence {ranges(missing) or 'none'}. Presence does not verify contents."
    )
    description, flagged = pynguin(root, docs)
    notes.append(description)
    if flagged:
        flagged = [
            "<details><summary>Generated methods without explicit assert or raises (suffix ranges, relative to issue results)</summary>",
            "",
            *flagged,
            "",
            "</details>",
            "",
        ]
    rows, index, measurements, results = [], [], [], defaultdict(list)
    reached = set()
    case_numbers = {}
    totals = Counter()
    means = defaultdict(list)
    for code, record in records.items():
        cases = record["cases"]
        stale = record["stale"]
        for name, case in sorted(cases.items()):
            number = len(index) + 1
            case_numbers[name] = number
            state = case["status"]
            if not stale:
                totals[state] += 1
            assertion = "historical" if stale else str(len(case["assertions"]))
            if not stale and state == "PASS" and not case["assertions"]:
                assertion = "NO EXECUTED ORACLE"
                notes.append(f"Check assertion-free case {number} ({name}).")
            index.append(f"|{number}|{code}|`{name}`|{state}|{assertion}|")
        functions = record["data"]
        if not cases and not functions:
            continue
        data = [
            functions[f]["functions"][n]
            for f, n in keys
            if n in functions.get(f, {}).get("functions", {})
        ]
        lines, total, branches, count = summary(data)
        if not stale and total and code != "DT":
            group = (
                "Black-box"
                if code in ("EP", "BV", "CP", "R")
                else "Research" if code in ("SE", "CO") else "White-box"
            )
            means[group].append((lines / total, branches / count if count else None))
        if not stale and len(data) != len(keys):
            notes.append(
                f"{code} lacks per-function coverage for {len(keys)-len(data)} functions."
            )
        scores = Counter(case["status"] for case in cases.values())
        measurements.append(
            f"|{code}|{record['folder'].parent.name}|{'historical' if stale else 'current'}|"
            f"{scores['PASS']}/{scores['FAIL']}/{scores['NOT RUN']}|{len(data)}/{len(keys)}|"
            f"{rate(lines,total)}|{rate(branches,count)}|"
        )
    for group, pairs in means.items():
        scores = [
            rate(
                sum(x for x in values if x is not None),
                sum(x is not None for x in values),
            )
            for values in zip(*pairs)
        ]
        notes.append(
            f"{group} measured mean over {len(pairs)} techniques, statements {scores[0]}, branches {scores[1]}."
        )
    union = []
    for key in keys:
        file, func = key
        cells = []
        counts = combined(key, records)
        if counts:
            union.append(counts)
            a, b, c, d = counts
            cells.append(f"{fraction(a,b)}·{fraction(c,d)}")
        else:
            cells.append("—")
        for code, record in records.items():
            cases = record["cases"]
            detail = record["data"].get(file, {}).get("functions", {}).get(func, {})
            stats = detail.get("summary", {})
            links = {
                name
                for contexts in detail.get("contexts", {}).values()
                for name in contexts
                if name in cases
            }
            if record["stale"]:
                links.update(
                    name for name, c in cases.items() if c.get("target") == key
                )
            elif any(
                cases[n]["status"] == "PASS" and cases[n]["assertions"] for n in links
            ):
                reached.add(key)
            applicable_here = applicable(key, code, stats)
            state = (
                status_for(code, record, stats, links, cases)
                if applicable_here
                else "–"
            )
            if record["stale"] and not links and not detail and state == "~":
                state = "M"
            # Explicitly reviewed cross-technique cases. Never inherit an entire
            # folder's percentages for a subset of cases.
            for source, pattern in ALSO.get((issue, code, func), []):
                other = records.get(source)
                if not other or other["stale"]:
                    continue
                measured = (
                    other["data"].get(file, {}).get("functions", {}).get(func, {})
                )
                extra = {
                    n
                    for ids in measured.get("contexts", {}).values()
                    for n in ids
                    if re.search(pattern, n.split("::")[-1])
                    and n in other["cases"]
                    and other["cases"][n]["assertions"]
                }
                if extra and state in ("M", "N", "~"):
                    links.update(extra)
                    state = (
                        "F"
                        if any(other["cases"][n]["status"] == "FAIL" for n in extra)
                        else "~"
                    )
            results[code].append(state)
            value = state
            if detail:
                line, total, hit, count = summary([detail])
                value += f" {fraction(line,total)}·{fraction(hit,count)}"
            if links:
                value += " [" + ranges(case_numbers[x] for x in links) + "]"
            cells.append(value)
        rows.append(f"|`{file}`|`{func}`|" + "|".join(cells) + "|")
    untested = [f"`{file} {fn}`" for file, fn in keys if (file, fn) not in reached]
    if union:
        a, b, c, d = map(sum, zip(*union))
        notes.insert(
            0,
            f"Combined current execution across {len(union)} functions, statements {fraction(a,b)} ({rate(a,b)}), branches {fraction(c,d)} ({rate(c,d)}).",
        )
    matrix = [aggregate(results[c]) for c in TECHNIQUES]
    details = [
        f"## #{issue} {TITLES[issue]}",
        "",
        f"{len(keys)} functions. Current tests {totals['PASS']} passed, {totals['FAIL']} failed, {totals['NOT RUN']} not run.",
        "",
        f"**No current assertion-backed execution ({len(untested)})** "
        + (", ".join(untested) or "None."),
        "",
        *["- " + note for note in notes],
        "",
        "|Method|Run|Evidence|Pass/fail/not run|Functions measured|Statements|Branches|",
        "|---|---|---|---|---|---|---|",
        *measurements,
        "",
        "### Function gaps",
        "",
        "|Production file|Function|Combined|" + "|".join(codes) + "|",
        "|---" * (3 + len(codes)) + "|",
        *rows,
        "",
        "<details><summary>Case index and execution records</summary>",
        "",
        "|ID|Method|Test file and node|Execution|Oracle lines|",
        "|---|---|---|---|---|",
        *index,
        "",
        "</details>",
        "",
        *flagged,
    ]
    return matrix, details


def main():
    os.chdir(ROOT)
    PROBLEMS.clear()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--story", type=int, choices=sorted(STORIES), action="append")
    args = parser.parse_args()
    selected = sorted(set(args.story or STORIES))
    discovered = collect()
    supplemental = []
    for path in sorted(Path("wkpk1/test").glob("*/*/test*.py")):
        if not discovered[str(path)]:
            PROBLEMS.append(f"No cases collected from {path}.")
        elif not re.match(r"test_us\d+_", path.name):
            supplemental.append(f"`{path}` ({len(discovered[str(path)])})")
    if supplemental:
        PROBLEMS.append(
            "Outside story selectors, no current case mapping for "
            + ", ".join(supplemental)
            + "."
        )
    matrix = ["|Issue|" + "|".join(TECHNIQUES) + "|", "|---" * 12 + "|"]
    detail = []
    for i in selected:
        if not STORIES[i][1]:
            matrix.append(f"|#{i} {TITLES[i]}|" + "MISSING|" * 11)
            continue
        states, section = story(i, discovered)
        matrix.append(f"|#{i} {TITLES[i]}|" + "|".join(states) + "|")
        detail.extend(section)
    report = [
        "# Asset Manager testing completeness",
        "",
        "Scope follows the implemented issue entry points, local calls, validators and shared helpers in scripts/story_scope.py. "
        "Unimplemented issues have no production scope. Check dynamic dispatch and new framework hooks when adding a story.",
        "",
        "## Story by technique",
        "",
        *matrix,
        "",
        "## Discovery and collection",
        "",
        *["- " + p for p in PROBLEMS],
        "",
        "The runner selects story-named tests. Other collected suites remain supplemental without per-case evidence. "
        "Collecting a test does not execute it.",
        "",
        "## How to read the function gaps",
        "",
        "Each cell gives technique status, covered/possible statements · covered/possible pure branches, then case IDs in brackets. "
        "Numbers refer to the issue’s case index. A dash in a ratio means no opportunities. Blank metrics mean unmeasured. "
        "A case link shows execution, not proof that an assertion checks that specific function. Historical links use declared targets only. Research trace comparisons are literal, so different representations require review and do not establish failure.",
        "",
        " • ".join(f"{k} = {v}" for k, v in STATUS.items()),
        "",
        "– applies to C without a local predicate, L without a loop or comprehension, and B without a decision, loop, handler or measured branch. "
        "M needs a linked test and record. N needs execution. F needs investigation and rerun. ~ requires the checks below. "
        "Only full measured S or B with successful linked cases and executed oracle lines can pass automatically. "
        "Oracle checks are heuristic and include shared test helpers. Review semantics manually.",
        "",
        "The standard targets 100% reachable statements and branches. ! marks results below 85%. "
        "Means weight available techniques equally. Missing, historical and supplemental measurements are excluded. "
        "Incomplete means cannot establish compliance. DT is supplemental. Specific cases in other folders can supply partial design evidence without a separate coverage measurement.",
        "",
        "|Code|Technique|Evidence needed for unresolved cells|",
        "|---|---|---|",
        *[
            f"|{c}|{TECHNIQUES.get(c,'decision_table')}|{work}|"
            for c, work in WORK.items()
        ],
        "",
        "Evidence lives under .story-results/issue-N/RUN/technique/ and docs/testing/issue-N/. "
        "Focused runs store observations.json and coverage.json. Older records without matching content hashes remain historical. "
        "Use `python scripts/run_story_tests.py --story N --focused` to refresh ordinary tests, then `python scripts/audit_testing_completeness.py`.",
        "",
        *detail,
    ]
    path = DOCS / "testing_completeness.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(report).rstrip() + "\n")
    print(path)
    print("\n".join(matrix))


if __name__ == "__main__":
    main()
