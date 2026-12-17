# US-07 · Software licence compliance

The [audit](audit.md) combines 28 focused tests and two Z3 tests across 46 functions. The isolated US-01 through US-08 regression run passed all 428 tests. The [employee return import](../employee_api_collection_blocker.md) still blocks full repository collection.

Use the story environment with a temporary ITAM_DATA_DIR.

```sh
python scripts/run_story_tests.py --story 8 --focused
python scripts/run_story_tests.py --story 8 --group research
python scripts/audit_testing_completeness.py --story 8
```

Assessment tests use 1 March 2025 and the following day for expiry checks. The decision table checks 192 combinations of licence type, seats, installations, expiry and conflict. Six mutations changed the expected outcome at seat, conflict, expiry and installation-count boundaries. The symbolic model replays seven decision regions. Concolic checks exercise four feasible expiry and capacity paths at five seats.

Terminal checks cover hidden input, validation errors, failed saves and conflict explanations. Storage checks verify masking, hashing, public responses, historical snapshots and loading JSON without an assessment collection. The site expiry test checks conflict precedence and rollback after audit failure. Direct helper tests cover default input and titled Boolean output. Generated category frames and extended mutation and research runs remain outstanding.
