# Registration function contracts

Original design mapping. See [measured function coverage](../function_coverage.csv) for the current scope.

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
