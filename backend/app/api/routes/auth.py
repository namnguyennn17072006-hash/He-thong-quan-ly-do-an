from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_roles
from app.core.security import create_access_token, hash_password, verify_password
from app.db.session import get_db
from app.schemas.auth import ChangePasswordRequest, LoginRequest, TokenOut, UserOut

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
    locked_until = user["locked_until"]
    if isinstance(locked_until, str):
        locked_until = datetime.fromisoformat(locked_until)
    if locked_until is not None and locked_until > now:
        raise HTTPException(status_code=423, detail="Tài khoản tạm khóa do đăng nhập sai nhiều lần")

    if not verify_password(payload.password, user["password_hash"]):
        if user["status"] != "ACTIVE":
            raise invalid
        # Cộng số lần sai NGAY TRONG câu UPDATE (không đọc - cộng - ghi): nhiều lượt sai gửi đồng thời
        # vẫn được đếm đủ và khóa tài khoản. (Phát hiện nhờ integration_tests/test_mysql.py)
        # locked_until đứng trước để MySQL (gán trái -> phải) và SQLite (dùng giá trị cũ) cho cùng kết quả.
        db.execute(text("""
            UPDATE users
            SET locked_until = CASE WHEN failed_login_count + 1 >= 3 THEN :lock_until ELSE NULL END,
                failed_login_count = CASE WHEN failed_login_count >= 255 THEN 255 ELSE failed_login_count + 1 END
            WHERE id = :id
        """), {"lock_until": now + timedelta(minutes=15), "id": user["id"]})
        db.commit()
        failures = db.execute(text("SELECT failed_login_count FROM users WHERE id = :id"), {"id": user["id"]}).scalar()
        if int(failures or 0) >= 3:
            raise HTTPException(status_code=423, detail="Tài khoản tạm khóa 15 phút do đăng nhập sai nhiều lần")
        raise invalid

    if user["status"] != "ACTIVE":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tài khoản đã bị vô hiệu hoá. Liên hệ Giáo vụ khoa hoặc quản trị hệ thống",
        )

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


@router.post("/change-password")
def change_password(
    payload: ChangePasswordRequest,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = db.execute(
        text("SELECT password_hash FROM users WHERE id = :id"),
        {"id": user["id"]},
    ).mappings().first()
    if row is None or not verify_password(payload.current_password, row["password_hash"]):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Mật khẩu hiện tại không đúng")

    if payload.current_password == payload.new_password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Mật khẩu mới phải khác mật khẩu hiện tại")

    db.execute(
        text("""
            UPDATE users
            SET password_hash = :password_hash, must_change_password = 0
            WHERE id = :id
        """),
        {"password_hash": hash_password(payload.new_password), "id": user["id"]},
    )
    db.commit()
    return {"detail": "Đã đổi mật khẩu thành công"}


@router.get("/admin-check")
def admin_access_check(user: dict = Depends(require_roles("ADMIN"))):
    """Small protected endpoint useful for verifying backend RBAC."""
    return {"allowed": True, "user_id": user["id"], "required_role": "ADMIN"}
