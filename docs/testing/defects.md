# Corrected Asset Manager defects

All 13 cases below failed before correction and now pass. The descriptions record the original behaviour. The [case register](test_cases.csv) provides the complete pytest nodes. Compare integrated.xml with corrected.xml in [regression.zip](regression.zip).

## US-02 · Retirement ID collision

Forcing a duplicate ID overwrites the previous retirement. Both records should remain available.

- US02-B-006 · `test_retirement_identifier_preserves_prior_record`

## US-06 · Actor validation

Missing, empty and whitespace identities permit updates. Rejection should leave inventory, disk and audit unchanged.

- US06-EP-006 · `test_empty_actor`
- US06-EP-007 · `test_missing_actor`
- US06-EP-008 · `test_whitespace_actor`

## US-07 · Per-user entitlement counting

Two installations for one employee consume two seats. Missing attribution can produce a definite verdict. Count distinct users and report inconclusive when attribution is missing.

- US07-EP-006 · `test_two_installs_one_employee`
- US07-EP-008 · `test_unattributed_installation`
- US07-CP-023 · `test_licence_frame_022`
- US07-CP-029 · `test_licence_frame_028`
- US07-CP-041 · `test_licence_frame_040`

## US-08 · Independent maintenance hold

Completion or cancellation of the last repair can release a separate manual hold and replace its reason. The independent hold should remain until explicitly released.

- US08-EP-006 · `test_manual_hold_with_two_repairs`
- US08-CP-014 · `test_maintenance_frame_013`
- US08-CP-017 · `test_maintenance_frame_016`
- US08-CP-018 · `test_maintenance_frame_017`
