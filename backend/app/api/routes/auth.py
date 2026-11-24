from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_roles
from app.core.security import create_access_token, verify_password
from app.db.session import get_db
from app.schemas.auth import LoginRequest, TokenOut, UserOut

router = APIRouter(prefix="/auth", tags=["Xác thực & phân quyền"])


@router.post("/login", response_model=TokenOut)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.execute(text("""
        SELECT id, email, password_hash, full_name, phone, status,
               failed_login_count, locked_until, must_change_password
        FROM users WHERE email = :email
    """), {"email": payload.email.lower()}).mappings().first()

    # Use a generic error to avoid revealing whether an account exists.
    invalid = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Email hoặc mật khẩu không đúng")
    if user is None:
        raise invalid
    now = datetime.now()
    if user["status"] != "ACTIVE":
        # Keep the response generic to reduce account enumeration.
        raise invalid
    if user["locked_until"] is not None and user["locked_until"] > now:
        raise HTTPException(status_code=423, detail="Tài khoản tạm khóa do đăng nhập sai nhiều lần")

    if not verify_password(payload.password, user["password_hash"]):
        failures = int(user["failed_login_count"]) + 1
        lock_until = now + timedelta(minutes=15) if failures >= 3 else None
        db.execute(text("""
            UPDATE users SET failed_login_count = :failures, locked_until = :locked_until
            WHERE id = :id
        """), {"failures": min(failures, 255), "locked_until": lock_until, "id": user["id"]})
        db.commit()
        if lock_until:
            raise HTTPException(status_code=423, detail="Tài khoản tạm khóa 15 phút do đăng nhập sai nhiều lần")
        raise invalid

    roles = db.execute(text("""
        SELECT r.code FROM user_roles ur JOIN roles r ON r.id = ur.role_id
        WHERE ur.user_id = :id ORDER BY r.code
    """), {"id": user["id"]}).scalars().all()
    if not roles:
        raise HTTPException(status_code=403, detail="Tài khoản chưa được gán vai trò")

    db.execute(text("""
        UPDATE users SET failed_login_count = 0, locked_until = NULL, last_login_at = :now
        WHERE id = :id
    """), {"now": now, "id": user["id"]})
    db.commit()
    user_out = UserOut(
        id=user["id"], email=user["email"], full_name=user["full_name"],
        phone=user["phone"], roles=list(roles), must_change_password=bool(user["must_change_password"]),
    )
    return TokenOut(access_token=create_access_token(user["id"]), user=user_out)


@router.get("/me", response_model=UserOut)
def get_me(user: dict = Depends(get_current_user)):
    return user


@router.get("/admin-check")
def admin_access_check(user: dict = Depends(require_roles("ADMIN"))):
    """Small protected endpoint useful for verifying backend RBAC."""
    return {"allowed": True, "user_id": user["id"], "required_role": "ADMIN"}
