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
    +markAsRead() void
  }

  Semester "1" *-- "0..*" ThesisPeriod : chứa các đợt
  ThesisPeriod "1" *-- "0..*" PeriodMilestone : thiết lập mốc
```

## 2. Sơ đồ lớp Xử lý và Biên giao diện (UI / Controller / Service / Repository)

```mermaid
classDiagram
  class SemestersPage {
    <<UI>>
    +submitSemester(form: SemesterSaveRequest) void
    +submitPeriod(semesterId: bigint, form: PeriodSaveRequest) void
    +renderPeriods(semesters: list~SemesterOut~) void
    +showError(message: string) void
  }

  class SemesterController {
    <<controller>>
    +listSemesters(currentOnly: bool) list~SemesterOut~
    +createSemester(payload: SemesterSaveRequest) SemesterOut
    +getCurrentSemester() SemesterOut
    +updateSemester(semesterId: bigint, payload: SemesterSaveRequest) SemesterOut
    +createPeriod(semesterId: bigint, payload: PeriodSaveRequest) PeriodOut
    +updatePeriod(periodId: bigint, payload: PeriodSaveRequest) PeriodOut
    +getSemesterArchive(semesterId: bigint, user: dict) ArchiveOut
  }

  class AnnouncementController {
    <<controller>>
    +listAnnouncements(user: dict) list~AnnouncementOut~
  }

  class RBACGuard {
    <<guard>>
    +getCurrentUser(token: string) dict
    +requireRoles(allowedRoles: list~string~, user: dict) dict
  }

  class SemesterService {
    <<service>>
    +createSemester(payload: SemesterSaveRequest) SemesterOut
    +updateSemester(semesterId: bigint, payload: SemesterSaveRequest) SemesterOut
    +createPeriod(semesterId: bigint, payload: PeriodSaveRequest) PeriodOut
    +updatePeriod(periodId: bigint, payload: PeriodSaveRequest) PeriodOut
    +validateMilestonesWithinSemester(milestones: list~MilestoneIn~, sem: Semester) void
    +getCurrentPeriod() dict
    +getArchive(semesterId: bigint, canSeeScores: bool) ArchiveOut
  }

  class NotificationService {
    <<service>>
    +notify(userId: bigint, type: string, title: string, body: string, refType: string, refId: bigint) void
    +notifyDepartmentHeads(deptId: bigint, lecturer: dict, topicId: bigint, title: string, resubmitted: bool) void
    +listRecent(userId: bigint) list~AnnouncementOut~
  }

  class SemesterRepository {
    <<repository>>
    +findById(semesterId: bigint) Semester?
    +existsCode(code: string, excludeId: bigint?) bool
    +clearCurrentFlag(excludeId: bigint?) void
    +insertSemester(data: SemesterSaveRequest) bigint
    +updateSemester(semesterId: bigint, data: SemesterSaveRequest) void
    +existsPeriodName(semesterId: bigint, name: string, excludeId: bigint?) bool
    +insertPeriod(semesterId: bigint, name: string, desc: string?) bigint
    +replaceMilestones(periodId: bigint, milestones: list~MilestoneIn~) void
    +findCurrentPeriodWithMilestones() dict?
    +findArchiveTopicsAndProjects(semesterId: bigint, includeScores: bool) ArchiveOut
  }

  class NotificationRepository {
    <<repository>>
    +insert(notification: Notification) void
    +findTop20ByUser(userId: bigint) list~Notification~
  }

  SemestersPage ..> SemesterController : /api/semesters, /api/periods
  SemesterController --> SemesterService
  SemesterController ..> RBACGuard : requireRoles ACADEMIC_STAFF, ADMIN
  AnnouncementController --> NotificationService
  AnnouncementController ..> RBACGuard : getCurrentUser
  SemesterService --> SemesterRepository
  NotificationService --> NotificationRepository
```

## Giả định / Câu hỏi mở

1. **Ràng buộc mỗi thời điểm chỉ có 1 học kỳ hiện tại:** CSDL sử dụng cột sinh `current_key` kèm `UNIQUE KEY uq_semesters_one_current`, do đó `SemesterService` gọi `clearCurrentFlag()` trước khi đặt `is_current = true` cho học kỳ mới.
2. **Thứ tự và không chồng lấn 4 mốc thời gian:** `PeriodSaveRequest` / `ThesisPeriod` bắt buộc thứ tự `TOPIC_PROPOSAL` → `TOPIC_REGISTRATION` → `REPORT_SUBMISSION` → `DEFENSE` không được chồng nhau (`start_at >= end_at` của mốc trước). Riêng mốc `OTHER` có thể đặt nhiều lần trong khoảng ngày của học kỳ.
3. **Ẩn điểm ở màn hình Lưu trữ (`archive`):** Theo logic đã cài đặt trong `semesters.py`, tài khoản chỉ có vai trò `STUDENT` bị ẩn trường `final_score` khi xem lưu trữ các học kỳ cũ (`canSeeScores = bool(set(roles) - {"STUDENT"})`).
4. **Đánh dấu đã đọc thông báo (`is_read`):** Bảng `notifications` có cột `is_read`, nhưng `AnnouncementController` hiện mới hỗ trợ đọc 20 thông báo gần nhất (`GET /api/announcements`), chưa có endpoint cập nhật trạng thái đã đọc.
