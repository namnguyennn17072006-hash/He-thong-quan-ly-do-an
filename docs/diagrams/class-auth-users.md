# Class Diagram — Module Tài khoản, Xác thực và Phân quyền (Sprint 2: EP1)

Tài liệu mô tả mô hình lớp thực thể (khớp bảng `users`, `roles`, `resources`, `role_permissions`, `student_profiles`, `lecturer_profiles`, `departments`, `user_import_batches`, `user_import_errors` trong CSDL) và các lớp xử lý nghiệp vụ phục vụ US1.1 (đăng nhập, đổi mật khẩu, phân quyền JWT/RBAC) và US1.2 (quản lý tài khoản và import hàng loạt từ Excel/CSV). Tầng thực thể và tầng xử lý được tách riêng thành hai sơ đồ để đảm bảo ranh giới trách nhiệm rõ ràng.

## 1. Sơ đồ lớp Thực thể (Entity / Domain Model)

```mermaid
classDiagram
  class User {
    +id: bigint
    +email: string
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
    +belongsToDepartment(deptId: bigint) bool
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
    +allows(action: string) bool
  }

  class UserImportBatch {
    +id: bigint
    +imported_by: bigint
    +file_name: string
    +total_rows: int
    +success_rows: int
    +error_rows: int
    +created_at: datetime
    +summarize() void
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

## 2. Sơ đồ lớp Xử lý và Biên giao diện (UI / Controller / Service / Repository)

```mermaid
classDiagram
  class LoginPage {
    <<UI>>
    +submitCredentials(email: string, password: string) void
    +saveSession(token: string, user: UserOut) void
    +redirectByState(mustChangePassword: bool) void
    +showError(message: string) void
  }

  class UsersImportPage {
    <<UI>>
    +parseSpreadsheet(file: File) list~UserImportRowIn~
    +submitImport(fileName: string, rows: list~UserImportRowIn~) void
    +renderImportSummary(result: UsersImportOut) void
    +showError(message: string) void
  }

  class AuthController {
    <<controller>>
    +login(payload: LoginRequest) TokenOut
    +getMe(user: dict) UserOut
    +changePassword(payload: ChangePasswordRequest, user: dict) dict
    +adminAccessCheck(user: dict) dict
  }

  class UserController {
    <<controller>>
    +listUsers(role: string?, q: string?) list~UserAdminOut~
    +createUser(payload: UserCreateRequest) UserAdminOut
    +updateUser(userId: bigint, payload: UserUpdateRequest) UserAdminOut
    +unlockUser(userId: bigint) UserAdminOut
    +importUsers(payload: UsersImportRequest, admin: dict) UsersImportOut
  }

  class RBACGuard {
    <<guard>>
    +getCurrentUser(token: string) dict
    +requireRoles(allowedRoles: list~string~, user: dict) dict
  }

  class AuthService {
    <<service>>
    +authenticate(email: string, password: string) TokenOut
    +changePassword(userId: bigint, currentPwd: string, newPwd: string) void
  }

  class UserService {
    <<service>>
    +listUsers(role: string?, query: string?) list~UserAdminOut~
    +createUser(payload: UserCreateRequest) UserAdminOut
    +updateUser(userId: bigint, payload: UserUpdateRequest, actorId: bigint) UserAdminOut
    +unlockUser(userId: bigint) UserAdminOut
    +importBatch(payload: UsersImportRequest, adminId: bigint) UsersImportOut
  }

  class SecurityHelper {
    <<utility>>
    +verifyPassword(plain: string, hashed: string) bool
    +hashPassword(plain: string) string
    +generateTempPassword(length: int) string
    +createAccessToken(userId: bigint) string
    +decodeAccessToken(token: string) bigint
  }

  class UserRepository {
    <<repository>>
    +findByEmail(email: string) User?
    +findActiveById(userId: bigint) User?
    +findRolesByUserId(userId: bigint) list~string~
    +saveLoginFailure(userId: bigint, failures: int, lockUntil: datetime?) void
    +resetLoginSuccess(userId: bigint, now: datetime) void
    +updatePassword(userId: bigint, passwordHash: string) void
    +findAllWithProfiles() list~UserAdminOut~
    +existsEmailOrCode(email: string?, code: string?, excludeId: bigint?) bool
    +insertUserWithProfile(data: dict) bigint
    +updateUserAndProfile(userId: bigint, data: dict) void
  }

  class ImportBatchRepository {
    <<repository>>
    +findExistingEmailsAndCodes() tuple
    +findRoleMap() dict
    +saveBatch(importedBy: bigint, fileName: string, total: int, success: int, errors: int) bigint
    +saveErrors(batchId: bigint, errors: list~UserImportError~) void
  }

  LoginPage ..> AuthController : POST /api/auth/login
  UsersImportPage ..> UserController : POST /api/users/import
  AuthController --> AuthService
  AuthController ..> RBACGuard : kiểm tra JWT / vai trò
  UserController --> UserService
  UserController ..> RBACGuard : requireRoles ADMIN
  AuthService --> SecurityHelper
  AuthService --> UserRepository
  UserService --> SecurityHelper
  UserService --> UserRepository
  UserService --> ImportBatchRepository
  RBACGuard --> SecurityHelper
  RBACGuard --> UserRepository
```

## Giả định / Câu hỏi mở

1. **Kế thừa vs. mở rộng bảng hồ sơ:** Về mặt hướng đối tượng, `StudentProfile` và `LecturerProfile` kế thừa `User`; trong CSDL vật lý (`01-schema.sql`), chúng được ánh xạ theo quan hệ 1–0..1 chia sẻ khóa chính `user_id` để một tài khoản vẫn có thể gắn nhiều vai trò trong `user_roles` (ví dụ giảng viên kiêm Chủ nhiệm bộ môn).
2. **Gửi email mật khẩu mặc định (US1.2):** Đặc tả yêu cầu gửi email mật khẩu mặc định sau khi import hàng loạt, nhưng mã nguồn hiện tại (`backend/app/api/routes/users.py`) mới dừng ở bước sinh mật khẩu tạm ngẫu nhiên (`generate_temp_password()`), băm `bcrypt` và đặt `must_change_password = 1`, chưa tích hợp SMTP/Mail Gateway thực tế. Cần chốt dịch vụ gửi mail và cơ chế truyền mật khẩu tạm nếu giữ quy trình gửi email tự động.
3. **Mức kiểm tra quyền RBAC:** `RBACGuard` hiện kiểm tra ở mức mã vai trò (`require_roles(...)`), chưa truy vấn động bảng `role_permissions` + `resources` theo từng thao tác C/R/U/D/A tại runtime. Cần thống nhất có áp dụng kiểm tra chi tiết theo `RolePermission` ở các sprint sau hay giữ kiểm tra theo vai trò ở mức endpoint.
4. **Phân tách tầng Service/Repository trong code hiện tại:** Logic xử lý và câu lệnh SQL hiện đang đặt trực tiếp trong router (`auth.py`, `users.py`); sơ đồ tách rõ `Service` và `Repository` để chuẩn hóa trách nhiệm khi mở rộng bảo trì.
