# fcn4 Employee Testing Pack (US11–US19)

This pack adds technique-specific tests for the Employee implementation without changing the existing application or existing test files.

## Layout

- `fcn4/test/blackbox/equivalence_partitioning/` — valid and invalid input classes.
- `fcn4/test/blackbox/boundary_value/` — rating limits, text length and loan date boundaries.
- `fcn4/test/blackbox/category_partition/` — urgency, incident and condition categories.
- `fcn4/test/blackbox/decision_table/` — ownership, account state and request lifecycle combinations.
- `fcn4/test/blackbox/random_testing/` — seeded reproducible random inputs.
- `fcn4/test/whitebox/statement_testing/` — executes the service operations and their normal statements.
- `fcn4/test/whitebox/branch_testing/` — exercises true/false and exception branches.
- `fcn4/test/whitebox/condition_testing/` — varies individual conditions in guards.
- `fcn4/test/whitebox/loop_testing/` — zero, one and multiple assignment/request records.
- `fcn4/test/whitebox/mutation_testing/` — mutation-sensitive assertions for common guard changes. These are mutation-oriented tests, not a mutation score from a mutation tool.
- `fcn4/test/whitebox/symbolic_execution/` — Z3 path-condition models for rating and loan-date decisions.
- `fcn4/test/whitebox/concolic_testing/` — concrete executions followed by Z3-solved alternate path inputs.

## Run

Install project dependencies first:

```bash
python -m pip install -r requirements.txt
```

Run only this pack:

```bash
python -m pytest -v fcn4/test
```

Run one technique at a time:

```bash
python -m pytest -v fcn4/test/blackbox/equivalence_partitioning
python -m pytest -v fcn4/test/blackbox/boundary_value
python -m pytest -v fcn4/test/blackbox/category_partition
python -m pytest -v fcn4/test/blackbox/decision_table
python -m pytest -v fcn4/test/blackbox/random_testing
python -m pytest -v fcn4/test/whitebox/statement_testing
python -m pytest -v fcn4/test/whitebox/branch_testing
python -m pytest -v fcn4/test/whitebox/condition_testing
python -m pytest -v fcn4/test/whitebox/loop_testing
python -m pytest -v fcn4/test/whitebox/mutation_testing
python -m pytest -v fcn4/test/whitebox/symbolic_execution
python -m pytest -v fcn4/test/whitebox/concolic_testing
```

Coverage for a selected technique (replace the path with the technique folder):

```bash
python -m coverage erase
python -m coverage run --branch -m pytest fcn4/test/blackbox/boundary_value
python -m coverage report -m services/employee_service.py
python -m coverage html
```

Repeat separately for each technique and retain the terminal output / HTML report as evidence. A combined run can also be used as an overall supplementary measure:

```bash
python -m coverage erase
python -m coverage run --branch -m pytest fcn4/test
python -m coverage report -m services/employee_service.py
python -m coverage html
```

## Function-to-test mapping

| Employee service function | Relevant techniques |
|---|---|
| `_employee_id`, `_text` | Equivalence, boundary, condition |
| `_active_assignment` | Equivalence, decision table, branch, condition |
| `get_my_assigned_assets` | Statement, loop |
| `get_my_asset_details` | Equivalence, decision table, branch |
| `_new_request`, `_submit` | Statement, decision table, branch |
| `submit_support_request` | Equivalence, category, decision table, random |
| `submit_replacement_request` | Statement, decision table |
| `acknowledge_asset_receipt` | Category, branch, loop (duplicate scan) |
| `report_lost_or_stolen_asset` | Category, branch, condition |
| `request_temporary_loan` | Boundary, condition, branch, symbolic, concolic |
| `request_asset_return` | Category, statement |
| `submit_condition_feedback` | Boundary, category, branch, symbolic, concolic |
| `get_my_requests`, `list_employee_requests` | Statement, branch, loop |
| `update_employee_request` | Decision table, branch, mutation-oriented |

## Symbolic path-condition example

For `submit_condition_feedback`, the rating guard is `1 <= rating <= 5` and rejects booleans/non-integers.

```text
                         rating is int and not bool?
                           /                 \
                         No                   Yes
                      Reject              1 <= rating <= 5?
                                           /          \
                                         Yes          No
                                        Accept       Reject
```

For integer rating `r`, the main path conditions are:

- PC1 (accepted): `r >= 1 AND r <= 5`; representative values: 1 and 5.
- PC2 (too low): `r < 1`; representative value: 0.
- PC3 (too high): `r > 5`; representative value: 6.
- PC4 (wrong type): `not isinstance(r, int) OR isinstance(r, bool)`; representative values: `2.5` and `True`.

For `request_temporary_loan`, after both values are dates:

- PC1 (accepted): `needed_until >= needed_from`.
- PC2 (rejected): `needed_until < needed_from`.
- PC3 (wrong type): either argument is not a `date`.

The Z3 tests encode these path constraints and check satisfiability, then call the real implementation with representative concrete values. This is a focused symbolic path-condition model, not a claim that a whole-program automatic symbolic executor was run.

## Concolic approach

The concolic tests first execute the real function with a concrete valid input. They then solve a negated/alternate path constraint with Z3 and replay the generated input against the real function. For example, rating `3` follows the valid path; the solver generates a rating below `1`, which is replayed and expected to be rejected.

## Evidence and limitations

- The tests use isolated in-memory JSON collections and a temporary database path; they do not alter the project's real `database/itam_db.json`.
- The random tests use fixed seeds so results are repeatable.
- The mutation folder contains assertions intended to kill common mutations. A formal mutation score requires running a mutation-testing tool and recording its output separately.
- Symbolic/concolic tests require `z3-solver`, already listed in the project's `requirements.txt`. If Z3 is unavailable, pytest marks those two modules skipped; install dependencies and rerun them before claiming that research tests passed.
- Coverage percentages and final pass rates must be measured in the target development environment. Do not copy a percentage from another machine or infer it from test count.
