"""US-03 • isolated registration fixtures, read-only guard and case evidence."""
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path
from unittest.mock import patch
from uuid import UUID

from fastapi import FastAPI
from fastapi.testclient import TestClient

from routes.asset import router
from terminal.asset_manager import AssetManagerMenu
from terminal.ui import Logout
from wkpk1.test.registration import (
    HW, SW, Registration, HardwareRegistrationRequest, SoftwareRegistrationRequest,
    db_json, service,
)

DOCS=Path(__file__).resolve().parents[2]/"docs/testing/issue-4"
A="HW-"+"A"*12
B="HW-"+"B"*12
C="SW-"+"C"*12
ALL=[A,B,C]
FIELDS=("asset_id","category","status","location","manufacturer","model","search","limit","offset")
API=("routes/asset.py","module","get_assets")
SEARCH=("services/asset_service.py","module","search_assets")
MENU=("terminal/asset_manager.py","AssetManagerMenu","search_assets")
DETAIL=("terminal/asset_manager.py","AssetManagerMenu","view_asset")
LIST=("terminal/asset_manager.py","module","all_assets")


def case(key, target, inputs, expected, size=3):
    """Attach the design and independent oracle to each method for CSV export."""
    def decorate(fn):
        fn.case_id="US03-"+key
        fn.target=target
        fn.inputs=inputs
        fn.precondition=f"{size} registered assets, isolated JSON"
        fn.expected=expected
        fn.__doc__=f"{fn.case_id} #4 {fn.__module__.split('.')[-2]} {target[-1]} • {fn.__name__} • {fn.precondition} • {inputs} → {expected}"
        return fn
    return decorate


class Discovery(Registration):
    def setUp(self):
        super().setUp()
        self.trace=[]
        app=FastAPI()
        app.include_router(router)
        self.client=self.enterContext(TestClient(app))
        self.menu=AssetManagerMenu({"user_id":42,"full_name":"Test Manager"},None)
        size=self.size
        # Insert B before A to distinguish sorting from storage order.
        rows=[(A,dict(HW,title="Atlas",location="North Office",serial_number="N-10")),
              (B,dict(HW,title="Birch",location="South Office",manufacturer="HP",model="ProLiant",serial_number="S-20")),
              (C,dict(SW,title="Code",location="North Lab",installation_id="INST-30"))]
        for key,fields in reversed(rows[:size]):
            cls=SoftwareRegistrationRequest if key==C else HardwareRegistrationRequest
            with patch.object(service,"uuid4",return_value=UUID(hex=key[3:]+"0"*20)):
                record=service.register_asset(cls(**fields),42)
            self.assertEqual(key,record["asset_id"])
            record["private_note"]={"values":["HIDDEN"]}
        if size>3:
            template=db_json.DB["hardware_assets"][A]
            for index in range(size-3):
                key=f"HW-{index:012X}"
                db_json.DB["hardware_assets"][key]=dict(template,asset_id=key,serial_number=f"extra-{index}")
        db_json.save_db()
        before=deepcopy(db_json.DB)
        disk=db_json.DB_FILE_PATH.read_bytes()
        save=self.enterContext(patch.object(db_json,"save_db",side_effect=AssertionError("Discovery wrote to storage")))
        self.addCleanup(self.assertEqual,db_json.DB,before)
        self.addCleanup(lambda:self.assertEqual(db_json.DB_FILE_PATH.read_bytes(),disk))
        self.addCleanup(save.assert_not_called)

    @property
    def size(self):
        return int(getattr(self,self._testMethodName).precondition.split()[0])

    def terminal(self,*keys):
        output=StringIO()
        with patch("terminal.ui._interactive",return_value=True),patch("builtins.input",side_effect=[*keys,"0"]) as prompt, redirect_stdout(output),self.assertRaises(Logout):
            self.menu.run()
        self.assertEqual(prompt.call_count,len(keys)+1)
        text=output.getvalue()
        self.assertNotIn("Something went wrong",text)
        self.assertNotIn("HIDDEN",text)
        self.assertNotIn("Installation id",text)
        self.assertNotIn("Assigned employee",text)
        self.trace.append(dict(keys=keys,output=[line.strip() for line in text.splitlines() if "Showing " in line or "Error:" in line or "record" in line]))
        return text

    def query(self,params,expected,code=200,cli=True):
        response=self.client.get("/assets",params=params)
        self.assertEqual(response.status_code,code)
        if code!=200:
            self.assertTrue(response.json()["detail"])
            self.trace.append(dict(params=params,status=code))
            return
        limit=params.get("limit",50)
        start=params.get("offset",0)
        page=expected[start:start+limit]
        rows=response.json()
        actual=[row["asset_id"] for row in rows]
        self.assertEqual(actual,page)
        for k,v in (("X-Limit",limit),("X-Offset",start),("X-Total-Count",len(expected))):
            self.assertEqual(response.headers[k],str(v))
        for name in ("installation_id","assigned_employee_id","private_note","HIDDEN"):
            self.assertNotIn(name,response.text)
        self.trace.append(dict(params=params,expected=page,actual=actual,total=len(expected)))
        if cli:
            text=self.terminal("4",*(str(params.get(k,"")) for k in FIELDS))
            self.assertIn(f"Showing {len(page)} of {len(expected)} matching assets.",text)
            displayed=[line.split()[0] for line in text.splitlines() if line.strip().startswith(("HW-","SW-"))]
            self.assertEqual(displayed,page)

    def detail(self,key,title=None):
        response=self.client.get("/assets/"+key)
        text=self.terminal("5",key.lower())
        self.assertEqual(response.status_code,404 if title is None else 200)
        if title is None:
            self.assertEqual(response.json()["detail"],"Asset not found")
            self.assertIn("Asset not found",text)
        else:
            self.assertEqual(response.json()["title"],title)
            self.assertIn(title,text)
            for value in ("HIDDEN","INST-30","private_note","assigned_employee_id","installation_id"):
                self.assertNotIn(value,response.text+text)
        self.trace.append(dict(id=key,status=response.status_code,title=response.json().get("title")))


def queries(cls,label,scenarios):
    for i,(purpose,size,params,expected) in enumerate(scenarios,1):
        def check(self,params=params,expected=expected):
            self.query(params,expected,422 if expected is None else 200)
        check.__name__=f"test_{label.lower()}_{i:03}_{purpose}"
        check.__module__=cls.__module__
        setattr(cls,check.__name__,case(f"{label}-{i:03}",API,params if params else "no filters",
                                      "422" if expected is None else dict(matches=expected),size)(check))
