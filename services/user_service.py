"""User-account management for System Administrators."""

import re

from database.user_repository import UserRepository
from models.user import User

VALID_ROLES = {
    "Asset Manager",
    "Employee",
    "System Administrator",
    "Auditor",
}

PASSWORD_MIN_LENGTH = 8
EMAIL_PATTERN = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")


def _no_audit(*_args, **_kwargs):
    return None


class UserService:
    def __init__(self, repository=None, audit_logger=None):
        self.repository = repository or UserRepository()
        # Optional in unit tests; API routes pass audit_service.record_event.
        self.audit = audit_logger or _no_audit

    @staticmethod
    def _validate(username, full_name, email, role):
        if not all(str(value or "").strip() for value in (username, full_name, email, role)):
            raise ValueError("All fields are required.")
        if not EMAIL_PATTERN.fullmatch(email.strip()):
            raise ValueError("Please enter a valid email address.")
        if role.strip() not in VALID_ROLES:
            raise ValueError("Please select a valid system role.")

    @staticmethod
    def validate_password(password):
        if password is None or len(password) < PASSWORD_MIN_LENGTH:
            raise ValueError(f"Password must be at least {PASSWORD_MIN_LENGTH} characters.")
        if not password.isprintable():
            raise ValueError("Password cannot contain control characters.")
        # Use [0-9] instead of \d so non-ASCII digits aren't treated as ASCII digits.
        if not re.search(r"[A-Za-z]", password) or not re.search(r"[0-9]", password):
            raise ValueError("Password must contain at least one letter and one number.")

    def _require(self, user_id):
        user = self.repository.get_by_id(user_id)
        if user is None:
            raise LookupError("User account was not found.")
        return user

    def _ensure_unique(self, username, email, *, exclude_user_id=None):
        username_key = username.strip().casefold()
        email_key = email.strip().casefold()

        for user in self.repository.get_all():
            if exclude_user_id is not None and user.user_id == exclude_user_id:
                continue
            if user.username.casefold() == username_key:
                raise ValueError("That username is already in use.")
            if user.email.casefold() == email_key:
                raise ValueError("That email address is already in use.")

    def list_users(self):
        return self.repository.get_all()

    def get_user(self, user_id):
        return self.repository.get_by_id(user_id)

    def get_by_username(self, username):
        return self.repository.get_by_username(username)

    def create_user(
        self,
        username,
        full_name,
        email,
        role,
        password=None,
        employee_id=None,
        performed_by=None,
    ):
        self._validate(username, full_name, email, role)
        self._ensure_unique(username, email)

        password_hash = None
        if password is not None:
            self.validate_password(password)
            from services.auth_service import hash_password

            password_hash = hash_password(password)

        user = User(
            user_id=self.repository.next_id(),
            username=username.strip(),
            full_name=full_name.strip(),
            email=email.strip(),
            role=role.strip(),
            active=True,
            employee_id=employee_id.strip() if employee_id else None,
            password_hash=password_hash,
        )
        created = self.repository.add(user)
        self.audit(
            "USER_CREATED",
            performed_by,
            target_user_id=created.user_id,
            role=created.role,
        )
        return created

    def update_user(self, user_id, username, full_name, email, role, performed_by=None):
        existing = self._require(user_id)
        self._validate(username, full_name, email, role)
        self._ensure_unique(username, email, exclude_user_id=existing.user_id)

        existing.username = username.strip()
        existing.full_name = full_name.strip()
        existing.email = email.strip()
        existing.role = role.strip()

        updated = self.repository.update(existing)
        self.audit("USER_UPDATED", performed_by, target_user_id=updated.user_id)
        return updated

    def deactivate_user(self, user_id, performed_by=None):
        # Soft-deactivate so historical audit and asset records stay intact.
        user = self._require(user_id)
        user.active = False
        updated = self.repository.update(user)
        self.audit("USER_DEACTIVATED", performed_by, target_user_id=updated.user_id)
        return updated

    def assign_role(self, user_id, role, performed_by=None):
        user = self._require(user_id)
        if not user.active:
            raise ValueError("Roles cannot be assigned to an inactive account.")

        role = str(role or "").strip()
        if role not in VALID_ROLES:
            raise ValueError("Please select a valid system role.")

        previous_role = user.role
        user.role = role
        updated = self.repository.update(user)
        self.audit(
            "USER_ROLE_ASSIGNED",
            performed_by,
            target_user_id=updated.user_id,
            previous_role=previous_role,
            new_role=role,
        )
        return updated

    def search_users(self, search=None, role=None, active=None):
        needle = str(search).strip().casefold() if search else None
        matches = []

        for user in self.repository.get_all():
            if role is not None and user.role != role:
                continue
            if active is not None and user.active != active:
                continue
            if needle and not any(
                needle in str(value or "").casefold()
                for value in (user.username, user.full_name, user.email, user.employee_id)
            ):
                continue
            matches.append(user)

        return sorted(matches, key=lambda u: u.user_id)

    def set_password(self, user_id, password, performed_by=None):
        user = self._require(user_id)
        self.validate_password(password)
        from services.auth_service import hash_password

        user.password_hash = hash_password(password)
        user.failed_login_attempts = 0
        user.locked_until = None

        updated = self.repository.update(user)
        self.audit("USER_PASSWORD_SET", performed_by, target_user_id=updated.user_id)
        return updated

    def unlock_user(self, user_id, performed_by=None):
        user = self._require(user_id)
        user.failed_login_attempts = 0
        user.locked_until = None

        updated = self.repository.update(user)
        self.audit("USER_UNLOCKED", performed_by, target_user_id=updated.user_id)
        return updated

    def list_locked_users(self, now_iso):
        return [
            user
            for user in self.repository.get_all()
            if user.locked_until and user.locked_until > now_iso
        ]