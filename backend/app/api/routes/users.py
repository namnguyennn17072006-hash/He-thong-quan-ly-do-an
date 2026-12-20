from datetime import datetime
import json

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.dependencies import require_roles
from app.core.security import generate_temp_password, hash_password
from app.db.session import get_db
from app.repositories.user_repository import UserRepository
from app.schemas.user import (
    EDU_EMAIL_RE,
    USER_CODE_RE,
    UserAdminOut,
    UserCreateRequest,
    UserImportCreatedOut,
    UserImportErrorOut,
    UsersImportOut,
    UsersImportRequest,
    UserUpdateRequest,
    normalize_role_codes,
)

router = APIRouter(prefix="/users", tags=["Quản lý tài khoản"])


def _fetch_role_map(db: Session) -> dict[str, int]:
    return UserRepository(db).get_role_map()


def _resolve_role_ids(role_codes: list[str], role_map: dict[str, int]) -> list[int]:
    unknown = [code for code in role_codes if code not in role_map]
    if unknown:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Vai trò không hợp lệ: {', '.join(unknown)}",
        )
    return [role_map[code] for code in role_codes]


def _lock_assignments(db: Session) -> None:
    # Authentication already opened a repeatable-read snapshot. Start fresh and
    # serialize admin edits before reading ownership (including vacant units).
    if db.get_bind().dialect.name == "mysql":
        db.rollback()
        db.execute(text("SELECT id FROM roles WHERE code='HEAD_OF_DEPT' FOR UPDATE")).one()


def _units(db: Session) -> dict:
    departments = db.execute(text("""
        SELECT d.id, d.code, d.name, h.user_id AS head_id
        FROM departments d LEFT JOIN (
            SELECT lp.department_id, lp.user_id FROM lecturer_profiles lp
            JOIN user_roles ur ON ur.user_id=lp.user_id JOIN roles r ON r.id=ur.role_id
            WHERE r.code='HEAD_OF_DEPT'
        ) h ON h.department_id=d.id ORDER BY d.id
    """)).mappings().all()
    faculties = db.execute(text("SELECT id, code, name, head_id FROM faculties ORDER BY id")).mappings().all()
    return {"departments": departments, "faculties": faculties}


@router.get("/units")
def list_units(_: dict = Depends(require_roles("ADMIN")), db: Session = Depends(get_db)):
    return _units(db)


def _prepare_assignment(
    db: Session, payload: UserCreateRequest | UserUpdateRequest, roles: list[str],
    code: str | None, existing: dict | None = None,
) -> tuple[list[str], int | None, set[int]]:
    previous = existing or {}
    uid = previous.get("id")
    roles = list(roles)
    if {"HEAD_OF_DEPT", "HEAD_OF_FACULTY"}.intersection(roles) and "LECTURER" not in roles:
        roles.append("LECTURER")
    if "LECTURER" in roles and "STUDENT" in roles:
        raise HTTPException(400, "Mỗi tài khoản chỉ có một hồ sơ sinh viên hoặc giảng viên")
    units = _units(db)
    dept = payload.department_id if "department_id" in payload.model_fields_set else previous.get("department_id")
    faculties = set(payload.faculty_ids if payload.faculty_ids is not None else previous.get("faculty_ids", []))
    active = payload.is_active if payload.is_active is not None else previous.get("is_active", True)
    if existing:
        loses_faculty = previous["faculty_ids"] and (
            not active or "HEAD_OF_FACULTY" not in roles or not faculties.issuperset(previous["faculty_ids"])
        )
        loses_department = "HEAD_OF_DEPT" in previous["roles"] and previous["department_id"] and (
            not active or "HEAD_OF_DEPT" not in roles or dept != previous["department_id"]
        )
        if loses_faculty or loses_department:
            raise HTTPException(409, "Hãy chuyển giao chức vụ cho người khác trước khi thay đổi tài khoản")
    if not active and {"HEAD_OF_FACULTY", "HEAD_OF_DEPT"}.intersection(roles):
        raise HTTPException(400, "Chỉ bổ nhiệm tài khoản đang hoạt động")
    if _profile_kind_for_roles(roles):
        if not code:
            raise HTTPException(409 if existing and previous["user_code"] else 400, "Cần mã số sinh viên hoặc giảng viên")
        if dept not in {d["id"] for d in units["departments"]}:
            raise HTTPException(400, "Cần chọn bộ môn hợp lệ")
    if bool(faculties) != ("HEAD_OF_FACULTY" in roles) or not faculties.issubset(
        f["id"] for f in units["faculties"]
    ):
        raise HTTPException(400, "Chọn khoa phụ trách phù hợp với vai trò Chủ nhiệm khoa")

    changes = {}
    seen = set()
    for kind, targets in (("departments", {dept} if "HEAD_OF_DEPT" in roles else set()),
                          ("faculties", faculties)):
        for unit in units[kind]:
            if unit["id"] not in targets:
                continue
            key = f"{kind}:{unit['id']}"
            owner = unit["head_id"]
            if key in seen:
                raise HTTPException(409, "Bộ môn có nhiều Chủ nhiệm, cần rà soát dữ liệu trước khi bổ nhiệm")
            seen.add(key)
            if owner is not None and owner != uid:
                changes[key] = owner
    if changes != payload.confirmed_heads:
        raise HTTPException(409, "Cần xác nhận đúng người chuyển giao. Hãy tải lại danh sách tài khoản.")
    return roles, dept, faculties


def _apply_assignment(
    db: Session, uid: int, roles: list[str], code: str | None, faculties: set[int],
    confirmed_heads: dict[str, int],
) -> None:
    staff_code = None if _profile_kind_for_roles(roles) else code
    db.execute(text("UPDATE users SET staff_code=:code WHERE id=:uid"), {"code": staff_code, "uid": uid})
    for fid in faculties:
        db.execute(text("UPDATE faculties SET head_id=:uid WHERE id=:fid"), {"uid": uid, "fid": fid})
    for unit, old_id in confirmed_heads.items():
        role = "HEAD_OF_DEPT"
        if unit.startswith("faculties:"):
            if db.execute(text("SELECT 1 FROM faculties WHERE head_id=:id"), {"id": old_id}).first():
                continue
            role = "HEAD_OF_FACULTY"
        db.execute(text("""
            DELETE FROM user_roles WHERE user_id=:id AND role_id=(SELECT id FROM roles WHERE code=:role)
        """), {"id": old_id, "role": role})


def _profile_kind_for_roles(roles: list[str]) -> str | None:
    role_set = set(roles)
    if "LECTURER" in role_set or "HEAD_OF_DEPT" in role_set:
        return "LECTURER"
    if "STUDENT" in role_set:
        return "STUDENT"
    return None


def _ensure_unique_email_and_code(
    db: Session,
    email: str | None,
    user_code: str | None,
    exclude_user_id: int | None = None,
) -> None:
    if email is not None:
        params: dict = {"email": email}
        sql = "SELECT id FROM users WHERE email = :email"
        if exclude_user_id is not None:
            sql += " AND id <> :exclude_id"
            params["exclude_id"] = exclude_user_id
        if db.execute(text(sql), params).first() is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email đã được dùng cho tài khoản khác")

    if user_code is not None:
        params = {"code": user_code}
        staff_sql = "SELECT id FROM users WHERE staff_code = :code"
        student_sql = "SELECT user_id FROM student_profiles WHERE student_code = :code"
        lecturer_sql = "SELECT user_id FROM lecturer_profiles WHERE lecturer_code = :code"
        if exclude_user_id is not None:
            staff_sql += " AND id <> :exclude_id"
            student_sql += " AND user_id <> :exclude_id"
            lecturer_sql += " AND user_id <> :exclude_id"
            params["exclude_id"] = exclude_user_id
        if (
            db.execute(text(staff_sql), params).first() is not None
            or db.execute(text(student_sql), params).first() is not None
            or db.execute(text(lecturer_sql), params).first() is not None
        ):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Mã số đã được dùng cho tài khoản khác")


def _sync_user_profile(
    db: Session,
    user_id: int,
    roles: list[str],
    user_code: str | None,
    department_id: int | None,
) -> None:
    """Keep student_profiles / lecturer_profiles aligned when user_code is present."""
    kind = _profile_kind_for_roles(roles)
    has_student = db.execute(text("SELECT 1 FROM student_profiles WHERE user_id = :id"), {"id": user_id}).first() is not None
    has_lecturer = db.execute(text("SELECT 1 FROM lecturer_profiles WHERE user_id = :id"), {"id": user_id}).first() is not None

    if kind is None or user_code is None:
        try:
            if has_student:
                db.execute(text("DELETE FROM student_profiles WHERE user_id = :id"), {"id": user_id})
            if has_lecturer:
                db.execute(text("DELETE FROM lecturer_profiles WHERE user_id = :id"), {"id": user_id})
        except IntegrityError:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Không thể xóa hồ sơ mã số vì tài khoản đã gắn với đề tài hoặc đồ án",
            )
        return

    if department_id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Chưa có dữ liệu khoa/bộ môn để lưu mã số sinh viên hoặc giảng viên",
        )

    try:
        if kind == "STUDENT":
            if has_lecturer:
                db.execute(text("DELETE FROM lecturer_profiles WHERE user_id = :id"), {"id": user_id})
            if has_student:
                db.execute(
                    text("UPDATE student_profiles SET student_code = :code, department_id = :dept WHERE user_id = :id"),
                    {"id": user_id, "code": user_code, "dept": department_id},
                )
            else:
                db.execute(
                    text("INSERT INTO student_profiles (user_id, student_code, department_id) VALUES (:id, :code, :dept)"),
                    {"id": user_id, "code": user_code, "dept": department_id},
                )
        else:
            if has_student:
                db.execute(text("DELETE FROM student_profiles WHERE user_id = :id"), {"id": user_id})
            if has_lecturer:
                db.execute(
                    text("UPDATE lecturer_profiles SET lecturer_code = :code, department_id = :dept WHERE user_id = :id"),
                    {"id": user_id, "code": user_code, "dept": department_id},
                )
            else:
                db.execute(
                    text("INSERT INTO lecturer_profiles (user_id, lecturer_code, department_id) VALUES (:id, :code, :dept)"),
                    {"id": user_id, "code": user_code, "dept": department_id},
                )
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Không thể thay đổi hồ sơ vì tài khoản đã có dữ liệu liên kết",
        )


def _fetch_users(db: Session, user_id: int | None = None) -> list[dict]:
    return UserRepository(db).list_users_with_roles(user_id=user_id)


def _get_user_or_404(db: Session, user_id: int) -> dict:
    items = _fetch_users(db, user_id=user_id)
    if not items:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy tài khoản")
    return items[0]


def _insert_user_record(
    db: Session,
    email: str,
    full_name: str,
    phone: str | None,
    password_hash: str,
    role_ids: list[int],
    roles: list[str],
    user_code: str | None,
    department_id: int | None,
    is_active: bool = True,
    must_change_password: bool = True,
) -> int:
    now = datetime.now()
    result = db.execute(
        text("""
            INSERT INTO users (email, password_hash, full_name, phone, status, must_change_password, created_at, updated_at)
            VALUES (:email, :password_hash, :full_name, :phone, :status, :must_change, :now, :now)
        """),
        {
            "email": email,
            "password_hash": password_hash,
            "full_name": full_name,
            "phone": phone,
            "status": "ACTIVE" if is_active else "DISABLED",
            "must_change": 1 if must_change_password else 0,
            "now": now,
        },
    )
    user_id = int(result.lastrowid)
    for role_id in role_ids:
        db.execute(
            text("INSERT INTO user_roles (user_id, role_id) VALUES (:user_id, :role_id)"),
            {"user_id": user_id, "role_id": role_id},
        )
    if user_code is not None:
        _sync_user_profile(db, user_id, roles, user_code, department_id)
    return user_id


@router.get("", response_model=list[UserAdminOut])
def list_users(
    role: str | None = Query(default=None),
    q: str | None = Query(default=None),
    _: dict = Depends(require_roles("ADMIN")),
    db: Session = Depends(get_db),
):
    users = _fetch_users(db)
    if role and role.strip():
        normalized_roles = normalize_role_codes([role])
        if normalized_roles:
            users = [u for u in users if normalized_roles[0] in u["roles"]]
    if q and q.strip():
        needle = q.strip().lower()
        users = [
            u for u in users
            if needle in u["full_name"].lower()
            or needle in u["email"].lower()
            or (u["user_code"] and needle in u["user_code"].lower())
        ]
    return users


@router.post("", response_model=UserAdminOut, status_code=status.HTTP_201_CREATED)
def create_user(
    payload: UserCreateRequest,
    _: dict = Depends(require_roles("ADMIN")),
    db: Session = Depends(get_db),
):
    _lock_assignments(db)
    _ensure_unique_email_and_code(db, payload.email, payload.user_code)
    roles, dept, faculties = _prepare_assignment(db, payload, payload.roles, payload.user_code)
    role_ids = _resolve_role_ids(roles, _fetch_role_map(db))

    user_id = _insert_user_record(
        db=db,
        email=payload.email,
        full_name=payload.full_name,
        phone=payload.phone,
        password_hash=hash_password(payload.password),
        role_ids=role_ids,
        roles=roles,
        user_code=payload.user_code,
        department_id=dept,
        is_active=payload.is_active,
        must_change_password=payload.must_change_password,
    )
    _apply_assignment(db, user_id, roles, payload.user_code, faculties, payload.confirmed_heads)
    db.commit()
    return _get_user_or_404(db, user_id)


@router.put("/{user_id}", response_model=UserAdminOut)
def update_user(
    user_id: int,
    payload: UserUpdateRequest,
    current_user: dict = Depends(require_roles("ADMIN")),
    db: Session = Depends(get_db),
):
    _lock_assignments(db)
    existing = _get_user_or_404(db, user_id)
    fields = payload.model_fields_set

    if user_id == current_user["id"]:
        if "is_active" in fields and payload.is_active is False:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Không thể tự vô hiệu hoá tài khoản của mình")
        if "roles" in fields and payload.roles is not None and "ADMIN" not in payload.roles:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Không thể tự bỏ vai trò Quản trị của mình")

    next_email = payload.email if "email" in fields and payload.email is not None else existing["email"]
    next_code = payload.user_code if "user_code" in fields else existing["user_code"]
    _ensure_unique_email_and_code(
        db,
        next_email if "email" in fields else None,
        next_code if ("user_code" in fields or "roles" in fields) else None,
        exclude_user_id=user_id,
    )

    next_roles, dept, faculties = _prepare_assignment(
        db, payload, payload.roles or existing["roles"], next_code, existing
    )
    updates: dict[str, object] = {"id": user_id, "updated_at": datetime.now()}
    set_clauses = ["updated_at = :updated_at"]

    if "full_name" in fields and payload.full_name is not None:
        set_clauses.append("full_name = :full_name")
        updates["full_name"] = payload.full_name
    if "email" in fields and payload.email is not None:
        set_clauses.append("email = :email")
        updates["email"] = payload.email
    if "phone" in fields:
        set_clauses.append("phone = :phone")
        updates["phone"] = payload.phone
    if "is_active" in fields and payload.is_active is not None:
        set_clauses.append("status = :status")
        updates["status"] = "ACTIVE" if payload.is_active else "DISABLED"
    if "new_password" in fields and payload.new_password is not None:
        set_clauses.append("password_hash = :password_hash")
        updates["password_hash"] = hash_password(payload.new_password)
    if payload.new_password is not None or payload.must_change_password:
        set_clauses.append("must_change_password = 1")

    db.execute(text(f"UPDATE users SET {', '.join(set_clauses)} WHERE id = :id"), updates)

    if set(next_roles) != set(existing["roles"]):
        role_map = _fetch_role_map(db)
        role_ids = _resolve_role_ids(next_roles, role_map)
        db.execute(text("DELETE FROM user_roles WHERE user_id = :id"), {"id": user_id})
        for role_id in role_ids:
            db.execute(
                text("INSERT INTO user_roles (user_id, role_id) VALUES (:user_id, :role_id)"),
                {"user_id": user_id, "role_id": role_id},
            )

    if {"user_code", "roles", "department_id"}.intersection(fields):
        _sync_user_profile(db, user_id, next_roles, next_code, dept)
    _apply_assignment(db, user_id, next_roles, next_code, faculties, payload.confirmed_heads)

    db.commit()
    return _get_user_or_404(db, user_id)


@router.post("/{user_id}/unlock", response_model=UserAdminOut)
def unlock_user(
    user_id: int,
    _: dict = Depends(require_roles("ADMIN")),
    db: Session = Depends(get_db),
):
    _get_user_or_404(db, user_id)
    db.execute(
        text("UPDATE users SET failed_login_count = 0, locked_until = NULL, updated_at = :now WHERE id = :id"),
        {"now": datetime.now(), "id": user_id},
    )
    db.commit()
    return _get_user_or_404(db, user_id)


@router.post("/import", response_model=UsersImportOut)
def import_users(
    payload: UsersImportRequest,
    current_user: dict = Depends(require_roles("ADMIN")),
    db: Session = Depends(get_db),
):
    role_map = _fetch_role_map(db)
    departments = {code.upper(): uid for uid, code in db.execute(text("SELECT id, code FROM departments"))}
    existing_emails = {
        row.lower()
        for row in db.execute(text("SELECT email FROM users")).scalars().all()
    }
    existing_codes = set(
        db.execute(text("SELECT student_code FROM student_profiles")).scalars().all()
    ) | set(
        db.execute(text("SELECT lecturer_code FROM lecturer_profiles")).scalars().all()
    )

    existing_codes.update(db.execute(text("SELECT staff_code FROM users WHERE staff_code IS NOT NULL")).scalars())
    existing_codes = {code.upper() for code in existing_codes}
    created_records: list[UserImportCreatedOut] = []
    errors: list[UserImportErrorOut] = []
    error_records: list[dict] = []
    success_count = 0

    for row in payload.rows:
        email = row.email.strip().lower()
        full_name = " ".join(row.full_name.split())
        user_code = row.user_code.strip() if row.user_code and row.user_code.strip() else None
        phone = row.phone.strip()[:20] if row.phone and row.phone.strip() else None
        roles = normalize_role_codes(row.roles)
        dept = departments.get((row.department_code or "").strip().upper())

        err_code: str | None = None
        err_msg: str | None = None

        if not email or len(email) > 255 or not EDU_EMAIL_RE.match(email):
            err_code = "INVALID_FORMAT"
            err_msg = "Email không hợp lệ hoặc không phải email trường (.edu / .edu.vn)"
        elif email in existing_emails:
            err_code = "DUPLICATE_EMAIL"
            err_msg = f"Email {email} đã tồn tại"
        elif not full_name or len(full_name) > 150:
            err_code = "INVALID_FORMAT"
            err_msg = "Họ tên không hợp lệ"
        elif user_code is not None and not USER_CODE_RE.match(user_code):
            err_code = "INVALID_FORMAT"
            err_msg = f"Mã số {user_code} không đúng định dạng"
        elif user_code is not None and user_code.upper() in existing_codes:
            err_code = "DUPLICATE_CODE"
            err_msg = f"Mã số {user_code} đã tồn tại"
        elif not roles or any(code not in role_map for code in roles):
            err_code = "INVALID_FORMAT"
            err_msg = "Vai trò không hợp lệ hoặc bị trống"
        elif "ADMIN" in roles:
            err_code = "OTHER"
            err_msg = "Không nhập vai trò Quản trị qua file"

        elif roles not in (["STUDENT"], ["LECTURER"]):
            err_code, err_msg = "INVALID_FORMAT", "Chỉ nhập sinh viên hoặc giảng viên"
        elif not user_code or not dept:
            err_code, err_msg = "INVALID_FORMAT", "Thiếu mã số hoặc mã bộ môn không hợp lệ"

        if err_code is not None and err_msg is not None:
            errors.append(UserImportErrorOut(line=row.line, code=err_code, message=err_msg))
            error_records.append({
                "line_no": row.line,
                "error_code": err_code,
                "error_message": err_msg,
                "raw_data": json.dumps(row.model_dump(), ensure_ascii=False),
            })
            continue

        temp_password = generate_temp_password()
        try:
            with db.begin_nested():
                role_ids = [role_map[code] for code in roles]
                _insert_user_record(
                    db=db,
                    email=email,
                    full_name=full_name,
                    phone=phone,
                    password_hash=hash_password(temp_password),
                    role_ids=role_ids,
                    roles=roles,
                    user_code=user_code,
                    department_id=dept,
                    is_active=True,
                    must_change_password=True,
                )
        except HTTPException as exc:
            errors.append(UserImportErrorOut(line=row.line, code="OTHER", message=str(exc.detail)))
            error_records.append({
                "line_no": row.line,
                "error_code": "OTHER",
                "error_message": str(exc.detail),
                "raw_data": json.dumps(row.model_dump(), ensure_ascii=False),
            })
            continue
        except IntegrityError:
            # Một lượt nhập khác (chạy đồng thời) vừa tạo email / mã số này: báo trùng thay vì lỗi 500.
            # (Phát hiện nhờ integration_tests/test_mysql.py)
            msg = f"Email {email} (hoặc mã số) vừa được tạo bởi một lượt nhập khác"
            errors.append(UserImportErrorOut(line=row.line, code="DUPLICATE_EMAIL", message=msg))
            error_records.append({
                "line_no": row.line,
                "error_code": "DUPLICATE_EMAIL",
                "error_message": msg,
                "raw_data": json.dumps(row.model_dump(), ensure_ascii=False),
            })
            continue

        existing_emails.add(email)
        if user_code is not None:
            existing_codes.add(user_code.upper())
        success_count += 1
        created_records.append(
            UserImportCreatedOut(
                line=row.line,
                email=email,
                full_name=full_name,
                user_code=user_code,
                initial_password=temp_password,
            )
        )

    batch_result = db.execute(
        text("""
            INSERT INTO user_import_batches (imported_by, file_name, total_rows, success_rows, error_rows, created_at)
            VALUES (:imported_by, :file_name, :total_rows, :success_rows, :error_rows, :now)
        """),
        {
            "imported_by": current_user["id"],
            "file_name": payload.file_name,
            "total_rows": len(payload.rows),
            "success_rows": success_count,
            "error_rows": len(errors),
            "now": datetime.now(),
        },
    )
    batch_id = int(batch_result.lastrowid)
    for err in error_records:
        db.execute(
            text("""
                INSERT INTO user_import_errors (batch_id, line_no, error_code, error_message, raw_data)
                VALUES (:batch_id, :line_no, :error_code, :error_message, :raw_data)
            """),
            {"batch_id": batch_id, **err},
        )
    db.commit()

    return UsersImportOut(
        total=len(payload.rows),
        success=success_count,
        created=created_records,
        errors=errors,
    )
