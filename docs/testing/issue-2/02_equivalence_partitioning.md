# US-01 • Lecture 8 • Equivalence classes

Each ID identifies one representative. Missing and blank are separate invalid classes. The first three groups exercise physical, software and virtual requests respectively. Optional absence is valid. Duplicate classes require a pre-existing normalized identifier. See 14 for complete inputs and initial states. The two case-insensitive duplicate checks cover cross-field hardware and software installation uniqueness.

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
