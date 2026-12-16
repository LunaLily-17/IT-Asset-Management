# Employee API collection blocker

Default pytest collection fails in `tests/test_assets.py` when `main.py` imports
`routes/employee.py`. The employee router imports `get_employee_return_information`,
which is absent from `services/asset_service.py`. The import originated in employee
management commit `98be3bc`. The shared wkpk1 client fixture also imports the app
during setup.

Reproduce with `python -m pytest --collect-only -q`. The employee API maintainer
should reconcile the service contract and router import, then verify full collection
and employee return queries. The focused Asset Manager runs do not verify app startup.
