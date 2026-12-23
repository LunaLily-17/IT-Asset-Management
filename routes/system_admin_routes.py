"""Service layer for System Administrator user account operations."""

import re

from database.user_repository import UserRepository
from models.user import User

VALID_ROLES = {
    "Asset Manager",
    "Employee",
    "System Administrator",
    "Auditor",
}

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class UserService:

    def __init__(self, repository: UserRepository | None = None):
        self.repository = repository or UserRepository()

    @staticmethod
    def _validate_fields(username: str, full_name: str, email: str, role: str) -> None:
        """Ensure required fields are present and formatted before saving."""
        fields_to_check = (username, full_name, email, role)
        if not all(str(value or "").strip() for value in fields_to_check):
            raise ValueError("All fields are required.")

        if not EMAIL_PATTERN.fullmatch(str(email).strip()):
            raise ValueError("Please enter a valid email address.")

        if str(role).strip() not in VALID_ROLES:
            raise ValueError("Please select a valid system role.")

    def _is_username_taken(self, username: str, *, exclude_user_id: int | None = None) -> bool:
        target = username.strip().casefold()
        for user in self.repository.get_all():
            if exclude_user_id is not None and user.user_id == exclude_user_id:
                continue
            if user.username.casefold() == target:
                return True
        return False

    def list_users(self) -> list[User]:
        """Return all user accounts."""
        return self.repository.get_all()

    def get_user(self, user_id: int) -> User | None:
        """Look up a single user by ID."""
        return self.repository.get_by_id(user_id)

    def create_user(self, username: str, full_name: str, email: str, role: str) -> User:
        """Create and persist a new active user account (US-SA-01)."""
        self._validate_fields(username, full_name, email, role)

        if self._is_username_taken(username):
            raise ValueError("That username is already in use.")

        new_user = User(
            user_id=self.repository.next_id(),
            username=username.strip(),
            full_name=full_name.strip(),
            email=email.strip(),
            role=role.strip(),
            active=True,
        )
        return self.repository.add(new_user)

    def update_user(
        self,
        user_id: int,
        username: str,
        full_name: str,
        email: str,
        role: str,
    ) -> User:
        existing = self.repository.get_by_id(user_id)
        if existing is None:
            raise LookupError("User account was not found.")

        self._validate_fields(username, full_name, email, role)

        if self._is_username_taken(username, exclude_user_id=existing.user_id):
            raise ValueError("That username is already in use.")

        existing.username = username.strip()
        existing.full_name = full_name.strip()
        existing.email = email.strip()
        existing.role = role.strip()
        return self.repository.update(existing)

    def deactivate_user(self, user_id: int) -> User:
        user = self.repository.get_by_id(user_id)
        if user is None:
            raise LookupError("User account was not found.")

        user.active = False
        return self.repository.update(user)