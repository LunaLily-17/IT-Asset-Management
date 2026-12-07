from dataclasses import asdict, dataclass, fields


@dataclass
class User:
    
    user_id: int
    username: str
    full_name: str
    email: str
    role: str
    active: bool = True
    # Connects an Employee login to their matching entry in `employees`
    employee_id: str | None = None
    password_hash: str | None = None
    failed_login_attempts: int = 0
    locked_until: str | None = None
    last_login_at: str | None = None

    def to_dict(self) -> dict:
        """Serialize the full user record for storage."""
        return asdict(self)

    def to_public_dict(self) -> dict:
        data = asdict(self)
        data.pop("password_hash", None)
        return data

    @classmethod
    def from_dict(cls, raw: dict) -> "User":
        """Build a `User` from a dictionary, ignoring any unexpected extra keys."""
        valid_fields = {field.name for field in fields(cls)}
        filtered = {key: value for key, value in raw.items() if key in valid_fields}
        return cls(**filtered)