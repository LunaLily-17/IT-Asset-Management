from wkpk1.test.discovery import A,B,C,ALL,MENU,LIST,Discovery,case,queries
from terminal.asset_manager import all_assets


class Boundaries(Discovery):
    @case("BV-101",LIST,"1001 assets","no reference cap, all 1001 visible",1001)
    def test_unbounded_listing(self):
        ids=[r["asset_id"] for r in all_assets()]
        self.assertEqual(len(set(ids)),1001)
        self.assertEqual(ids,sorted(ids))
        self.assertIn("1001 record(s)",self.terminal("3"))
        self.query({"offset":1000,"limit":1},ids)

    @case("BV-102",MENU,"non-number, 0, 101, 1 and offset -1 then 0","re-prompt until first row")
    def test_prompt_retry(self):
        text=self.terminal("4",*([""]*7),"bad","0","101","1","-1","0")
        self.assertEqual(text.count("Page size must"),2)
        self.assertIn("Showing 1 of 3",text)
        self.assertIn(A,text)

    @case("BV-103",LIST,"101 assets, default and maximal page","50, 100 and final 1",101)
    def test_maximum_page(self):
        ids=[f"HW-{i:012X}" for i in range(98)]+ALL
        for params in ({},{"limit":100},{"limit":100,"offset":100}):
            self.query(params,ids)


queries(Boundaries,"BV",[(f"limit_{n}" if n>=0 else "below",3,dict(limit=n),ALL if 1<=n<=100 else None)
                         for n in (0,1,2,50,99,100,101)]+
                        [(f"offset_{n}" if n>=0 else "negative",3,dict(offset=n),ALL if n>=0 else None)
                         for n in (-1,0,1,2,3,4)])
