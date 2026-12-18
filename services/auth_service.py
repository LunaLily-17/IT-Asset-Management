"""Authentication, password hashing, and HMAC-signed tokens (JWT-like) for ITAM.
"""

import base64
import hashlib
import hmac
import json
import os
import secrets
from datetime import datetime, timedelta, timezone

PBKDF2_ITERATIONS = 200_000
MAX_FAILED_ATTEMPTS = 5
LOCKOUT_MINUTES = 15
DEV_SECRET = "dev-only-change-me"
GENERIC_LOGIN_ERROR = "Invalid username or password"


class AuthenticationError(Exception):
    """Generic login failure; avoids revealing whether an account exists."""


class AccountLocked(AuthenticationError):
    """Raised when repeated failed logins trigger a temporary lockout."""


class InvalidToken(Exception):
    """Raised when a token is malformed, tampered with, or expired."""


def _secret_key() -> bytes:
    # Read dynamically so tests and env changes take effect without reloading.
    return os.getenv("ITAM_SECRET_KEY", DEV_SECRET).encode("utf-8")


def _token_ttl_minutes() -> int:
    try:
        return max(1, int(os.getenv("ITAM_TOKEN_TTL_MINUTES", "60")))
    except ValueError:
        return 60


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


# ---- Passwords -------------------------------------------------------------

def hash_password(password: str, salt: bytes | None = None) -> str:
    """Hash a password with PBKDF2-HMAC-SHA256 and a random salt."""
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored_hash: str | None) -> bool:
    """Verify a password against a stored PBKDF2 hash in constant time."""
    if not stored_hash:
        return False
    try:
        algorithm, iterations, salt_hex, digest_hex = stored_hash.split("$")
        if algorithm != "pbkdf2_sha256":
            return False
        candidate = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), int(iterations)
        )
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(candidate.hex(), digest_hex)


# Keep timing consistent for non-existent users so usernames can't be probed.
_DUMMY_HASH = hash_password("not-a-real-password")


# ---- Tokens ----------------------------------------------------------------

def _b64encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64decode(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def _sign(body: str) -> str:
    digest = hmac.new(_secret_key(), body.encode("ascii"), hashlib.sha256).digest()
    return _b64encode(digest)


def create_access_token(user, now: datetime | None = None) -> tuple[str, int]:
    """Create a signed access token and return `(token, ttl_seconds)`."""
    now = now or utc_now()
    ttl = _token_ttl_minutes() * 60
    issued_at = int(now.timestamp())
    payload = {
        "sub": user.user_id,
        "role": user.role,
        "emp": user.employee_id,
        "iat": issued_at,
        "exp": issued_at + ttl,
    }
    body = _b64encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    return f"{body}.{_sign(body)}", ttl


def decode_access_token(token: str, now: datetime | None = None) -> dict:
    """Validate signature, structure, and expiration; return the decoded payload."""
    if not token or token.count(".") != 1:
        raise InvalidToken("Malformed token")

    body, signature = token.split(".")
    if not hmac.compare_digest(signature, _sign(body)):
        raise InvalidToken("Bad signature")

    try:
        payload = json.loads(_b64decode(body))
    except (ValueError, UnicodeDecodeError) as exc:
        raise InvalidToken("Unreadable token") from exc

    if not isinstance(payload, dict) or "sub" not in payload or "exp" not in payload:
        raise InvalidToken("Incomplete token")

    current_ts = int((now or utc_now()).timestamp())
    if int(payload["exp"]) <= current_ts:
        raise InvalidToken("Token expired")

    return payload


# ---- Login -----------------------------------------------------------------

def _is_locked(user, now: datetime) -> bool:
    # ISO-8601 UTC strings sort and compare chronologically.
    return bool(user.locked_until) and user.locked_until > now.isoformat()


def _reject_without_account(user_service, password: str, actor, **audit_details) -> None:
    verify_password(password or "", _DUMMY_HASH)
    user_service.audit("LOGIN_FAILED", actor, **audit_details)
    raise AuthenticationError(GENERIC_LOGIN_ERROR)


def _record_wrong_password(user_service, user, now: datetime) -> None:
    user.failed_login_attempts += 1
    locked = user.failed_login_attempts >= MAX_FAILED_ATTEMPTS

    if locked:
        user.locked_until = (now + timedelta(minutes=LOCKOUT_MINUTES)).isoformat()
        user.failed_login_attempts = 0
        reason = "too many failed attempts"
        event = "ACCOUNT_LOCKED"
    else:
        reason = "wrong password"
        event = "LOGIN_FAILED"

    user_service.repository.update(user)
    user_service.audit(event, user.user_id, reason=reason)

    if locked:
        raise AccountLocked(
            f"Too many failed attempts. The account is locked for {LOCKOUT_MINUTES} minutes."
        )
    raise AuthenticationError(GENERIC_LOGIN_ERROR)


def authenticate(user_service, username: str, password: str, now: datetime | None = None):
    """Authenticate a user, enforce lockouts, and return `(user, token, ttl)`."""
    now = now or utc_now()
    user = user_service.get_by_username(username)

    if user is None:
        _reject_without_account(
            user_service,
            password,
            None,
            username=str(username or "")[:50],
            reason="unknown user",
        )

    if _is_locked(user, now):
        user_service.audit("LOGIN_BLOCKED", user.user_id, reason="account locked")
        raise AccountLocked(
            "Account is temporarily locked after repeated failed logins. "
            "Try again later or contact a System Administrator."
        )

    if not user.active:
        _reject_without_account(user_service, password, user.user_id, reason="inactive account")

    if not verify_password(password or "", user.password_hash):
        _record_wrong_password(user_service, user, now)

    user.failed_login_attempts = 0
    user.locked_until = None
    user.last_login_at = now.isoformat()
    user_service.repository.update(user)
    user_service.audit("LOGIN_SUCCEEDED", user.user_id)

    token, ttl = create_access_token(user, now)
    return user, token, ttl


def resolve_user_from_token(user_service, token: str) -> dict | None:
    """Resolve a bearer token to the current user dict expected by routes."""
    try:
        payload = decode_access_token(token)
    except InvalidToken:
        return None

    user = user_service.get_user(payload["sub"])
    if user is None or not user.active:
        return None

    # Pull role from the database so permission changes apply immediately.
    return {
        "user_id": str(user.user_id),
        "username": user.username,
        "role": user.role,
        "employee_id": user.employee_id,
    }