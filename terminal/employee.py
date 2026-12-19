from services import employee_service

from .ui import ask, ask_choice, ask_date, ask_int, details, out, run_menu, table


ASSET_COLUMNS = [
    ("asset_id", "Asset ID"),
    ("title", "Asset"),
    ("category", "Category"),
    ("asset_type", "Type"),
    ("status", "Status"),
]


class EmployeeMenu:
    def __init__(self, session, users):
        self.session = session
        self.employee_id = session.get("employee_id")

    def run(self):
        if not isinstance(self.employee_id, str) or not self.employee_id.strip():
            out("Your account does not have a valid Employee ID. Please contact the System Administrator.")
            return
        run_menu(f"Employee - {self.session['full_name']}", [
            ("View my assigned IT assets", self.view_assigned_assets),
            ("View assigned asset details", self.view_asset_details),
            ("Submit an issue or support request", self.submit_support_request),
            ("Request an asset replacement", self.submit_replacement_request),
            ("Acknowledge asset receipt and condition", self.acknowledge_receipt),
            ("Report a lost or stolen asset", self.report_lost_stolen),
            ("Request temporary loan equipment", self.request_loan),
            ("Request return of an assigned asset", self.request_return),
            ("Submit asset condition feedback", self.submit_condition_feedback),
            ("View my submitted requests", self.view_my_requests),
        ], top_level=True)

    def _my_assets(self):
        assignments = employee_service.get_my_assigned_assets(self.employee_id)
        return [item["asset"] for item in assignments if item.get("asset")]

    def _pick_my_asset(self):
        assets = self._my_assets()
        if not assets:
            raise LookupError("You do not currently have any active asset assignments.")
        table(assets, ASSET_COLUMNS, numbered=True)
        value = ask("Enter the Asset ID from your assigned assets").upper()
        return value

    def view_assigned_assets(self):
        assignments = employee_service.get_my_assigned_assets(self.employee_id)
        rows = []
        for item in assignments:
            asset = item.get("asset") or {}
            rows.append({
                "asset_id": asset.get("asset_id"),
                "title": asset.get("title"),
                "category": asset.get("category"),
                "assignment_date": item.get("assignment_date"),
                "due_date": item.get("due_date"),
                "status": item.get("status"),
            })
        table(rows, [("asset_id", "Asset ID"), ("title", "Asset"), ("category", "Category"),
                     ("assignment_date", "Assigned"), ("due_date", "Due"), ("status", "Status")])

    def view_asset_details(self):
        asset_id = self._pick_my_asset()
        record = employee_service.get_my_asset_details(self.employee_id, asset_id)
        assignment = record.pop("assignment")
        details(record, title="Asset details")
        details(assignment, title="Your assignment")

    def submit_support_request(self):
        asset_id = self._pick_my_asset()
        issue = ask("Describe the issue")
        urgency = ask_choice("Urgency", ["Low", "Normal", "High", "Urgent"], default="Normal")
        record = employee_service.submit_support_request(self.employee_id, asset_id, issue, urgency)
        out(f"Support request submitted: {record['request_id']}")

    def submit_replacement_request(self):
        asset_id = self._pick_my_asset()
        reason = ask("Why do you need this asset replaced?")
        record = employee_service.submit_replacement_request(self.employee_id, asset_id, reason)
        out(f"Replacement request submitted: {record['request_id']}")

    def acknowledge_receipt(self):
        asset_id = self._pick_my_asset()
        condition = ask_choice("Condition received", ["Good", "Fair", "Poor", "Damaged"])
        notes = ask("Additional notes", required=False)
        record = employee_service.acknowledge_asset_receipt(self.employee_id, asset_id, condition, notes)
        out(f"Receipt acknowledged: {record['acknowledgement_id']}")

    def report_lost_stolen(self):
        asset_id = self._pick_my_asset()
        incident = ask_choice("Incident", ["Lost", "Stolen"])
        reported_date = ask_date("Date reported", default="today")
        description = ask("Describe what happened")
        record = employee_service.report_lost_or_stolen_asset(
            self.employee_id, asset_id, incident, description, reported_date
        )
        out(f"Lost/stolen report submitted: {record['request_id']}")

    def request_loan(self):
        equipment = ask("Equipment required")
        reason = ask("Reason for the loan")
        start = ask_date("Date required from")
        end = ask_date("Date required until")
        record = employee_service.request_temporary_loan(self.employee_id, equipment, reason, start, end)
        out(f"Temporary loan request submitted: {record['request_id']}")

    def request_return(self):
        asset_id = self._pick_my_asset()
        condition = ask_choice("Current condition", ["Good", "Fair", "Poor", "Damaged"])
        notes = ask("Return notes", required=False)
        record = employee_service.request_asset_return(self.employee_id, asset_id, condition, notes)
        out(f"Return request submitted: {record['request_id']}. The Asset Manager must record the physical return.")

    def submit_condition_feedback(self):
        asset_id = self._pick_my_asset()
        condition = ask_choice("Current condition", ["Good", "Fair", "Poor", "Damaged"])
        rating = ask_int("Overall rating from 1 to 5", minimum=1)
        if rating > 5:
            raise ValueError("Rating must be from 1 to 5")
        comments = ask("Feedback")
        record = employee_service.submit_condition_feedback(self.employee_id, asset_id, condition, rating, comments)
        out(f"Condition feedback submitted: {record['feedback_id']}")

    def view_my_requests(self):
        rows = employee_service.get_my_requests(self.employee_id)
        table(rows, [("request_id", "Request ID"), ("request_type", "Type"), ("asset_id", "Asset"),
                     ("status", "Status"), ("submitted_at", "Submitted")])
        if rows:
            request_id = ask("Enter a Request ID to view details", required=False)
            if request_id:
                match = next((row for row in rows if row["request_id"] == request_id), None)
                if match is None:
                    raise LookupError("That request does not belong to your account")
                details(match, title="Request details")
