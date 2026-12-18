# Asset Manager testing

After the [four corrections](defects.md) on development `6a5b5956`, **864 of 864 cases passed**, up from 851. The [test register](test_cases.csv) pairs original observations with integrated outcomes. The [regression archive](regression.zip) contains the integrated JUnit report and log, original failure evidence and historical measurement tables. Only the nine Asset Manager stories were selected.

| Story and evidence | Pass | Fail | Functions | Mean S / B % | Union S / B % | Frames |
|---|---:|---:|---:|---:|---:|---:|
| [US-01 Registration](issue-2/) | 218 | 0 | 36 | 81.40 / 72.60 | 99.53 / 97.22 | 24 |
| [US-02 Retirement](issue-3/) | 38 | 0 | 42 | 24.62 / 21.24 | 98.89 / 98.18 | 13 |
| [US-03 Search](issue-4/) | 85 | 0 | 27 | 78.23 / 73.52 | 99.47 / 96.74 | 15 |
| [US-04 Allocation](issue-5/) | 83 | 0 | 37 | 59.28 / 55.37 | 100.00 / 100.00 | 15 |
| [US-05 Transfer and return](issue-6/) | 81 | 0 | 46 | 70.04 / 58.59 | 100.00 / 100.00 | 12 |
| [US-06 Asset updates](issue-7/) | 73 | 0 | 34 | 36.40 / 31.98 | 99.20 / 97.27 | 39 |
| [US-07 Licence compliance](issue-8/) | 115 | 0 | 47 | 28.97 / 22.73 | 100.00 / 100.00 | 78 |
| [US-08 Maintenance](issue-9/) | 105 | 0 | 48 | 40.48 / 33.03 | 100.00 / 100.00 | 72 |
| [US-09 Lifecycle status](issue-10/) | 66 | 0 | 36 | 35.82 / 22.51 | 100.00 / 100.00 | 36 |

## Reproduce the integrated run

From the repository root, use Python 3.12 with [the pinned testing packages](../../scripts/story-requirements.txt). For a fresh environment, run the first two commands. The existing parent environment can also be used directly.

```sh
python3.12 -m venv ../.venv-coursework
../.venv-coursework/bin/python -m pip install -r scripts/story-requirements.txt
P=../.venv-coursework/bin/python
export PYTHONDONTWRITEBYTECODE=1
OUT=$(mktemp -d)
export ITAM_DATA_DIR="$OUT/data"
"$P" -m pytest -q --tb=short --junitxml="$OUT/integrated.xml" wkpk1/test/*/*/test_us0[1-9]_*.py
```

A passing run exits with code 0. To demonstrate one case, replace the glob with its quoted pytest node from the register. Use the story together with its original ID. Allocation and transfer use local numeric IDs. Design IDs remain separate. Function names and assertion lines are grouped by source file. Inputs, fixtures and assertions are in the linked test modules. The integration run checked pass/fail status against the earlier observations.

## Reading the measurements

[Coverage by technique](coverage_summary.csv) and [function traceability](function_coverage.csv) use coverage.py test-body measurements refreshed for US-02, US-06, US-07 and US-08. Other stories retain baseline measurements. The original archive also documents the separate employee API collection blocker. US-07 now includes find_active_assignment. Archived generation, mutation and path exports describe the original run. S counts executed statements and B counts branch destinations. The union counts each covered location once within a function. A zero branch denominator means no measurable branch. Measurement batch labels identify the source runs.

The mean gives each of the following 11 techniques equal weight. Black-box tests use equivalence partitions, boundaries, category partitions and seeded random inputs. White-box tests check conditions, loops, statements, branches and mutants. Research covers symbolic and concolic execution. The nine US-05 decision-table cases contribute to the run and union only. All nine means remain below the 85% target. Coverage of a function does not establish every path or outcome.

## Evidence by issue

- Each issue contains the TSLGenerator input (.txt), original frames (.tsl) and frames.csv mapping. The 304 frames include ten registration channel subtests in a single case. Keep the original filenames because the tests read them. With TSLGenerator on PATH, `tsl docs/testing/issue-7/edit.txt -o "$OUT/edit.tsl"` reproduces the update specification output.
- Symbolic JSON records models and concrete replays. Concolic JSON records seeds, decisions and reversed prefixes. The seven additional guard trees map x and y to finite input domains. Production line observations verify the modelled decisions. Each tree has three observed paths. Fixed-seed contradictions and negative indices are UNSAT controls. Registration retains its [original trees](issue-2/research.md), separate guard JSON and [12 representation checks](issue-2/trace-reconciliation.csv). See also the [allocation](issue-5/research.md) and [transfer](issue-6/research.md) constraints. Exploration is bounded.
- Each pynguin.zip preserves generated source, configuration, logs and replay evidence. Repeated source across experiments is retained with its run context. experiments.csv, where present, identifies repeated hashes. Generated outcomes, including strict expected failures and invalid calls, are separate from the 864 curated tests. Registration retains its earlier [design and tool results](issue-2/design.md) and [execution export](issue-2/14_test_execution_results.csv) for the existing audit script.
- Keep module mutation trials separate from targeted Pynguin guard mutations and manual changes. The seven-story sample recorded 40 CLI kills, 148 survivors and 18 timeouts, 26 of 31 targeted guard kills and 34 of 34 manual kills. The US-09 LINE retry reused an identical BRANCH replay. The two custody stories have separate scoped Pynguin results, including the initial US-05 survivors. No survivor is presumed equivalent.

## Further demonstrations

With the same environment, run `"$P" scripts/run_story_tests.py --story 7 --focused` for the update techniques and `"$P" scripts/run_story_tests.py --story 7 --group research` for research. Set STORY_TRACE_DIR and CUSTODY_EVIDENCE to existing temporary directories to export traces. Scripts use issue numbers, one more than the story number.

For a fresh isolated generation example, use `"$P" scripts/generate_story_tests.py --story 7 --seed 7 services.asset_lifecycle_service`. Review generated Python before passing its path to `scripts/replay_generated.py`. The seven-story runs used the issue number as seed. US-04 and US-05 used seed 0 with the BRANCH metric. For these two issues, use the generate function in `scripts/generate_story_tests.py` with the archived module and mode. The original command lines and tool versions are retained in the archives.
