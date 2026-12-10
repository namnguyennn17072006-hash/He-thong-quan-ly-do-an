# Class Diagram — Module Đề tài, Đăng ký nguyện vọng 1–3 và Phân công (Sprint 3: EP2 & PB-09)

Tài liệu mô tả mô hình lớp thực thể (`topics`, `topic_reviews`, `topic_registrations`, `thesis_projects`, `thesis_project_members`) và các lớp xử lý nghiệp vụ cho Sprint 3: giảng viên đề xuất/sửa/xóa đề tài (US2.1), Chủ nhiệm bộ môn duyệt đề tài (US2.2), sinh viên đăng ký 1–3 nguyện vọng và giảng viên xét duyệt theo quy tắc *NV trên xét trước* (US2.3), cùng nghiệp vụ Chủ nhiệm bộ môn phân công sinh viên chưa có đề tài sau mốc đăng ký (PB-09). Sơ đồ được tách thành 3 phần (Thực thể, Quản lý Đề tài, Đăng ký & Phân công) để giữ mỗi sơ đồ dưới 10 lớp.

## 1. Sơ đồ lớp Thực thể (Entity / Domain Model)

```mermaid
classDiagram
  class Topic {
    +id: bigint
    +period_id: bigint
    +department_id: bigint
    +lecturer_id: bigint
    +title: string
    +description: string
    +required_skills: string?
    +max_students: int
    +status: TopicStatus
    +created_at: datetime
    +updated_at: datetime
    +isDraft() bool
    +isApproved() bool
    +isEditableByLecturer() bool
    +isDeletableByLecturer() bool
    +canShrinkMaxStudents(newMax: int, approvedCount: int) bool
    +hasAvailableSlots(approvedCount: int) bool
  }

  class TopicReview {
    +id: bigint
    +topic_id: bigint
    +reviewer_id: bigint
    +decision: ReviewDecision
    +note: string?
    +created_at: datetime
    +requiresNote() bool
  }

  class TopicRegistration {
    +id: bigint
    +topic_id: bigint
    +student_id: bigint
    +preference_rank: int
    +message: string?
    +status: RegistrationStatus
    +decided_by: bigint?
    +decision_note: string?
    +decided_at: datetime?
    +created_at: datetime
    +updated_at: datetime
    +isPending() bool
    +canCancel() bool
    +markApproved(deciderId: bigint, note: string?, now: datetime) void
    +markRejected(deciderId: bigint, note: string, now: datetime) void
    +markCancelled(note: string, now: datetime) void
  }

  class ThesisProject {
    +id: bigint
    +topic_id: bigint
    +period_id: bigint
    +advisor_id: bigint
    +status: ProjectStatus
    +created_at: datetime
    +updated_at: datetime
    +addMember(studentId: bigint) ThesisProjectMember
  }

  class ThesisProjectMember {
    +project_id: bigint
    +student_id: bigint
    +period_id: bigint
    +joined_at: datetime
  }

  class PeriodMilestone {
    +id: bigint
    +period_id: bigint
    +type: MilestoneType
    +start_at: datetime
    +end_at: datetime
    +isOpen(now: datetime) bool
  }

  class Department {
    +id: bigint
    +code: string
    +name: string
  }

  class LecturerProfile {
    +lecturer_code: string
    +department_id: bigint
  }

  class StudentProfile {
    +student_code: string
    +department_id: bigint
  }

  LecturerProfile "1" --> "0..*" Topic : đề xuất / hướng dẫn
  Department "1" <-- "0..*" Topic : thuộc khoa
  Topic "1" *-- "0..*" TopicReview : lịch sử duyệt
  Topic "1" -- "0..*" TopicRegistration : nhận đăng ký
  StudentProfile "1" -- "0..*" TopicRegistration : gửi tối đa 3 NV
  Topic "1" -- "0..1" ThesisProject : hình thành đồ án
  ThesisProject "1" *-- "1..*" ThesisProjectMember : gồm thành viên
  StudentProfile "1" -- "0..*" ThesisProjectMember : 1 đồ án mỗi đợt
  PeriodMilestone "0..*" ..> Topic : kiểm soát mốc đề xuất/ĐK
```

## 2. Sơ đồ lớp Xử lý — Đề xuất và Duyệt Đề tài (US2.1, US2.2)

```mermaid
classDiagram
  class MyTopicsPage {
    <<UI>>
    +saveDraft(form: TopicSaveRequest) void
    +submitTopic(form: TopicSaveRequest) void
    +submitRevision(topicId: bigint, form: TopicSaveRequest) void
    +deleteTopic(topicId: bigint) void
    +renderTopics(topics: list~TopicItemOut~) void
    +showError(message: string) void
  }

  class TopicReviewPage {
    <<UI>>
    +submitReview(topicId: bigint, decision: string, note: string?) void
    +renderDepartmentTopics(data: TopicListOut) void
    +showError(message: string) void
  }

  class TopicController {
    <<controller>>
    +listCatalog(user: dict) TopicListOut
    +listMyTopics(user: dict) TopicListOut
    +listDepartmentTopics(user: dict) TopicListOut
    +createTopic(payload: TopicSaveRequest, user: dict) TopicItemOut
    +updateTopic(topicId: bigint, payload: TopicSaveRequest, user: dict) TopicItemOut
    +deleteTopic(topicId: bigint, user: dict) void
    +reviewTopic(topicId: bigint, payload: TopicReviewRequest, user: dict) TopicItemOut
  }

  class RBACGuard {
    <<guard>>
    +getCurrentUser(token: string) dict
    +requireRoles(allowedRoles: list~string~, user: dict) dict
  }

  class TopicService {
    <<service>>
    +getCatalog(user: dict) TopicListOut
    +createTopic(payload: TopicSaveRequest, lecturer: dict) TopicItemOut
    +updateTopic(topicId: bigint, payload: TopicSaveRequest, lecturer: dict) TopicItemOut
    +deleteTopic(topicId: bigint, lecturer: dict) void
    +reviewTopic(topicId: bigint, payload: TopicReviewRequest, head: dict) TopicItemOut
  }

  class TopicRepository {
    <<repository>>
    +findApprovedByPeriod(periodId: bigint) list~TopicItemOut~
    +findByIdForUpdate(topicId: bigint) Topic?
    +getLecturerDepartmentId(userId: bigint) bigint?
    +insertTopic(data: dict) bigint
    +updateTopic(topicId: bigint, data: dict) void
    +deleteTopicWithReviews(topicId: bigint) void
    +insertReview(topicId: bigint, reviewerId: bigint, decision: string, note: string?, now: datetime) void
    +updateStatus(topicId: bigint, status: string, now: datetime) void
  }

  class SemesterRepository {
    <<repository>>
    +findCurrentPeriodWithMilestones() dict?
  }

  class NotificationService {
    <<service>>
    +notify(userId: bigint, type: string, title: string, body: string, refType: string, refId: bigint) void
    +notifyDepartmentHeads(deptId: bigint, lecturer: dict, topicId: bigint, title: string, resubmitted: bool) void
  }

  MyTopicsPage ..> TopicController : /api/topics, /api/topics/mine
  TopicReviewPage ..> TopicController : /api/topics/review, /review
  TopicController --> TopicService
  TopicController ..> RBACGuard : kiểm tra LECTURER / HEAD_OF_DEPT
  TopicService --> TopicRepository
  TopicService --> SemesterRepository
  TopicService --> NotificationService
```

## 3. Sơ đồ lớp Xử lý — Đăng ký Nguyện vọng 1–3 và Phân công (US2.3, PB-09)

```mermaid
classDiagram
  class TopicsCatalogPage {
    <<UI>>
    +addDraftPreference(topicId: bigint) void
    +goToReviewPreferences() void
  }

  class RegistrationPage {
    <<UI>>
    +reorderAndEditNotes() void
    +submitPreferences(preferences: list~PreferenceIn~) void
    +cancelPreference(registrationId: bigint) void
    +renderRegistrationState(state: MyRegistrationsOut) void
    +showError(message: string) void
  }

  class ReviewRegistrationsPage {
    <<UI>>
    +loadIncomingRegistrations() void
    +submitDecision(registrationId: bigint, decision: string, note: string?) void
    +renderIncoming(data: IncomingOut) void
    +showError(message: string) void
  }

  class AssignPage {
    <<UI>>
    +loadOverview() void
    +submitAssignment(studentId: bigint, topicId: bigint, note: string?) void
    +renderOverview(data: AssignmentOverviewOut) void
    +showError(message: string) void
  }

  class RegistrationController {
    <<controller>>
    +getMyRegistrations(user: dict) MyRegistrationsOut
    +saveMyRegistrations(payload: RegistrationSaveRequest, user: dict) MyRegistrationsOut
    +cancelRegistration(registrationId: bigint, user: dict) MyRegistrationsOut
    +getIncomingRegistrations(user: dict) IncomingOut
    +decideRegistration(registrationId: bigint, payload: RegistrationDecisionRequest, user: dict) IncomingOut
  }

  class AssignmentController {
    <<controller>>
    +getAssignmentOverview(user: dict) AssignmentOverviewOut
    +assignStudent(payload: AssignmentRequest, user: dict) AssignmentOverviewOut
  }

  class RegistrationService {
    <<service>>
    +getStudentState(studentId: bigint, period: dict) MyRegistrationsOut
    +savePreferences(studentId: bigint, preferences: list~PreferenceIn~) MyRegistrationsOut
    +cancelPreference(registrationId: bigint, studentId: bigint) MyRegistrationsOut
    +getIncomingForLecturer(lecturerId: bigint) IncomingOut
    +decideRegistration(registrationId: bigint, payload: RegistrationDecisionRequest, lecturer: dict) IncomingOut
    +admitStudent(projectParams: dict) void
  }

  class AssignmentService {
    <<service>>
    +getOverview(user: dict) AssignmentOverviewOut
    +assignUnassignedStudent(payload: AssignmentRequest, head: dict) AssignmentOverviewOut
  }

  class RegistrationRepository {
    <<repository>>
    +hasStudentProfile(studentId: bigint) bool
    +findByStudentPeriodForUpdate(studentId: bigint, periodId: bigint) list~TopicRegistration~
    +replacePendingPreferences(studentId: bigint, periodId: bigint, items: list~dict~, now: datetime) void
    +findByIdForUpdate(regId: bigint) TopicRegistration?
    +cancelById(regId: bigint, note: string, now: datetime) void
    +countApprovedByTopic(topicId: bigint) int
    +findHigherPendingRank(studentId: bigint, periodId: bigint, rank: int) int?
    +updateDecision(regId: bigint, status: string, deciderId: bigint, note: string?, now: datetime) void
    +autoCancelOtherPending(studentId: bigint, periodId: bigint, acceptedRegId: bigint, note: string, now: datetime) void
    +findAndRejectRemainingPending(topicId: bigint, actorId: bigint, note: string, now: datetime) list~dict~
    +insertApprovedByAssignment(topicId: bigint, studentId: bigint, headId: bigint, note: string, now: datetime) bigint
  }

  class ProjectRepository {
    <<repository>>
    +findIdByTopicId(topicId: bigint) bigint?
    +createProject(topicId: bigint, periodId: bigint, advisorId: bigint) bigint
    +addMember(projectId: bigint, studentId: bigint, periodId: bigint) void
    +existsMemberInPeriod(studentId: bigint, periodId: bigint) bool
    +findAssignmentDetail(studentId: bigint, periodId: bigint) string?
    +findUnassignedStudents(periodId: bigint) list~dict~
  }

  TopicsCatalogPage ..> RegistrationPage : điều hướng với bản nháp NV
  RegistrationPage ..> RegistrationController : /api/registrations/me, /cancel
  ReviewRegistrationsPage ..> RegistrationController : /api/registrations/incoming, /decision
  AssignPage ..> AssignmentController : /api/assignments
  RegistrationController --> RegistrationService
  AssignmentController --> AssignmentService
  AssignmentService --> RegistrationService : dùng chung admitStudent
  RegistrationService --> RegistrationRepository
  RegistrationService --> ProjectRepository
  AssignmentService --> RegistrationRepository
  AssignmentService --> ProjectRepository
```

## Giả định / Câu hỏi mở

1. **Tách `TopicService`, `RegistrationService`, `AssignmentService` và `Repository`:** Trong mã nguồn hiện tại (`backend/app/api/routes/topics.py`), các hàm xử lý và truy vấn SQL đặt chung theo nhóm chức năng; sơ đồ tách rõ ranh giới `Controller` – `Service` – `Repository` (trong đó `AssignmentService` tái sử dụng `RegistrationService.admitStudent()` thay cho hàm dùng chung `_admit_student()`).
2. **Bản nháp nguyện vọng trên trình duyệt (`TopicsCatalogPage` / `topic-ui.js`):** Trước khi sinh viên bấm gửi (`PUT /api/registrations/me`), danh sách NV1–NV3 được lưu tạm ở `localStorage` phía trình duyệt để tránh giảng viên nhìn thấy các lựa chọn chưa hoàn tất.
3. **Phạm vi khoa khi sinh viên đăng ký vs. CNBM phân công (PB-09):** Sinh viên được chọn đề tài thuộc bất kỳ khoa nào; sau khi hết mốc đăng ký, mọi CNBM đều nhìn thấy toàn bộ sinh viên toàn trường chưa có đề tài nhưng chỉ phân công được vào đề tài đã duyệt và còn chỗ **của khoa mình** (không cần giảng viên đồng ý).
4. **Giới hạn khóa dòng trong môi trường kiểm thử:** Khi chạy MySQL thật, `findByIdForUpdate` / `findByStudentPeriodForUpdate` dùng `SELECT ... FOR UPDATE`; khi chạy unit test trên SQLite in-memory, mệnh đề `FOR UPDATE` được bỏ qua.
5. **Trạng thái Nháp (`DRAFT`) và `REVISION_REQUIRED` theo `PB-04`/`PB-05`:** Theo thống nhất mới của nhóm, vòng đời đề tài bổ sung trạng thái `DRAFT` (cho phép giảng viên lưu nháp trước khi gửi duyệt) và dùng tên trạng thái `REVISION_REQUIRED` (thay cho `REVISION_REQUESTED`), đồng thời áp dụng ràng buộc không xóa hoặc giảm `max_students` thấp hơn số SV đã được duyệt khi đề tài đã `APPROVED`. Khi triển khai đồng bộ với DB, cần cập nhật lại ENUM `topics.status` và `topic_reviews.decision` trong `01-schema.sql` cùng `topics.py` (hiện đang dùng `REVISION_REQUESTED` và tạo mới đi thẳng vào `PENDING_APPROVAL`).
