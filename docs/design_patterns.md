# Báo cáo Áp dụng Mẫu Thiết kế (Design Patterns) — Mục 10 Checklist

> **Đầu mục quản lý dự án (10 — Design Pattern):** Tài liệu tổng hợp, chỉ rõ vị trí tệp tin/dòng mã nguồn và kiểm chứng tự động cho **5 mẫu thiết kế** (`Singleton`, `MVC Architecture`, `Repository`, `Strategy`, `Observer`) đã áp dụng thực tế trong dự án **Hệ thống Quản lý Đồ án Tốt nghiệp** (FastAPI + SQLAlchemy 2 + MySQL 8.4 + HTML/CSS/Vanilla JS).

---

## 1. Bảng Tóm tắt Điền vào Mục 10 của File Excel Checklist

| STT / Hạng mục | Số lượng áp dụng | Hoàn thành | Tỷ lệ | Tóm tắt triển khai (cột *Ghi chú*) | Vị trí mã nguồn chính (cột *Link sản phẩm*) |
|---|:-:|:-:|:-:|---|---|
| **10.1 Singleton** | **7** thể hiện | **7** | **100%** | 2 lớp Singleton thread-safe tường minh (`DomainEventBus.get_instance()`, `AttachmentValidationContext.get_instance()`) + 4 module-level Singleton backend (`settings`, `engine`/`SessionLocal`, `app`, `oauth2_scheme`) + 1 namespace Singleton frontend (`window.GPM`). | `backend/app/core/events.py`; `backend/app/core/strategies/attachment_validation.py`; `backend/app/core/config.py`; `backend/app/db/session.py`; `backend/app/main.py`; `backend/app/api/dependencies.py`; `frontend/js/session.js` |
| **10.2 MVC Architecture** | **1** kiến trúc tổng thể | **1** | **100%** | Kiến trúc phân tầng Modular Layered MVC rõ rệt: **Model** (MySQL 34 bảng + Pydantic Schemas + Repositories) — **Controller** (9 module Router FastAPI cho 86 API + RBAC 6 vai trò + Strategies + Event Bus) — **View** (19 trang HTML5 chức năng + CSS Design System + controller JS `frontend/js/pages/*.js` + cổng dữ liệu `data.js`). | `docs/diagrams/component-diagram.md`; `backend/app/api/routes/`; `backend/app/schemas/`; `backend/app/repositories/`; `frontend/*.html`; `frontend/js/` |
| **10.3 Repository** | **6** lớp *(1 Base + 5 Domain)* | **6** | **100%** | Lớp nền `BaseRepository` (đóng gói `Session`, expanding `IN`, khóa dòng `FOR UPDATE` tự thích nghi MySQL/SQLite) cùng 5 Repository miền (`UserRepository`, `SemesterRepository`, `TopicRepository`, `ProjectRepository`, `NotificationRepository`) được gọi trực tiếp từ cả 9 module route (kể cả `defense.py` Sprint 5) và `dependencies.py`. | `backend/app/repositories/base.py`; `user_repository.py`; `semester_repository.py`; `topic_repository.py`; `project_repository.py`; `notification_repository.py` |
| **10.4 Strategy** | **5** nhóm chiến lược *(3 BE + 2 FE)* | **5** | **100%** | **Backend (3):** (1) Kiểm tra nội dung tệp đính kèm (`PdfValidationStrategy`, `DocxValidationStrategy`); (2) Sinh hạn mốc tiến độ hàng loạt (`WeeklyMilestoneStrategy`, `MonthlyMilestoneStrategy`); (3) Tổng hợp tiến độ theo vai trò (`Student/Lecturer/ManagerProgressSummaryStrategy`). **Frontend (2):** (4) Chuyển nguồn dữ liệu API thật / `?preview=` (`data.js` + `mock.js`); (5) Tìm kiếm tiếng Việt không dấu & xếp hạng trọng số (`topics.js`, `topic-ui.js`). | `backend/app/core/strategies/attachment_validation.py`; `milestone_schedule.py`; `progress_summary.py`; `frontend/js/data.js`; `frontend/js/pages/topics.js` |
| **10.5 Observer** | **1** Event Bus + **2** Observers | **1** | **100%** | `DomainEventBus` (Subject) phát `DomainEvent` từ mọi nghiệp vụ Sprint 3–5 (đề tài, đăng ký, tiến độ, báo cáo, lịch họp, hội đồng & chấm điểm) tới `DatabaseNotificationObserver` (ghi `notifications` qua `NotificationRepository` trong cùng giao dịch ACID) và `AuditLogObserver` (ghi log có cấu trúc). Dễ mở rộng thêm `EmailNotificationObserver` không cần sửa route. | `backend/app/core/events.py`; `backend/app/api/routes/topics.py` (`_notify`); `backend/app/api/routes/projects.py` (`_notify_members`); `backend/app/api/routes/meetings.py`; `backend/app/api/routes/defense.py` |

---

## 2. Sơ đồ Tổng quan Phối hợp các Mẫu Thiết kế

```mermaid
flowchart LR
  subgraph VIEW["View (Frontend — HTML5 / CSS3 / Vanilla JS)"]
    UI["19 Trang HTML + js/pages/*.js"]
    DATA["GPM.data (Strategy: API thật / ?preview=mock)"]
    UI --> DATA
  end

  subgraph CTRL["Controller & Domain Services (Backend FastAPI)"]
    ROUTE["API Routers (auth, users, semesters, topics,<br/>projects, meetings, progress, defense, announcements)"]
    STRAT["Strategy Layer<br/>• AttachmentValidationContext (Singleton)<br/>• MilestoneScheduleStrategy<br/>• ProgressSummaryStrategy"]
    BUS["DomainEventBus (Singleton + Observer Subject)"]
    OBS1["DatabaseNotificationObserver"]
    OBS2["AuditLogObserver"]

    ROUTE --> STRAT
    ROUTE --> BUS
    BUS --> OBS1
    BUS --> OBS2
  end

  subgraph MODEL["Model & Data Access Layer"]
    REPO["Repositories (BaseRepository + 5 Domain Repos)<br/>User · Semester · Topic · Project · Notification"]
    CFG["Singletons: settings · engine · SessionLocal"]
    DB[("MySQL 8.4<br/>34 bảng · 2 view · 11 trigger")]

    ROUTE --> REPO
    STRAT --> REPO
    OBS1 --> REPO
    REPO --> CFG
    CFG --> DB
  end

  DATA -->|"HTTP REST + Bearer JWT"| ROUTE
```

---

## 3. Phân tích Chi tiết Từng Mẫu Thiết kế

### 3.1 Singleton Pattern

**Bài toán giải quyết:** Các tài nguyên dùng chung toàn tiến trình (cấu hình môi trường, connection pool tới MySQL, bộ định tuyến sự kiện, bảng đăng ký validator tệp) cần tồn tại **duy nhất một thể hiện** để tránh rò rỉ kết nối, sai lệch cấu hình hoặc nhân bản danh sách đăng ký Observer/Strategy.

| Thành phần | Vị trí tệp & dòng mã | Cách cài đặt | Vai trò trong hệ thống |
|---|---|---|---|
| `DomainEventBus` (`event_bus`) | `backend/app/core/events.py` (`L65-L102`) | Double-checked locking với `threading.Lock` + `get_instance()` | Quản lý duy nhất 1 danh sách Observer lắng nghe sự kiện nghiệp vụ toàn ứng dụng. |
| `AttachmentValidationContext` (`attachment_validator`) | `backend/app/core/strategies/attachment_validation.py` (`L59-L115`) | Double-checked locking với `threading.Lock` + `get_instance()` | Bảng đăng ký duy nhất các chiến lược kiểm tra định dạng tệp (`.pdf`, `.docx`). |
| `settings = Settings()` | `backend/app/core/config.py` (`L5-L25`) | Module-level Singleton (`pydantic-settings`) | Nạp và kiểm tra biến môi trường `.env` một lần duy nhất (kể cả ràng buộc bảo mật `production`). |
| `engine`, `SessionLocal` | `backend/app/db/session.py` (`L8-L9`) | Module-level Singleton (`SQLAlchemy`) | Quản lý duy nhất 1 Connection Pool (`pool_pre_ping=True`) tới MySQL 8.4. |
| `app = FastAPI(...)` | `backend/app/main.py` (`L21-L61`) | Module-level ASGI Singleton | Thể hiện ứng dụng trung tâm gắn toàn bộ router `/api/*` và static frontend. |
| `oauth2_scheme` | `backend/app/api/dependencies.py` (`L12`) | Module-level Singleton | Cấu hình duy nhất luồng Bearer Token OAuth2 cho toàn bộ dependency RBAC. |
| `window.GPM` | `frontend/js/session.js` (`L9`), `data.js` (`L8`), `topic-ui.js` (`L6`) | Global Namespace Singleton trên trình duyệt | Gom nhất quán trạng thái phiên đăng nhập, hàm gọi API, dữ liệu và tiện ích UI dùng chung. |

---

### 3.2 MVC Architecture *(Modular Layered Architecture)*

Hệ thống tách bạch rõ trách nhiệm giữa 3 tầng theo mô hình **MVC phân tầng kết hợp REST API**:

- **Model (Tầng Dữ liệu & Miền nghiệp vụ):**
  - Lược đồ quan hệ chuẩn hóa 34 bảng (gồm 32 bảng nền + `topic_themes` + `faculties`), 2 view, 11 trigger tại `database/db/init/01-schema.sql`.
  - Hợp đồng dữ liệu & kiểm tra hợp lệ đầu vào/đầu ra bằng Pydantic v2 tại `backend/app/schemas/` (`auth.py`, `user.py`, `semester.py`, `topic.py`, `project.py`, `meeting.py`, `progress.py`, `defense.py`, `announcement.py`).
  - Tầng truy xuất dữ liệu đóng gói tại `backend/app/repositories/`.
- **Controller (Tầng Điều phối Request & Nghiệp vụ):**
  - 9 module FastAPI Router tại `backend/app/api/routes/` xử lý 86 REST endpoints, tách theo miền nghiệp vụ (`auth`, `users`, `semesters`, `topics`, `projects`, `meetings`, `progress`, `defense`, `announcements`).
  - Lớp bảo vệ tập trung `get_current_user` & `require_roles(...)` (6 vai trò gồm cả `HEAD_OF_FACULTY` — Chủ nhiệm khoa) tại `backend/app/api/dependencies.py`.
  - Các chiến lược nghiệp vụ tại `backend/app/core/strategies/` và điều phối sự kiện tại `backend/app/core/events.py`.
- **View (Tầng Trình diễn Frontend):**
  - 19 trang HTML5 chức năng (`frontend/*.html`) + Design System CSS tách token (`frontend/css/variables.css`, `components/`, `pages/`).
  - Các controller màn hình (`frontend/js/pages/*.js`) không gọi `fetch` trực tiếp mà đi qua lớp cổng dữ liệu `frontend/js/data.js` và App Shell `frontend/js/layout.js`.

---

### 3.3 Repository Pattern

**Bài toán giải quyết:** Trước đây các câu lệnh SQL thuần (`sqlalchemy.text(...)`) nằm lặp lại ở nhiều file route (ví dụ truy vấn đợt hiện tại lặp ở `semesters.py`, `topics.py`, `projects.py`, `progress.py`; truy vấn hồ sơ giảng viên/khoa lặp ở `topics.py`, `projects.py`, `meetings.py`). Áp dụng **Repository Pattern** gom toàn bộ truy vấn theo từng thực thể gốc (Aggregate), giảm trùng lặp mã và giúp dễ bảo trì, dễ test độc lập.

| Lớp Repository | Vị trí tệp | Các phương thức chính | Các module đang sử dụng |
|---|---|---|---|
| `BaseRepository` | `backend/app/repositories/base.py` | `lock_clause()` *(tự sinh `FOR UPDATE` trên MySQL, rỗng trên SQLite)*, `fetch_one`, `fetch_all`, `fetch_scalar`, `fetch_scalars`, `execute` *(tự xử lý `expanding=True` cho `IN :ids`)* | Lớp cha cho cả 5 Domain Repository |
| `UserRepository` | `backend/app/repositories/user_repository.py` | `get_auth_user_by_email`, `get_by_id`, `get_password_hash`, `get_role_codes`, `get_role_map`, `increment_failed_login` *(cộng nguyên tử chống race condition)*, `record_successful_login`, `update_password`, `get_lecturer_department_id`, `has_lecturer_profile`, `has_student_profile`, `list_users_with_roles` | `dependencies.py`, `routes/auth.py`, `routes/users.py`, `routes/topics.py`, `routes/projects.py`, `routes/meetings.py` |
| `SemesterRepository` | `backend/app/repositories/semester_repository.py` | `get_periods_by_semester_ids`, `list_semesters`, `get_current_period`, `get_period_by_id`, `get_period_milestones`, `get_milestone_by_type` | `routes/semesters.py`, `routes/topics.py`, `routes/projects.py`, `routes/progress.py`, `routes/defense.py` |
| `TopicRepository` | `backend/app/repositories/topic_repository.py` | `fetch_topics` *(gồm cả `topic_themes`)*, `fetch_reviews_by_topic_ids` | `routes/topics.py` |
| `ProjectRepository` | `backend/app/repositories/project_repository.py` | `get_project_by_id(lock=...)`, `get_members_by_project_ids`, `get_member_ids`, `is_member`, `get_active_projects_for_student`, `get_room_by_id` | `routes/projects.py`, `routes/meetings.py` |
| `NotificationRepository` | `backend/app/repositories/notification_repository.py` | `create`, `list_for_user`, `get_by_id_for_user`, `mark_read`, `mark_all_read`, `resolve_project_ids` *(chống N+1 query)* | `routes/announcements.py`, `core/events.py` (`DatabaseNotificationObserver`) |

---

### 3.4 Strategy Pattern

**Bài toán giải quyết:** Loại bỏ các khối rẽ nhánh `if / elif` dài và cứng nhắc cho các thuật toán có thể thay đổi hoặc mở rộng trong tương lai (tuân thủ nguyên lý **Open/Closed Principle — OCP**).

```mermaid
classDiagram
  class AttachmentValidatorStrategy {
    <<abstract>>
    +extension: str
    +expected_mime: str
    +validate_content(data: bytes)
  }
  class PdfValidationStrategy {
    +validate_content(data: bytes)
  }
  class DocxValidationStrategy {
    +validate_content(data: bytes)
  }
  class AttachmentValidationContext {
    -strategies: dict
    +get_instance()
    +register(strategy)
    +validate(file_name, mime, data)
  }
  AttachmentValidatorStrategy <|-- PdfValidationStrategy
  AttachmentValidatorStrategy <|-- DocxValidationStrategy
  AttachmentValidationContext o-- AttachmentValidatorStrategy

  class MilestoneScheduleStrategy {
    <<abstract>>
    +default_prefix: str
    +period_label: str
    +compute_due_date(start_date, offset)
  }
  class WeeklyMilestoneStrategy
  class MonthlyMilestoneStrategy
  MilestoneScheduleStrategy <|-- WeeklyMilestoneStrategy
  MilestoneScheduleStrategy <|-- MonthlyMilestoneStrategy

  class ProgressSummaryStrategy {
    <<abstract>>
    +role_view: str
    +build_summary(db, user, period, final_window, now)
  }
  class StudentProgressSummaryStrategy
  class LecturerProgressSummaryStrategy
  class ManagerProgressSummaryStrategy
  ProgressSummaryStrategy <|-- StudentProgressSummaryStrategy
  ProgressSummaryStrategy <|-- LecturerProgressSummaryStrategy
  ProgressSummaryStrategy <|-- ManagerProgressSummaryStrategy
```

| Nhóm Strategy | Giao diện & Các chiến lược cụ thể | Vị trí cài đặt | Nơi gọi thực tế |
|---|---|---|---|
| **1. Kiểm tra nội dung thực tệp đính kèm** | `AttachmentValidatorStrategy` → `PdfValidationStrategy` (magic bytes `%PDF-`), `DocxValidationStrategy` (cấu trúc ZIP OOXML `[Content_Types].xml` + `word/`) | `backend/app/core/strategies/attachment_validation.py` | `validate_attachment_file_bytes()` tại `backend/app/schemas/project.py` (dùng cho cả JSON base64 và multipart upload trong `routes/projects.py`) |
| **2. Sinh hạn mốc tiến độ hàng loạt** | `MilestoneScheduleStrategy` → `WeeklyMilestoneStrategy` (+7 ngày), `MonthlyMilestoneStrategy` (tăng tháng giữ ngày cuối tháng hợp lệ) | `backend/app/core/strategies/milestone_schedule.py` | `bulk_create_milestones()` tại `backend/app/api/routes/projects.py` |
| **3. Tổng hợp tiến độ Dashboard theo vai trò** | `ProgressSummaryStrategy` → `StudentProgressSummaryStrategy`, `LecturerProgressSummaryStrategy`, `ManagerProgressSummaryStrategy` | `backend/app/core/strategies/progress_summary.py` | `GET /api/progress/summary` tại `backend/app/api/routes/progress.py` |
| **4. Chuyển đổi nguồn dữ liệu Frontend (API / Preview)** | Chuyển động giữa `GPM.api(...)` (dữ liệu thật) và `GPM.mock` (chế độ xem thử `?preview=ROLE`) | `frontend/js/data.js`, `frontend/js/mock.js` | Toàn bộ 15 file `frontend/js/pages/*.js` |
| **5. Tìm kiếm & xếp hạng đề tài tiếng Việt** | Chuẩn hóa không dấu + chấm điểm trọng số (tên đề tài > tên GV > kỹ năng > mô tả) | `frontend/js/pages/topics.js`, `frontend/js/topic-ui.js` | Thanh tìm kiếm & lọc tại `frontend/topics.html` |

---

### 3.5 Observer Pattern

**Bài toán giải quyết:** Hơn 25 thao tác nghiệp vụ xuyên suốt Sprint 3–5 (đề xuất/duyệt đề tài, nhận/từ chối nguyện vọng, phân công đề tài, tạo mốc, giao/sửa/hoàn thành công việc, nộp/duyệt báo cáo, đặt/hủy lịch họp 1-1, chốt/mở lại hội đồng bảo vệ, chốt/mở khóa điểm) đều cần thông báo tới người liên quan. Thay vì gắn chặt câu lệnh `INSERT INTO notifications` vào từng route, các route chỉ phát một **`DomainEvent`** vào **`DomainEventBus`**.

- **Thành phần cài đặt (`backend/app/core/events.py`):**
  - `DomainEvent` (`L14-L24`): đối tượng sự kiện bất biến (`@dataclass(frozen=True)`) mang thông tin `event_type`, `recipient_ids`, `title`, `body`, `ref_type`, `ref_id`, `occurred_at`.
  - `DomainEventObserver` (`L27-L34`): giao diện Observer trừu tượng gồm `supports(event)` và `handle(event, db)`.
  - `DatabaseNotificationObserver` (`L37-L49`): ghi thông báo chuông nội bộ vào bảng `notifications` thông qua `NotificationRepository`.
  - `AuditLogObserver` (`L52-L62`): ghi nhật ký sự kiện có cấu trúc (`app.domain_events`) phục vụ giám sát/truy vết.
  - `DomainEventBus` (`L65-L102`): Subject (kiêm Singleton) hỗ trợ `subscribe()`, `unsubscribe()`, `publish()`.
- **Điểm mạnh về toàn vẹn giao dịch (ACID):** `DomainEventBus.publish(event, db)` chạy đồng bộ trong **cùng phiên `Session` SQLAlchemy** của khối `with _writing(db):` tại `routes/topics.py` (`_notify`), `routes/projects.py` (`_notify_members`), `routes/meetings.py` và `routes/defense.py`. Do đó, nếu giao dịch chính gặp lỗi trigger/ràng buộc và `db.rollback()`, thông báo cũng tự động rollback — tuyệt đối không phát sinh "thông báo ma".
- **Khả năng mở rộng:** Khi bổ sung kênh gửi Email SMTP hoặc webhook Microsoft Teams ở giai đoạn sau, chỉ cần tạo thêm một lớp `EmailNotificationObserver(DomainEventObserver)` và gọi `event_bus.subscribe(...)` mà không phải sửa bất kỳ route nghiệp vụ nào.

---

## 4. Bằng chứng Kiểm thử Tự động

Bộ kiểm thử chuyên biệt cho 5 mẫu thiết kế được đặt tại `backend/tests/test_design_patterns.py` (5 test case), chạy cùng toàn bộ bộ kiểm thử hồi quy của dự án:

```bash
cd backend
.venv/Scripts/python.exe -m unittest discover -s tests -v
```

| Bộ kiểm thử | Số test | Nội dung kiểm chứng chính | Kết quả |
|---|:-:|---|:-:|
| `backend/tests/test_api.py` | 5 | Auth, RBAC, CRUD Users, Import Excel/CSV, Học kỳ/Đợt/Lưu trữ, Thông báo (đã tích hợp `UserRepository`, `SemesterRepository`, `NotificationRepository`) | **5/5 PASS** |
| `backend/tests/test_sprint3.py` | 6 | Đề tài, Nguyện vọng 1–3, Xét duyệt & Phân công (đã tích hợp `TopicRepository`, `DomainEventBus` Observer) | **6/6 PASS** |
| `backend/tests/test_sprint4.py` | 6 | Tiến độ, Mốc hàng loạt, Task, Báo cáo PDF/DOCX, Lịch họp 1-1, Progress Summary (đã tích hợp `ProjectRepository`, 3 Backend Strategies, Observer) | **6/6 PASS** |
| `backend/tests/test_sprint5.py` | 8 | Hội đồng bảo vệ, Chủ nhiệm khoa (`HEAD_OF_FACULTY`), Chấm điểm 3 vai trò, Chốt/mở khóa điểm, Chủ đề đề tài (đã tích hợp `SemesterRepository`, `TopicRepository`, `DomainEventBus` Observer) | **8/8 PASS** |
| `backend/tests/test_design_patterns.py` | 5 | Kiểm chứng trực tiếp Singleton identity, Repository encapsulation, Strategy đa hình & mở rộng OCP, Observer subscribe/publish & **atomic rollback** | **5/5 PASS** |
| **TỔNG CỘNG** | **30** | **Toàn bộ hệ thống (Sprint 2–5 + Design Patterns)** *(chưa tính 18/18 MySQL Integration Tests)* | **30/30 PASS (100%)** |

---

## 5. Gợi ý Trả lời nhanh khi Bảo vệ Vấn đáp

1. **Hỏi: *Tại sao `Observer` trong dự án chạy đồng bộ trong cùng transaction mà không chạy bất đồng bộ (background queue)?***
   - **Trả lời:** Vì các thao tác nghiệp vụ (nhận nguyện vọng, đặt lịch họp, nộp báo cáo) sử dụng MySQL triggers & khóa dòng `FOR UPDATE` có thể bị rollback nếu xảy ra xung đột đồng thời. Chạy `DatabaseNotificationObserver` trong cùng SQLAlchemy `Session` đảm bảo tính nguyên tử ACID (không gửi thông báo khi giao dịch bị hủy) — đã được chứng minh trực tiếp trong `test_observer_pattern_atomic_notification_and_custom_subscriber`.
2. **Hỏi: *Nếu sau này trường muốn cho sinh viên nộp thêm slide `.pptx` hoặc thêm vai trò chấm điểm mới thì `Strategy` giúp gì?***
   - **Trả lời:** Chỉ cần viết thêm một class mới kế thừa `AttachmentValidatorStrategy` (ví dụ `PptxValidationStrategy`) và gọi `attachment_validator.register(PptxValidationStrategy())`, không cần sửa hàm kiểm tra chung hay route upload báo cáo — đúng nguyên lý Open/Closed (OCP). Tương tự, có thể gắn thêm `GradingCalculationStrategy` cho Sprint 5 (tính điểm 3 vai trò `ADVISOR` / `REVIEWER` / `COUNCIL`).
3. **Hỏi: *`Repository` có bị phụ thuộc cứng vào MySQL không, vì sao unit test vẫn chạy được trên SQLite?***
   - **Trả lời:** `BaseRepository.lock_clause()` tự phát hiện dialect (`mysql` → `" FOR UPDATE"`, `sqlite` → `""`) và `_prepare()` tự gắn `bindparam(..., expanding=True)` cho mệnh đề `IN`, nên toàn bộ 5 Repository chạy đồng nhất trên cả MySQL 8.4 thật lẫn SQLite in-memory trong unit test.
