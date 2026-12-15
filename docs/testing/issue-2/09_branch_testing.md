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

The 28 counted branch opportunities are coverage.py arcs across the declared function set. Boolean combinations and exceptions may have no separate arc. See 06 and the solver traces for that evidence.
