from contextlib import redirect_stdout
from copy import deepcopy
from datetime import datetime, timezone
from io import StringIO
from unittest.mock import patch
from uuid import UUID

from terminal.asset_manager import AssetManagerMenu
from terminal.ui import Back, ExitApp, ask_int, details
from wkpk1.test.licence import Licences, TODAY, db_json, life


class Failures(Licences):
    def test_missing_records(self):
        for lookup in (life.get_licence, life.get_assessment):
            with self.assertRaises(life.RecordNotFound):
                lookup("missing")
        with self.assertRaises(life.RecordNotFound):
            life.run_compliance_check("missing", "43", TODAY)
        self.assertEqual(db_json.DB["licence_assessments"], {})

    def test_save_failure(self):
        licence = self.add()
        self.assess(licence)
        before = deepcopy(db_json.DB)
        disk = db_json.DB_FILE_PATH.read_bytes()
        with patch("database.db_json.os.replace", side_effect=OSError("disk full")):
            for operation in (self.add, lambda: self.assess(licence)):
                with self.assertRaises(OSError):
                    operation()
                self.assertEqual(db_json.DB, before)
                self.assertEqual(db_json.DB_FILE_PATH.read_bytes(), disk)
        self.assertEqual(db_json.load_db(), before)

    def test_legacy_database(self):
        record = self.add()
        del db_json.DB["licence_assessments"]
        db_json.save_db()
        self.assertEqual(db_json.load_db()["licence_assessments"], {})
        self.assertEqual(life.list_licences(), [record])
        result = self.assess(record)
        self.assertEqual(db_json.load_db()["licence_assessments"][result["assessment_id"]], result)

    def test_empty_and_invalid_storage(self):
        db_json.DB_FILE_PATH.unlink()
        self.assertEqual(db_json.load_db()["software_licences"], {})
        for data in ("[]", '{"licence_assessments": []}'):
            db_json.DB_FILE_PATH.write_text(data)
            with self.assertRaises(ValueError):
                db_json.load_db()

    def test_id_retry(self):
        # The first repeated draw collides on a licence ID and the second on an assessment ID.
        ids = [UUID(int=n << 96) for n in (1, 1, 2, 3, 3, 4)]
        with patch.object(life, "uuid4", side_effect=ids):
            first = self.add()
            second = self.add(product="Other")
            before = self.assess(first)
            after = self.assess(first)
        self.assertNotEqual(first["licence_id"], second["licence_id"])
        self.assertNotEqual(before["assessment_id"], after["assessment_id"])

    def test_menu_retries(self):
        menu = AssetManagerMenu({"user_id": "42", "full_name": "Manager"}, None)
        output = StringIO()
        answers = ["99", "11", "3", "1", "bad", "Site", "", "Vendor", "Editor", "", "back",
                   "1", "Site", "Vendor", "Editor", "", "", "bad", "today", "",
                   "3", "bad", "0", "2", "4", "missing", "0", "x"]
        with patch("builtins.input", side_effect=answers), redirect_stdout(output), self.assertRaises(ExitApp):
            menu.run()
        self.assertIn("Cancelled", output.getvalue())
        self.assertIn("Assessment not found", output.getvalue())
        self.assertIn("Choose a number from 1 to 1", output.getvalue())
        self.assertEqual(len(life.list_licences()), 1)

    def test_interactive_secret(self):
        menu = AssetManagerMenu({"user_id": "42"}, None)
        with patch("terminal.ui._interactive", return_value=True), redirect_stdout(StringIO()):
            with patch("terminal.ui.getpass.getpass", return_value="example-private") as hidden:
                with patch("builtins.input", side_effect=["Site", "Vendor", "Editor", "", "", ""]):
                    menu.add_licence()
                hidden.assert_called_once()
            with patch("builtins.input", side_effect=EOFError()), self.assertRaises(ExitApp):
                menu.compliance_check()
        self.assertNotIn("example-private", db_json.DB_FILE_PATH.read_text())

    def test_invalid_secret_is_not_echoed(self):
        menu = AssetManagerMenu({"user_id": "42", "full_name": "Manager"}, None)
        output = StringIO()
        secret = "private-example-" + "x" * 190
        answers = ["11", "1", "Subscription", "Vendor", "Editor", "1", secret, "", "", "x"]
        with patch("builtins.input", side_effect=answers), redirect_stdout(output), self.assertRaises(ExitApp):
            menu.run()
        self.assertIn("licence_key", output.getvalue())
        self.assertNotIn("private-example", output.getvalue())
        self.assertEqual(life.list_licences(), [])
        self.assertNotIn("private-example", db_json.DB_FILE_PATH.read_text())

    def test_conflict_details(self):
        menu = AssetManagerMenu({"user_id": "42"}, None)
        self.add()
        self.add(licence_type="Site")
        keys = [self.install() for _ in range(6)]
        output = StringIO()
        with patch("builtins.input", return_value="1"), redirect_stdout(output):
            with patch.object(life, "_now", return_value=datetime.combine(TODAY, datetime.min.time(), timezone.utc)):
                menu.compliance_check()
        text = output.getvalue()
        self.assertIn("Inconclusive", text)
        self.assertIn("More than one licence", text)
        for key in keys:
            self.assertIn(key, text)

    def test_failed_save_does_not_leak_key(self):
        menu = AssetManagerMenu({"user_id": "42", "full_name": "Manager"}, None)
        output = StringIO()
        answers = ["11", "1", "Site", "Vendor", "Editor", "", "example-secret", "", "", "x"]
        with patch.object(db_json, "save_db", side_effect=OSError("disk full")):
            with patch("builtins.input", side_effect=answers), redirect_stdout(output), self.assertRaises(ExitApp):
                menu.run()
        self.assertIn("disk full", output.getvalue())
        self.assertNotIn("example-secret", output.getvalue())
        self.assertEqual(life.list_licences(), [])

    def test_cancel_before_key_entry(self):
        menu = AssetManagerMenu({"user_id": "42"}, None)
        with patch("builtins.input", side_effect=["Subscription", "Vendor", "back"]), redirect_stdout(StringIO()):
            with self.assertRaises(Back):
                menu.add_licence()
        self.assertEqual(life.list_licences(), [])

    def test_shared_prompt_and_detail_formatting(self):
        output = StringIO()
        with patch("builtins.input", return_value=""), redirect_stdout(output):
            seats = ask_int("Seats", default=0, minimum=0)
            details({"expired": False, "conflicting": True}, title="Licence checks")
        self.assertEqual(seats, 0)
        lines = [" ".join(line.split()) for line in output.getvalue().splitlines()]
        self.assertIn("Licence checks", lines)
        self.assertIn("Expired : no", lines)
        self.assertIn("Conflicting : yes", lines)

    def test_site_expiry_conflict_and_audit_rollback(self):
        site = self.add(licence_type="Site", entitlements=None, expiry_date=TODAY, licence_key="123456789")
        key = self.install()
        current = self.assess(site)
        self.assertEqual(current["outcome"], "Compliant")
        self.assertEqual(current["installation_asset_ids"], [key])
        tomorrow = TODAY.replace(day=2)
        expired = life.run_compliance_check(site["licence_id"], "43", tomorrow)
        self.assertEqual(expired["outcome"], "Non-Compliant")
        self.assertIn("Site licence has expired", expired["rationale"][0])
        self.add(product="EDITOR", vendor="vendor")
        before = deepcopy(db_json.DB)
        with patch.object(life.audit_service, "new_audit_entry", side_effect=RuntimeError("audit unavailable")):
            with self.assertRaises(RuntimeError):
                life.run_compliance_check(site["licence_id"], "43", tomorrow)
        self.assertEqual(db_json.DB, before)
        self.assertEqual(db_json.load_db(), before)
        conflict = life.run_compliance_check(site["licence_id"], "43", tomorrow)
        self.assertEqual(conflict["outcome"], "Inconclusive")
        self.assertEqual(life.get_assessment(current["assessment_id"]), current)
        self.assertEqual(life.get_assessment(expired["assessment_id"]), expired)
        self.assertEqual(life.get_licence(site["licence_id"])["licence_key_masked"], "****-6789")
