"""Run the US-03 fault sample against temporary source copies."""
from check_registration_mutants import run_mutations

if __name__=="__main__":
    run_mutations(
        "wkpk1.test.whitebox.mutation_testing.test_us03_asset_search",
        "terminal/asset_manager.py",
        [
            ("ROR","1 <= size <= 100","1 <= size < 100"),
            ("ROR","1 <= size <= 100","0 <= size <= 100"),
            ("UOI","if record is None:","if record is not None:"),
        ],
        [
            ("AOR","offset:offset + limit","offset:offset - limit"),
            ("SVR","offset:offset + limit","offset:offset + offset"),
            ("ROR",'record["asset_id"] != asset_id','record["asset_id"] == asset_id'),
            ("COR",'record.get("category") != "Hardware" or not contains(record.get("model"), model)',
                   'record.get("category") != "Hardware" and not contains(record.get("model"), model)'),
            ("UOI","if not any(contains(record.get(field), search)","if any(contains(record.get(field), search)"),
        ],
    )
