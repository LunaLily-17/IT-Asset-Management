from dataclasses import dataclass, asdict, fields


@dataclass
class User:
    user_id: int
    username: str
    full_name: str
    email: str
    role: str
    active: bool = True
    # Links an Employee login to its record in the employees collection.
    employee_id: str | None = None
    password_hash: str | None = None
    failed_login_attempts: int = 0
    locked_until: str | None = None
    last_login_at: str | None = None

    def to_dict(self):
        return asdict(self)

    def to_public_dict(self):
        """Everything except the password hash - safe to send back from the API."""
        record = asdict(self)
        record.pop("password_hash", None)
        return record

    @classmethod
    def from_dict(cls, data):
        known = {f.name for f in fields(cls)}
        return cls(**{key: value for key, value in data.items() if key in known})
 