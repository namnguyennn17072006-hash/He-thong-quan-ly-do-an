import re

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

PASSWORD_POLICY_ERROR = "Mật khẩu phải có ít nhất 8 ký tự, gồm cả chữ và số"


def validate_password_strength(value: str) -> str:
    """Ensure password has at least 8 characters, fits bcrypt's 72-byte limit, and has letters and digits."""
    if len(value.encode("utf-8")) > 72:
        raise ValueError("Mật khẩu tối đa 72 byte")
    if len(value) < 8 or not re.search(r"[A-Za-z]", value) or not re.search(r"\d", value):
        raise ValueError(PASSWORD_POLICY_ERROR)
    return value


class LoginRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=72)
    new_password: str = Field(min_length=8, max_length=72)

    @field_validator("new_password")
    @classmethod
    def check_new_password(cls, value: str) -> str:
        return validate_password_strength(value)


class UserOut(BaseModel):
    id: int
    email: str
    full_name: str
    phone: str | None
    roles: list[str]
    must_change_password: bool


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut
