from collections.abc import Callable

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.session import get_db
from app.repositories.user_repository import UserRepository

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def get_authenticated_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> dict:
    """Allow pending password changes only for profile and password endpoints."""
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Thông tin xác thực không hợp lệ hoặc đã hết hạn",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        user_id = decode_access_token(token)
    except (jwt.InvalidTokenError, ValueError, KeyError):
        raise credentials_error

    user_repo = UserRepository(db)
    user = user_repo.get_by_id(user_id)
    if user is None or user["status"] != "ACTIVE":
        raise credentials_error

    roles = user_repo.get_role_codes(user_id)
    return {**user, "roles": roles}


def get_current_user(user: dict = Depends(get_authenticated_user)) -> dict:
    if user["must_change_password"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn cần đổi mật khẩu trước khi tiếp tục.",
            headers={"X-Password-Change-Required": "true"},
        )
    return user


def require_roles(*allowed_roles: str) -> Callable:
    def role_guard(user: dict = Depends(get_current_user)) -> dict:
        if not set(user["roles"]).intersection(allowed_roles):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Bạn không có quyền thực hiện thao tác này")
        return user

    return role_guard
