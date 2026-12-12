# Sprint Backlogs — Tổng hợp Kế hoạch & Hạng mục từng Sprint (Sprint 1 – Sprint 5)

> **Đầu mục quản lý dự án (3):** Tài liệu tổng hợp chi tiết **Sprint Backlog** của toàn bộ 5 Sprint trong dự án **Hệ thống Quản lý Đồ án Tốt nghiệp**, liên kết trực tiếp với [`product_backlog.md`](product_backlog.md), [`user_stories.md`](user_stories.md), [`sprint3_bao_cao_cong_viec.md`](sprint3_bao_cao_cong_viec.md) và [`sprint4_backlog.md`](sprint4_backlog.md).

---

## Tổng quan 5 Sprint

| Sprint | Chủ đề | Nhánh / PR chính | Phạm vi PBI | Số Task | Điểm (SP) | Trạng thái |
|---|---|---|---|:-:|:-:|:-:|
| **Sprint 1** | Khởi tạo, Phân tích Yêu cầu & Thiết kế Nền tảng | `main`, `database-v1`, PR #2 | Nền tảng dự án | 7 | 21 | **Hoàn thành (100%)** |
| **Sprint 2** | Xác thực, Quản lý Tài khoản, Học kỳ & Lưu trữ | `feature/backend`, `feature/frontend-index`, PR #1, PR #4 | PB-01, PB-02, PB-03, PB-10 *(p1)*, PB-11, PB-12 | 7 | 26 | **Hoàn thành (100%)** |
| **Sprint 3** | Đề xuất, Duyệt, Đăng ký Nguyện vọng 1–3 & Phân công | `feature/sprint-3`, PR #3, PR #4 | PB-04, PB-05, PB-06, PB-07, PB-08, PB-09, PB-10 *(p2)* | 7 | 36 | **Hoàn thành (100%)** |
| **Sprint 4** | Theo dõi Tiến độ, Báo cáo Phiên bản & Lịch họp 1-1 | `feature/sprint-4`, `feature/sprint-4-backend`, PR #5, PR #8 | PB-13, PB-14, PB-15, PB-16, PB-17 | 16 *(4 nhóm)* | 44 | **Hoàn thành (100%)** |
| **Sprint 5** | Tổ chức Hội đồng Bảo vệ & Chấm điểm Tổng kết | `feature/sprint-5` *(dự kiến)* | PB-18, PB-19, PB-20 | 9 *(3 nhóm)* | 31 | **Kế hoạch *(đã xong DB & sơ đồ)*** |

---

## Sprint 1 — Khởi tạo, Phân tích Yêu cầu & Thiết kế Nền tảng

### Mục tiêu Sprint 1
Thiết lập bộ khung quy trình làm việc nhóm (GitHub Flow, PR review), đặc tả yêu cầu nghiệp vụ, ma trận phân quyền RBAC, thiết kế cơ sở dữ liệu toàn diện cho cả 5 Sprint và dựng prototype kiểm chứng kiến trúc FastAPI + HTML/CSS/JS + MySQL.

### Danh sách công việc (Sprint 1 Backlog)

| Mã Task | Hạng mục công việc | Phân hệ | Điểm | Sản phẩm bàn giao thực tế | Trạng thái |
|---|---|---|:-:|---|---|
| **S1.1** | Phân tích tác nhân (5 vai trò), luồng nghiệp vụ chính (User Flows) và ma trận phân quyền RBAC | Docs | 3 | `docs/Dac_ta_Yeu_cau_Sprint1_v2.xlsx` | **Done** |
| **S1.2** | Xây dựng Product Backlog ban đầu & User Stories v1 | Docs | 3 | `docs/product_backlog.md` (commit `89940cd`, `eaffe48`) | **Done** |
| **S1.3** | Thiết kế sơ đồ Use Case và Activity Diagram sơ bộ cho toàn hệ thống | Diagram | 3 | Commit `7f7221d` → chuẩn hóa tại `docs/diagrams/use-case-diagram.md`, `activity-diagram.md` | **Done** |
| **S1.4** | Thiết kế cơ sở dữ liệu MySQL 8.4 đầy đủ (32 bảng, 2 view, 11 trigger), seed tham chiếu/demo & vẽ ERD | Database | 5 | `database/db/init/01-schema.sql`, `02-seed-reference.sql`, `03-seed-demo.sql`, `database/docs/ERD.md`, `erd.png`, `erd.svg` | **Done** |
| **S1.5** | Thiết lập cấu trúc repo (`backend/`, `frontend/`, `database/`, `docs/`) & dựng prototype demo FastAPI + HTML | Core | 3 | Commit `16850ce`, `fadca09`, `7fcbc00` | **Done** |
| **S1.6** | Ban hành quy chuẩn Git, đặt tên nhánh, commit, checklist mở & review Pull Request | Docs | 2 | `docs/quy_chuan_git.md` (PR #2 — `049498d`) | **Done** |
| **S1.7** | Đóng gói Docker Compose cho Database (`mysql:8.4` + Adminer) | DevOps | 2 | `database/docker-compose.yml` | **Done** |

**Tổng kết Sprint 1:** **7 / 7 task hoàn thành (100%) — 21 / 21 SP.**

---

## Sprint 2 — Xác thực, Tài khoản RBAC, Học kỳ & Lưu trữ

### Mục tiêu Sprint 2
Hoàn thiện nền tảng xác thực bảo mật JWT/RBAC đa vai trò, quản trị tài khoản và nhập hàng loạt Excel/CSV, quản lý học kỳ/đợt đồ án với 4 mốc thời gian, kho lưu trữ học kỳ cũ chỉ đọc, khung ứng dụng Dashboard theo vai trò và chạy toàn stack bằng 1 lệnh Docker Compose.

### Danh sách công việc (Sprint 2 Backlog)

| Mã Task | PBI / US | Nội dung công việc | Phân hệ | Điểm | Sản phẩm bàn giao thực tế | Trạng thái |
|---|---|---|---|:-:|---|---|
| **S2.1** | PB-01 / US-1.1, US-1.2, US-1.3 | Đăng nhập email `.edu`, khóa 15 phút sau 3 lần sai, JWT + `require_roles`, hồ sơ cá nhân, đổi mật khẩu bắt buộc lần đầu, chuyển đổi đa vai trò trên topbar | BE + FE | 5 | `backend/app/api/routes/auth.py`, `app/core/security.py`, `app/api/dependencies.py`; `frontend/login.html`, `profile.html`, `js/session.js`, `js/layout.js` | **Done** |
| **S2.2** | PB-02, PB-11 / US-1.4, US-1.5 | CRUD tài khoản, gán nhiều vai trò, đặt lại mật khẩu, mở khóa, vô hiệu hóa/kích hoạt; quy trình 3 bước import Excel/CSV báo lỗi từng dòng & tải file lỗi | BE + FE | 8 | `backend/app/api/routes/users.py`; `frontend/users.html`, `users-import.html`, `js/pages/users.js`, `users-import.js` | **Done** |
| **S2.3** | PB-03 / US-2.1, US-2.2 | Quản lý học kỳ (duy nhất 1 học kỳ hiện tại), đợt đồ án và 4 mốc thời gian không chồng chéo, nằm trong khoảng ngày học kỳ | BE + FE | 5 | `backend/app/api/routes/semesters.py`; `frontend/semesters.html`, `js/pages/semesters.js` | **Done** |
| **S2.4** | PB-12 / US-2.3 | Trang Lưu trữ học kỳ cũ chỉ đọc (timeline, tab đề tài & đồ án, tìm kiếm không dấu, ẩn `final_score` với Sinh viên) | BE + FE | 3 | `GET /api/semesters/{id}/archive`; `frontend/archive.html`, `js/pages/archive.js` | **Done** |
| **S2.5** | PB-10 *(p1)* / US-4.1, US-4.2 | Khung giao diện App Shell (Design System `variables.css`, `styleguide.html`), chế độ xem thử `?preview=`, Dashboard cơ bản & danh sách thông báo `GET /api/announcements` | BE + FE | 3 | `backend/app/api/routes/announcements.py`; `frontend/dashboard.html`, `styleguide.html`, `js/mock.js`, `js/data.js` | **Done** |
| **S2.6** | — | Đóng gói chạy 1 lệnh `docker compose up -d --build` + script `run-demo.sh` + bộ 5 unit test Sprint 2 (`test_api.py`) + sửa lỗi `BUG-S2-01` | DevOps + Test | 2 | `docker-compose.yml`, `backend/Dockerfile`, `run-demo.sh`, `backend/tests/test_api.py`, commit `4140ba6` | **Done** |
| **S2.7** | — | Hoàn thiện sơ đồ UML cho Sprint 2 (Class Diagram, Sequence Diagram Login/Import/Semester, Component & Deployment Diagram) | Diagram | *(nằm trong PR #4)* | `docs/diagrams/class-auth-users.md`, `class-semester-period.md`, `sequence-login-rbac.md`, `sequence-import-users.md`, `sequence-manage-semester-period.md`, `component-diagram.md`, `deployment-diagram.md` | **Done** |

**Tổng kết Sprint 2:** **7 / 7 task hoàn thành (100%) — 26 / 26 SP.** Merge vào `main` qua PR #1 (`d883d6b`) và PR #4 (`88f805f`). Unit test: **5/5 đạt**.

---

## Sprint 3 — Quản lý Đề tài, Nguyện vọng 1–3 & Phân công Sinh viên

> **Thời gian kế hoạch:** 24/11 – 07/12/2026 · **Báo cáo chi tiết:** [`sprint3_bao_cao_cong_viec.md`](sprint3_bao_cao_cong_viec.md) · **Luồng & Kiểm thử:** [`sprint3_luong_hoat_dong_va_kiem_thu.md`](sprint3_luong_hoat_dong_va_kiem_thu.md)

### Mục tiêu Sprint 3
Số hóa trọn vẹn quy trình đề tài của học kỳ hiện tại: giảng viên đề xuất & sửa đề tài, CNBM duyệt theo khoa, sinh viên tra cứu xếp hạng & đăng ký 1–3 nguyện vọng theo thứ tự ưu tiên, giảng viên xét duyệt công bằng theo quy tắc *NV trên xét trước*, và CNBM phân công sinh viên toàn trường chưa có đề tài sau mốc đăng ký.

### Danh sách công việc (Sprint 3 Backlog)

| Mã Task | PBI / US | Nội dung công việc | Phân hệ | Điểm | Sản phẩm bàn giao thực tế | Trạng thái |
|---|---|---|---|:-:|---|---|
| **S3.1** | PB-04, PB-05, PB-06 / US-3.1, US-3.2 | Giảng viên đề xuất, sửa, xóa, gửi lại đề tài cần chỉnh sửa; CNBM xem & duyệt/yêu cầu sửa/từ chối đề tài thuộc khoa kèm lịch sử duyệt và thông báo | BE + FE | 10 | `backend/app/api/routes/topics.py` (`topics_router`); `frontend/my-topics.html`, `topic-review.html` | **Done** |
| **S3.2** | PB-07, PB-08 / US-3.3, US-3.4 | Danh mục đề tài nhóm theo GV, tìm kiếm xếp hạng không dấu + tô sáng từ khớp; giỏ nháp nguyện vọng (`localStorage`); xem lại, ghi chú ≤ 250 ký tự, gửi & hủy 1–3 nguyện vọng | BE + FE | 10 | `topics_router`, `registrations_router`; `frontend/topics.html`, `registration.html`, `js/topic-ui.js` | **Done** |
| **S3.3** | PB-09 / US-3.5 | Giảng viên xét duyệt nguyện vọng theo quy tắc **NV trên xét trước** (hết mốc đăng ký mở khóa); khóa dòng `FOR UPDATE`; nhận → tạo đồ án, tự hủy NV khác của SV, tự từ chối NV chờ khi đề tài đủ chỗ | BE + FE | 6 | `registrations_router` (`/incoming`, `/decision`); `frontend/review-registrations.html` | **Done** |
| **S3.4** | PB-09 *(bổ sung)* / US-3.6 | CNBM phân công sinh viên toàn trường chưa có đề tài vào đề tài còn chỗ của khoa mình sau mốc đăng ký (xử lý trùng giữa 2 CNBM trả `409`); Giáo vụ chỉ xem để đôn đốc | BE + FE | 5 | `assignments_router` (`/assignments`); `frontend/assign.html` | **Done** |
| **S3.5** | PB-10 *(p2)* / US-4.1 | Kết nối khối trọng tâm trang Tổng quan với dữ liệu thật Sprint 3 cho Sinh viên, Giảng viên và CNBM + nhắc bản nháp nguyện vọng chưa gửi | FE | 2 | `frontend/js/pages/dashboard.js`, `js/data.js` | **Done** |
| **S3.6** | — | Viết lại dữ liệu demo thực tế (`03-seed-demo.sql`: 7 GV, 2 CNBM, 20 SV, 26 đề tài, 25 NV), viết 6 unit test (`test_sprint3.py`), kiểm thử MySQL thật & jsdom (13 trang) | DB + Test | 3 | `database/db/init/03-seed-demo.sql`, `backend/tests/test_sprint3.py`, `docs/sprint3_*.md` | **Done** |
| **S3.7** | — | Hoàn thiện sơ đồ UML Sprint 3 (Class & Sequence Diagram cho Đề xuất/Duyệt đề tài, Đăng ký NV 1–3, Xét duyệt NV, Phân công SV) | Diagram | *(nằm trong PR #4)* | `docs/diagrams/class-topic-registration.md`, `sequence-topic-proposal-review.md`, `sequence-register-topic-preferences.md`, `sequence-review-registration.md`, `sequence-assign-unassigned-student.md` | **Done** |

**Tổng kết Sprint 3:** **7 / 7 task hoàn thành (100%) — 36 / 36 SP.** Merge vào `main` qua PR #3 (`252b74f`) và PR #4 (`88f805f`). Unit test: **11/11 đạt** (5 cũ + 6 mới).

---

## Sprint 4 — Theo dõi Tiến độ Đồ án, Báo cáo & Lịch họp Hướng dẫn

> **Tài liệu Sprint Backlog chi tiết gốc (kèm 15 quyết định Q1–Q15, 14 quy tắc R1–R14, 11 ca chặn C1–C11):** [`sprint4_backlog.md`](sprint4_backlog.md)

### Mục tiêu Sprint 4
Giúp GVHD và nhóm sinh viên theo dõi trọn vẹn quá trình thực hiện đồ án trên hệ thống: lập mốc tiến độ (đơn/hàng loạt) & giao task tự cảnh báo quá hạn; nộp/nộp lại báo cáo theo phiên bản kèm file PDF/DOCX ≤ 20 MB (kiểm tra nội dung thực) hoặc link & duyệt nhận xét; mở khung giờ họp 30 phút, đặt lịch không xung đột & hủy trước 24 giờ; hoàn thiện chuông thông báo và khối trọng tâm tiến độ trên Dashboard.

### Danh sách công việc (Sprint 4 Backlog — đối chiếu thực tế đã triển khai)

| Nhóm / Mã | PBI / US | Nội dung công việc | Phân hệ | Điểm | Sản phẩm bàn giao thực tế | Trạng thái |
|---|---|---|---|:-:|---|---|
| **S4.0** *(0.2–0.3)* | — | Cập nhật `role_permissions` trong `02-seed-reference.sql`, bổ sung dữ liệu mẫu động theo `NOW()` trong `03-seed-demo.sql`, file demo `backend/uploads/demo/*`, volume `uploads` trong `docker-compose.yml` | DB + DevOps | *(nền tảng)* | `database/db/init/02-seed-reference.sql`, `03-seed-demo.sql`, `backend/uploads/demo/`, `docker-compose.yml` | **Done** |
| **S4.1** *(B1–B3, F1–F2)* | PB-13, PB-14 / US-5.1, US-5.2 | **Mốc tiến độ & Task (S4.1-1 → S4.1-4):** Xem danh sách nhóm theo vai trò, tạo mốc đơn & hàng loạt (1–20 mốc), xóa mốc theo R5, giao/sửa/xóa task, SV đổi trạng thái `TODO ↔ IN_PROGRESS → DONE`, chặn SV mở lại `DONE`, tự tính `is_overdue`, bộ lọc task | BE + FE | 13 | `backend/app/api/routes/projects.py`, `schemas/project.py`; `frontend/progress.html`, `js/pages/progress.js`, `css/pages/progress.css` | **Done** |
| **S4.2** *(B4, F3)* | PB-15 / US-5.3, US-5.4 | **Báo cáo tiến độ & cuối kỳ (S4.2-1 → S4.2-4):** Nộp báo cáo (multipart/JSON, ≥ 1 đính kèm, kiểm tra nội dung thực PDF/DOCX ≤ 20 MB hoặc link), nộp lại tăng `version_no` khi `REVISION_REQUESTED`, kiểm soát mốc `REPORT_SUBMISSION` cho `FINAL`, nhãn `is_late`, tải file có kiểm tra quyền & chống path traversal, GVHD duyệt/yêu cầu sửa bắt buộc nhận xét | BE + FE | 13 | `backend/app/api/routes/projects.py` (`reports_router`, `attachments_router`); `frontend/reports.html`, `js/pages/reports.js`, `css/pages/reports.css` | **Done** |
| **S4.3** *(B5, F4)* | PB-16 / US-5.5, US-5.6 | **Lịch họp 1-1 với GVHD (S4.3-1 → S4.3-4):** API phòng họp, mở khung giờ tự tách slot 30 phút (tái sử dụng dòng `CANCELLED` theo Q13), lịch tuần (ẩn thông tin nhóm khác), đặt lịch khóa `FOR UPDATE` tối đa 1 lịch sắp tới (Q14), SV hủy trước ≥ 24 giờ (`MEETING_CANCEL_MIN_HOURS`) / GV hủy bất kỳ lúc nào | BE + FE | 13 | `backend/app/api/routes/meetings.py`, `schemas/meeting.py`, `core/config.py`; `frontend/meetings.html`, `js/pages/meetings.js`, `css/pages/meetings.css` | **Done** |
| **S4.4** *(B6, F5)* | PB-17 / US-4.1, US-4.2 | **Thông báo & Khối trọng tâm tiến độ (S4.4-1 → S4.4-2):** Chuông thông báo trên topbar (đếm chưa đọc, đánh dấu 1/tất cả đã đọc, click mở đúng trang `#p={id}`), API `GET /api/progress/summary`, 3 ô việc gấp cho SV và GV trên Dashboard, sửa lệch số ngày còn lại (`e003cad`) | BE + FE | 5 | `backend/app/api/routes/announcements.py`, `progress.py`, `schemas/progress.py`; `frontend/js/layout.js`, `js/pages/dashboard.js` | **Done** |
| **S4.5** *(T1)* | — | Bộ 5 unit test toàn diện Sprint 4 (`test_sprint4.py`) kiểm thử toàn bộ quy tắc R1–R14, C1–C11 và bảo đảm không hỏng 11 test Sprint 2–3 | Test | *(thuộc DoD)* | `backend/tests/test_sprint4.py` (5/5 đạt; tổng toàn dự án **16/16 test đạt**) | **Done** |

**Tổng kết Sprint 4:** **4 / 4 nhóm chức năng (14 / 14 User Stories con S4.1-1..S4.4-2) hoàn thành (100%) — 44 / 44 SP.** Merge vào `main` qua PR #5 (`610b172`) và PR #8 (`4362710`). Unit test: **16/16 đạt**.
*(Ghi chú: Tài liệu báo cáo tổng kết riêng `sprint4_bao_cao_cong_viec.md` / `sprint4_luong_hoat_dong_va_kiem_thu.md` được gộp theo dõi tại [`sprint_progress.md`](sprint_progress.md) và có thể tách bổ sung trước khi bảo vệ cuối kỳ).*

---

## Sprint 5 — Tổ chức Hội đồng Bảo vệ & Chấm điểm Tổng kết *(Kế hoạch)*

### Mục tiêu Sprint 5
Hoàn thiện chặng cuối cùng của vòng đời đồ án: Giáo vụ chốt danh sách đủ điều kiện, tổ chức hội đồng bảo vệ chống xung đột phòng/giờ/vai trò; CNBM phê duyệt chốt lịch; sinh viên & giảng viên xem lịch bảo vệ kèm đồng hồ đếm ngược và sơ đồ phòng; cấu hình barem và chấm điểm 3 vai trò (`ADVISOR`, `REVIEWER`, `COUNCIL`), duyệt điểm bảo vệ và tính điểm tổng kết môn học.

### Danh sách công việc dự kiến (Sprint 5 Backlog)

| Mã Task | PBI / US | Nội dung công việc dự kiến | Phân hệ | Điểm | Nền tảng đã sẵn sàng | Trạng thái |
|---|---|---|---|:-:|---|---|
| **S5.1-BE** | PB-18 / US-6.1, US-6.2 | API chốt đồ án đủ điều kiện (`ELIGIBLE_FOR_DEFENSE`), CRUD hội đồng (`defense_councils`), phân công thành viên hội đồng & lượt bảo vệ (`council_members`, `defense_sessions`), CNBM duyệt chốt (`APPROVED`) + gửi thông báo `DEFENSE_SCHEDULED` | Backend | 8 | Bảng + 4 trigger (`trg_council_members_bi/bu`, `trg_defense_sessions_bi/bu`, `trg_defense_councils_bu`) trong `01-schema.sql` | **To Do** |
| **S5.1-FE** | PB-18 / US-6.1, US-6.2 | Màn hình Quản lý Hội đồng cho Giáo vụ (chọn phòng, giờ, thành viên, phản biện, cảnh báo xung đột) và màn hình Phê duyệt chốt Hội đồng cho CNBM | Frontend | 5 | `use-case-diagram.md` (`F1`–`F4`), `activity-diagram.md` (`AD8`) | **To Do** |
| **S5.2-BE/FE** | PB-19 / US-6.3 | API & giao diện xem lịch bảo vệ của các hội đồng đã chốt (`APPROVED`): danh sách thành viên hội đồng + vai trò, đồng hồ đếm ngược và sơ đồ phòng (`rooms.layout_image_url`) | BE + FE | 5 | Bảng `rooms`, `defense_councils`, `defense_sessions`, `AD8` (`F5`) | **To Do** |
| **S5.3-BE** | PB-20 / US-6.4, US-6.5, US-6.6 | API cấu hình barem & tiêu chí (`grade_rubrics`, `rubric_criteria`), lưu nháp/nộp phiếu chấm 3 vai trò (`grades`, `grade_details`), Giáo vụ điều chỉnh & CNBM duyệt điểm bảo vệ, API tra cứu điểm tổng kết qua `v_student_final_scores` | Backend | 8 | 4 bảng + 4 trigger (`trg_grades_bi/bu`, `trg_grade_details_bi/bu`) + view `v_student_final_scores` | **To Do** |
| **S5.3-FE** | PB-20 / US-6.4, US-6.5, US-6.6 | Màn hình cấu hình barem (Giáo vụ), form chấm điểm theo tiêu chí (GV), duyệt/điều chỉnh điểm (Giáo vụ/CNBM), bảng điểm thành phần & điểm tổng kết (ghi rõ *Điểm tạm* khi `roles_graded < 3`) | Frontend | 5 | `AD9` (`G1`–`G5`), `03-seed-demo.sql` đã có sẵn dữ liệu demo hội đồng & điểm | **To Do** |
| **S5.4-TEST** | — | Viết unit test `backend/tests/test_sprint5.py` (xung đột lịch hội đồng, phản biện = GVHD, phạm vi điểm barem, quyền điều chỉnh/duyệt điểm) & kiểm thử hồi quy toàn hệ thống | Test | *(thuộc DoD)* | Khuôn mẫu từ `test_sprint3.py`, `test_sprint4.py` | **To Do** |

**Tổng quy mô Sprint 5 (kế hoạch):** **31 Story Points** *(tầng cơ sở dữ liệu & sơ đồ UC/AD đã sẵn sàng 100%, chỉ còn triển khai tầng API, UI và kiểm thử)*.
