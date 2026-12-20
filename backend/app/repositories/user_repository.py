from datetime import datetime

from app.repositories.base import BaseRepository


class UserRepository(BaseRepository):
    """Repository truy xuất người dùng, phân quyền RBAC và hồ sơ SV/GV."""

    def get_auth_user_by_email(self, email: str) -> dict | None:
        return self.fetch_one(
            """
                SELECT id, email, password_hash, full_name, phone, status,
                       failed_login_count, locked_until, must_change_password
                FROM users
                WHERE email = :email
            """,
            {"email": email.lower()},
        )

    def get_by_id(self, user_id: int) -> dict | None:
        return self.fetch_one(
            """
                SELECT id, email, full_name, phone, status, must_change_password
                FROM users
                WHERE id = :id
            """,
            {"id": user_id},
        )

    def get_password_hash(self, user_id: int) -> str | None:
        row = self.fetch_one(
            "SELECT password_hash FROM users WHERE id = :id",
            {"id": user_id},
        )
        return row["password_hash"] if row is not None else None

    def get_role_codes(self, user_id: int) -> list[str]:
        return [
            str(code)
            for code in self.fetch_scalars(
                """
                    SELECT r.code
                    FROM user_roles ur
                    JOIN roles r ON r.id = ur.role_id
                    WHERE ur.user_id = :id
                    ORDER BY r.code
                """,
                {"id": user_id},
            )
        ]

    def get_role_map(self) -> dict[str, int]:
        rows = self.fetch_all("SELECT id, code FROM roles")
        return {row["code"]: int(row["id"]) for row in rows}

    def increment_failed_login(self, user_id: int, lock_until: datetime) -> int:
        """Cộng nguyên tử số lần đăng nhập sai trong câu UPDATE (an toàn khi gửi đồng thời)."""
        self.execute(
            """
                UPDATE users
                SET locked_until = CASE WHEN failed_login_count + 1 >= 3 THEN :lock_until ELSE NULL END,
                    failed_login_count = CASE WHEN failed_login_count >= 255 THEN 255 ELSE failed_login_count + 1 END
                WHERE id = :id
            """,
            {"lock_until": lock_until, "id": user_id},
        )
        failures = self.fetch_scalar("SELECT failed_login_count FROM users WHERE id = :id", {"id": user_id})
        return int(failures or 0)

    def record_successful_login(self, user_id: int, now: datetime) -> None:
        self.execute(
            """
                UPDATE users
                SET failed_login_count = 0, locked_until = NULL, last_login_at = :now
                WHERE id = :id
            """,
            {"now": now, "id": user_id},
        )

    def update_password(self, user_id: int, password_hash: str) -> None:
        self.execute(
            """
                UPDATE users
                SET password_hash = :password_hash, must_change_password = 0
                WHERE id = :id
            """,
            {"password_hash": password_hash, "id": user_id},
        )

    def get_lecturer_department_id(self, user_id: int) -> int | None:
        val = self.fetch_scalar(
            "SELECT department_id FROM lecturer_profiles WHERE user_id = :uid",
            {"uid": user_id},
        )
        return int(val) if val is not None else None

    def has_lecturer_profile(self, user_id: int) -> bool:
        return (
            self.fetch_scalar(
                "SELECT 1 FROM lecturer_profiles WHERE user_id = :uid LIMIT 1",
                {"uid": user_id},
            )
            is not None
        )

    def has_student_profile(self, user_id: int) -> bool:
        return (
            self.fetch_scalar(
                "SELECT 1 FROM student_profiles WHERE user_id = :uid LIMIT 1",
                {"uid": user_id},
            )
            is not None
        )

    def list_users_with_roles(self, user_id: int | None = None) -> list[dict]:
        sql = """
            SELECT u.id, u.email, u.full_name, u.phone, u.status,
                   u.locked_until, u.must_change_password, u.created_at,
                   COALESCE(lp.lecturer_code, sp.student_code, u.staff_code) AS user_code,
                   COALESCE(lp.department_id, sp.department_id) AS department_id,
                   f.id AS faculty_id,
                   r.code AS role_code
            FROM users u
            LEFT JOIN faculties f ON f.head_id = u.id
            LEFT JOIN student_profiles sp ON sp.user_id = u.id
            LEFT JOIN lecturer_profiles lp ON lp.user_id = u.id
            LEFT JOIN user_roles ur ON ur.user_id = u.id
            LEFT JOIN roles r ON r.id = ur.role_id
        """
        params: dict = {}
        if user_id is not None:
            sql += " WHERE u.id = :user_id"
            params["user_id"] = user_id
        sql += " ORDER BY u.id ASC, r.code ASC"

        rows = self.fetch_all(sql, params)
        users_by_id: dict[int, dict] = {}
        for row in rows:
            item = users_by_id.setdefault(
                row["id"],
                {
                    "id": row["id"],
                    "email": row["email"],
                    "full_name": row["full_name"],
                    "user_code": row["user_code"],
                    "department_id": row["department_id"],
                    "faculty_ids": [],
                    "phone": row["phone"],
                    "roles": [],
                    "is_active": row["status"] == "ACTIVE",
                    "locked_until": row["locked_until"],
                    "must_change_password": bool(row["must_change_password"]),
                    "created_at": row["created_at"],
                },
            )
            if row["faculty_id"] is not None and row["faculty_id"] not in item["faculty_ids"]:
                item["faculty_ids"].append(row["faculty_id"])
            if row["role_code"] is not None and row["role_code"] not in item["roles"]:
                item["roles"].append(row["role_code"])
        return list(users_by_id.values())
