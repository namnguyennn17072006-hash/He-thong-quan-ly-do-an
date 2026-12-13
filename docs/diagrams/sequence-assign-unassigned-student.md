# Sequence Diagram — Chủ nhiệm bộ môn phân công sinh viên chưa có đề tài (Sprint 3: PB-09)

Kịch bản mô tả luồng sau khi hết mốc đăng ký đề tài, Chủ nhiệm bộ môn (`HEAD_OF_DEPT`) xem danh sách sinh viên toàn trường chưa có đề tài và phân công sinh viên vào một đề tài đã duyệt, còn chỗ thuộc bộ môn mình (`POST /api/assignments`). Participant là file thật trong mã nguồn (`frontend/js/pages/assign.js`, `backend/app/api/routes/topics.py`, `backend/app/api/dependencies.py`). Quy trình dùng chung hàm `_admit_student()` với luồng giảng viên nhận sinh viên, xử lý tranh chấp đồng thời giữa hai Chủ nhiệm bộ môn và gửi thông báo cho cả sinh viên lẫn giảng viên hướng dẫn.

```mermaid
sequenceDiagram
  autonumber
  actor CNBM as HeadOfDept
  participant UI as assign.js
  participant R as topics.py
  participant DEP as dependencies.py
  participant DB as MySQL

  CNBM->>UI: load() → mở trang Phân công
  UI->>R: GPM.data.assignments.overview() → GET /api/assignments
  R->>DEP: Depends(require_roles("HEAD_OF_DEPT", "ACADEMIC_STAFF"))
  R->>R: _assignment_overview(db, user)
  R->>DB: SELECT SV toàn trường chưa có đề tài + đề tài APPROVED còn chỗ của bộ môn CNBM
  R-->>UI: AssignmentOverviewOut (can_assign, blocked_reason, students[], topics[])
  UI->>UI: renderList()

  CNBM->>UI: openAssign(student) → chọn đề tài, nhập ghi chú
  UI->>R: GPM.data.assignments.assign({student_id, topic_id, note}) → POST /api/assignments
  R->>DEP: Depends(require_roles("HEAD_OF_DEPT"))
  alt Không phải CNBM (vd. Giáo vụ)
    DEP-->>UI: 403 Bạn không có quyền thực hiện thao tác này
  else Là CNBM
    R->>R: _current_period(db)
    alt Chưa hết mốc TOPIC_REGISTRATION
      R-->>UI: 400 blocked_reason (chỉ phân công sau khi hết mốc đăng ký)
    else Đã hết mốc đăng ký
      R->>R: _lecturer_department(db, user.id)
      R->>DB: SELECT SV (student_profiles JOIN users)
      alt Không có SV hoặc SV không ACTIVE
        R-->>UI: 404 Không tìm thấy sinh viên
      else Có SV
        R->>DB: SELECT ... FROM topics WHERE id = ? FOR UPDATE
        alt Đề tài không có / khác đợt hiện tại
          R-->>UI: 404 Không tìm thấy đề tài trong đợt hiện tại
        else Đề tài không thuộc bộ môn của CNBM
          R-->>UI: 403 Chỉ phân công vào đề tài của bộ môn bạn phụ trách
        else Đề tài chưa APPROVED
          R-->>UI: 400 Chỉ phân công vào đề tài đã được duyệt
        else Đề tài đã đủ người
          R-->>UI: 409 Đề tài đã đủ số lượng sinh viên
        else SV đã có đề tài (_already_assigned_message)
          R-->>UI: 409 Sinh viên đã được nhận / phân công vào đề tài ... bởi ... lúc ...
        else Hợp lệ
          R->>DB: INSERT INTO topic_registrations (APPROVED, ghi chú "Chủ nhiệm bộ môn phân công")
          R->>R: _admit_student(...) (dùng chung với decide_registration)
          R->>DB: SELECT / INSERT thesis_projects + INSERT thesis_project_members
          R->>DB: UPDATE NV PENDING khác của SV → CANCELLED, đề tài đủ thì NV còn chờ → REJECTED
          R->>R: _notify(SV, "TOPIC_ASSIGNED") + _notify(GV hướng dẫn, "TOPIC_ASSIGNED")
          R->>DB: INSERT INTO notifications
          alt Hai CNBM phân công cùng SV cùng lúc (vi phạm uq_member_one_project_per_period)
            DB-->>R: lỗi khoá duy nhất → 409
            R->>R: _already_assigned_message(...)
            R-->>UI: 409 Sinh viên đã được phân công vào đề tài ... bởi ... lúc ...
          else Ghi thành công
            R->>DB: COMMIT
            R->>R: _assignment_overview(db, user)
            R-->>UI: 200 OK AssignmentOverviewOut
            UI->>UI: GPM.toast("Đã phân công ...") + renderList()
          end
        end
      end
    end
  end
```

## Giả định / Câu hỏi mở

1. **Quyền xem của Giáo vụ Khoa (`ACADEMIC_STAFF`):** Giáo vụ được gọi `GET /api/assignments` để theo dõi danh sách sinh viên chưa có đề tài toàn trường và đôn đốc các khoa, nhưng không có quyền gọi `POST /api/assignments` (khóa bằng `require_roles("HEAD_OF_DEPT")` trong `dependencies.py`).
2. **Ghi nhận bản ghi `topic_registrations` khi phân công:** Để số chỗ đã nhận (`approved_count`) và lịch sử nguyện vọng của sinh viên đồng nhất với luồng đăng ký thông thường, thao tác phân công chèn thêm một dòng `topic_registrations` có `status = 'APPROVED'` và ghi chú `"Chủ nhiệm bộ môn phân công"`.
3. **Không cần giảng viên xác nhận lại:** Sau khi hết mốc đăng ký, Chủ nhiệm bộ môn phân công trực tiếp sinh viên vào đề tài còn chỗ của bộ môn mình và hệ thống tự động thông báo (`TOPIC_ASSIGNED`) cho giảng viên hướng dẫn.
