# Sequence Diagram — Import người dùng hàng loạt từ Excel/CSV (Sprint 2: US1.2)

Kịch bản mô tả luồng Quản trị viên (`ADMIN`) tải tệp `.xlsx` hoặc `.csv` chứa danh sách sinh viên/giảng viên để khởi tạo tài khoản hàng loạt. Hệ thống kiểm tra hợp lệ từng dòng, dùng điểm lưu cục bộ (`SAVEPOINT`) để bỏ qua dòng lỗi mà không dừng toàn bộ lô nhập và lưu lịch sử batch kèm chi tiết lỗi.

```mermaid
sequenceDiagram
  autonumber
  actor ADM as SystemAdmin
  participant UI as UsersImportPage
  participant UC as UserController
  participant GUARD as RBACGuard
  participant US as UserService
  participant SEC as SecurityHelper
  participant UR as UserRepository
  participant IR as ImportBatchRepository
  participant DB as MySQL

  ADM->>UI: Chọn file .xlsx / .csv và xác nhận nhập
  UI->>UI: parseSpreadsheet(file)
  UI->>UI: submitImport(fileName, rows)
  UI->>UC: importUsers(payload, admin)

  UC->>GUARD: getCurrentUser(token)
  GUARD-->>UC: userDict
  UC->>GUARD: requireRoles(["ADMIN"], userDict)
  alt Không phải vai trò ADMIN
    GUARD-->>UC: 403 Forbidden
    UC-->>UI: 403 Bạn không có quyền thực hiện thao tác này
    UI->>UI: showError(message)
  else Hợp lệ quyền ADMIN
    GUARD-->>UC: adminUser
    UC->>US: importBatch(payload, adminUser.id)
    US->>IR: findRoleMap()
    IR->>DB: SELECT id, code FROM roles
    DB-->>IR: roleMap
    US->>IR: findExistingEmailsAndCodes()
    IR->>DB: SELECT email / student_code / lecturer_code
    DB-->>IR: existingEmails, existingCodes

    loop Với mỗi row trong payload.rows
      US->>US: Kiểm tra email .edu/.edu.vn, trùng email/mã số, vai trò (chặn ADMIN)
      alt Dòng có lỗi hợp lệ hoặc trùng dữ liệu
        US->>US: Thêm lỗi (INVALID_FORMAT / DUPLICATE_EMAIL / DUPLICATE_CODE / OTHER)
      else Dòng hợp lệ
        US->>SEC: generateTempPassword(10)
        SEC-->>US: tempPassword
        US->>SEC: hashPassword(tempPassword)
        SEC-->>US: passwordHash
        US->>UR: insertUserWithProfile(userData)
        UR->>DB: SAVEPOINT + INSERT users, user_roles, student/lecturer_profiles
        alt Lỗi ràng buộc khi ghi dòng
          DB-->>UR: IntegrityError / HTTPException
          UR-->>US: Rollback savepoint và ném lỗi dòng
          US->>US: Ghi nhận lỗi OTHER cho dòng hiện tại
        else Ghi dòng thành công
          DB-->>UR: userId
          UR-->>US: userId
          US->>US: Cập nhật tập existingEmails, existingCodes và tăng successCount
        end
      end
    end

    US->>IR: saveBatch(adminUser.id, fileName, totalRows, successCount, errorCount)
    IR->>DB: INSERT INTO user_import_batches
    DB-->>IR: batchId
    opt Có dòng lỗi (errors không rỗng)
      US->>IR: saveErrors(batchId, errorRecords)
      IR->>DB: INSERT INTO user_import_errors
      DB-->>IR: ok
    end
    US->>DB: COMMIT
    DB-->>US: ok
    US-->>UC: UsersImportOut(total, success, errors)
    UC-->>UI: 200 OK (UsersImportOut)
    UI->>UI: renderImportSummary(result)
  end
```

## Giả định / Câu hỏi mở

1. **Gửi email mật khẩu mặc định:** Theo US1.2, sau khi tạo tài khoản hàng loạt hệ thống cần gửi email thông báo mật khẩu mặc định cho người dùng; hiện backend mới sinh và băm mật khẩu tạm (`generateTempPassword()` + `must_change_password = 1`) mà chưa tích hợp SMTP/Mail Service thực tế. Cần bổ sung bước gửi email bất đồng bộ (hoặc trả file mật khẩu tạm cho Admin) khi triển khai dịch vụ mail.
2. **Phân tích tệp Excel/CSV phía trình duyệt:** `UsersImportPage` đọc và kiểm tra sơ bộ định dạng tệp `.xlsx`/`.csv` trên trình duyệt rồi gửi mảng JSON `rows` lên `POST /api/users/import`, giúp `UserService` xử lý thống nhất một cấu trúc đầu vào.
3. **Không nhập tài khoản `ADMIN` qua file:** Quy tắc an toàn trong `users.py` chặn việc import hàng loạt với vai trò `ADMIN` (ghi nhận mã lỗi `OTHER`).
