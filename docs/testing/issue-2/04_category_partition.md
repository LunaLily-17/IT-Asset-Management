# US-01 • Lab 8 • Generated frames

Unit under test is registration given a request and initial inventory. The outcome is acceptance, validation error or duplicate rejection. Asset sets HW, VM or SW. The identifier choices use matching if guards. A missing identifier is an isolated error. Negative cost is a single exceptional purchase choice. For these two frames the unspecified defaults are fresh physical hardware and unknown purchase details. The other 12 frames cross three representative asset/identifier pairs, two inventory states and two purchase choices. Other permitted pairings are checked separately by condition and equivalence tests.

Input registration.txt and actual output registration.tsl were compiled with TSLGenerator 1c05905 on macOS. Each frame number selects its Python method. The CSV preserves the exact concrete inputs and prior record.

|Frame|Choices|Case|Method|Expected|Observed|
|---|---|---|---|---|---|
|1|Missing|US01-CP-015|test_cp_015_channel_frames|US01-CP-015 #2 CP run • ten generated channel frames, isolated inventory, reject duplicate or missing model.|10 trace entries|
|2|Negative cost|US01-CP-001|test_cp_001_frame_1_Physical|ValidationError|ValidationError|
|3|Physical / Serial / Fresh / Unknown|US01-CP-002|test_cp_002_frame_2_Physical|ValidationError|ValidationError|
|4|Physical / Serial / Fresh / Known|US01-CP-003|test_cp_003_frame_3_Physical|registered|registered|
|5|Physical / Serial / Duplicate / Unknown|US01-CP-004|test_cp_004_frame_4_Physical|registered|registered|
|6|Physical / Serial / Duplicate / Known|US01-CP-005|test_cp_005_frame_5_Physical|DuplicateAssetIdentifierError|DuplicateAssetIdentifierError|
|7|Virtual / Alternate / Fresh / Unknown|US01-CP-006|test_cp_006_frame_6_Physical|DuplicateAssetIdentifierError|DuplicateAssetIdentifierError|
|8|Virtual / Alternate / Fresh / Known|US01-CP-007|test_cp_007_frame_7_Virtual|registered|registered|
|9|Virtual / Alternate / Duplicate / Unknown|US01-CP-008|test_cp_008_frame_8_Virtual|registered|registered|
|10|Virtual / Alternate / Duplicate / Known|US01-CP-009|test_cp_009_frame_9_Virtual|DuplicateAssetIdentifierError|DuplicateAssetIdentifierError|
|11|Software / Installation / Fresh / Unknown|US01-CP-010|test_cp_010_frame_10_Virtual|DuplicateAssetIdentifierError|DuplicateAssetIdentifierError|
|12|Software / Installation / Fresh / Known|US01-CP-011|test_cp_011_frame_11_Software|registered|registered|
|13|Software / Installation / Duplicate / Unknown|US01-CP-012|test_cp_012_frame_12_Software|registered|registered|
|14|Software / Installation / Duplicate / Known|US01-CP-013|test_cp_013_frame_13_Software|DuplicateAssetIdentifierError|DuplicateAssetIdentifierError|

## Channel interactions

The second Lab 8 specification channels.txt produced channels.tsl. CP-015 runs ten subtests, counted as one unittest method. A new inventory is isolated with [single]. A missing physical model is isolated with [error]. Both use a laptop. The eight remaining frames cross Menu/Route, Laptop/Application and Other/Occupied. Other is a same-category record with a different identifier. The route calls use the validated route function directly. See workflow_traces.json for per-frame observations.

|Frame|Choices|Expected|Observed|
|---|---|---|---|
|1|{'Inventory': 'New'}|success|{'menu_visits': 2, 'answers': ['1', 'Laptop', 'Laptop', 'HQ', '2025-12-31', '', '', 'Dell', 'Latitude', 'SN1', '', '2027-12-31'], 'output': ['Registered HW-47CF5789D979: Laptop (Available).']}|
|2|{'title': 'Laptop', 'location': 'HQ', 'category': 'Hardware', 'asset_type': 'Laptop', 'manufacturer': 'Dell', 'serial_number': 'SN1', 'purchase_date': '2025-12-31', 'warranty_expiry': '2027-12-31'}|ValidationError|ValidationError|
|3|{'Channel': 'Menu', 'Kind': 'Laptop', 'Inventory': 'Other', 'Details': 'Complete'}|success|{'menu_visits': 2, 'answers': ['1', 'Laptop', 'Laptop', 'HQ', '2025-12-31', '', '', 'Dell', 'Latitude', 'SN1', '', '2027-12-31'], 'output': ['Registered HW-9B70D475B8C1: Laptop (Available).']}|
|4|{'Channel': 'Menu', 'Kind': 'Laptop', 'Inventory': 'Occupied', 'Details': 'Complete'}|duplicate|{'menu_visits': 2, 'answers': ['1', 'Laptop', 'Laptop', 'HQ', '2025-12-31', '', '', 'Dell', 'Latitude', 'SN1', '', '2027-12-31'], 'output': ['Error: Hardware identifier already registered']}|
|5|{'Channel': 'Menu', 'Kind': 'Application', 'Inventory': 'Other', 'Details': 'Complete'}|success|{'menu_visits': 2, 'answers': ['2', 'Application', 'Editor', 'HQ', '2025-12-31', '', '', 'Vendor', 'Editor', '1', 'APP1'], 'output': ['Registered SW-02DB26E71BDD: Editor (Available).']}|
|6|{'Channel': 'Menu', 'Kind': 'Application', 'Inventory': 'Occupied', 'Details': 'Complete'}|duplicate|{'menu_visits': 2, 'answers': ['2', 'Application', 'Editor', 'HQ', '2025-12-31', '', '', 'Vendor', 'Editor', '1', 'APP1'], 'output': ['Error: Software installation identifier already registered']}|
|7|{'Channel': 'Route', 'Kind': 'Laptop', 'Inventory': 'Other', 'Details': 'Complete'}|success|{'request': {'title': 'Laptop', 'location': 'HQ', 'category': 'Hardware', 'asset_type': 'Laptop', 'manufacturer': 'Dell', 'model': 'Latitude', 'serial_number': 'SN1', 'purchase_date': '2025-12-31', 'warranty_expiry': '2027-12-31'}, 'returned': 'HW-DA20814F31A0'}|
|8|{'Channel': 'Route', 'Kind': 'Laptop', 'Inventory': 'Occupied', 'Details': 'Complete'}|duplicate|{'request': {'title': 'Laptop', 'location': 'HQ', 'category': 'Hardware', 'asset_type': 'Laptop', 'manufacturer': 'Dell', 'model': 'Latitude', 'serial_number': 'SN1', 'purchase_date': '2025-12-31', 'warranty_expiry': '2027-12-31'}, 'status': 409}|
|9|{'Channel': 'Route', 'Kind': 'Application', 'Inventory': 'Other', 'Details': 'Complete'}|success|{'request': {'title': 'Editor', 'location': 'HQ', 'category': 'Software', 'asset_type': 'Application', 'vendor': 'Vendor', 'product': 'Editor', 'version': '1', 'installation_id': 'APP1', 'purchase_date': '2025-12-31'}, 'returned': 'SW-2301D469F342'}|
|10|{'Channel': 'Route', 'Kind': 'Application', 'Inventory': 'Occupied', 'Details': 'Complete'}|duplicate|{'request': {'title': 'Editor', 'location': 'HQ', 'category': 'Software', 'asset_type': 'Application', 'vendor': 'Vendor', 'product': 'Editor', 'version': '1', 'installation_id': 'APP1', 'purchase_date': '2025-12-31'}, 'status': 409}|
