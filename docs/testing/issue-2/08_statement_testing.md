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
