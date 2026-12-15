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
