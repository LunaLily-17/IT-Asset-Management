# Registration design and earlier measurements

These original design notes describe the earlier registration scope. Use the [nine-story summary](../coverage_summary.csv) for current measurements. The original 360 generated cases are in [generated_cases.csv](generated_cases.csv).

# US-01 • Lecture 8 • Equivalence classes

Each ID identifies one representative. Missing and blank are separate invalid classes. The first three groups exercise physical, software and virtual requests respectively. Optional absence is valid. Duplicate classes require a pre-existing normalized identifier. See [the registration export](14_test_execution_results.csv) for complete inputs and initial states. The two case-insensitive duplicate checks cover cross-field hardware and software installation uniqueness.

|Case|Method|Expected|Observed|
|---|---|---|---|
|US01-EP-055|test_ep_055_distinct_identifier_domains|US01-EP-055 #2 EP run • blank inventory, same identifier in distinct categories allowed, alternate hardware duplicate rejected.|4 trace entries|
|US01-EP-056|test_ep_056_invalid_inventory_states|US01-EP-056 #2 EP load_db • non-object root or collection must reject startup without rewriting either input.|2 trace entries|
|US01-EP-001|test_ep_001_optional_absent|registered|registered|
|US01-EP-002|test_ep_002_missing_title|ValidationError|ValidationError|
|US01-EP-003|test_ep_003_blank_title|ValidationError|ValidationError|
|US01-EP-004|test_ep_004_missing_location|ValidationError|ValidationError|
|US01-EP-005|test_ep_005_blank_location|ValidationError|ValidationError|
|US01-EP-006|test_ep_006_missing_category|ValidationError|ValidationError|
|US01-EP-007|test_ep_007_blank_category|ValidationError|ValidationError|
|US01-EP-008|test_ep_008_missing_asset_type|ValidationError|ValidationError|
|US01-EP-009|test_ep_009_blank_asset_type|ValidationError|ValidationError|
|US01-EP-010|test_ep_010_missing_manufacturer|ValidationError|ValidationError|
|US01-EP-011|test_ep_011_blank_manufacturer|ValidationError|ValidationError|
|US01-EP-012|test_ep_012_missing_model|ValidationError|ValidationError|
|US01-EP-013|test_ep_013_blank_model|ValidationError|ValidationError|
|US01-EP-014|test_ep_014_missing_serial_number|ValidationError|ValidationError|
|US01-EP-015|test_ep_015_blank_serial_number|ValidationError|ValidationError|
|US01-EP-016|test_ep_016_optional_absent|registered|registered|
|US01-EP-017|test_ep_017_missing_title|ValidationError|ValidationError|
|US01-EP-018|test_ep_018_blank_title|ValidationError|ValidationError|
|US01-EP-019|test_ep_019_missing_location|ValidationError|ValidationError|
|US01-EP-020|test_ep_020_blank_location|ValidationError|ValidationError|
|US01-EP-021|test_ep_021_missing_category|ValidationError|ValidationError|
|US01-EP-022|test_ep_022_blank_category|ValidationError|ValidationError|
|US01-EP-023|test_ep_023_missing_asset_type|ValidationError|ValidationError|
|US01-EP-024|test_ep_024_blank_asset_type|ValidationError|ValidationError|
|US01-EP-025|test_ep_025_missing_vendor|ValidationError|ValidationError|
|US01-EP-026|test_ep_026_blank_vendor|ValidationError|ValidationError|
|US01-EP-027|test_ep_027_missing_product|ValidationError|ValidationError|
|US01-EP-028|test_ep_028_blank_product|ValidationError|ValidationError|
|US01-EP-029|test_ep_029_missing_version|ValidationError|ValidationError|
|US01-EP-030|test_ep_030_blank_version|ValidationError|ValidationError|
|US01-EP-031|test_ep_031_missing_installation_id|ValidationError|ValidationError|
|US01-EP-032|test_ep_032_blank_installation_id|ValidationError|ValidationError|
|US01-EP-033|test_ep_033_optional_absent|registered|registered|
|US01-EP-034|test_ep_034_missing_title|ValidationError|ValidationError|
|US01-EP-035|test_ep_035_blank_title|ValidationError|ValidationError|
|US01-EP-036|test_ep_036_missing_location|ValidationError|ValidationError|
|US01-EP-037|test_ep_037_blank_location|ValidationError|ValidationError|
|US01-EP-038|test_ep_038_missing_category|ValidationError|ValidationError|
|US01-EP-039|test_ep_039_blank_category|ValidationError|ValidationError|
|US01-EP-040|test_ep_040_missing_asset_type|ValidationError|ValidationError|
|US01-EP-041|test_ep_041_blank_asset_type|ValidationError|ValidationError|
|US01-EP-042|test_ep_042_missing_unique_identifier|ValidationError|ValidationError|
|US01-EP-043|test_ep_043_blank_unique_identifier|ValidationError|ValidationError|
|US01-EP-044|test_ep_044_invalid_category|ValidationError|ValidationError|
|US01-EP-045|test_ep_045_invalid_status|ValidationError|ValidationError|
|US01-EP-046|test_ep_046_invalid_asset_type|ValidationError|ValidationError|
|US01-EP-047|test_ep_047_invalid_cost|ValidationError|ValidationError|
|US01-EP-048|test_ep_048_invalid_supplier|ValidationError|ValidationError|
|US01-EP-049|test_ep_049_invalid_purchase_date|ValidationError|ValidationError|
|US01-EP-050|test_ep_050_invalid_asset_id|ValidationError|ValidationError|
|US01-EP-051|test_ep_051_invalid_assigned_employee_id|ValidationError|ValidationError|
|US01-EP-052|test_ep_052_cross_field_duplicate|DuplicateAssetIdentifierError|DuplicateAssetIdentifierError|
|US01-EP-053|test_ep_053_installation_duplicate|DuplicateAssetIdentifierError|DuplicateAssetIdentifierError|
|US01-EP-054|test_ep_054_known_purchase|registered|registered|

EP-055 separates software installation and hardware identifier namespaces via both channels. EP-056 rejects non-object inventory roots and collections. These cases assume the existing category-specific uniqueness rule. See workflow_traces.json for input sequences and observations.

# US-01 • Lecture 8 • Boundaries

Title and location are stripped and require 1–150 characters. Probe 0, 1, 2, 75, 149, 150 and 151. Other NonBlank fields have minimum 1 when supplied and no declared maximum. February 2024 ends on day 29. Exercise 28–30 for purchase and warranty. No business cutoff for future dates is assumed. Cost is finite and at least zero. ±0.01 represents a penny either side of zero, without assuming a storage precision or upper limit. Licence and pagination limits are outside issue 2.

|Case|Method|Expected|Observed|
|---|---|---|---|
|US01-BV-001|test_bv_001_title_0|ValidationError|ValidationError|
|US01-BV-002|test_bv_002_title_1|registered|registered|
|US01-BV-003|test_bv_003_title_2|registered|registered|
|US01-BV-004|test_bv_004_title_75|registered|registered|
|US01-BV-005|test_bv_005_title_149|registered|registered|
|US01-BV-006|test_bv_006_title_150|registered|registered|
|US01-BV-007|test_bv_007_title_151|ValidationError|ValidationError|
|US01-BV-008|test_bv_008_location_0|ValidationError|ValidationError|
|US01-BV-009|test_bv_009_location_1|registered|registered|
|US01-BV-010|test_bv_010_location_2|registered|registered|
|US01-BV-011|test_bv_011_location_75|registered|registered|
|US01-BV-012|test_bv_012_location_149|registered|registered|
|US01-BV-013|test_bv_013_location_150|registered|registered|
|US01-BV-014|test_bv_014_location_151|ValidationError|ValidationError|
|US01-BV-015|test_bv_015_manufacturer_0|ValidationError|ValidationError|
|US01-BV-016|test_bv_016_manufacturer_1|registered|registered|
|US01-BV-017|test_bv_017_manufacturer_2|registered|registered|
|US01-BV-018|test_bv_018_model_0|ValidationError|ValidationError|
|US01-BV-019|test_bv_019_model_1|registered|registered|
|US01-BV-020|test_bv_020_model_2|registered|registered|
|US01-BV-021|test_bv_021_serial_number_0|ValidationError|ValidationError|
|US01-BV-022|test_bv_022_serial_number_1|registered|registered|
|US01-BV-023|test_bv_023_serial_number_2|registered|registered|
|US01-BV-024|test_bv_024_supplier_0|ValidationError|ValidationError|
|US01-BV-025|test_bv_025_supplier_1|registered|registered|
|US01-BV-026|test_bv_026_supplier_2|registered|registered|
|US01-BV-027|test_bv_027_unique_identifier_0|ValidationError|ValidationError|
|US01-BV-028|test_bv_028_unique_identifier_1|registered|registered|
|US01-BV-029|test_bv_029_unique_identifier_2|registered|registered|
|US01-BV-030|test_bv_030_vendor_0|ValidationError|ValidationError|
|US01-BV-031|test_bv_031_vendor_1|registered|registered|
|US01-BV-032|test_bv_032_vendor_2|registered|registered|
|US01-BV-033|test_bv_033_product_0|ValidationError|ValidationError|
|US01-BV-034|test_bv_034_product_1|registered|registered|
|US01-BV-035|test_bv_035_product_2|registered|registered|
|US01-BV-036|test_bv_036_version_0|ValidationError|ValidationError|
|US01-BV-037|test_bv_037_version_1|registered|registered|
|US01-BV-038|test_bv_038_version_2|registered|registered|
|US01-BV-039|test_bv_039_installation_id_0|ValidationError|ValidationError|
|US01-BV-040|test_bv_040_installation_id_1|registered|registered|
|US01-BV-041|test_bv_041_installation_id_2|registered|registered|
|US01-BV-042|test_bv_042_purchase_date_leap_28|registered|registered|
|US01-BV-043|test_bv_043_purchase_date_leap_29|registered|registered|
|US01-BV-044|test_bv_044_purchase_date_leap_30|ValidationError|ValidationError|
|US01-BV-045|test_bv_045_warranty_expiry_leap_28|registered|registered|
|US01-BV-046|test_bv_046_warranty_expiry_leap_29|registered|registered|
|US01-BV-047|test_bv_047_warranty_expiry_leap_30|ValidationError|ValidationError|
|US01-BV-048|test_bv_048_cost_below|ValidationError|ValidationError|
|US01-BV-049|test_bv_049_cost_minimum|registered|registered|
|US01-BV-050|test_bv_050_cost_above|registered|registered|
|US01-BV-051|test_bv_051_cost_typical|registered|registered|
|US01-BV-052|test_bv_052_terminal_limits|US01-BV-052 #2 BV run • length 151 rejected, lengths 150 and 1 accepted, first and last occupied identifiers reject duplicates.|6 trace entries|
|US01-BV-053|test_bv_053_minimum_details|US01-BV-053 #2 BV validate_hardware • zero identifiers or one physical detail is below the minimum.|2 trace entries|

BV-052 drives both editable title limits through the menu and checks duplicate endpoints in two occupied collections. BV-053 checks zero supplied identifiers and one of two physical details. No collection capacity is assumed.

# US-01 • Lab 9 • Pynguin investigation

Pynguin 0.48.0 used RANDOM, seed 0, PYTHONHASHSEED 0, five seconds, 30 test executions and a maximum of 12 checked mutants. Each run used disposable copies of Python files and isolated data. Modes NONE and MUTATION_ANALYSIS ran independently with BRANCH and LINE objectives. Each percentage in the Pynguin column measures that objective. The final two coverage counts are independent coverage.py replays of the full named module. 0/0 means no measurable branch arcs.

|Mode|Module|Metric|Pynguin|Passed|Xfailed|Failed|Lines|Branches|Reported survivors|
|---|---|---|---|---|---|---|---|---|---|
|MUTATION_ANALYSIS|models.asset_request|BRANCH|36.0%|0|30|0|80/89|0/6|0|
|MUTATION_ANALYSIS|models.asset_request|LINE|88.2%|0|30|0|80/89|0/6|0|
|MUTATION_ANALYSIS|services.asset_service|BRANCH|17.3%|23|7|0|68/188|14/80|11|
|MUTATION_ANALYSIS|services.asset_service|LINE|31.6%|23|7|0|68/188|14/80|11|
|MUTATION_ANALYSIS|terminal.asset_manager|BRANCH|42.9%|0|30|0|12/26|0/0|12|
|MUTATION_ANALYSIS|terminal.asset_manager|LINE|35.1%|0|30|0|12/26|0/0|12|
|NONE|models.asset_request|BRANCH|36.0%|0|30|0|80/89|0/6|—|
|NONE|models.asset_request|LINE|88.2%|0|30|0|80/89|0/6|—|
|NONE|services.asset_service|BRANCH|17.3%|23|7|0|68/188|14/80|—|
|NONE|services.asset_service|LINE|31.6%|23|7|0|68/188|14/80|—|
|NONE|terminal.asset_manager|BRANCH|42.9%|0|30|0|12/26|0/0|—|
|NONE|terminal.asset_manager|LINE|35.1%|0|30|0|12/26|0/0|—|

## Failure diagnosis

Standard replay yielded 92 passes, 268 strict expected failures and zero unexpected failures across 360 executions. The same seed produced overlapping methods across configurations. These counts are neither unique tests nor registration acceptance evidence. See generated_cases.csv for each execution. A separate --runxfail replay exposed the exceptions without changing the generated marks or promoting the diagnostic results to passes.

* The 120 terminal attempts failed during construction. Per configuration 29 supplied objects that could not serve as session mappings and one omitted user_id. They did not reach the menu.
* All 120 model attempts failed. Each configuration produced 18 validation errors, five attribute errors, five type errors and two Pydantic usage errors, including missing required fields and invalid keyword expansion.
* Each service configuration passed 23 tests and expected seven failures. Four attribute and three type errors included a complex type in place of a software request, calls to absent module attributes and malformed arguments to unrelated assignment functions. The generated suites exercise shared code outside registration. No valid registration defect was reproduced from these failures.

## Timeout diagnosis

The earlier large runs exceeded wrapper budgets. With bounded generation and default post-processing, run generation-20261215-123625-817772 still emitted 276 internal timeout warnings. In an instrumented BRANCH-only diagnostic with NONE assertions, 69 timeout events were observed across the three modules. All involved zero-statement candidates. Pynguin's execution.py computes the join budget as the smaller of the configured maximum and the per-statement allowance times candidate size. An empty candidate therefore gets zero seconds. The probe examined the grace-period join after the timeout decision. It does not explain every earlier wall-clock timeout.

Disabling post-processing removed all timeout warnings across the final 12 runs. It also changed generated cases. The earlier bounded run had 132 passes and 224 expected failures across 356 executions. The difference does not establish improved behavioural quality. No timeout was reclassified as a passed test.

## Separate manual checks

R-001 through R-008 use seed 0 to test case and whitespace changes to existing keys. R-009 uses seed 7095 for 24 mixed attempts and eight repeat submissions. It maintains an expected inventory and checks durable records, assignments and events. These nine unittest methods are separate from generated code. See workflow_traces.json and 14_test_execution_results.csv.

# US-01 • Lab 9 • Hardware validation

C1 serial present, C2 alternate present, C3 physical, C4 manufacturer present, C5 model present. Decision one rejects when neither identifier exists. Decision two rejects physical assets missing either detail. All 2⁵ input vectors are constructible with optional fields. An earlier rejection or Python short circuit prevents some evaluations. A dash indicates a predicted skipped operand. The separate concolic trace records evaluations for the nine distinct paths. The dispatcher has mutually exclusive request types, so the pair true/true is infeasible. A successful first check skips the second. The unsupported object covers false/false.

|ID|C1–C5|Evaluated|Expected|Observed|
|---|---|---|---|---|
|US01-CT-001|00000|00---|ValidationError|ValidationError|
|US01-CT-002|00001|00---|ValidationError|ValidationError|
|US01-CT-003|00010|00---|ValidationError|ValidationError|
|US01-CT-004|00011|00---|ValidationError|ValidationError|
|US01-CT-005|00100|00---|ValidationError|ValidationError|
|US01-CT-006|00101|00---|ValidationError|ValidationError|
|US01-CT-007|00110|00---|ValidationError|ValidationError|
|US01-CT-008|00111|00---|ValidationError|ValidationError|
|US01-CT-009|01000|010--|registered|registered|
|US01-CT-010|01001|010--|registered|registered|
|US01-CT-011|01010|010--|registered|registered|
|US01-CT-012|01011|010--|registered|registered|
|US01-CT-013|01100|0110-|ValidationError|ValidationError|
|US01-CT-014|01101|0110-|ValidationError|ValidationError|
|US01-CT-015|01110|01110|ValidationError|ValidationError|
|US01-CT-016|01111|01111|registered|registered|
|US01-CT-017|10000|1-0--|registered|registered|
|US01-CT-018|10001|1-0--|registered|registered|
|US01-CT-019|10010|1-0--|registered|registered|
|US01-CT-020|10011|1-0--|registered|registered|
|US01-CT-021|10100|1-10-|ValidationError|ValidationError|
|US01-CT-022|10101|1-10-|ValidationError|ValidationError|
|US01-CT-023|10110|1-110|ValidationError|ValidationError|
|US01-CT-024|10111|1-111|registered|registered|
|US01-CT-025|11000|1-0--|registered|registered|
|US01-CT-026|11001|1-0--|registered|registered|
|US01-CT-027|11010|1-0--|registered|registered|
|US01-CT-028|11011|1-0--|registered|registered|
|US01-CT-029|11100|1-10-|ValidationError|ValidationError|
|US01-CT-030|11101|1-10-|ValidationError|ValidationError|
|US01-CT-031|11110|1-110|ValidationError|ValidationError|
|US01-CT-032|11111|1-111|registered|registered|

CT-033 checks the three feasible dispatch outcomes and presence and absence of normalized matches across identifier fields. CT-034 observes root validation short circuiting collection validation. These exercise additional decisions without claiming exhaustive combinations of all Python or library predicates.

# US-01 • Lab 9 • Loop counts

Hardware iteration and software any() scan one collection. An instrumented values() counts entries yielded. Candidate equal to collection size means absent. Hits stop on the first, middle or final visit. Hardware also scans two fixed identifier slots per record. Zero and variable slot counts are infeasible for that tuple. The ID retry loop must draw at least once. Two deliberately occupied IDs precede a free ID. No business maximum exists. The shared menu loop is exercised by logout and multiple actions. There are no unstructured jumps in the registration methods.

|ID|Function|Inputs|Expected visits|Observed|
|---|---|---|---|---|
|US01-L-hardware-0-0|register_hardware|{'size': 0, 'candidate': 0}|0|0|
|US01-L-hardware-1-1|register_hardware|{'size': 1, 'candidate': 1}|1|1|
|US01-L-hardware-2-2|register_hardware|{'size': 2, 'candidate': 2}|2|2|
|US01-L-hardware-5-0|register_hardware|{'size': 5, 'candidate': 0}|1|1|
|US01-L-hardware-5-2|register_hardware|{'size': 5, 'candidate': 2}|3|3|
|US01-L-hardware-5-4|register_hardware|{'size': 5, 'candidate': 4}|5|5|
|US01-L-hardware-5-5|register_hardware|{'size': 5, 'candidate': 5}|5|5|
|US01-L-software-0-0|register_software|{'size': 0, 'candidate': 0}|0|0|
|US01-L-software-1-1|register_software|{'size': 1, 'candidate': 1}|1|1|
|US01-L-software-2-2|register_software|{'size': 2, 'candidate': 2}|2|2|
|US01-L-software-5-0|register_software|{'size': 5, 'candidate': 0}|1|1|
|US01-L-software-5-2|register_software|{'size': 5, 'candidate': 2}|3|3|
|US01-L-software-5-4|register_software|{'size': 5, 'candidate': 4}|5|5|
|US01-L-software-5-5|register_software|{'size': 5, 'candidate': 5}|5|5|

US01-L-015 asserted three draws successfully.

L-016 counts one menu prompt for immediate logout and six for five actions and logout. It checks cancellation, validation failure, repetition after duplicate rejection and both registration paths. L-017 uses malformed collections at the first and last declared position. The exception identifies where validation stopped. Internal trip counts for this collection scan were not directly measured.

# US-01 • Lab 10 • Statements

A complete menu round trip exercises both constructors and date conversions. Separate failure paths exercise unsupported input, duplicate rejection, rollback and corrupt stores. All selected statements executed. The two untaken arcs are measured separately in branch testing.

|Function|Statements hit/total|Branches hit/total|Missing lines|Missing arcs|
|---|---|---|---|---|
|services/asset_service.py:_normalise|1/1|0/0|[]|[]|
|services/asset_service.py:_generate_asset_id|4/4|1/2|[]|[[24, 22]]|
|services/asset_service.py:_save_registration|5/5|0/0|[]|[]|
|services/asset_service.py:register_asset|5/5|4/4|[]|[]|
|services/asset_service.py:register_hardware|10/10|3/4|[]|[[53, 47]]|
|services/asset_service.py:register_software|8/8|2/2|[]|[]|
|terminal/asset_manager.py:AssetManagerMenu.__init__|2/2|0/0|[]|[]|
|terminal/asset_manager.py:AssetManagerMenu.run|1/1|0/0|[]|[]|
|terminal/asset_manager.py:AssetManagerMenu._common_fields|1/1|0/0|[]|[]|
|terminal/asset_manager.py:AssetManagerMenu.register_hardware|6/6|0/0|[]|[]|
|terminal/asset_manager.py:AssetManagerMenu.register_software|6/6|0/0|[]|[]|
|models/asset_request.py:HardwareRegistrationRequest.validate_hardware|5/5|4/4|[]|[]|
|models/asset_schema.py:BaseAsset.to_dict|4/4|2/2|[]|[]|
|models/asset_schema.py:HardwareAsset.to_dict|4/4|2/2|[]|[]|
|database/db_json.py:_empty_db|1/1|0/0|[]|[]|
|database/db_json.py:load_db|18/18|8/8|[]|[]|
|database/db_json.py:save_db|11/11|0/0|[]|[]|
|database/db_json.py:transaction|9/9|0/0|[]|[]|
|services/audit_service.py:new_audit_entry|5/5|0/0|[]|[]|
|services/audit_service.py:utc_now|1/1|0/0|[]|[]|
|routes/asset.py:create_asset|4/4|0/0|[]|[]|

The menu now also runs in other technique suites. Statement testing retains its distinct goal of exercising individual return, validation, rollback and error statements.

# US-01 • Lab 10 • Branches

The initial 10 tests missed five arcs. BR-004 adds file creation and malformed root and collection checks. BR-005 adds retry and a nonmatching inventory record. BR-006 exercises the VM and software paths. Exception handlers are explicitly tested even where coverage.py counts no conditional arc.

```mermaid
flowchart TD
 A[Dispatch] --> H{Hardware?}
 H -->|yes| D{Identifier exists?}
 H -->|no| S{Software?}
 S -->|no| T[TypeError]
 S -->|yes| D
 D -->|yes| X[Reject duplicate]
 D -->|no| I{ID in use?}
 I -->|yes| I
 I -->|no| P[Persist asset and audit]
 P --> R[Return]
 P --> E[Rollback on failure]
```

|Function|Statements hit/total|Branches hit/total|Missing lines|Missing arcs|
|---|---|---|---|---|
|services/asset_service.py:_normalise|1/1|0/0|[]|[]|
|services/asset_service.py:_generate_asset_id|4/4|2/2|[]|[]|
|services/asset_service.py:_save_registration|5/5|0/0|[]|[]|
|services/asset_service.py:register_asset|5/5|4/4|[]|[]|
|services/asset_service.py:register_hardware|10/10|4/4|[]|[]|
|services/asset_service.py:register_software|8/8|2/2|[]|[]|
|terminal/asset_manager.py:AssetManagerMenu.__init__|2/2|0/0|[]|[]|
|terminal/asset_manager.py:AssetManagerMenu.run|1/1|0/0|[]|[]|
|terminal/asset_manager.py:AssetManagerMenu._common_fields|1/1|0/0|[]|[]|
|terminal/asset_manager.py:AssetManagerMenu.register_hardware|6/6|0/0|[]|[]|
|terminal/asset_manager.py:AssetManagerMenu.register_software|6/6|0/0|[]|[]|
|models/asset_request.py:HardwareRegistrationRequest.validate_hardware|5/5|4/4|[]|[]|
|models/asset_schema.py:BaseAsset.to_dict|4/4|2/2|[]|[]|
|models/asset_schema.py:HardwareAsset.to_dict|4/4|2/2|[]|[]|
|database/db_json.py:_empty_db|1/1|0/0|[]|[]|
|database/db_json.py:load_db|18/18|8/8|[]|[]|
|database/db_json.py:save_db|11/11|0/0|[]|[]|
|database/db_json.py:transaction|9/9|0/0|[]|[]|
|services/audit_service.py:new_audit_entry|5/5|0/0|[]|[]|
|services/audit_service.py:utc_now|1/1|0/0|[]|[]|
|routes/asset.py:create_asset|4/4|0/0|[]|[]|

The 28 counted branch opportunities are coverage.py arcs across the declared function set. Boolean combinations and exceptions may have no separate arc. See the hardware validation section and the solver traces for that evidence.

# US-01 • Mutation testing

The baseline and eight separate variants ran against six manual oracles in disposable copies. Eight of eight selected non-equivalent faults were killed. This is a 100% score only for these chosen source changes. See mutants.csv for substitutions and detecting methods. IDs 1–5 change models/asset_request.py and 6–8 change services/asset_service.py.

The validator mutations cover identifier OR, physical details AND, VM comparison, unary negation deletion and repeated operands. The service mutants replace intersection by union, invert installation matching and substitute asset ID for the audit actor. M-005 verifies both channels, two kinds of duplicates, persisted dates, names of audit events and attribution. M-006 rejects absent identifiers. ABS and AOR are not applicable to the validator's non-arithmetic predicates.

The independent Pynguin mutation-based assertion runs are reported in the Pynguin investigation above. Bounded samples, expected failures and surviving mutants prevent inferring a complete mutation score. No production file was mutated in place.
