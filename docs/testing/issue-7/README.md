# US-06 · Update asset data

The [audit](audit.md) combines 24 focused tests and two Z3 tests over 34 functions. The US-01 through US-06 regression run passed all 369 tests using temporary storage. Full repository collection remains blocked by the employee return import.

Run with the story environment and a temporary ITAM_DATA_DIR.

```sh
python scripts/run_story_tests.py --story 7 --focused
python scripts/run_story_tests.py --story 7 --group research
python scripts/audit_testing_completeness.py --story 7
```

Category tests exercise a hand-written field compatibility matrix. Three change-detection mutants were killed. Symbolic tests replay four title and cost regions. Concolic tests explore three physical hardware validation paths using a Boolean model. Generated category frames, broader mutation analysis and extended research traces remain outstanding.
