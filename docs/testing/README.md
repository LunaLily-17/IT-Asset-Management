# Asset Manager testing

## Scope

The nine wkpk1 stories passed **864 of 864 tests** after four corrections. The same suite previously passed 851 and failed 13. The run covers Asset Manager behaviour in isolation. It does not verify application startup or resolve the separate Employee API collection error.

## Results by story

Coverage percentages are shown as **statements / branches**. The union counts each location once. The mean gives each of the 11 techniques equal weight. The nine supplementary decision-table cases in US-05 count towards the test total and union only.

| Story | Issue | Passed | Failed | Union % | Mean % | Frames |
|---|---:|---:|---:|---:|---:|---:|
| US-01 Registration | #2 | 218 | 0 | 99.53 / 97.22 | 81.40 / 72.60 | 24 |
| US-02 Retirement | #3 | 38 | 0 | 98.89 / 98.18 | 24.62 / 21.24 | 13 |
| US-03 Search | #4 | 85 | 0 | 99.47 / 96.74 | 78.23 / 73.52 | 15 |
| US-04 Allocation | #5 | 83 | 0 | 100 / 100 | 59.28 / 55.37 | 15 |
| US-05 Transfer and return | #6 | 81 | 0 | 100 / 100 | 70.04 / 58.59 | 12 |
| US-06 Asset updates | #7 | 73 | 0 | 99.20 / 97.27 | 36.40 / 31.98 | 39 |
| US-07 Licence compliance | #8 | 115 | 0 | 100 / 100 | 28.97 / 22.73 | 78 |
| US-08 Maintenance | #9 | 105 | 0 | 100 / 100 | 40.48 / 33.03 | 72 |
| US-09 Lifecycle | #10 | 66 | 0 | 100 / 100 | 35.82 / 22.51 | 36 |

All nine technique means remain below the 85% target. The four corrected stories were remeasured with coverage.py. Other figures come from the unchanged baseline suites. Functions shared between stories count in each applicable scope.

## Corrected regressions

| Story | Correction verified | Now passing |
|---|---|---:|
| US-02 | Retry a duplicate retirement ID and preserve the earlier record. | 1/1 |
| US-06 | Reject absent or blank actors without changing inventory, disk or audit. | 3/3 |
| US-07 | Count distinct employees for per-user licences. Missing attribution gives an inconclusive result unless an earlier rule decides it. | 5/5 |
| US-08 | Preserve a manual hold and its reason when the last repair closes. | 4/4 |

## Techniques and findings

- **Black box** — equivalence partitioning, boundary values, category partition and random testing. TSLGenerator produced 304 mapped frames. Ten registration channel frames share one test.
- **White box** — condition, loop, statement, branch and mutation testing. Targeted Pynguin runs killed 19/19 allocation and 15/15 transfer mutants. The other seven stories killed 26/31 selected guard mutants. These samples cover different operators and functions.
- **Research** — symbolic execution and concolic testing. Z3 produced five feasible transfer date paths. Reversing nine recipient prefixes reached four distinct paths. Seven additional bounded guard trees each reached three paths. Registration adapts the course `mini_concolic.py` prefix reversal method. The models do not exhaust all inputs.

Separate Pynguin 0.48.0 RANDOM replays recorded 459 passes, 819 expected failures and 12 failures. The 12 involved nine missing records and three invalid calls. Counts include repeated generated source. Generated trials are excluded from the 864 tests.

## Reproduce the tests

From the repository root on Python 3.12, install the [pinned dependencies](../../scripts/story-requirements.txt) once. University Linux verification remains pending.

```sh
python3.12 -m venv ../.venv-coursework
P=../.venv-coursework/bin/python
"$P" -m pip install -r scripts/story-requirements.txt
export PYTHONDONTWRITEBYTECODE=1
export ITAM_DATA_DIR=$(mktemp -d)
"$P" -m pytest -q --tb=short wkpk1/test/*/*/test_us0[1-9]_*.py
```

The packages are `wkpk1.test.blackbox.<technique>` and `wkpk1.test.whitebox.<technique>`. For a single technique or new measurements, use the following examples for US-06. Story scripts take the **issue number**.

```sh
"$P" -m pytest -q wkpk1/test/blackbox/category_partition/test_us06_asset_update.py
"$P" scripts/run_story_tests.py --story 7 --focused
"$P" scripts/run_story_tests.py --story 7 --group research
```

Optional generation requires the TSLGenerator `tsl` executable (revision `1c05905`) and Pynguin. Use disposable storage and review generated code before replay.

```sh
tsl docs/testing/issue-7/edit.txt -o "$ITAM_DATA_DIR/edit.tsl"
"$P" scripts/generate_story_tests.py --story 7 --seed 7 services.asset_lifecycle_service
```

The tests read the original specifications, frames and mutation replay inputs under `docs/testing/issue-N/`. The separate coursework evidence bundle contains the case register, coverage details, research traces and original tool outputs. For historical registration checks, copy the bundle’s `docs/testing/issue-2/` into the same location in a disposable checkout before running `"$P" scripts/audit_testing_completeness.py --story 2`. The regression suite needs no external evidence.
