# Asset Manager testing completeness

Scope follows the implemented issue entry points, local calls, validators and shared helpers in scripts/story_scope.py. Unimplemented issues have no production scope. Check dynamic dispatch and new framework hooks when adding a story.

## Story by technique

|Issue|EP|BV|CP|R|C|L|S|B|M|SE|CO|
|---|---|---|---|---|---|---|---|---|---|---|---|
|#3 Retirement|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|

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

## #3 Retirement

41 functions. Current tests 17 passed, 0 failed, 0 not run.

**No current assertion-backed execution (0)** None.

- Combined current execution across 41 functions, statements 255/267 (95.5%), branches 98/108 (90.7%).
- disposal.tsl 0 frames, input/number checks incomplete, 0 numbered links
- SE recorded trace checks missing. Check solver scope, path completeness and replay against current sources.
- CO recorded trace checks missing. Check solver scope, path completeness and replay against current sources.
- Missing numbered evidence 1–15. Presence does not verify contents.
- No Pynguin run or replay evidence found.
- Black-box measured mean over 4 techniques, statements !8.1%, branches !7.2%.
- White-box measured mean over 5 techniques, statements !36.6%, branches !29.8%.
- Research measured mean over 2 techniques, statements !3.0%, branches !7.4%.

|Method|Run|Evidence|Pass/fail/not run|Functions measured|Statements|Branches|
|---|---|---|---|---|---|---|
|EP|20261217-194854-614444|current|5/0/0|41/41|!27.7%|!19.4%|
|BV|20261217-194854-614444|current|1/0/0|41/41|!0.7%|!0.9%|
|CP|20261217-194854-614444|current|1/0/0|41/41|!3.0%|!7.4%|
|R|20261217-194854-614444|current|1/0/0|41/41|!0.7%|!0.9%|
|C|20261217-194854-614444|current|1/0/0|41/41|!3.0%|!7.4%|
|L|20261217-194854-614444|current|1/0/0|41/41|!22.8%|!9.3%|
|S|20261217-194854-614444|current|1/0/0|41/41|!66.3%|!54.6%|
|B|20261217-194854-614444|current|3/0/0|41/41|87.6%|!71.3%|
|M|20261217-194854-614444|current|1/0/0|41/41|!3.0%|!6.5%|
|SE|20261217-194854-614444|current|1/0/0|41/41|!3.0%|!7.4%|
|CO|20261217-194854-614444|current|1/0/0|41/41|!3.0%|!7.4%|

### Function gaps

|Production file|Function|Combined|EP|BV|CP|R|C|L|S|B|M|SE|CO|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|`database/db_json.py`|`_empty_db`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|M !0/1·—|M !0/1·—|~ 1/1·— [12]|M !0/1·—|M !0/1·—|M !0/1·—|
|`database/db_json.py`|`load_db`|16/18·!6/8|M !0/18·!0/8|M !0/18·!0/8|M !0/18·!0/8|M !0/18·!0/8|M !0/18·!0/8|M !0/18·!0/8|~ !12/18·!5/8 [11]|~ 16/18·!6/8 [12,14]|M !0/18·!0/8|M !0/18·!0/8|M !0/18·!0/8|
|`database/db_json.py`|`save_db`|11/11·—|~ 11/11·— [1,3–4]|M !0/11·—|M !0/11·—|M !0/11·—|– !0/11·—|– 11/11·— [10]|P 11/11·— [11]|~ 11/11·— [12,14]|M !0/11·—|M !0/11·—|M !0/11·—|
|`database/db_json.py`|`transaction`|9/9·—|~ 9/9·— [1,3–5]|M !0/9·—|M !0/9·—|M !0/9·—|– !0/9·—|– 9/9·— [10]|~ !5/9·— [11]|~ 9/9·— [14]|M !0/9·—|M !0/9·—|M !0/9·—|
|`models/asset_lifecycle_schema.py`|`AssetDisposalRequest.check_policy`|8/8·8/8|~ !5/8·!5/8 [1–5]|~ !2/8·!1/8 [6]|~ 8/8·8/8 [7]|~ !2/8·!1/8 [8]|M !0/8·!0/8|– !2/8·!1/8 [10]|~ !5/8·!5/8 [11]|~ !2/8·!1/8 [14]|M !0/8·!0/8|M !0/8·!0/8|M !0/8·!0/8|
|`services/asset_lifecycle_service.py`|`_audit`|2/2·—|~ 2/2·— [3–4]|M !0/2·—|M !0/2·—|M !0/2·—|– !0/2·—|– 2/2·— [10]|P 2/2·— [11]|– 2/2·— [14]|M !0/2·—|M !0/2·—|M !0/2·—|
|`services/asset_lifecycle_service.py`|`_has_open_maintenance`|1/1·—|~ 1/1·— [1,3–4]|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|~ 1/1·— [10]|P 1/1·— [11]|~ 1/1·— [14]|M !0/1·—|M !0/1·—|M !0/1·—|
|`services/asset_lifecycle_service.py`|`_now`|1/1·—|~ 1/1·— [3–4]|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|– 1/1·— [10]|P 1/1·— [11]|– 1/1·— [14]|M !0/1·—|M !0/1·—|M !0/1·—|
|`services/asset_lifecycle_service.py`|`_require_asset`|4/4·2/2|~ 4/4·2/2 [1,3–5]|M !0/4·!0/2|M !0/4·!0/2|M !0/4·!0/2|M !0/4·!0/2|– !3/4·!1/2 [10]|~ !3/4·!1/2 [11]|~ !3/4·!1/2 [13–14]|M !0/4·!0/2|M !0/4·!0/2|M !0/4·!0/2|
|`services/asset_lifecycle_service.py`|`_set_status`|4/4·—|~ 4/4·— [3–4]|M !0/4·—|M !0/4·—|M !0/4·—|M !0/4·—|– 4/4·— [10]|P 4/4·— [11]|~ 4/4·— [14]|M !0/4·—|M !0/4·—|M !0/4·—|
|`services/asset_lifecycle_service.py`|`check_disposal_allowed`|8/8·8/8|~ 7/8·7/8 [1,3–4]|M !0/8·!0/8|M !0/8·!0/8|M !0/8·!0/8|~ 8/8·8/8 [9]|– !5/8·!5/8 [10]|~ !4/8·!4/8 [11]|~ !4/8·!4/8 [14]|~ 8/8·7/8 [15]|~ 8/8·8/8 [16]|~ 8/8·8/8 [17]|
|`services/asset_lifecycle_service.py`|`get_disposal_records`|4/4·—|~ 4/4·— [3,5]|M !0/4·—|M !0/4·—|M !0/4·—|M !0/4·—|M !0/4·—|P 4/4·— [11]|~ 4/4·— [13]|M !0/4·—|M !0/4·—|M !0/4·—|
|`services/asset_lifecycle_service.py`|`retire_or_dispose`|11/11·—|~ 11/11·— [1,3–5]|M !0/11·—|M !0/11·—|M !0/11·—|M !0/11·—|– 11/11·— [10]|P 11/11·— [11]|~ 11/11·— [14]|M !0/11·—|M !0/11·—|M !0/11·—|
|`services/asset_service.py`|`find_active_assignment`|4/4·!3/4|~ 4/4·!3/4 [1,3–4]|M !0/4·!0/4|M !0/4·!0/4|M !0/4·!0/4|M !0/4·!0/4|~ !2/4·!1/4 [10]|~ !2/4·!1/4 [11]|~ !2/4·!1/4 [14]|M !0/4·!0/4|M !0/4·!0/4|M !0/4·!0/4|
|`services/asset_service.py`|`find_assignment_asset`|5/5·4/4|~ 5/5·4/4 [1,3–5]|M !0/5·!0/4|M !0/5·!0/4|M !0/5·!0/4|M !0/5·!0/4|~ !4/5·!2/4 [10]|~ !4/5·!2/4 [11]|~ !4/5·!2/4 [13–14]|M !0/5·!0/4|M !0/5·!0/4|M !0/5·!0/4|
|`services/asset_service.py`|`list_assets`|!5/7·!2/4|M !0/7·!0/4|M !0/7·!0/4|M !0/7·!0/4|M !0/7·!0/4|M !0/7·!0/4|M !0/7·!0/4|~ !5/7·!2/4 [11]|~ !5/7·!2/4 [12–13]|M !0/7·!0/4|M !0/7·!0/4|M !0/7·!0/4|
|`services/audit_service.py`|`new_audit_entry`|5/5·—|~ 5/5·— [3–4]|M !0/5·—|M !0/5·—|M !0/5·—|M !0/5·—|~ 5/5·— [10]|P 5/5·— [11]|~ 5/5·— [14]|M !0/5·—|M !0/5·—|M !0/5·—|
|`services/audit_service.py`|`utc_now`|1/1·—|~ 1/1·— [3–4]|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|– 1/1·— [10]|P 1/1·— [11]|– 1/1·— [14]|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.__init__`|2/2·—|M !0/2·—|M !0/2·—|M !0/2·—|M !0/2·—|– !0/2·—|– !0/2·—|P 2/2·— [11]|– 2/2·— [12–13]|M !0/2·—|M !0/2·—|M !0/2·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.disposal_records`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|– !0/1·—|P 1/1·— [11]|– 1/1·— [12–13]|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.retire`|14/14·4/4|M !0/14·!0/4|M !0/14·!0/4|M !0/14·!0/4|M !0/14·!0/4|M !0/14·!0/4|– !0/14·!0/4|P 14/14·4/4 [11]|~ !11/14·!3/4 [13]|M !0/14·!0/4|M !0/14·!0/4|M !0/14·!0/4|
|`terminal/asset_manager.py`|`AssetManagerMenu.run`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|– !0/1·—|M !0/1·—|– 1/1·— [12–13]|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/asset_manager.py`|`all_assets`|3/3·—|M !0/3·—|M !0/3·—|M !0/3·—|M !0/3·—|– !0/3·—|M !0/3·—|P 3/3·— [11]|~ 3/3·— [12–13]|M !0/3·—|M !0/3·—|M !0/3·—|
|`terminal/asset_manager.py`|`pick_asset`|6/6·2/2|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|– !0/6·!0/2|~ !5/6·!1/2 [11]|P 6/6·2/2 [12–13]|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|
|`terminal/asset_manager.py`|`pick_asset.resolve`|6/6·6/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|~ !4/6·!3/6 [11]|~ !5/6·!5/6 [13]|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|
|`terminal/ui.py`|`_cell`|!7/9·!4/6|M !0/9·!0/6|M !0/9·!0/6|M !0/9·!0/6|M !0/9·!0/6|M !0/9·!0/6|M !0/9·!0/6|~ !7/9·!4/6 [11]|~ !6/9·!3/6 [13]|M !0/9·!0/6|M !0/9·!0/6|M !0/9·!0/6|
|`terminal/ui.py`|`_interactive`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|P 1/1·— [11]|~ 1/1·— [12–13]|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/ui.py`|`ask`|18/18·10/10|M !0/18·!0/10|M !0/18·!0/10|M !0/18·!0/10|M !0/18·!0/10|M !0/18·!0/10|M !0/18·!0/10|~ !13/18·!8/10 [11]|P 18/18·10/10 [13]|M !0/18·!0/10|M !0/18·!0/10|M !0/18·!0/10|
|`terminal/ui.py`|`ask_choice`|5/5·2/2|M !0/5·!0/2|M !0/5·!0/2|M !0/5·!0/2|M !0/5·!0/2|– !0/5·!0/2|M !0/5·!0/2|P 5/5·2/2 [11]|P 5/5·2/2 [13]|M !0/5·!0/2|M !0/5·!0/2|M !0/5·!0/2|
|`terminal/ui.py`|`ask_choice.pick`|6/6·6/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|~ !4/6·!4/6 [11]|~ !5/6·!5/6 [13]|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|
|`terminal/ui.py`|`ask_date`|2/2·—|M !0/2·—|M !0/2·—|M !0/2·—|M !0/2·—|– !0/2·—|– !0/2·—|P 2/2·— [11]|– 2/2·— [13]|M !0/2·—|M !0/2·—|M !0/2·—|
|`terminal/ui.py`|`ask_date.parse`|6/6·2/2|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|– !0/6·!0/2|~ !4/6·2/2 [11]|P 6/6·2/2 [13]|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|
|`terminal/ui.py`|`ask_list`|2/2·—|M !0/2·—|M !0/2·—|M !0/2·—|M !0/2·—|M !0/2·—|M !0/2·—|P 2/2·— [11]|~ 2/2·— [13]|M !0/2·—|M !0/2·—|M !0/2·—|
|`terminal/ui.py`|`ask_yes_no`|12/12·4/4|M !0/12·!0/4|M !0/12·!0/4|M !0/12·!0/4|M !0/12·!0/4|M !0/12·!0/4|M !0/12·!0/4|~ !8/12·!2/4 [11]|P 12/12·4/4 [13]|M !0/12·!0/4|M !0/12·!0/4|M !0/12·!0/4|
|`terminal/ui.py`|`ask_yes_no.parse`|5/5·4/4|M !0/5·!0/4|M !0/5·!0/4|M !0/5·!0/4|M !0/5·!0/4|M !0/5·!0/4|– !0/5·!0/4|~ !4/5·!3/4 [11]|~ !4/5·!3/4 [13]|M !0/5·!0/4|M !0/5·!0/4|M !0/5·!0/4|
|`terminal/ui.py`|`describe_error`|9/9·4/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|P 9/9·4/4 [12–13]|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|
|`terminal/ui.py`|`out`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|– !0/1·—|P 1/1·— [11]|– 1/1·— [12–13]|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/ui.py`|`raw`|!5/7·!1/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|– !0/7·!0/2|~ !5/7·!1/2 [11]|~ !5/7·!1/2 [12–13]|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|
|`terminal/ui.py`|`run_action`|!7/10·—|M !0/10·—|M !0/10·—|M !0/10·—|M !0/10·—|– !0/10·—|– !0/10·—|M !0/10·—|~ !7/10·— [12–13]|M !0/10·—|M !0/10·—|M !0/10·—|
|`terminal/ui.py`|`run_menu`|22/23·!10/12|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|~ 22/23·!10/12 [12–13]|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|
|`terminal/ui.py`|`table`|14/14·6/6|M !0/14·!0/6|M !0/14·!0/6|M !0/14·!0/6|M !0/14·!0/6|M !0/14·!0/6|M !0/14·!0/6|~ 12/14·!5/6 [11]|P 14/14·6/6 [12–13]|M !0/14·!0/6|M !0/14·!0/6|M !0/14·!0/6|

<details><summary>Case index and execution records</summary>

|ID|Method|Test file and node|Execution|Oracle lines|
|---|---|---|---|---|
|1|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us02_retirement.py::Partitions::test_assignment`|PASS|1|
|2|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us02_retirement.py::Partitions::test_invalid_inputs`|PASS|2|
|3|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us02_retirement.py::Partitions::test_software`|PASS|2|
|4|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us02_retirement.py::Partitions::test_unavailable`|PASS|2|
|5|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us02_retirement.py::Partitions::test_unknown`|PASS|2|
|6|BV|`wkpk1/test/blackbox/boundary_value/test_us02_retirement.py::Limits::test_lengths`|PASS|2|
|7|CP|`wkpk1/test/blackbox/category_partition/test_us02_retirement.py::Policy::test_disposal_fields`|PASS|3|
|8|R|`wkpk1/test/blackbox/random_testing/test_us02_retirement.py::Reasons::test_random_lengths`|PASS|2|
|9|C|`wkpk1/test/whitebox/condition_testing/test_us02_retirement.py::Conditions::test_combinations`|PASS|2|
|10|L|`wkpk1/test/whitebox/loop_testing/test_us02_retirement.py::Maintenance::test_open_records`|PASS|2|
|11|S|`wkpk1/test/whitebox/statement_testing/test_us02_retirement.py::History::test_terminal_history`|PASS|9|
|12|B|`wkpk1/test/whitebox/branch_testing/test_us02_retirement.py::Rollback::test_history_without_inventory`|PASS|2|
|13|B|`wkpk1/test/whitebox/branch_testing/test_us02_retirement.py::Rollback::test_menu_retries_and_cancellation`|PASS|4|
|14|B|`wkpk1/test/whitebox/branch_testing/test_us02_retirement.py::Rollback::test_save_failure`|PASS|3|
|15|M|`wkpk1/test/whitebox/mutation_testing/test_us02_retirement.py::Mutations::test_guard_deletions`|PASS|2|
|16|SE|`wkpk1/test/whitebox/symbolic_execution/test_us02_retirement.py::Symbolic::test_first_matching_guard`|PASS|2|
|17|CO|`wkpk1/test/whitebox/concolic_testing/test_us02_retirement.py::Concolic::test_flip_executed_guards`|PASS|2|

</details>
