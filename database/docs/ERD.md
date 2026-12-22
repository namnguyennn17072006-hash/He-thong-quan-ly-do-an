# ERD - Hệ thống quản lý đồ án tốt nghiệp

Ảnh ERD theo ký pháp Crow’s Foot, chia theo module: [`erd.svg`](erd.svg). Bội số quan hệ được xác định từ khóa ngoại, tính nullable và khóa duy nhất trong schema.

Sơ đồ Mermaid dưới đây chỉ liệt kê các cột khóa (PK/FK/UK) nhưng **đầy đủ mọi quan hệ**, kể cả khóa ngoại kiểm toán trỏ về `users`
(`created_by`, `decided_by`, `approved_by`, `reviewed_by`...). GitHub/GitLab/VS Code (Markdown Preview Mermaid) tự vẽ.
CSDL hiện tại có **34 bảng**, gồm các phần bổ sung Sprint 5: `faculties`, `topic_themes` và `topics.theme_id`. Ảnh tổng quan cũng tập trung vào các cột khóa; mở định nghĩa schema để xem các cột còn lại.

**Quan hệ khoa–chủ đề–đề tài:** `topic_themes.faculty_id` xác định khoa của chủ đề; `topics.theme_id` nối đề tài với chủ đề. Một hội đồng không có khóa ngoại trực tiếp tới khoa: khoa của hội đồng được suy ra từ chủ đề của các đề tài trong hội đồng. Trigger `trg_defense_sessions_bi/bu` chặn xếp đồ án khác khoa hoặc đồ án chưa có khoa vào cùng hội đồng.

```mermaid
erDiagram
  council_members {
    bigint council_id PK, FK
    bigint lecturer_id PK, FK
  }
  defense_councils {
    bigint id PK
    bigint period_id FK
    bigint room_id FK
    bigint created_by FK
    bigint approved_by FK
  }
  defense_sessions {
    bigint id PK
    bigint council_id FK
    bigint project_id FK
    bigint reviewer_id FK
  }
  faculties {
    bigint id PK
    varchar code UK
    bigint head_id FK
  }
  departments {
    bigint id PK
    varchar code UK
  }
  grade_details {
    bigint grade_id PK, FK
    bigint criterion_id PK, FK
  }
  grade_rubrics {
    bigint id PK
    bigint period_id FK
  }
  grades {
    bigint id PK
    bigint project_id FK
    bigint student_id FK
    bigint rubric_id FK
    enum grader_role FK
    bigint grader_id FK
    bigint approved_by FK
  }
  lecturer_profiles {
    bigint user_id PK, FK
    varchar lecturer_code UK
    bigint department_id FK
  }
  meeting_slots {
    bigint id PK
    bigint lecturer_id FK
    bigint room_id FK
    bigint project_id FK
    bigint booked_by FK
  }
  notifications {
    bigint id PK
    bigint user_id FK
  }
  period_milestones {
    bigint id PK
    bigint period_id FK
  }
  progress_reports {
    bigint id PK
    bigint project_id FK
    bigint milestone_id FK
    bigint submitted_by FK
    bigint reviewed_by FK
  }
  project_milestones {
    bigint id PK
    bigint project_id FK
    bigint created_by FK
  }
  report_attachments {
    bigint id PK
    bigint report_id FK
  }
  resources {
    smallint id PK
    varchar code UK
  }
  role_permissions {
    smallint role_id PK, FK
    smallint resource_id PK, FK
  }
  roles {
    smallint id PK
    varchar code UK
  }
  rooms {
    bigint id PK
    varchar code UK
  }
  rubric_criteria {
    bigint id PK
    bigint rubric_id FK
  }
  semesters {
    bigint id PK
    varchar code UK
    tinyint current_key UK
  }
  student_profiles {
    bigint user_id PK, FK
    varchar student_code UK
    bigint department_id FK
  }
  tasks {
    bigint id PK
    bigint project_id FK
    bigint milestone_id FK
    bigint assignee_id FK
    bigint created_by FK
  }
  thesis_periods {
    bigint id PK
    bigint semester_id FK
  }
  thesis_project_members {
    bigint project_id PK, FK
    bigint student_id PK, FK
    bigint period_id FK
  }
  thesis_projects {
    bigint id PK
    bigint topic_id FK
    bigint period_id FK
    bigint advisor_id FK
  }
  topic_registrations {
    bigint id PK
    bigint topic_id FK
    bigint period_id FK, UK "Cùng pending_rank_key tạo khóa duy nhất theo đợt"
    bigint student_id FK
    bigint decided_by FK
    varchar pending_rank_key UK
    varchar pending_topic_key UK
  }
  topic_reviews {
    bigint id PK
    bigint topic_id FK
    bigint reviewer_id FK
  }
  topics {
    bigint id PK
    bigint period_id FK
    bigint department_id FK
    bigint lecturer_id FK
    bigint theme_id FK
  }
  topic_themes {
    bigint id PK
    varchar code UK
    bigint faculty_id FK
  }
  user_import_batches {
    bigint id PK
    bigint imported_by FK
  }
  user_import_errors {
    bigint id PK
    bigint batch_id FK
  }
  user_roles {
    bigint user_id PK, FK
    smallint role_id PK, FK
  }
  users {
    bigint id PK
    varchar email UK
    varchar staff_code UK
  }
  defense_councils ||--o{ council_members : "council_id"
  lecturer_profiles ||--o{ council_members : "lecturer_id"
  users o|--o{ defense_councils : "approved_by"
  users ||--o{ defense_councils : "created_by"
  thesis_periods ||--o{ defense_councils : "period_id"
  rooms ||--o{ defense_councils : "room_id"
  defense_councils ||--o{ defense_sessions : "council_id"
  thesis_projects ||--o| defense_sessions : "project_id"
  lecturer_profiles ||--o{ defense_sessions : "reviewer_id"
  users o|--o{ faculties : "head_id"
  faculties o|--o{ topic_themes : "faculty_id"
  rubric_criteria ||--o{ grade_details : "criterion_id"
  grades ||--o{ grade_details : "grade_id"
  thesis_periods ||--o{ grade_rubrics : "period_id"
  users o|--o{ grades : "approved_by"
  lecturer_profiles ||--o{ grades : "grader_id"
  thesis_project_members ||--o{ grades : "project_id+student_id"
  grade_rubrics ||--o{ grades : "rubric_id+grader_role"
  departments ||--o{ lecturer_profiles : "department_id"
  users ||--o| lecturer_profiles : "user_id"
  thesis_project_members o|--o{ meeting_slots : "project_id+booked_by"
  lecturer_profiles ||--o{ meeting_slots : "lecturer_id"
  thesis_projects o|--o{ meeting_slots : "project_id+lecturer_id"
  rooms o|--o{ meeting_slots : "room_id"
  users ||--o{ notifications : "user_id"
  thesis_periods ||--o{ period_milestones : "period_id"
  project_milestones o|--o{ progress_reports : "milestone_id+project_id"
  thesis_projects ||--o{ progress_reports : "project_id"
  users o|--o{ progress_reports : "reviewed_by"
  thesis_project_members ||--o{ progress_reports : "project_id+submitted_by"
  users ||--o{ project_milestones : "created_by"
  thesis_projects ||--o{ project_milestones : "project_id"
  progress_reports ||--o{ report_attachments : "report_id"
  resources ||--o{ role_permissions : "resource_id"
  roles ||--o{ role_permissions : "role_id"
  grade_rubrics ||--o{ rubric_criteria : "rubric_id"
  departments ||--o{ student_profiles : "department_id"
  users ||--o| student_profiles : "user_id"
  thesis_project_members o|--o{ tasks : "project_id+assignee_id"
  users ||--o{ tasks : "created_by"
  project_milestones o|--o{ tasks : "milestone_id+project_id"
  thesis_projects ||--o{ tasks : "project_id"
  semesters ||--o{ thesis_periods : "semester_id"
  thesis_projects ||--o{ thesis_project_members : "project_id+period_id"
  student_profiles ||--o{ thesis_project_members : "student_id"
  lecturer_profiles ||--o{ thesis_projects : "advisor_id"
  topics ||--o| thesis_projects : "topic_id+period_id"
  users o|--o{ topic_registrations : "decided_by"
  student_profiles ||--o{ topic_registrations : "student_id"
  topics ||--o{ topic_registrations : "topic_id, period_id"
  users ||--o{ topic_reviews : "reviewer_id"
  topics ||--o{ topic_reviews : "topic_id"
  departments ||--o{ topics : "department_id"
  lecturer_profiles ||--o{ topics : "lecturer_id"
  topic_themes o|--o{ topics : "theme_id"
  thesis_periods ||--o{ topics : "period_id"
  users ||--o{ user_import_batches : "imported_by"
  user_import_batches ||--o{ user_import_errors : "batch_id"
  roles ||--o{ user_roles : "role_id"
  users ||--o{ user_roles : "user_id"
```
