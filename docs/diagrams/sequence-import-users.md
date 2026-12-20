# Sequence Diagram — Import người dùng hàng loạt từ Excel/CSV (Sprint 2: US1.2)

Kịch bản mô tả luồng Quản trị viên (`ADMIN`) tải tệp `.xlsx` hoặc `.csv` chứa danh sách sinh viên/giảng viên để khởi tạo tài khoản hàng loạt. Participant là file thật trong mã nguồn (`frontend/js/pages/users-import.js`, `backend/app/api/routes/users.py`, `dependencies.py`, `core/security.py`). Hệ thống kiểm tra hợp lệ từng dòng, dùng điểm lưu cục bộ (`SAVEPOINT`) để bỏ qua dòng lỗi mà không dừng toàn bộ lô nhập và lưu lịch sử batch kèm chi tiết lỗi.

```mermaid
sequenceDiagram
  autonumber
  actor ADM as SystemAdmin
  participant UI as users-import.js
  participant R as users.py
  participant DEP as dependencies.py
  participant SEC as security.py
  participant DB as MySQL

  ADM->>UI: Chọn file .xlsx / .csv
  UI->>R: GET /api/users và GET /api/users/units
  UI->>UI: readTable(file), validate(table, existing, units)
  ADM->>UI: Bấm Nhập
  UI->>UI: runImport() (chỉ gửi các dòng hợp lệ phía trình duyệt)
  UI->>R: POST /api/users/import {file_name, rows}
  R->>DEP: Depends(require_roles("ADMIN"))
  alt Không phải ADMIN
    DEP-->>UI: 403 Bạn không có quyền thực hiện thao tác này
    UI->>UI: GPM.toast(message)
  else Là ADMIN
    DEP-->>R: current_user
    R->>DB: SELECT id, code FROM roles (_fetch_role_map)
    R->>DB: SELECT email FROM users
    R->>DB: SELECT student_code / lecturer_code
    DB-->>R: role_map, existing_emails, existing_codes

    loop Với mỗi row trong payload.rows
      R->>R: Kiểm tra email .edu/.edu.vn, trùng email/mã số, họ tên, mã bộ môn tồn tại, đúng một vai trò SV hoặc GV
      alt Dòng lỗi
        R->>R: errors.append(INVALID_FORMAT / DUPLICATE_EMAIL / DUPLICATE_CODE / OTHER)
      else Dòng hợp lệ
        R->>SEC: generate_temp_password()
        SEC-->>R: temp_password
        R->>SEC: hash_password(temp_password)
        SEC-->>R: password_hash
        R->>DB: SAVEPOINT (db.begin_nested) + _insert_user_record: INSERT users, user_roles, student/lecturer_profiles
        alt Lỗi khi ghi dòng (HTTPException)
          DB-->>R: rollback savepoint
          R->>R: errors.append(OTHER)
        else Ghi thành công
          R->>R: success_count += 1, created.append(dòng, email, họ tên, mã số, temp_password)
        end
      end
    end

    R->>DB: INSERT INTO user_import_batches
    DB-->>R: batch_id
    opt Có dòng lỗi
      R->>DB: INSERT INTO user_import_errors
    end
    R->>DB: COMMIT
    R-->>UI: 200 OK UsersImportOut(total, success, created, errors)
    UI->>UI: renderResult(res, skipped)
    Note over UI: Hiện bảng mật khẩu ban đầu và nút "Tải danh sách mật khẩu"
    opt Admin bấm Tải danh sách mật khẩu
      UI->>UI: downloadCsv("tai_khoan_da_tao.csv", created)
    end
  end
```

## Giả định / Câu hỏi mở

1. **Bàn giao mật khẩu ban đầu:** Mật khẩu tạm chỉ được trả về **một lần** trong phản hồi import (`created[].initial_password`, lớp `UserImportCreatedOut`); DB chỉ lưu bản băm `bcrypt` và đặt `must_change_password = 1`. Admin xem bảng mật khẩu trên màn hình hoặc tải `tai_khoan_da_tao.csv` để gửi cho người dùng (sửa theo BUG-S2-01, commit `4140ba6`). Gửi email tự động theo US1.2 chưa làm vì chưa tích hợp SMTP/Mail Service.
2. **Phân tích tệp Excel/CSV phía trình duyệt:** `users-import.js` đọc và kiểm tra sơ bộ định dạng tệp `.xlsx`/`.csv` trên trình duyệt rồi gửi mảng JSON `rows` lên `POST /api/users/import`, giúp `import_users()` xử lý thống nhất một cấu trúc đầu vào.
3. **Chỉ nhập SV và GV.** Mỗi dòng cần mã số và mã bộ môn. Giao diện ánh xạ `ma_bo_mon` sang `department_code`. Backend xác minh lại dữ liệu trước khi ghi.
