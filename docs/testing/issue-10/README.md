# US-09 · Asset lifecycle management

The [audit](audit.md) combines 25 focused tests and two Z3 tests across 36 functions. All 455 US-01 through US-09 tests passed with temporary databases. The [employee return import](../employee_api_collection_blocker.md) still blocks full repository collection.

Run in the story environment with a temporary ITAM_DATA_DIR.

```sh
python scripts/run_story_tests.py --story 10 --focused
python scripts/run_story_tests.py --story 10 --group research
python scripts/audit_testing_completeness.py --story 10
```

The [matrix](transitions.md) and symbolic model cover 36 status pairs. Concolic testing replays eight source and outcome combinations using a lookup model. Mutation checks alter permitted edges, the source comparison and the active maintenance guard. Failure tests compare memory and persisted data after rejection, audit failure and save failure.

Direct helper tests cover prompt defaults, optional input and Boolean and list formatting. The transfer and damaged-return scenario verifies manual release, chronological history and audit integrity after rollback. Generated category frames, extended mutation analysis and broader research traces remain outstanding.
