"""Small input/output helpers shared by every menu: prompts with validation,
numbered menus, tidy tables and friendly error messages."""
import getpass
import sys
from datetime import date

from pydantic import ValidationError

from services.asset_service import (
    AssetAssignmentConflict, AssetAssignmentNotFound, DuplicateAssetIdentifierError,
    EmployeeNotEligible, EmployeeNotFound,
)
from services import system_admin_service as admin

CANCEL_WORDS = {"b", "back"}
EXIT_WORDS = {"x", "exit", "q", "quit"}


class Back(Exception):
    """The user typed 'b' at a prompt: abandon the current action."""


class Logout(Exception):
    """Return to the login screen."""


class ExitApp(Exception):
    """Leave the program."""


# Errors the services raise on purpose; anything else is reported as unexpected.
EXPECTED_ERRORS = (
    ValueError, LookupError, PermissionError, DuplicateAssetIdentifierError,
    AssetAssignmentConflict, AssetAssignmentNotFound, EmployeeNotEligible, EmployeeNotFound,
    admin.NotFound, admin.Conflict, admin.BackupInvalid,
)


def _interactive() -> bool:
    """True when a person is typing at a terminal (not piped input or a test)."""
    return bool(sys.stdin) and sys.stdin.isatty()


def out(text: str = "") -> None:
    """Print one line. Every menu prints through here, which keeps output easy to capture in tests.
    """
    print(text)


def raw(prompt: str, secret: bool = False) -> str:
    """Read one line. When input is piped (scripts, tests) the answer is echoed
    so a saved transcript reads like a real session; passwords show as ****."""
    try:
        value = getpass.getpass(prompt) if (secret and _interactive()) else input(prompt)
    except EOFError:
        raise ExitApp() from None
    if not _interactive():
        print("*" * len(value) if secret else value)
    return value if secret else value.strip()


def ask(prompt, required=True, default=None, validate=None):
    """Ask for text. Enter keeps the default; 'b' cancels the action."""
    suffix = f" [{default}]" if default not in (None, "") else ("" if required else " (optional)")
    while True:
        value = raw(f"{prompt}{suffix}: ")
        if value.lower() in CANCEL_WORDS:
            raise Back()
        if not value:
            if default not in (None, ""):
                value = str(default)
            elif not required:
                return None
            else:
                out("  This field is required (type b to cancel).")
                continue
        if validate is None:
            return value
        try:
            return validate(value)
        except ValueError as exc:
            out(f"  {exc}")


def ask_secret(prompt, confirm=False):
    """Ask for a password without echoing it; with confirm=True it must be typed twice."""
    while True:
        value = raw(f"{prompt}: ", secret=True)
        if value.strip().lower() in CANCEL_WORDS:
            raise Back()
        if not value:
            out("  A password is required (type b to cancel).")
            continue
        if confirm and raw("Repeat password: ", secret=True) != value:
            out("  The passwords do not match. Try again.")
            continue
        return value


def ask_choice(prompt, options, required=True, default=None):
    """Pick one of `options` by number or by name."""
    out(f"{prompt}:")
    for number, option in enumerate(options, 1):
        out(f"   {number}. {option}")

    def pick(value):
        if value.isdigit() and 1 <= int(value) <= len(options):
            return options[int(value) - 1]
        for option in options:
            if value.casefold() == str(option).casefold():
                return option
        raise ValueError(f"Choose a number from 1 to {len(options)}.")

    return ask("  Choice", required=required, default=default, validate=pick)


def ask_int(prompt, required=True, minimum=None, default=None):
    """Ask for a whole number, optionally with a minimum."""
    def parse(value):
        try:
            number = int(value)
        except ValueError:
            raise ValueError("Please enter a whole number.") from None
        if minimum is not None and number < minimum:
            raise ValueError(f"Please enter a number of at least {minimum}.")
        return number

    return ask(prompt, required=required, default=default, validate=parse)


def ask_float(prompt, required=False):
    """Ask for a non-negative amount such as a cost. Optional by default."""
    def parse(value):
        try:
            number = float(value)
        except ValueError:
            raise ValueError("Please enter a number, e.g. 899.99") from None
        if number < 0:
            raise ValueError("The amount cannot be negative.")
        return number

    return ask(prompt, required=required, validate=parse)


def ask_date(prompt, required=True, default=None):
    """Ask for a date as YYYY-MM-DD (or 'today')."""
    def parse(value):
        if value.lower() == "today":
            return date.today()
        try:
            return date.fromisoformat(value)
        except ValueError:
            raise ValueError("Use the format YYYY-MM-DD (or type today).") from None

    return ask(f"{prompt} (YYYY-MM-DD)", required=required, default=default, validate=parse)


def ask_yes_no(prompt, default=None):
    """Ask a y/n question and return True or False."""
    hint = {True: "Y/n", False: "y/N", None: "y/n"}[default]

    def parse(value):
        if value.lower() in ("y", "yes"):
            return True
        if value.lower() in ("n", "no"):
            return False
        raise ValueError("Please answer y or n.")

    while True:
        value = raw(f"{prompt} ({hint}): ")
        if value.lower() in CANCEL_WORDS:
            raise Back()
        if not value and default is not None:
            return default
        try:
            return parse(value)
        except ValueError as exc:
            out(f"  {exc}")


def ask_list(prompt, required=False):
    """Ask for comma-separated values and return them as a list."""
    value = ask(f"{prompt} (comma separated)", required=required)
    return [item.strip() for item in (value or "").split(",") if item.strip()]


def _cell(value, width):
    """Format one table cell: dashes for empty values, and long text cut short so columns line up.
    """
    if value is None:
        text = "-"
    elif isinstance(value, bool):
        text = "yes" if value else "no"
    elif isinstance(value, (list, tuple)):
        text = ", ".join(str(v) for v in value)
    else:
        text = str(value)
    text = text.replace("\n", " ")
    return text if len(text) <= width else text[: width - 1] + "…"


def table(rows, columns, max_width=30, numbered=False):
    """Print `rows` (dicts) as a table. `columns` is a list of (key, heading)."""
    if not rows:
        out("  (no records)")
        return
    heads = (["#"] if numbered else []) + [heading for _, heading in columns]
    body = []
    for index, row in enumerate(rows, 1):
        cells = [_cell(row.get(key), max_width) for key, _ in columns]
        body.append(([str(index)] if numbered else []) + cells)
    widths = [max(len(heads[i]), *(len(r[i]) for r in body)) for i in range(len(heads))]
    out(("  " + "  ".join(h.ljust(w) for h, w in zip(heads, widths))).rstrip())
    out("  " + "  ".join("-" * w for w in widths))
    for r in body:
        out(("  " + "  ".join(c.ljust(w) for c, w in zip(r, widths))).rstrip())
    out(f"  {len(rows)} record(s)")


def details(record, fields=None, title=None):
    """Print one record as 'label: value' lines."""
    if title:
        out(title)
    keys = fields or [(k, k.replace("_", " ").capitalize()) for k in record]
    width = max(len(label) for _, label in keys)
    for key, label in keys:
        value = record.get(key)
        if isinstance(value, list) and value and isinstance(value[0], str) and len(", ".join(value)) > 60:
            out(f"  {label.ljust(width)} :")
            for item in value:
                out(f"  {'':{width}}   - {item}")
        else:
            out(f"  {label.ljust(width)} : {_cell(value, 80)}")


def describe_error(exc) -> str:
    """Turn an exception into one readable line for the user."""
    if isinstance(exc, ValidationError):
        parts = []
        for err in exc.errors():
            message = err["msg"].removeprefix("Value error, ")
            field = ".".join(str(p) for p in err.get("loc", ()) if p != "__root__")
            parts.append(f"{field}: {message}" if field else message)
        return "; ".join(parts)
    text = str(exc).strip("'\"")
    return text or type(exc).__name__


def run_action(action):
    """Run one menu action and report errors without crashing the menu.

    Expected errors (bad input, not found, conflicts) are shown as messages; anything
    else is shown as unexpected so a bug is still visible during a demo.
    """
    try:
        action()
    except Back:
        out("  Cancelled.")
    except (Logout, ExitApp):
        raise
    except EXPECTED_ERRORS as exc:
        out(f"  Error: {describe_error(exc)}")
    except Exception as exc:  # keep the session alive, but say clearly that this is unexpected
        out(f"  Something went wrong ({type(exc).__name__}: {exc}). Nothing else was changed.")


def run_menu(title, items, top_level=False):
    """Show a numbered menu until the user goes back (0), logs out or exits (x)."""
    while True:
        out()
        out(title)
        out("=" * len(title))
        for number, (label, _) in enumerate(items, 1):
            out(f"  {number:>2}. {label}")
        out(f"   0. {'Log out' if top_level else 'Back'}")
        out("   x. Exit")
        choice = raw("Choose an option: ").lower()
        if choice == "0" or (not top_level and choice in CANCEL_WORDS):
            if top_level:
                raise Logout()
            return
        if choice in EXIT_WORDS:
            raise ExitApp()
        if not choice.isdigit() or not 1 <= int(choice) <= len(items):
            out(f"  Please enter a number from 0 to {len(items)}, or x to exit.")
            continue
        label, action = items[int(choice) - 1]
        if not getattr(action, "__name__", "").endswith("_menu"):  # sub-menus print their own title
            out()
            out(f"-- {label} --")
        run_action(action)
