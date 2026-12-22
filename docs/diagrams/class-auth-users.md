# Class Diagram — Module Tài khoản, Xác thực và Phân quyền (Sprint 2: EP1)

Tài liệu mô tả mô hình lớp thực thể (khớp bảng `users`, `roles`, `resources`, `role_permissions`, `student_profiles`, `lecturer_profiles`, `departments`, `faculties`, `user_import_batches`, `user_import_errors` trong CSDL) và các lớp xử lý nghiệp vụ phục vụ US1.1 (đăng nhập, đổi mật khẩu, phân quyền JWT/RBAC) và US1.2 (quản lý tài khoản và import hàng loạt từ Excel/CSV). Tầng thực thể và tầng xử lý được tách riêng thành hai sơ đồ để đảm bảo ranh giới trách nhiệm rõ ràng.

## 1. Sơ đồ lớp Thực thể (Entity / Domain Model)

```mermaid
classDiagram
  class User {
    +id: bigint
    +email: string
    +staff_code: string?
    +password_hash: string
    +full_name: string
    +phone: string?
    +status: UserStatus
    +failed_login_count: int
    +locked_until: datetime?
    +must_change_password: bool
    +last_login_at: datetime?
    +created_at: datetime
    +updated_at: datetime
    +isActive() bool
    +isLocked(now: datetime) bool
    +recordFailedLogin(now: datetime) bool
    +resetLockout(now: datetime) void
    +hasRole(roleCode: string) bool
  }

  class StudentProfile {
    +student_code: string
    +class_name: string?
    +cohort: string?
    +department_id: bigint
  }

  class LecturerProfile {
    +lecturer_code: string
    +academic_title: string?
    +expertise: string?
    +department_id: bigint
    +belongsToDepartment(deptId: bigint) bool
  }

  class Department {
    +id: bigint
    +code: string
    +name: string
  }

  class Role {
    +id: int
    +code: string
    +name: string
    +description: string?
  }

  class Resource {
    +id: int
    +code: string
    +group_name: string
    +name: string
  }

  class RolePermission {
    +role_id: int
    +resource_id: int
    +can_create: bool
    +can_read: bool
    +can_update: bool
    +can_delete: bool
    +can_approve: bool
    +note: string?
  }

  class UserImportBatch {
    +id: bigint
    +imported_by: bigint
    +file_name: string
    +total_rows: int
    +success_rows: int
    +error_rows: int
    +created_at: datetime
  }

  class UserImportError {
    +id: bigint
    +batch_id: bigint
    +line_no: int
    +error_code: ImportErrorCode
    +error_message: string
    +raw_data: json?
  }

  User <|-- StudentProfile : hồ sơ mở rộng (0..1)
  User <|-- LecturerProfile : hồ sơ mở rộng (0..1)
  Department "1" <-- "0..*" StudentProfile : thuộc khoa
  Department "1" <-- "0..*" LecturerProfile : công tác tại
  User "0..*" -- "1..*" Role : user_roles
  Role "1" -- "0..*" RolePermission : gán quyền
  Resource "1" -- "0..*" RolePermission : tài nguyên
  User "1" --> "0..*" UserImportBatch : thực hiện import
  UserImportBatch "1" *-- "0..*" UserImportError : ghi nhận dòng lỗi
```

**Phương thức trong sơ đồ ↔ vị trí trong code.** Backend không có lớp thực thể (dùng SQL trực tiếp, không dùng ORM); các phương thức dưới đây là quy tắc nghiệp vụ có thật, được cài bằng điều kiện / câu SQL ở vị trí ghi bên phải.

| Phương thức | Vị trí trong code |
|---|---|
| `User.isActive()` | `status == "ACTIVE"` trong `login()` (`routes/auth.py`) và `get_authenticated_user()` (`dependencies.py`) |
| `User.isLocked(now)` | `locked_until > now` → 423 trong `login()` |
| `User.recordFailedLogin(now)` | `failures = failed_login_count + 1`, khoá 15 phút khi `failures >= 3` (`UPDATE users ...`) trong `login()` |
| `User.resetLockout(now)` | `UPDATE users SET failed_login_count = 0, locked_until = NULL` trong `login()` (đăng nhập đúng) và `unlock_user()` (`routes/users.py`) |
| `User.hasRole(roleCode)` | `require_roles(*allowed_roles)` trong `dependencies.py` |
| `LecturerProfile.belongsToDepartment(deptId)` | `_lecturer_department()` so với `topics.department_id` trong `review_topic()`, `assign_student()` (`routes/topics.py`) |

Đã bỏ khỏi sơ đồ vì code không có: `StudentProfile.belongsToDepartment()` (SV chọn đề tài mọi khoa), `RolePermission.allows()` (chưa kiểm tra quyền theo bảng `role_permissions`), `UserImportBatch.summarize()` (số dòng được đếm ngay trong `import_users()`).

## 2. Sơ đồ module xử lý (khớp mã nguồn)

Mỗi khối là **một file thật** trong mã nguồn (`<<module>>`), liệt kê các hàm chính đúng tên trong code. Backend không tách tầng Service/Repository: mỗi hàm endpoint trong `routes/*.py` tự kiểm tra nghiệp vụ và chạy SQL trực tiếp qua `db.execute(text(...))`.

```mermaid
classDiagram
  class login_js["frontend/js/login.js"] {
    <<module>>
    validate() bool
    submit → GPM.api("/api/auth/login")
    showAlert(type, iconName, html)
  }

  class users_import_js["frontend/js/pages/users-import.js"] {
    <<module>>
    handleFile(file)
    readTable(file)
    validate(table, existing)
    runImport()
    renderResult(res, skipped)
    downloadCsv(filename, data)
  }

  class auth_py["backend/app/api/routes/auth.py"] {
    <<module>>
    POST /api/auth/login → login(payload)
    GET /api/auth/me → get_me(user)
    POST /api/auth/change-password → change_password(payload, user)
    GET /api/auth/admin-check → admin_access_check(user)
  }

  class users_py["backend/app/api/routes/users.py"] {
    <<module>>
    GET /api/users → list_users(role, q)
    GET /api/users/units → list_units()
    _prepare_assignment(...)
    _apply_assignment(...)
    POST /api/users → create_user(payload)
    PUT /api/users/id → update_user(user_id, payload)
    POST /api/users/id/unlock → unlock_user(user_id)
    POST /api/users/import → import_users(payload)
    _fetch_role_map(db)
    _ensure_unique_email_and_code(...)
    _insert_user_record(...)
    _sync_user_profile(...)
  }

  class dependencies_py["backend/app/api/dependencies.py"] {
    <<module>>
    get_authenticated_user(token, db) dict
    get_current_user(user) dict
    require_roles(*allowed_roles) Callable
  }

  class security_py["backend/app/core/security.py"] {
    <<module>>
    hash_password(plain) str
    verify_password(plain, password_hash) bool
    generate_temp_password(length) str
    create_access_token(user_id) str
    decode_access_token(token) int
  }

  class MySQL {
    <<database>>
    users, user_roles, roles
    student_profiles, lecturer_profiles
    user_import_batches, user_import_errors
  }

  login_js ..> auth_py : HTTP JSON
  users_import_js ..> users_py : HTTP JSON
  auth_py ..> dependencies_py : Depends(get_authenticated_user / require_roles)
  users_py ..> dependencies_py : Depends(require_roles("ADMIN"))
  auth_py --> security_py
  users_py --> security_py
  dependencies_py --> security_py
  auth_py --> UserRepository
  users_py --> UserRepository
  dependencies_py --> UserRepository
  UserRepository --> MySQL
  users_py --> MySQL : SQL trực tiếp
```

## Phạm vi quản lý tài khoản

`GET /api/users/units` trả về bộ môn, khoa và người phụ trách. CNBM thuộc bộ môn trong hồ sơ GV. Chủ nhiệm khoa phụ trách các khoa có `faculties.head_id` trỏ đến tài khoản của mình. Khi bổ nhiệm, backend kiểm tra người cũ với `confirmed_heads` rồi cập nhật hồ sơ, vai trò và đơn vị trong cùng giao dịch.

## Giả định / Câu hỏi mở

1. **Kế thừa vs. mở rộng bảng hồ sơ:** Về mặt hướng đối tượng, `StudentProfile` và `LecturerProfile` kế thừa `User`; trong CSDL vật lý (`01-schema.sql`), chúng được ánh xạ theo quan hệ 1–0..1 chia sẻ khóa chính `user_id` để một tài khoản vẫn có thể gắn nhiều vai trò trong `user_roles` (ví dụ giảng viên kiêm Chủ nhiệm bộ môn).
2. **Bàn giao mật khẩu ban đầu khi import (US1.2):** `users.py` sinh mật khẩu tạm (`generate_temp_password()`), lưu bản băm `bcrypt`, đặt `must_change_password = 1` và trả mật khẩu gốc **một lần** trong `UsersImportOut.created[]` (`UserImportCreatedOut.initial_password`); `users-import.js` hiện bảng mật khẩu và cho tải `tai_khoan_da_tao.csv` (sửa theo BUG-S2-01, commit `4140ba6`). Gửi email tự động theo đặc tả chưa làm vì chưa tích hợp SMTP/Mail Gateway.
3. **Mức kiểm tra quyền RBAC:** `dependencies.py` hiện kiểm tra ở mức mã vai trò (`require_roles(...)`), chưa truy vấn động bảng `role_permissions` + `resources` theo từng thao tác C/R/U/D/A tại runtime. Cần thống nhất có áp dụng kiểm tra chi tiết theo `RolePermission` ở các sprint sau hay giữ kiểm tra theo vai trò ở mức endpoint.
4. **Đổi mật khẩu bắt buộc.** `get_authenticated_user()` đọc tài khoản và vai trò qua `UserRepository`. Hồ sơ và đổi mật khẩu dùng trực tiếp hàm này. Các API nghiệp vụ đi qua `get_current_user()` để kiểm tra `must_change_password` trước khi xét quyền theo vai trò.
