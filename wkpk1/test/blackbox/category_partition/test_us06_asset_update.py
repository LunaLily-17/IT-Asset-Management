from wkpk1.test.asset_update import Update, life


class CategoryFields(Update):
    def test_field_compatibility(self):
        # Pair each field with a valid location to detect partial updates.
        for key in (self.hw, self.vm, self.sw):
            for field, value in (("manufacturer", "A"), ("model", "M"),
                                 ("warranty_expiry", "2028-01-01"), ("version", "3")):
                edits = {"location": "New", field: value}
                if (key == self.sw) == (field == "version"):
                    self.assertEqual(life.update_asset(key, edits, "42")[field], value)
                else:
                    self.reject(key, edits)


from wkpk1.test.blackbox.category_partition.frames import generated
from wkpk1.test.asset_update import db_json, service


@generated(7, "edit")
class EditFrames(Update):
    def check_frame(self, frame):
        kind, field = frame["Category"], frame["Field"]
        key = {"Physical":self.hw,"Virtual":self.vm,"Software":self.sw}[kind]
        value = {"Text":"Revised","Clear":None,"Blank":"   "}[frame["Value"]]
        incompatible = ((field=="manufacturer" and kind=="Software") or
                        (field=="version" and kind!="Software") or field=="status")
        # Optional fields allow clearing with None but still reject whitespace.
        mandatory = field in {"title","version"} or (kind=="Physical" and field=="manufacturer")
        if incompatible or frame["Value"]=="Blank" or (mandatory and value is None):
            self.reject(key,{field:value})
        else:
            before = service.get_asset(key)
            result = life.update_asset(key,{field:value},"42")
            db_json.load_db()
            self.assertEqual(service.get_asset(key),result)
            self.assertEqual(result.get(field),value)
            self.assertEqual(len(self.events()), int(before.get(field)!=value))
