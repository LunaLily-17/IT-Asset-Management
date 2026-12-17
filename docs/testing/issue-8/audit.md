# Asset Manager testing completeness

Scope follows the implemented issue entry points, local calls, validators and shared helpers in scripts/story_scope.py. Unimplemented issues have no production scope. Check dynamic dispatch and new framework hooks when adding a story.

## Story by technique

|Issue|EP|BV|CP|R|C|L|S|B|M|SE|CO|
|---|---|---|---|---|---|---|---|---|---|---|---|
|#8 Licence compliance|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|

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

## #8 Licence compliance

46 functions. Current tests 30 passed, 0 failed, 0 not run.

**No current assertion-backed execution (0)** None.

- Combined current execution across 46 functions, statements 263/263 (100.0%), branches 96/96 (100.0%).
- No TSL input/output pair found
- SE recorded trace checks missing. Check solver scope, path completeness and replay against current sources.
- CO recorded trace checks missing. Check solver scope, path completeness and replay against current sources.
- Missing numbered evidence 1–15. Presence does not verify contents.
- No Pynguin run or replay evidence found.
- Black-box measured mean over 4 techniques, statements !21.6%, branches !10.9%.
- White-box measured mean over 5 techniques, statements !43.5%, branches !34.8%.
- Research measured mean over 2 techniques, statements !4.0%, branches !9.9%.

|Method|Run|Evidence|Pass/fail/not run|Functions measured|Statements|Branches|
|---|---|---|---|---|---|---|
|EP|20261217-210333-156286|current|4/0/0|46/46|!33.5%|!17.7%|
|BV|20261217-210333-156286|current|4/0/0|46/46|!25.5%|!11.5%|
|CP|20261217-210333-156286|current|1/0/0|46/46|!24.7%|!8.3%|
|R|20261217-210333-156286|current|1/0/0|46/46|!2.7%|!6.2%|
|C|20261217-210333-156286|current|1/0/0|46/46|!4.9%|!12.5%|
|L|20261217-210333-156286|current|1/0/0|46/46|!25.1%|!9.4%|
|S|20261217-210333-156286|current|1/0/0|46/46|!65.4%|!46.9%|
|B|20261217-210947-153629|current|13/0/0|46/46|97.3%|93.8%|
|M|20261217-210333-156286|current|2/0/0|46/46|!24.7%|!11.5%|
|SE|20261217-210342-551547|current|1/0/0|46/46|!4.9%|!12.5%|
|CO|20261217-210342-551547|current|1/0/0|46/46|!3.0%|!7.3%|

### Function gaps

|Production file|Function|Combined|EP|BV|CP|R|C|L|S|B|M|SE|CO|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|`database/db_json.py`|`_empty_db`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|M !0/1·—|M !0/1·—|~ 1/1·— [16]|M !0/1·—|M !0/1·—|M !0/1·—|
|`database/db_json.py`|`load_db`|18/18·8/8|~ !12/18·!5/8 [1,3]|M !0/18·!0/8|M !0/18·!0/8|M !0/18·!0/8|M !0/18·!0/8|M !0/18·!0/8|M !0/18·!0/8|P 18/18·8/8 [16,21,24,26]|M !0/18·!0/8|M !0/18·!0/8|M !0/18·!0/8|
|`database/db_json.py`|`save_db`|11/11·—|~ 11/11·— [1,3–4]|~ 11/11·— [5–6,8]|~ 11/11·— [9]|M !0/11·—|– !0/11·—|– 11/11·— [12]|P 11/11·— [13]|~ 11/11·— [15–16,18–19,21–22,24,26]|~ 11/11·— [27]|M !0/11·—|M !0/11·—|
|`database/db_json.py`|`transaction`|9/9·—|~ !5/9·— [1,3–4]|~ !5/9·— [5–6,8]|~ !5/9·— [9]|M !0/9·—|– !0/9·—|– !5/9·— [12]|~ !5/9·— [13]|~ 9/9·— [15,17–19,21–24,26]|~ !5/9·— [27]|M !0/9·—|M !0/9·—|
|`models/asset_lifecycle_schema.py`|`LicenceCreateRequest.strip_key`|1/1·—|~ 1/1·— [2–3]|~ 1/1·— [6]|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|P 1/1·— [13]|~ 1/1·— [17,19–20,22,26]|M !0/1·—|M !0/1·—|M !0/1·—|
|`services/asset_lifecycle_service.py`|`_audit`|2/2·—|~ 2/2·— [1,3–4]|~ 2/2·— [5–6,8]|~ 2/2·— [9]|M !0/2·—|– !0/2·—|– 2/2·— [12]|P 2/2·— [13]|– 2/2·— [15,17–19,21–22,24,26]|~ 2/2·— [27]|M !0/2·—|M !0/2·—|
|`services/asset_lifecycle_service.py`|`_has_conflicting_licences`|1/1·—|~ 1/1·— [1,3]|~ 1/1·— [5]|~ 1/1·— [9]|M !0/1·—|M !0/1·—|~ 1/1·— [12]|P 1/1·— [13]|~ 1/1·— [15,18,21,24,26]|~ 1/1·— [27]|M !0/1·—|M !0/1·—|
|`services/asset_lifecycle_service.py`|`_installations_of`|1/1·—|~ 1/1·— [1,3]|~ 1/1·— [5]|~ 1/1·— [9]|M !0/1·—|M !0/1·—|~ 1/1·— [12]|P 1/1·— [13]|~ 1/1·— [15,18,21,24,26]|~ 1/1·— [27]|M !0/1·—|M !0/1·—|
|`services/asset_lifecycle_service.py`|`_new_id`|4/4·2/2|~ 4/4·!1/2 [1,3–4]|~ 4/4·!1/2 [5–6,8]|~ 4/4·!1/2 [9]|M !0/4·!0/2|M !0/4·!0/2|~ 4/4·!1/2 [12]|P 4/4·!1/2 [13]|P 4/4·2/2 [15,17–19,21–22,24,26]|~ 4/4·!1/2 [27]|M !0/4·!0/2|M !0/4·!0/2|
|`services/asset_lifecycle_service.py`|`_now`|1/1·—|~ 1/1·— [1,3–4]|~ 1/1·— [5–6,8]|~ 1/1·— [9]|M !0/1·—|– !0/1·—|– 1/1·— [12]|M !0/1·—|– 1/1·— [15,17–19,21–22,24,26]|~ 1/1·— [27]|M !0/1·—|M !0/1·—|
|`services/asset_lifecycle_service.py`|`_public_licence`|1/1·—|~ 1/1·— [1,3–4]|~ 1/1·— [5–6,8]|~ 1/1·— [9]|M !0/1·—|– !0/1·—|– 1/1·— [12]|P 1/1·— [13]|– 1/1·— [15,17–19,21–22,24,26]|~ 1/1·— [27]|M !0/1·—|M !0/1·—|
|`services/asset_lifecycle_service.py`|`_same_product`|1/1·—|~ 1/1·— [1,3]|~ 1/1·— [5]|~ 1/1·— [9]|M !0/1·—|M !0/1·—|– 1/1·— [12]|P 1/1·— [13]|~ 1/1·— [15,18,21,24,26]|~ 1/1·— [27]|M !0/1·—|M !0/1·—|
|`services/asset_lifecycle_service.py`|`create_licence`|8/8·—|~ 8/8·— [1,3–4]|~ 8/8·— [5–6,8]|~ 8/8·— [9]|M !0/8·—|M !0/8·—|– 8/8·— [12]|P 8/8·— [13]|~ 8/8·— [15,17–19,21–22,24,26]|~ 8/8·— [27]|M !0/8·—|M !0/8·—|
|`services/asset_lifecycle_service.py`|`evaluate_compliance`|13/13·12/12|~ !7/13·!6/12 [1,3]|~ !8/13·!7/12 [5,8]|~ !5/13·!4/12 [9]|~ !7/13·!6/12 [10]|~ 13/13·12/12 [11]|– !6/13·!5/12 [12]|~ !6/13·!5/12 [13]|~ !10/13·!9/12 [15,18,21,24,26]|~ !9/13·!8/12 [27–28]|~ 13/13·12/12 [29]|~ !8/13·!7/12 [30]|
|`services/asset_lifecycle_service.py`|`get_assessment`|5/5·2/2|~ !4/5·!1/2 [1,3]|M !0/5·!0/2|~ !4/5·!1/2 [9]|M !0/5·!0/2|M !0/5·!0/2|– !4/5·!1/2 [12]|~ !4/5·!1/2 [13]|P 5/5·2/2 [22–23,26]|M !0/5·!0/2|M !0/5·!0/2|M !0/5·!0/2|
|`services/asset_lifecycle_service.py`|`get_licence`|5/5·2/2|~ !4/5·!1/2 [3–4]|M !0/5·!0/2|M !0/5·!0/2|M !0/5·!0/2|M !0/5·!0/2|– !0/5·!0/2|M !0/5·!0/2|P 5/5·2/2 [23,26]|M !0/5·!0/2|M !0/5·!0/2|M !0/5·!0/2|
|`services/asset_lifecycle_service.py`|`list_licences`|2/2·—|~ 2/2·— [2–4]|M !0/2·—|M !0/2·—|M !0/2·—|– !0/2·—|M !0/2·—|P 2/2·— [13]|~ 2/2·— [14–15,17,19–22]|M !0/2·—|M !0/2·—|M !0/2·—|
|`services/asset_lifecycle_service.py`|`mask_licence_key`|4/4·2/2|~ 4/4·2/2 [1,3–4]|~ 4/4·2/2 [5–8]|~ !2/4·!1/2 [9]|M !0/4·!0/2|M !0/4·!0/2|– !2/4·!1/2 [12]|~ !3/4·!1/2 [13]|P 4/4·2/2 [15,17–19,21–22,24,26]|~ !2/4·!1/2 [27]|M !0/4·!0/2|M !0/4·!0/2|
|`services/asset_lifecycle_service.py`|`run_compliance_check`|14/14·2/2|~ 13/14·!1/2 [1,3]|~ 13/14·!1/2 [5]|~ 13/14·!1/2 [9]|M !0/14·!0/2|M !0/14·!0/2|– 13/14·!1/2 [12]|~ 13/14·!1/2 [13]|P 14/14·2/2 [15,18,21,23–24,26]|~ 13/14·!1/2 [27]|M !0/14·!0/2|M !0/14·!0/2|
|`services/audit_service.py`|`new_audit_entry`|5/5·—|~ 5/5·— [1,3–4]|~ 5/5·— [5–6,8]|~ 5/5·— [9]|M !0/5·—|M !0/5·—|~ 5/5·— [12]|P 5/5·— [13]|~ 5/5·— [15,17–19,21–22,24,26]|~ 5/5·— [27]|M !0/5·—|M !0/5·—|
|`services/audit_service.py`|`utc_now`|1/1·—|~ 1/1·— [1,3–4]|~ 1/1·— [5–6,8]|~ 1/1·— [9]|M !0/1·—|– !0/1·—|– 1/1·— [12]|P 1/1·— [13]|– 1/1·— [15,17–19,21–22,24,26]|~ 1/1·— [27]|M !0/1·—|M !0/1·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.__init__`|2/2·—|M !0/2·—|M !0/2·—|M !0/2·—|M !0/2·—|– !0/2·—|– !0/2·—|P 2/2·— [13]|– 2/2·— [14–15,17,19–20,22]|M !0/2·—|M !0/2·—|M !0/2·—|
|`terminal/asset_manager.py`|`AssetManagerMenu._ask_licence_key`|4/4·2/2|M !0/4·!0/2|M !0/4·!0/2|M !0/4·!0/2|M !0/4·!0/2|M !0/4·!0/2|– !0/4·!0/2|~ !3/4·!1/2 [13]|P 4/4·2/2 [17,19–20,22]|M !0/4·!0/2|M !0/4·!0/2|M !0/4·!0/2|
|`terminal/asset_manager.py`|`AssetManagerMenu._licence_columns`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|– !0/1·—|P 1/1·— [13]|– 1/1·— [15,19,22]|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.add_licence`|4/4·—|M !0/4·—|M !0/4·—|M !0/4·—|M !0/4·—|M !0/4·—|– !0/4·—|P 4/4·— [13]|~ 4/4·— [14,17,19–20,22]|M !0/4·—|M !0/4·—|M !0/4·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.compliance_check`|9/9·4/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|– !0/9·!0/4|~ !7/9·!2/4 [13]|P 9/9·4/4 [15,19,22]|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|
|`terminal/asset_manager.py`|`AssetManagerMenu.licence_menu`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|– !0/1·—|P 1/1·— [13]|– 1/1·— [17,20,22]|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.list_licences`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|– !0/1·—|P 1/1·— [13]|– !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.run`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|– !0/1·—|P 1/1·— [13]|– 1/1·— [17,20,22]|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.view_assessment`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|– !0/1·—|P 1/1·— [13]|– 1/1·— [22]|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/ui.py`|`_cell`|9/9·6/6|M !0/9·!0/6|M !0/9·!0/6|M !0/9·!0/6|M !0/9·!0/6|M !0/9·!0/6|M !0/9·!0/6|~ !7/9·!4/6 [13]|~ 8/9·!5/6 [15,19,22,25]|M !0/9·!0/6|M !0/9·!0/6|M !0/9·!0/6|
|`terminal/ui.py`|`_interactive`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|P 1/1·— [13]|~ 1/1·— [14–15,17,20,22,25]|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/ui.py`|`ask`|18/18·10/10|M !0/18·!0/10|M !0/18·!0/10|M !0/18·!0/10|M !0/18·!0/10|M !0/18·!0/10|M !0/18·!0/10|~ !9/18·!4/10 [13]|P 18/18·10/10 [14–15,17,19–20,22,25]|M !0/18·!0/10|M !0/18·!0/10|M !0/18·!0/10|
|`terminal/ui.py`|`ask_choice`|5/5·2/2|M !0/5·!0/2|M !0/5·!0/2|M !0/5·!0/2|M !0/5·!0/2|– !0/5·!0/2|M !0/5·!0/2|P 5/5·2/2 [13]|P 5/5·2/2 [14,17,19–20,22]|M !0/5·!0/2|M !0/5·!0/2|M !0/5·!0/2|
|`terminal/ui.py`|`ask_choice.pick`|6/6·6/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|~ !2/6·!1/6 [13]|~ !5/6·!5/6 [14,17,19–20,22]|M !0/6·!0/6|M !0/6·!0/6|M !0/6·!0/6|
|`terminal/ui.py`|`ask_date`|2/2·—|M !0/2·—|M !0/2·—|M !0/2·—|M !0/2·—|– !0/2·—|– !0/2·—|P 2/2·— [13]|– 2/2·— [17,19–20,22]|M !0/2·—|M !0/2·—|M !0/2·—|
|`terminal/ui.py`|`ask_date.parse`|6/6·2/2|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|– !0/6·!0/2|~ !3/6·!1/2 [13]|P 6/6·2/2 [22]|M !0/6·!0/2|M !0/6·!0/2|M !0/6·!0/2|
|`terminal/ui.py`|`ask_int`|2/2·—|M !0/2·—|M !0/2·—|M !0/2·—|M !0/2·—|– !0/2·—|– !0/2·—|P 2/2·— [13]|– 2/2·— [15,17,19–20,22,25]|M !0/2·—|M !0/2·—|M !0/2·—|
|`terminal/ui.py`|`ask_int.parse`|7/7·2/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|– !0/7·!0/2|~ !4/7·!1/2 [13]|P 7/7·2/2 [15,20,22,25]|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|
|`terminal/ui.py`|`describe_error`|9/9·4/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|P 9/9·4/4 [20,22]|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|
|`terminal/ui.py`|`details`|11/11·8/8|M !0/11·!0/8|M !0/11·!0/8|M !0/11·!0/8|M !0/11·!0/8|M !0/11·!0/8|M !0/11·!0/8|~ !7/11·!4/8 [13]|P 11/11·8/8 [15,25]|M !0/11·!0/8|M !0/11·!0/8|M !0/11·!0/8|
|`terminal/ui.py`|`out`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|– !0/1·—|P 1/1·— [13]|– 1/1·— [14–15,17,19–20,22,25]|M !0/1·—|M !0/1·—|M !0/1·—|
|`terminal/ui.py`|`raw`|7/7·2/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|– !0/7·!0/2|~ !5/7·!1/2 [13]|P 7/7·2/2 [14–15,17,19–20,22,25]|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|
|`terminal/ui.py`|`run_action`|10/10·—|M !0/10·—|M !0/10·—|M !0/10·—|M !0/10·—|– !0/10·—|– !0/10·—|~ !2/10·— [13]|~ 10/10·— [17,20,22]|M !0/10·—|M !0/10·—|M !0/10·—|
|`terminal/ui.py`|`run_menu`|23/23·12/12|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|~ 20/23·!10/12 [13]|~ 22/23·11/12 [17,20,22]|M !0/23·!0/12|M !0/23·!0/12|M !0/23·!0/12|
|`terminal/ui.py`|`table`|14/14·6/6|M !0/14·!0/6|M !0/14·!0/6|M !0/14·!0/6|M !0/14·!0/6|M !0/14·!0/6|M !0/14·!0/6|~ 12/14·!5/6 [13]|P 14/14·6/6 [15,19,22]|M !0/14·!0/6|M !0/14·!0/6|M !0/14·!0/6|

<details><summary>Case index and execution records</summary>

|ID|Method|Test file and node|Execution|Oracle lines|
|---|---|---|---|---|
|1|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us07_licence.py::Records::test_history_and_audit`|PASS|12|
|2|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us07_licence.py::Records::test_invalid_fields`|PASS|4|
|3|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us07_licence.py::Records::test_key_privacy`|PASS|8|
|4|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us07_licence.py::Records::test_registration`|PASS|4|
|5|BV|`wkpk1/test/blackbox/boundary_value/test_us07_licence.py::Boundaries::test_expiry`|PASS|2|
|6|BV|`wkpk1/test/blackbox/boundary_value/test_us07_licence.py::Boundaries::test_lengths`|PASS|3|
|7|BV|`wkpk1/test/blackbox/boundary_value/test_us07_licence.py::Boundaries::test_mask`|PASS|3|
|8|BV|`wkpk1/test/blackbox/boundary_value/test_us07_licence.py::Boundaries::test_seats`|PASS|3|
|9|CP|`wkpk1/test/blackbox/category_partition/test_us07_licence.py::Products::test_matching_and_conflicts`|PASS|5|
|10|R|`wkpk1/test/blackbox/random_testing/test_us07_licence.py::Counts::test_seeded_counts`|PASS|1|
|11|C|`wkpk1/test/whitebox/condition_testing/test_us07_licence.py::TruthTable::test_decision_precedence`|PASS|2|
|12|L|`wkpk1/test/whitebox/loop_testing/test_us07_licence.py::Installations::test_installation_snapshots`|PASS|6|
|13|S|`wkpk1/test/whitebox/statement_testing/test_us07_licence.py::Terminal::test_menu_and_secret`|PASS|9|
|14|B|`wkpk1/test/whitebox/branch_testing/test_us07_licence.py::Failures::test_cancel_before_key_entry`|PASS|2|
|15|B|`wkpk1/test/whitebox/branch_testing/test_us07_licence.py::Failures::test_conflict_details`|PASS|3|
|16|B|`wkpk1/test/whitebox/branch_testing/test_us07_licence.py::Failures::test_empty_and_invalid_storage`|PASS|2|
|17|B|`wkpk1/test/whitebox/branch_testing/test_us07_licence.py::Failures::test_failed_save_does_not_leak_key`|PASS|4|
|18|B|`wkpk1/test/whitebox/branch_testing/test_us07_licence.py::Failures::test_id_retry`|PASS|2|
|19|B|`wkpk1/test/whitebox/branch_testing/test_us07_licence.py::Failures::test_interactive_secret`|PASS|3|
|20|B|`wkpk1/test/whitebox/branch_testing/test_us07_licence.py::Failures::test_invalid_secret_is_not_echoed`|PASS|5|
|21|B|`wkpk1/test/whitebox/branch_testing/test_us07_licence.py::Failures::test_legacy_database`|PASS|3|
|22|B|`wkpk1/test/whitebox/branch_testing/test_us07_licence.py::Failures::test_menu_retries`|PASS|5|
|23|B|`wkpk1/test/whitebox/branch_testing/test_us07_licence.py::Failures::test_missing_records`|PASS|3|
|24|B|`wkpk1/test/whitebox/branch_testing/test_us07_licence.py::Failures::test_save_failure`|PASS|4|
|25|B|`wkpk1/test/whitebox/branch_testing/test_us07_licence.py::Failures::test_shared_prompt_and_detail_formatting`|PASS|4|
|26|B|`wkpk1/test/whitebox/branch_testing/test_us07_licence.py::Failures::test_site_expiry_conflict_and_audit_rollback`|PASS|11|
|27|M|`wkpk1/test/whitebox/mutation_testing/test_us07_licence.py::Mutations::test_expiry_and_count`|PASS|3|
|28|M|`wkpk1/test/whitebox/mutation_testing/test_us07_licence.py::Mutations::test_threshold_and_conflict`|PASS|3|
|29|SE|`wkpk1/test/whitebox/symbolic_execution/test_us07_licence.py::SymbolicOutcomes::test_decision_regions`|PASS|3|
|30|CO|`wkpk1/test/whitebox/concolic_testing/test_us07_licence.py::ConcolicLimits::test_expiry_and_capacity_paths`|PASS|3|

</details>
