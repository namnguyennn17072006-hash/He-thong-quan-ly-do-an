# Class Diagram — Module Đề tài, Đăng ký nguyện vọng 1–3 và Phân công (Sprint 3: EP2 & PB-09)

Tài liệu mô tả mô hình lớp thực thể (`topics`, `topic_reviews`, `topic_registrations`, `thesis_projects`, `thesis_project_members`) và các lớp xử lý nghiệp vụ cho Sprint 3: giảng viên đề xuất/sửa/xóa đề tài (US2.1), Chủ nhiệm bộ môn duyệt đề tài (US2.2), sinh viên đăng ký 1–3 nguyện vọng và giảng viên xét duyệt theo quy tắc *NV trên xét trước* (US2.3), cùng nghiệp vụ Chủ nhiệm bộ môn phân công sinh viên chưa có đề tài sau mốc đăng ký (PB-09). Sơ đồ được tách thành 3 phần (Thực thể, Quản lý Đề tài, Đăng ký & Phân công) để giữ mỗi sơ đồ dưới 10 lớp.

## 1. Sơ đồ lớp Thực thể (Entity / Domain Model)

`Topic.theme_id` có thể trống trong dữ liệu lịch sử. `TopicSaveRequest` yêu cầu mã chủ đề nguyên dương khi tạo hoặc sửa. Khi lưu và khi phê duyệt, `_check_theme` yêu cầu chủ đề đang hoạt động và liên kết với một khoa tồn tại.

```mermaid
classDiagram
  class Topic {
    +id: bigint
    +period_id: bigint
    +department_id: bigint
    +lecturer_id: bigint
    +theme_id: bigint?
    +title: string
    +description: string
    +required_skills: string?
    +max_students: int
    +status: TopicStatus
    +created_at: datetime
    +updated_at: datetime
    +isApproved() bool
    +isEditableByLecturer() bool
    +isDeletableByLecturer() bool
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
    +period_id: bigint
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
  Department "1" <-- "0..*" Topic : thuộc bộ môn
  Topic "1" *-- "0..*" TopicReview : lịch sử duyệt
  Topic "1" -- "0..*" TopicRegistration : nhận đăng ký
  StudentProfile "1" -- "0..*" TopicRegistration : gửi tối đa 3 NV
  Topic "1" -- "0..1" ThesisProject : hình thành đồ án
  ThesisProject "1" *-- "1..*" ThesisProjectMember : gồm thành viên
  StudentProfile "1" -- "0..*" ThesisProjectMember : 1 đồ án mỗi đợt
  PeriodMilestone "0..*" ..> Topic : kiểm soát mốc đề xuất/ĐK
```

**Phương thức trong sơ đồ ↔ vị trí trong code.** Backend không có lớp thực thể (dùng SQL trực tiếp, không dùng ORM); các phương thức dưới đây là quy tắc nghiệp vụ có thật, được cài bằng điều kiện / câu SQL ở vị trí ghi bên phải.

| Phương thức | Vị trí trong code |
|---|---|
| `Topic.isApproved()` | `status == "APPROVED"` trong `save_my_registrations()`, `decide_registration()`, `assign_student()` (`routes/topics.py`) |
| `Topic.isEditableByLecturer()` | hằng `EDITABLE_BY_LECTURER` = `PENDING_APPROVAL`, `REVISION_REQUESTED`; dùng trong `update_topic()` |
| `Topic.isDeletableByLecturer()` | hằng `DELETABLE_BY_LECTURER` + kiểm tra chưa có `topic_registrations`; dùng trong `delete_topic()` |
| `Topic.hasAvailableSlots(approvedCount)` | `is_full = approved_count >= max_students` (`_topic_dict()`), `approved >= max_students` → 409 trong `decide_registration()`, `assign_student()` |
| `TopicReview.requiresNote()` | `TopicReviewRequest.validate_note()` (`schemas/topic.py`) + CHECK `chk_topic_reviews_note` (`01-schema.sql`) |
| `TopicRegistration.isPending()` | `status != "PENDING"` → 409 trong `decide_registration()` |
| `TopicRegistration.canCancel()` | `status == "PENDING"` + mốc đăng ký đang mở trong `cancel_registration()` |
| `TopicRegistration.markApproved(...)` | `UPDATE topic_registrations SET status = 'APPROVED'` trong `decide_registration()`; `INSERT ... 'APPROVED'` trong `assign_student()` |
| `TopicRegistration.markRejected(...)` | `UPDATE ... 'REJECTED'` trong `decide_registration()` và `_admit_student()` (đề tài vừa đủ người) |
| `TopicRegistration.markCancelled(...)` | `UPDATE ... 'CANCELLED'` trong `cancel_registration()` và `_admit_student()` (tự huỷ NV khác) |
| `ThesisProject.addMember(studentId)` | `INSERT INTO thesis_project_members` trong `_admit_student()` |
| `PeriodMilestone.isOpen(now)` | `_require_open(window, label)` (`routes/topics.py`) |

## 2. Sơ đồ module xử lý — Đề xuất và Duyệt Đề tài (US2.1, US2.2)

Mỗi khối là **một file thật** trong mã nguồn (`<<module>>`), liệt kê các hàm chính đúng tên trong code. Toàn bộ nghiệp vụ đề tài, nguyện vọng và phân công nằm trong **một file** `backend/app/api/routes/topics.py` (3 router: `topics_router`, `registrations_router`, `assignments_router`); không có tầng Service/Repository riêng, các hàm tự chạy SQL qua `db.execute(text(...))`.

```mermaid
classDiagram
  class my_topics_js["frontend/js/pages/my-topics.js"] {
    <<module>>
    load()
    render()
    canEdit(t) bool
    openForm(topic)
    remove(topic)
  }

  class topic_review_js["frontend/js/pages/topic-review.js"] {
    <<module>>
    load()
    render()
    decide(decision, topic)
  }

  class data_js["frontend/js/data.js"] {
    <<module>>
    GPM.data.topics.mine()
    GPM.data.topics.review()
    GPM.data.topics.save(id, body)
    GPM.data.topics.remove(id)
    GPM.data.topics.decide(id, body)
  }

  class topics_router["topics.py — topics_router"] {
    <<module>>
    GET /api/topics → list_catalog(user)
    GET /api/topics/mine → list_my_topics(user)
    GET /api/topics/review → list_department_topics(user)
    POST /api/topics → create_topic(payload, user)
    PUT /api/topics/id → update_topic(topic_id, payload, user)
    DELETE /api/topics/id → delete_topic(topic_id, user)
    POST /api/topics/id/review → review_topic(topic_id, payload, user)
  }

  class topics_helpers["topics.py — hàm nội bộ dùng chung"] {
    <<module>>
    _current_period(db) dict
    _require_open(window, label)
    _lecturer_department(db, user_id) int
    _own_topic_for_update(db, topic_id, user) dict
    _notify(db, user_id, type, title, body, ref_type, ref_id)
    _notify_heads(db, dept, lecturer, topic_id, title, resubmitted)
    _get_topic(db, topic_id) dict
    _writing(db)
  }

  class dependencies_py["backend/app/api/dependencies.py"] {
    <<module>>
    get_current_user(token) dict
    require_roles(*allowed_roles) Callable
  }

  class MySQL {
    <<database>>
    topics, topic_reviews
    period_milestones, lecturer_profiles
    notifications
  }

  my_topics_js --> data_js
  topic_review_js --> data_js
  data_js ..> topics_router : HTTP JSON
  topics_router --> topics_helpers
  topics_router ..> dependencies_py : require_roles("LECTURER" / "HEAD_OF_DEPT")
  topics_router --> MySQL : SQL trực tiếp
  topics_helpers --> MySQL : SQL trực tiếp
```

## 3. Sơ đồ module xử lý — Đăng ký Nguyện vọng 1–3 và Phân công (US2.3, PB-09)

```mermaid
classDiagram
  class topics_js["frontend/js/pages/topics.js"] {
    <<module>>
    load()
    onAction(e)
    persist(message)
    render()
  }

  class pref_draft["frontend/js/topic-ui.js — GPM.prefDraft"] {
    <<module>>
    load(email, periodId)
    save(email, periodId, list, submitted)
    clear(email, periodId)
    current(email, periodId, submitted)
  }

  class registration_js["frontend/js/pages/registration.js"] {
    <<module>>
    load()
    saveDraft()
    discardDraft()
    save(e)
    render()
  }

  class review_registrations_js["frontend/js/pages/review-registrations.js"] {
    <<module>>
    load()
    accept(btn, item)
    reject(item)
    render()
  }

  class assign_js["frontend/js/pages/assign.js"] {
    <<module>>
    load()
    openAssign(student)
    renderList()
  }

  class data_js["frontend/js/data.js"] {
    <<module>>
    GPM.data.registrations.mine() / save() / cancel()
    GPM.data.registrations.incoming() / decide()
    GPM.data.assignments.overview() / assign()
  }

  class registrations_router["topics.py — registrations_router"] {
    <<module>>
    GET /api/registrations/me → my_registrations(user)
    PUT /api/registrations/me → save_my_registrations(payload, user)
    POST /api/registrations/id/cancel → cancel_registration(registration_id, user)
    GET /api/registrations/incoming → incoming_registrations(user)
    POST /api/registrations/id/decision → decide_registration(registration_id, payload, user)
  }

  class assignments_router["topics.py — assignments_router"] {
    <<module>>
    GET /api/assignments → assignment_overview(user)
    POST /api/assignments → assign_student(payload, user)
  }

  class topics_helpers["topics.py — hàm nội bộ dùng chung"] {
    <<module>>
    _current_period(db) dict
    _require_student_profile(db, user_id)
    _my_registration_state(db, student_id, period) dict
    _rank_rule_active(period) bool
    _admit_student(...)
    _assignment_overview(db, user) dict
    _already_assigned_message(db, student_id, period_id) str
    _notify(db, user_id, ...)
  }

  class MySQL {
    <<database>>
    topic_registrations, topics
    thesis_projects, thesis_project_members
    notifications
  }

  topics_js --> pref_draft : bản nháp NV (localStorage)
  registration_js --> pref_draft
  topics_js --> data_js
  registration_js --> data_js
  review_registrations_js --> data_js
  assign_js --> data_js
  data_js ..> registrations_router : HTTP JSON
  data_js ..> assignments_router : HTTP JSON
  registrations_router --> topics_helpers
  assignments_router --> topics_helpers : dùng chung _admit_student
  registrations_router --> MySQL : SQL trực tiếp
  assignments_router --> MySQL : SQL trực tiếp
```

## Giả định / Câu hỏi mở

1. **Một file `topics.py` cho cả Sprint 3:** Đề tài, nguyện vọng và phân công nằm chung trong `backend/app/api/routes/topics.py` với 3 router (`topics_router`, `registrations_router`, `assignments_router`); không có tầng Service/Repository, các hàm tự chạy SQL. Hàm `_admit_student()` được cả `decide_registration()` (GV nhận SV) và `assign_student()` (CNBM phân công) dùng chung để tạo/ghép `thesis_projects` và `thesis_project_members`.
2. **Bản nháp nguyện vọng trên trình duyệt (`topics.js`, `registration.js` qua `GPM.prefDraft` trong `topic-ui.js`):** Trước khi sinh viên bấm gửi (`PUT /api/registrations/me`), danh sách NV1–NV3 được lưu tạm ở `localStorage` phía trình duyệt để tránh giảng viên nhìn thấy các lựa chọn chưa hoàn tất.
3. **Phạm vi bộ môn khi sinh viên đăng ký vs. CNBM phân công (PB-09):** Sinh viên được chọn đề tài thuộc bất kỳ bộ môn nào; sau khi hết mốc đăng ký, mọi CNBM đều nhìn thấy toàn bộ sinh viên toàn trường chưa có đề tài nhưng chỉ phân công được vào đề tài đã duyệt và còn chỗ **của bộ môn mình** (không cần giảng viên đồng ý).
4. **Giới hạn khóa dòng trong môi trường kiểm thử:** Khi chạy MySQL thật, hàm `_lock(db)` thêm `FOR UPDATE` vào các câu `SELECT` đọc đề tài/nguyện vọng trước khi ghi; khi chạy unit test trên SQLite in-memory, `_lock(db)` trả chuỗi rỗng nên mệnh đề `FOR UPDATE` được bỏ qua.
5. **Trạng thái đề tài theo CSDL:** `Topic.status` dùng đúng ENUM `topics.status` trong `01-schema.sql` (`PENDING_APPROVAL`, `APPROVED`, `REJECTED`, `REVISION_REQUESTED`, `CLOSED`). Theo chốt Sprint 3 (Q6, Q12), không có trạng thái Nháp (`DRAFT`): đề tài tạo mới vào thẳng `PENDING_APPROVAL`; GV chỉ sửa được đề tài `PENDING_APPROVAL` / `REVISION_REQUESTED` (`isEditableByLecturer`) và chỉ xóa được đề tài chưa duyệt, chưa có SV đăng ký (`isDeletableByLecturer`).
