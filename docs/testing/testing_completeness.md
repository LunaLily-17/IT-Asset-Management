# Asset Manager testing completeness

Scope follows the implemented issue entry points, local calls, validators and shared helpers in scripts/story_scope.py. Unimplemented issues have no production scope. Check dynamic dispatch and new framework hooks when adding a story.

## Story by technique

|Issue|EP|BV|CP|R|C|L|S|B|M|SE|CO|
|---|---|---|---|---|---|---|---|---|---|---|---|
|#2 Registration|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|
|#3 Retirement|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|
|#4 Search|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|PARTIAL|
|#5 Allocation|PARTIAL|PARTIAL|MISSING|MISSING|PARTIAL|MISSING|PARTIAL|PARTIAL|MISSING|MISSING|MISSING|
|#6 Transfer and return|PARTIAL|PARTIAL|MISSING|MISSING|MISSING|MISSING|PARTIAL|PARTIAL|MISSING|MISSING|MISSING|
|#7 Asset updates|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|
|#8 Licence compliance|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|
|#9 Maintenance|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|
|#10 Lifecycle status|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|MISSING|

## Discovery and collection

- E   ImportError: cannot import name 'get_employee_return_information' from 'services.asset_service'
- ERROR tests/test_assets.py
- [Employee API blocker and reproduction](employee_api_collection_blocker.md)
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

## #2 Registration

36 functions. Current tests 207 passed, 0 failed, 0 not run.

**No current assertion-backed execution (0)** None.

- Combined current execution across 36 functions, statements 206/215 (95.8%), branches 66/72 (91.7%).
- channels.tsl 10 frames, input/number checks OK, 10 numbered links; registration.tsl 14 frames, input/number checks OK, 14 numbered links; Verified 14 registration mappings against frame choices, method IDs and outcomes
- Condition suite executed 32 distinct named Boolean vectors. Verify predicate mapping.
- Loop suite executed named sizes [0, 1, 2, 5]. Verify each loop's observed trip counts.
- SE recorded trace checks {'models': 47, 'non-identical representations to review': 12}. Check solver scope, path completeness and replay against current sources.
- SE stale or unverifiable evidence. Source hashes or matching discovery missing.
- CO recorded trace checks {'observed': 52, 'prefix reversals': 170}. Check solver scope, path completeness and replay against current sources.
- CO stale or unverifiable evidence. Source hashes or matching discovery missing.
- Missing numbered evidence none. Presence does not verify contents.
- Pynguin RANDOM stats 56, generated methods 5716, no explicit assert/raises 5403, logs with passes 27, logs with failures or xfails 44. Mutation runs 22, logged mutant kills 273. Manual kills with detector names 8 (separate). Replay CSV {'XFAIL': 268, 'PASS': 92}. JUnit outcomes {'skipped': 492, 'passed': 224}. No verified current per-function tool links.
- Black-box measured mean over 4 techniques, statements !79.1%, branches !69.1%.
- White-box measured mean over 5 techniques, statements !81.4%, branches !72.8%.

|Method|Run|Evidence|Pass/fail/not run|Functions measured|Statements|Branches|
|---|---|---|---|---|---|---|
|EP|20261216-001031-574050|current|56/0/0|36/36|!78.1%|!70.8%|
|BV|20261216-001031-574050|current|53/0/0|36/36|!82.8%|!72.2%|
|CP|20261216-001031-574050|current|15/0/0|36/36|!80.5%|!69.4%|
|R|20261216-001031-574050|current|9/0/0|36/36|!74.9%|!63.9%|
|C|20261216-001031-574050|current|34/0/0|36/36|!77.7%|!69.4%|
|L|20261216-001031-574050|current|17/0/0|36/36|!81.9%|!72.2%|
|S|20261216-001031-574050|current|3/0/0|36/36|!82.3%|!72.2%|
|B|20261216-001031-574050|current|14/0/0|36/36|88.8%|!84.7%|
|M|20261216-001031-574050|current|6/0/0|36/36|!76.3%|!65.3%|
|SE|20261215-130015-558992|historical|3/0/0|23/36|99.2%|96.9%|
|CO|20261215-130015-558992|historical|3/0/0|23/36|99.2%|96.9%|

### Function gaps

|Production file|Function|Combined|EP|BV|CP|R|C|L|S|B|M|SE|CO|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|`database/db_json.py`|`_empty_db`|1/1·—|~ 1/1·— [1]|~ 1/1·— [108]|~ 1/1·— [110]|~ 1/1·— [133]|– 1/1·— [166]|~ 1/1·— [182]|P 1/1·— [187]|~ 1/1·— [198]|~ 1/1·— [206]|~ 1/1·—|~ 1/1·—|
|`database/db_json.py`|`load_db`|18/18·8/8|~ 18/18·8/8 [1–3,18,35,56]|~ 16/18·!6/8 [58–62,65–69,72–73,75–76,78–79,81–82,84–85,87–88,90–91,93–94,96–99,101–102,105–108]|~ 16/18·!6/8 [110,113–114,117–118,121–122]|~ 16/18·!6/8 [133]|~ 18/18·8/8 [142–145,149–153,157–161,165–167]|~ 17/18·7/8 [182–183]|P 18/18·8/8 [185,187]|P 18/18·8/8 [189,191–193,198,200–201]|~ 16/18·!6/8 [203–206]|~ 18/18·8/8|~ 18/18·8/8|
|`database/db_json.py`|`save_db`|11/11·—|~ 11/11·— [1,3,18,35,54–56]|~ 11/11·— [58–62,65–69,72–73,75–76,78–79,81–82,84–85,87–88,90–91,93–94,96–99,101–102,105–108]|~ 11/11·— [110,113–124]|~ 11/11·— [125–133]|– 11/11·— [142–145,149–153,157–161,165–166]|– 11/11·— [168–170,174–177,181–182]|P 11/11·— [185–187]|~ 11/11·— [189,191–195,198–201]|~ 11/11·— [203–206]|~ 11/11·—|~ 11/11·—|
|`database/db_json.py`|`transaction`|9/9·—|~ !5/9·— [1,3,18,35,54–56]|~ !5/9·— [58–62,65–69,72–73,75–76,78–79,81–82,84–85,87–88,90–91,93–94,96–99,101–102,105–108]|~ !5/9·— [110,113–124]|~ !5/9·— [125–133]|– !5/9·— [142–145,149–153,157–161,165–166]|– !5/9·— [168–170,174–177,181–182]|P 9/9·— [185–186]|~ 9/9·— [189,191–195,199–201]|~ !5/9·— [203–206]|~ 9/9·—|~ 9/9·—|
|`models/asset_request.py`|`HardwareRegistrationRequest.validate_hardware`|5/5·4/4|~ 5/5·4/4 [1,3,12,14,16,35,44,54]|~ 5/5·4/4 [58–62,65–69,72–73,75–76,78–79,81–82,84–85,98–99,101–102,105–109]|~ 5/5·4/4 [110–111,113–120]|~ 5/5·4/4 [126,128,130,132–133]|~ 5/5·4/4 [134–166]|– !4/5·!3/4 [168–174,182]|P 5/5·4/4 [185–186]|P 5/5·4/4 [189,191–192,194,196–197,199–201]|~ 5/5·4/4 [202–207]|~ 5/5·4/4 [208]|~ 5/5·4/4 [211]|
|`models/asset_schema.py`|`BaseAsset.to_dict`|4/4·2/2|~ 4/4·2/2 [1,3,18,35,54–56]|~ 4/4·2/2 [58–62,65–69,72–73,75–76,78–79,81–82,84–85,87–88,90–91,93–94,96–99,101–102,105–108]|~ 4/4·2/2 [110,113–124]|~ 4/4·2/2 [125–133]|~ 4/4·2/2 [142–145,149–153,157–161,165–166]|– 4/4·2/2 [168–170,174–177,181–182]|P 4/4·2/2 [185–186]|P 4/4·2/2 [189,191–195,199–201]|~ 4/4·2/2 [203–206]|~ 4/4·2/2|~ 4/4·2/2|
|`models/asset_schema.py`|`HardwareAsset.to_dict`|4/4·2/2|~ 4/4·2/2 [1,3,35,54]|~ 4/4·2/2 [58–62,65–69,72–73,75–76,78–79,81–82,84–85,98–99,101–102,105–108]|~ 4/4·2/2 [110,113–120]|~ 4/4·2/2 [126,128,130,132–133]|~ 4/4·2/2 [142–145,149–153,157–161,165–166]|– 4/4·2/2 [168–170,174,182]|P 4/4·2/2 [185–186]|P 4/4·2/2 [189,191–192,194,199–201]|~ 4/4·2/2 [203–206]|~ 4/4·2/2|~ 4/4·2/2|
|`models/asset_schema.py`|`utc_now`|1/1·—|~ 1/1·— [1,3,18,35,54–56]|~ 1/1·— [58–62,65–69,72–73,75–76,78–79,81–82,84–85,87–88,90–91,93–94,96–99,101–102,105–108]|~ 1/1·— [110,113–124]|~ 1/1·— [125–133]|– 1/1·— [142–145,149–153,157–161,165–166]|– 1/1·— [168–170,174–177,181–182]|P 1/1·— [185–186]|– 1/1·— [189,191–195,199–201]|~ 1/1·— [203–206]|~ 1/1·—|~ 1/1·—|
|`routes/asset.py`|`create_asset`|4/4·—|~ 4/4·— [1]|~ 4/4·— [108]|~ 4/4·— [110]|~ 4/4·— [133]|– 4/4·— [166]|– 4/4·— [182]|P 4/4·— [186]|~ 4/4·— [199]|~ 4/4·— [206]|~ 4/4·—|~ 4/4·—|
|`services/asset_service.py`|`_generate_asset_id`|4/4·2/2|~ 4/4·!1/2 [1,3,18,35,54–56]|~ 4/4·!1/2 [58–62,65–69,72–73,75–76,78–79,81–82,84–85,87–88,90–91,93–94,96–99,101–102,105–108]|~ 4/4·!1/2 [110,113–124]|~ 4/4·!1/2 [125–133]|~ 4/4·!1/2 [142–145,149–153,157–161,165–166]|~ 4/4·2/2 [168–170,174–177,181–182,184]|P 4/4·!1/2 [185–186]|P 4/4·2/2 [189,191–195,199–201]|~ 4/4·!1/2 [203–206]|~ 4/4·2/2|~ 4/4·2/2|
|`services/asset_service.py`|`_normalise`|1/1·—|~ 1/1·— [1,3,18,35,54–56]|~ 1/1·— [58–62,65–69,72–73,75–76,78–79,81–82,84–85,87–88,90–91,93–94,96–99,101–102,105–108]|~ 1/1·— [110,113–124]|~ 1/1·— [125–133]|~ 1/1·— [142–145,149–153,157–161,165–166]|– 1/1·— [168–182]|P 1/1·— [185–186]|~ 1/1·— [189–195,199–201]|~ 1/1·— [203–206]|~ 1/1·—|~ 1/1·—|
|`services/asset_service.py`|`_save_registration`|5/5·—|~ 5/5·— [1,3,18,35,54–56]|~ 5/5·— [58–62,65–69,72–73,75–76,78–79,81–82,84–85,87–88,90–91,93–94,96–99,101–102,105–108]|~ 5/5·— [110,113–124]|~ 5/5·— [125–133]|– 5/5·— [142–145,149–153,157–161,165–166]|– 5/5·— [168–170,174–177,181–182]|P 5/5·— [185–186]|– 5/5·— [189,191–195,199–201]|~ 5/5·— [203–206]|~ 5/5·—|~ 5/5·—|
|`services/asset_service.py`|`get_asset`|!5/6·!3/4|~ !5/6·!3/4 [3,18,35,56]|~ !5/6·!3/4 [58–62,65–69,72–73,75–76,78–79,81–82,84–85,87–88,90–91,93–94,96–99,101–102,105–107]|~ !5/6·!3/4 [113–114,117–118,121–122]|M !0/6·!0/4|~ !3/6·!1/4 [142–145,149–153,157–161,165]|– !0/6·!0/4|~ !5/6·!3/4 [186]|~ !5/6·!3/4 [191–193]|~ !3/6·!1/4 [203–205]|~ !5/6·!3/4|~ !5/6·!3/4|
|`services/asset_service.py`|`register_asset`|5/5·4/4|~ !4/5·!3/4 [1,3,18,35,54–56]|~ !4/5·!3/4 [58–62,65–69,72–73,75–76,78–79,81–82,84–85,87–88,90–91,93–94,96–99,101–102,105–108]|~ !4/5·!3/4 [110,113–124]|~ !4/5·!3/4 [125–133]|~ 5/5·4/4 [142–145,149–153,157–161,165–166]|– !4/5·!3/4 [168–182]|P 5/5·4/4 [185–186]|P 5/5·4/4 [188–189,191–195,199–201]|~ !4/5·!3/4 [203–206]|~ 5/5·4/4|~ 5/5·4/4|
|`services/asset_service.py`|`register_hardware`|10/10·4/4|~ 10/10·4/4 [1,3,35,54]|~ 10/10·4/4 [58–62,65–69,72–73,75–76,78–79,81–82,84–85,98–99,101–102,105–108]|~ 10/10·4/4 [110,113–120]|~ 10/10·4/4 [126,128,130,132–133]|~ 10/10·4/4 [142–145,149–153,157–161,165–166]|~ 10/10·4/4 [168–174,182]|P 10/10·!3/4 [185–186]|P 10/10·4/4 [189,191–192,194,199–201]|~ 10/10·4/4 [203–206]|~ 10/10·4/4|~ 10/10·4/4|
|`services/asset_service.py`|`register_software`|8/8·2/2|~ 8/8·2/2 [1,18,55–56]|~ 8/8·2/2 [87–88,90–91,93–94,96–97,108]|~ 8/8·2/2 [110,121–124]|~ 8/8·2/2 [125,127,129,131,133]|~ 8/8·2/2 [166]|~ 8/8·2/2 [175–182]|P 8/8·2/2 [185–186]|P 8/8·2/2 [193,195,200]|~ 8/8·2/2 [206]|~ 8/8·2/2|~ 8/8·2/2|
|`services/audit_service.py`|`new_audit_entry`|5/5·—|~ 5/5·— [1,3,18,35,54–56]|~ 5/5·— [58–62,65–69,72–73,75–76,78–79,81–82,84–85,87–88,90–91,93–94,96–99,101–102,105–108]|~ 5/5·— [110,113–124]|~ 5/5·— [125–133]|~ 5/5·— [142–145,149–153,157–161,165–166]|~ 5/5·— [168–170,174–177,181–182]|P 5/5·— [185–186]|~ 5/5·— [189,191–195,199–201]|~ 5/5·— [203–206]|~ 5/5·—|~ 5/5·—|
|`services/audit_service.py`|`utc_now`|1/1·—|~ 1/1·— [1,3,18,35,54–56]|~ 1/1·— [58–62,65–69,72–73,75–76,78–79,81–82,84–85,87–88,90–91,93–94,96–99,101–102,105–108]|~ 1/1·— [110,113–124]|~ 1/1·— [125–133]|– 1/1·— [142–145,149–153,157–161,165–166]|– 1/1·— [168–170,174–177,181–182]|P 1/1·— [185–186]|– 1/1·— [189,191–195,199–201]|~ 1/1·— [203–206]|~ 1/1·—|~ 1/1·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.__init__`|2/2·—|~ 2/2·— [1]|~ 2/2·— [108]|~ 2/2·— [110]|~ 2/2·— [133]|– 2/2·— [166]|– 2/2·— [182]|P 2/2·— [185]|– 2/2·— [200–201]|~ 2/2·— [206]|~ 2/2·—|~ 2/2·—|
|`terminal/asset_manager.py`|`AssetManagerMenu._common_fields`|1/1·—|~ 1/1·— [1]|~ 1/1·— [108]|~ 1/1·— [110]|~ 1/1·— [133]|– 1/1·— [166]|– 1/1·— [182]|P 1/1·— [185]|– 1/1·— [200–201]|~ 1/1·— [206]|~ 1/1·—|~ 1/1·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.register_hardware`|6/6·—|~ 6/6·— [1]|~ 6/6·— [108]|~ 6/6·— [110]|~ 6/6·— [133]|~ 6/6·— [166]|– 6/6·— [182]|P 6/6·— [185]|~ 6/6·— [200–201]|~ 6/6·— [206]|~ 6/6·—|~ 6/6·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.register_software`|6/6·—|~ 6/6·— [1]|~ 6/6·— [108]|~ 6/6·— [110]|~ 6/6·— [133]|– 6/6·— [166]|– 6/6·— [182]|P 6/6·— [185]|– 6/6·— [200]|~ 6/6·— [206]|~ 6/6·—|~ 6/6·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.run`|1/1·—|~ 1/1·— [1]|~ 1/1·— [108]|~ 1/1·— [110]|~ 1/1·— [133]|– 1/1·— [166]|– 1/1·— [182]|P 1/1·— [185]|– 1/1·— [200–201]|~ 1/1·— [206]|~ 1/1·— [209]|~ 1/1·— [212]|
|`terminal/ui.py`|`_interactive`|1/1·—|~ 1/1·— [1]|~ 1/1·— [108]|~ 1/1·— [110]|~ 1/1·— [133]|~ 1/1·— [166]|– 1/1·— [182]|P 1/1·— [185]|~ 1/1·— [200–201]|~ 1/1·— [206]|M|M|
|`terminal/ui.py`|`ask`|17/18·9/10|~ !12/18·!7/10 [1]|~ !12/18·!7/10 [108]|~ !12/18·!7/10 [110]|~ !12/18·!7/10 [133]|~ !12/18·!7/10 [166]|~ !13/18·!8/10 [182]|~ !12/18·!7/10 [185]|~ 16/18·!8/10 [200–201]|~ !12/18·!7/10 [206]|M|M|
|`terminal/ui.py`|`ask_choice`|5/5·2/2|~ 5/5·2/2 [1]|~ 5/5·2/2 [108]|~ 5/5·2/2 [110]|~ 5/5·2/2 [133]|– 5/5·2/2 [166]|~ 5/5·2/2 [182]|P 5/5·2/2 [185]|P 5/5·2/2 [200–201]|~ 5/5·2/2 [206]|M|M|
|`terminal/ui.py`|`ask_choice.pick`|6/6·6/6|~ !4/6·!3/6 [1]|~ !4/6·!3/6 [108]|~ !4/6·!3/6 [110]|~ !4/6·!3/6 [133]|~ !4/6·!3/6 [166]|~ !4/6·!3/6 [182]|~ !4/6·!3/6 [185]|P 6/6·6/6 [200–201]|~ !4/6·!3/6 [206]|M|M|
|`terminal/ui.py`|`ask_date`|2/2·—|~ 2/2·— [1]|~ 2/2·— [108]|~ 2/2·— [110]|~ 2/2·— [133]|– 2/2·— [166]|– 2/2·— [182]|P 2/2·— [185]|– 2/2·— [200–201]|~ 2/2·— [206]|M|M|
|`terminal/ui.py`|`ask_date.parse`|6/6·2/2|~ !3/6·!1/2 [1]|M !0/6·!0/2|~ !3/6·!1/2 [110]|~ !3/6·!1/2 [133]|~ !3/6·!1/2 [166]|– !3/6·!1/2 [182]|~ !3/6·!1/2 [185]|P 6/6·2/2 [201]|~ !3/6·!1/2 [206]|M|M|
|`terminal/ui.py`|`ask_float`|2/2·—|~ 2/2·— [1]|~ 2/2·— [108]|~ 2/2·— [110]|~ 2/2·— [133]|– 2/2·— [166]|– 2/2·— [182]|P 2/2·— [185]|– 2/2·— [200–201]|~ 2/2·— [206]|M|M|
|`terminal/ui.py`|`ask_float.parse`|7/7·2/2|M !0/7·!0/2|~ !4/7·!1/2 [108]|M !0/7·!0/2|M !0/7·!0/2|M !0/7·!0/2|– !0/7·!0/2|~ !4/7·!1/2 [185]|P 7/7·2/2 [201]|M !0/7·!0/2|M|M|
|`terminal/ui.py`|`describe_error`|9/9·4/4|M !0/9·!0/4|~ !7/9·!3/4 [108]|~ !3/9·!1/4 [110]|M !0/9·!0/4|M !0/9·!0/4|~ 9/9·4/4 [182]|M !0/9·!0/4|M !0/9·!0/4|M !0/9·!0/4|M|M|
|`terminal/ui.py`|`out`|1/1·—|~ 1/1·— [1]|~ 1/1·— [108]|~ 1/1·— [110]|~ 1/1·— [133]|– 1/1·— [166]|– 1/1·— [182]|P 1/1·— [185]|– 1/1·— [200–201]|~ 1/1·— [206]|M|M|
|`terminal/ui.py`|`raw`|!5/7·!1/2|~ !5/7·!1/2 [1]|~ !5/7·!1/2 [108]|~ !5/7·!1/2 [110]|~ !5/7·!1/2 [133]|~ !5/7·!1/2 [166]|– !5/7·!1/2 [182]|~ !5/7·!1/2 [185]|~ !5/7·!1/2 [200–201]|~ !5/7·!1/2 [206]|M|M|
|`terminal/ui.py`|`run_action`|!7/10·—|~ !2/10·— [1]|~ !6/10·— [108]|~ !6/10·— [110]|~ !2/10·— [133]|– !2/10·— [166]|– !7/10·— [182]|~ !2/10·— [185]|~ !2/10·— [200–201]|~ !2/10·— [206]|M|M|
|`terminal/ui.py`|`run_menu`|21/23·!9/12|~ !19/23·!8/12 [1]|~ !19/23·!8/12 [108]|~ !19/23·!8/12 [110]|~ !19/23·!8/12 [133]|~ !19/23·!8/12 [166]|~ !19/23·!8/12 [182]|~ !19/23·!8/12 [185]|~ 21/23·!9/12 [200–201]|~ !19/23·!8/12 [206]|M|M|

<details><summary>Case index and execution records</summary>

|ID|Method|Test file and node|Execution|Oracle lines|
|---|---|---|---|---|
|1|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Channels::test_ep_055_distinct_identifier_domains`|PASS|17|
|2|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Channels::test_ep_056_invalid_inventory_states`|PASS|2|
|3|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_001_optional_absent`|PASS|8|
|4|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_002_missing_title`|PASS|3|
|5|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_003_blank_title`|PASS|3|
|6|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_004_missing_location`|PASS|3|
|7|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_005_blank_location`|PASS|3|
|8|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_006_missing_category`|PASS|3|
|9|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_007_blank_category`|PASS|3|
|10|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_008_missing_asset_type`|PASS|3|
|11|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_009_blank_asset_type`|PASS|3|
|12|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_010_missing_manufacturer`|PASS|3|
|13|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_011_blank_manufacturer`|PASS|3|
|14|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_012_missing_model`|PASS|3|
|15|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_013_blank_model`|PASS|3|
|16|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_014_missing_serial_number`|PASS|3|
|17|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_015_blank_serial_number`|PASS|3|
|18|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_016_optional_absent`|PASS|8|
|19|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_017_missing_title`|PASS|3|
|20|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_018_blank_title`|PASS|3|
|21|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_019_missing_location`|PASS|3|
|22|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_020_blank_location`|PASS|3|
|23|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_021_missing_category`|PASS|3|
|24|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_022_blank_category`|PASS|3|
|25|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_023_missing_asset_type`|PASS|3|
|26|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_024_blank_asset_type`|PASS|3|
|27|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_025_missing_vendor`|PASS|3|
|28|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_026_blank_vendor`|PASS|3|
|29|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_027_missing_product`|PASS|3|
|30|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_028_blank_product`|PASS|3|
|31|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_029_missing_version`|PASS|3|
|32|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_030_blank_version`|PASS|3|
|33|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_031_missing_installation_id`|PASS|3|
|34|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_032_blank_installation_id`|PASS|3|
|35|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_033_optional_absent`|PASS|8|
|36|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_034_missing_title`|PASS|3|
|37|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_035_blank_title`|PASS|3|
|38|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_036_missing_location`|PASS|3|
|39|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_037_blank_location`|PASS|3|
|40|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_038_missing_category`|PASS|3|
|41|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_039_blank_category`|PASS|3|
|42|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_040_missing_asset_type`|PASS|3|
|43|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_041_blank_asset_type`|PASS|3|
|44|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_042_missing_unique_identifier`|PASS|3|
|45|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_043_blank_unique_identifier`|PASS|3|
|46|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_044_invalid_category`|PASS|3|
|47|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_045_invalid_status`|PASS|3|
|48|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_046_invalid_asset_type`|PASS|3|
|49|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_047_invalid_cost`|PASS|3|
|50|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_048_invalid_supplier`|PASS|3|
|51|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_049_invalid_purchase_date`|PASS|3|
|52|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_050_invalid_asset_id`|PASS|3|
|53|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_051_invalid_assigned_employee_id`|PASS|3|
|54|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_052_cross_field_duplicate`|PASS|3|
|55|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_053_installation_duplicate`|PASS|3|
|56|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us01_asset_registration.py::Partitions::test_ep_054_known_purchase`|PASS|8|
|57|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_001_title_0`|PASS|3|
|58|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_002_title_1`|PASS|8|
|59|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_003_title_2`|PASS|8|
|60|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_004_title_75`|PASS|8|
|61|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_005_title_149`|PASS|8|
|62|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_006_title_150`|PASS|8|
|63|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_007_title_151`|PASS|3|
|64|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_008_location_0`|PASS|3|
|65|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_009_location_1`|PASS|8|
|66|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_010_location_2`|PASS|8|
|67|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_011_location_75`|PASS|8|
|68|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_012_location_149`|PASS|8|
|69|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_013_location_150`|PASS|8|
|70|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_014_location_151`|PASS|3|
|71|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_015_manufacturer_0`|PASS|3|
|72|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_016_manufacturer_1`|PASS|8|
|73|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_017_manufacturer_2`|PASS|8|
|74|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_018_model_0`|PASS|3|
|75|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_019_model_1`|PASS|8|
|76|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_020_model_2`|PASS|8|
|77|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_021_serial_number_0`|PASS|3|
|78|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_022_serial_number_1`|PASS|8|
|79|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_023_serial_number_2`|PASS|8|
|80|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_024_supplier_0`|PASS|3|
|81|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_025_supplier_1`|PASS|8|
|82|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_026_supplier_2`|PASS|8|
|83|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_027_unique_identifier_0`|PASS|3|
|84|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_028_unique_identifier_1`|PASS|8|
|85|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_029_unique_identifier_2`|PASS|8|
|86|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_030_vendor_0`|PASS|3|
|87|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_031_vendor_1`|PASS|8|
|88|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_032_vendor_2`|PASS|8|
|89|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_033_product_0`|PASS|3|
|90|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_034_product_1`|PASS|8|
|91|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_035_product_2`|PASS|8|
|92|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_036_version_0`|PASS|3|
|93|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_037_version_1`|PASS|8|
|94|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_038_version_2`|PASS|8|
|95|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_039_installation_id_0`|PASS|3|
|96|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_040_installation_id_1`|PASS|8|
|97|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_041_installation_id_2`|PASS|8|
|98|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_042_purchase_date_leap_28`|PASS|8|
|99|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_043_purchase_date_leap_29`|PASS|8|
|100|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_044_purchase_date_leap_30`|PASS|3|
|101|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_045_warranty_expiry_leap_28`|PASS|8|
|102|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_046_warranty_expiry_leap_29`|PASS|8|
|103|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_047_warranty_expiry_leap_30`|PASS|3|
|104|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_048_cost_below`|PASS|3|
|105|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_049_cost_minimum`|PASS|8|
|106|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_050_cost_above`|PASS|8|
|107|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Boundaries::test_bv_051_cost_typical`|PASS|8|
|108|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Limits::test_bv_052_terminal_limits`|PASS|18|
|109|BV|`wkpk1/test/blackbox/boundary_value/test_us01_asset_registration.py::Limits::test_bv_053_minimum_details`|PASS|3|
|110|CP|`wkpk1/test/blackbox/category_partition/test_us01_asset_registration.py::ChannelFrames::test_cp_015_channel_frames`|PASS|21|
|111|CP|`wkpk1/test/blackbox/category_partition/test_us01_asset_registration.py::Frames::test_cp_001_frame_1_Physical`|PASS|3|
|112|CP|`wkpk1/test/blackbox/category_partition/test_us01_asset_registration.py::Frames::test_cp_002_frame_2_Physical`|PASS|3|
|113|CP|`wkpk1/test/blackbox/category_partition/test_us01_asset_registration.py::Frames::test_cp_003_frame_3_Physical`|PASS|8|
|114|CP|`wkpk1/test/blackbox/category_partition/test_us01_asset_registration.py::Frames::test_cp_004_frame_4_Physical`|PASS|8|
|115|CP|`wkpk1/test/blackbox/category_partition/test_us01_asset_registration.py::Frames::test_cp_005_frame_5_Physical`|PASS|3|
|116|CP|`wkpk1/test/blackbox/category_partition/test_us01_asset_registration.py::Frames::test_cp_006_frame_6_Physical`|PASS|3|
|117|CP|`wkpk1/test/blackbox/category_partition/test_us01_asset_registration.py::Frames::test_cp_007_frame_7_Virtual`|PASS|8|
|118|CP|`wkpk1/test/blackbox/category_partition/test_us01_asset_registration.py::Frames::test_cp_008_frame_8_Virtual`|PASS|8|
|119|CP|`wkpk1/test/blackbox/category_partition/test_us01_asset_registration.py::Frames::test_cp_009_frame_9_Virtual`|PASS|3|
|120|CP|`wkpk1/test/blackbox/category_partition/test_us01_asset_registration.py::Frames::test_cp_010_frame_10_Virtual`|PASS|3|
|121|CP|`wkpk1/test/blackbox/category_partition/test_us01_asset_registration.py::Frames::test_cp_011_frame_11_Software`|PASS|8|
|122|CP|`wkpk1/test/blackbox/category_partition/test_us01_asset_registration.py::Frames::test_cp_012_frame_12_Software`|PASS|8|
|123|CP|`wkpk1/test/blackbox/category_partition/test_us01_asset_registration.py::Frames::test_cp_013_frame_13_Software`|PASS|3|
|124|CP|`wkpk1/test/blackbox/category_partition/test_us01_asset_registration.py::Frames::test_cp_014_frame_14_Software`|PASS|3|
|125|R|`wkpk1/test/blackbox/random_testing/test_us01_asset_registration.py::RandomOracles::test_r_001_canonical_collision`|PASS|3|
|126|R|`wkpk1/test/blackbox/random_testing/test_us01_asset_registration.py::RandomOracles::test_r_002_canonical_collision`|PASS|3|
|127|R|`wkpk1/test/blackbox/random_testing/test_us01_asset_registration.py::RandomOracles::test_r_003_canonical_collision`|PASS|3|
|128|R|`wkpk1/test/blackbox/random_testing/test_us01_asset_registration.py::RandomOracles::test_r_004_canonical_collision`|PASS|3|
|129|R|`wkpk1/test/blackbox/random_testing/test_us01_asset_registration.py::RandomOracles::test_r_005_canonical_collision`|PASS|3|
|130|R|`wkpk1/test/blackbox/random_testing/test_us01_asset_registration.py::RandomOracles::test_r_006_canonical_collision`|PASS|3|
|131|R|`wkpk1/test/blackbox/random_testing/test_us01_asset_registration.py::RandomOracles::test_r_007_canonical_collision`|PASS|3|
|132|R|`wkpk1/test/blackbox/random_testing/test_us01_asset_registration.py::RandomOracles::test_r_008_canonical_collision`|PASS|3|
|133|R|`wkpk1/test/blackbox/random_testing/test_us01_asset_registration.py::StatefulRandom::test_r_009_random_inventory`|PASS|20|
|134|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_001_truth_00000`|PASS|3|
|135|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_002_truth_00001`|PASS|3|
|136|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_003_truth_00010`|PASS|3|
|137|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_004_truth_00011`|PASS|3|
|138|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_005_truth_00100`|PASS|3|
|139|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_006_truth_00101`|PASS|3|
|140|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_007_truth_00110`|PASS|3|
|141|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_008_truth_00111`|PASS|3|
|142|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_009_truth_01000`|PASS|8|
|143|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_010_truth_01001`|PASS|8|
|144|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_011_truth_01010`|PASS|8|
|145|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_012_truth_01011`|PASS|8|
|146|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_013_truth_01100`|PASS|3|
|147|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_014_truth_01101`|PASS|3|
|148|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_015_truth_01110`|PASS|3|
|149|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_016_truth_01111`|PASS|8|
|150|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_017_truth_10000`|PASS|8|
|151|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_018_truth_10001`|PASS|8|
|152|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_019_truth_10010`|PASS|8|
|153|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_020_truth_10011`|PASS|8|
|154|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_021_truth_10100`|PASS|3|
|155|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_022_truth_10101`|PASS|3|
|156|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_023_truth_10110`|PASS|3|
|157|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_024_truth_10111`|PASS|8|
|158|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_025_truth_11000`|PASS|8|
|159|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_026_truth_11001`|PASS|8|
|160|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_027_truth_11010`|PASS|8|
|161|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_028_truth_11011`|PASS|8|
|162|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_029_truth_11100`|PASS|3|
|163|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_030_truth_11101`|PASS|3|
|164|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_031_truth_11110`|PASS|3|
|165|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Conditions::test_ct_032_truth_11111`|PASS|8|
|166|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Dispatch::test_ct_033_type_and_identifier_decisions`|PASS|19|
|167|C|`wkpk1/test/whitebox/condition_testing/test_us01_asset_registration.py::Dispatch::test_ct_034_storage_predicates`|PASS|1|
|168|L|`wkpk1/test/whitebox/loop_testing/test_us01_asset_registration.py::Loops::test_hardware_0_hit_0`|PASS|3|
|169|L|`wkpk1/test/whitebox/loop_testing/test_us01_asset_registration.py::Loops::test_hardware_1_hit_1`|PASS|3|
|170|L|`wkpk1/test/whitebox/loop_testing/test_us01_asset_registration.py::Loops::test_hardware_2_hit_2`|PASS|3|
|171|L|`wkpk1/test/whitebox/loop_testing/test_us01_asset_registration.py::Loops::test_hardware_5_hit_0`|PASS|4|
|172|L|`wkpk1/test/whitebox/loop_testing/test_us01_asset_registration.py::Loops::test_hardware_5_hit_2`|PASS|4|
|173|L|`wkpk1/test/whitebox/loop_testing/test_us01_asset_registration.py::Loops::test_hardware_5_hit_4`|PASS|4|
|174|L|`wkpk1/test/whitebox/loop_testing/test_us01_asset_registration.py::Loops::test_hardware_5_hit_5`|PASS|3|
|175|L|`wkpk1/test/whitebox/loop_testing/test_us01_asset_registration.py::Loops::test_software_0_hit_0`|PASS|3|
|176|L|`wkpk1/test/whitebox/loop_testing/test_us01_asset_registration.py::Loops::test_software_1_hit_1`|PASS|3|
|177|L|`wkpk1/test/whitebox/loop_testing/test_us01_asset_registration.py::Loops::test_software_2_hit_2`|PASS|3|
|178|L|`wkpk1/test/whitebox/loop_testing/test_us01_asset_registration.py::Loops::test_software_5_hit_0`|PASS|4|
|179|L|`wkpk1/test/whitebox/loop_testing/test_us01_asset_registration.py::Loops::test_software_5_hit_2`|PASS|4|
|180|L|`wkpk1/test/whitebox/loop_testing/test_us01_asset_registration.py::Loops::test_software_5_hit_4`|PASS|4|
|181|L|`wkpk1/test/whitebox/loop_testing/test_us01_asset_registration.py::Loops::test_software_5_hit_5`|PASS|3|
|182|L|`wkpk1/test/whitebox/loop_testing/test_us01_asset_registration.py::MenuLoops::test_l_016_repeat_after_rejection`|PASS|19|
|183|L|`wkpk1/test/whitebox/loop_testing/test_us01_asset_registration.py::MenuLoops::test_l_017_collection_scan`|PASS|1|
|184|L|`wkpk1/test/whitebox/loop_testing/test_us01_asset_registration.py::Retry::test_l_015_repeated_collision`|PASS|2|
|185|S|`wkpk1/test/whitebox/statement_testing/test_us01_asset_registration.py::Statements::test_st_001_menu_round_trip`|PASS|6|
|186|S|`wkpk1/test/whitebox/statement_testing/test_us01_asset_registration.py::Statements::test_st_002_rejection_statements`|PASS|8|
|187|S|`wkpk1/test/whitebox/statement_testing/test_us01_asset_registration.py::Statements::test_st_003_storage_errors`|PASS|3|
|188|B|`wkpk1/test/whitebox/branch_testing/test_us01_asset_registration.py::Branches::test_br_001_invalid_dispatch`|PASS|2|
|189|B|`wkpk1/test/whitebox/branch_testing/test_us01_asset_registration.py::Branches::test_br_002_atomic_failure`|PASS|4|
|190|B|`wkpk1/test/whitebox/branch_testing/test_us01_asset_registration.py::Branches::test_br_003_null_normalisation`|PASS|1|
|191|B|`wkpk1/test/whitebox/branch_testing/test_us01_asset_registration.py::Branches::test_path_001_physical_dates`|PASS|8|
|192|B|`wkpk1/test/whitebox/branch_testing/test_us01_asset_registration.py::Branches::test_path_002_virtual_no_model`|PASS|8|
|193|B|`wkpk1/test/whitebox/branch_testing/test_us01_asset_registration.py::Branches::test_path_003_software`|PASS|8|
|194|B|`wkpk1/test/whitebox/branch_testing/test_us01_asset_registration.py::Branches::test_path_004_hardware_conflict`|PASS|3|
|195|B|`wkpk1/test/whitebox/branch_testing/test_us01_asset_registration.py::Branches::test_path_005_software_conflict`|PASS|3|
|196|B|`wkpk1/test/whitebox/branch_testing/test_us01_asset_registration.py::Branches::test_path_006_no_id`|PASS|3|
|197|B|`wkpk1/test/whitebox/branch_testing/test_us01_asset_registration.py::Branches::test_path_007_no_model`|PASS|3|
|198|B|`wkpk1/test/whitebox/branch_testing/test_us01_asset_registration.py::Edges::test_br_004_load_alternatives`|PASS|3|
|199|B|`wkpk1/test/whitebox/branch_testing/test_us01_asset_registration.py::Edges::test_br_005_retry_and_conflict`|PASS|5|
|200|B|`wkpk1/test/whitebox/branch_testing/test_us01_asset_registration.py::Edges::test_br_006_virtual_and_software`|PASS|4|
|201|B|`wkpk1/test/whitebox/branch_testing/test_us01_asset_registration.py::Edges::test_br_014_correct_invalid_purchase_inputs`|PASS|5|
|202|M|`wkpk1/test/whitebox/mutation_testing/test_us01_asset_registration.py::MutationOracles::test_m_001_require_both_physical_details`|PASS|3|
|203|M|`wkpk1/test/whitebox/mutation_testing/test_us01_asset_registration.py::MutationOracles::test_m_002_virtual_exemption`|PASS|8|
|204|M|`wkpk1/test/whitebox/mutation_testing/test_us01_asset_registration.py::MutationOracles::test_m_003_alternate_alone`|PASS|8|
|205|M|`wkpk1/test/whitebox/mutation_testing/test_us01_asset_registration.py::MutationOracles::test_m_004_inclusive_zero`|PASS|8|
|206|M|`wkpk1/test/whitebox/mutation_testing/test_us01_asset_registration.py::PersistenceMutants::test_m_005_ownership_and_uniqueness`|PASS|19|
|207|M|`wkpk1/test/whitebox/mutation_testing/test_us01_asset_registration.py::PersistenceMutants::test_m_006_missing_identifiers`|PASS|3|
|208|SE|`wkpk1/test/whitebox/symbolic_execution/test_us01_asset_registration.py::Symbolic::test_se_001_validate_and_persist`|PASS|historical|
|209|SE|`wkpk1/test/whitebox/symbolic_execution/test_us01_asset_registration.py::Symbolic::test_se_002_menu_paths`|PASS|historical|
|210|SE|`wkpk1/test/whitebox/symbolic_execution/test_us01_asset_registration.py::Symbolic::test_se_003_helper_contracts`|PASS|historical|
|211|CO|`wkpk1/test/whitebox/concolic_testing/test_us01_asset_registration.py::Concolic::test_co_001_prefix_reversal`|PASS|historical|
|212|CO|`wkpk1/test/whitebox/concolic_testing/test_us01_asset_registration.py::Concolic::test_co_002_menu_prefixes`|PASS|historical|
|213|CO|`wkpk1/test/whitebox/concolic_testing/test_us01_asset_registration.py::Concolic::test_co_003_helper_contracts`|PASS|historical|

</details>

<details><summary>Generated methods without explicit assert or raises (suffix ranges, relative to issue results)</summary>

- `MUTATION_ANALYSIS/models.asset_request/BRANCH/generated/test_asset_request.py` test_0–77,79–150,152–178,181–198,200–208,210–226,228–229,231–246,248–254,256–280,282–290,292–297,299,302–303,305–309,311–318,321,324–325,327
- `MUTATION_ANALYSIS/models.asset_request/LINE/generated/test_asset_request.py` test_0–52,54–132,134–166,168,170–191,193–204,206–231,233–253,255–261,263–318
- `MUTATION_ANALYSIS/services.asset_service/BRANCH/generated/test_asset_service.py` test_0–36,38–46,48–57,59–98,100–129,131–187,189,191–200,202–209,211,214–215,217,219–222,224–229,231–233,235–237,240,243–244,246,248,251–256,259–261,263–264,266–272,274,276–278,281,283,285,287,291–292,294–296,302–313,315–316,318–322,324–325,327–329,332,334–335,337,340–343,346–348,352–354,357–358,360–363,366–368,370–371,373–377,381–385,387–392,394,396–397,399–401,403–405,407,409–412,415–419,422,424–428
- `MUTATION_ANALYSIS/terminal.asset_manager/BRANCH/generated/test_asset_manager.py` test_0–546
- `NONE/models.asset_request/BRANCH/generated/test_asset_request.py` test_0–151,153–247,249–448
- `NONE/models.asset_request/LINE/generated/test_asset_request.py` test_0–154,156–416
- `NONE/services.asset_service/BRANCH/generated/test_asset_service.py` test_0–199,201,204–205,207,209–212,214–219,221–223,225–227,229,231,234–235,237,239,242–247,250–252,254–255,257–263,265,267–269,272,274,276,278,282–283,285–287,290,293–304,306–307,309–313,315–316,318–320,323,325–326,328,331–334,337–339,343–345,348–349,351–354,357–359,361–362,364–368,372–376,378–383,385–388,390–392,394–396,398,400–403
- `NONE/services.asset_service/LINE/generated/test_asset_service.py` test_0–207,209,212–213,215,217–220,222–227,229–231,233–235,237,239,242–243,245,247,250–255,258–260,262–263,265–271,273,275–277,280,282,284,286,290–291,293–295,298,301–312,314–315,317–321,323–324,326–328,331,333–334,336,339–342,345–347,351–353,356–357,359–362,365–367,369–370,372–376,380–384,386–391,393–396,398–400,402–404,406,408–411,414–418,421
- `NONE/terminal.asset_manager/BRANCH/generated/test_asset_manager.py` test_0–524
- `NONE/terminal.asset_manager/LINE/generated/test_asset_manager.py` test_0–581
- `bounded/MUTATION_ANALYSIS/services.asset_service/BRANCH/generated/test_asset_service.py` test_0–20,22,25–26,28
- `bounded/MUTATION_ANALYSIS/services.asset_service/LINE/generated/test_asset_service.py` test_0–21,23,26–27,29
- `bounded/NONE/services.asset_service/BRANCH/generated/test_asset_service.py` test_0–21,23,26–27,29
- `bounded/NONE/services.asset_service/LINE/generated/test_asset_service.py` test_0–21,23,26–27,29
- `generation-20261215-123049-176828/MUTATION_ANALYSIS/models.asset_request/BRANCH/generated/test_asset_request.py` test_0–8
- `generation-20261215-123049-176828/MUTATION_ANALYSIS/models.asset_request/LINE/generated/test_asset_request.py` test_0–12
- `generation-20261215-123049-176828/MUTATION_ANALYSIS/terminal.asset_manager/BRANCH/generated/test_asset_manager.py` test_0–29
- `generation-20261215-123049-176828/MUTATION_ANALYSIS/terminal.asset_manager/LINE/generated/test_asset_manager.py` test_0–29
- `generation-20261215-123049-176828/NONE/models.asset_request/BRANCH/generated/test_asset_request.py` test_0–16
- `generation-20261215-123049-176828/NONE/models.asset_request/LINE/generated/test_asset_request.py` test_0
- `generation-20261215-123049-176828/NONE/terminal.asset_manager/BRANCH/generated/test_asset_manager.py` test_0–29
- `generation-20261215-123049-176828/NONE/terminal.asset_manager/LINE/generated/test_asset_manager.py` test_0–29
- `generation-20261215-123625-817772/MUTATION_ANALYSIS/models.asset_request/BRANCH/generated/test_asset_request.py` test_0–28
- `generation-20261215-123625-817772/MUTATION_ANALYSIS/models.asset_request/LINE/generated/test_asset_request.py` test_0–28
- `generation-20261215-123625-817772/MUTATION_ANALYSIS/services.asset_service/BRANCH/generated/test_asset_service.py` test_0–21,23,26–27,29
- `generation-20261215-123625-817772/MUTATION_ANALYSIS/services.asset_service/LINE/generated/test_asset_service.py` test_0–21,23,26–27,29
- `generation-20261215-123625-817772/MUTATION_ANALYSIS/terminal.asset_manager/BRANCH/generated/test_asset_manager.py` test_0–29
- `generation-20261215-123625-817772/MUTATION_ANALYSIS/terminal.asset_manager/LINE/generated/test_asset_manager.py` test_0–29
- `generation-20261215-123625-817772/NONE/models.asset_request/BRANCH/generated/test_asset_request.py` test_0–28
- `generation-20261215-123625-817772/NONE/models.asset_request/LINE/generated/test_asset_request.py` test_0–28
- `generation-20261215-123625-817772/NONE/services.asset_service/BRANCH/generated/test_asset_service.py` test_0–21,23,26–27,29
- `generation-20261215-123625-817772/NONE/services.asset_service/LINE/generated/test_asset_service.py` test_0–21,23,26–27,29
- `generation-20261215-123625-817772/NONE/terminal.asset_manager/BRANCH/generated/test_asset_manager.py` test_0–29
- `generation-20261215-123625-817772/NONE/terminal.asset_manager/LINE/generated/test_asset_manager.py` test_0–29
- `generation-20261215-124019-945207/NONE/terminal.asset_manager/BRANCH/generated/test_asset_manager.py` test_0–29
- `generation-20261215-124034-913493/NONE/models.asset_request/BRANCH/generated/test_asset_request.py` test_0–27
- `generation-20261215-124034-913493/NONE/services.asset_service/BRANCH/generated/test_asset_service.py` test_0–21,23,26–27,29
- `generation-20261215-124034-913493/NONE/terminal.asset_manager/BRANCH/generated/test_asset_manager.py` test_0–29
- `generation-20261215-124047-874394/NONE/models.asset_request/BRANCH/generated/test_asset_request.py` test_0–28
- `generation-20261215-124047-874394/NONE/services.asset_service/BRANCH/generated/test_asset_service.py` test_0–21,23,26–27,29
- `generation-20261215-124047-874394/NONE/terminal.asset_manager/BRANCH/generated/test_asset_manager.py` test_0–29
- `generation-20261215-124057-328886/NONE/models.asset_request/BRANCH/generated/test_asset_request.py` test_0–29
- `generation-20261215-124057-328886/NONE/services.asset_service/BRANCH/generated/test_asset_service.py` test_0–21,23,26–27,29
- `generation-20261215-124057-328886/NONE/terminal.asset_manager/BRANCH/generated/test_asset_manager.py` test_0–29
- `generation-20261215-124109-024226/MUTATION_ANALYSIS/models.asset_request/BRANCH/generated/test_asset_request.py` test_0–29
- `generation-20261215-124109-024226/MUTATION_ANALYSIS/models.asset_request/LINE/generated/test_asset_request.py` test_0–29
- `generation-20261215-124109-024226/MUTATION_ANALYSIS/services.asset_service/BRANCH/generated/test_asset_service.py` test_0–21,23,26–27,29
- `generation-20261215-124109-024226/MUTATION_ANALYSIS/services.asset_service/LINE/generated/test_asset_service.py` test_0–21,23,26–27,29
- `generation-20261215-124109-024226/MUTATION_ANALYSIS/terminal.asset_manager/BRANCH/generated/test_asset_manager.py` test_0–29
- `generation-20261215-124109-024226/MUTATION_ANALYSIS/terminal.asset_manager/LINE/generated/test_asset_manager.py` test_0–29
- `generation-20261215-124109-024226/NONE/models.asset_request/BRANCH/generated/test_asset_request.py` test_0–29
- `generation-20261215-124109-024226/NONE/models.asset_request/LINE/generated/test_asset_request.py` test_0–29
- `generation-20261215-124109-024226/NONE/services.asset_service/BRANCH/generated/test_asset_service.py` test_0–21,23,26–27,29
- `generation-20261215-124109-024226/NONE/services.asset_service/LINE/generated/test_asset_service.py` test_0–21,23,26–27,29
- `generation-20261215-124109-024226/NONE/terminal.asset_manager/BRANCH/generated/test_asset_manager.py` test_0–29
- `generation-20261215-124109-024226/NONE/terminal.asset_manager/LINE/generated/test_asset_manager.py` test_0–29

</details>

## #4 Search

27 functions. Current tests 77 passed, 0 failed, 0 not run.

**No current assertion-backed execution (0)** None.

- Combined current execution across 27 functions, statements 173/190 (91.1%), branches 81/92 (88.0%).
- search.tsl 15 frames, input/number checks OK, 15 numbered links
- Loop suite executed named sizes [0, 1, 2, 3]. Verify each loop's observed trip counts.
- SE recorded trace checks {'models': 20, 'non-identical representations to review': 0}. Check solver scope, path completeness and replay against current sources.
- SE stale or unverifiable evidence. Source hashes or matching discovery missing.
- CO recorded trace checks {'observed': 20, 'prefix reversals': 61}. Check solver scope, path completeness and replay against current sources.
- CO stale or unverifiable evidence. Source hashes or matching discovery missing.
- Missing numbered evidence 2–15. Presence does not verify contents.
- Pynguin RANDOM stats 8, generated methods 240, no explicit assert/raises 184, logs with passes 8, logs with failures or xfails 8. Mutation runs 4, logged mutant kills 2. Manual kills with detector names 8 (separate). Replay CSV missing. JUnit outcomes {'passed': 92, 'skipped': 148}. No verified current per-function tool links.
- Black-box measured mean over 4 techniques, statements !67.9%, branches !62.2%.
- White-box measured mean over 5 techniques, statements !83.5%, branches !78.5%.

|Method|Run|Evidence|Pass/fail/not run|Functions measured|Statements|Branches|
|---|---|---|---|---|---|---|
|EP|20261216-001046-152642|current|24/0/0|27/27|!77.4%|!75.0%|
|BV|20261216-001046-152642|current|16/0/0|27/27|!57.4%|!46.7%|
|CP|20261216-001046-152642|current|15/0/0|27/27|!57.4%|!52.2%|
|R|20261216-001046-152642|current|2/0/0|27/27|!79.5%|!75.0%|
|C|20261216-001046-152642|current|3/0/0|27/27|!82.1%|!78.3%|
|L|20261216-001046-152642|current|6/0/0|27/27|!80.5%|!72.8%|
|S|20261216-001046-152642|current|3/0/0|27/27|!82.1%|!77.2%|
|B|20261216-001046-152642|current|5/0/0|27/27|90.0%|85.9%|
|M|20261216-001046-152642|current|3/0/0|27/27|!82.6%|!78.3%|
|SE|20261215-133033-506970|historical|2/0/0|13/27|100.0%|100.0%|
|CO|20261215-133033-506970|historical|2/0/0|13/27|100.0%|100.0%|

### Function gaps

|Production file|Function|Combined|EP|BV|CP|R|C|L|S|B|M|SE|CO|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|`routes/asset.py`|`get_asset_by_id`|4/4·2/2|~ 4/4·2/2 [1]|M !0/4·!0/2|M !0/4·!0/2|~ 4/4·2/2 [57]|~ 4/4·2/2 [60]|– 4/4·2/2 [65]|P 4/4·2/2 [67]|P 4/4·2/2 [73]|~ 4/4·2/2 [76]|~ 4/4·2/2|~ 4/4·2/2|
|`routes/asset.py`|`get_assets`|5/5·—|~ 5/5·— [2–6,8–23]|~ 5/5·— [26–30,33–38,40]|~ 5/5·— [41,44–55]|~ 5/5·— [56]|– 5/5·— [58–59]|– 5/5·— [61–64]|P 5/5·— [69]|– 5/5·— [70]|~ 5/5·— [75,77]|~ 5/5·—|~ 5/5·—|
|`services/asset_service.py`|`get_asset`|6/6·4/4|~ 6/6·4/4 [1]|M !0/6·!0/4|M !0/6·!0/4|~ 6/6·4/4 [57]|~ 6/6·4/4 [60]|– 6/6·4/4 [65–66]|P 6/6·4/4 [67]|P 6/6·4/4 [71,73]|~ 6/6·4/4 [76]|~ 6/6·4/4|~ 6/6·4/4|
|`services/asset_service.py`|`list_assets`|7/7·4/4|~ !5/7·!2/4 [2–6,8–23]|~ !5/7·!2/4 [26–30,33–40]|~ !5/7·!2/4 [41,44–55]|~ !5/7·!2/4 [56–57]|~ 7/7·4/4 [58–60]|~ !5/7·!2/4 [61–65]|P 7/7·4/4 [67,69]|P 7/7·4/4 [70,72,74]|~ 7/7·4/4 [75–77]|~ 7/7·4/4|~ 7/7·4/4|
|`services/asset_service.py`|`search_assets`|22/22·18/18|~ 22/22·18/18 [2–6,8–23]|~ !13/22·!9/18 [26–30,33–40]|~ !15/22·!11/18 [41,44–55]|~ 22/22·18/18 [56]|~ 22/22·18/18 [58–60]|~ 19/22·!15/18 [61–66]|P 22/22·18/18 [67,69]|P 22/22·18/18 [70,74]|~ 22/22·18/18 [75–77]|~ 22/22·18/18 [78]|~ 22/22·18/18 [80]|
|`services/asset_service.py`|`search_assets.contains`|1/1·—|~ 1/1·— [3–6,8,11–12,14–23]|~ 1/1·— [26–30,33–40]|~ 1/1·— [44–55]|~ 1/1·— [56]|~ 1/1·— [58–60]|– 1/1·— [62–66]|P 1/1·— [67,69]|~ 1/1·— [70,74]|~ 1/1·— [75–77]|~ 1/1·—|~ 1/1·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.__init__`|2/2·—|M !0/2·—|M !0/2·—|M !0/2·—|M !0/2·—|– !0/2·—|– !0/2·—|M !0/2·—|– 2/2·— [74]|M !0/2·—|~ 2/2·—|~ 2/2·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.list_assets`|1/1·—|M !0/1·—|~ 1/1·— [40]|M !0/1·—|~ 1/1·— [57]|– 1/1·— [60]|– 1/1·— [61–64]|P 1/1·— [67]|– 1/1·— [72]|~ 1/1·— [77]|~ 1/1·—|~ 1/1·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.run`|1/1·—|~ 1/1·— [1–6,8–23]|~ 1/1·— [26–30,33–40]|~ 1/1·— [41,44–55]|~ 1/1·— [56–57]|– 1/1·— [58–60]|– 1/1·— [61–65]|P 1/1·— [67,69]|– 1/1·— [70–74]|~ 1/1·— [75–77]|~ 1/1·—|~ 1/1·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.search_assets`|6/6·2/2|~ !5/6·!1/2 [2–6,8–23]|~ 6/6·2/2 [26–30,33–40]|~ 6/6·2/2 [41,44–55]|~ 6/6·2/2 [56]|~ !5/6·!1/2 [58–60]|– !5/6·!1/2 [61–65]|~ !5/6·!1/2 [69]|~ !5/6·!1/2 [70,74]|~ 6/6·2/2 [75–77]|~ 4/4·—|~ 4/4·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.view_asset`|5/5·2/2|~ 5/5·2/2 [1]|M !0/5·!0/2|M !0/5·!0/2|~ 5/5·2/2 [57]|~ 5/5·2/2 [60]|– 5/5·2/2 [65]|P 5/5·2/2 [67]|P 5/5·2/2 [71,73]|~ 5/5·2/2 [76]|~ 5/5·2/2 [79]|~ 5/5·2/2 [81]|
|`terminal/asset_manager.py`|`all_assets`|3/3·—|M !0/3·—|~ 3/3·— [40]|M !0/3·—|~ 3/3·— [57]|– 3/3·— [60]|~ 3/3·— [61–64]|P 3/3·— [67]|~ 3/3·— [72]|~ 3/3·— [77]|~ 3/3·—|~ 3/3·—|
|`terminal/asset_manager.py`|`page_size`|4/4·2/2|~ !3/4·!1/2 [2–6,8–23]|~ 4/4·2/2 [26–30,33–40]|~ !3/4·!1/2 [41,44–55]|~ !3/4·!1/2 [56]|~ 4/4·2/2 [58–60]|– 4/4·2/2 [61–65]|P 4/4·2/2 [69]|P 4/4·2/2 [70,74]|~ 4/4·2/2 [75–77]|~ 4/4·2/2|~ 4/4·2/2|
|`terminal/ui.py`|`_cell`|!7/9·!4/6|~ !7/9·!4/6 [1,3–6,8,11–12,14–19,21]|~ !6/9·!3/6 [26–30,33–35,38–40]|~ !6/9·!3/6 [44–50,52,54]|~ !7/9·!4/6 [56–57]|~ !7/9·!4/6 [58–60]|~ !7/9·!4/6 [62–65]|~ !7/9·!4/6 [67,69]|~ !7/9·!4/6 [70–74]|~ !7/9·!4/6 [75–77]|M|M|
|`terminal/ui.py`|`_interactive`|1/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|M !0/1·—|– !0/1·—|M !0/1·—|~ 1/1·— [74]|M !0/1·—|M|M|
|`terminal/ui.py`|`ask`|18/18·10/10|~ !13/18·!8/10 [1–6,8–23]|~ !14/18·!7/10 [26–30,33–40]|~ !12/18·!7/10 [41,44–55]|~ !12/18·!7/10 [56–57]|~ !15/18·!8/10 [58–60]|~ 16/18·9/10 [61–65]|~ !15/18·!8/10 [67,69]|P 18/18·10/10 [70–71,73–74]|~ !15/18·!8/10 [75–77]|M|M|
|`terminal/ui.py`|`ask_choice`|5/5·2/2|~ 5/5·2/2 [2–6,8–23]|~ 5/5·2/2 [26–30,33–40]|~ 5/5·2/2 [41,44–55]|~ 5/5·2/2 [56]|– 5/5·2/2 [58–60]|~ 5/5·2/2 [61–65]|P 5/5·2/2 [69]|P 5/5·2/2 [70,74]|~ 5/5·2/2 [75–77]|M|M|
|`terminal/ui.py`|`ask_choice.pick`|6/6·6/6|~ !4/6·!4/6 [5–6,21,23]|M !0/6·!0/6|~ !4/6·!4/6 [48–55]|~ !4/6·!4/6 [56]|~ !4/6·!4/6 [58]|~ !4/6·!3/6 [65]|~ !4/6·!3/6 [69]|P 6/6·6/6 [70,74]|~ !4/6·!3/6 [75]|M|M|
|`terminal/ui.py`|`ask_int`|2/2·—|~ 2/2·— [2–6,8–23]|~ 2/2·— [26–30,33–40]|~ 2/2·— [41,44–55]|~ 2/2·— [56]|– 2/2·— [58–60]|– 2/2·— [61–65]|P 2/2·— [69]|– 2/2·— [70,74]|~ 2/2·— [75–77]|M|M|
|`terminal/ui.py`|`ask_int.parse`|7/7·2/2|~ !4/7·!1/2 [2–6,8–23]|~ !5/7·2/2 [26–30,33–40]|~ !4/7·!1/2 [41,44–55]|~ !4/7·!1/2 [56]|~ !4/7·!1/2 [58–60]|– !4/7·!1/2 [61–65]|~ !4/7·!1/2 [69]|~ 6/7·!1/2 [70,74]|~ !4/7·!1/2 [75–77]|M|M|
|`terminal/ui.py`|`describe_error`|!3/9·!1/4|~ !3/9·!1/4 [1]|M !0/9·!0/4|M !0/9·!0/4|~ !3/9·!1/4 [57]|~ !3/9·!1/4 [60]|~ !3/9·!1/4 [65]|~ !3/9·!1/4 [67]|~ !3/9·!1/4 [71,73]|~ !3/9·!1/4 [76]|M|M|
|`terminal/ui.py`|`details`|!8/11·!4/8|~ !8/11·!4/8 [1]|M !0/11·!0/8|M !0/11·!0/8|~ !8/11·!4/8 [57]|~ !8/11·!4/8 [60]|~ !8/11·!4/8 [65]|~ !8/11·!4/8 [67]|~ !8/11·!4/8 [71,73]|~ !8/11·!4/8 [76]|M|M|
|`terminal/ui.py`|`out`|1/1·—|~ 1/1·— [1–6,8–23]|~ 1/1·— [26–30,33–40]|~ 1/1·— [41,44–55]|~ 1/1·— [56–57]|– 1/1·— [58–60]|– 1/1·— [61–65]|P 1/1·— [67,69]|– 1/1·— [70–74]|~ 1/1·— [75–77]|M|M|
|`terminal/ui.py`|`raw`|!5/7·2/2|~ !4/7·!1/2 [1–6,8–23]|~ !4/7·!1/2 [26–30,33–40]|~ !4/7·!1/2 [41,44–55]|~ !4/7·!1/2 [56–57]|~ !4/7·!1/2 [58–60]|– !4/7·!1/2 [61–65]|~ !4/7·!1/2 [67,69]|P !5/7·2/2 [70–74]|~ !4/7·!1/2 [75–77]|M|M|
|`terminal/ui.py`|`run_action`|!7/10·—|~ !6/10·— [1–6,8–23]|~ !2/10·— [26–30,33–40]|~ !2/10·— [41,44–55]|~ !6/10·— [56–57]|– !6/10·— [58–60]|– !7/10·— [61–65]|~ !6/10·— [67,69]|~ !7/10·— [70–74]|~ !6/10·— [75–77]|M|M|
|`terminal/ui.py`|`run_menu`|22/23·!10/12|~ !19/23·!8/12 [1–6,8–23]|~ !19/23·!8/12 [26–30,33–40]|~ !19/23·!8/12 [41,44–55]|~ !19/23·!8/12 [56–57]|~ !19/23·!8/12 [58–60]|~ !19/23·!8/12 [61–65]|~ !19/23·!8/12 [67,69]|~ 22/23·!10/12 [70–74]|~ !19/23·!8/12 [75–77]|M|M|
|`terminal/ui.py`|`table`|14/14·6/6|~ 14/14·6/6 [2–6,8–23]|~ 12/14·!5/6 [26–30,33–35,38–40]|~ 14/14·6/6 [41,44–50,52,54]|~ 14/14·6/6 [56–57]|~ 14/14·6/6 [58–60]|~ 14/14·6/6 [61–65]|P 14/14·6/6 [67,69]|P 14/14·6/6 [70,72,74]|~ 14/14·6/6 [75–77]|M|M|

<details><summary>Case index and execution records</summary>

|ID|Method|Test file and node|Execution|Oracle lines|
|---|---|---|---|---|
|1|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us03_asset_search.py::Partition::test_detail_classes`|PASS|13|
|2|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us03_asset_search.py::Partition::test_ep_001_empty`|PASS|12|
|3|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us03_asset_search.py::Partition::test_ep_002_one`|PASS|12|
|4|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us03_asset_search.py::Partition::test_ep_003_unfiltered`|PASS|12|
|5|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us03_asset_search.py::Partition::test_ep_004_hardware`|PASS|12|
|6|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us03_asset_search.py::Partition::test_ep_005_software`|PASS|12|
|7|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us03_asset_search.py::Partition::test_ep_006_category_case`|PASS|2|
|8|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us03_asset_search.py::Partition::test_ep_007_exact_id`|PASS|12|
|9|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us03_asset_search.py::Partition::test_ep_008_partial_id`|PASS|12|
|10|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us03_asset_search.py::Partition::test_ep_009_id_case`|PASS|12|
|11|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us03_asset_search.py::Partition::test_ep_010_identifier_text`|PASS|12|
|12|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us03_asset_search.py::Partition::test_ep_011_status_exact`|PASS|12|
|13|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us03_asset_search.py::Partition::test_ep_012_status_prefix`|PASS|12|
|14|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us03_asset_search.py::Partition::test_ep_013_location`|PASS|12|
|15|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us03_asset_search.py::Partition::test_ep_014_manufacturer`|PASS|12|
|16|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us03_asset_search.py::Partition::test_ep_015_model`|PASS|12|
|17|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us03_asset_search.py::Partition::test_ep_016_product`|PASS|12|
|18|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us03_asset_search.py::Partition::test_ep_017_serial`|PASS|12|
|19|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us03_asset_search.py::Partition::test_ep_018_installation`|PASS|12|
|20|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us03_asset_search.py::Partition::test_ep_019_private_text`|PASS|12|
|21|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us03_asset_search.py::Partition::test_ep_020_intersection`|PASS|12|
|22|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us03_asset_search.py::Partition::test_ep_021_conflict`|PASS|12|
|23|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us03_asset_search.py::Partition::test_ep_022_software_model`|PASS|12|
|24|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us03_asset_search.py::Partition::test_explicit_empty`|PASS|2|
|25|BV|`wkpk1/test/blackbox/boundary_value/test_us03_asset_search.py::Boundaries::test_bv_001_limit_0`|PASS|2|
|26|BV|`wkpk1/test/blackbox/boundary_value/test_us03_asset_search.py::Boundaries::test_bv_002_limit_1`|PASS|12|
|27|BV|`wkpk1/test/blackbox/boundary_value/test_us03_asset_search.py::Boundaries::test_bv_003_limit_2`|PASS|12|
|28|BV|`wkpk1/test/blackbox/boundary_value/test_us03_asset_search.py::Boundaries::test_bv_004_limit_50`|PASS|12|
|29|BV|`wkpk1/test/blackbox/boundary_value/test_us03_asset_search.py::Boundaries::test_bv_005_limit_99`|PASS|12|
|30|BV|`wkpk1/test/blackbox/boundary_value/test_us03_asset_search.py::Boundaries::test_bv_006_limit_100`|PASS|12|
|31|BV|`wkpk1/test/blackbox/boundary_value/test_us03_asset_search.py::Boundaries::test_bv_007_limit_101`|PASS|2|
|32|BV|`wkpk1/test/blackbox/boundary_value/test_us03_asset_search.py::Boundaries::test_bv_008_negative`|PASS|2|
|33|BV|`wkpk1/test/blackbox/boundary_value/test_us03_asset_search.py::Boundaries::test_bv_009_offset_0`|PASS|12|
|34|BV|`wkpk1/test/blackbox/boundary_value/test_us03_asset_search.py::Boundaries::test_bv_010_offset_1`|PASS|12|
|35|BV|`wkpk1/test/blackbox/boundary_value/test_us03_asset_search.py::Boundaries::test_bv_011_offset_2`|PASS|12|
|36|BV|`wkpk1/test/blackbox/boundary_value/test_us03_asset_search.py::Boundaries::test_bv_012_offset_3`|PASS|12|
|37|BV|`wkpk1/test/blackbox/boundary_value/test_us03_asset_search.py::Boundaries::test_bv_013_offset_4`|PASS|12|
|38|BV|`wkpk1/test/blackbox/boundary_value/test_us03_asset_search.py::Boundaries::test_maximum_page`|PASS|12|
|39|BV|`wkpk1/test/blackbox/boundary_value/test_us03_asset_search.py::Boundaries::test_prompt_retry`|PASS|9|
|40|BV|`wkpk1/test/blackbox/boundary_value/test_us03_asset_search.py::Boundaries::test_unbounded_listing`|PASS|15|
|41|CP|`wkpk1/test/blackbox/category_partition/test_us03_asset_search.py::Frames::test_cp_001_frame_1`|PASS|12|
|42|CP|`wkpk1/test/blackbox/category_partition/test_us03_asset_search.py::Frames::test_cp_002_frame_2`|PASS|2|
|43|CP|`wkpk1/test/blackbox/category_partition/test_us03_asset_search.py::Frames::test_cp_003_frame_3`|PASS|2|
|44|CP|`wkpk1/test/blackbox/category_partition/test_us03_asset_search.py::Frames::test_cp_004_frame_4`|PASS|12|
|45|CP|`wkpk1/test/blackbox/category_partition/test_us03_asset_search.py::Frames::test_cp_005_frame_5`|PASS|12|
|46|CP|`wkpk1/test/blackbox/category_partition/test_us03_asset_search.py::Frames::test_cp_006_frame_6`|PASS|12|
|47|CP|`wkpk1/test/blackbox/category_partition/test_us03_asset_search.py::Frames::test_cp_007_frame_7`|PASS|12|
|48|CP|`wkpk1/test/blackbox/category_partition/test_us03_asset_search.py::Frames::test_cp_008_frame_8`|PASS|12|
|49|CP|`wkpk1/test/blackbox/category_partition/test_us03_asset_search.py::Frames::test_cp_009_frame_9`|PASS|12|
|50|CP|`wkpk1/test/blackbox/category_partition/test_us03_asset_search.py::Frames::test_cp_010_frame_10`|PASS|12|
|51|CP|`wkpk1/test/blackbox/category_partition/test_us03_asset_search.py::Frames::test_cp_011_frame_11`|PASS|12|
|52|CP|`wkpk1/test/blackbox/category_partition/test_us03_asset_search.py::Frames::test_cp_012_frame_12`|PASS|12|
|53|CP|`wkpk1/test/blackbox/category_partition/test_us03_asset_search.py::Frames::test_cp_013_frame_13`|PASS|12|
|54|CP|`wkpk1/test/blackbox/category_partition/test_us03_asset_search.py::Frames::test_cp_014_frame_14`|PASS|12|
|55|CP|`wkpk1/test/blackbox/category_partition/test_us03_asset_search.py::Frames::test_cp_015_frame_15`|PASS|12|
|56|R|`wkpk1/test/blackbox/random_testing/test_us03_asset_search.py::RandomSearch::test_generated_filter_subsets`|PASS|12|
|57|R|`wkpk1/test/blackbox/random_testing/test_us03_asset_search.py::RandomSearch::test_shuffled_detail_requests`|PASS|13|
|58|C|`wkpk1/test/whitebox/condition_testing/test_us03_asset_search.py::Conditions::test_conjunctive_rejections`|PASS|12|
|59|C|`wkpk1/test/whitebox/condition_testing/test_us03_asset_search.py::Conditions::test_hardware_guards`|PASS|13|
|60|C|`wkpk1/test/whitebox/condition_testing/test_us03_asset_search.py::Conditions::test_id_and_range_conditions`|PASS|13|
|61|L|`wkpk1/test/whitebox/loop_testing/test_us03_asset_search.py::Loops::test_visit_0_records`|PASS|15|
|62|L|`wkpk1/test/whitebox/loop_testing/test_us03_asset_search.py::Loops::test_visit_1_records`|PASS|15|
|63|L|`wkpk1/test/whitebox/loop_testing/test_us03_asset_search.py::Loops::test_visit_2_records`|PASS|15|
|64|L|`wkpk1/test/whitebox/loop_testing/test_us03_asset_search.py::Loops::test_visit_3_records`|PASS|15|
|65|L|`wkpk1/test/whitebox/loop_testing/test_us03_asset_search.py::ShortCircuit::test_menu_reentry`|PASS|16|
|66|L|`wkpk1/test/whitebox/loop_testing/test_us03_asset_search.py::ShortCircuit::test_nested_field_loop`|PASS|4|
|67|S|`wkpk1/test/whitebox/statement_testing/test_us03_asset_search.py::Statements::test_projection_and_copies`|PASS|16|
|68|S|`wkpk1/test/whitebox/statement_testing/test_us03_asset_search.py::Statements::test_public_contract`|PASS|4|
|69|S|`wkpk1/test/whitebox/statement_testing/test_us03_asset_search.py::Statements::test_rejection_statements`|PASS|13|
|70|B|`wkpk1/test/whitebox/branch_testing/test_us03_asset_search.py::Branches::test_alternative_paths`|PASS|13|
|71|B|`wkpk1/test/whitebox/branch_testing/test_us03_asset_search.py::Branches::test_cancel_detail_and_recover`|PASS|10|
|72|B|`wkpk1/test/whitebox/branch_testing/test_us03_asset_search.py::Branches::test_collection_dispatch`|PASS|9|
|73|B|`wkpk1/test/whitebox/branch_testing/test_us03_asset_search.py::Branches::test_lookup_exits`|PASS|12|
|74|B|`wkpk1/test/whitebox/branch_testing/test_us03_asset_search.py::Branches::test_retry_filters_and_exit`|PASS|6|
|75|M|`wkpk1/test/whitebox/mutation_testing/test_us03_asset_search.py::Sensitivity::test_changed_predicates`|PASS|12|
|76|M|`wkpk1/test/whitebox/mutation_testing/test_us03_asset_search.py::Sensitivity::test_lookup_and_limit_guards`|PASS|15|
|77|M|`wkpk1/test/whitebox/mutation_testing/test_us03_asset_search.py::Sensitivity::test_slice_arithmetic`|PASS|15|
|78|SE|`wkpk1/test/whitebox/symbolic_execution/test_us03_asset_search.py::SearchPaths::test_first_rejection`|PASS|historical|
|79|SE|`wkpk1/test/whitebox/symbolic_execution/test_us03_asset_search.py::SearchPaths::test_inventory_paths`|PASS|historical|
|80|CO|`wkpk1/test/whitebox/concolic_testing/test_us03_asset_search.py::SearchPaths::test_first_rejection`|PASS|historical|
|81|CO|`wkpk1/test/whitebox/concolic_testing/test_us03_asset_search.py::SearchPaths::test_inventory_paths`|PASS|historical|

</details>

<details><summary>Generated methods without explicit assert or raises (suffix ranges, relative to issue results)</summary>

- `generation-20261215-132539-191795/MUTATION_ANALYSIS/services.asset_service/BRANCH/generated/test_asset_service.py` test_0–19,21,23–27,29
- `generation-20261215-132539-191795/MUTATION_ANALYSIS/services.asset_service/LINE/generated/test_asset_service.py` test_0–19,21,23–27,29
- `generation-20261215-132539-191795/MUTATION_ANALYSIS/terminal.asset_manager/BRANCH/generated/test_asset_manager.py` test_3,7–9,14,16,20,25
- `generation-20261215-132539-191795/MUTATION_ANALYSIS/terminal.asset_manager/LINE/generated/test_asset_manager.py` test_3,7–9,14,16,20,25
- `generation-20261215-132539-191795/NONE/services.asset_service/BRANCH/generated/test_asset_service.py` test_0–19,21,23–27,29
- `generation-20261215-132539-191795/NONE/services.asset_service/LINE/generated/test_asset_service.py` test_0–19,21,23–27,29
- `generation-20261215-132539-191795/NONE/terminal.asset_manager/BRANCH/generated/test_asset_manager.py` test_0–29
- `generation-20261215-132539-191795/NONE/terminal.asset_manager/LINE/generated/test_asset_manager.py` test_0–29

</details>

## #5 Allocation

37 functions. Current tests 17 passed, 0 failed, 0 not run.

**No current assertion-backed execution (0)** None.

- Combined current execution across 37 functions, statements 270/282 (95.7%), branches 100/110 (90.9%).
- No TSL input/output pair found
- SE recorded trace checks missing. Check solver scope, path completeness and replay against current sources.
- CO recorded trace checks missing. Check solver scope, path completeness and replay against current sources.
- Missing numbered evidence 1–15. Presence does not verify contents.
- No Pynguin run or replay evidence found.
- Black-box measured mean over 1 techniques, statements !73.4%, branches !68.2%.
- White-box measured mean over 3 techniques, statements !43.7%, branches !34.5%.

|Method|Run|Evidence|Pass/fail/not run|Functions measured|Statements|Branches|
|---|---|---|---|---|---|---|
|EP|20261216-001058-093481|current|3/0/0|37/37|!73.4%|!68.2%|
|C|20261216-001058-093481|current|2/0/0|37/37|!31.2%|!26.4%|
|S|20261216-001058-093481|current|4/0/0|37/37|!79.4%|!64.5%|
|B|20261216-001058-093481|current|8/0/0|37/37|!20.6%|!12.7%|

### Function gaps

|Production file|Function|Combined|EP|BV|CP|R|C|L|S|B|M|SE|CO|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|`database/db_json.py`|`_empty_db`|1/1·—|M !0/1·—|M|M|M|– !0/1·—|M|P 1/1·— [6]|M !0/1·—|M|M|M|
|`database/db_json.py`|`load_db`|18/18·8/8|~ !12/18·!5/8 [3]|M|M|M|~ !12/18·!5/8 [4–5]|M|P 18/18·8/8 [6,8–9]|M !0/18·!0/8|M|M|M|
|`database/db_json.py`|`save_db`|11/11·—|~ 11/11·— [1–3]|M|M|M|– 11/11·— [5]|–|P 11/11·— [6–9]|~ 11/11·— [10,13–14]|M|M|M|
|`database/db_json.py`|`transaction`|9/9·—|~ !5/9·— [3]|M|M|M|– !0/9·—|–|P 9/9·— [7–9]|M !0/9·—|M|M|M|
|`database/seed.py`|`_seed_users`|4/4·4/4|~ !3/4·!3/4 [3]|M|M|M|M !0/4·!0/4|M|P 4/4·4/4 [8]|M !0/4·!0/4|M|M|M|
|`database/seed.py`|`seed`|7/7·2/2|~ 7/7·2/2 [3]|M|M|M|M !0/7·!0/2|M|P 7/7·2/2 [8]|M !0/7·!0/2|M|M|M|
|`models/asset_request.py`|`AssetAssignmentRequest.validate_assignment_dates`|4/4·2/2|~ 4/4·2/2 [1–3]|~ [2–3]|M|M|~ !3/4·!1/2 [4–5]|–|P 4/4·2/2 [9]|~ !3/4·!1/2 [10–17]|M|M|M|
|`models/asset_schema.py`|`AssetAssignment.to_dict`|1/1·—|~ 1/1·— [1,3]|M|M|M|– 1/1·— [5]|–|P 1/1·— [9]|– 1/1·— [10,12–14]|M|M|M|
|`routes/asset.py`|`create_asset_assignment`|8/8·—|~ !6/8·— [1–2]|M|M|M|– !6/8·— [4–5]|–|M !0/8·—|M !0/8·—|M|M|M|
|`routes/asset.py`|`get_asset_assignment`|4/4·—|~ 4/4·— [2–3]|M|M|M|– 4/4·— [5]|–|M !0/4·—|M !0/4·—|M|M|M|
|`routes/asset.py`|`get_current_asset_manager`|9/9·6/6|M !0/9·!0/6|M|M|M|~ 9/9·6/6 [4–5]|–|M !0/9·!0/6|M !0/9·!0/6|M|M|M|
|`services/asset_service.py`|`assign_asset`|39/39·12/12|~ !29/39·!10/12 [1–3]|M|M|M|~ !26/39·!7/12 [4–5,15–17]|–|~ !32/39·!6/12 [9]|~ 35/39·!8/12 [10–17]|M|M|M|
|`services/asset_service.py`|`find_active_assignment`|4/4·4/4|~ 4/4·4/4 [1–3]|M|M|M|~ 4/4·!3/4 [4–5]|M|~ !2/4·!1/4 [7,9]|~ 4/4·!3/4 [10,12–15]|M|M|M|
|`services/asset_service.py`|`find_assignment_asset`|5/5·4/4|~ 5/5·4/4 [1–3]|M|M|M|~ 5/5·4/4 [4–5]|M|~ !4/5·!2/4 [7,9]|~ !4/5·!2/4 [10,12–17]|M|M|M|
|`services/asset_service.py`|`get_current_asset_assignment`|8/8·4/4|~ 7/8·!3/4 [2–3]|M|M|M|~ 7/8·!3/4 [5]|–|~ !6/8·!2/4 [7]|M !0/8·!0/4|M|M|M|
|`services/asset_service.py`|`list_assets`|!5/7·!2/4|~ !5/7·!2/4 [3]|M|M|M|M !0/7·!0/4|M|~ !5/7·!2/4 [7,9]|M !0/7·!0/4|M|M|M|
|`terminal/asset_manager.py`|`AssetManagerMenu.__init__`|2/2·—|~ 2/2·— [3]|M|M|M|– !0/2·—|–|P 2/2·— [7,9]|– !0/2·—|M|M|M|
|`terminal/asset_manager.py`|`AssetManagerMenu.assign`|6/6·—|~ 6/6·— [3]|M|M|M|M !0/6·—|M|~ !5/6·— [7,9]|M !0/6·—|M|M|M|
|`terminal/asset_manager.py`|`AssetManagerMenu.assignment_menu`|1/1·—|~ 1/1·— [3]|M|M|M|– !0/1·—|–|P 1/1·— [7,9]|– !0/1·—|M|M|M|
|`terminal/asset_manager.py`|`AssetManagerMenu.current_assignment`|1/1·—|~ 1/1·— [3]|M|M|M|– !0/1·—|–|P 1/1·— [7]|– !0/1·—|M|M|M|
|`terminal/asset_manager.py`|`AssetManagerMenu.run`|1/1·—|~ 1/1·— [3]|M|M|M|– !0/1·—|–|M !0/1·—|– !0/1·—|M|M|M|
|`terminal/asset_manager.py`|`all_assets`|3/3·—|~ 3/3·— [3]|M|M|M|– !0/3·—|M|P 3/3·— [7,9]|M !0/3·—|M|M|M|
|`terminal/asset_manager.py`|`pick_asset`|6/6·2/2|~ !5/6·!1/2 [3]|M|M|M|M !0/6·!0/2|–|P 6/6·2/2 [7,9]|M !0/6·!0/2|M|M|M|
|`terminal/asset_manager.py`|`pick_asset.resolve`|6/6·6/6|~ 6/6·6/6 [3]|M|M|M|M !0/6·!0/6|M|~ !5/6·!4/6 [7,9]|M !0/6·!0/6|M|M|M|
|`terminal/asset_manager.py`|`pick_employee`|6/6·2/2|~ !5/6·!1/2 [3]|M|M|M|M !0/6·!0/2|M|P 6/6·2/2 [7,9]|M !0/6·!0/2|M|M|M|
|`terminal/ui.py`|`_cell`|!7/9·!4/6|~ !7/9·!4/6 [3]|M|M|M|M !0/9·!0/6|M|~ !7/9·!4/6 [7,9]|M !0/9·!0/6|M|M|M|
|`terminal/ui.py`|`_interactive`|1/1·—|~ 1/1·— [3]|M|M|M|M !0/1·—|–|P 1/1·— [7,9]|M !0/1·—|M|M|M|
|`terminal/ui.py`|`ask`|17/18·9/10|~ !14/18·!7/10 [3]|M|M|M|M !0/18·!0/10|M|~ 17/18·9/10 [7,9]|M !0/18·!0/10|M|M|M|
|`terminal/ui.py`|`ask_date`|2/2·—|~ 2/2·— [3]|M|M|M|– !0/2·—|–|P 2/2·— [9]|– !0/2·—|M|M|M|
|`terminal/ui.py`|`ask_date.parse`|6/6·2/2|~ !3/6·!1/2 [3]|M|M|M|M !0/6·!0/2|–|P 6/6·2/2 [9]|M !0/6·!0/2|M|M|M|
|`terminal/ui.py`|`describe_error`|9/9·4/4|M !0/9·!0/4|M|M|M|M !0/9·!0/4|M|P 9/9·4/4 [7,9]|M !0/9·!0/4|M|M|M|
|`terminal/ui.py`|`details`|!7/11·!4/8|~ !7/11·!4/8 [3]|M|M|M|M !0/11·!0/8|M|M !0/11·!0/8|M !0/11·!0/8|M|M|M|
|`terminal/ui.py`|`out`|1/1·—|~ 1/1·— [3]|M|M|M|– !0/1·—|–|P 1/1·— [7,9]|– !0/1·—|M|M|M|
|`terminal/ui.py`|`raw`|!5/7·!1/2|~ !5/7·!1/2 [3]|M|M|M|M !0/7·!0/2|–|~ !5/7·!1/2 [7,9]|M !0/7·!0/2|M|M|M|
|`terminal/ui.py`|`run_action`|9/10·—|~ !2/10·— [3]|M|M|M|– !0/10·—|–|~ 9/10·— [7,9]|M !0/10·—|M|M|M|
|`terminal/ui.py`|`run_menu`|23/23·12/12|~ 20/23·!10/12 [3]|M|M|M|M !0/23·!0/12|M|~ 20/23·!8/12 [7,9]|M !0/23·!0/12|M|M|M|
|`terminal/ui.py`|`table`|14/14·6/6|~ 12/14·!5/6 [3]|M|M|M|M !0/14·!0/6|M|P 14/14·6/6 [7,9]|M !0/14·!0/6|M|M|M|

<details><summary>Case index and execution records</summary>

|ID|Method|Test file and node|Execution|Oracle lines|
|---|---|---|---|---|
|1|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us04_asset_allocation.py::Allocation::test_duplicate_and_conflicting_employee`|PASS|4|
|2|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us04_asset_allocation.py::Allocation::test_invalid_ids_eligibility_and_date_order`|PASS|4|
|3|EP|`wkpk1/test/blackbox/equivalence_partitioning/test_us04_asset_allocation.py::Allocation::test_terminal_hardware_and_software_persist`|PASS|14|
|4|C|`wkpk1/test/whitebox/condition_testing/test_us04_asset_allocation.py::AllocationGuards::test_due_date_expires_between_validation_and_assignment`|PASS|4|
|5|C|`wkpk1/test/whitebox/condition_testing/test_us04_asset_allocation.py::AllocationGuards::test_manager_identity_required_for_creation_and_lookup`|PASS|8|
|6|S|`wkpk1/test/whitebox/statement_testing/test_us04_asset_allocation.py::AllocationRecovery::test_first_load_and_malformed_assignment_store`|PASS|3|
|7|S|`wkpk1/test/whitebox/statement_testing/test_us04_asset_allocation.py::AllocationRecovery::test_missing_inventory_and_employee_then_cancel`|PASS|9|
|8|S|`wkpk1/test/whitebox/statement_testing/test_us04_asset_allocation.py::AllocationRecovery::test_reseed_preserves_inactive_employee_and_rolls_back_failed_save`|PASS|5|
|9|S|`wkpk1/test/whitebox/statement_testing/test_us04_asset_allocation.py::AllocationRecovery::test_terminal_invalid_dates_and_storage_failure_leave_asset_available`|PASS|7|
|10|B|`wkpk1/test/whitebox/branch_testing/test_us04_asset_allocation.py::test_active_assignment_conflict`|PASS|1|
|11|B|`wkpk1/test/whitebox/branch_testing/test_us04_asset_allocation.py::test_missing_actor_rejected`|PASS|1|
|12|B|`wkpk1/test/whitebox/branch_testing/test_us04_asset_allocation.py::test_save_failure_rolls_back`|PASS|4|
|13|B|`wkpk1/test/whitebox/branch_testing/test_us04_asset_allocation.py::test_successful_assignment_service`|PASS|2|
|14|B|`wkpk1/test/whitebox/branch_testing/test_us04_asset_allocation.py::test_us04_atomic_replace_failure_preserves_disk_and_memory`|PASS|3|
|15|B|`wkpk1/test/whitebox/branch_testing/test_us04_asset_allocation.py::test_us04_independent_conflict_guards[active_relationship]`|PASS|3|
|16|B|`wkpk1/test/whitebox/branch_testing/test_us04_asset_allocation.py::test_us04_independent_conflict_guards[employee_link]`|PASS|3|
|17|B|`wkpk1/test/whitebox/branch_testing/test_us04_asset_allocation.py::test_us04_independent_conflict_guards[unavailable]`|PASS|3|

</details>

## #6 Transfer and return

45 functions. Current tests 15 passed, 0 failed, 0 not run.

**No current assertion-backed execution (0)** None.

- Combined current execution across 45 functions, statements 276/287 (96.2%), branches 99/106 (93.4%).
- No TSL input/output pair found
- SE recorded trace checks missing. Check solver scope, path completeness and replay against current sources.
- CO recorded trace checks missing. Check solver scope, path completeness and replay against current sources.
- Missing numbered evidence 1–15. Presence does not verify contents.
- No Pynguin run or replay evidence found.
- White-box measured mean over 2 techniques, statements !58.5%, branches !47.6%.

|Method|Run|Evidence|Pass/fail/not run|Functions measured|Statements|Branches|
|---|---|---|---|---|---|---|
|S|20261216-001102-587942|current|3/0/0|45/45|86.4%|!76.4%|
|B|20261216-001102-587942|current|3/0/0|45/45|!30.7%|!18.9%|
|DT|20261216-001102-587942|current|9/0/0|45/45|!81.5%|!72.6%|

### Function gaps

|Production file|Function|Combined|EP|BV|CP|R|C|L|S|B|M|SE|CO|DT|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|`database/db_json.py`|`_empty_db`|1/1·—|M|M|M|M|–|M|P 1/1·— [1]|M !0/1·—|M|M|M|M !0/1·—|
|`database/db_json.py`|`load_db`|18/18·8/8|M|M|M|M|M|M|P 18/18·8/8 [1–3]|~ !12/18·!5/8 [6]|M|M|M|~ !12/18·!5/8 [7,13–15]|
|`database/db_json.py`|`save_db`|11/11·—|M|M|M|M|–|–|P 11/11·— [1–3]|~ 11/11·— [6]|M|M|M|~ 11/11·— [7–8,12–15]|
|`database/db_json.py`|`transaction`|9/9·—|M|M|M|M|–|–|P 9/9·— [2–3]|~ 9/9·— [6]|M|M|M|~ 9/9·— [7–8,10–15]|
|`models/asset_lifecycle_schema.py`|`AssetTransferRequest.check_dates`|3/3·2/2|M|~ [5,15]|M|M|M|–|P 3/3·2/2 [3]|P 3/3·2/2 [5–6]|M|M|M|~ !2/3·!1/2 [8–11,14–15]|
|`models/asset_schema.py`|`AssetAssignment.to_dict`|1/1·—|M|M|M|M|–|–|P 1/1·— [2–3]|– 1/1·— [6]|M|M|M|~ 1/1·— [8,13–15]|
|`services/asset_lifecycle_service.py`|`_audit`|2/2·—|M|M|M|M|–|–|P 2/2·— [2]|– 2/2·— [6]|M|M|M|~ 2/2·— [7–8,12–15]|
|`services/asset_lifecycle_service.py`|`_check_transfer_target`|7/7·6/6|~ [11,15]|M|M|M|M|–|~ !4/7·!2/6 [3]|~ !4/7·!3/6 [6]|M|M|M|~ 7/7·6/6 [8,11,14–15]|
|`services/asset_lifecycle_service.py`|`_close_assignment`|7/7·—|M|M|M|M|–|–|P 7/7·— [2]|– 7/7·— [6]|M|M|M|~ 7/7·— [7–8,12–15]|
|`services/asset_lifecycle_service.py`|`_new_assignment_record`|1/1·—|M|M|M|M|M|–|M !0/1·—|~ 1/1·— [6]|M|M|M|~ 1/1·— [8,14–15]|
|`services/asset_lifecycle_service.py`|`_now`|1/1·—|M|M|M|M|–|–|P 1/1·— [2]|– 1/1·— [6]|M|M|M|~ 1/1·— [7,12–15]|
|`services/asset_lifecycle_service.py`|`_record_return_status`|4/4·—|M|M|M|M|M|–|P 4/4·— [2]|M !0/4·—|M|M|M|~ 4/4·— [7,12–14]|
|`services/asset_lifecycle_service.py`|`_require_asset`|4/4·2/2|M|M|M|M|M|–|~ !3/4·!1/2 [2–3]|~ !3/4·!1/2 [6]|M|M|M|~ 4/4·2/2 [7–8,10–15]|
|`services/asset_lifecycle_service.py`|`record_return`|18/18·4/4|~ [10,12–14]|M|M|M|M|–|~ 16/18·!2/4 [2]|M !0/18·!0/4|M|M|M|~ 18/18·4/4 [7,9–10,12–14]|
|`services/asset_lifecycle_service.py`|`status_after_return`|1/1·—|~ [4]|M|M|M|M|–|P 1/1·— [2]|~ 1/1·— [4]|M|M|M|~ 1/1·— [7,12–14]|
|`services/asset_lifecycle_service.py`|`transfer_asset`|21/21·6/6|~ [10–11,15]|M|M|M|M|–|~ !6/21·!2/6 [3]|~ 18/21·!3/6 [6]|M|M|M|~ 21/21·6/6 [8–11,14–15]|
|`services/asset_lifecycle_service.py`|`validate_return`|2/2·2/2|M|~ [12–13,15]|M|M|M|–|~ !1/2·!1/2 [2]|~ !1/2·!1/2 [6]|M|M|M|~ 2/2·2/2 [7–8,12–15]|
|`services/asset_service.py`|`find_active_assignment`|4/4·4/4|M|M|M|M|M|M|P 4/4·!3/4 [2–3]|~ 4/4·!3/4 [6]|M|M|M|~ 4/4·4/4 [7–15]|
|`services/asset_service.py`|`find_assignment_asset`|5/5·4/4|M|M|M|M|M|M|~ !4/5·!2/4 [2–3]|~ !4/5·!2/4 [6]|M|M|M|~ 5/5·4/4 [7–15]|
|`services/asset_service.py`|`get_asset`|!5/6·!3/4|M|M|M|M|M|–|~ !3/6·!1/4 [2]|M !0/6·!0/4|M|M|M|~ !5/6·!3/4 [7,12–15]|
|`services/asset_service.py`|`list_assets`|!5/7·!2/4|M|M|M|M|M|M|~ !5/7·!2/4 [1–3]|M !0/7·!0/4|M|M|M|~ !5/7·!2/4 [14]|
|`services/audit_service.py`|`new_audit_entry`|5/5·—|M|M|M|M|M|M|P 5/5·— [2–3]|~ 5/5·— [6]|M|M|M|~ 5/5·— [7–8,12–15]|
|`services/audit_service.py`|`utc_now`|1/1·—|M|M|M|M|–|–|P 1/1·— [2–3]|– 1/1·— [6]|M|M|M|~ 1/1·— [7–8,12–15]|
|`terminal/asset_manager.py`|`AssetManagerMenu.__init__`|2/2·—|M|M|M|M|–|–|P 2/2·— [1–3]|– !0/2·—|M|M|M|~ 2/2·— [14]|
|`terminal/asset_manager.py`|`AssetManagerMenu.assignment_menu`|1/1·—|M|M|M|M|–|–|P 1/1·— [1–3]|– !0/1·—|M|M|M|~ 1/1·— [14]|
|`terminal/asset_manager.py`|`AssetManagerMenu.record_return`|6/6·—|M|M|M|M|M|M|P 6/6·— [1–2]|M !0/6·—|M|M|M|~ 6/6·— [14]|
|`terminal/asset_manager.py`|`AssetManagerMenu.run`|1/1·—|M|M|M|M|–|–|P 1/1·— [1–3]|– !0/1·—|M|M|M|M !0/1·—|
|`terminal/asset_manager.py`|`AssetManagerMenu.transfer`|6/6·—|M|M|M|M|M|M|~ !5/6·— [1–3]|M !0/6·—|M|M|M|~ 6/6·— [14]|
|`terminal/asset_manager.py`|`all_assets`|3/3·—|M|M|M|M|–|M|P 3/3·— [1–3]|M !0/3·—|M|M|M|~ 3/3·— [14]|
|`terminal/asset_manager.py`|`pick_asset`|6/6·2/2|M|M|M|M|M|–|P 6/6·2/2 [1–3]|M !0/6·!0/2|M|M|M|~ !5/6·!1/2 [14]|
|`terminal/asset_manager.py`|`pick_asset.resolve`|6/6·6/6|M|M|M|M|M|M|P 6/6·6/6 [2–3]|M !0/6·!0/6|M|M|M|~ !5/6·!4/6 [14]|
|`terminal/asset_manager.py`|`pick_employee`|6/6·2/2|M|M|M|M|M|M|P 6/6·2/2 [2–3]|M !0/6·!0/2|M|M|M|~ !5/6·!1/2 [14]|
|`terminal/ui.py`|`_cell`|!7/9·!4/6|M|M|M|M|M|M|~ !7/9·!4/6 [2–3]|M !0/9·!0/6|M|M|M|~ !7/9·!4/6 [14]|
|`terminal/ui.py`|`_interactive`|1/1·—|M|M|M|M|M|–|P 1/1·— [1–3]|M !0/1·—|M|M|M|~ 1/1·— [14]|
|`terminal/ui.py`|`ask`|18/18·10/10|M|M|M|M|M|M|P 18/18·10/10 [2–3]|M !0/18·!0/10|M|M|M|~ !12/18·!7/10 [14]|
|`terminal/ui.py`|`ask_choice`|5/5·2/2|M|M|M|M|–|M|P 5/5·2/2 [2]|M !0/5·!0/2|M|M|M|~ 5/5·2/2 [14]|
|`terminal/ui.py`|`ask_choice.pick`|6/6·6/6|M|M|M|M|M|M|~ !5/6·!5/6 [2]|M !0/6·!0/6|M|M|M|~ !4/6·!4/6 [14]|
|`terminal/ui.py`|`ask_date`|2/2·—|M|M|M|M|–|–|P 2/2·— [2–3]|– !0/2·—|M|M|M|~ 2/2·— [14]|
|`terminal/ui.py`|`ask_date.parse`|6/6·2/2|M|M|M|M|M|–|P 6/6·2/2 [2–3]|M !0/6·!0/2|M|M|M|~ !3/6·!1/2 [14]|
|`terminal/ui.py`|`describe_error`|9/9·4/4|M|M|M|M|M|M|P 9/9·4/4 [1–3]|M !0/9·!0/4|M|M|M|M !0/9·!0/4|
|`terminal/ui.py`|`out`|1/1·—|M|M|M|M|–|–|P 1/1·— [1–3]|– !0/1·—|M|M|M|~ 1/1·— [14]|
|`terminal/ui.py`|`raw`|!5/7·!1/2|M|M|M|M|M|–|~ !5/7·!1/2 [1–3]|M !0/7·!0/2|M|M|M|~ !5/7·!1/2 [14]|
|`terminal/ui.py`|`run_action`|!7/10·—|M|M|M|M|–|–|~ !7/10·— [1–3]|M !0/10·—|M|M|M|~ !2/10·— [14]|
|`terminal/ui.py`|`run_menu`|22/23·11/12|M|M|M|M|M|M|~ 22/23·11/12 [1–3]|M !0/23·!0/12|M|M|M|~ !19/23·!8/12 [14]|
|`terminal/ui.py`|`table`|14/14·6/6|M|M|M|M|M|M|P 14/14·6/6 [1–3]|M !0/14·!0/6|M|M|M|~ 12/14·!5/6 [14]|

<details><summary>Case index and execution records</summary>

|ID|Method|Test file and node|Execution|Oracle lines|
|---|---|---|---|---|
|1|S|`wkpk1/test/whitebox/statement_testing/test_us05_transfer_return.py::CustodyMenu::test_empty_inventory_and_invalid_persisted_custody`|PASS|6|
|2|S|`wkpk1/test/whitebox/statement_testing/test_us05_transfer_return.py::CustodyMenu::test_return_without_employee_directory_and_duplicate_attempt`|PASS|7|
|3|S|`wkpk1/test/whitebox/statement_testing/test_us05_transfer_return.py::CustodyMenu::test_transfer_cancel_missing_recipient_and_bad_dates`|PASS|5|
|4|B|`wkpk1/test/whitebox/branch_testing/test_us05_transfer_return.py::ReturnBranches::test_condition_partitions`|PASS|2|
|5|B|`wkpk1/test/whitebox/branch_testing/test_us05_transfer_return.py::ReturnBranches::test_invalid_due_date`|PASS|1|
|6|B|`wkpk1/test/whitebox/branch_testing/test_us05_transfer_return.py::ReturnBranches::test_transfer_rollback_when_atomic_save_fails`|PASS|4|
|7|DT|`wkpk1/test/blackbox/decision_table/test_us05_transfer_return.py::Custody::test_failed_return_preserves_history_and_can_be_retried`|PASS|7|
|8|DT|`wkpk1/test/blackbox/decision_table/test_us05_transfer_return.py::Custody::test_implicit_transfer_date_rejects_overdue_and_accepts_same_day`|PASS|6|
|9|DT|`wkpk1/test/blackbox/decision_table/test_us05_transfer_return.py::Custody::test_invalid_actor_and_unknown_condition_preserve_custody`|PASS|4|
|10|DT|`wkpk1/test/blackbox/decision_table/test_us05_transfer_return.py::Custody::test_missing_asset_or_assignment`|PASS|3|
|11|DT|`wkpk1/test/blackbox/decision_table/test_us05_transfer_return.py::Custody::test_rejected_recipients`|PASS|3|
|12|DT|`wkpk1/test/blackbox/decision_table/test_us05_transfer_return.py::Custody::test_return_before_on_and_duplicate`|PASS|5|
|13|DT|`wkpk1/test/blackbox/decision_table/test_us05_transfer_return.py::Custody::test_software_return_after_assignment`|PASS|2|
|14|DT|`wkpk1/test/blackbox/decision_table/test_us05_transfer_return.py::Custody::test_terminal_transfer_then_return`|PASS|15|
|15|DT|`wkpk1/test/blackbox/decision_table/test_us05_transfer_return.py::Custody::test_transfer_dates_and_reload`|PASS|7|

</details>
