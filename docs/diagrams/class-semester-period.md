# Class Diagram — Module Học kỳ, Đợt đồ án và Thông báo (Sprint 2)

Tài liệu mô tả mô hình lớp thực thể (`semesters`, `thesis_periods`, `period_milestones`, `notifications`) và các lớp xử lý nghiệp vụ cho quản lý học kỳ, đợt đồ án, 4 mốc thời gian không chồng lấn, lưu trữ kết quả các học kỳ cũ và truy xuất thông báo cá nhân. Các thành phần được tách thành tầng thực thể và tầng xử lý để phối hợp trực tiếp với module Đề tài và Tài khoản.

## 1. Sơ đồ lớp Thực thể (Entity / Domain Model)

```mermaid
classDiagram
  class Semester {
    +id: bigint
    +code: string
    +name: string
    +start_date: date
    +end_date: date
    +is_current: bool
    +isValidDateRange() bool
    +containsDatetime(dt: datetime) bool
  }

  class ThesisPeriod {
    +id: bigint
    +semester_id: bigint
    +name: string
    +description: string?
    +validateMilestoneOrder() bool
    +getMilestoneWindow(type: MilestoneType, now: datetime) WindowOut?
  }

  class PeriodMilestone {
    +id: bigint
    +period_id: bigint
    +type: MilestoneType
    +name: string
    +start_at: datetime
    +end_at: datetime
    +isOpen(now: datetime) bool
    +getState(now: datetime) string
  }

  class Notification {
    +id: bigint
    +user_id: bigint
    +type: string
    +title: string
    +body: string?
    +ref_type: string?
    +ref_id: bigint?
    +is_read: bool
    +created_at: datetime
  }

  Semester "1" *-- "0..*" ThesisPeriod : chứa các đợt
  ThesisPeriod "1" *-- "0..*" PeriodMilestone : thiết lập mốc
```

**Phương thức trong sơ đồ ↔ vị trí trong code.** Backend không có lớp thực thể (dùng SQL trực tiếp, không dùng ORM); các phương thức dưới đây là quy tắc nghiệp vụ có thật, được cài bằng điều kiện / câu SQL ở vị trí ghi bên phải.

| Phương thức | Vị trí trong code |
|---|---|
| `Semester.isValidDateRange()` | `SemesterSaveRequest.validate_dates()` (`schemas/semester.py`) |
| `Semester.containsDatetime(dt)` | `_validate_milestones_within_semester()` (`routes/semesters.py`) |
| `ThesisPeriod.validateMilestoneOrder()` | `PeriodSaveRequest.validate_milestones()` (`schemas/semester.py`) |
| `ThesisPeriod.getMilestoneWindow(type, now)` | `_window(milestones, type, now)` trong `_current_period()` (`routes/topics.py`) |
| `PeriodMilestone.getState(now)` | `_window()` tính `state` = `upcoming` / `open` / `closed` |
| `PeriodMilestone.isOpen(now)` | `_require_open(window, label)` (`routes/topics.py`) |

Đã bỏ khỏi sơ đồ vì code không có: `Notification.markAsRead()` (chưa có endpoint đánh dấu đã đọc).

## 2. Sơ đồ module xử lý (khớp mã nguồn)

Mỗi khối là **một file thật** trong mã nguồn (`<<module>>`), liệt kê các hàm chính đúng tên trong code. Backend không tách tầng Service/Repository: mỗi hàm endpoint tự kiểm tra nghiệp vụ và chạy SQL trực tiếp.

```mermaid
classDiagram
  class semesters_js["frontend/js/pages/semesters.js"] {
    <<module>>
    load()
    render()
    openSemesterForm(semester)
    openPeriodForm(semester, period)
  }

  class archive_js["frontend/js/pages/archive.js"] {
    <<module>>
    init()
    loadSemester(id)
    render(semester)
  }

  class semesters_py["backend/app/api/routes/semesters.py"] {
    <<module>>
    GET /api/semesters → list_semesters(current_only)
    POST /api/semesters → create_semester(payload)
    GET /api/semesters/current → get_current_semester()
    GET /api/semesters/id → get_semester(semester_id)
    PUT /api/semesters/id → update_semester(semester_id, payload)
    GET /api/semesters/id/periods → list_periods(semester_id)
    POST /api/semesters/id/periods → create_period(semester_id, payload)
    PUT /api/periods/id → update_period(period_id, payload)
    GET /api/semesters/id/archive → get_semester_archive(semester_id)
    _get_semester_or_404(db, semester_id)
    _validate_milestones_within_semester(milestones, semester)
    _replace_period_milestones(db, period_id, milestones)
  }

  class schemas_semester_py["backend/app/schemas/semester.py"] {
    <<module>>
    SemesterSaveRequest.validate_dates()
    MilestoneIn.validate_milestone()
    PeriodSaveRequest.validate_milestones()
  }

  class announcements_py["backend/app/api/routes/announcements.py"] {
    <<module>>
    GET /api/announcements → list_announcements(user)
  }

  class dependencies_py["backend/app/api/dependencies.py"] {
    <<module>>
    get_current_user(token) dict
    require_roles(*allowed_roles) Callable
  }

  class MySQL {
    <<database>>
    semesters, thesis_periods, period_milestones
    topics, thesis_projects, notifications
  }

  semesters_js ..> semesters_py : HTTP JSON
  archive_js ..> semesters_py : HTTP JSON
  semesters_py ..> schemas_semester_py : kiểm tra dữ liệu vào (422)
  semesters_py ..> dependencies_py : require_roles("ACADEMIC_STAFF", "ADMIN")
  announcements_py ..> dependencies_py : get_current_user
  semesters_py --> MySQL : SQL trực tiếp
  announcements_py --> MySQL : SQL trực tiếp
```

## Giả định / Câu hỏi mở

1. **Ràng buộc mỗi thời điểm chỉ có 1 học kỳ hiện tại:** CSDL sử dụng cột sinh `current_key` kèm `UNIQUE KEY uq_semesters_one_current`, do đó `create_semester()` / `update_semester()` chạy `UPDATE semesters SET is_current = 0` trước khi đặt `is_current = true` cho học kỳ mới.
2. **Thứ tự và không chồng lấn 4 mốc thời gian:** `PeriodSaveRequest` / `ThesisPeriod` bắt buộc thứ tự `TOPIC_PROPOSAL` → `TOPIC_REGISTRATION` → `REPORT_SUBMISSION` → `DEFENSE` không được chồng nhau (`start_at >= end_at` của mốc trước). Riêng mốc `OTHER` có thể đặt nhiều lần trong khoảng ngày của học kỳ.
3. **Lưu trữ học kỳ.** `SemesterOut.is_archived` xác định học kỳ đã qua ngày kết thúc theo UTC+7 và không còn là kỳ hiện tại. Mọi vai trò xem được mọi trạng thái đề tài của kỳ cũ. `semesters.py` dùng `council_score_rows` và `calculate_group_score` để tính trung bình nhóm (làm tròn `ROUND_HALF_UP` đến 2 chữ số) từ điểm đã chốt của tất cả thành viên. Tài khoản chỉ có vai trò `STUDENT` luôn nhận `final_score = null`.
4. **Đánh dấu đã đọc thông báo (`is_read`):** Bảng `notifications` có cột `is_read`, nhưng `announcements.py` (`list_announcements`) hiện mới hỗ trợ đọc 20 thông báo gần nhất (`GET /api/announcements`), chưa có endpoint cập nhật trạng thái đã đọc.
