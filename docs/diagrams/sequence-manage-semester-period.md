# Sequence Diagram — Quản lý Học kỳ, Đợt đồ án và Mốc thời gian (Sprint 2)

Kịch bản mô tả luồng Giáo vụ Khoa (`ACADEMIC_STAFF`) hoặc Quản trị viên (`ADMIN`) tạo học kỳ mới (có thể đặt làm học kỳ hiện tại) và thiết lập đợt đồ án kèm 4 mốc thời gian không chồng lấn (`TOPIC_PROPOSAL`, `TOPIC_REGISTRATION`, `REPORT_SUBMISSION`, `DEFENSE`). Sơ đồ thể hiện đầy đủ các nhánh kiểm tra trùng mã, ràng buộc ngày và thứ tự mốc.

```mermaid
sequenceDiagram
  autonumber
  actor AS as AcademicStaff
  participant UI as SemestersPage
  participant SC as SemesterController
  participant GUARD as RBACGuard
  participant SS as SemesterService
  participant SR as SemesterRepository
  participant DB as MySQL

  Note over AS,DB: Pha 1 - Tạo Học kỳ (POST /api/semesters)
  AS->>UI: Nhập mã, tên, ngày bắt đầu/kết thúc, chọn hiện tại
  UI->>UI: submitSemester(form)
  UI->>SC: createSemester(payload)
  SC->>GUARD: requireRoles(["ACADEMIC_STAFF", "ADMIN"], user)
  alt Không có quyền ACADEMIC_STAFF hoặc ADMIN
    GUARD-->>SC: 403 Forbidden
    SC-->>UI: 403 Forbidden
    UI->>UI: showError(message)
  else Đủ quyền
    GUARD-->>SC: ok
    SC->>SS: createSemester(payload)
    SS->>SR: existsCode(payload.code)
    SR->>DB: SELECT id FROM semesters WHERE code = ?
    DB-->>SR: row / null
    alt Trùng mã học kỳ
      SR-->>SS: true
      SS-->>SC: 409 Đã có học kỳ mã này
      SC-->>UI: 409 Conflict
      UI->>UI: showError(message)
    else Mã học kỳ hợp lệ
      opt payload.is_current == true
        SS->>SR: clearCurrentFlag()
        SR->>DB: UPDATE semesters SET is_current = 0 WHERE is_current = 1
      end
      SS->>SR: insertSemester(payload)
      SR->>DB: INSERT INTO semesters
      DB-->>SR: semesterId
      SS->>DB: COMMIT
      SS-->>SC: SemesterOut
      SC-->>UI: 201 Created (SemesterOut)
    end
  end

  Note over AS,DB: Pha 2 - Tạo Đợt đồ án và thiết lập mốc thời gian (POST /api/semesters/{id}/periods)
  AS->>UI: Nhập tên đợt và 4 mốc thời gian
  UI->>UI: submitPeriod(semesterId, form)
  UI->>SC: createPeriod(semesterId, payload)
  SC->>GUARD: requireRoles(["ACADEMIC_STAFF", "ADMIN"], user)
  GUARD-->>SC: ok
  SC->>SS: createPeriod(semesterId, payload)
  SS->>SR: findById(semesterId)
  SR->>DB: SELECT semester + periods
  DB-->>SR: semester / null

  alt Không tìm thấy học kỳ
    SS-->>SC: 404 Không tìm thấy học kỳ
    SC-->>UI: 404 Not Found
    UI->>UI: showError(message)
  else Tìm thấy học kỳ
    SS->>SR: existsPeriodName(semesterId, payload.name)
    SR->>DB: SELECT id FROM thesis_periods WHERE semester_id = ? AND name = ?
    DB-->>SR: dup / null
    alt Trùng tên đợt trong học kỳ
      SS-->>SC: 409 Học kỳ này đã có đợt cùng tên
      SC-->>UI: 409 Conflict
      UI->>UI: showError(message)
    else Kiểm tra tính hợp lệ các mốc
      SS->>SS: validateMilestonesWithinSemester(payload.milestones, semester)
      alt Có mốc nằm ngoài ngày học kỳ hoặc chồng lấn thứ tự
        SS-->>SC: 400 / 422 Lỗi khoảng ngày hoặc thứ tự mốc
        SC-->>UI: 400 / 422 Error
        UI->>UI: showError(message)
      else Hợp lệ toàn bộ mốc
        SS->>SR: insertPeriod(semesterId, payload.name, payload.description)
        SR->>DB: INSERT INTO thesis_periods
        DB-->>SR: periodId
        SS->>SR: replaceMilestones(periodId, payload.milestones)
        SR->>DB: DELETE + INSERT INTO period_milestones
        DB-->>SR: ok
        SS->>DB: COMMIT
        SS-->>SC: PeriodOut
        SC-->>UI: 201 Created (PeriodOut)
        UI->>UI: renderPeriods(semesters)
      end
    end
  end
```

## Giả định / Câu hỏi mở

1. **Ràng buộc dữ liệu trước khi vào `SemesterService`:** Thứ tự 4 mốc (`TOPIC_PROPOSAL` → `TOPIC_REGISTRATION` → `REPORT_SUBMISSION` → `DEFENSE`) và điều kiện `end_at > start_at` được schema `PeriodSaveRequest` (`Pydantic v2`) kiểm tra ngay khi nhận request trước khi chuyển xuống `SemesterService`, trả về `422` nếu vi phạm.
2. **Đổi khoảng ngày của học kỳ đã có đợt:** Khi cập nhật học kỳ (`PUT /api/semesters/{id}`), `SemesterService` kiểm tra mọi mốc hiện có trong các đợt thuộc học kỳ; nếu có mốc rơi ra ngoài khoảng ngày mới thì từ chối (`400 Bad Request`) và yêu cầu sửa mốc trước.
3. **Đợt đồ án mặc định:** Hiện tại các API đề tài/đăng ký của Sprint 3 luôn lấy đợt đồ án đầu tiên (`ORDER BY p.id LIMIT 1`) của học kỳ có `is_current = 1`. Nếu một học kỳ có nhiều đợt song song về sau, cần bổ sung tham số `period_id` ở tầng API/UI.
