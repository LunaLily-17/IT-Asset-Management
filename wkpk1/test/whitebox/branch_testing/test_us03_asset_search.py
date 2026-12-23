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

    @case("BR-004", SEARCH, "invalid category and offset, corrected to Software and zero", "one software row")
    def test_retry_filters_and_exit(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from unittest.mock import patch
        from terminal.asset_manager import AssetManagerMenu
        from terminal.ui import ExitApp

        menu = AssetManagerMenu({"user_id": "2", "full_name": "Manager"}, None)
        keys = ["invalid", "4", "", "unknown", "2", "", "", "", "", "", "", "bad", "0", "x"]
        output = StringIO()
        with patch("builtins.input", side_effect=keys), redirect_stdout(output), self.assertRaises(ExitApp):
            menu.run()
        text = output.getvalue()
        self.assertIn("Please enter a whole number", text)
        self.assertIn("Showing 1 of 1", text)
        self.assertIn(C, text)
        self.assertNotIn(A, text)
        self.assertNotIn("INST-30", text)

    @case("BR-005", DETAIL, "blank ID, cancellation and unknown ID", "retry then safe cancellation and lookup")
    def test_cancel_detail_and_recover(self):
        text = self.terminal("5", "", "b", "5", "missing", "5", A)
        self.assertIn("This field is required", text)
        self.assertIn("Cancelled.", text)
        self.assertIn("Asset not found", text)
        self.assertIn("Atlas", text)


class DisplayRecovery(Discovery):
    @case("BR-006",DETAIL,"long list, Boolean and absent fields","wrapped values preserve content")
    def test_wrapped_values(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from terminal.ui import details
        output = StringIO()
        with redirect_stdout(output):
            details({"aliases":["A"*35,"B"*35],"active":False,"tags":["one","two"],
                     "notes":None,"location":"X"*90},title="Inventory detail")
        for value in ("Inventory detail","- "+"A"*35,"- "+"B"*35,"no","one, two","X"*79+"…"):
            self.assertIn(value,output.getvalue())

    @case("BR-007",SEARCH,"cancel, invalid inventory and closed input","recover and exit safely")
    def test_terminal_recovery(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from unittest.mock import patch
        from terminal.asset_manager import AssetManagerMenu
        from terminal.ui import ExitApp, run_action, describe_error
        from models.asset_request import HardwareRegistrationRequest
        from wkpk1.test.registration import HW, db_json
        before = db_json.DB_FILE_PATH.read_bytes()
        output = StringIO()
        def invalid():
            HardwareRegistrationRequest(**(HW | {"title":""}))
        with redirect_stdout(output),patch("sys.stdin",StringIO("4\nb\n4\n")):
            run_action(invalid)
            run_action(service_fault)
            with self.assertRaises(ExitApp):
                AssetManagerMenu({"user_id":"42","full_name":"Manager"},None).run()
        self.assertIn("title",output.getvalue())
        self.assertIn("Cancelled",output.getvalue())
        self.assertIn("read failed",output.getvalue())
        self.assertEqual(describe_error(ValueError()),"ValueError")
        self.assertEqual(db_json.DB_FILE_PATH.read_bytes(),before)


def service_fault():
    raise OSError("read failed")
