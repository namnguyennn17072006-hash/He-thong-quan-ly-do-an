# Sequence Diagram — Quản lý Mốc tiến độ & Công việc (Sprint 4: US-5.1, US-5.2 / S4.1)

Kịch bản mô tả 4 thao tác lõi của phân hệ Mốc tiến độ & Công việc trên trang **Mốc & task**: (1) Giảng viên hướng dẫn tạo hàng loạt mốc tiến độ theo tuần/tháng (`POST /api/projects/{id}/milestones/bulk`), (2) Giảng viên hướng dẫn giao task cho từng sinh viên hoặc cả nhóm (`POST /api/projects/{id}/tasks`), (3) Sinh viên cập nhật trạng thái task kèm quy tắc chặn tự mở lại task đã `DONE` (`PATCH /api/tasks/{id}/status`), và (4) Giảng viên hướng dẫn xóa mốc theo quy tắc R5 (`DELETE /api/milestones/{id}`). Participant là file thật trong mã nguồn: `frontend/js/pages/progress.js`, `backend/app/api/routes/projects.py`, `backend/app/core/strategies/milestone_schedule.py`, `backend/app/core/events.py`, `backend/app/api/dependencies.py`.

```mermaid
sequenceDiagram
  autonumber
  actor GV as Lecturer (GVHD)
  actor SV as Student
  participant UI as progress.js
  participant R as projects.py
  participant DEP as dependencies.py
  participant STR as milestone_schedule.py
  participant BUS as events.py (DomainEventBus)
  participant DB as MySQL

  %% 1. GVHD tạo mốc hàng loạt (WEEKLY / MONTHLY)
  GV->>UI: openBulkForm() → nhập loại (WEEKLY/MONTHLY), ngày bắt đầu, số mốc (1..20)
  UI->>R: GPM.data.progress.bulkMilestones() → POST /api/projects/{id}/milestones/bulk
  R->>DEP: Depends(require_roles("LECTURER"))
  DEP-->>R: user
  R->>DB: _require_project_advisor(lock=True) → SELECT thesis_projects ... FOR UPDATE
  alt Không phải GVHD hoặc đồ án DEFENDED / CANCELLED
    R-->>UI: 403 / 400 Không có quyền hoặc đồ án đã kết thúc
  else Hợp lệ
    R->>STR: get_milestone_schedule_strategy(milestone_type)
    STR-->>R: WeeklyMilestoneStrategy / MonthlyMilestoneStrategy
    loop i = 0 .. count - 1
      R->>STR: compute_due_date(start_date, i)
      R->>DB: INSERT INTO project_milestones
    end
    R->>BUS: publish(DomainEvent("MILESTONE_CREATED", member_ids))
    BUS->>DB: INSERT INTO notifications (trong cùng transaction)
    R->>DB: COMMIT
    R-->>UI: 201 Created list[MilestoneOut]
  end

  %% 2. GVHD giao task
  GV->>UI: openTaskForm() → nhập tiêu đề, deadline, ưu tiên, mốc, người nhận (hoặc cả nhóm)
  UI->>R: GPM.data.progress.saveTask() → POST /api/projects/{id}/tasks
  R->>DEP: Depends(require_roles("LECTURER"))
  DEP-->>R: user
  R->>DB: Kiểm tra GVHD + milestone thuộc cùng project + assignee thuộc thesis_project_members
  alt Người nhận không thuộc nhóm hoặc mốc khác đồ án
    R-->>UI: 400 Dữ liệu mốc hoặc người nhận không thuộc nhóm đồ án
  else Hợp lệ
    R->>DB: INSERT INTO tasks (status = 'TODO')
    R->>BUS: publish(DomainEvent("TASK_ASSIGNED", assignee hoặc toàn bộ nhóm))
    BUS->>DB: INSERT INTO notifications + COMMIT
    R-->>UI: 201 Created TaskOut (kèm is_overdue tính động)
  end

  %% 3. Sinh viên cập nhật trạng thái task
  SV->>UI: changeStatus(select) → chọn TODO / IN_PROGRESS / DONE
  UI->>R: GPM.data.progress.setTaskStatus(taskId, next) → PATCH /api/tasks/{id}/status
  R->>DEP: Depends(get_current_user)
  DEP-->>R: user
  R->>DB: SELECT tasks JOIN thesis_projects WHERE id = ? FOR UPDATE
  alt SV đổi task của bạn khác (assignee_id != user.id)
    R-->>UI: 403 Bạn chỉ được cập nhật công việc giao cho mình hoặc cả nhóm
  else SV cố mở lại task đã DONE (Q2 / R6)
    R-->>UI: 403 Chỉ giảng viên hướng dẫn mới có quyền mở lại công việc đã hoàn thành
  else Hợp lệ
    R->>DB: UPDATE tasks SET status = ?, completed_at = (NOW() nếu DONE else NULL)
    R->>BUS: publish(DomainEvent("TASK_UPDATED", [advisor_id]))
    BUS->>DB: INSERT INTO notifications + COMMIT
    R-->>UI: 200 OK TaskOut
    UI->>UI: loadDetail({keepScroll: true}) + GPM.toast(...)
  end

  %% 4. GVHD xóa mốc tiến độ (R5)
  GV->>UI: removeMilestone(ms) → xác nhận xóa mốc
  UI->>R: GPM.data.progress.removeMilestone(ms.id) → DELETE /api/milestones/{id}
  R->>DEP: Depends(require_roles("LECTURER"))
  DEP-->>R: user
  R->>DB: SELECT COUNT(*) FROM progress_reports WHERE milestone_id = ?
  alt Mốc đã có báo cáo nộp (R5)
    R-->>UI: 409 Không thể xóa mốc đã có báo cáo nộp
  else Chưa có báo cáo
    R->>DB: DELETE FROM tasks WHERE milestone_id = ?
    R->>DB: DELETE FROM project_milestones WHERE id = ? + COMMIT
    R-->>UI: 204 No Content
  end
```

## Giả định / Câu hỏi mở

1. **Quá hạn (`is_overdue`) tính động khi đọc (Q4):** Hệ thống không lưu cờ quá hạn vào cơ sở dữ liệu mà tính trực tiếp `status != 'DONE' and deadline < NOW()` trong `_fetch_tasks()`, đảm bảo nhãn quá hạn luôn chính xác theo thời gian thực.
2. **Bảo vệ toàn vẹn hai lớp (Backend + DB Composite FK):** Ngoài kiểm tra ở tầng `projects.py`, bảng `tasks` trong MySQL có khóa ngoại ghép `fk_tasks_milestone` và `fk_tasks_assignee` đảm bảo không thể gắn mốc hoặc sinh viên của đồ án khác.
3. **Tính nguyên tử của thông báo (Observer Pattern):** `DomainEventBus.publish(...)` chạy trong cùng phiên `Session` SQLAlchemy của khối `with _writing(db):`, nên nếu giao dịch tạo mốc/giao task gặp lỗi và rollback thì bản ghi `notifications` cũng tự động rollback.
