# Asset Manager testing completeness

Scope follows the implemented issue entry points, local calls, validators and shared helpers in scripts/story_scope.py. Unimplemented issues have no production scope. Check dynamic dispatch and new framework hooks when adding a story.

## Story by technique

|Issue|EP|BV|CP|R|C|L|S|B|M|SE|CO|
|---|---|---|---|---|---|---|---|---|---|---|---|
|#7 Asset updates|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|

## Discovery and collection

- E   ImportError: cannot import name 'get_employee_return_information' from 'services.asset_service'
- ERROR tests/test_assets.py
- [Employee API blocker and reproduction](../employee_api_collection_blocker.md)
- Collection exited 1. Resolve collection errors before full regression.
- Outside story selectors, no current case mapping for `wkpk1/test/blackbox/boundary_value/test_asset_boundaries.py` (23), `wkpk1/test/blackbox/category_partition/test_asset_registration.py` (27), `wkpk1/test/blackbox/decision_table/test_asset_decisions.py` (7), `wkpk1/test/blackbox/search_filter/test_asset_search.py` (32), `wkpk1/test/whitebox/branch_coverage/test_asset_branches.py` (11), `wkpk1/test/whitebox/search_coverage/test_search_service.py` (6), `wkpk1/test/whitebox/statement_coverage/test_asset_endpoints.py` (9).

The runner selects story-named tests. Other collected suites remain supplemental without per-case evidence. Collecting a test does not execute it.

## How to read the function gaps

Each cell gives technique status, covered/possible statements · covered/possible pure branches, then case IDs in brackets. Numbers refer to the issue’s case index. A dash in a ratio means no opportunities. Blank metrics mean unmeasured. A case link shows execution, not proof that an assertion checks that specific function. Historical links use declared targets only. Research trace comparisons are literal, so different representations require review and do not establish failure.

P = PASS • F = FAIL • N = NOT RUN • M = MISSING • ~ = PARTIAL • – = NOT APPLICABLE WITH JUSTIFICATION

– applies to C without a local predicate, L without a loop or comprehension, and B without a decision, loop, handler or measured branch. M needs a linked test and record. N needs execution. F needs investigation and rerun. ~ requires the checks below. Only full measured S or B with successful linked cases and executed oracle lines can pass automatically. Oracle checks are heuristic and include shared test helpers. Review semantics manually.

The standard targets 100% reachable statements and branches. ! marks results below 85%. Means weight available techniques equally. Missing, historical and supplemental measurements are excluded. Incomplete means cannot establish compliance. DT is supplemental. Specific cases in other folders can supply partial design evidence without a separate coverage measurement.

|Code|Technique|Evidence needed for unresolved cells|
|---|---|---|
|EP|equivalence_partitioning|Link valid, invalid and relevant input classes to expected effects.|
|BV|boundary_value|Identify limits and assert adjacent values, or document why no boundary exists.|
|CP|category_partition|Reconcile TSLGenerator input, constrained frames, case IDs and expected outcomes.|
|R|random_testing|Link Pynguin RANDOM configuration, generated assertions and clean replay to this revision and function.|
|C|condition_testing|Map each atomic predicate to observed true and false outcomes.|
|L|loop_testing|Show feasible zero, one and multiple trips with observed iteration counts.|
|S|statement_testing|Exercise uncovered statements with oracles or justify unreachable lines.|
|B|branch_testing|Exercise both destinations of each reachable branch and justify exclusions.|
|M|mutation_testing|Link Pynguin mutants to the function and detecting assertions. Review survivors and equivalents.|
|SE|symbolic_execution|Link solved guards to concrete replays and expected results.|
|CO|concolic_testing|Link observed prefixes, flips, solver results and concrete reruns.|
|DT|decision_table|Supplementary decision-table cases. Map partitions and boundaries individually.|

Evidence lives under .story-results/issue-N/RUN/technique/ and docs/testing/issue-N/. Focused runs store observations.json and coverage.json. Older records without matching content hashes remain historical. Use `python scripts/run_story_tests.py --story N --focused` to refresh ordinary tests, then `python scripts/audit_testing_completeness.py`.

## #7 Asset updates

34 functions. Current tests 26 passed, 0 failed, 0 not run.

**No current assertion-backed execution (0)** None.

- Combined current execution across 34 functions, statements 244/249 (98.0%), branches 102/108 (94.4%).
- No TSL input/output pair found
- SE recorded trace checks missing. Check solver scope, path completeness and replay against current sources.
- CO recorded trace checks missing. Check solver scope, path completeness and replay against current sources.
- Missing numbered evidence 1–15. Presence does not verify contents.
- No Pynguin run or replay evidence found.
- Black-box measured mean over 4 techniques, statements !25.5%, branches !21.3%.
- White-box measured mean over 5 techniques, statements !47.4%, branches !42.4%.
- Research measured mean over 2 techniques, statements !23.1%, branches !16.2%.

|Method|Run|Evidence|Pass/fail/not run|Functions measured|Statements|Branches|
|---|---|---|---|---|---|---|
|EP|20261217-202619-479005|current|5/0/0|34/34|!31.7%|!27.8%|
|BV|20261217-202619-479005|current|2/0/0|34/34|!22.1%|!17.6%|
|CP|20261217-202619-479005|current|1/0/0|34/34|!24.1%|!19.4%|
|R|20261217-202619-479005|current|1/0/0|34/34|!24.1%|!20.4%|
|C|20261217-202619-479005|current|1/0/0|34/34|!24.5%|!19.4%|
|L|20261217-202619-479005|current|1/0/0|34/34|!23.3%|!18.5%|
|S|20261217-202619-479005|current|1/0/0|34/34|!75.9%|!65.7%|
|B|20261217-202949-989598|current|11/0/0|34/34|95.6%|90.7%|
|M|20261217-202619-479005|current|1/0/0|34/34|!17.7%|!17.6%|
|SE|20261217-202557-786988|current|1/0/0|34/34|!22.1%|!15.7%|
|CO|20261217-202557-786988|current|1/0/0|34/34|!24.1%|!16.7%|

### Function gaps

|Production file|Function|Combined|EP|BV|CP|R|C|L|S|B|M|SE|CO|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|`database/db_json.py`|`_empty_db`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|M !0/1·—|M !0/1·—|~ 1/1·— [16]|M !0/1·—|M !0/1·—|M !0/1·—|
|`database/db_json.py`|`load_db`|18/18·8/8|~ !12/18·!5/8 [1,3]|M !0/18·!0/8|M !0/18·!0/8|M !0/18·!0/8|M !0/18·!0/8|M !0/18·!0/8|~ !12/18·!5/8 [12]|P 18/18·8/8 [13–14,16,22]|M !0/18·!0/8|M !0/18·!0/8|M !0/18·!0/8|
|`database/db_json.py`|`save_db`|11/11·—|~ 11/11·— [1,3,5]|~ 11/11·— [6–7]|~ 11/11·— [8]|~ 11/11·— [9]|– 11/11·— [10]|– 11/11·— [11]|P 11/11·— [12]|~ 11/11·— [13–16,21,23]|M !0/11·—|~ 11/11·— [25]|~ 11/11·— [26]|
|`database/db_json.py`|`transaction`|9/9·—|~ 9/9·— [1–3,5]|~ !5/9·— [6–7]|~ 9/9·— [8]|~ !5/9·— [9]|– 9/9·— [10]|– !5/9·— [11]|~ !5/9·— [12]|~ 9/9·— [13–15,19,21,23]|~ !5/9·— [24]|~ !5/9·— [25]|~ 9/9·— [26]|
|`models/asset_lifecycle_schema.py`|`AssetUpdateRequest.check_fields`|6/6·6/6|~ 6/6·6/6 [1–3,5]|~ !4/6·!4/6 [6–7]|~ !4/6·!4/6 [8]|~ !4/6·!4/6 [9]|~ !4/6·!4/6 [10]|~ !4/6·!4/6 [11]|~ !4/6·!4/6 [12]|P 6/6·6/6 [13–15,17,19,21,23]|~ !4/6·!4/6 [24]|~ !4/6·!4/6 [25]|~ !4/6·!4/6 [26]|
|`services/asset_lifecycle_service.py`|`_audit`|2/2·—|~ 2/2·— [1,3,5]|~ 2/2·— [6–7]|~ 2/2·— [8]|~ 2/2·— [9]|– 2/2·— [10]|– 2/2·— [11]|P 2/2·— [12]|– 2/2·— [13–15,21,23]|~ 2/2·— [24]|~ 2/2·— [25]|~ 2/2·— [26]|
|`services/asset_lifecycle_service.py`|`_now`|1/1·—|~ 1/1·— [1,3,5]|~ 1/1·— [6–7]|~ 1/1·— [8]|~ 1/1·— [9]|– 1/1·— [10]|– 1/1·— [11]|P 1/1·— [12]|– 1/1·— [13–15,21,23]|~ 1/1·— [24]|~ 1/1·— [25]|~ 1/1·— [26]|
|`services/asset_lifecycle_service.py`|`_require_asset`|4/4·2/2|~ !3/4·!1/2 [1–3,5]|~ !3/4·!1/2 [6–7]|~ !3/4·!1/2 [8]|~ !3/4·!1/2 [9]|~ !3/4·!1/2 [10]|– !3/4·!1/2 [11]|~ !3/4·!1/2 [12]|P 4/4·2/2 [13–15,19,21,23]|~ !3/4·!1/2 [24]|~ !3/4·!1/2 [25]|~ !3/4·!1/2 [26]|
|`services/asset_lifecycle_service.py`|`update_asset`|22/22·16/16|~ 20/22·!12/16 [1–5]|~ 19/22·!11/16 [6–7]|~ 20/22·!13/16 [8]|~ 19/22·!11/16 [9]|~ 21/22·!13/16 [10]|~ 19/22·!12/16 [11]|~ 19/22·!11/16 [12]|~ 22/22·14/16 [13–15,17,19–21,23]|~ 19/22·!12/16 [24]|~ 19/22·!10/16 [25]|~ 20/22·!11/16 [26]|
|`services/asset_service.py`|`find_assignment_asset`|5/5·4/4|~ !4/5·!3/4 [1–3,5]|~ !4/5·!3/4 [6–7]|~ !4/5·!3/4 [8]|~ !4/5·!3/4 [9]|~ !4/5·!3/4 [10]|~ !4/5·!2/4 [11]|~ !4/5·!3/4 [12]|P 5/5·4/4 [13–15,19,21,23]|~ !4/5·!2/4 [24]|~ !4/5·!2/4 [25]|~ !4/5·!2/4 [26]|
|`services/asset_service.py`|`get_asset`|6/6·4/4|~ !5/6·!3/4 [1,3,5]|M !0/6·!0/4|M !0/6·!0/4|~ !5/6·!3/4 [9]|M !0/6·!0/4|– !3/6·!1/4 [11]|~ !5/6·!3/4 [12]|P 6/6·4/4 [14–15,17–20]|M !0/6·!0/4|M !0/6·!0/4|M !0/6·!0/4|
|`services/asset_service.py`|`list_assets`|7/7·4/4|M !0/7·!0/4|M !0/7·!0/4|M !0/7·!0/4|M !0/7·!0/4|M !0/7·!0/4|M !0/7·!0/4|~ !5/7·!2/4 [12]|P 7/7·4/4 [14–18,20,23]|M !0/7·!0/4|M !0/7·!0/4|M !0/7·!0/4|
|`services/audit_service.py`|`new_audit_entry`|5/5·—|~ 5/5·— [1,3,5]|~ 5/5·— [6–7]|~ 5/5·— [8]|~ 5/5·— [9]|~ 5/5·— [10]|~ 5/5·— [11]|P 5/5·— [12]|~ 5/5·— [13–15,21,23]|~ 5/5·— [24]|~ 5/5·— [25]|~ 5/5·— [26]|
|`services/audit_service.py`|`utc_now`|1/1·—|~ 1/1·— [1,3,5]|~ 1/1·— [6–7]|~ 1/1·— [8]|~ 1/1·— [9]|– 1/1·— [10]|– 1/1·— [11]|P 1/1·— [12]|– 1/1·— [13–15,21,23]|~ 1/1·— [24]|~ 1/1·— [25]|~ 1/1·— [26]|
|`terminal/asset_manager.py`|`AssetManagerMenu.__init__`|2/2·—|M !0/2·—|M !0/2·—|M !0/2·—|M !0/2·—|– !0/2·—|– !0/2·—|P 2/2·— [12]|– 2/2·— [14–18,20]|M !0/2·—|M !0/2·—|M !0/2·—|
|`terminal/asset_manager.py`|`AssetManagerMenu._ask_new_text`|4/4·4/4|M !0/4·!0/4|M !0/4·!0/4|M !0/4·!0/4|M !0/4·!0/4|M !0/4·!0/4|M !0/4·!0/4|P 4/4·4/4 [12]|P 4/4·4/4 [14–15,17–18,20]|M !0/4·!0/4|M !0/4·!0/4|M !0/4·!0/4|
|`terminal/asset_manager.py`|`AssetManagerMenu.run`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|– !0/1·—|P 1/1·— [12]|– 1/1·— [14–15,18,20]|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.update_asset`|20/20·8/8|M !0/20·!0/8|M !0/20·!0/8|M !0/20·!0/8|M !0/20·!0/8|M !0/20·!0/8|– !0/20·!0/8|P 20/20·7/8 [12]|~ 18/20·7/8 [14–18,20]|M !0/20·!0/8|M !0/20·!0/8|M !0/20·!0/8|
|`terminal/asset_manager.py`|`all_assets`|3/3·—|M !0/3·—|M !0/3·—|M !0/3·—|M !0/3·—|– !0/3·—|M !0/3·—|P 3/3·— [12]|~ 3/3·— [14–18,20]|M !0/3·—|M !0/3·—|M !0/3·—|
|`terminal/asset_manager.py`|`pick_asset`|6/6·2/2|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|– !0/6·!0/2|~ !5/6·!1/2 [12]|P 6/6·2/2 [14–18,20]|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|
|`terminal/asset_manager.py`|`pick_asset.resolve`|6/6·6/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|~ !4/6·!4/6 [12]|P 6/6·6/6 [14–15,17–18,20]|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|
|`terminal/ui.py`|`_cell`|!6/9·!3/6|M !0/9·!0/6|M !0/9·!0/6|M !0/9·!0/6|M !0/9·!0/6|M !0/9·!0/6|M !0/9·!0/6|~ !6/9·!3/6 [12]|~ !6/9·!3/6 [14–15,17–18,20]|M !0/9·!0/6|M !0/9·!0/6|M !0/9·!0/6|
|`terminal/ui.py`|`_interactive`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|P 1/1·— [12]|~ 1/1·— [14–15,17,20]|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/ui.py`|`ask`|17/18·9/10|M !0/18·!0/10|M !0/18·!0/10|M !0/18·!0/10|M !0/18·!0/10|M !0/18·!0/10|M !0/18·!0/10|~ !14/18·!7/10 [12]|~ 17/18·9/10 [14–15,17–18,20]|M !0/18·!0/10|M !0/18·!0/10|M !0/18·!0/10|
|`terminal/ui.py`|`ask_date`|2/2·—|M !0/2·—|M !0/2·—|M !0/2·—|M !0/2·—|– !0/2·—|– !0/2·—|P 2/2·— [12]|– 2/2·— [14–15,17,20]|M !0/2·—|M !0/2·—|M !0/2·—|
|`terminal/ui.py`|`ask_date.parse`|6/6·2/2|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|– !0/6·!0/2|~ !5/6·!1/2 [12]|~ !2/6·!1/2 [20]|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|
|`terminal/ui.py`|`ask_float`|2/2·—|M !0/2·—|M !0/2·—|M !0/2·—|M !0/2·—|– !0/2·—|– !0/2·—|P 2/2·— [12]|– 2/2·— [14–15,17,20]|M !0/2·—|M !0/2·—|M !0/2·—|
|`terminal/ui.py`|`ask_float.parse`|7/7·2/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|– !0/7·!0/2|~ !4/7·!1/2 [12]|P 7/7·2/2 [20]|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|
|`terminal/ui.py`|`describe_error`|9/9·4/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|P 9/9·4/4 [15,20]|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|
|`terminal/ui.py`|`out`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|– !0/1·—|P 1/1·— [12]|– 1/1·— [14–18,20]|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/ui.py`|`raw`|7/7·2/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|– !0/7·!0/2|~ !5/7·!1/2 [12]|P 7/7·2/2 [14–15,17–18,20]|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|
|`terminal/ui.py`|`run_action`|10/10·—|M !0/10·—|M !0/10·—|M !0/10·—|M !0/10·—|– !0/10·—|– !0/10·—|~ !2/10·— [12]|~ 10/10·— [14–15,18,20]|M !0/10·—|M !0/10·—|M !0/10·—|
|`terminal/ui.py`|`run_menu`|22/23·!10/12|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|~ !19/23·!8/12 [12]|~ 22/23·!10/12 [14–15,18,20]|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|
|`terminal/ui.py`|`table`|14/14·6/6|M !0/14·!0/6|M !0/14·!0/6|M !0/14·!0/6|M !0/14·!0/6|M !0/14·!0/6|M !0/14·!0/6|~ 12/14·!5/6 [12]|P 14/14·6/6 [14–18,20]|M !0/14·!0/6|M !0/14·!0/6|M !0/14·!0/6|

<details><summary>Case index and execution records</summary>

|ID|Method|Test file and node|Execution|Oracle lines|
|---|---|---|---|---|
|1|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us06_asset_update.py::EditClasses::test_hardware_history_and_reload`|PASS|5|
|2|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us06_asset_update.py::EditClasses::test_invalid_values`|PASS|3|
|3|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us06_asset_update.py::EditClasses::test_preserve_custody`|PASS|2|
|4|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us06_asset_update.py::EditClasses::test_protected_fields`|PASS|3|
|5|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us06_asset_update.py::EditClasses::test_software_single_field`|PASS|1|
|6|BV|`wkpk1/test/blackbox/boundary_value/test_us06_asset_update.py::Boundaries::test_cost`|PASS|4|
|7|BV|`wkpk1/test/blackbox/boundary_value/test_us06_asset_update.py::Boundaries::test_text_lengths`|PASS|4|
|8|CP|`wkpk1/test/blackbox/category_partition/test_us06_asset_update.py::CategoryFields::test_field_compatibility`|PASS|4|
|9|R|`wkpk1/test/blackbox/random_testing/test_us06_asset_update.py::RandomEdits::test_partial_updates`|PASS|1|
|10|C|`wkpk1/test/whitebox/condition_testing/test_us06_asset_update.py::Requirements::test_hardware_requirements`|PASS|5|
|11|L|`wkpk1/test/whitebox/loop_testing/test_us06_asset_update.py::ChangeSet::test_zero_one_many_changes`|PASS|4|
|12|S|`wkpk1/test/whitebox/statement_testing/test_us06_asset_update.py::Terminal::test_menu_edits`|PASS|6|
|13|B|`wkpk1/test/whitebox/branch_testing/test_us06_asset_update.py::Failures::test_atomic_save_failure`|PASS|4|
|14|B|`wkpk1/test/whitebox/branch_testing/test_us06_asset_update.py::Failures::test_audit_failure_preserves_previous_edit`|PASS|6|
|15|B|`wkpk1/test/whitebox/branch_testing/test_us06_asset_update.py::Failures::test_disposed_menu_error`|PASS|3|
|16|B|`wkpk1/test/whitebox/branch_testing/test_us06_asset_update.py::Failures::test_empty_inventory`|PASS|1|
|17|B|`wkpk1/test/whitebox/branch_testing/test_us06_asset_update.py::Failures::test_empty_terminal_edit`|PASS|2|
|18|B|`wkpk1/test/whitebox/branch_testing/test_us06_asset_update.py::Failures::test_interrupted_interactive_edit`|PASS|4|
|19|B|`wkpk1/test/whitebox/branch_testing/test_us06_asset_update.py::Failures::test_invalid_id_and_mixed_edits`|PASS|4|
|20|B|`wkpk1/test/whitebox/branch_testing/test_us06_asset_update.py::Failures::test_menu_validation_and_cancel`|PASS|4|
|21|B|`wkpk1/test/whitebox/branch_testing/test_us06_asset_update.py::Failures::test_missing_and_disposed`|PASS|3|
|22|B|`wkpk1/test/whitebox/branch_testing/test_us06_asset_update.py::Failures::test_reload_invalid_inventory`|PASS|2|
|23|B|`wkpk1/test/whitebox/branch_testing/test_us06_asset_update.py::Failures::test_updated_inventory_by_category`|PASS|2|
|24|M|`wkpk1/test/whitebox/mutation_testing/test_us06_asset_update.py::Mutations::test_change_detection`|PASS|4|
|25|SE|`wkpk1/test/whitebox/symbolic_execution/test_us06_asset_update.py::SymbolicLimits::test_length_and_cost_regions`|PASS|5|
|26|CO|`wkpk1/test/whitebox/concolic_testing/test_us06_asset_update.py::ConcolicEdits::test_physical_fields`|PASS|3|

</details>
