from wkpk1.test.discovery import A,B,C,ALL,SEARCH,LIST,DETAIL,Discovery,case,service


class Branches(Discovery):
    @case("BR-001",LIST,"both categories, all and no rows","snapshot branches and stable sorted table")
    def test_collection_dispatch(self):
        for category,ids in ((None,ALL),("Hardware",[A,B]),("Software",[C])):
            self.assertEqual(sorted(r["asset_id"] for r in service.list_assets(category)),ids)
        output=self.terminal("3")
        self.assertLess(output.index(A),output.index(B))
        self.assertLess(output.index(B),output.index(C))

    @case("BR-002",DETAIL,"HW, SW and unsupported prefix, missing HW","both handler outcomes")
    def test_lookup_exits(self):
        for key,title in ((A,"Atlas"),(C,"Code"),("BAD",None),("HW-999",None)):
            self.detail(key,title)

    @case("BR-003",SEARCH,"each filter alone with matching and rejected records","every gate accepts and rejects where feasible")
    def test_alternative_paths(self):
        for field,value,ids in (("asset_id",C,[C]),("category","Hardware",[A,B]),
             ("status","lost",[]),("location","south",[B]),("manufacturer","HP",[B]),
             ("model","lat",[A]),("search","Code",[C])):
            self.query({field:value},ids)
        self.query({},ALL)
        self.assertIn("Showing 1 of 3",self.terminal("4",*([""]*7),"101","1","2"))
