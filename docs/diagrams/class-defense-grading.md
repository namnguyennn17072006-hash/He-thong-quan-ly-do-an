# Class Diagram — Module Hội đồng bảo vệ, Lịch bảo vệ và Chấm điểm (Sprint 5: EP4 / S5.1–S5.3)

Tài liệu mô tả mô hình lớp thực thể (`defense_councils`, `council_members`, `defense_sessions`, `grade_rubrics`, `grades`, `faculties`, `topic_themes`, `rooms`, `thesis_projects`, `notifications`) và các module/lớp xử lý nghiệp vụ thực tế của Sprint 5: giáo vụ lập/gợi ý hội đồng bảo vệ và xếp lượt theo chủ đề/khoa (S5.1), chủ nhiệm khoa chốt lịch / mở lại hội đồng và sinh viên/giảng viên xem lịch bảo vệ (S5.1–S5.2), giảng viên chấm 3 đầu điểm, chủ tịch hội đồng chốt điểm và chủ nhiệm khoa mở khóa điểm (S5.3). Sơ đồ được tách thành 3 phần để giữ mỗi sơ đồ dưới 10 lớp/khối.

## 1. Sơ đồ lớp Thực thể (Entity / Domain Model)

```mermaid
classDiagram
  class DefenseCouncil {
    +id: bigint
    +period_id: bigint
    +code: string
    +name: string
    +room_id: bigint
    +start_at: datetime
    +end_at: datetime
    +status: CouncilStatus
    +created_by: bigint
    +approved_by: bigint?
    +approved_at: datetime?
    +created_at: datetime
    +updated_at: datetime
    +canEdit(roles) bool
    +canApprove(roles, isHead) bool
    +canReopen(roles, isHead, hasGrades) bool
    +canCancel(roles, hasGrades) bool
    +canFinalize(userId, complete) bool
    +canUnlock(roles, isHead) bool
  }

  class CouncilMember {
    +council_id: bigint
    +lecturer_id: bigint
    +role: CouncilRole
    +unique_role: string?
  }

  class DefenseSession {
    +id: bigint
    +council_id: bigint
    +project_id: bigint
    +reviewer_id: bigint
    +order_no: smallint
    +start_at: datetime
    +end_at: datetime
  }

  class ThesisProject {
    +id: bigint
    +topic_id: bigint
    +period_id: bigint
    +advisor_id: bigint
    +status: ProjectStatus
    +markDefended() void
    +revertToEligible() void
  }

  class TopicTheme {
    +id: bigint
    +code: string
    +name: string
    +faculty_id: bigint?
    +is_active: bool
  }

  class Faculty {
    +id: bigint
    +code: string
    +name: string
    +head_id: bigint?
  }

  class Room {
    +id: bigint
    +code: string
    +name: string
    +building: string?
    +capacity: int?
    +is_active: bool
  }

  class GradeRubric {
    +id: bigint
    +period_id: bigint
    +grader_role: GraderRole
    +name: string
    +weight: decimal
    +is_active: bool
  }

  class Grade {
    +id: bigint
    +project_id: bigint
    +student_id: bigint
    +rubric_id: bigint
    +grader_role: GraderRole
    +grader_id: bigint
    +total_score: decimal
    +comment: text?
    +status: GradeStatus
    +submitted_at: datetime?
    +approved_by: bigint?
    +approved_at: datetime?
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

  DefenseCouncil "1" *-- "3..5" CouncilMember : 1 Chủ tịch, 1 Thư ký, ≥1 Ủy viên
  DefenseCouncil "1" *-- "0..10" DefenseSession : các lượt bảo vệ
  Room "1" <-- "0..*" DefenseCouncil : tổ chức tại phòng
  DefenseSession "0..1" --> "1" ThesisProject : xếp lịch cho đồ án
  ThesisProject "0..*" ..> "1" TopicTheme : qua topics.theme_id
  TopicTheme "0..*" --> "0..1" Faculty : xác định khoa hội đồng (R4b)
  ThesisProject "1" <-- "0..*" Grade : phiếu điểm theo từng SV
  GradeRubric "1" <-- "0..*" Grade : barem của vai trò chấm
  DefenseCouncil ..> Notification : phát thông báo lịch & điểm
```

**Ghi chú ánh xạ thực thể ↔ mã nguồn & CSDL (`01-schema.sql`, `routes/defense.py`):**

| Thành phần trong sơ đồ | Vị trí & cài đặt thực tế |
|---|---|
| `CouncilStatus` | `ENUM('DRAFT','APPROVED','COMPLETED','CANCELLED')` trên `defense_councils.status` |
| `CouncilRole` & `unique_role` | `ENUM('CHAIR','SECRETARY','MEMBER')`; cột sinh `unique_role` kết hợp `uq_council_one_chair_one_secretary` đảm bảo mỗi hội đồng tối đa 1 Chủ tịch và 1 Thư ký |
| `DefenseCouncil.canEdit / canApprove / canReopen / canCancel / canFinalize / canUnlock` | Tính trong `_council_out()` (`backend/app/api/routes/defense.py`, dòng 219–242) và cập nhật `can_finalize = can_finalize and complete` trong `council_scores()` (dòng 1037) |
| Xác định khoa hội đồng (`R4b`) | `_council_faculty()` và `_require_head_of()` (`routes/defense.py`, dòng 192–216); lớp chặn cuối tại trigger `trg_defense_sessions_bi/bu` (`01-schema.sql`, dòng 739–751, 782–796) |
| `GraderRole` & `GradeStatus` | `ENUM('ADVISOR','REVIEWER','COUNCIL')` và `ENUM('DRAFT','SUBMITTED','APPROVED')` trên bảng `grades` (unique theo `(project_id, student_id, grader_role, grader_id)`) |
| Bảng mở rộng và view | `rubric_criteria`, `grade_details`, `grade_rubrics.weight` và view có trọng số `v_student_final_scores` dành cho mở rộng. API dùng `grades.total_score` và `grade_calculator.py` để tính điểm chính thức theo R17–R18. |

---

## 2. Sơ đồ module & lớp xử lý — Hội đồng bảo vệ & Lịch bảo vệ (S5.1, S5.2)

```mermaid
classDiagram
  class councils_js["frontend/js/pages/councils.js"] {
    <<module>>
    load() / render()
    openForm(council)
    suggest() / save()
    act(kind, council)
  }

  class defense_js["frontend/js/pages/defense.js"] {
    <<module>>
    load()
    studentView(item)
    lecturerView(items)
  }

  class defense_ui_js["frontend/js/defense-ui.js"] {
    <<module>>
    hm() / when()
    memberLine() / students()
    openScores(councilId, onChange)
  }

  class data_js["frontend/js/data.js"] {
    <<module>>
    GPM.data.councils: list/options/get/save/suggest/approve/reopen/cancel
    GPM.data.defense: mine()
  }

  class defense_py["backend/app/api/routes/defense.py"] {
    <<module>>
    councils_router: list/options/suggest/get/create/update/approve/reopen/cancel
    defense_router: GET /api/defense/me → my_defense()
    _lock_resources() / _validate() / _schedule()
    _require_head_of() / _notify_faculty_heads() / _notify_council()
  }

  class defense_schema["backend/app/schemas/defense.py"] {
    <<module>>
    CouncilSaveRequest
    CouncilSuggestRequest
    CouncilMemberIn
    CouncilSessionIn
  }

  class semester_repo["backend/app/repositories/semester_repository.py"] {
    <<repository>>
    SemesterRepository.get_current_period()
    SemesterRepository.get_period_milestones(period_id)
  }

  class event_bus["backend/app/core/events.py — DomainEventBus"] {
    <<singleton>>
    +_notify() → publish(COUNCIL_PENDING / DEFENSE_SCHEDULED / DEFENSE_CHANGED / DEFENSE_CANCELLED)
  }

  class MySQL["MySQL 8.4 (Tables + 5 Council Triggers)"] {
    <<database>>
    defense_councils, council_members, defense_sessions
    rooms, faculties, topic_themes, thesis_projects, notifications
    trg_council_members_bi/bu, trg_defense_sessions_bi/bu, trg_defense_councils_bu
  }

  councils_js --> defense_ui_js
  defense_js --> defense_ui_js
  councils_js --> data_js
  defense_js --> data_js
  data_js ..> defense_py : HTTP JSON
  defense_py --> defense_schema : Pydantic Validation
  defense_py --> semester_repo : đọc đợt & mốc DEFENSE
  defense_py --> event_bus : Observer (_notify)
  semester_repo --> MySQL
  event_bus --> MySQL : INSERT notifications
  defense_py --> MySQL : FOR UPDATE + CRUD
```

---

## 3. Sơ đồ module & lớp xử lý — Chấm 3 đầu điểm, Chốt điểm & Mở khóa điểm (S5.3)

```mermaid
classDiagram
  class grading_js["frontend/js/pages/grading.js"] {
    <<module>>
    load() / render() / renderPanel()
    renderChair()
    openGrade(x) / submit(send, btn)
  }

  class defense_ui_js["frontend/js/defense-ui.js"] {
    <<module>>
    openScores(councilId, onChange)
    scoresTable(data)
    finalize / unlock confirm dialogs
  }

  class defense_js["frontend/js/pages/defense.js"] {
    <<module>>
    studentView(item) — hiển thị 3 đầu điểm & final_score khi COMPLETED
  }

  class data_js["frontend/js/data.js"] {
    <<module>>
    GPM.data.grading: list() / save(body)
    GPM.data.councils: scores(id) / finalize(id) / unlock(id)
    GPM.data.defense: mine()
  }

  class defense_py["backend/app/api/routes/defense.py"] {
    <<module>>
    grading_router: GET /api/grading → my_grading()
    grading_router: PUT /api/grading → save_grade()
    councils_router: GET /api/councils/id/scores → council_scores()
    councils_router: POST /api/councils/id/finalize → finalize_council()
    councils_router: POST /api/councils/id/unlock → unlock_council()
    _grading_items() / _council_scores() / _rubric_id() / council_score_rows()
  }

  class calculator["backend/app/core/grade_calculator.py"] {
    <<module>>
    calculate_council_score()
    calculate_final_score()
    calculate_group_score()
  }

  class defense_schema["backend/app/schemas/defense.py"] {
    <<module>>
    GradeSaveRequest (score 0..10, max 2 decimals, submit bool)
  }

  class dependencies_py["backend/app/api/dependencies.py"] {
    <<module>>
    get_current_user(token) dict
    require_roles(*allowed_roles) Callable
  }

  class event_bus["backend/app/core/events.py — DomainEventBus"] {
    <<singleton>>
    +_notify() → publish(GRADE_PUBLISHED / GRADE_UNLOCKED)
  }

  class MySQL["MySQL 8.4 (Grades + Triggers)"] {
    <<database>>
    grades, grade_rubrics, defense_councils, thesis_projects, notifications
    trg_grades_bi/bu, trg_grade_details_bi/bu
  }

  grading_js --> defense_ui_js
  grading_js --> data_js
  defense_ui_js --> data_js
  defense_js --> data_js
  data_js ..> defense_py : HTTP JSON
  defense_py --> defense_schema : Pydantic Validation
  defense_py --> calculator : Decimal và ROUND_HALF_UP
  defense_py ..> dependencies_py : JWT & RBAC
  defense_py --> event_bus : Observer (_notify)
  event_bus --> MySQL : INSERT notifications
  defense_py --> MySQL : Đọc phiếu và cập nhật trạng thái
```
