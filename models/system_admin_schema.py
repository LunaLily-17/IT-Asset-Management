from enum import Enum

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class Role(str, Enum):
    ASSET_MANAGER = "Asset Manager"
    EMPLOYEE = "Employee"
    AUDITOR = "Auditor"
    SYSTEM_ADMINISTRATOR = "System Administrator"


class UserCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    username: str = Field(..., min_length=3, max_length=50)
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    role: Role
    password: str = Field(..., min_length=8, max_length=128)
    employee_id: str | None = Field(default=None, max_length=20)


class UserUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    username: str = Field(..., min_length=3, max_length=50)
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    role: Role


class UserResponse(BaseModel):
    user_id: int
    username: str
    full_name: str
    email: str
    role: str
    active: bool
    employee_id: str | None = None
    failed_login_attempts: int = 0
    locked_until: str | None = None
    last_login_at: str | None = None


class PasswordReset(BaseModel):
    model_config = ConfigDict(extra="forbid")

    password: str = Field(..., min_length=8, max_length=128)



class RoleAssignment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    role: Role


class PermissionUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    permissions: list[str] = Field(..., min_length=1)


class RoleResponse(BaseModel):
    role_id: str
    role_name: str
    permissions: list[str]




class AssetCategoryCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str = Field(..., min_length=2, max_length=100)
    code: str = Field(..., min_length=2, max_length=20, pattern=r"^[A-Za-z0-9_-]+$")
    description: str | None = Field(default=None, max_length=500)


class AssetCategoryUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    is_active: bool | None = None


class AssetCategoryResponse(BaseModel):
    category_id: int
    name: str
    code: str
    description: str | None = None
    is_active: bool


class ReferenceValueResponse(BaseModel):
    value: str



class BackupResponse(BaseModel):
    backup_id: str
    created_at: str
    created_by: str | None = None
    checksum: str
    collections: dict[str, int]
    user_count: int