"""JSON-backed repository for storing and managing user accounts."""

import json
import os
from pathlib import Path
from threading import RLock

from models.user import User

DATABASE_DIR = Path(__file__).resolve().parent
USERS_LOCK = RLock()


def default_users_file() -> Path:
    """Resolve the users JSON path dynamically so env overrides take effect immediately."""
    storage_dir = Path(os.getenv("ITAM_DATA_DIR", DATABASE_DIR))
    return storage_dir / "users.json"


class UserRepository:
    """Read and write `User` records to a JSON file safely within a single process."""

    def __init__(self, file_path: Path | str | None = None):
        self.file_path = Path(file_path) if file_path else default_users_file()
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.file_path.exists():
            self._save([])

    def _load(self) -> list[User]:
        """Load and deserialize all users from disk."""
        with USERS_LOCK:
            try:
                with self.file_path.open("r", encoding="utf-8") as file:
                    records = json.load(file)
            except json.JSONDecodeError as exc:
                raise ValueError("The users data file contains invalid JSON.") from exc

        if not isinstance(records, list):
            raise ValueError("The users data file must contain a JSON list.")

        return [User.from_dict(record) for record in records]

    def _save(self, users: list[User]) -> None:
        """Write users atomically via a temp file so partial writes never corrupt the store."""
        with USERS_LOCK:
            temp_file = self.file_path.with_suffix(".tmp")
            with temp_file.open("w", encoding="utf-8") as file:
                json.dump([user.to_dict() for user in users], file, indent=4)
            temp_file.replace(self.file_path)

    def get_all(self) -> list[User]:
        """Return every user currently stored."""
        return self._load()

    def get_by_id(self, user_id: int | str) -> User | None:
        """Find a user by numeric ID, returning `None` if invalid or not found."""
        try:
            target_id = int(user_id)
        except (TypeError, ValueError):
            return None

        return next((user for user in self._load() if user.user_id == target_id), None)

    def get_by_username(self, username: str | None) -> User | None:
        """Look up a user by username (case-insensitive)."""
        target_name = str(username or "").strip().casefold()
        return next(
            (user for user in self._load() if user.username.casefold() == target_name),
            None,
        )

    def add(self, user: User) -> User:
        """Append a new user and persist the change."""
        with USERS_LOCK:
            users = self._load()
            users.append(user)
            self._save(users)
        return user

    def update(self, updated_user: User) -> User:
        """Replace an existing user record matching `updated_user.user_id`."""
        with USERS_LOCK:
            users = self._load()
            for index, existing in enumerate(users):
                if existing.user_id == updated_user.user_id:
                    users[index] = updated_user
                    self._save(users)
                    return updated_user

        raise LookupError("User account was not found.")

    def replace_all(self, users) -> None:
        """Overwrite all users at once (typically used during a backup restore)."""
        self._save(list(users))

    def next_id(self) -> int:
        """Generate the next sequential user ID."""
        current_max = max((user.user_id for user in self._load()), default=0)
        return current_max + 1