"""Login, password hashing and signed access tokens (standard library only).

Tokens are a small JSON payload signed with HMAC-SHA256, in the same spirit as a
JWT but without pulling in an extra dependency. Set ITAM_SECRET_KEY in the
environment for anything other than local development.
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


class AuthenticationError(Exception):
    """Login failed. The message is the same whatever the reason, so it doesn't reveal which
    accounts exist.
    """


class AccountLocked(AuthenticationError):
    """Used by story #26: too many failed logins lock the account for LOCKOUT_MINUTES."""


class InvalidToken(Exception):
    """The bearer token is malformed, tampered with or expired."""


def _secret_key() -> bytes:
    """Key used to sign tokens. Read on every call so tests and deployments can change it via the
    environment.
    """
    return os.getenv("ITAM_SECRET_KEY", DEV_SECRET).encode("utf-8")


def _token_ttl_minutes() -> int:
    """Token lifetime from ITAM_TOKEN_TTL_MINUTES (default 60, at least 1). A bad value falls back
    to 60.
    """
    try:
        return max(1, int(os.getenv("ITAM_TOKEN_TTL_MINUTES", "60")))
    except ValueError:
        return 60


def utc_now() -> datetime:
    """Current time in UTC (tokens and lockouts compare against it)."""
    return datetime.now(timezone.utc)


# ---- passwords -------------------------------------------------------------

def hash_password(password: str, salt: bytes | None = None) -> str:
    """PBKDF2-SHA256 with a random salt. The algorithm, iterations and salt are stored with the
    hash so it can be checked later.
    """
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored_hash: str | None) -> bool:
    """True if the password matches the stored hash. Uses a constant-time compare so timing doesn't
    leak how close a guess was.
    """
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


# Used when the username doesn't exist, so a wrong username takes about as long
# as a wrong password and doesn't give away which accounts exist.
_DUMMY_HASH = hash_password("not-a-real-password")


# ---- tokens ----------------------------------------------------------------

def _b64encode(raw: bytes) -> str:
    """URL-safe base64 without padding, as used in JWTs."""
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64decode(text: str) -> bytes:
    """Reverse of _b64encode (puts the padding back)."""
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def create_access_token(user, now: datetime | None = None) -> tuple[str, int]:
    """Signed token holding the user ID, role and expiry. Returns (token, lifetime in seconds).

    It is a cut-down JWT (payload.signature, HMAC-SHA256), so no extra library is needed.
    """
    now = now or utc_now()
    ttl = _token_ttl_minutes() * 60
    payload = {
        "sub": user.user_id,
        "role": user.role,
        "emp": user.employee_id,
        "iat": int(now.timestamp()),
        "exp": int(now.timestamp()) + ttl,
    }
    body = _b64encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signature = _b64encode(hmac.new(_secret_key(), body.encode("ascii"), hashlib.sha256).digest())
    return f"{body}.{signature}", ttl


def decode_access_token(token: str, now: datetime | None = None) -> dict:
    """Check a token's signature and expiry and return its payload, or raise InvalidToken."""
    if not token or token.count(".") != 1:
        raise InvalidToken("Malformed token")
    body, signature = token.split(".")
    expected = _b64encode(hmac.new(_secret_key(), body.encode("ascii"), hashlib.sha256).digest())
    if not hmac.compare_digest(signature, expected):
        raise InvalidToken("Bad signature")
    try:
        payload = json.loads(_b64decode(body))
    except (ValueError, UnicodeDecodeError) as exc:
        raise InvalidToken("Unreadable token") from exc
    if not isinstance(payload, dict) or "sub" not in payload or "exp" not in payload:
        raise InvalidToken("Incomplete token")
    if int(payload["exp"]) <= int((now or utc_now()).timestamp()):
        raise InvalidToken("Token expired")
    return payload


# ---- login -----------------------------------------------------------------

GENERIC_LOGIN_ERROR = "Invalid username or password"


def _is_locked(user, now: datetime) -> bool:
    # Both sides are ISO-8601 UTC strings, which compare correctly as text.
    return bool(user.locked_until) and user.locked_until > now.isoformat()


def _reject_without_account(user_service, password: str, actor, **audit_details) -> None:
    """Fail an unknown or inactive account in the same time a wrong password takes.

    Hashing against a dummy hash means an attacker can't tell from the response
    time whether the username exists.
    """
    verify_password(password or "", _DUMMY_HASH)
    user_service.audit("LOGIN_FAILED", actor, **audit_details)
    raise AuthenticationError(GENERIC_LOGIN_ERROR)


def _record_wrong_password(user_service, user, now: datetime) -> None:
    """Count a failed attempt and always raise AuthenticationError. Story #26 adds the lockout.
    """
    user.failed_login_attempts += 1
    user_service.repository.update(user)
    user_service.audit("LOGIN_FAILED", user.user_id, reason="wrong password")
    raise AuthenticationError(GENERIC_LOGIN_ERROR)


def authenticate(user_service, username: str, password: str, now: datetime | None = None):
    """Check credentials, and return (user, token, ttl) (#25). Story #26 adds the lockout policy.

    Used by the terminal app's login screen. `now` can be passed in so tests can control time.
    """
    now = now or utc_now()
    user = user_service.get_by_username(username)

    if user is None:
        _reject_without_account(user_service, password, None,
                                username=str(username or "")[:50], reason="unknown user")

    if not user.active:
        _reject_without_account(user_service, password, user.user_id, reason="inactive account")

    if not verify_password(password or "", user.password_hash):
        _record_wrong_password(user_service, user, now)

    # Success: clear any earlier failures.
    user.failed_login_attempts = 0
    user.locked_until = None
    user.last_login_at = now.isoformat()
    user_service.repository.update(user)
    user_service.audit("LOGIN_SUCCEEDED", user.user_id)
    token, ttl = create_access_token(user, now)
    return user, token, ttl


def resolve_user_from_token(user_service, token: str) -> dict | None:
    """Turn a bearer token into the request.state.user dict the routes expect."""
    try:
        payload = decode_access_token(token)
    except InvalidToken:
        return None
    user = user_service.get_user(payload["sub"])
    if user is None or not user.active:
        return None
    # Role comes from the stored account, so a role change takes effect straight away.
    return {
        "user_id": str(user.user_id),
        "username": user.username,
        "role": user.role,
        "employee_id": user.employee_id,
    }
