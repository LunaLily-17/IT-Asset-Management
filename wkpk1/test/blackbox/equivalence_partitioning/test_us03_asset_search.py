from wkpk1.test.discovery import A,B,C,ALL,API,DETAIL,Discovery,case,queries


class Partition(Discovery):
    @case("EP-101",DETAIL,"canonical, lowercase terminal and absent IDs","permitted HW/SW or 404")
    def test_detail_classes(self):
        self.detail(A,"Atlas")
        self.detail(C,"Code")
        self.detail("HW-UNKNOWN")
        self.detail("UNKNOWN")
        self.assertEqual(self.client.get("/assets/"+A.lower()).status_code,404)

    @case("EP-102",API,"blank or omitted query","422 for explicit empty values")
    def test_explicit_empty(self):
        for field in ("asset_id","category","status","location","manufacturer","model","search"):
            self.query({field:""},[],422)


# IDs require exact matches. Text search accepts fragments but must exclude private fields.
queries(Partition,"EP",[
 ("empty",0,{},[]),("one",1,{},[A]),("unfiltered",3,{},ALL),
 ("hardware",3,dict(category="Hardware"),[A,B]),("software",3,dict(category="Software"),[C]),
 ("category_case",3,dict(category="hardware"),None),
 ("exact_id",3,dict(asset_id=B),[B]),("partial_id",3,dict(asset_id="HW-"),[]),
 ("id_case",3,dict(asset_id=A.lower()),[]),("identifier_text",3,dict(search="hw-a"),[A]),
 ("status_exact",3,dict(status="aVAilABle"),ALL),("status_prefix",3,dict(status="avail"),[]),
 ("location",3,dict(location="oRtH"),[A,C]),("manufacturer",3,dict(manufacturer="eLL"),[A]),
 ("model",3,dict(model="LIANT"),[B]),("product",3,dict(search="ediTOR"),[C]),
 ("serial",3,dict(search="n-10"),[A]),("installation",3,dict(search="inst-30"),[C]),
 ("private_text",3,dict(search="HIDDEN"),[]),
 ("intersection",3,dict(category="Hardware",status="available",location="office",manufacturer="hp",model="pro",search="s-20"),[B]),
 ("conflict",3,dict(asset_id=C,manufacturer="hp"),[]),
 ("software_model",3,dict(category="Software",model="Editor"),[])])
