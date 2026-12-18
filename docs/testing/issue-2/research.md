# US-01 • Lecture 11 • Bounded symbolic execution

Symbolic variables are booleans for identifier and detail presence and physical type. Present strings are fixed valid representatives. A satisfiable assignment is replayed through validation and persistence. The complement of the four guards is UNSAT in this abstraction. The environment model starts with one existing key. It fixes dates to absent, valid menu answers and actor 42. It permits one collision and one atomic swap failure. Both categories share the lower tree. Duplicate rejection precedes allocation. See symbolic_execution.json for each model and observation.

```mermaid
flowchart TD
 I{Any ID?} -->|no| E[Reject ID]
 I -->|yes| P{Physical?}
 P -->|no| V[Valid VM]
 P -->|yes| M{Maker and model?}
 M -->|no| F[Reject details]
 M -->|yes| H[Valid physical]
 A{Menu choice} -->|Hardware| D{Duplicate?}
 A -->|Software| D
 D -->|yes| X[No write]
 D -->|no| C{Collision?}
 C -->|yes| R[Second draw]
 C -->|no| W{Swap fails?}
 R --> W
 W -->|yes| B[Rollback]
 W -->|no| S[Commit both records]
```

The models cover selected guards and the menu-to-service flow. They do not prove equivalence over arbitrary strings, dates, database sizes or retry counts. No separate proof is claimed for delegated helpers.

## US01-SE-003 • helper and environment contracts

All 21 scoped functions were observed by Python call profiling. Counts are distinct model paths reaching a function. They overlap. Six finite models add 33 replayed signatures. Names and iterations in symbolic_execution.json identify individual paths, input assignments, constraints, expected outcomes and results. The helper contracts exercise shared functions through their callers. A straight-line function has no independent branch to negate. For these functions the environment supplies the varying inputs or exception paths.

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

### Helper path trees

```mermaid
flowchart TD
 N{Present} -->|yes| F[Strip and casefold]
 N -->|no| Null[None]
 A{Actor supplied} -->|yes| Text[Convert actor to string]
 A -->|no| Empty[No actor]
 Text --> K{Detail supplied}
 Empty --> K
 K -->|yes| Include[Include detail]
 K -->|no| Omit[Omit detail]
 File{File exists} -->|no| Init[Initialize and save]
 File -->|yes| Root{Object root}
 Root -->|no| Err[ValueError]
 Root -->|yes| Collection{Object collection}
 Collection -->|no| Err
 Collection -->|yes| Load[Load defaults]
 Session{User ID supplied} -->|no| Key[KeyError]
 Session -->|yes| Type{Chosen type}
 Type -->|HW| H{Cancel}
 Type -->|SW| W{Cancel}
 W -->|no| SW[Store software]
 H -->|yes| Back[Cancel and logout]
 W -->|yes| Back
 H -->|no| V{Virtual}
 V -->|yes| VM[Omit physical details]
 V -->|no| HW[Require details]
 Supported{Request supported} -->|no| Fail[TypeError]
 Supported -->|yes| Category{Category}
 Category -->|HW| PurchaseH{Purchase supplied}
 Category -->|SW| PurchaseS{Purchase supplied}
 PurchaseH -->|ISO or absent| Warranty{Warranty supplied}
 Warranty -->|ISO or absent| Dup{Second key matches}
 PurchaseS -->|ISO or absent| Dup
 Dup -->|yes| Conflict[HTTP 409]
 Dup -->|no| Create[New asset]
```

The retry and swap tree above covers the persist contract. For each finite model, solve each distinct guard prefix with Z3 and replay on isolated data. The UNSAT check applies only to the original validator model.

# US-01 • Lecture 11 • Concolic testing

The reference mini_concolic.py shadow and prefix reversal design is adapted to the real validator. Starting with five false flags, truth tests record only evaluated predicates. Each new prefix negates one predicate and retains all prior predicates. Z3 supplies concrete inputs. Each shadow result is checked against the unwrapped method on actual fields. Nine short-circuit traces were observed.

The second model starts with all four environment flags false. Flag order is software, duplicate, collision, disk failure. Actual dispatch, captured rejection, UUID draws and swap outcomes determine predicates. Ten distinct traces occurred. This is an observed environment model, not symbolic interpretation of library internals. See concolic_testing.json for each distinct path, predecessor, flip, solver result, inputs and observations. Repeated signatures are suppressed. No exhaustive unbounded claim is made.

## US01-CO-003 • helper and environment contracts

All 21 scoped functions were observed by Python call profiling. Counts are distinct model paths reaching a function. They overlap. Six finite models add 33 replayed signatures. Names and iterations in concolic_testing.json identify individual paths, input assignments, constraints, expected outcomes and results. The helper contracts exercise shared functions through their callers. A straight-line function has no independent branch to negate. For these functions the environment supplies the varying inputs or exception paths.

The shared 21-function contract table and modelling bounds above also apply to the concolic replay.

Each helper exploration starts with false flags. The test infers evaluated predicates from actual return values, calls, exceptions and stored records, checks them against the model, negates each evaluated predicate under its prefix, solves and reruns. This is contract-level concolic testing with observed predicates. Only the validator's separate shadow test captures operator-level predicates. The six helper models overlap the earlier two models, so signature counts cannot be summed as unique production paths.
