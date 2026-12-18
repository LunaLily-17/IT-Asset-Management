"""Auditor menu (stories #29-#37).

Read-only: the Auditor can look at audit records, reports and checks, and can
save a report or export to a file under exports/, but never changes the
stored records or writes audit entries.
"""
from datetime import date

from services import auditor_service as auditor

from .ui import ask, ask_choice, ask_date, ask_int, ask_yes_no, details, out, run_menu, table

LOG_COLUMNS = [("when", "When (UTC)"), ("user", "User"), ("action", "Action"),
               ("affected", "Affected record"), ("audit_id", "Audit ID")]
PAGE_SIZE = 20


def ask_filters(allow_ids=False):
    """Ask for the optional filters (#30): user, action, asset and date range.
    Blank answers skip a filter. Returns keyword arguments for auditor.search_logs."""
    out("Leave any filter blank to skip it.")
    filters = {
        "user": ask("User (ID or username, who performed the action)", required=False),
        "action": ask("Action / event type (e.g. ASSET_ASSIGNED or USER)", required=False),
        "asset": ask("Asset ID", required=False),
        "date_from": ask_date("From date", required=False),
        "date_to": ask_date("To date", required=False),
    }
    if allow_ids:
        ids = ask("Only these audit IDs (comma separated)", required=False)
        filters["audit_ids"] = [i.strip() for i in ids.split(",") if i.strip()] if ids else None
    auditor.check_date_range(filters["date_from"], filters["date_to"])
    return filters


def show_entries(entries, empty_message="No audit entries found."):
    if not entries:
        out(f"  {empty_message}")
        return
    table(auditor.display_rows(entries), LOG_COLUMNS, max_width=44)


def inspect_entry(prompt="Audit ID to inspect"):
    """Show every stored field of one entry (#29, #33)."""
    audit_id = ask(prompt, required=False)
    if not audit_id:
        return
    entry = auditor.find_entry(audit_id)
    if entry is None:
        out(f"  No audit entry has ID {audit_id}.")
        return
    details(auditor.entry_details(entry), title=f"Audit entry {audit_id}")
    missing = auditor.missing_fields(entry)
    if missing:
        out(f"  ! Incomplete: missing {', '.join(missing)}")


class AuditorMenu:
    """Menu for the Auditor role (stories #29-#37)."""

    def __init__(self, session, users):
        self.session = session
        self.users = users
        self.actor_id = session["user_id"]

    def run(self):
        run_menu(f"Auditor - {self.session['full_name']}", [
            ("View audit logs (#29)", self.view_logs),
            ("Search and filter audit logs (#30)", self.search_logs),
            ("Review asset record changes (#31)", self.asset_changes),
            ("Review user account activity (#32)", self.account_activity),
            ("Find incomplete audit entries (#33)", self.incomplete),
            ("Trace asset allocation and returns (#34)", self.custody),
            ("Generate an audit report (#35)", self.report),
            ("Export audit records (#36)", self.export),
            ("Check asset record consistency (#37)", self.consistency),
        ], top_level=True)

    # ---- #29 view audit logs ------------------------------------------
    def view_logs(self):
        entries, total = auditor.view_logs()
        if not entries:
            out("  There are no audit entries yet.")
            return
        limit = ask_int(f"How many of the latest entries to show ({total} in total)",
                        required=False, minimum=1, default=min(PAGE_SIZE, total))
        shown = entries[:limit] if limit else entries
        out(f"Showing the {len(shown)} most recent of {total} entries (newest first).")
        show_entries(shown)
        inspect_entry("Audit ID to inspect (Enter to skip)")

    # ---- #30 search and filter ------------------------------------------
    def search_logs(self):
        entries = auditor.search_logs(**ask_filters())
        if not entries:
            out("  No results: no audit entries match these filters.")
            return
        out(f"{len(entries)} matching entr{'y' if len(entries) == 1 else 'ies'} (newest first).")
        show_entries(entries)

    # ---- #31 asset record changes ---------------------------------------
    def asset_changes(self):
        result = auditor.asset_changes(ask("Asset ID"))
        if result is None:
            out("  No asset or change history found for that asset ID.")
            return
        asset = result["asset"] or {}
        out(f"Changes to asset {result['asset_id']}"
            + (f" ({asset.get('title')}, currently {asset.get('status')})" if asset else ""))
        if not result["changes"]:
            out("  No recorded changes for this asset.")
            return
        table(result["changes"], [("when", "When (UTC)"), ("action", "Action"), ("field", "Field"),
                                  ("before", "Before"), ("after", "After"), ("by", "Responsible"),
                                  ("note", "Note")], max_width=34)

    # ---- #32 user account activity --------------------------------------
    def account_activity(self):
        user = ask("Account (user ID or username, Enter for all accounts)", required=False)
        rows = auditor.account_activity(user)
        if not rows:
            out("  No account activity found" + (f" for {user}." if user else "."))
            return
        table(rows, [("when", "When (UTC)"), ("action", "Action"), ("account", "Account"),
                     ("by", "Responsible"), ("change", "Change"), ("audit_id", "Audit ID")],
              max_width=32)

    # ---- #33 incomplete audit entries -----------------------------------
    def incomplete(self):
        found = auditor.incomplete_entries()
        total = auditor.view_logs()[1]
        if not found:
            out(f"  All {total} audit entries have the required fields.")
            return
        out(f"  ! {len(found)} of {total} audit entries are incomplete (missing required fields):")
        table(found, [("audit_id", "Audit ID"), ("when", "When (UTC)"), ("action", "Action"),
                      ("missing_fields", "Missing fields")], max_width=50)
        inspect_entry("Audit ID to inspect (Enter to skip)")

    # ---- #34 trace allocation and returns -------------------------------
    def custody(self):
        trail = auditor.custody_trail(ask("Asset ID"))
        if trail is None:
            out("  No asset, assignments or allocation events found for that asset ID.")
            return
        out(f"Assignments for {trail['asset_id']}:")
        table(trail["assignments"], [("assignment_id", "Assignment"), ("employee_id", "Employee"),
                                     ("assignment_date", "From"), ("return_date", "Returned/closed"),
                                     ("status", "Status"), ("by", "Assigned by"),
                                     ("flags", "Date check")], max_width=40)
        out("Allocation and return events in the audit log:")
        table(trail["events"], [("when", "When (UTC)"), ("action", "Event"), ("employee_id", "Employee"),
                                ("assignment_id", "Assignment"), ("by", "By"), ("audit_id", "Audit ID")],
              max_width=36)
        if trail["problems"]:
            out(f"  ! {len(trail['problems'])} missing or inconsistent item(s) found:")
            for problem in trail["problems"]:
                out(f"    - {problem}")
        else:
            out("  No missing or inconsistent dates detected.")

    # ---- #35 audit report -----------------------------------------------
    def report(self):
        filters = ask_filters(allow_ids=True)
        report = auditor.generate_report(self.actor_id, **filters)
        details(report, [("report_id", "Report"), ("generated_at", "Generated (UTC)"),
                         ("generated_by", "Generated by"), ("total_entries", "Entries"),
                         ("first_entry", "First entry"), ("last_entry", "Last entry"),
                         ("incomplete_entries", "Incomplete entries")], title="Audit report")
        out("  Filters/period used: " + "; ".join(report["filters_used"]))
        out("  Events by type:")
        for event, count in report["events_by_type"].items():
            out(f"    {event:<32} {count}")
        if not report["entries"]:
            out("  No results: no audit entries match, so the report is empty.")
        show_entries(list(reversed(report["entries"])), empty_message="")
        if ask_yes_no("Save this report to a file?", default=False):
            path = ask("File name", default=f"exports/{report['report_id']}.txt")
            out(f"  Report saved to {auditor.save_text(path, auditor.report_text(report))}")

    # ---- #36 export audit records ---------------------------------------
    def export(self):
        filters = ask_filters(allow_ids=True)
        entries = list(reversed(auditor.search_logs(**filters)))  # oldest first in the file
        out("Filters/selection used: " + "; ".join(auditor.describe_filters(**filters)))
        if not entries:
            out("  No results: no audit entries match, so nothing was exported.")
            return
        out(f"{len(entries)} record(s) selected:")
        show_entries(list(reversed(entries)))
        fmt = ask_choice("Format", ["csv", "json"], default="csv")
        path = ask("File name", default=f"exports/audit-export-{date.today():%Y%m%d}.{fmt}")
        saved = auditor.save_text(path, auditor.export_records(entries, fmt))
        out(f"  Exported {len(entries)} record(s) to {saved}. Records outside the selection were not included.")

    # ---- #37 consistency check ------------------------------------------
    def consistency(self):
        issues = auditor.check_consistency()
        if not issues:
            out("  No consistency issues found in the asset records.")
            return
        out(f"  ! {len(issues)} consistency issue(s) found:")
        table(issues, [("type", "Issue"), ("record_id", "Record"), ("detail", "Details")], max_width=70)
