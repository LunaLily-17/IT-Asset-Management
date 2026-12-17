from wkpk1.test.discovery import A,B,C,ALL,SEARCH,DETAIL,Discovery,case,service


class Sensitivity(Discovery):
    @case("M-001",SEARCH,"reversed insertion, middle and final slices","stable order with unpaged total")
    def test_slice_arithmetic(self):
        self.query({"limit":1,"offset":1},ALL)
        self.query({"limit":1,"offset":3},ALL)
        output=self.terminal("3")
        self.assertLess(output.index(A),output.index(B))
        self.assertEqual(len(service.list_assets("Hardware")),2)
        self.assertEqual(len(service.list_assets("Software")),1)

    @case("M-002",SEARCH,"case changes, conflicting hardware filters","reject relaxed or inverted predicates")
    def test_changed_predicates(self):
        self.query(dict(category="Hardware",status="aVAILable",location="oFfIce",manufacturer="dEL",model="LAt",search="n-10"),[A])
        for field in ("manufacturer","model","location","status","search"):
            self.query({field:"NO-MATCH"},[])
        self.query({"asset_id":B},[B])

    @case("M-003",DETAIL,"unknown and known IDs plus limits","detect inverted None and inclusive bound changes")
    def test_lookup_and_limit_guards(self):
        self.detail(A,"Atlas")
        self.detail(C,"Code")
        self.detail("unknown")
        from terminal.asset_manager import page_size
        for size in ("0","101"):
            with self.assertRaises(ValueError):
                page_size(size)
        try:
            self.assertEqual(page_size("100"),100)
        except ValueError:
            self.fail("Upper bound incorrectly rejected")
        self.assertIn("Showing 3 of 3",self.terminal("4",*([""]*7),"0","101","100","0"))
