from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_authenticated_user, require_roles
from app.core.security import create_access_token, hash_password, verify_password
from app.db.session import get_db
from app.repositories.user_repository import UserRepository
from app.schemas.auth import ChangePasswordRequest, LoginRequest, TokenOut, UserOut

router = APIRouter(prefix="/auth", tags=["Xác thực & phân quyền"])


@router.post("/login", response_model=TokenOut)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user_repo = UserRepository(db)
    user = user_repo.get_auth_user_by_email(payload.email)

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
        failures = user_repo.increment_failed_login(user["id"], now + timedelta(minutes=15))
        db.commit()
        if failures >= 3:
            raise HTTPException(status_code=423, detail="Tài khoản tạm khóa 15 phút do đăng nhập sai nhiều lần")
        raise invalid

    if user["status"] != "ACTIVE":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tài khoản đã bị vô hiệu hoá. Liên hệ Giáo vụ khoa hoặc quản trị hệ thống",
        )

    roles = user_repo.get_role_codes(user["id"])
    if not roles:
        raise HTTPException(status_code=403, detail="Tài khoản chưa được gán vai trò")

    user_repo.record_successful_login(user["id"], now)
    db.commit()
    user_out = UserOut(
        id=user["id"], email=user["email"], full_name=user["full_name"],
        phone=user["phone"], roles=roles, must_change_password=bool(user["must_change_password"]),
    )
    return TokenOut(access_token=create_access_token(user["id"]), user=user_out)


@router.get("/me", response_model=UserOut)
def get_me(user: dict = Depends(get_authenticated_user)):
    return user


@router.post("/change-password")
def change_password(
    payload: ChangePasswordRequest,
    user: dict = Depends(get_authenticated_user),
    db: Session = Depends(get_db),
):
    user_repo = UserRepository(db)
    current_hash = user_repo.get_password_hash(user["id"])
    if current_hash is None or not verify_password(payload.current_password, current_hash):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Mật khẩu hiện tại không đúng")

    if payload.current_password == payload.new_password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Mật khẩu mới phải khác mật khẩu hiện tại")

    user_repo.update_password(user["id"], hash_password(payload.new_password))
    db.commit()
    return {"detail": "Đã đổi mật khẩu thành công"}


@router.get("/admin-check")
def admin_access_check(user: dict = Depends(require_roles("ADMIN"))):
    """Small protected endpoint useful for verifying backend RBAC."""
    return {"allowed": True, "user_id": user["id"], "required_role": "ADMIN"}
