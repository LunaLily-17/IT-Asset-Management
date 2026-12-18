# Search function contracts

Original design mapping. See [measured function coverage](../function_coverage.csv) for the current scope.

|Path → callable|Inputs and precondition|Result and exceptions|Decisions and loops|Design and prior gaps|
|---|---|---|---|---|
|terminal/asset_manager.py → all_assets|none|sorted permitted list, schema validation may reject malformed rows|project each record|EP BV L S SE CO, new, empty to over 1000|
|same → page_size|text|1–100 or ValueError|chained range comparison|EP BV C B S SE CO, new|
|same → AssetManagerMenu.run|session, user service|dispatch until Logout or ExitApp|delegated menu loop|EP L S SE CO, US-01 covers only existing actions|
|same → AssetManagerMenu.list_assets|none|table or no records|delegated rendering|EP L S SE CO, new|
|same → AssetManagerMenu.search_assets|optional prompt answers|matching page and total, Back cancels|prompt validation delegated|EP BV CP R C L S B M SE CO, new|
|same → AssetManagerMenu.view_asset|typed ID|permitted details or LookupError|missing record|EP C B S SE CO, new|
|services/asset_service.py → get_asset|ID|detached record or None|HW/SW prefix or other|EP C B S SE CO, BR03, BB12–13, missing isolation|
|same → list_assets|optional canonical category|detached internal records|category and collection iteration|EP C L B S SE CO, no snapshot checks|
|same → search_assets|ID, category, status, location, make, model, term, limit, offset|sorted page and pre-page count|AND filters, early continue, record iteration and any|all, BB01–20 and WB01–06 lack exact ID and nested isolation|
|same → search_assets.contains|value, nullable needle|Boolean|absent or folded substring|EP C B S M SE CO, nested helper|
|routes/asset.py → get_assets|validated query and response|list with count, limit and offset headers, 422 before handler on invalid query|delegated filtering|EP BV CP R C L S B M SE CO, add exact ID and header checks|
|same → get_asset_by_id|canonical path ID|permitted record or HTTP 404|None guard|EP C B S SE CO, BB12–13, BB18|
