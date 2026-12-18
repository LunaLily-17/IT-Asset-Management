# Asset Manager testing completeness

Scope follows the implemented issue entry points, local calls, validators and shared helpers in scripts/story_scope.py. Unimplemented issues have no production scope. Check dynamic dispatch and new framework hooks when adding a story.

## Story by technique

|Issue|EP|BV|CP|R|C|L|S|B|M|SE|CO|
|---|---|---|---|---|---|---|---|---|---|---|---|
|#9 Maintenance|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|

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

## #9 Maintenance

46 functions. Current tests 29 passed, 0 failed, 0 not run.

**No current assertion-backed execution (0)** None.

- Combined current execution across 46 functions, statements 293/293 (100.0%), branches 116/116 (100.0%).
- No TSL input/output pair found
- SE recorded trace checks missing. Check solver scope, path completeness and replay against current sources.
- CO recorded trace checks missing. Check solver scope, path completeness and replay against current sources.
- Missing numbered evidence 1–15. Presence does not verify contents.
- No Pynguin run or replay evidence found.
- Black-box measured mean over 4 techniques, statements !29.0%, branches !21.3%.
- White-box measured mean over 5 techniques, statements !51.2%, branches !43.6%.
- Research measured mean over 2 techniques, statements !27.5%, branches !19.4%.

|Method|Run|Evidence|Pass/fail/not run|Functions measured|Statements|Branches|
|---|---|---|---|---|---|---|
|EP|20261217-203947-426544|current|5/0/0|46/46|!36.5%|!29.3%|
|BV|20261217-203947-426544|current|3/0/0|46/46|!25.9%|!19.0%|
|CP|20261217-203947-426544|current|1/0/0|46/46|!25.6%|!16.4%|
|R|20261217-203947-426544|current|1/0/0|46/46|!28.0%|!20.7%|
|C|20261217-203947-426544|current|2/0/0|46/46|!29.4%|!24.1%|
|L|20261217-203947-426544|current|2/0/0|46/46|!28.0%|!20.7%|
|S|20261217-203947-426544|current|1/0/0|46/46|!75.4%|!62.1%|
|B|20261217-204251-664707|current|11/0/0|46/46|94.9%|90.5%|
|M|20261217-203947-426544|current|1/0/0|46/46|!28.3%|!20.7%|
|SE|20261217-203956-872465|current|1/0/0|46/46|!26.6%|!19.0%|
|CO|20261217-203956-872465|current|1/0/0|46/46|!28.3%|!19.8%|

### Function gaps

|Production file|Function|Combined|EP|BV|CP|R|C|L|S|B|M|SE|CO|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|`database/db_json.py`|`_empty_db`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|M !0/1·—|M !0/1·—|~ 1/1·— [18]|M !0/1·—|M !0/1·—|M !0/1·—|
|`database/db_json.py`|`load_db`|18/18·8/8|~ !12/18·!5/8 [1]|M !0/18·!0/8|M !0/18·!0/8|M !0/18·!0/8|M !0/18·!0/8|M !0/18·!0/8|~ !12/18·!5/8 [15]|P 18/18·8/8 [18–19,25]|M !0/18·!0/8|M !0/18·!0/8|M !0/18·!0/8|
|`database/db_json.py`|`save_db`|11/11·—|~ 11/11·— [1–2,4–5]|~ 11/11·— [6–8]|~ 11/11·— [9]|~ 11/11·— [10]|– 11/11·— [11–12]|– 11/11·— [13–14]|P 11/11·— [15]|~ 11/11·— [16–21,24–25]|~ 11/11·— [27]|~ 11/11·— [28]|~ 11/11·— [29]|
|`database/db_json.py`|`transaction`|9/9·—|~ 9/9·— [1–2,4–5]|~ 9/9·— [6–8]|~ !5/9·— [9]|~ !5/9·— [10]|– 9/9·— [11–12]|– !5/9·— [13–14]|~ !5/9·— [15]|~ 9/9·— [16–17,19–21,23–25]|~ 9/9·— [27]|~ !5/9·— [28]|~ 9/9·— [29]|
|`models/asset_lifecycle_schema.py`|`MaintenanceCreateRequest.check_dates`|7/7·6/6|~ 6/7·!5/6 [1–5]|~ !5/7·!4/6 [6–8]|~ !4/7·!3/6 [9]|~ !4/7·!3/6 [10]|~ !4/7·!3/6 [11–12]|– !4/7·!3/6 [13–14]|~ !4/7·!3/6 [15]|~ !4/7·!3/6 [16–17,19–21,23–25]|~ !4/7·!3/6 [27]|~ !4/7·!3/6 [28]|~ !4/7·!3/6 [29]|
|`services/asset_lifecycle_service.py`|`_audit`|2/2·—|~ 2/2·— [1–2,4–5]|~ 2/2·— [6–8]|~ 2/2·— [9]|~ 2/2·— [10]|– 2/2·— [11–12]|– 2/2·— [13–14]|P 2/2·— [15]|– 2/2·— [16–17,19–21,23–25]|~ 2/2·— [27]|~ 2/2·— [28]|~ 2/2·— [29]|
|`services/asset_lifecycle_service.py`|`_has_open_maintenance`|1/1·—|~ 1/1·— [2]|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|~ 1/1·— [16,19]|M !0/1·—|M !0/1·—|M !0/1·—|
|`services/asset_lifecycle_service.py`|`_now`|1/1·—|~ 1/1·— [1–2,4–5]|~ 1/1·— [6–8]|~ 1/1·— [9]|~ 1/1·— [10]|– 1/1·— [11–12]|– 1/1·— [13–14]|P 1/1·— [15]|– 1/1·— [16–17,19–21,23–25]|~ 1/1·— [27]|~ 1/1·— [28]|~ 1/1·— [29]|
|`services/asset_lifecycle_service.py`|`_release_if_no_work_in_progress`|3/3·2/2|~ 3/3·!1/2 [1]|~ !2/3·!1/2 [6]|~ 3/3·!1/2 [9]|~ 3/3·2/2 [10]|~ 3/3·2/2 [11–12]|~ 3/3·2/2 [13]|P 3/3·!1/2 [15]|P 3/3·2/2 [16–17,19–20,25]|~ 3/3·2/2 [27]|~ 3/3·2/2 [28]|~ 3/3·2/2 [29]|
|`services/asset_lifecycle_service.py`|`_require_asset`|4/4·2/2|~ 4/4·2/2 [1–2,4–5]|~ !3/4·!1/2 [6–8]|~ !3/4·!1/2 [9]|~ !3/4·!1/2 [10]|~ !3/4·!1/2 [11–12]|– !3/4·!1/2 [13–14]|~ !3/4·!1/2 [15]|~ !3/4·!1/2 [16–17,19–25]|~ !3/4·!1/2 [27]|~ !3/4·!1/2 [28]|~ !3/4·!1/2 [29]|
|`services/asset_lifecycle_service.py`|`_set_status`|4/4·—|~ 4/4·— [1–2,4]|M !0/4·—|~ 4/4·— [9]|~ 4/4·— [10]|~ 4/4·— [11–12]|– 4/4·— [13]|P 4/4·— [15]|~ 4/4·— [16,19–20,23,25]|~ 4/4·— [27]|~ 4/4·— [28]|~ 4/4·— [29]|
|`services/asset_lifecycle_service.py`|`_start_maintenance`|4/4·4/4|~ !3/4·!2/4 [1,4]|M !0/4·!0/4|~ !3/4·!2/4 [9]|~ !3/4·!3/4 [10]|~ 4/4·4/4 [11–12]|– !3/4·!3/4 [13]|~ !3/4·!2/4 [15]|~ !3/4·!3/4 [16,19–20,23,25]|~ !3/4·!2/4 [27]|~ !3/4·!3/4 [28]|~ 4/4·4/4 [29]|
|`services/asset_lifecycle_service.py`|`add_maintenance`|14/14·6/6|~ 13/14·!5/6 [1–2,4–5]|~ !11/14·!3/6 [6–8]|~ 12/14·!4/6 [9]|~ !11/14·!3/6 [10]|~ 12/14·!4/6 [11–12]|~ 12/14·!4/6 [13–14]|~ !11/14·!3/6 [15]|~ 13/14·!5/6 [16–17,19–21,23–25]|~ !11/14·!3/6 [27]|~ 12/14·!3/6 [28]|~ 12/14·!3/6 [29]|
|`services/asset_lifecycle_service.py`|`get_maintenance_history`|4/4·—|~ 4/4·— [1,5]|M !0/4·—|M !0/4·—|~ 4/4·— [10]|M !0/4·—|~ 4/4·— [14]|P 4/4·— [15]|~ 4/4·— [19,21–25]|M !0/4·—|M !0/4·—|M !0/4·—|
|`services/asset_lifecycle_service.py`|`update_maintenance`|25/25·14/14|~ 23/25·!10/14 [1,5]|~ 22/25·!11/14 [6,8]|~ !17/25·!6/14 [9]|~ !21/25·!10/14 [10]|~ 23/25·12/14 [11–12]|– !20/25·!8/14 [13]|~ 22/25·!9/14 [15]|~ 23/25·!11/14 [16–17,19–20,25]|~ 22/25·!11/14 [27]|~ !20/25·!8/14 [28]|~ !20/25·!8/14 [29]|
|`services/asset_service.py`|`find_assignment_asset`|5/5·4/4|~ 5/5·4/4 [1–2,4–5]|~ !4/5·!2/4 [6–8]|~ !4/5·!2/4 [9]|~ !4/5·!2/4 [10]|~ !4/5·!2/4 [11–12]|~ !4/5·!3/4 [13–14]|~ !4/5·!2/4 [15]|~ !4/5·!3/4 [16–17,19–25]|~ !4/5·!2/4 [27]|~ !4/5·!2/4 [28]|~ !4/5·!2/4 [29]|
|`services/asset_service.py`|`list_assets`|7/7·4/4|M !0/7·!0/4|M !0/7·!0/4|M !0/7·!0/4|M !0/7·!0/4|M !0/7·!0/4|M !0/7·!0/4|~ !5/7·!2/4 [15]|P 7/7·4/4 [18,20,22–24]|M !0/7·!0/4|M !0/7·!0/4|M !0/7·!0/4|
|`services/audit_service.py`|`new_audit_entry`|5/5·—|~ 5/5·— [1–2,4–5]|~ 5/5·— [6–8]|~ 5/5·— [9]|~ 5/5·— [10]|~ 5/5·— [11–12]|~ 5/5·— [13–14]|P 5/5·— [15]|~ 5/5·— [16–17,19–21,23–25]|~ 5/5·— [27]|~ 5/5·— [28]|~ 5/5·— [29]|
|`services/audit_service.py`|`utc_now`|1/1·—|~ 1/1·— [1–2,4–5]|~ 1/1·— [6–8]|~ 1/1·— [9]|~ 1/1·— [10]|– 1/1·— [11–12]|– 1/1·— [13–14]|P 1/1·— [15]|– 1/1·— [16–17,19–21,23–25]|~ 1/1·— [27]|~ 1/1·— [28]|~ 1/1·— [29]|
|`terminal/asset_manager.py`|`AssetManagerMenu.__init__`|2/2·—|M !0/2·—|M !0/2·—|M !0/2·—|M !0/2·—|– !0/2·—|– !0/2·—|P 2/2·— [15]|– 2/2·— [18,22–24]|M !0/2·—|M !0/2·—|M !0/2·—|
|`terminal/asset_manager.py`|`AssetManagerMenu._history_columns`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|– !0/1·—|P 1/1·— [15]|– 1/1·— [24]|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.add_maintenance`|5/5·—|M !0/5·—|M !0/5·—|M !0/5·—|M !0/5·—|M !0/5·—|M !0/5·—|P 5/5·— [15]|~ !4/5·— [18,22–24]|M !0/5·—|M !0/5·—|M !0/5·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.maintenance_history`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|– !0/1·—|P 1/1·— [15]|– !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.maintenance_menu`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|– !0/1·—|P 1/1·— [15]|– 1/1·— [22–24]|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.run`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|– !0/1·—|P 1/1·— [15]|– 1/1·— [22–24]|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.update_maintenance`|12/12·4/4|M !0/12·!0/4|M !0/12·!0/4|M !0/12·!0/4|M !0/12·!0/4|M !0/12·!0/4|– !0/12·!0/4|~ !10/12·!2/4 [15]|~ !8/12·!3/4 [24]|M !0/12·!0/4|M !0/12·!0/4|M !0/12·!0/4|
|`terminal/asset_manager.py`|`all_assets`|3/3·—|M !0/3·—|M !0/3·—|M !0/3·—|M !0/3·—|– !0/3·—|M !0/3·—|P 3/3·— [15]|~ 3/3·— [18,22–24]|M !0/3·—|M !0/3·—|M !0/3·—|
|`terminal/asset_manager.py`|`pick_asset`|6/6·2/2|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|– !0/6·!0/2|~ !5/6·!1/2 [15]|P 6/6·2/2 [18,22–24]|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|
|`terminal/asset_manager.py`|`pick_asset.resolve`|6/6·6/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|~ !4/6·!3/6 [15]|P 6/6·6/6 [22–24]|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|
|`terminal/ui.py`|`_cell`|9/9·6/6|M !0/9·!0/6|M !0/9·!0/6|M !0/9·!0/6|M !0/9·!0/6|M !0/9·!0/6|M !0/9·!0/6|~ !7/9·!4/6 [15]|P 9/9·6/6 [22–24,26]|M !0/9·!0/6|M !0/9·!0/6|M !0/9·!0/6|
|`terminal/ui.py`|`_interactive`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|P 1/1·— [15]|~ 1/1·— [23–24]|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/ui.py`|`ask`|18/18·10/10|M !0/18·!0/10|M !0/18·!0/10|M !0/18·!0/10|M !0/18·!0/10|M !0/18·!0/10|M !0/18·!0/10|~ !13/18·!8/10 [15]|P 18/18·10/10 [22–24]|M !0/18·!0/10|M !0/18·!0/10|M !0/18·!0/10|
|`terminal/ui.py`|`ask_choice`|5/5·2/2|M !0/5·!0/2|M !0/5·!0/2|M !0/5·!0/2|M !0/5·!0/2|– !0/5·!0/2|M !0/5·!0/2|P 5/5·2/2 [15]|P 5/5·2/2 [22–24]|M !0/5·!0/2|M !0/5·!0/2|M !0/5·!0/2|
|`terminal/ui.py`|`ask_choice.pick`|6/6·6/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|~ !5/6·!5/6 [15]|P 6/6·6/6 [23–24]|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|
|`terminal/ui.py`|`ask_date`|2/2·—|M !0/2·—|M !0/2·—|M !0/2·—|M !0/2·—|– !0/2·—|– !0/2·—|P 2/2·— [15]|– 2/2·— [23–24]|M !0/2·—|M !0/2·—|M !0/2·—|
|`terminal/ui.py`|`ask_date.parse`|6/6·2/2|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|– !0/6·!0/2|~ !3/6·!1/2 [15]|P 6/6·2/2 [23–24]|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|
|`terminal/ui.py`|`ask_float`|2/2·—|M !0/2·—|M !0/2·—|M !0/2·—|M !0/2·—|– !0/2·—|– !0/2·—|P 2/2·— [15]|– 2/2·— [23–24]|M !0/2·—|M !0/2·—|M !0/2·—|
|`terminal/ui.py`|`ask_float.parse`|7/7·2/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|– !0/7·!0/2|~ !4/7·!1/2 [15]|P 7/7·2/2 [24]|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|
|`terminal/ui.py`|`ask_int`|2/2·—|M !0/2·—|M !0/2·—|M !0/2·—|M !0/2·—|– !0/2·—|– !0/2·—|P 2/2·— [15]|– 2/2·— [24]|M !0/2·—|M !0/2·—|M !0/2·—|
|`terminal/ui.py`|`ask_int.parse`|7/7·2/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|– !0/7·!0/2|~ !4/7·!1/2 [15]|P 7/7·2/2 [24]|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|
|`terminal/ui.py`|`describe_error`|9/9·4/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|P 9/9·4/4 [24]|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|
|`terminal/ui.py`|`out`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|– !0/1·—|P 1/1·— [15]|– 1/1·— [18,22–24,26]|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/ui.py`|`raw`|7/7·2/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|– !0/7·!0/2|~ !5/7·!1/2 [15]|P 7/7·2/2 [22–24]|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|
|`terminal/ui.py`|`run_action`|10/10·—|M !0/10·—|M !0/10·—|M !0/10·—|M !0/10·—|– !0/10·—|– !0/10·—|~ !2/10·— [15]|~ 10/10·— [22–24]|M !0/10·—|M !0/10·—|M !0/10·—|
|`terminal/ui.py`|`run_menu`|23/23·12/12|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|~ 20/23·!10/12 [15]|P 23/23·12/12 [22–24]|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|
|`terminal/ui.py`|`table`|14/14·6/6|M !0/14·!0/6|M !0/14·!0/6|M !0/14·!0/6|M !0/14·!0/6|M !0/14·!0/6|M !0/14·!0/6|~ 12/14·!5/6 [15]|P 14/14·6/6 [18,22–24,26]|M !0/14·!0/6|M !0/14·!0/6|M !0/14·!0/6|

<details><summary>Case index and execution records</summary>

|ID|Method|Test file and node|Execution|Oracle lines|
|---|---|---|---|---|
|1|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us08_maintenance.py::Records::test_audit_and_reload`|PASS|7|
|2|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us08_maintenance.py::Records::test_inactive_assets`|PASS|3|
|3|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us08_maintenance.py::Records::test_invalid_requests`|PASS|3|
|4|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us08_maintenance.py::Records::test_preventive_and_repair`|PASS|4|
|5|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us08_maintenance.py::Records::test_unknown_and_foreign_ids`|PASS|3|
|6|BV|`wkpk1/test/blackbox/boundary_value/test_us08_maintenance.py::Limits::test_completion_dates`|PASS|5|
|7|BV|`wkpk1/test/blackbox/boundary_value/test_us08_maintenance.py::Limits::test_cost`|PASS|4|
|8|BV|`wkpk1/test/blackbox/boundary_value/test_us08_maintenance.py::Limits::test_text`|PASS|5|
|9|CP|`wkpk1/test/blackbox/category_partition/test_us08_maintenance.py::Categories::test_type_by_creation_state`|PASS|2|
|10|R|`wkpk1/test/blackbox/random_testing/test_us08_maintenance.py::Sequences::test_seeded_interleavings`|PASS|3|
|11|C|`wkpk1/test/whitebox/condition_testing/test_us08_maintenance.py::Decisions::test_return_before_work`|PASS|6|
|12|C|`wkpk1/test/whitebox/condition_testing/test_us08_maintenance.py::Decisions::test_transition_table`|PASS|4|
|13|L|`wkpk1/test/whitebox/loop_testing/test_us08_maintenance.py::History::test_last_active_record_controls_release`|PASS|3|
|14|L|`wkpk1/test/whitebox/loop_testing/test_us08_maintenance.py::History::test_sorted_snapshots`|PASS|4|
|15|S|`wkpk1/test/whitebox/statement_testing/test_us08_maintenance.py::Terminal::test_repair_workflow`|PASS|6|
|16|B|`wkpk1/test/whitebox/branch_testing/test_us08_maintenance.py::Guards::test_allocation_and_retirement`|PASS|4|
|17|B|`wkpk1/test/whitebox/branch_testing/test_us08_maintenance.py::Guards::test_default_completion`|PASS|4|
|18|B|`wkpk1/test/whitebox/branch_testing/test_us08_maintenance.py::Guards::test_empty_and_invalid_database`|PASS|2|
|19|B|`wkpk1/test/whitebox/branch_testing/test_us08_maintenance.py::Guards::test_failed_final_audit_keeps_asset_unavailable`|PASS|7|
|20|B|`wkpk1/test/whitebox/branch_testing/test_us08_maintenance.py::Guards::test_filtered_availability`|PASS|2|
|21|B|`wkpk1/test/whitebox/branch_testing/test_us08_maintenance.py::Guards::test_id_collision`|PASS|2|
|22|B|`wkpk1/test/whitebox/branch_testing/test_us08_maintenance.py::Guards::test_interrupted_input`|PASS|2|
|23|B|`wkpk1/test/whitebox/branch_testing/test_us08_maintenance.py::Guards::test_menu_recovers_after_save_failure`|PASS|5|
|24|B|`wkpk1/test/whitebox/branch_testing/test_us08_maintenance.py::Guards::test_menu_recovery`|PASS|4|
|25|B|`wkpk1/test/whitebox/branch_testing/test_us08_maintenance.py::Guards::test_rollback_on_save_failure`|PASS|6|
|26|B|`wkpk1/test/whitebox/branch_testing/test_us08_maintenance.py::Guards::test_shared_table_boolean_and_list_cells`|PASS|2|
|27|M|`wkpk1/test/whitebox/mutation_testing/test_us08_maintenance.py::TransitionMutants::test_forbidden_edges`|PASS|4|
|28|SE|`wkpk1/test/whitebox/symbolic_execution/test_us08_maintenance.py::Availability::test_release_models`|PASS|2|
|29|CO|`wkpk1/test/whitebox/concolic_testing/test_us08_maintenance.py::StartPaths::test_start_and_availability`|PASS|7|

</details>
