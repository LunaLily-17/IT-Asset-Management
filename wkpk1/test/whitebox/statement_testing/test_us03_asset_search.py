from wkpk1.test.discovery import A,B,C,ALL,SEARCH,LIST,DETAIL,Discovery,case,service
from terminal.asset_manager import all_assets


class Statements(Discovery):
    @case("ST-001",LIST,"mixed inventory and nested result edits","sorted public list and detached service copies")
    def test_projection_and_copies(self):
        public=all_assets()
        self.assertEqual([r["asset_id"] for r in public],ALL)
        self.assertNotIn("HIDDEN",str(public))
        self.assertNotIn("installation_id",str(public))
        for row in (service.get_asset(A),service.list_assets("Hardware")[0],
                    service.list_assets("Software")[0],service.search_assets()[0][0]):
            row["private_note"]["values"].clear()
            row["title"]="mutated copy"
        self.assertIn("3 record(s)",self.terminal("3"))
        self.detail(A,"Atlas")
        self.detail(C,"Code")
        self.detail("XX-1")

    @case("ST-002",SEARCH,"mismatched filters and success","each continue, append and slice executes")
    def test_rejection_statements(self):
        for field in ("asset_id","status","location","manufacturer","model","search"):
            self.query({field:"impossible"},[])
        self.query({"category":"Hardware","search":"office","offset":1},[A,B])
        output=self.terminal("4",*([""]*7),"0","1","0")
        self.assertIn("Page size must",output)

    @case("ST-003",DETAIL,"GET OpenAPI","ID, page limits and 404 documented")
    def test_public_contract(self):
        paths=self.client.get("/openapi.json").json()["paths"]
        fields={p["name"]:p["schema"] for p in paths["/assets"]["get"]["parameters"]}
        self.assertIn("asset_id",fields)
        self.assertEqual(fields["limit"]["maximum"],100)
        self.assertEqual(fields["offset"]["minimum"],0)
        self.assertIn("404",paths["/assets/{asset_id}"]["get"]["responses"])
