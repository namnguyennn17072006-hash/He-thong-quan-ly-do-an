# Báo cáo Mức độ Hoàn thành từng Sprint (Sprint 1 – Sprint 5)

> **Đầu mục quản lý dự án (6):** Báo cáo tổng hợp định lượng mức độ hoàn thành theo từng Sprint của dự án **Hệ thống Quản lý Đồ án Tốt nghiệp**, đối chiếu trực tiếp từ lịch sử Git (`main`), mã nguồn (`backend/`, `frontend/`, `database/`), tài liệu sơ đồ (`docs/diagrams/`) và kết quả chạy bộ kiểm thử tự động (`unittest`).

---

## 1. Bảng Tổng hợp Mức độ Hoàn thành theo Sprint

| Sprint | Chủ đề | PBI (Hoàn thành / Kế hoạch) | User Stories (Hoàn thành / Kế hoạch) | Story Points (Hoàn thành / Kế hoạch) | Tỷ lệ hoàn thành | Sản phẩm kỹ thuật chính đã bàn giao |
|---|---|:-:|:-:|:-:|:-:|---|
| **Sprint 1** | Khởi tạo, Phân tích & Thiết kế Nền tảng | Nền tảng *(7/7 task)* | — | 21 / 21 SP | **100%** | Excel đặc tả, Product Backlog, Quy chuẩn Git (PR #2), DB 32 bảng + 2 view + 11 trigger + ERD, Prototype |
| **Sprint 2** | Auth, Tài khoản RBAC, Học kỳ & Lưu trữ | 5 / 5 *(PB-01, 02, 03, 11, 12 + PB-10 p1)* | 8 / 8 *(US-1.1–1.5, US-2.1–2.3)* | 26 / 26 SP | **100%** | 22 API endpoints, 7 trang HTML, Docker 1 lệnh, 5 unit tests (`test_api.py`), 7 sơ đồ UML (PR #1; PR #4 *bổ sung sau*) |
| **Sprint 3** | Đề tài, Nguyện vọng 1–3 & Phân công | 7 / 7 *(PB-04..09 + PB-10 p2)* | 6 / 6 *(US-3.1–3.6)* | 36 / 36 SP | **100%** | 14 API endpoints, 6 trang HTML, seed demo thực tế, 6 unit tests (`test_sprint3.py`), 5 sơ đồ UML (PR #3; PR #4 *bổ sung sau*) |
| **Sprint 4** | Tiến độ Đồ án, Báo cáo & Lịch họp 1-1 | 5 / 5 *(PB-13..17)* | 8 / 8 *(US-4.1–4.2 nâng cao, US-5.1–5.6)* | 44 / 44 SP | **100%** | 35 API endpoints, 3 trang HTML mới + Chuông thông báo & Khối trọng tâm tiến độ, checkbox Đủ điều kiện bảo vệ (PR #18), 7 unit tests (`test_sprint4.py`), 4 sơ đồ UML (PR #19) |
| **Sprint 5** | Hội đồng Bảo vệ & Chấm điểm Tổng kết | 3 / 3 *(PB-18..20)* | 5 / 6 *(US-6.1–6.3, 6.5–6.6; US-6.4 chuyển backlog sau)* | 31 / 31 SP | **100%** | 15 API, 3 trang HTML mới (Hội đồng, Lịch bảo vệ, Chấm điểm), bảng `topic_themes` + `faculties`, vai trò Chủ nhiệm khoa, 8 unit tests (`test_sprint5.py`), 5 unit tests Design Patterns (PR #13), 19 integration tests MySQL (PR #11) |
| **TỔNG CỘNG** | **Toàn dự án (5 Sprint)** | **20 / 20 PBI (100%)** | **27 / 28 US (96,4%)** *(US-6.4 chuyển backlog sau)* | **137 / 137 SP (100%)** *(không tính 21 SP nền tảng S1)* | **5 / 5 Sprint hoàn thành** | **86 API · 19 trang UI · 34 bảng DB · 18 file UML · 31/31 unit test + 19/19 integration test PASS** |

> *Ghi chú quy ước thống kê:* Các PBI/US làm qua nhiều Sprint (`PB-10`, `US-4.1`, `US-4.2`) được tính ở Sprint hoàn tất để tránh đếm trùng. Riêng **PR #4** (`88f805f` — bộ sơ đồ UML) được merge ngày 12/12 (sau Sprint 4) và ghi nhận bổ sung cho phạm vi Sprint 1–3.

---

## 2. Thống kê Định lượng Toàn Dự án trên Nhánh `main`

| Hạng mục kỹ thuật | Số lượng thực tế | Vị trí trong repository |
|---|---:|---|
| **Backend REST API Endpoints** *(hiển thị OpenAPI)* | **86** *(85 `/api/*` + `/health`)* | `backend/app/api/routes/` (9 module route) |
| **Trang Giao diện Chức năng (Frontend HTML)** | **19** *(+ `index.html`, `soon.html`, `styleguide.html`)* | `frontend/*.html`, `frontend/js/pages/` (18 file JS trang) |
| **Cơ sở dữ liệu (MySQL 8.4)** | **34 bảng · 2 view · 12 trigger** | `database/db/init/01-schema.sql`, `02-seed-reference.sql`, `03-seed-demo.sql` |
| **Sơ đồ UML & ERD** | **18 file sơ đồ UML + 1 ERD (`md`/`svg`)** | `docs/diagrams/*.md`, `database/docs/ERD.md` |
| **Bộ Kiểm thử Tự động (Backend `unittest`)** | **31 / 31 unit test + 19 / 19 integration test PASS (100%)** | `backend/tests/` (`test_api.py` 5, `test_sprint3.py` 6, `test_sprint4.py` 7, `test_sprint5.py` 8, `test_design_patterns.py` 5) & `backend/integration_tests/test_mysql.py` (19) |
| **Tài liệu Quản lý Dự án, Kiểm thử & Quy chuẩn** | **15 tài liệu chính + bộ tài liệu kiểm thử `docs/test/`** | `docs/` (Vision, Backlog, Sprint Backlogs, User Stories, RTM, Sprint Progress, Design Patterns, Quy chuẩn Git, Báo cáo & Kiểm thử Sprint 2–5, E2E, Hồi quy, Integration Test, Prototype Figma) |

---

## 3. Chi tiết Mức độ Hoàn thành từng Sprint

### 3.1 Sprint 1 — Khởi tạo, Phân tích Yêu cầu & Thiết kế Nền tảng (**100%**)
- **Trạng thái:** Hoàn thành toàn bộ 7/7 task (`S1.1`–`S1.7`).
- **Pull Requests / Commits tiêu biểu:** `594161c` (Initial commit), `16850ce` (prototype FastAPI + HTML), `973b7fc` & `16be3a2` (database chung), `89940cd` (Product Backlog), **PR #2** (`049498d` — Quy chuẩn Git & PR).
- **Kết quả đạt được:**
  - Hoàn thiện bộ đặc tả yêu cầu (`Dac_ta_Yeu_cau_Sprint1_v2.xlsx`), danh sách 5 tác nhân và ma trận RBAC.
  - Thiết kế hoàn chỉnh lược đồ MySQL 8.4 gồm **32 bảng, 2 view, 11 trigger** đáp ứng cả 5 Sprint; giữ nguyên 32 bảng trong suốt Sprint 2–4, chỉ tinh chỉnh cột/ràng buộc ở Sprint 3 (commit `0739cf4` ngày 25/11 đặt `topic_registrations.preference_rank` thành `NOT NULL` và bỏ cột `pending_key`).
  - Thống nhất quy trình GitHub Flow, chuẩn đặt tên nhánh/commit và checklist review PR.

### 3.2 Sprint 2 — Xác thực, Quản lý Tài khoản, Học kỳ & Lưu trữ (**100%**)
- **Trạng thái:** Hoàn thành 5/5 PBI (`PB-01`, `PB-02`, `PB-03`, `PB-11`, `PB-12` + `PB-10` phần 1), 8/8 User Stories (`US-1.1`–`US-1.5`, `US-2.1`–`US-2.3`).
- **Pull Requests / Commits tiêu biểu:** **PR #1** (`d883d6b` — `feature/backend`), `4140ba6` (sửa `BUG-S2-01`), `a5302d2` (Docker 1 lệnh), **PR #4** (`88f805f` — bộ sơ đồ UML, *bổ sung sau* ngày 12/12).
- **Sản phẩm kỹ thuật:**
  - **Backend (22 endpoints):** `auth.py` (4), `users.py` (5), `semesters.py` (11), `announcements.py` (1 — `GET`), `/health` (1).
  - **Frontend (7 trang):** `login.html`, `profile.html`, `users.html`, `users-import.html`, `semesters.html`, `archive.html`, `dashboard.html` (+ `styleguide.html`, chế độ `?preview=`).
  - **Kiểm thử:** `backend/tests/test_api.py` — **5/5 unit tests PASS**.

### 3.3 Sprint 3 — Đề xuất, Duyệt, Đăng ký Nguyện vọng 1–3 & Phân công (**100%**)
- **Trạng thái:** Hoàn thành 7/7 PBI (`PB-04`–`PB-09` + `PB-10` phần 2), 6/6 User Stories (`US-3.1`–`US-3.6`).
- **Pull Requests / Commits tiêu biểu:** **PR #3** (`252b74f` — `feature/sprint-3`), **PR #4** (`88f805f` — bổ sung Class/Sequence Diagram khớp code Sprint 3, *bổ sung sau* ngày 12/12).
- **Sản phẩm kỹ thuật:**
  - **Backend (14 endpoints):** `topics.py` (`topics_router` 7, `registrations_router` 5, `assignments_router` 2), xử lý đồng thời `SELECT ... FOR UPDATE` + khóa duy nhất `(student_id, period_id)`.
  - **Frontend (6 trang):** `topics.html`, `registration.html`, `my-topics.html`, `review-registrations.html`, `topic-review.html`, `assign.html` + cập nhật `dashboard.js` dùng API thật.
  - **Kiểm thử:** `backend/tests/test_sprint3.py` — **6/6 unit tests PASS** (cùng kiểm thử API trên MySQL thật và kiểm thử giao diện tự động jsdom 13 trang; chi tiết tại [`sprint3_bao_cao_cong_viec.md`](sprint3_bao_cao_cong_viec.md)).

### 3.4 Sprint 4 — Theo dõi Tiến độ Đồ án, Báo cáo & Lịch họp 1-1 (**100%**)
- **Trạng thái:** Hoàn thành 5/5 PBI (`PB-13`–`PB-17`), 4/4 nhóm chức năng (`S4.1`–`S4.4`, 14/14 User Stories con), 8 User Stories mức sản phẩm (`US-4.1`–`US-4.2` nâng cao, `US-5.1`–`US-5.6`).
- **Pull Requests / Commits tiêu biểu:** **PR #5** (`610b172` — `feature/sprint-4-backend`), **PR #8** (`4362710` — `feature/sprint-4`), `e003cad` (sửa lệch số ngày còn lại giữa Tổng quan và Mốc & task).
- **Sản phẩm kỹ thuật:**
  - **Backend (35 endpoints mới):** `projects.py` (24 — đồ án, mốc đơn/hàng loạt, task, báo cáo, đính kèm multipart/upload/download), `meetings.py` (8 — phòng họp, slot 30 phút, đặt lịch, hủy 24h), `progress.py` (1 — `/api/progress/summary`), `announcements.py` (2 — đánh dấu 1 / tất cả đã đọc).
  - **Frontend (3 trang mới + nâng cấp App Shell & Dashboard):** `progress.html`, `reports.html`, `meetings.html`, chuông thông báo trên topbar (`layout.js`) và khối trọng tâm tiến độ (`dashboard.js`).
  - **Database & Hạ tầng:** Cập nhật `role_permissions` trong `02-seed-reference.sql`, bổ sung dữ liệu mẫu động theo `NOW()` trong `03-seed-demo.sql`, thêm 3 tệp demo `backend/uploads/demo/*` và cấu hình volume `uploads` trong `docker-compose.yml`.
  - **Kiểm thử:** `backend/tests/test_sprint4.py` — **7/7 unit tests PASS** (gồm 5 test gốc + 2 test bổ sung phân quyền lịch họp CNBM và đánh dấu đủ điều kiện bảo vệ ở PR #18); 58/58 test case giao diện + 5/5 kịch bản đầu cuối Đạt (`docs/test/sprint-4/`).

### 3.5 Sprint 5 — Tổ chức Hội đồng Bảo vệ & Chấm điểm Tổng kết (**Hoàn thành**)
- **Trạng thái:** **3 / 3 PBI** (`PB-18`–`PB-20`), **5 / 6 User Stories** (`US-6.4` cấu hình barem chuyển backlog sau), **31 / 31 SP**. Chi tiết: [`sprint5_backlog.md`](sprint5_backlog.md).
- **Quyết định nghiệp vụ:** 2 khoa KHMT, KTMT gắn với **chủ đề đề tài**; mỗi hội đồng một khoa. Tách vai trò **Chủ nhiệm bộ môn** (việc trong bộ môn, Sprint 2–4; hội đồng chỉ xem) và **Chủ nhiệm khoa** (`HEAD_OF_FACULTY`, giảng viên kiêm: chốt / mở lại hội đồng, mở khóa điểm của khoa mình).
- **Sản phẩm đã bàn giao:**
  - **Backend:** 15 API (`backend/app/api/routes/defense.py` + `GET /api/topics/themes`): lập / sửa / hủy / gợi ý hội đồng, chốt / mở lại, lịch bảo vệ, chấm điểm, chốt điểm, mở khóa, bảng điểm.
  - **Frontend (3 trang mới):** `councils.html` (Hội đồng bảo vệ), `defense.html` (Lịch bảo vệ), `grading.html` (Chấm điểm); khối "Bảo vệ đồ án" và "Hội đồng chờ bạn chốt lịch" ở Tổng quan.
  - **Database:** bảng `topic_themes` (10 chủ đề), `faculties` (KHMT, KTMT, `head_id`), vai trò `HEAD_OF_FACULTY`; dữ liệu mẫu 3 bộ môn, 16 giảng viên, 2 hội đồng, 14 đồ án chờ xếp lịch.
  - **Sửa phân quyền sprint trước:** đề tài chưa duyệt (S2), lịch họp của CNBM (S4).
  - **Kiểm thử:** `test_sprint5.py` **8/8 test**, `test_design_patterns.py` **5/5 test** (PR #13); toàn bộ suite **31/31 unit test PASS**; **19/19 integration test PASS** trên MySQL thật (phát hiện và sửa 4 lỗi thao tác đồng thời + 3 lỗi phân quyền); 62/62 test case giao diện + 5/5 kịch bản đầu cuối + 4/4 E2E liên phân hệ Đạt (`docs/test/`).

---

## 4. Hạn chế đã Ghi nhận & Đề xuất Tiếp theo

1. **Cấu hình barem nhiều tiêu chí (US-6.4) và các phần ngoài phạm vi Sprint 5** (đồng hồ đếm ngược, sơ đồ phòng, Giáo vụ điều chỉnh điểm): giữ cho giai đoạn sau; Sprint 5 chấm 3 đầu điểm 0–10.
2. **Sơ đồ UML & ERD:** Thư mục `docs/diagrams/` đã có đủ 18 file UML cho Sprint 1–4 (bổ sung Class/Sequence Sprint 4 ở PR #19), ERD đã đồng bộ đủ 34 bảng (`topic_themes`, `faculties`); có thêm bộ sơ đồ Class/Sequence Sprint 5 bổ sung riêng trong `docs/diagrams/sprint-5/`.
3. **Báo cáo kiểm thử đầy đủ Sprint 2–5:** Đã hoàn thiện bộ test case, kết quả kèm ảnh bằng chứng cho cả 4 sprint triển khai (`docs/test/sprint-2/`…`sprint-5/`), bộ kịch bản E2E liên phân hệ (`kich-ban-e2e.md`), checklist hồi quy (`hoi-quy.md`) và bộ integration test trên MySQL thật (`integration-test.md`).
4. **Các tính năng ngoài phạm vi MVP:** Gửi Email SMTP thực tế, tự động tạo link Google Meet/Teams qua OAuth (Q12) và triển khai Cloud production được giữ cho giai đoạn mở rộng sau môn học.
