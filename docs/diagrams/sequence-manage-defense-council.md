# Sequence Diagram — Lập, gợi ý, chốt lịch và mở lại Hội đồng bảo vệ (Sprint 5: S5.1, S5.2)

Kịch bản mô tả toàn bộ vòng đời lập và điều phối hội đồng bảo vệ trên trang **Hội đồng bảo vệ**: (1) Giáo vụ tải dữ liệu biểu mẫu (`GET /api/councils/options`) và gọi gợi ý thành viên hội đồng & GV phản biện (`POST /api/councils/suggest`), (2) Giáo vụ lưu hội đồng ở trạng thái `DRAFT` (`POST /api/councils` hoặc `PUT /api/councils/{id}`) kèm khóa tài nguyên chống ghi đè đồng thời (`_lock_resources()`) và kiểm tra quy tắc R2–R8 (`_validate()`), (3) Chủ nhiệm khoa của khoa phụ trách chốt lịch hội đồng (`POST /api/councils/{id}/approve`), và (4) Chủ nhiệm khoa mở lại hội đồng về `DRAFT` (`POST /api/councils/{id}/reopen`) hoặc Giáo vụ hủy hội đồng (`POST /api/councils/{id}/cancel`) khi chưa có người chấm điểm. Participant là file thật trong mã nguồn: `frontend/js/pages/councils.js`, `backend/app/api/routes/defense.py`, `backend/app/repositories/semester_repository.py`, `backend/app/core/events.py`.

```mermaid
sequenceDiagram
  autonumber
  actor GVU as Academic Staff (Giáo vụ)
  actor CNK as Head of Faculty (Chủ nhiệm khoa)
  participant UI as councils.js
  participant R as defense.py
  participant SEM as semester_repository.py
  participant BUS as events.py (DomainEventBus)
  participant DB as MySQL

  %% 1. Giáo vụ mở form và gọi gợi ý thành viên + GV phản biện
  GVU->>UI: Bấm "Tạo hội đồng" (openForm)
  UI->>R: GPM.data.councils.options() → GET /api/councils/options
  R->>SEM: _period(db) → lấy đợt hiện tại & mốc DEFENSE
  R->>DB: Đọc rooms, topic_themes (+ faculties), departments, _lecturers(), _engagements(), _eligible_projects()
  DB-->>R: Danh sách phòng, chủ đề, giảng viên (+ load & lịch bận), đồ án đủ ĐK chưa có lịch
  R-->>UI: 200 OK {period, rooms, themes, lecturers, busy, projects}

  GVU->>UI: Chọn ngày, phòng, giờ, đồ án theo chủ đề → bấm "Gợi ý thành viên & phản biện"
  UI->>R: GPM.data.councils.suggest() → POST /api/councils/suggest (CouncilSuggestRequest)
  R->>SEM: _period(db) → kiểm tra mốc DEFENSE
  alt Chưa đặt mốc bảo vệ hoặc ngoài mốc DEFENSE hoặc đồ án hết hợp lệ
    R-->>UI: 400 Thông báo lỗi tương ứng
  else Hợp lệ
    R->>R: _schedule(start, end, n, slot_minutes) (xếp lượt liên tiếp, bỏ nghỉ trưa 12:00–13:30)
    R->>DB: Đọc _lecturers(), _engagements()
    R->>R: Chọn 3–5 thành viên (không phải GVHD, rảnh cả khung giờ, ưu tiên cùng BM, CNBM làm Chủ tịch)
    R->>R: Chọn GV phản biện từng lượt (≠ GVHD, rảnh đúng lượt, ưu tiên cùng BM & ngoài HĐ)
    R-->>UI: 200 OK {members, sessions, warnings}
  end

  %% 2. Giáo vụ lưu hội đồng Nháp (POST /api/councils)
  GVU->>UI: Bấm "Lưu nháp"
  UI->>R: GPM.data.councils.save(null, body) → POST /api/councils (CouncilSaveRequest)
  R->>SEM: _period(db)
  R->>DB: _lock_resources(): db.commit() → SELECT ... FOR UPDATE trên rooms & lecturer_profiles (ORDER BY user_id)
  Note over R,DB: Kết thúc giao dịch đọc cũ trước khi khóa để tránh snapshot cũ (REPEATABLE READ) và tránh deadlock
  R->>DB: _validate(db, period, data, None) — kiểm tra R2–R8
  alt Trùng mã hội đồng / đồ án đã có lịch / trùng phòng hoặc trùng lịch GV (R2, R4, R8)
    R-->>UI: 409 Conflict (nêu rõ mã hội đồng / tên phòng / tên giảng viên bị trùng)
  else Vi phạm phòng, mốc DEFENSE, số lượng thành viên, GVHD=PB, GVHD ngồi HĐ, lẫn 2 khoa (R2–R7)
    R-->>UI: 400 Bad Request
  else Hợp lệ toàn bộ
    R->>DB: INSERT INTO defense_councils (status = 'DRAFT')
    R->>DB: _write_children() → INSERT council_members + INSERT defense_sessions
    Note over DB: Triggers trg_council_members_bi & trg_defense_sessions_bi làm lớp chặn cuối
    R->>BUS: _notify_faculty_heads() → publish(COUNCIL_PENDING tới Chủ nhiệm khoa của khoa hội đồng)
    BUS->>DB: INSERT INTO notifications + COMMIT
    R-->>UI: 201 Created CouncilDetail
  end

  %% 3. Chủ nhiệm khoa chốt lịch hội đồng (R1, R9, R11)
  CNK->>UI: Mở tab "Nháp" → bấm "Chốt lịch" → xác nhận
  UI->>R: GPM.data.councils.approve(id) → POST /api/councils/{id}/approve
  R->>DB: _council_row(lock=True) → SELECT defense_councils ... FOR UPDATE
  alt Hội đồng không còn ở trạng thái DRAFT
    R-->>UI: 409 Hội đồng đang ở trạng thái ..., không chốt được
  else Hội đồng chưa có đồ án nào
    R-->>UI: 400 Hội đồng chưa có đồ án nào
  else Kiểm tra quyền khoa phụ trách (_require_head_of)
    R->>DB: Kiểm tra faculty_id của hội đồng ∈ faculties WHERE head_id = user.id
    alt Không thuộc khoa phụ trách (R1)
      R-->>UI: 403 Hội đồng không thuộc khoa bạn phụ trách
    else Đúng Chủ nhiệm khoa
      R->>DB: _lock_resources() → khóa lại defense_councils & kiểm tra lại DRAFT → _validate()
      R->>DB: UPDATE defense_councils SET status = 'APPROVED', approved_by, approved_at
      R->>BUS: _notify_council() → publish(DEFENSE_SCHEDULED tới SV, GVHD, GVPB, thành viên HĐ)
      BUS->>DB: INSERT INTO notifications + COMMIT
      R-->>UI: 200 OK CouncilDetail (status = 'APPROVED')
    end
  end

  %% 4. Chủ nhiệm khoa mở lại về Nháp hoặc Giáo vụ hủy hội đồng (R10)
  opt Chủ nhiệm khoa mở lại hội đồng đã chốt (POST /api/councils/{id}/reopen)
    CNK->>UI: Bấm "Mở lại" → xác nhận
    UI->>R: GPM.data.councils.reopen(id) → POST /api/councils/{id}/reopen
    R->>DB: _council_row(lock=True) + _require_head_of() + _has_grades()
    alt Không phải APPROVED hoặc đã có người chấm điểm
      R-->>UI: 409 Không mở lại được
    else Chưa có điểm
      R->>DB: UPDATE defense_councils SET status = 'DRAFT', approved_by = NULL, approved_at = NULL
      R->>BUS: _notify_council() → publish(DEFENSE_CHANGED) + COMMIT
      R-->>UI: 200 OK CouncilDetail (status = 'DRAFT')
    end
  end

  opt Giáo vụ hủy hội đồng (POST /api/councils/{id}/cancel)
    GVU->>UI: Bấm "Hủy" → xác nhận
    UI->>R: GPM.data.councils.cancel(id) → POST /api/councils/{id}/cancel
    R->>DB: _council_row(lock=True) + kiểm tra status ∈ (DRAFT, APPROVED) & !_has_grades()
    alt Không hợp lệ hoặc đã có người chấm điểm
      R-->>UI: 409 Không hủy được
    else Hợp lệ
      opt Đang APPROVED
        R->>BUS: _notify_council() → publish(DEFENSE_CANCELLED)
      end
      R->>DB: DELETE FROM defense_sessions WHERE council_id = :id (trả đồ án về chưa có lịch)
      R->>DB: UPDATE defense_councils SET status = 'CANCELLED' + COMMIT
      R-->>UI: 200 OK CouncilDetail (status = 'CANCELLED')
    end
  end
```

## Giả định / Lưu ý kỹ thuật

1. **Chống ghi đè đồng thời và deadlock (`_lock_resources`):** Khi hai giáo vụ cùng lưu hội đồng dùng chung phòng hoặc giảng viên, `defense.py` gọi `db.commit()` để đóng giao dịch chỉ-đọc trước đó rồi khóa `SELECT ... FOR UPDATE` trên `rooms` và danh sách `lecturer_profiles` đã sắp tăng dần theo `user_id` trước khi chạy `_validate()`. Cách này xử lý lỗi ảnh đọc cũ của MySQL `REPEATABLE READ` (đã được kiểm chứng bởi `integration_tests/test_mysql.py`).
2. **Sửa hội đồng Nháp (`PUT /api/councils/{id}`):** Trước khi `UPDATE defense_councils`, backend xóa `defense_sessions` và `council_members` cũ để trigger `trg_defense_councils_bu` không kiểm tra xung đột với thành viên sắp bị gỡ bỏ, sau đó chèn lại qua `_write_children()`.
3. **Phân quyền cấp khoa (`HEAD_OF_FACULTY`):** Mỗi chủ đề đề tài gắn với 1 khoa (`topic_themes.faculty_id`). Một hội đồng chỉ chứa đồ án của cùng 1 khoa (R4b), và chỉ Chủ nhiệm khoa của khoa đó (`faculties.head_id`) mới được chốt (`approve`) hoặc mở lại (`reopen`). Chủ nhiệm bộ môn (`HEAD_OF_DEPT`) chỉ có quyền xem.
