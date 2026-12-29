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

Combined statement coverage ranged from 98.89% to 100%, while branch coverage ranged from 96.74% to 100% across the nine user stories. Individual techniques exercised different execution paths, resulting in varying coverage levels. Coverage was remeasured using coverage.py for the four corrected stories, with baseline measurements retained for unchanged suites. Shared functions were included in each applicable user story.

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

Follow [Section 4 of the root README](../../README.md#4-how-to-run) to install [requirements.txt](../../requirements.txt) in a Python 3.12 virtual environment. Run the commands below from the repository root with that environment activated. University Linux verification remains pending.

```sh
P=python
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

Optional generation requires the TSLGenerator `tsl` executable (revision `1c05905`) and Pynguin from the [pinned research dependencies](../../scripts/story-requirements.txt). Use disposable storage and review generated code before replay.

```sh
tsl docs/testing/issue-7/edit.txt -o "$ITAM_DATA_DIR/edit.tsl"
"$P" scripts/generate_story_tests.py --story 7 --seed 7 services.asset_lifecycle_service
```

The tests read the original specifications, frames and mutation replay inputs under `docs/testing/issue-N/`. The separate coursework evidence bundle contains the case register, coverage details, research traces and original tool outputs. For historical registration checks, copy the bundle’s `docs/testing/issue-2/` into the same location in a disposable checkout before running `"$P" scripts/audit_testing_completeness.py --story 2`. The regression suite needs no external evidence.

### Testing environment

Run these commands from the project root in the same Bash session. Each loop prints a separate coverage report for each listed technique. The combined command reports coverage across `services.asset_service` and `services.asset_lifecycle_service` for all matching files, including symbolic and concolic tests.

```bash
source .venv/bin/activate
export ITAM_DATA_DIR="$(mktemp -d)"
```

### Black-box testing and coverage by technique

```bash
for t in equivalence_partitioning boundary_value category_partition decision_table random_testing
do
    echo "Testing: $t"
    python -m pytest -q --cov=services.asset_service \
    --cov=services.asset_lifecycle_service \
    --cov-branch --cov-report=term \
    wkpk1/test/blackbox/"$t"/test_us0[1-9]_*.py
done
```

### White-box testing and coverage by technique

```bash
for t in statement_testing branch_testing condition_testing loop_testing mutation_testing
do
    echo "Testing: $t"
    python -m pytest -q --cov=services.asset_service \
    --cov=services.asset_lifecycle_service \
    --cov-branch --cov-report=term \
    wkpk1/test/whitebox/"$t"/test_us0[1-9]_*.py
done
```

### Combined Asset Manager testing and coverage

```bash
python -m pytest -q --cov=services.asset_service \
--cov=services.asset_lifecycle_service \
--cov-branch --cov-report=term \
wkpk1/test/*/*/test_us0[1-9]_*.py
```

### Restore the default database location

```bash
unset ITAM_DATA_DIR
```

---

# System Administrator testing

## Scope

The `tj158` System Administrator test suite passes **484 of 484 tests** (**265 black-box** and **219 white-box**), covering user stories US-20 to US-28 and all public functions across `services/user_service.py`, `services/auth_service.py`, `services/system_admin_service.py`, `database/user_repository.py`, and `terminal/admin.py`.

## Results by story

| Story | Passed | Failed |
|---|---:|---:|
| US-20 User creation | 105 | 0 |
| US-21 User edit | 27 | 0 |
| US-22 User deactivation | 22 | 0 |
| US-23 Role assignment | 36 | 0 |
| US-24 User search | 34 | 0 |
| US-25 Authentication | 29 | 0 |
| US-26 Login lockout | 26 | 0 |
| US-27 Backup | 21 | 0 |
| US-28 Restore | 27 | 0 |
| Shared & service-function suites | 157 | 0 |
| **Total** | **484** | **0** |

## Code coverage

Measured with `coverage run --branch -m pytest tj158 -q`:

| Module | Stmts | Miss | Branch | BrPart | Cover |
|---|---:|---:|---:|---:|---:|
| `database/user_repository.py` | 63 | 0 | 8 | 0 | 100% |
| `services/auth_service.py` | 119 | 0 | 26 | 0 | 100% |
| `services/system_admin_service.py` | 180 | 0 | 38 | 0 | 100% |
| `services/user_service.py` | 121 | 0 | 36 | 0 | 100% |
| `terminal/admin.py` | 145 | 0 | 20 | 0 | 100% |
| **TOTAL** | **628** | **0** | **128** | **0** | **100%** |

## Techniques covered

- **Black-box (265 tests):** `boundary_value` (79), `category_partition` (68), `equivalence_partitioning` (60), `decision_table` (21), `search_filter` (20), `random_testing` (17).
- **White-box (219 tests):** `branch_testing` (38), `symbolic_execution` (36), `concolic_testing` (36), `condition_testing` (25), `mutation_testing` (22), `statement_testing` (18), `loop_testing` (14), `branch_coverage` (10), `statement_coverage` (10), `search_coverage` (10).
- **Symbolic execution & concolic testing:** Uses Z3 across US-20 to US-28 plus all 23 remaining public System Administrator service functions (`test_admin_functions.py` in both `symbolic_execution` and `concolic_testing`).

## Reproduce the tests

From the repository root with your virtual environment active:

```sh
pip install z3-solver coverage
export ITAM_DATA_DIR="$(mktemp -d)"

# Full System Administrator suite (484 tests)
pytest tj158 -q

# By category or technique
pytest tj158/test/blackbox -q
pytest tj158/test/whitebox -q
pytest tj158/test/whitebox/symbolic_execution -q

# Statement and branch coverage across System Administrator modules
coverage run --branch -m pytest tj158 -q
coverage report --include="services/user_service.py,services/auth_service.py,services/system_admin_service.py,database/user_repository.py,terminal/admin.py"

# Mutation testing script
python -m tj158.test.whitebox.mutation_testing.guard_mutants

unset ITAM_DATA_DIR
```
