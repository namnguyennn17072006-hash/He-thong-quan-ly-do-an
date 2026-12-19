# Sequence Diagram — Đăng nhập và Phân quyền (Sprint 2: US1.1)

Kịch bản mô tả quy trình người dùng đăng nhập bằng email trường cấp, xử lý cơ chế khóa tạm thời 15 phút khi nhập sai mật khẩu 3 lần liên tiếp và cấp phát JWT Access Token. Phần sau minh họa cách `dependencies.py` (`get_current_user`, `require_roles`) xác thực token và kiểm tra vai trò khi gọi endpoint được bảo vệ. Các participant là file thật trong mã nguồn: `frontend/js/login.js`, `backend/app/api/routes/auth.py`, `backend/app/api/dependencies.py`, `backend/app/core/security.py`.

```mermaid
sequenceDiagram
  autonumber
  actor U as NguoiDung
  participant UI as login.js
  participant R as auth.py
  participant DEP as dependencies.py
  participant SEC as security.py
  participant DB as MySQL

  Note over U,DB: Pha 1 - Đăng nhập (POST /api/auth/login)
  U->>UI: Nhập email, mật khẩu và bấm Đăng nhập
  UI->>UI: validate()
  UI->>R: GPM.api("/api/auth/login", POST {email, password})
  R->>DB: SELECT id, email, password_hash, status, failed_login_count, locked_until, must_change_password FROM users WHERE email = ?
  DB-->>R: user / null

  alt Tài khoản không tồn tại
    R-->>UI: 401 Email hoặc mật khẩu không đúng
    UI->>UI: showAlert("danger", ...)
  else Đang bị khóa tạm thời (locked_until > now)
    R-->>UI: 423 Tài khoản tạm khóa do đăng nhập sai nhiều lần
    UI->>UI: showAlert("warning", ...)
  else Có tài khoản và không bị khóa
    R->>SEC: verify_password(password, password_hash)
    SEC-->>R: True / False

    alt Sai mật khẩu và status != ACTIVE
      R-->>UI: 401 Email hoặc mật khẩu không đúng (không tăng bộ đếm)
    else Sai mật khẩu và ACTIVE
      R->>R: failures = failed_login_count + 1
      R->>DB: UPDATE users SET failed_login_count = failures, locked_until = (now + 15 phút nếu failures ≥ 3)
      R->>DB: COMMIT
      alt failures >= 3
        R-->>UI: 423 Tài khoản tạm khóa 15 phút
        UI->>UI: showAlert("warning", ...)
      else failures < 3
        R-->>UI: 401 Email hoặc mật khẩu không đúng
        UI->>UI: showAlert("danger", ...)
      end
    else Đúng mật khẩu nhưng status != ACTIVE
      R-->>UI: 403 Tài khoản đã bị vô hiệu hoá
      UI->>UI: showAlert("danger", ...)
    else Đúng mật khẩu và ACTIVE
      R->>DB: SELECT r.code FROM user_roles JOIN roles WHERE user_id = ?
      DB-->>R: roles[]
      alt roles rỗng
        R-->>UI: 403 Tài khoản chưa được gán vai trò
        UI->>UI: showAlert("danger", ...)
      else Có vai trò
        R->>DB: UPDATE users SET failed_login_count = 0, locked_until = NULL, last_login_at = now
        R->>DB: COMMIT
        R->>SEC: create_access_token(user.id)
        SEC-->>R: access_token
        R-->>UI: 200 OK TokenOut(access_token, user)
        UI->>UI: GPM.saveSession(access_token, user)
        UI->>UI: chuyển trang: profile.html#password nếu must_change_password, ngược lại dashboard.html
      end
    end
  end

  Note over U,DB: Pha 2 - Gọi API có bảo vệ (ví dụ GET /api/auth/admin-check)
  U->>R: Request kèm header Authorization: Bearer token
  R->>DEP: require_roles("ADMIN") → get_current_user → get_authenticated_user
  DEP->>SEC: decode_access_token(token)
  SEC-->>DEP: user_id / lỗi
  alt Token sai hoặc hết hạn
    DEP-->>U: 401 Thông tin xác thực không hợp lệ hoặc đã hết hạn
  else Token hợp lệ
    DEP->>DB: SELECT ... FROM users WHERE id = ?
    DB-->>DEP: user / null
    alt Không có user hoặc status != ACTIVE
      DEP-->>U: 401 Thông tin xác thực không hợp lệ hoặc đã hết hạn
    else User hợp lệ
      DEP->>DB: SELECT r.code FROM user_roles JOIN roles WHERE user_id = ?
      DB-->>DEP: roles[]
      alt must_change_password
        DEP-->>U: 403 Bạn cần đổi mật khẩu trước khi tiếp tục
      else Không có vai trò ADMIN
        DEP-->>U: 403 Bạn không có quyền thực hiện thao tác này
      else Đủ quyền
        DEP-->>R: user (kèm roles)
        R-->>U: 200 OK admin_access_check(user)
      end
    end
  end
```

## Giả định / Câu hỏi mở

1. Hàm `login()` và `get_authenticated_user()` dùng `UserRepository` để đọc tài khoản và vai trò.
2. Khi `must_change_password = true`, giao diện chỉ cho xem hồ sơ, đổi mật khẩu và đăng xuất. Hai API hồ sơ và đổi mật khẩu dùng `get_authenticated_user`. Các API nghiệp vụ dùng `get_current_user` trực tiếp hoặc qua `require_roles` và trả `403` kèm `X-Password-Change-Required: true` cho tới khi người dùng đổi mật khẩu thành công.
3. JWT xác định tài khoản qua `sub = user_id`. Mỗi yêu cầu đều đọc lại trạng thái, cờ đổi mật khẩu và vai trò từ cơ sở dữ liệu.
