import copy
import json
import os
from contextlib import contextmanager
from pathlib import Path
from threading import RLock


DEFAULT_DIR = Path(__file__).resolve().parent
DATA_DIR = Path(os.getenv("ITAM_DATA_DIR", DEFAULT_DIR))
DB_FILE_PATH = DATA_DIR / "itam_db.json"

COLLECTIONS = (
    "hardware_assets",
    "software_assets",
    "software_licences",
    "licence_assessments",
    "asset_retirements",
    "maintenance_records",
    "asset_status_history",
    "employees",
    "asset_assignments",
    "role_permissions",
    "asset_categories",
    "audit_logs",
    "employee_requests",
    "asset_acknowledgements",
    "asset_condition_feedback",
)

DB: dict[str, dict] = {name: {} for name in COLLECTIONS}
DB_LOCK = RLock()


def _empty_db() -> dict[str, dict]:
    return {name: {} for name in COLLECTIONS}


def load_db() -> dict[str, dict]:
    """Load the database from disk, or initialize a fresh file if none exists yet."""
    with DB_LOCK:
        db_path = Path(DB_FILE_PATH)

        if not db_path.exists():
            DB.clear()
            DB.update(_empty_db())
            save_db()
            return DB

        with db_path.open("r", encoding="utf-8") as file:
            raw_data = json.load(file)

        if not isinstance(raw_data, dict):
            raise ValueError(f"Expected a JSON object at the root of {db_path}")

        for name in COLLECTIONS:
            raw_data.setdefault(name, {})
            if not isinstance(raw_data[name], dict):
                raise ValueError(f"Collection '{name}' must be a JSON object")

        DB.clear()
        DB.update(raw_data)
        return DB


def save_db() -> None:
    """Safely write the current in-memory database to disk using an atomic file swap."""
    with DB_LOCK:
        db_path = Path(DB_FILE_PATH)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = db_path.with_suffix(".json.tmp")

        try:
            with temp_path.open("w", encoding="utf-8") as file:
                json.dump(DB, file, indent=2, allow_nan=False)
                file.flush()
                os.fsync(file.fileno())

            os.replace(temp_path, db_path)
        finally:
            temp_path.unlink(missing_ok=True)


@contextmanager
def transaction():
    """Group multiple mutations into a single atomic save, rolling back on any error.

    Example:
        with db_json.transaction() as db:
            db["asset_assignments"][asset_id] = assignment
    """
    with DB_LOCK:
        backup = copy.deepcopy(DB)
        try:
            yield DB
            save_db()
        except Exception:
            DB.clear()
            DB.update(backup)
            raise