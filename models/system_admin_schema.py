from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


#user account management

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
    employee_id: Optional[str] = Field(None, max_length=20)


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
    employee_id: Optional[str] = None
    failed_login_attempts: int = 0
    locked_until: Optional[str] = None
    last_login_at: Optional[str] = None


class PasswordReset(BaseModel):
    model_config = ConfigDict(extra="forbid")
    password: str = Field(..., min_length=8, max_length=128)


#roles and permissions management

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


#asset category and reference data management

class AssetCategoryCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    name: str = Field(..., min_length=2, max_length=100)
    code: str = Field(..., min_length=2, max_length=20, pattern=r"^[A-Za-z0-9_-]+$")
    description: Optional[str] = Field(None, max_length=500)


class AssetCategoryUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    is_active: Optional[bool] = None


class AssetCategoryResponse(BaseModel):
    category_id: int
    name: str
    code: str
    description: Optional[str] = None
    is_active: bool


class ReferenceValueResponse(BaseModel):
    value: str


#backup and restore

class BackupResponse(BaseModel):
    backup_id: str
    created_at: str
    created_by: Optional[str] = None
    checksum: str
    collections: dict[str, int]
    user_count: int
