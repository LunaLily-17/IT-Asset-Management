# US-03 • Issue #4 • Read-only discovery

Base ccbfdaa contains the pending registration work. Development was at 19902de. The reference offers a 1,000-record search, numbered picker and raw detail display. The target already supports GET /assets and GET /assets/{asset_id}. It lacked terminal actions and a list query for exact asset ID. Internal lookups and lists previously exposed live references. Keep registration choices 1 and 2 intact. No new lifecycle operations or audit writes.

Each row assumes a loaded inventory and authorized Asset Manager unless specified. EP = partitions, BV = boundaries, CP = TSL, R = random, C = condition, L = loops, S = statement, B = branch, M = mutation, SE = symbolic and CO = concolic. S applies throughout. SE and CO cover the bounded workflows and call paths. No local predicate means no independent condition to flip. No loop means no trip count to vary. BV needs an actual input or sequence boundary. R and M focus on observable faults in filtering, order and pagination.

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

Shared UI parsing, existing schema validation, authentication, JSON loading and registration belong to the existing application. Registration seeds test data only. The route schema and terminal details exclude assignment data, installation identifiers and arbitrary stored fields. Existing BB11 permits installation ID as a search term. API ID lookup is case-sensitive. Terminal detail lookup normalizes typed IDs to uppercase. Blank terminal filters are omitted. Invalid category casing at the API returns 422. Search filters combine with AND before pagination.
