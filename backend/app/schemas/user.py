from datetime import datetime
import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.schemas.auth import validate_password_strength

EDU_EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.edu(\.[a-z]{2})?$", re.IGNORECASE)
USER_CODE_RE = re.compile(r"^[A-Za-z0-9._-]{1,20}$")

ROLE_ALIASES = {
    "HEAD_OF_DEPARTMENT": "HEAD_OF_DEPT",
    "SYSTEM_ADMIN": "ADMIN",
}


def normalize_role_codes(roles: list[str]) -> list[str]:
    """Normalize role aliases and deduplicate while preserving order."""
    seen: set[str] = set()
    normalized: list[str] = []
    for raw in roles:
        code = ROLE_ALIASES.get(raw.strip().upper(), raw.strip().upper())
        if code and code not in seen:
            seen.add(code)
            normalized.append(code)
    return normalized


def validate_edu_email(email: str) -> str:
    """Validate school-issued .edu/.edu.vn email format and normalize lowercase."""
    cleaned = email.strip().lower()
    if len(cleaned) > 255:
        raise ValueError("Email tối đa 255 ký tự")
    if not EDU_EMAIL_RE.match(cleaned):
        raise ValueError("Phải là email trường cấp, đuôi .edu hoặc .edu.vn")
    return cleaned


def validate_user_code(value: str | None) -> str | None:
    """Validate optional student or lecturer code."""
    if value is None:
        return None
    cleaned = value.strip()
    if not cleaned:
        return None
    if not USER_CODE_RE.match(cleaned):
        raise ValueError("Mã số chỉ gồm chữ, số, dấu chấm, gạch (tối đa 20 ký tự)")
    return cleaned


class UserAdminOut(BaseModel):
    department_id: int | None = None
    faculty_ids: list[int] = Field(default_factory=list)
    id: int
    email: str
    full_name: str
    user_code: str | None = None
    phone: str | None = None
    roles: list[str]
    is_active: bool
    locked_until: datetime | None = None
    must_change_password: bool
    created_at: datetime


class AssignmentRequest(BaseModel):
    faculty_ids: list[int] | None = None
    # Explicit confirmation refers to both the unit and the incumbent seen by Admin.
    confirmed_heads: dict[str, int] = Field(default_factory=dict)


class UserCreateRequest(AssignmentRequest):
    model_config = ConfigDict(str_strip_whitespace=True)

    full_name: str = Field(min_length=1, max_length=150)
    email: EmailStr
    user_code: str | None = None
    phone: str | None = Field(default=None, max_length=20)
    roles: list[str] = Field(min_length=1)
    password: str = Field(min_length=8, max_length=72)
    must_change_password: Literal[True] = True
    is_active: bool = True
    department_id: int | None = None

    @field_validator("email")
    @classmethod
    def check_email(cls, value: EmailStr) -> str:
        return validate_edu_email(str(value))

    @field_validator("user_code")
    @classmethod
    def check_user_code(cls, value: str | None) -> str | None:
        return validate_user_code(value)

    @field_validator("phone")
    @classmethod
    def check_phone(cls, value: str | None) -> str | None:
        return value or None

    @field_validator("roles")
    @classmethod
    def check_roles(cls, value: list[str]) -> list[str]:
        codes = normalize_role_codes(value)
        if not codes:
            raise ValueError("Chọn ít nhất một vai trò")
        return codes

    @field_validator("password")
    @classmethod
    def check_password(cls, value: str) -> str:
        return validate_password_strength(value)


class UserUpdateRequest(AssignmentRequest):
    model_config = ConfigDict(str_strip_whitespace=True)

    full_name: str | None = Field(default=None, min_length=1, max_length=150)
    email: EmailStr | None = None
    user_code: str | None = None
    phone: str | None = Field(default=None, max_length=20)
    roles: list[str] | None = Field(default=None, min_length=1)
    new_password: str | None = Field(default=None, min_length=8, max_length=72)
    must_change_password: Literal[True] | None = None
    is_active: bool | None = None
    department_id: int | None = None

    @field_validator("email")
    @classmethod
    def check_email(cls, value: EmailStr | None) -> str | None:
        return validate_edu_email(str(value)) if value is not None else None

    @field_validator("user_code")
    @classmethod
    def check_user_code(cls, value: str | None) -> str | None:
        return validate_user_code(value)

    @field_validator("phone")
    @classmethod
    def check_phone(cls, value: str | None) -> str | None:
        return value or None

    @field_validator("roles")
    @classmethod
    def check_roles(cls, value: list[str] | None) -> list[str] | None:
        if value is None:
            return None
        codes = normalize_role_codes(value)
        if not codes:
            raise ValueError("Chọn ít nhất một vai trò")
        return codes

    @field_validator("new_password")
    @classmethod
    def check_new_password(cls, value: str | None) -> str | None:
        return validate_password_strength(value) if value is not None else None


class UserImportRowIn(BaseModel):
    department_code: str | None = None
    line: int = Field(ge=1)
    email: str = ""
    full_name: str = ""
    user_code: str | None = None
    phone: str | None = None
    roles: list[str] = Field(default_factory=list)


class UsersImportRequest(BaseModel):
    file_name: str = Field(default="import.xlsx", min_length=1, max_length=255)
    rows: list[UserImportRowIn] = Field(min_length=1, max_length=2000)


class UserImportCreatedOut(BaseModel):
    line: int
    email: str
    full_name: str
    user_code: str | None = None
    initial_password: str


class UserImportErrorOut(BaseModel):
    line: int
    code: str
    message: str


class UsersImportOut(BaseModel):
    total: int
    success: int
    created: list[UserImportCreatedOut] = Field(default_factory=list)
    errors: list[UserImportErrorOut]
