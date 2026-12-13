# Class Diagram — Module Tiến độ đồ án, Báo cáo phiên bản và Lịch họp 1-1 (Sprint 4: EP5 / US-5.1–US-5.6)

Tài liệu mô tả mô hình lớp thực thể (`thesis_projects`, `thesis_project_members`, `project_milestones`, `tasks`, `progress_reports`, `report_attachments`, `meeting_slots`, `rooms`, `notifications`) và các module/lớp xử lý nghiệp vụ thực tế trên nhánh `main` cho Sprint 4: quản lý mốc tiến độ & công việc (US-5.1, US-5.2), nộp/duyệt báo cáo nhiều phiên bản kèm kiểm tra nội dung tệp thực (US-5.3, US-5.4 — bao gồm tùy chọn xác nhận đủ điều kiện bảo vệ ở PR #18), và mở khung giờ họp 30 phút, đặt lịch & hủy lịch 1-1 trước 24 giờ (US-5.5, US-5.6). Sơ đồ được tách thành 3 phần để giữ mỗi sơ đồ dưới 10 lớp/khối.

## 1. Sơ đồ lớp Thực thể (Entity / Domain Model)

```mermaid
classDiagram
  class ThesisProject {
    +id: bigint
    +topic_id: bigint
    +period_id: bigint
    +advisor_id: bigint
    +status: ProjectStatus
    +created_at: datetime
    +updated_at: datetime
    +isWritable() bool
    +canViewBy(user) bool
    +markEligibleForDefense() void
  }

  class ThesisProjectMember {
    +project_id: bigint
    +student_id: bigint
    +period_id: bigint
    +joined_at: datetime
  }

  class ProjectMilestone {
    +id: bigint
    +project_id: bigint
    +title: string
    +description: string?
    +milestone_type: MilestoneKind
    +due_date: date
    +sort_order: int
    +created_by: bigint
    +canDelete(hasReports: bool) bool
  }

  class Task {
    +id: bigint
    +project_id: bigint
    +milestone_id: bigint?
    +title: string
    +description: string?
    +assignee_id: bigint?
    +priority: TaskPriority
    +status: TaskStatus
    +deadline: datetime
    +completed_at: datetime?
    +isOverdue(now: datetime) bool
    +canReopenBy(roles: list) bool
  }

  class ProgressReport {
    +id: bigint
    +project_id: bigint
    +milestone_id: bigint?
    +report_type: ReportType
    +version_no: int
    +submitted_by: bigint
    +title: string
    +content: string?
    +status: ReportStatus
    +feedback: string?
    +reviewed_by: bigint?
    +reviewed_at: datetime?
    +submitted_at: datetime
    +isLate(deadline: datetime?) bool
    +canResubmit() bool
    +requiresFeedback(decision: string) bool
  }

  class ReportAttachment {
    +id: bigint
    +report_id: bigint
    +attachment_type: AttachmentType
    +file_name: string?
    +storage_path: string?
    +mime_type: string?
    +file_size: bigint?
    +external_url: string?
    +validateContent(data: bytes) void
  }

  class MeetingSlot {
    +id: bigint
    +lecturer_id: bigint
    +start_at: datetime
    +end_at: datetime
    +mode: MeetingMode
    +meeting_link: string?
    +room_id: bigint?
    +agenda: string?
    +status: SlotStatus
    +project_id: bigint?
    +booked_by: bigint?
    +booked_at: datetime?
    +canStudentCancel(now: datetime, minHours: int) bool
    +reuseCancelledSlot(...) void
  }

  class Room {
    +id: bigint
    +code: string
    +name: string
    +building: string?
    +is_active: bool
  }

  class Notification {
    +id: bigint
    +user_id: bigint
    +type: string
    +title: string
    +body: string
    +ref_type: string
    +ref_id: bigint
    +is_read: bool
  }

  ThesisProject "1" *-- "1..*" ThesisProjectMember : gồm thành viên
  ThesisProject "1" *-- "0..*" ProjectMilestone : chia mốc tiến độ
  ThesisProject "1" *-- "0..*" Task : quản lý công việc
  ProjectMilestone "0..1" o-- "0..*" Task : nhóm task theo mốc
  ThesisProject "1" *-- "0..*" ProgressReport : lịch sử báo cáo
  ProjectMilestone "0..1" <-- "0..*" ProgressReport : báo cáo theo mốc
  ProgressReport "1" *-- "1..*" ReportAttachment : tối thiểu 1 đính kèm
  ThesisProject "0..1" <-- "0..*" MeetingSlot : tối đa 1 lịch sắp tới
  Room "0..1" <-- "0..*" MeetingSlot : phòng họp OFFLINE
  ThesisProject ..> Notification : phát sự kiện thông báo
```

**Phương thức trong sơ đồ ↔ vị trí trong code.** Các phương thức nghiệp vụ trên được cài đặt trực tiếp bằng điều kiện kiểm tra, lớp Strategy/Repository và ràng buộc DB tại các vị trí sau:

| Phương thức | Vị trí trong code |
|---|---|
| `ThesisProject.isWritable()` | `project["status"] not in ("DEFENDED", "CANCELLED")` trong `_require_project_advisor()`, `_require_project_member()` (`routes/projects.py`) |
| `ThesisProject.canViewBy(user)` | `_require_project_view()` (`routes/projects.py` — cho phép SV nhóm, GVHD, CNBM khoa, Giáo vụ, Admin) |
| `ThesisProject.markEligibleForDefense()` | `update_project_status()` (`PATCH /api/projects/{id}/status`) và nhánh `mark_eligible` trong `review_report()` (`routes/projects.py`) |
| `ProjectMilestone.canDelete(hasReports)` | `delete_milestone()` (`routes/projects.py`): chặn `409` nếu `progress_reports` tồn tại (R5), ngược lại xóa kèm task thuộc mốc |
| `Task.isOverdue(now)` | Tính động khi đọc `status != "DONE" and deadline < now` trong `_fetch_tasks()` (`routes/projects.py`, Q4) |
| `Task.canReopenBy(roles)` | `update_task_status()` (`routes/projects.py`): SV cố đổi từ `DONE` sang trạng thái khác bị chặn `403` (Q2/R6) |
| `ProgressReport.isLate(deadline)` | `_attach_report_children()` (`routes/projects.py`): so sánh `submitted_at` với `milestone_due_date` (PROGRESS) hoặc `final_window.end_at` (FINAL) |
| `ProgressReport.canResubmit()` | `create_report()` (`routes/projects.py`): chỉ cho nộp lại tăng `version_no + 1` khi bản mới nhất `REVISION_REQUESTED` (Q11/R8) |
| `ProgressReport.requiresFeedback(decision)` | `ReportReviewRequest.validate_review()` (`schemas/project.py`) + CHECK `chk_reports_reviewed` (`01-schema.sql`) |
| `ReportAttachment.validateContent(data)` | `AttachmentValidationContext.validate()` (`core/strategies/attachment_validation.py` — `PdfValidationStrategy`, `DocxValidationStrategy`) |
| `MeetingSlot.canStudentCancel(now, minHours)` | `_sv_cancel_booking()` (`routes/meetings.py`): so sánh `start_at - now >= timedelta(hours=settings.meeting_cancel_min_hours)` (Q3/R13) |
| `MeetingSlot.reuseCancelledSlot(...)` | `_upsert_available_slot()` (`routes/meetings.py`): tái sử dụng dòng `CANCELLED` cùng `(lecturer_id, start_at)` (Q13) |

---

## 2. Sơ đồ module & lớp xử lý — Mốc tiến độ, Task & Báo cáo phiên bản (US-5.1–US-5.4)

Sơ đồ phản ánh kiến trúc phân tầng thực tế sau khi tích hợp các mẫu **Repository**, **Strategy** và **Observer** (PR #13):

```mermaid
classDiagram
  class progress_js["frontend/js/pages/progress.js"] {
    <<module>>
    loadOverview() / loadDetail()
    openMilestoneForm(ms)
    openBulkForm()
    openTaskForm(task, milestoneId)
    changeStatus(select)
    removeMilestone(ms) / removeTask(task)
  }

  class reports_js["frontend/js/pages/reports.js"] {
    <<module>>
    loadOverview() / loadDetail()
    openSubmitForm(type, milestoneId)
    openReviewForm(report)
    download(att)
  }

  class data_js["frontend/js/data.js"] {
    <<module>>
    GPM.data.progress.*
    GPM.data.reports.*
  }

  class projects_py["backend/app/api/routes/projects.py"] {
    <<module>>
    projects_router: list/me/detail/final-window/status
    milestones_router: create/bulk/update/delete
    tasks_router: list/create/update/status/delete
    reports_router: list/detail/create/review/attachments
    attachments_router: download/delete
  }

  class progress_py["backend/app/api/routes/progress.py"] {
    <<module>>
    GET /api/progress/summary → get_progress_summary()
  }

  class strategies["backend/app/core/strategies/"] {
    <<package>>
    AttachmentValidationContext (PDF / DOCX)
    MilestoneScheduleStrategy (WEEKLY / MONTHLY)
    ProgressSummaryStrategy (STUDENT / LECTURER / MANAGER)
  }

  class event_bus["backend/app/core/events.py — DomainEventBus"] {
    <<singleton>>
    +publish(event: DomainEvent, db: Session)
    +DatabaseNotificationObserver
    +AuditLogObserver
  }

  class repositories["backend/app/repositories/"] {
    <<package>>
    ProjectRepository
    SemesterRepository
    UserRepository
    NotificationRepository
  }

  class Storage["MySQL 8.4 + Local Uploads Volume"] {
    <<infrastructure>>
    thesis_projects, project_milestones, tasks
    progress_reports, report_attachments, notifications
    backend/uploads/reports/
  }

  progress_js --> data_js
  reports_js --> data_js
  data_js ..> projects_py : HTTP JSON / Multipart
  data_js ..> progress_py : HTTP JSON
  projects_py --> strategies : Strategy (File / Bulk)
  progress_py --> strategies : Strategy (Role View)
  projects_py --> event_bus : Observer (_notify / _notify_members)
  projects_py --> repositories
  progress_py --> repositories
  event_bus --> repositories : NotificationRepository.create()
  repositories --> Storage
  projects_py --> Storage : đọc/ghi tệp đính kèm
```

---

## 3. Sơ đồ module & lớp xử lý — Lịch họp 1-1 với GVHD (US-5.5–US-5.6)

```mermaid
classDiagram
  class meetings_js["frontend/js/pages/meetings.js"] {
    <<module>>
    load() / goWeek(date)
    openSlotsForm()
    openSlot(s)
    book(s) / cancel(s) / remove(s)
  }

  class data_js["frontend/js/data.js"] {
    <<module>>
    GPM.data.meetings.week(from, to)
    GPM.data.meetings.rooms()
    GPM.data.meetings.open(body)
    GPM.data.meetings.book(id)
    GPM.data.meetings.cancel(id)
    GPM.data.meetings.remove(id)
  }

  class meetings_py["backend/app/api/routes/meetings.py"] {
    <<module>>
    GET /api/rooms → list_rooms()
    GET /api/meeting-slots → list_meeting_slots()
    POST /api/meeting-slots → create_meeting_slot()
    PUT /api/meeting-slots/id → update_meeting_slot()
    POST /api/meeting-slots/id/book → book_meeting_slot()
    POST /api/meeting-slots/id/cancel-booking → cancel_meeting_booking()
    POST /api/meeting-slots/id/cancel → cancel_meeting_slot()
    DELETE /api/meeting-slots/id → delete_meeting_slot()
  }

  class dependencies_py["backend/app/api/dependencies.py"] {
    <<module>>
    get_current_user(token) dict
    require_roles(*allowed_roles) Callable
  }

  class config_py["backend/app/core/config.py — settings"] {
    <<singleton>>
    +meeting_cancel_min_hours: int = 24
  }

  class event_bus["backend/app/core/events.py — DomainEventBus"] {
    <<singleton>>
    +publish(MEETING_BOOKED / UPDATED / CANCELLED)
  }

  class repositories["backend/app/repositories/"] {
    <<package>>
    ProjectRepository (is_member, get_room_by_id, get_active_projects)
    UserRepository (has_lecturer_profile, get_lecturer_department_id)
    NotificationRepository
  }

  class MySQL {
    <<database>>
    meeting_slots, rooms
    thesis_projects, thesis_project_members
    notifications
  }

  meetings_js --> data_js
  data_js ..> meetings_py : HTTP JSON
  meetings_py ..> dependencies_py : JWT & RBAC
  meetings_py --> config_py : đọc mốc 24 giờ
  meetings_py --> repositories
  meetings_py --> event_bus : Observer
  event_bus --> repositories
  repositories --> MySQL
  meetings_py --> MySQL : SELECT ... FOR UPDATE
```
