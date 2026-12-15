from unittest.mock import patch
from wkpk1.test.discovery import A,B,C,ALL,SEARCH,Discovery,case,service


class Visits(list):
    def __iter__(self):
        self.visited=[]
        for record in super().__iter__():
            self.visited.append(record["asset_id"])
            yield record


class Loops(Discovery):
    """Observe the outer scan without replacing its filtering logic."""


def scan(size):
    def exercise(self):
        original=service.list_assets
        visits=[]
        def count():
            snapshot=Visits(original())
            visits.append(snapshot)
            return snapshot
        with patch.object(service,"list_assets",side_effect=count):
            self.query({"location":"north","limit":1},[k for k in ALL[:size] if k in (A,C)])
        self.assertEqual(len(visits),2)
        for snapshot in visits:
            self.assertCountEqual(snapshot.visited,ALL[:size])
        self.trace.append(dict(scan_counts=[len(v.visited) for v in visits]))
        output=self.terminal("3")
        self.assertIn(f"{size} record(s)" if size else "(no records)",output)
    exercise.__name__=f"test_visit_{size}_records"
    return case(f"L-{size+1:03}",SEARCH,"north, page size 1",f"{size} visits per scan",size)(exercise)


for size in range(4):
    setattr(Loops,f"test_visit_{size}_records",scan(size))


class ShortCircuit(Discovery):
    @case("L-005",SEARCH,"first, last and absent free-text matches","any stops after 1 or 12 field reads")
    def test_nested_field_loop(self):
        class Observed(dict):
            def get(self,key,default=None):
                self.reads.append(key)
                return super().get(key,default)
        row=Observed(service.get_asset(C))
        for term,count in ((C,1),("Code",2),("INST-30",12),("missing",12)):
            row.reads=[]
            with patch.object(service,"list_assets",return_value=[row]):
                found,total=service.search_assets(search=term)
            self.assertEqual(row.reads.pop(0),"location")  # separate pre-filter lookup
            self.assertEqual(len(row.reads),count)
            self.assertEqual(total,int(term!="missing"))
            self.assertEqual(len(found),total)
            self.trace.append(dict(term=term,fields=row.reads,observed=len(row.reads)))

    @case("L-006",SEARCH,"menu repeat after cancellation, lookup miss and page retry","no save, valid later searches still work")
    def test_menu_reentry(self):
        text=self.terminal("4","b","5","unknown","4","","Hardware","available","Office","Dell","lat","n-10","0","101","1","0","5",A,"5",C)
        self.assertIn("Cancelled.",text)
        self.assertIn("Asset not found",text)
        self.assertIn("Showing 1 of 1",text)
        self.assertEqual(text.count("Asset details"),2)
        self.detail("SW-MISSING")
        self.detail(B,"Birch")
