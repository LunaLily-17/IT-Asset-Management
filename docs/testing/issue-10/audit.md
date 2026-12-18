# Asset Manager testing completeness

Scope follows the implemented issue entry points, local calls, validators and shared helpers in scripts/story_scope.py. Unimplemented issues have no production scope. Check dynamic dispatch and new framework hooks when adding a story.

## Story by technique

|Issue|EP|BV|CP|R|C|L|S|B|M|SE|CO|
|---|---|---|---|---|---|---|---|---|---|---|---|
|#10 Lifecycle status|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|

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

## #10 Lifecycle status

36 functions. Current tests 27 passed, 0 failed, 0 not run.

**No current assertion-backed execution (0)** None.

- Combined current execution across 36 functions, statements 219/219 (100.0%), branches 82/82 (100.0%).
- No TSL input/output pair found
- SE recorded trace checks missing. Check solver scope, path completeness and replay against current sources.
- CO recorded trace checks missing. Check solver scope, path completeness and replay against current sources.
- Missing numbered evidence 1–15. Presence does not verify contents.
- No Pynguin run or replay evidence found.
- Black-box measured mean over 4 techniques, statements !29.5%, branches !12.2%.
- White-box measured mean over 5 techniques, statements !44.7%, branches !33.9%.
- Research measured mean over 2 techniques, statements !0.5%, branches !0.0%.

|Method|Run|Evidence|Pass/fail/not run|Functions measured|Statements|Branches|
|---|---|---|---|---|---|---|
|EP|20261217-214025-777257|current|3/0/0|36/36|!35.2%|!20.7%|
|BV|20261217-214025-777257|current|1/0/0|36/36|!27.9%|!8.5%|
|CP|20261217-214025-777257|current|2/0/0|36/36|!26.5%|!9.8%|
|R|20261217-214025-777257|current|1/0/0|36/36|!28.3%|!9.8%|
|C|20261217-214025-777257|current|1/0/0|36/36|!0.5%|!0.0%|
|L|20261217-214025-777257|current|2/0/0|36/36|!33.8%|!17.1%|
|S|20261217-214025-777257|current|1/0/0|36/36|!67.6%|!50.0%|
|B|20261217-214236-620990|current|12/0/0|36/36|97.3%|93.9%|
|M|20261217-214025-777257|current|2/0/0|36/36|!24.7%|!8.5%|
|SE|20261217-214035-213719|current|1/0/0|36/36|!0.5%|!0.0%|
|CO|20261217-214035-213719|current|1/0/0|36/36|!0.5%|!0.0%|

### Function gaps

|Production file|Function|Combined|EP|BV|CP|R|C|L|S|B|M|SE|CO|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|`database/db_json.py`|`_empty_db`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|M !0/1·—|M !0/1·—|~ 1/1·— [18]|M !0/1·—|M !0/1·—|M !0/1·—|
|`database/db_json.py`|`load_db`|18/18·8/8|~ !12/18·!5/8 [2]|M !0/18·!0/8|M !0/18·!0/8|M !0/18·!0/8|M !0/18·!0/8|~ !12/18·!5/8 [9]|M !0/18·!0/8|P 18/18·8/8 [15,18–19,22]|M !0/18·!0/8|M !0/18·!0/8|M !0/18·!0/8|
|`database/db_json.py`|`save_db`|11/11·—|~ 11/11·— [2–3]|~ 11/11·— [4]|~ 11/11·— [5–6]|~ 11/11·— [7]|– !0/11·—|– 11/11·— [9–10]|P 11/11·— [11]|~ 11/11·— [12,14–15,18–19,22–23]|~ 11/11·— [24]|M !0/11·—|M !0/11·—|
|`database/db_json.py`|`transaction`|9/9·—|~ 9/9·— [1–3]|~ 9/9·— [4]|~ 9/9·— [5–6]|~ 9/9·— [7]|– !0/9·—|– 9/9·— [9–10]|~ !5/9·— [11]|~ 9/9·— [12,14–17,19,22–23]|~ 9/9·— [24]|M !0/9·—|M !0/9·—|
|`services/asset_lifecycle_service.py`|`_audit`|2/2·—|~ 2/2·— [2–3]|~ 2/2·— [4]|~ 2/2·— [5–6]|~ 2/2·— [7]|– !0/2·—|– 2/2·— [9–10]|P 2/2·— [11]|– 2/2·— [12,14–15,17,19,22]|~ 2/2·— [24]|M !0/2·—|M !0/2·—|
|`services/asset_lifecycle_service.py`|`_has_work_in_progress`|1/1·—|~ 1/1·— [2]|~ 1/1·— [4]|~ 1/1·— [5]|~ 1/1·— [7]|M !0/1·—|~ 1/1·— [9–10]|M !0/1·—|~ 1/1·— [12,19,22]|~ 1/1·— [24]|M !0/1·—|M !0/1·—|
|`services/asset_lifecycle_service.py`|`_new_id`|4/4·2/2|~ 4/4·!1/2 [2–3]|~ 4/4·!1/2 [4]|~ 4/4·!1/2 [5–6]|~ 4/4·!1/2 [7]|M !0/4·!0/2|~ 4/4·!1/2 [9–10]|P 4/4·!1/2 [11]|P 4/4·2/2 [12,14–15,17,19,22]|~ 4/4·!1/2 [24]|M !0/4·!0/2|M !0/4·!0/2|
|`services/asset_lifecycle_service.py`|`_now`|1/1·—|~ 1/1·— [2–3]|~ 1/1·— [4]|~ 1/1·— [5–6]|~ 1/1·— [7]|– !0/1·—|– 1/1·— [9–10]|P 1/1·— [11]|– 1/1·— [12,14–15,17,19,22]|~ 1/1·— [24]|M !0/1·—|M !0/1·—|
|`services/asset_lifecycle_service.py`|`_require_asset`|4/4·2/2|~ 4/4·2/2 [1–3]|~ !3/4·!1/2 [4]|~ !3/4·!1/2 [5–6]|~ !3/4·!1/2 [7]|M !0/4·!0/2|– !3/4·!1/2 [9–10]|~ !3/4·!1/2 [11]|~ !3/4·!1/2 [12–17,19,22–23]|~ !3/4·!1/2 [24]|M !0/4·!0/2|M !0/4·!0/2|
|`services/asset_lifecycle_service.py`|`_set_status`|4/4·—|~ 4/4·— [2–3]|~ 4/4·— [4]|~ 4/4·— [5–6]|~ 4/4·— [7]|M !0/4·—|– 4/4·— [9–10]|P 4/4·— [11]|~ 4/4·— [12,14–15,17,19,22]|~ 4/4·— [24]|M !0/4·—|M !0/4·—|
|`services/asset_lifecycle_service.py`|`change_lifecycle_status`|14/14·6/6|~ 13/14·!5/6 [1–3]|~ !11/14·!3/6 [4]|~ 12/14·!4/6 [5–6]|~ 12/14·!4/6 [7]|M !0/14·!0/6|– 12/14·!4/6 [9–10]|~ !11/14·!3/6 [11]|~ 12/14·!4/6 [12,14–17,19,22–23]|~ !8/14·!3/6 [24]|M !0/14·!0/6|M !0/14·!0/6|
|`services/asset_lifecycle_service.py`|`get_status_history`|4/4·—|~ 4/4·— [1–3]|~ 4/4·— [4]|M !0/4·—|~ 4/4·— [7]|M !0/4·—|~ 4/4·— [9–10]|P 4/4·— [11]|~ 4/4·— [12–13,15,17,19,22]|M !0/4·—|M !0/4·—|M !0/4·—|
|`services/asset_lifecycle_service.py`|`is_transition_allowed`|1/1·—|~ 1/1·— [1–3]|~ 1/1·— [4]|~ 1/1·— [5–6]|~ 1/1·— [7]|~ 1/1·— [8]|– 1/1·— [9–10]|P 1/1·— [11]|~ 1/1·— [12,14–17,19,21–23]|~ 1/1·— [24–25]|~ 1/1·— [26]|~ 1/1·— [27]|
|`services/asset_service.py`|`find_assignment_asset`|5/5·4/4|~ 5/5·4/4 [1–3]|~ !4/5·!2/4 [4]|~ !4/5·!2/4 [5–6]|~ !4/5·!2/4 [7]|M !0/5·!0/4|~ !4/5·!3/4 [9–10]|~ !4/5·!2/4 [11]|~ !4/5·!3/4 [12–17,19,22–23]|~ !4/5·!2/4 [24]|M !0/5·!0/4|M !0/5·!0/4|
|`services/asset_service.py`|`list_assets`|7/7·4/4|M !0/7·!0/4|M !0/7·!0/4|M !0/7·!0/4|M !0/7·!0/4|M !0/7·!0/4|M !0/7·!0/4|~ !5/7·!2/4 [11]|P 7/7·4/4 [13–18]|M !0/7·!0/4|M !0/7·!0/4|M !0/7·!0/4|
|`services/audit_service.py`|`new_audit_entry`|5/5·—|~ 5/5·— [2–3]|~ 5/5·— [4]|~ 5/5·— [5–6]|~ 5/5·— [7]|M !0/5·—|~ 5/5·— [9–10]|P 5/5·— [11]|~ 5/5·— [12,14–15,17,19,22]|~ 5/5·— [24]|M !0/5·—|M !0/5·—|
|`services/audit_service.py`|`utc_now`|1/1·—|~ 1/1·— [2–3]|~ 1/1·— [4]|~ 1/1·— [5–6]|~ 1/1·— [7]|– !0/1·—|– 1/1·— [9–10]|P 1/1·— [11]|– 1/1·— [12,14–15,17,19,22]|~ 1/1·— [24]|M !0/1·—|M !0/1·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.__init__`|2/2·—|M !0/2·—|M !0/2·—|M !0/2·—|M !0/2·—|– !0/2·—|– !0/2·—|P 2/2·— [11]|– 2/2·— [13,15–18]|M !0/2·—|M !0/2·—|M !0/2·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.change_status`|4/4·—|M !0/4·—|M !0/4·—|M !0/4·—|M !0/4·—|– !0/4·—|– !0/4·—|P 4/4·— [11]|– !3/4·— [13,16–17]|M !0/4·—|M !0/4·—|M !0/4·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.lifecycle_menu`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|– !0/1·—|P 1/1·— [11]|– 1/1·— [13,16–17]|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.run`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|– !0/1·—|P 1/1·— [11]|– 1/1·— [13,16–17]|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.status_history`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|– !0/1·—|P 1/1·— [11]|– 1/1·— [15,18]|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/asset_manager.py`|`all_assets`|3/3·—|M !0/3·—|M !0/3·—|M !0/3·—|M !0/3·—|– !0/3·—|M !0/3·—|P 3/3·— [11]|~ 3/3·— [13,15–18]|M !0/3·—|M !0/3·—|M !0/3·—|
|`terminal/asset_manager.py`|`pick_asset`|6/6·2/2|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|– !0/6·!0/2|~ !5/6·!1/2 [11]|P 6/6·2/2 [13,15–18]|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|
|`terminal/asset_manager.py`|`pick_asset.resolve`|6/6·6/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|~ !5/6·!4/6 [11]|~ !5/6·!5/6 [13,15–17]|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|
|`terminal/ui.py`|`_cell`|9/9·6/6|M !0/9·!0/6|M !0/9·!0/6|M !0/9·!0/6|M !0/9·!0/6|M !0/9·!0/6|M !0/9·!0/6|~ !6/9·!3/6 [11]|P 9/9·6/6 [13,15–17,21]|M !0/9·!0/6|M !0/9·!0/6|M !0/9·!0/6|
|`terminal/ui.py`|`_interactive`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|P 1/1·— [11]|~ 1/1·— [15–17,20]|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/ui.py`|`ask`|18/18·10/10|M !0/18·!0/10|M !0/18·!0/10|M !0/18·!0/10|M !0/18·!0/10|M !0/18·!0/10|M !0/18·!0/10|~ !9/18·!4/10 [11]|P 18/18·10/10 [13,15–17,20]|M !0/18·!0/10|M !0/18·!0/10|M !0/18·!0/10|
|`terminal/ui.py`|`ask_choice`|5/5·2/2|M !0/5·!0/2|M !0/5·!0/2|M !0/5·!0/2|M !0/5·!0/2|– !0/5·!0/2|M !0/5·!0/2|P 5/5·2/2 [11]|P 5/5·2/2 [13,16–17,20]|M !0/5·!0/2|M !0/5·!0/2|M !0/5·!0/2|
|`terminal/ui.py`|`ask_choice.pick`|6/6·6/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|~ !2/6·!1/6 [11]|P 6/6·6/6 [13,16–17,20]|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|
|`terminal/ui.py`|`describe_error`|9/9·4/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|P 9/9·4/4 [16]|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|
|`terminal/ui.py`|`out`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|– !0/1·—|P 1/1·— [11]|– 1/1·— [13,15–18,20–21]|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/ui.py`|`raw`|7/7·2/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|– !0/7·!0/2|~ !5/7·!1/2 [11]|P 7/7·2/2 [13,15–17,20]|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|
|`terminal/ui.py`|`run_action`|10/10·—|M !0/10·—|M !0/10·—|M !0/10·—|M !0/10·—|– !0/10·—|– !0/10·—|~ !2/10·— [11]|~ 10/10·— [13,16–17]|M !0/10·—|M !0/10·—|M !0/10·—|
|`terminal/ui.py`|`run_menu`|23/23·12/12|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|~ 20/23·!10/12 [11]|P 23/23·12/12 [13,16–17]|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|
|`terminal/ui.py`|`table`|14/14·6/6|M !0/14·!0/6|M !0/14·!0/6|M !0/14·!0/6|M !0/14·!0/6|M !0/14·!0/6|M !0/14·!0/6|P 14/14·6/6 [11]|P 14/14·6/6 [13,15–18,21]|M !0/14·!0/6|M !0/14·!0/6|M !0/14·!0/6|

<details><summary>Case index and execution records</summary>

|ID|Method|Test file and node|Execution|Oracle lines|
|---|---|---|---|---|
|1|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us09_lifecycle.py::ManualChanges::test_invalid_input`|PASS|4|
|2|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us09_lifecycle.py::ManualChanges::test_round_trip_and_audit`|PASS|9|
|3|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us09_lifecycle.py::ManualChanges::test_workflow_owned_states`|PASS|4|
|4|BV|`wkpk1/test/blackbox/boundary_value/test_us09_lifecycle.py::ReasonLengths::test_reason_boundaries`|PASS|4|
|5|CP|`wkpk1/test/blackbox/category_partition/test_us09_lifecycle.py::MaintenancePartitions::test_inactive_work_and_allocation`|PASS|5|
|6|CP|`wkpk1/test/blackbox/category_partition/test_us09_lifecycle.py::MaintenancePartitions::test_unsupported_targets`|PASS|3|
|7|R|`wkpk1/test/blackbox/random_testing/test_us09_lifecycle.py::Sequences::test_seeded_requests`|PASS|5|
|8|C|`wkpk1/test/whitebox/condition_testing/test_us09_lifecycle.py::ManualMatrix::test_all_status_pairs`|PASS|1|
|9|L|`wkpk1/test/whitebox/loop_testing/test_us09_lifecycle.py::History::test_chronology_and_isolation`|PASS|6|
|10|L|`wkpk1/test/whitebox/loop_testing/test_us09_lifecycle.py::History::test_multiple_active_records`|PASS|6|
|11|S|`wkpk1/test/whitebox/statement_testing/test_us09_lifecycle.py::Terminal::test_status_and_history`|PASS|6|
|12|B|`wkpk1/test/whitebox/branch_testing/test_us09_lifecycle.py::Rejections::test_history_id_collision`|PASS|1|
|13|B|`wkpk1/test/whitebox/branch_testing/test_us09_lifecycle.py::Rejections::test_interrupted_session`|PASS|2|
|14|B|`wkpk1/test/whitebox/branch_testing/test_us09_lifecycle.py::Rejections::test_inventory_status_by_category`|PASS|1|
|15|B|`wkpk1/test/whitebox/branch_testing/test_us09_lifecycle.py::Rejections::test_legacy_history_display`|PASS|1|
|16|B|`wkpk1/test/whitebox/branch_testing/test_us09_lifecycle.py::Rejections::test_menu_cancel_and_rejections`|PASS|5|
|17|B|`wkpk1/test/whitebox/branch_testing/test_us09_lifecycle.py::Rejections::test_menu_save_failure_and_exit`|PASS|5|
|18|B|`wkpk1/test/whitebox/branch_testing/test_us09_lifecycle.py::Rejections::test_missing_and_invalid_history_storage`|PASS|2|
|19|B|`wkpk1/test/whitebox/branch_testing/test_us09_lifecycle.py::Rejections::test_save_and_audit_rollback`|PASS|5|
|20|B|`wkpk1/test/whitebox/branch_testing/test_us09_lifecycle.py::Rejections::test_shared_prompt_defaults`|PASS|2|
|21|B|`wkpk1/test/whitebox/branch_testing/test_us09_lifecycle.py::Rejections::test_shared_table_formats_transition_summary`|PASS|2|
|22|B|`wkpk1/test/whitebox/branch_testing/test_us09_lifecycle.py::Rejections::test_transfer_return_and_manual_release`|PASS|6|
|23|B|`wkpk1/test/whitebox/branch_testing/test_us09_lifecycle.py::Rejections::test_unknown_source`|PASS|3|
|24|M|`wkpk1/test/whitebox/mutation_testing/test_us09_lifecycle.py::GuardMutations::test_active_work_guards`|PASS|5|
|25|M|`wkpk1/test/whitebox/mutation_testing/test_us09_lifecycle.py::GuardMutations::test_permitted_edges`|PASS|4|
|26|SE|`wkpk1/test/whitebox/symbolic_execution/test_us09_lifecycle.py::SymbolicPairs::test_permitted_and_rejected_pairs`|PASS|2|
|27|CO|`wkpk1/test/whitebox/concolic_testing/test_us09_lifecycle.py::ConcolicLookup::test_lookup_and_membership`|PASS|2|

</details>
