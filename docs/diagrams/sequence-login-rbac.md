# Sequence Diagram — Đăng nhập và Phân quyền (Sprint 2: US1.1)

Kịch bản mô tả quy trình người dùng đăng nhập bằng email trường cấp, xử lý cơ chế khóa tạm thời 15 phút khi nhập sai mật khẩu 3 lần liên tiếp và cấp phát JWT Access Token. Phần sau của kịch bản minh họa cách `RBACGuard` xác thực token và kiểm tra vai trò khi người dùng truy cập vào endpoint được bảo vệ.

```mermaid
sequenceDiagram
  autonumber
  actor U as NguoiDung
  participant UI as LoginPage
  participant AC as AuthController
  participant GUARD as RBACGuard
  participant AS as AuthService
  participant SEC as SecurityHelper
  participant UR as UserRepository
  participant DB as MySQL

  Note over U,DB: Pha 1 - Đăng nhập (POST /api/auth/login)
  U->>UI: submitCredentials(email, password)
  UI->>AC: login(payload)
  AC->>AS: authenticate(email, password)
  AS->>UR: findByEmail(email)
  UR->>DB: SELECT users WHERE email = ?
  DB-->>UR: userRow / null
  UR-->>AS: user

  alt Tài khoản không tồn tại
    AS-->>AC: 401 Email hoặc mật khẩu không đúng
    AC-->>UI: 401 Unauthorized
    UI->>UI: showError(message)
  else Đang bị khóa tạm thời (locked_until > now)
    AS-->>AC: 423 Tài khoản tạm khóa
    AC-->>UI: 423 Locked
    UI->>UI: showError(message)
  else Có tài khoản và không bị khóa
    AS->>SEC: verifyPassword(password, user.password_hash)
    SEC-->>AS: isValid

    alt Sai mật khẩu
      AS->>AS: failures = user.failed_login_count + 1
      alt failures >= 3
        AS->>UR: saveLoginFailure(user.id, failures, now + 15m)
        UR->>DB: UPDATE users SET failed_login_count, locked_until
        DB-->>UR: ok
        AS-->>AC: 423 Tài khoản tạm khóa 15 phút
        AC-->>UI: 423 Locked
      else failures < 3
        AS->>UR: saveLoginFailure(user.id, failures, null)
        UR->>DB: UPDATE users SET failed_login_count
        DB-->>UR: ok
        AS-->>AC: 401 Email hoặc mật khẩu không đúng
        AC-->>UI: 401 Unauthorized
      end
      UI->>UI: showError(message)
    else Đúng mật khẩu nhưng status != ACTIVE
      AS-->>AC: 403 Tài khoản bị vô hiệu hóa — liên hệ Giáo vụ hoặc Admin
      AC-->>UI: 403 Forbidden
      UI->>UI: showError(message)
    else Đúng mật khẩu và ACTIVE
      AS->>UR: findRolesByUserId(user.id)
      UR->>DB: SELECT r.code FROM user_roles JOIN roles
      DB-->>UR: roles[]
      UR-->>AS: roles[]

      alt roles rỗng
        AS-->>AC: 403 Tài khoản chưa được gán vai trò
        AC-->>UI: 403 Forbidden
        UI->>UI: showError(message)
      else Hợp lệ
        AS->>UR: resetLoginSuccess(user.id, now)
        UR->>DB: UPDATE users SET failed_login_count=0, locked_until=NULL, last_login_at
        DB-->>UR: ok
        AS->>SEC: createAccessToken(user.id)
        SEC-->>AS: accessToken
        AS-->>AC: TokenOut(accessToken, userOut)
        AC-->>UI: 200 OK (TokenOut)
        UI->>UI: saveSession(accessToken, userOut)
        UI->>UI: redirectByState(userOut.must_change_password)
      end
    end
  end

  Note over U,GUARD: Pha 2 - Kiểm tra JWT và RBAC khi gọi API bảo vệ
  U->>AC: Request kèm Bearer token (vd adminAccessCheck)
  AC->>GUARD: getCurrentUser(token)
  GUARD->>SEC: decodeAccessToken(token)
  SEC-->>GUARD: userId / InvalidTokenError
  alt Token không hợp lệ hoặc hết hạn
    GUARD-->>AC: 401 Thông tin xác thực không hợp lệ
  else Token hợp lệ
    GUARD->>UR: findActiveById(userId)
    UR->>DB: SELECT users WHERE id = ? AND status = 'ACTIVE'
    DB-->>UR: user / null
    GUARD->>UR: findRolesByUserId(userId)
    UR->>DB: SELECT roles WHERE user_id = ?
    DB-->>UR: roles[]
    GUARD-->>AC: userDict(roles)
    AC->>GUARD: requireRoles(["ADMIN"], userDict)
    alt Không có vai trò yêu cầu
      GUARD-->>AC: 403 Bạn không có quyền thực hiện thao tác này
    else Đủ quyền
      GUARD-->>AC: userDict
      AC-->>U: 200 OK
    end
  end
```

## Giả định / Câu hỏi mở

1. **Tách lớp `AuthService` và `UserRepository`:** Trong mã nguồn hiện tại (`backend/app/api/routes/auth.py`), endpoint `login` truy vấn trực tiếp bảng `users` và `user_roles`; sơ đồ sequence chuẩn hóa tách qua `AuthService` và `UserRepository` theo phân tầng kiến trúc.
2. **Đổi mật khẩu lần đầu:** Nếu `must_change_password = true`, `LoginPage` điều hướng thẳng người dùng sang màn hình `profile.html#password` để gọi `POST /api/auth/change-password`; tuy nhiên backend hiện chưa chặn cứng các API khác trước khi người dùng hoàn tất đổi mật khẩu.
3. **Định nghĩa vai trò trên JWT:** Token chỉ mang `sub = user_id` (`SecurityHelper.createAccessToken`); danh sách vai trò hiện hành được `RBACGuard` truy vấn trực tiếp từ DB ở mỗi request để đảm bảo thu hồi quyền ngay lập tức nếu Admin khóa hoặc đổi vai trò tài khoản.
