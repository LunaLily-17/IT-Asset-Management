# US-01 • GitHub #2 • wkpk1

Base 19902de, feature/2-terminal-asset-registration. Compared with the terminal-only reference. Only registration is exposed. The menu has two direct actions. The target uses the existing transaction and audit factory. Available is mandatory in a saved record and defaulted on input for compatibility. The API has no actor supplied. Request validation precedes service calls. Identifier scope follows the existing separate hardware and software collections.

EP, BV, CP and R mean equivalence, boundary, category and random testing. C, L, S, B and M mean condition, loop, statement, branch and mutation. SE and CT mean symbolic and concolic. S and SE apply throughout. CT applies to decisions including dependency outcomes. R and M need controlled dependencies and observable faults. Blank limits mean no numeric or length boundary is specified. No local predicate means no local C or B combination. No repetition means no L. The table records design scope, not measured coverage.

|Path and callable|Inputs and precondition|Expected effect or exception|Decision and repetition|Additional design|Existing evidence and gap before this suite|
|---|---|---|---|---|---|
|terminal/asset_manager.py AssetManagerMenu.__init__|session, users, logged in|bind actor or KeyError|straight line|EP|CLI success, absent key|
|same run|authenticated session|two actions, logout via Logout|delegated menu loop|EP CP L|CLI smoke, action routing|
|same _common_fields|prompt stream|shared dict or Back|delegated prompts|EP BV CP|optional blanks, dates|
|same register_hardware|terminal answers|HW confirmation or validation error|physical twice|EP CP C B|physical, VM gap|
|same register_software|terminal answers|SW confirmation or validation error|straight line|EP CP|success, cancellation|
|services/asset_service.py _normalise|nullable text|trimmed casefold or None|present|EP C B R M|duplicates, null|
|same _generate_asset_id|prefix, collection|fresh prefixed ID|collision retry loop|CP C L B M|BR05, repeated collisions|
|same _save_registration|collection, record, actor under lock|asset plus audit or rollback on IO error|transaction outcome|EP CP B M|CLI and API, actor detail|
|same register_hardware|validated request, optional actor|record or DuplicateAssetIdentifierError|two optional identifiers, inventory intersection loop|EP CP C L B R M|CP and BR, scan length|
|same register_software|validated request, optional actor|record or duplicate|any installation match loop|EP CP C L B R M|CP and BR, short circuit|
|same register_asset|request, optional actor|dispatch or TypeError|two isinstance checks|EP CP C B R M|BR04, both actors|
|models/asset_request.py HardwareRegistrationRequest.validate_hardware|parsed fields|self or ValueError|serial OR alternative, physical AND missing details|EP CP C B R M|decision table, full combinations|
|same BaseRegistrationRequest and subclasses (schemas)|raw mapping|validated request or ValidationError|nonblank, lengths, cost, types, status|EP BV CP R|boundary suite, forbidden fields|
|models/asset_schema.py BaseAsset.to_dict|asset|JSON-ready purchase date|date present|EP C B M|stored dates|
|same HardwareAsset.to_dict|hardware|JSON-ready warranty|date present|EP C B M|warranty gap|
|routes/asset.py create_asset|validated request|201 or HTTP 409|catch duplicate|EP CP B M|isolated API tests, main import blocked|
|services/asset_service.py get_asset (shared)|ID|record or None|HW and SW prefix|EP C B|BR03 and retrieval|
|services/audit_service.py new_audit_entry (shared)|event, actor, details|event dict|actor present, filter None in details loop|EP C L B|CLI actor, null actor|
|same utc_now and models/asset_schema.py utc_now (shared)|clock|UTC datetime and ISO string respectively|straight line|EP|timestamp checks, clock control|
|database/db_json.py _empty_db (shared)|collection names|empty maps|fixed comprehension|L|fixture, fixed size|
|same load_db (shared)|path|inventory or ValueError|exists, root, collection loop|EP CP C L B|BR07–08, message case|
|same save_db (shared)|serializable DB|atomic swap or IO error|finally cleanup|EP B|BR09, persisted contents|
|same transaction (shared)|mutation block|save or rollback|exception|EP B|BR01–02, audit rollback|

Shared terminal/app.py run_session and terminal/ui.py run_menu, run_action, ask, ask_choice, ask_date and ask_float provide routing, retry, parsing and cancellation. They predate this story. Assignment, search, authentication and employee code are outside the registration target. Existing wkpk1 pytest packages are retained. The legacy client fixture imports main, whose employee router imports a missing service symbol.


## Measured reach by technique

The columns show executed lines over executable lines per scoped function, including calls made by setup or shared flows. They do not establish the strength of an assertion. EP, BV, CP, R, C, L, S, B, M, SE and CT follow the legend above. See 11 and 12 for model assumptions. See 05 for generated results, which are excluded here.

|Function|EP|BV|CP|R|C|L|S|B|M|SE|CT|
|---|---|---|---|---|---|---|---|---|---|---|---|
|services/asset_service.py:_normalise|1/1|1/1|1/1|1/1|1/1|1/1|1/1|1/1|1/1|1/1|1/1|
|services/asset_service.py:_generate_asset_id|4/4|4/4|4/4|4/4|4/4|4/4|4/4|4/4|4/4|4/4|4/4|
|services/asset_service.py:_save_registration|5/5|5/5|5/5|5/5|5/5|5/5|5/5|5/5|5/5|5/5|5/5|
|services/asset_service.py:register_asset|4/5|4/5|4/5|4/5|5/5|4/5|5/5|5/5|4/5|5/5|5/5|
|services/asset_service.py:register_hardware|10/10|10/10|10/10|10/10|10/10|10/10|10/10|10/10|10/10|10/10|10/10|
|services/asset_service.py:register_software|8/8|8/8|8/8|8/8|8/8|8/8|8/8|8/8|8/8|8/8|8/8|
|terminal/asset_manager.py:AssetManagerMenu.__init__|2/2|2/2|2/2|2/2|2/2|2/2|2/2|2/2|2/2|2/2|2/2|
|terminal/asset_manager.py:AssetManagerMenu.run|1/1|1/1|1/1|1/1|1/1|1/1|1/1|1/1|1/1|1/1|1/1|
|terminal/asset_manager.py:AssetManagerMenu._common_fields|1/1|1/1|1/1|1/1|1/1|1/1|1/1|1/1|1/1|1/1|1/1|
|terminal/asset_manager.py:AssetManagerMenu.register_hardware|6/6|6/6|6/6|6/6|6/6|6/6|6/6|6/6|6/6|6/6|6/6|
|terminal/asset_manager.py:AssetManagerMenu.register_software|6/6|6/6|6/6|6/6|6/6|6/6|6/6|6/6|6/6|6/6|6/6|
|models/asset_request.py:HardwareRegistrationRequest.validate_hardware|5/5|5/5|5/5|5/5|5/5|4/5|5/5|5/5|5/5|5/5|5/5|
|models/asset_schema.py:BaseAsset.to_dict|4/4|4/4|4/4|4/4|4/4|4/4|4/4|4/4|4/4|4/4|4/4|
|models/asset_schema.py:HardwareAsset.to_dict|4/4|4/4|4/4|4/4|4/4|4/4|4/4|4/4|4/4|4/4|4/4|
|database/db_json.py:_empty_db|1/1|1/1|1/1|1/1|1/1|1/1|1/1|1/1|1/1|1/1|1/1|
|database/db_json.py:load_db|18/18|16/18|16/18|16/18|18/18|17/18|18/18|18/18|16/18|18/18|18/18|
|database/db_json.py:save_db|11/11|11/11|11/11|11/11|11/11|11/11|11/11|11/11|11/11|11/11|11/11|
|database/db_json.py:transaction|5/9|5/9|5/9|5/9|5/9|5/9|9/9|9/9|5/9|9/9|9/9|
|services/audit_service.py:new_audit_entry|5/5|5/5|5/5|5/5|5/5|5/5|5/5|5/5|5/5|5/5|5/5|
|services/audit_service.py:utc_now|1/1|1/1|1/1|1/1|1/1|1/1|1/1|1/1|1/1|1/1|1/1|
|routes/asset.py:create_asset|4/4|4/4|4/4|4/4|4/4|4/4|4/4|4/4|4/4|4/4|4/4|
