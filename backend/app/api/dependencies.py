from collections.abc import Callable

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.session import get_db

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> dict:
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Thông tin xác thực không hợp lệ hoặc đã hết hạn",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        user_id = decode_access_token(token)
    except (jwt.InvalidTokenError, ValueError, KeyError):
        raise credentials_error

    user = db.execute(text("""
        SELECT id, email, full_name, phone, status, must_change_password
        FROM users WHERE id = :id
    """), {"id": user_id}).mappings().first()
    if user is None or user["status"] != "ACTIVE":
        raise credentials_error

    roles = db.execute(text("""
        SELECT r.code
        FROM user_roles ur JOIN roles r ON r.id = ur.role_id
        WHERE ur.user_id = :id ORDER BY r.code
    """), {"id": user_id}).scalars().all()
    return {**dict(user), "roles": list(roles)}


def require_roles(*allowed_roles: str) -> Callable:
    def role_guard(user: dict = Depends(get_current_user)) -> dict:
        if not set(user["roles"]).intersection(allowed_roles):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Bạn không có quyền thực hiện thao tác này")
        return user

    return role_guard
