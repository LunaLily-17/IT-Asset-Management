# rrm29 Auditor Testing



## Run

Install project dependencies first:

```bash
python -m pip install -r requirements.txt
```

Use a temporary database to preserve existing application data:

```bash
export ITAM_DATA_DIR="$(mktemp -d)"
```

Run only this pack:

```bash
python -m pytest -v rrm29/test
```

Run one technique at a time:

```bash
python -m pytest -v rrm29/test/blackbox/equivalence_partitioning
python -m pytest -v rrm29/test/blackbox/boundary_value
python -m pytest -v rrm29/test/blackbox/category_partition
python -m pytest -v rrm29/test/blackbox/decision_table
python -m pytest -v rrm29/test/blackbox/random_testing
python -m pytest -v rrm29/test/whitebox/statement_testing
python -m pytest -v rrm29/test/whitebox/branch_testing
python -m pytest -v rrm29/test/whitebox/condition_testing
python -m pytest -v rrm29/test/whitebox/loop_testing
python -m pytest -v rrm29/test/whitebox/mutation_testing
python -m pytest -v rrm29/test/whitebox/symbolic_execution
python -m pytest -v rrm29/test/whitebox/concolic_testing
```

Run Rohit's original tests on their own:

```bash
python -m pytest -v rrm29/test/blackbox/test_cli_auditor.py
python -m pytest -v rrm29/test/whitebox/test_wb_auditor.py
```

Branch coverage for the whole pack:

```bash
python -m coverage erase
python -m coverage run --branch -m pytest rrm29/test
python -m coverage report -m services/auditor_service.py terminal/auditor.py
python -m coverage html
```

Coverage for a selected technique (replace the path with the technique folder):

```bash
python -m coverage erase
python -m coverage run --branch -m pytest rrm29/test/blackbox/boundary_value
python -m coverage report -m services/auditor_service.py terminal/auditor.py
```

Afterwards:

```bash
unset ITAM_DATA_DIR
```

## Function-to-test mapping

| Auditor function | Relevant techniques |
|---|---|
| `parse_timestamp`, `format_timestamp` | Equivalence, statement |
| `account_label`, `resolve_user` | Equivalence, statement |
| `all_entries`, `view_logs` | Boundary, statement, loop, mutation |
| `find_entry`, `display_rows`, `entry_details` | Statement, branch, mutation |
| `matches_filters`, `search_logs` | Equivalence, boundary, condition, random, branch, concolic |
| `check_date_range` | Boundary, decision table, condition, random, mutation, symbolic, concolic |
| `describe_filters` | Statement |
| `asset_changes` | Category, statement, branch |
| `account_activity` | Category, statement |
| `missing_fields`, `incomplete_entries` | Category, branch, loop |
| `custody_trail` | Statement, branch, loop |
| `generate_report`, `report_text` | Statement |
| `export_records` | Equivalence, boundary, category, branch |
| `save_text` | Statement, branch |
| `check_consistency` | Decision table, loop, mutation, symbolic, concolic |
| `terminal/auditor.py` (Auditor menu) | Rohit's terminal tests |

