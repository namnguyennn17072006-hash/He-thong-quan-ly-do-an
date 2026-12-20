# Component Diagram — Hệ thống Quản lý Đồ án

## 1. Bối cảnh và các yếu tố định hướng kiến trúc

Dựa trên đặc tả 38 use case thuộc 7 nhóm chức năng (Tài khoản & phân quyền, Học kỳ & đợt đồ án, Đề tài & đăng ký nguyện vọng 1–3, Tiến độ đồ án, Lịch họp, Hội đồng bảo vệ, Chấm điểm) và mô hình dữ liệu quan hệ, kiến trúc phần mềm cần giải quyết đồng thời bốn bài toán cốt lõi:

1. **Toàn vẹn giao dịch liên miền (ACID Multi-table Transactions):** Các nghiệp vụ then chốt tác động chéo nhiều thực thể trong cùng một giao dịch — chẳng hạn khi giảng viên chấp nhận một nguyện vọng cần khóa dòng đề tài, tạo nhóm đồ án, thêm thành viên, tự hủy các nguyện vọng còn lại của sinh viên và tự từ chối các hồ sơ chờ nếu đề tài vừa đủ chỗ; hoặc xếp lịch hội đồng cần kiểm tra xung đột giờ giảng viên và phản biện khác giảng viên hướng dẫn.
2. **Phân quyền chặt chẽ theo ngữ cảnh vai trò (RBAC):** Hệ thống có 5 vai trò (`STUDENT`, `LECTURER`, `HEAD_OF_DEPT`, `ACADEMIC_STAFF`, `ADMIN`), trong đó một người dùng có thể kiêm nhiệm nhiều vai trò (như giảng viên kiêm chủ nhiệm bộ môn), đòi hỏi lớp kiểm soát truy cập tập trung và nhất quán cho mọi thao tác.
3. **Tách biệt giao diện và nghiệp vụ, dễ chia việc song song:** Nhóm phát triển cần cấu trúc phân tách rõ giữa giao diện người dùng (UI/UX theo từng màn hình vai trò) và tầng xử lý nghiệp vụ/dữ liệu để phát triển độc lập, kiểm thử tự động API dễ dàng và không phụ thuộc chặt vào công cụ build phức tạp.
4. **Chi phí vận hành gọn nhẹ, dễ kiểm soát chất lượng:** Quy mô hệ thống phục vụ cấp khoa/trường nên cần triển khai đơn giản, phản hồi nhanh, hạn chế độ phức tạp vận hành phân tán nhưng vẫn giữ ranh giới module rõ ràng để mở rộng theo từng giai đoạn (Sprint).

## 2. Phân tích phương án và lựa chọn kiến trúc

| Phương án kiến trúc | Ưu điểm | Nhược điểm so với bài toán | Đánh giá |
|---|---|---|---|
| **Monolith render phía server (SSR Templates)** | Một khối duy nhất, ít thành phần triển khai | Ghép chặt HTML với logic nghiệp vụ, khó tách frontend/backend cho nhóm làm song song, khó viết unit test API thuần | Không tối ưu cho làm việc nhóm theo vai trò |
| **Microservices theo từng nhóm nghiệp vụ** | Tách biệt hoàn toàn từng miền, mở rộng độc lập từng dịch vụ | Phân mảnh giao dịch ACID giữa Đề tài – Đồ án – Hội đồng – Điểm (phải xử lý giao dịch phân tán), phát sinh chi phí API Gateway, đồng bộ dữ liệu và vận hành phức tạp | Quá tải so với quy mô và tiến độ dự án |
| **Modular Monolith phân tầng + Frontend tĩnh qua REST API** | Giao dịch ACID đơn giản trực tiếp trên một CSDL quan hệ; tách rạch ròi Frontend (`HTML/CSS/JS`) và Backend API (`FastAPI`); module hóa theo từng miền nghiệp vụ; không cần bước build frontend | Toàn bộ backend chạy trong một tiến trình duy nhất (một điểm mở rộng chung), cần giữ kỷ luật phân chia ranh giới module | **Phù hợp nhất — lựa chọn áp dụng** |

**Định hướng công nghệ dẫn xuất từ kiến trúc được chọn:**
- **Tầng trình diễn (Frontend):** Sử dụng **HTML5 + CSS3 + Vanilla JavaScript** theo mô hình đa trang kèm App Shell dùng chung, giao tiếp hoàn toàn qua JSON REST API và Bearer JWT; không dùng bundler/framework nặng để loại bỏ bước build và có thể phục vụ trực tiếp từ server ứng dụng.
- **Tầng ứng dụng (Backend):** Sử dụng **Python + FastAPI** (chạy trên **Uvicorn ASGI**) tổ chức thành **Modular Layered Monolith**: phân tách rõ Router theo miền nghiệp vụ, tầng xác thực/RBAC dùng chung (`PyJWT`, `bcrypt`), tầng kiểm tra hợp lệ (`Pydantic v2`) và tầng truy cập dữ liệu (`SQLAlchemy 2` + `PyMySQL`).
- **Tầng dữ liệu (Database):** Sử dụng **MySQL 8.4** làm nguồn chân lý duy nhất, kết hợp các ràng buộc toàn vẹn trực tiếp ở tầng CSDL (khóa ngoại ghép, `CHECK`, `UNIQUE` trên cột sinh, `TRIGGER` khóa dòng và `VIEW` tổng hợp).

## 3. Sơ đồ Component tổng thể

```mermaid
flowchart TB
  subgraph EXT["Hệ thống ngoài"]
    MAIL["«external»<br/>Dịch vụ Email"]
    MEET["«external»<br/>Google Meet / Microsoft Teams"]
  end

  subgraph FE["Frontend Web Client (HTML5 / CSS3 / Vanilla JS — Trình duyệt)"]
    direction TB
    FE_PAGES["«component»<br/>Nhóm trang nghiệp vụ theo vai trò<br/>(Tài khoản, Học kỳ, Đề tài & NV 1–3,<br/>Tiến độ, Lịch họp, Hội đồng, Điểm)"]
    FE_SHELL["«component»<br/>App Shell & Session Manager<br/>(layout.js, session.js, ui.js, data.js)"]
    FE_DRAFT["«component»<br/>Quản lý bản nháp nguyện vọng<br/>(topic-ui.js + localStorage)"]
    FE_PAGES --> FE_SHELL
    FE_PAGES --> FE_DRAFT
  end

  subgraph BE["Backend Modular Monolith (Python / FastAPI trên Uvicorn)"]
    direction TB
    STATIC["«component»<br/>Static File Server<br/>(Mount / phục vụ Frontend)"]
    ROUTER["«component»<br/>API Router & Health<br/>(/api/*, /api/v1/*, /health)"]

    subgraph DOM["Các Module nghiệp vụ (Domain Routers & Services)"]
      M_AUTH["«component»<br/>Auth & Users<br/>(auth.py, users.py)"]
      M_SEM["«component»<br/>Semesters & Archive<br/>(semesters.py)"]
      M_TOP["«component»<br/>Topics, Registrations<br/>& Assignments (topics.py)"]
      M_NOTI["«component»<br/>Announcements<br/>(announcements.py)"]
      M_EXEC["«component»<br/>Progress, Meetings,<br/>Defense & Grading"]
    end

    subgraph CORE["Lớp dùng chung & Kiểm soát (Cross-cutting & Validation)"]
      GUARD["«component»<br/>Auth & RBAC Guard<br/>(dependencies.py, security.py)"]
      SCHEMA["«component»<br/>Pydantic Schemas<br/>(app/schemas/*)"]
      CFG["«component»<br/>App Config<br/>(config.py)"]
    end

    DAL["«component»<br/>Database Session & Pool<br/>(SQLAlchemy / PyMySQL — session.py)"]

    ROUTER --> M_AUTH & M_SEM & M_TOP & M_NOTI & M_EXEC
    M_AUTH & M_SEM & M_TOP & M_NOTI & M_EXEC --> GUARD
    M_AUTH & M_SEM & M_TOP & M_NOTI & M_EXEC --> SCHEMA
    M_AUTH & M_SEM & M_TOP & M_NOTI & M_EXEC --> DAL
    GUARD --> DAL
    GUARD --> CFG
    DAL --> CFG
  end

  subgraph DB["Database Layer (MySQL 8.4)"]
    direction TB
    DB_SCHEMA["«database»<br/>6 nhóm bảng nghiệp vụ & RBAC<br/>(users, semesters, topics, topic_registrations,<br/>thesis_projects, progress_reports, meeting_slots,<br/>defense_councils, grades, notifications...)"]
    DB_LOGIC["«component»<br/>Ràng buộc, Trigger & View<br/>(UNIQUE/CHECK, trg_topic_reg_bi/bu,<br/>trg_council_members_bi, trg_defense_sessions_bi,<br/>v_topic_availability, v_student_final_scores)"]
    DB_SCHEMA --- DB_LOGIC
  end

  FE_PAGES -.->|"HTTP GET (tải HTML/CSS/JS)"| STATIC
  FE_SHELL -->|"REST API (JSON + Bearer JWT)"| ROUTER
  DAL -->|"TCP / SQLAlchemy + PyMySQL<br/>(ACID Transactions)"| DB_SCHEMA
  M_AUTH -.->|"Gửi mật khẩu mặc định (import/tạo TK)"| MAIL
  M_EXEC -.->|"Tạo & lưu link họp online"| MEET

  classDef comp fill:#E3F2FD,stroke:#1E88E5,color:#000
  classDef core fill:#FFF3E0,stroke:#EF6C00,color:#000
  classDef db fill:#E8F5E9,stroke:#43A047,color:#000
  classDef ext fill:#ECEFF1,stroke:#546E7A,stroke-dasharray: 4 3,color:#000
  class FE_PAGES,FE_SHELL,FE_DRAFT,STATIC,ROUTER,M_AUTH,M_SEM,M_TOP,M_NOTI,M_EXEC comp
  class GUARD,SCHEMA,CFG,DAL core
  class DB_SCHEMA,DB_LOGIC db
  class MAIL,MEET ext
```

## 4. Chi tiết phân rã thành phần bên trong Frontend & Backend

Để đảm bảo khả năng bảo trì và chia việc độc lập giữa các giai đoạn phát triển, các thành phần giao diện và xử lý phía máy chủ được tổ chức theo cấu trúc phụ thuộc một chiều như sau:

```mermaid
flowchart LR
  subgraph FE_MOD["Cấu trúc Frontend (frontend/)"]
    CSS["css/main.css + pages/*.css<br/>(Design tokens & giao diện)"]
    HTML["Trang HTML theo vai trò<br/>(login, dashboard, topics, registration,<br/>my-topics, topic-review, review-registrations,<br/>assign, semesters, archive, users, profile...)"]
    JS_CORE["Lõi dùng chung (js/)<br/>icons.js · ui.js · session.js · layout.js · data.js"]
    JS_PAGE["Controller từng trang<br/>(js/pages/*.js + topic-ui.js + login.js)"]
    JS_MOCK["Chế độ xem thử<br/>(mock.js — ?preview=ROLE)"]

    HTML --> CSS
    HTML --> JS_CORE
    HTML --> JS_PAGE
    JS_PAGE --> JS_CORE
    JS_CORE -.->|"Khi bật ?preview="| JS_MOCK
  end

  subgraph BE_MOD["Luồng xử lý một Request trong Backend (backend/app/)"]
    REQ["HTTP Request (/api/...)"] --> DEP_AUTH["get_current_user()<br/>Giải mã JWT + nạp vai trò từ DB"]
    DEP_AUTH --> DEP_ROLE["require_roles(...)<br/>Kiểm tra quyền theo vai trò"]
    DEP_ROLE --> VAL["Pydantic Validator<br/>Kiểm tra kiểu dữ liệu & quy tắc đầu vào"]
    VAL --> HANDLER["Route / Service Handler<br/>Thực thi nghiệp vụ + khóa dòng FOR UPDATE"]
    HANDLER --> TX["SQLAlchemy Session<br/>Commit / Rollback transaction"]
  end

  JS_CORE -->|"fetch() + Authorization: Bearer"| REQ

  classDef fe fill:#E3F2FD,stroke:#1E88E5,color:#000
  classDef be fill:#E8F5E9,stroke:#43A047,color:#000
  classDef mock fill:#ECEFF1,stroke:#546E7A,stroke-dasharray: 4 3,color:#000
  class CSS,HTML,JS_CORE,JS_PAGE fe
  class REQ,DEP_AUTH,DEP_ROLE,VAL,HANDLER,TX be
  class JS_MOCK mock
```

## 5. Đặc tả trách nhiệm và giao tiếp giữa các Component

| Thành phần | Trách nhiệm chính | Giao diện cung cấp / phụ thuộc |
|---|---|---|
| **App Shell & Session (`layout.js`, `session.js`)** | Lưu phiên đăng nhập (JWT), chuyển đổi vai trò hoạt động khi người dùng có nhiều vai trò, dựng sidebar/topbar theo quyền, chuẩn hóa gọi API và xử lý lỗi HTTP | Giao tiếp với `API Router (/api/*)` qua `fetch` và Bearer Token; hỗ trợ chế độ xem thử cục bộ qua `mock.js` |
| **Quản lý bản nháp (`topic-ui.js`)** | Lưu danh sách đề tài chọn tạm theo thứ tự NV1–NV3 trên `localStorage` của trình duyệt trước khi sinh viên bấm gửi chính thức | Cung cấp dữ liệu cho `topics.html`, `registration.html` và cảnh báo chưa gửi trên `dashboard.html` |
| **Static File Server (`main.py`)** | Gắn trực tiếp thư mục `frontend/` tại đường dẫn gốc `/` để trình duyệt tải HTML/CSS/JS cùng nguồn (same-origin) với API | Phụ thuộc hệ thống tệp cục bộ `frontend/`; phục vụ trên cùng cổng HTTP với `API Router` |
| **Auth & RBAC Guard (`security.py`, `dependencies.py`)** | Băm và kiểm tra mật khẩu bằng `bcrypt`, ký/giải mã JWT (`PyJWT`), nạp danh sách vai trò từ `users` + `user_roles`, chặn truy cập trái phép (`401`/`403`) | Được tiêm (`Depends`) vào mọi endpoint cần xác thực/phân quyền trong các Domain Module |
| **Auth & Users Module (`auth.py`, `users.py`)** | Đăng nhập (khóa tạm 15 phút sau 3 lần sai), đổi mật khẩu lần đầu, CRUD tài khoản, mở khóa, import hàng loạt SV/GV kèm báo lỗi từng dòng | Đọc/ghi `users`, `user_roles`, `student_profiles`, `lecturer_profiles`, `user_import_batches`, `user_import_errors` |
| **Semesters & Archive Module (`semesters.py`)** | Quản lý học kỳ, đợt đồ án, 4 mốc thời gian không chồng lấn; tra cứu lưu trữ đề tài/đồ án các học kỳ (ẩn điểm tổng kết đối với tài khoản chỉ có vai trò `STUDENT`) | Đọc/ghi `semesters`, `thesis_periods`, `period_milestones`; đọc `topics`, `thesis_projects`, `defense_councils`, `grades` qua `council_score_rows` |
| **Topics, Registrations & Assignments Module (`topics.py`)** | Đề xuất/chỉnh sửa/duyệt đề tài; lưu nguyện vọng 1–3; xét duyệt theo quy tắc *NV trên được xét trước* (trong mốc đăng ký); CNBM phân công SV chưa có đề tài sau mốc đăng ký; ghi nhận thông báo | Đọc/ghi `topics`, `topic_reviews`, `topic_registrations`, `thesis_projects`, `thesis_project_members`, `notifications`; dựa vào `trg_topic_reg_bi/bu` |
| **Announcements Module (`announcements.py`)** | Cung cấp danh sách thông báo sự kiện cá nhân cho màn hình Tổng quan | Đọc bảng `notifications` theo `user_id` |
| **Progress, Meetings, Defense & Grading Modules** | Quản lý mốc tiến độ, giao/cập nhật task, nộp & duyệt báo cáo theo phiên bản, mở/đặt slot lịch họp, lập/chốt hội đồng bảo vệ và chấm điểm theo barem | Đọc/ghi `project_milestones`, `tasks`, `progress_reports`, `report_attachments`, `meeting_slots`, `defense_councils`, `council_members`, `defense_sessions`, `grades`, `grade_details`; tích hợp Google Meet/Teams |
| **Database Session & Pool (`session.py`)** | Khởi tạo `SQLAlchemy` Engine (`pool_pre_ping=True`) qua `PyMySQL`, quản lý vòng đời `Session` cho từng request | Kết nối tới `MySQL 8.4` theo chuỗi `DATABASE_URL` từ `config.py` |
| **Database Layer (`MySQL 8.4`)** | Lưu trữ bền vững toàn bộ dữ liệu và thực thi lớp bảo vệ cuối qua ràng buộc (`UNIQUE`, `CHECK`, FK ghép), `TRIGGER` và `VIEW` | Phục vụ truy vấn giao dịch ACID từ `Database Session & Pool` |
