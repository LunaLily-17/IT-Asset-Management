# US-08 · Asset maintenance and repair

The [audit](audit.md) combines 27 focused tests and two Z3 tests over 46 functions. A direct table test covers Boolean and list formatting. The rollback test verifies that an audit failure leaves the last active repair open and the asset unavailable. The [transition table](transitions.md) covers all 16 status pairs.

Run with a temporary ITAM_DATA_DIR and the story environment.

```sh
python scripts/run_story_tests.py --story 9 --focused
python scripts/run_story_tests.py --story 9 --group research
python scripts/audit_testing_completeness.py --story 9
```

The isolated US-01 through US-06 and US-08 run passed 398 tests, including allocation, retirement and returns. Full repository collection remains blocked by the [employee service import](../employee_api_collection_blocker.md).

The category matrix is hand-written. Mutation checks exercise two forbidden transitions from final states. Symbolic tests replay four combinations of remaining work and closure type. Concolic tests explore three start paths for assigned, available and already held assets. Generated category frames, broader mutation testing and extended research traces remain outstanding.
