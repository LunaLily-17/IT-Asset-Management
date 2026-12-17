from itertools import product
from wkpk1.test.discovery import A,B,C,ALL,SEARCH,DETAIL,Discovery,case,service


class Conditions(Discovery):
    @case("CT-001",SEARCH,"seven active gates, single mismatches and omission","Atlas only when every specified predicate holds")
    def test_conjunctive_rejections(self):
        good=dict(asset_id=A,category="Hardware",status="available",location="north",
                  manufacturer="dell",model="lat",search="n-10")
        bad=dict(asset_id=B,category="Software",status="lost",location="south",
                 manufacturer="hp",model="pro",search="inst")
        self.query(good,[A])
        for key,value in bad.items():
            self.query(dict(good,**{key:value}),[])
            self.query({k:v for k,v in good.items() if k!=key},[A])

    @case("CT-002",SEARCH,"manufacturer and model presence × category × match","software excluded for any hardware field")
    def test_hardware_guards(self):
        for manufacturer,model in product((None,"ell","missing"),(None,"lat","missing")):
            params={k:v for k,v in dict(manufacturer=manufacturer,model=model).items() if v}
            expected=ALL if not params else [] if "missing" in params.values() else [A]
            self.query(params,expected)
        for category,expected in (("Hardware",[A,B]),("Software",[C]),(None,ALL)):
            self.assertEqual(sorted(r["asset_id"] for r in service.list_assets(category)),expected)

    @case("CT-003",DETAIL,"prefix, existence and chained page-size conditions","only known IDs render and size must be in range")
    def test_id_and_range_conditions(self):
        for key,title in ((A,"Atlas"),(C,"Code"),("SW-NO",None),("X",None)):
            self.detail(key,title)
        text=self.terminal("3","4",*([""]*7),"0","101","100","0")
        self.assertEqual(text.count("Page size must"),2)
