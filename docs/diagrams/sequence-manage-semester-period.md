# Sequence Diagram — Quản lý Học kỳ, Đợt đồ án và Mốc thời gian (Sprint 2)

Kịch bản mô tả luồng Giáo vụ Khoa (`ACADEMIC_STAFF`) hoặc Quản trị viên (`ADMIN`) tạo học kỳ mới (có thể đặt làm học kỳ hiện tại) và thiết lập đợt đồ án kèm 4 mốc thời gian không chồng lấn (`TOPIC_PROPOSAL`, `TOPIC_REGISTRATION`, `REPORT_SUBMISSION`, `DEFENSE`). Participant là file thật trong mã nguồn (`frontend/js/pages/semesters.js`, `backend/app/api/routes/semesters.py`, `backend/app/schemas/semester.py`, `dependencies.py`). Sơ đồ thể hiện đầy đủ các nhánh kiểm tra trùng mã, ràng buộc ngày và thứ tự mốc.

```mermaid
sequenceDiagram
  autonumber
  actor AS as AcademicStaff
  participant UI as semesters.js
  participant R as semesters.py
  participant SCH as schemas/semester.py
  participant DEP as dependencies.py
  participant DB as MySQL

  Note over UI,DB: Kỳ lưu trữ chỉ đọc. Ẩn nút sửa kỳ và thêm/sửa đợt. API kiểm tra lại trong giao dịch, trả 409 nếu đã lưu trữ.
  Note over AS,DB: Pha 1 - Tạo Học kỳ (POST /api/semesters)
  AS->>UI: openSemesterForm() → nhập mã, tên, ngày bắt đầu/kết thúc, chọn hiện tại
  UI->>UI: Kiểm tra form phía trình duyệt
  UI->>R: GPM.data.semesters.save(null, body) → POST /api/semesters
  R->>DEP: Depends(require_roles("ACADEMIC_STAFF", "ADMIN"))
  alt Không có quyền
    DEP-->>UI: 403 Bạn không có quyền thực hiện thao tác này
    UI->>UI: GPM.formError(form, message)
  else Đủ quyền
    R->>SCH: SemesterSaveRequest.validate_dates()
    alt Ngày kết thúc không sau ngày bắt đầu
      SCH-->>UI: 422 Ngày kết thúc phải sau ngày bắt đầu
      UI->>UI: GPM.formError(form, message)
    else Dữ liệu hợp lệ
      R->>DB: SELECT id FROM semesters WHERE code = ?
      DB-->>R: dup / null
      alt Trùng mã học kỳ
        R-->>UI: 409 Đã có học kỳ mã này
        UI->>UI: GPM.formError(form, message)
      else Mã hợp lệ
        opt payload.is_current == true
          R->>DB: UPDATE semesters SET is_current = 0 WHERE is_current = 1
        end
        R->>DB: INSERT INTO semesters
        R->>DB: COMMIT
        R->>R: _get_semester_or_404(db, semester_id)
        R-->>UI: 201 Created SemesterOut
        UI->>R: GET /api/semesters để cập nhật trạng thái lưu trữ
        UI->>UI: render() + GPM.toast("Đã tạo ...")
      end
    end
  end

  Note over AS,DB: Pha 2 - Tạo Đợt đồ án và các mốc (POST /api/semesters/{id}/periods)
  AS->>UI: openPeriodForm(semester) → nhập tên đợt và các mốc thời gian
  UI->>R: GPM.data.semesters.savePeriod(semester.id, null, body) → POST /api/semesters/{id}/periods
  R->>DEP: Depends(require_roles("ACADEMIC_STAFF", "ADMIN"))
  DEP-->>R: user (không đủ quyền thì 403 như Pha 1)
  R->>SCH: MilestoneIn.validate_milestone() + PeriodSaveRequest.validate_milestones()
  alt Mốc kết thúc trước bắt đầu / trùng loại / sai thứ tự hoặc chồng lấn
    SCH-->>UI: 422 Lỗi thứ tự hoặc thời gian mốc
    UI->>UI: GPM.formError(form, message)
  else Dữ liệu hợp lệ
    R->>DB: require_writable_semester(semester_id)
    break Học kỳ đã lưu trữ
      R-->>UI: 409 Học kỳ chỉ đọc
    end
    R->>R: _get_semester_or_404(db, semester_id)
    R->>DB: SELECT semester + periods + milestones
    alt Không tìm thấy học kỳ
      R-->>UI: 404 Không tìm thấy học kỳ
    else Có học kỳ
      R->>DB: SELECT id FROM thesis_periods WHERE semester_id = ? AND name = ?
      alt Trùng tên đợt trong học kỳ
        R-->>UI: 409 Học kỳ này đã có đợt cùng tên
        UI->>UI: GPM.formError(form, message)
      else Tên hợp lệ
        R->>R: _validate_milestones_within_semester(milestones, semester)
        alt Có mốc nằm ngoài khoảng ngày học kỳ
          R-->>UI: 400 Mốc thời gian nằm ngoài khoảng ngày của học kỳ
          UI->>UI: GPM.formError(form, message)
        else Hợp lệ
          R->>DB: INSERT INTO thesis_periods
          R->>R: _replace_period_milestones(db, period_id, milestones)
          R->>DB: DELETE + INSERT INTO period_milestones
          R->>DB: COMMIT
          R-->>UI: 201 Created PeriodOut
          UI->>UI: render() + GPM.toast("Đã thêm đợt đồ án")
        end
      end
    end
  end
```

## Giả định / Câu hỏi mở

1. **Ràng buộc dữ liệu trước khi vào hàm xử lý:** Thứ tự 4 mốc (`TOPIC_PROPOSAL` → `TOPIC_REGISTRATION` → `REPORT_SUBMISSION` → `DEFENSE`) và điều kiện `end_at > start_at` được schema `PeriodSaveRequest` (`Pydantic v2`) kiểm tra ngay khi nhận request trước khi vào hàm `create_period()` / `update_period()`, trả về `422` nếu vi phạm.
2. **Đổi khoảng ngày của học kỳ đã có đợt:** Khi cập nhật học kỳ (`PUT /api/semesters/{id}`), hàm `update_semester()` kiểm tra mọi mốc hiện có trong các đợt thuộc học kỳ; nếu có mốc rơi ra ngoài khoảng ngày mới thì từ chối (`400 Bad Request`) và yêu cầu sửa mốc trước.
3. **Đợt đồ án mặc định:** Hiện tại các API đề tài/đăng ký của Sprint 3 luôn lấy đợt đồ án đầu tiên (`ORDER BY p.id LIMIT 1`) của học kỳ có `is_current = 1`. Nếu một học kỳ có nhiều đợt song song về sau, cần bổ sung tham số `period_id` ở tầng API/UI.
