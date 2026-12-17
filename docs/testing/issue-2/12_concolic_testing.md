# US-01 • Lecture 11 • Concolic testing

The reference mini_concolic.py shadow and prefix reversal design is adapted to the real validator. Starting with five false flags, truth tests record only evaluated predicates. Each new prefix negates one predicate and retains all prior predicates. Z3 supplies concrete inputs. Each shadow result is checked against the unwrapped method on actual fields. Nine short-circuit traces were observed.

The second model starts with all four environment flags false. Flag order is software, duplicate, collision, disk failure. Actual dispatch, captured rejection, UUID draws and swap outcomes determine predicates. Ten distinct traces occurred. This is an observed environment model, not symbolic interpretation of library internals. See concolic_testing.json for each distinct path, predecessor, flip, solver result, inputs and observations. Repeated signatures are suppressed. No exhaustive unbounded claim is made.

## US01-CO-003 • helper and environment contracts

All 21 scoped functions were observed by Python call profiling. Counts are distinct model paths reaching a function. They overlap. Six finite models add 33 replayed signatures. Names and iterations in concolic_testing.json identify individual paths, input assignments, constraints, expected outcomes and results. The helper contracts exercise shared functions through their callers. A straight-line function has no independent branch to negate. For these functions the environment supplies the varying inputs or exception paths.

|Production function|Contract or decision|Models|Signatures|
|---|---|---|---|
|services.asset_service._normalise|Nullable input → None or trimmed Unicode casefold|menu, normalise, persist, route|21|
|services.asset_service._generate_asset_id|First key occupied → retry once, otherwise first draw|menu, persist, route|19|
|services.asset_service._save_registration|Save both entries or roll back both on failed swap|menu, persist, route|19|
|services.asset_service.register_asset|Hardware, software or unsupported object|menu, route|16|
|services.asset_service.register_hardware|Normalized hardware match → reject, otherwise store|menu, persist, route|14|
|services.asset_service.register_software|Installation match → reject, otherwise store|menu, route|5|
|terminal.asset_manager.AssetManagerMenu.__init__|Session key exists → actor binding, otherwise KeyError|menu|6|
|terminal.asset_manager.AssetManagerMenu.run|Selected action then logout, with cancellation or completion|menu|5|
|terminal.asset_manager.AssetManagerMenu._common_fields|Back at title raises Back, valid fixed answers produce shared fields|menu|5|
|terminal.asset_manager.AssetManagerMenu.register_hardware|Physical details required, VM details optional, cancellation propagates|menu|3|
|terminal.asset_manager.AssetManagerMenu.register_software|Cancelled or completed prompts, installation stored|menu|2|
|models.asset_request.HardwareRegistrationRequest.validate_hardware|Identifier and physical details guards, see model 001|menu, persist, route|14|
|models.asset_schema.BaseAsset.to_dict|Purchase date absent or ISO formatted|menu, persist, route|19|
|models.asset_schema.HardwareAsset.to_dict|Warranty absent or ISO formatted in addition to purchase date|menu, persist, route|14|
|database.db_json._empty_db|Fixed collection keys and fresh empty maps on missing file|storage|1|
|database.db_json.load_db|Missing, malformed root, malformed collection or valid object|persist, route, storage|12|
|database.db_json.save_db|Atomic replace succeeds or raises, temporary file cleanup|menu, persist, route, storage|20|
|database.db_json.transaction|Normal save or restoration of pre-swap state|menu, persist, route|19|
|services.audit_service.new_audit_entry|Actor present or absent, nullable details filtered|actor, menu, persist, route|23|
|services.audit_service.utc_now|UTC offset observed through event timestamp, real clock remains concrete|actor, menu, persist, route|23|
|routes.asset.create_asset|Valid route input returns record or duplicate becomes HTTP 409|route|12|

The storage model uses one representative invalid collection. The route model binds nonblank inputs to fixed examples and models dates by presence. Terminal actions use one choice and logout. Persistence has at most one occupied UUID before success and one optional disk fault. The audit model controls actor and one optional detail. The profile records call membership rather than every instruction. Filesystem operations, UUID generation, Unicode normalization, timestamps and Pydantic internals remain concrete. No claim extends to arbitrary loops, all dates, all corrupt files or multiple processes.

Each helper exploration starts with false flags. The test infers evaluated predicates from actual return values, calls, exceptions and stored records, checks them against the model, negates each evaluated predicate under its prefix, solves and reruns. This is contract-level concolic testing with observed predicates. Only the validator's separate shadow test captures operator-level predicates. The six helper models overlap the earlier two models, so signature counts cannot be summed as unique production paths.
