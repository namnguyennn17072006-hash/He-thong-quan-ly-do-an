# Backend

FastAPI backend (Python 3.11+) dùng SQLAlchemy 2, Pydantic 2 và MySQL 8.

## Chạy local

### 1. Khởi động MySQL

```bash
cd database
docker compose up -d
docker compose ps
```

Đợi container `thesis_mysql` ở trạng thái `healthy`.

> **FIX-05** Với volume cũ, kiểm tra `SHOW COLUMNS FROM users LIKE 'staff_code'`. Nếu chưa có cột, chạy [005-staff-code.sql](../database/db/migrations/005-staff-code.sql) một lần trên database ứng dụng trước khi nâng cấp backend. Cột này lưu mã tùy chọn cho tài khoản không có hồ sơ SV/GV. Không cần xóa volume.

> **Lưu ý khi DB thay đổi schema:** Các file trong `database/db/init/` chỉ tự chạy khi volume `mysql_data` mới tạo (trống). Nếu gặp lỗi HTTP 500 dạng `Table 'thesis_mgmt....' doesn't exist`, chạy lại để tạo mới volume *(sẽ xóa dữ liệu hiện có trong DB local)*:
> ```bash
> cd database
> docker compose down -v
> docker compose up -d
> ```

### 2. Chạy server FastAPI

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Ứng dụng phục vụ cả frontend tĩnh tại `http://127.0.0.1:8000/login.html` và API docs tại `http://127.0.0.1:8000/docs`.

## API (`/api/...`)

*(Các endpoint `auth` và `semesters` đọc cũ cũng được giữ alias tương thích tại `/api/v1/...`.)*

### Xác thực & phân quyền
- `POST /api/auth/login` (`{ "email": "...", "password": "..." }`) — trả về `{ access_token, token_type, user }`; sai 3 lần khóa 15 phút (`423`), tài khoản vô hiệu hóa trả `403`.
- `GET /api/auth/me` (Bearer token)
- `POST /api/auth/change-password` (`{ "current_password": "...", "new_password": "..." }`)
- `GET /api/auth/admin-check` (chỉ `ADMIN`)

Tài khoản tạo mới, nhập từ file hoặc được Admin đặt lại mật khẩu phải đổi mật khẩu trước khi sử dụng hệ thống. Trong phiên này chỉ `GET /api/auth/me` và `POST /api/auth/change-password` được phép truy cập trong số các API cần đăng nhập. API nghiệp vụ trả `403` kèm header `X-Password-Change-Required: true`. Quy tắc cũng áp dụng cho các bí danh `/api/v1`. Admin không thể gửi `must_change_password: false` để bỏ yêu cầu này (`422`).

### Quản lý tài khoản (`ADMIN`)
- `GET /api/users/units` trả về `departments`, `faculties` và `head_id` từng đơn vị.
- SV/GV cần `user_code`, `department_id`. Chức vụ tự thêm `LECTURER`. Chọn khoa bằng `faculty_ids`. Muốn thay người phụ trách phải gửi `confirmed_heads` chứa ID người cũ theo từng đơn vị, ví dụ `{"departments:1":2,"faculties:2":46}`. Nếu dữ liệu đã thay đổi, tải lại trước khi xác nhận.
- `GET /api/users` (hỗ trợ `?role=...&q=...`)
- `POST /api/users`
- `PUT /api/users/{user_id}`
- `POST /api/users/{user_id}/unlock`
- `POST /api/users/import` (`{ "rows": [{ "line", "email", "full_name", "user_code", "department_code", "phone", "roles" }] }`) — trả thêm `created` (kèm `initial_password` một lần duy nhất) và `errors`

### Học kỳ, đợt đồ án & lưu trữ
- `GET /api/semesters` (trả kèm `periods` và `milestones`; hỗ trợ `?current_only=true`)
- `POST /api/semesters` (`ACADEMIC_STAFF`, `ADMIN`)
- `GET /api/semesters/current`
- `GET /api/semesters/{semester_id}`
- `PUT /api/semesters/{semester_id}` (`ACADEMIC_STAFF`, `ADMIN`)
- `GET /api/semesters/{semester_id}/periods`
- `POST /api/semesters/{semester_id}/periods` (`ACADEMIC_STAFF`, `ADMIN`)
- `PUT /api/periods/{period_id}` (`ACADEMIC_STAFF`, `ADMIN`)
- `GET /api/semesters/{semester_id}/topics` (chỉ đề tài đã duyệt; `?include_unapproved=true` cho giảng viên/bộ môn/giáo vụ/admin)
- `GET /api/semesters/{semester_id}/projects`
- `GET /api/semesters/{semester_id}/archive` chỉ nhận học kỳ có `is_archived = true` (không phải kỳ hiện tại và đã qua ngày kết thúc theo UTC+7). Trả `400` nếu chưa đủ điều kiện và `404` nếu học kỳ không tồn tại. Mọi vai trò đều xem được đề tài ở tất cả trạng thái. `final_score` là trung bình điểm đã chốt của cả nhóm, trả `null` nếu chưa đủ điểm chính thức hoặc tài khoản chỉ có vai trò `STUDENT`.

### Sprint 3 — Đề tài & nguyện vọng 1-2-3 (`app/api/routes/topics.py`)

Khi tạo và sửa đề tài, `theme_id` phải là số nguyên dương trong JSON. Thiếu trường, gửi `null` hoặc sai kiểu trả `422`. Chủ đề không tồn tại, ngừng hoạt động hoặc thiếu khoa trả `400` khi lưu và khi phê duyệt. Dữ liệu cũ có thể trả về `theme_id: null` khi đọc.

Mọi endpoint làm việc trên đợt đồ án (đầu tiên) của học kỳ hiện tại. Kết quả danh sách kèm `period: {id, name, semester_name, proposal, registration}`, trong đó `proposal` / `registration` là mốc `{type, name, start_at, end_at, state: upcoming|open|closed}` hoặc `null`.

| Endpoint | Vai trò | Ghi chú |
|---|---|---|
| `GET /api/topics` | Mọi vai trò | Đề tài đã duyệt; sinh viên có thêm `my_registration` cho đề tài đã chọn |
| `GET /api/topics/mine` | `LECTURER` | Đề tài của mình (mọi trạng thái), kèm `reviews[]`, `students[]` |
| `GET /api/topics/review` | `HEAD_OF_DEPT` | Đề tài thuộc bộ môn của mình + `stats` (`seats_total` / `seats_taken`: chỗ trong đề tài của bộ môn; `students_unassigned`: sinh viên toàn trường chưa có đề tài) |
| `GET /api/topics/themes` | Đã đăng nhập | Chủ đề đang hoạt động có khoa phụ trách, gồm `id`, `code`, `name`, `faculty_code` |
| `POST /api/topics` | `LECTURER` | `{title, description, theme_id, required_skills, max_students (1-5)}` — chỉ trong mốc đề xuất; trạng thái `PENDING_APPROVAL` |
| `PUT /api/topics/{id}` | `LECTURER` (chủ đề tài) | Bắt buộc gửi lại `theme_id`. Sửa đề tài chờ duyệt (trong mốc đề xuất) hoặc cần chỉnh sửa (tới hết mốc đăng ký); sửa xong quay về `PENDING_APPROVAL` |
| `DELETE /api/topics/{id}` | `LECTURER` (chủ đề tài) | Chỉ đề tài chưa được duyệt và chưa có đăng ký |
| `POST /api/topics/{id}/review` | `HEAD_OF_DEPT` cùng bộ môn | `{decision: APPROVED \| REJECTED \| REVISION_REQUESTED, note}` — chỉ phê duyệt khi chủ đề còn hợp lệ. Từ chối / yêu cầu sửa bắt buộc `note`. Lưu vào `topic_reviews` |
| `GET /api/registrations/me` | `STUDENT` | `{registrations[], accepted, can_edit, blocked_reason}` |
| `PUT /api/registrations/me` | `STUDENT` | `{preferences: [{topic_id, message}]}` theo thứ tự NV1..NV3 (1-3 đề tài); thay toàn bộ nguyện vọng đang chờ; chỉ trong mốc đăng ký |
| `POST /api/registrations/{id}/cancel` | `STUDENT` | Huỷ nguyện vọng đang chờ, trong mốc đăng ký |
| `GET /api/registrations/incoming` | `LECTURER` | Nguyện vọng vào các đề tài đã duyệt của mình (NV1 trước, ai đăng ký trước xếp trước) |
| `POST /api/registrations/{id}/decision` | `LECTURER` (chủ đề tài) | `{decision: APPROVED \| REJECTED, note}` — từ chối bắt buộc `note` |
| `GET /api/assignments` | `HEAD_OF_DEPT`, `ACADEMIC_STAFF` | Sinh viên **toàn trường** chưa có đề tài trong đợt (`registration_state`: `NONE` / `PENDING` / `NO_RESULT`) + đề tài còn chỗ (CNBM: của bộ môn mình, `scope = HEAD`; giáo vụ: toàn trường, `scope = STAFF`, chỉ xem) |
| `POST /api/assignments` | `HEAD_OF_DEPT` | `{student_id, topic_id, note}` — chỉ sau khi hết mốc đăng ký; sinh viên bất kỳ (không xét khoa của sinh viên vì nhiều chương trình không gắn với một khoa); đề tài phải của bộ môn CNBM, đã duyệt, còn chỗ; ghi nguyện vọng `APPROVED` ("Chủ nhiệm bộ môn phân công") rồi xếp vào nhóm như khi giảng viên nhận. Sinh viên đã có đề tài → 409 nói rõ đề tài / người / thời điểm |

Khi giảng viên **chấp nhận** một nguyện vọng (một transaction, khoá dòng đề tài bằng `FOR UPDATE`):
1. Kiểm tra đề tài còn chỗ, sinh viên chưa được nhận ở đề tài khác trong đợt, và **NV trên xét trước**: nguyện vọng thứ k chỉ nhận được khi các NV 1..k-1 của sinh viên không còn `PENDING` (409 nếu vi phạm). Quy tắc chỉ áp dụng tới hết mốc đăng ký. `GET /api/registrations/incoming` trả `waiting_for_rank` (NV đang chặn, hoặc `null`) cho từng nguyện vọng.
2. Tạo `thesis_projects` cho đề tài nếu chưa có, thêm sinh viên vào `thesis_project_members` (khoá duy nhất `(student_id, period_id)` chặn hai giảng viên nhận cùng một sinh viên).
3. Tự huỷ (`CANCELLED`) các nguyện vọng khác đang chờ của sinh viên.
4. Đề tài vừa đủ người: tự từ chối (`REJECTED`, ghi chú "Đề tài đã đủ số lượng sinh viên") các nguyện vọng còn chờ vào đề tài.

Các thao tác duyệt / quyết định đều ghi `notifications` cho người liên quan (hiện ở khối Thông báo của trang Tổng quan).

### Sprint 4 — Theo dõi tiến độ, Báo cáo & Lịch họp (`app/api/routes/projects.py`, `meetings.py`, `progress.py`)

#### Đồ án, mốc tiến độ & công việc (`US3.1`)
| Endpoint | Vai trò | Ghi chú |
|---|---|---|
| `GET /api/projects` | Mọi vai trò | Lọc theo vai trò + kèm `pending_report_count`, `overdue_task_count`, `final_window`. Hỗ trợ `?period_id=`, `?all_periods=true`, `?status=`, `?scope=`, `?q=` |
| `GET /api/projects/me` | `STUDENT` | Trả chi tiết đồ án của sinh viên trong đợt hiện tại (`404` nếu chưa có đề tài) |
| `GET /api/projects/{project_id}` | Thành viên / GVHD / CNBM bộ môn / Giáo vụ / Admin | Trả chi tiết đồ án, thành viên, mốc tiến độ, công việc (`is_overdue`), báo cáo (`is_late`) + đính kèm, `final_window` và thống kê |
| `GET /api/projects/{project_id}/final-window` | Quyền xem đồ án | Khung thời gian nộp báo cáo cuối kỳ `{name, start_at, end_at, is_open}` |
| `PATCH /api/projects/{project_id}/status` | `LECTURER` (GVHD) | Xác nhận `ELIGIBLE_FOR_DEFENSE` sau khi duyệt FINAL. Thu hồi về `IN_PROGRESS` giữ nguyên báo cáo đã duyệt. Trả `409` nếu đã xếp hội đồng còn hiệu lực, kể cả nháp. Chi tiết đồ án trả `can_revoke_eligibility` cho giao diện. |
| `GET /api/projects/{project_id}/milestones` | Quyền xem đồ án | Danh sách mốc tiến độ kèm số công việc và trạng thái báo cáo mới nhất |
| `POST /api/projects/{project_id}/milestones` | `LECTURER` (GVHD) | Tạo mốc (`WEEKLY` \| `MONTHLY` \| `CUSTOM`) |
| `POST /api/projects/{project_id}/milestones/bulk` | `LECTURER` (GVHD) | Tạo hàng loạt `1..20` mốc theo tuần (`WEEKLY`) hoặc tháng (`MONTHLY`) |
| `PUT /api/milestones/{milestone_id}` | `LECTURER` (GVHD) | Cập nhật mốc tiến độ |
| `DELETE /api/milestones/{milestone_id}` | `LECTURER` (GVHD) | Chặn `409` nếu đã có báo cáo nộp; nếu chỉ có công việc thì xóa kèm công việc |
| `GET /api/projects/{project_id}/tasks` | Quyền xem đồ án | Hỗ trợ `?status=`, `?milestone_id=`, `?assignee_id=`, `?overdue_only=true`; tự tính `is_overdue` |
| `POST /api/projects/{project_id}/tasks` | `LECTURER` (GVHD) | Giao công việc (`LOW` \| `MEDIUM` \| `HIGH`), kiểm tra `milestone_id` thuộc đồ án và `assignee_id` thuộc nhóm |
| `PUT /api/tasks/{task_id}` | `LECTURER` (GVHD) | Chỉnh sửa công việc (kể cả mở lại công việc đã `DONE`) |
| `PATCH /api/tasks/{task_id}/status` | Sinh viên được giao / GVHD | Chuyển `TODO` \| `IN_PROGRESS` \| `DONE`; chỉ GVHD mới mở lại được công việc đã `DONE` (`403` nếu SV mở lại) |
| `DELETE /api/tasks/{task_id}` | `LECTURER` (GVHD) | Xóa công việc |

#### Báo cáo tiến độ, báo cáo cuối kỳ & tệp đính kèm (`US3.2`)
| Endpoint | Vai trò | Ghi chú |
|---|---|---|
| `GET /api/projects/{project_id}/reports` | Quyền xem đồ án | Hỗ trợ `?report_type=PROGRESS\|FINAL`, `?milestone_id=`; kèm `is_late` và danh sách `attachments` |
| `GET /api/reports/{report_id}` | Quyền xem đồ án | Chi tiết một báo cáo kèm danh sách đính kèm |
| `POST /api/projects/{project_id}/reports` | `STUDENT` (thành viên nhóm) | Hỗ trợ `application/json` và `multipart/form-data`; bắt buộc `≥ 1` đính kèm (PDF/DOCX kiểm tra nội dung thực ≤ 20 MB hoặc link `http(s)://`); chỉ nộp lại khi bản mới nhất `REVISION_REQUESTED` (`409` nếu đang `SUBMITTED`/`APPROVED`); `FINAL` chỉ nộp trong mốc `REPORT_SUBMISSION` |
| `POST /api/reports/{report_id}/attachments` | `STUDENT` (thành viên nhóm) | Bổ sung đính kèm `LINK` hoặc `FILE` base64 khi báo cáo còn `SUBMITTED` |
| `POST /api/reports/{report_id}/attachments/upload` | `STUDENT` (thành viên nhóm) | Tải lên trực tiếp `multipart/form-data` hoặc binary body (`PDF`/`DOCX` ≤ 20 MB) |
| `GET /api/attachments/{attachment_id}` / `.../download` | Quyền xem đồ án | Tải tệp đính kèm có kiểm tra quyền và chặn path traversal |
| `DELETE /api/attachments/{attachment_id}` | `STUDENT` (thành viên nhóm) | Gỡ đính kèm khi báo cáo còn `SUBMITTED` (giữ tối thiểu 1 đính kèm) |
| `POST /api/reports/{report_id}/review` | `LECTURER` (GVHD) | `{decision: APPROVED \| REVISION_REQUESTED, feedback}` — yêu cầu sửa bắt buộc `feedback` |

#### Phòng họp, lịch họp 1-1 (`US3.3`) & Trang Tổng quan (`S4.4`)
| Endpoint | Vai trò | Ghi chú |
|---|---|---|
| `GET /api/rooms` | Mọi vai trò | Danh sách phòng đang hoạt động (`?include_inactive=true` cho giảng viên/bộ môn/giáo vụ/admin) |
| `GET /api/meeting-slots` | Mọi vai trò | SV chỉ xem khung giờ của GVHD mình (ẩn `project_id`, `topic_title`, `booked_by*`, `meeting_link`, `agenda` của nhóm khác); GV xem lịch mình |
| `POST /api/meeting-slots` | `LECTURER` | Nhận `{date, start_time, end_time, mode, meeting_link\|room_id, agenda}` tự chia slot 30 phút trong tương lai và trả `{created, skipped}` (hoặc slot đơn `start_at`/`end_at`), tự tái sử dụng slot `CANCELLED` cùng `start_at` |
| `PUT /api/meeting-slots/{slot_id}` | `LECTURER` (chủ lịch) | Cập nhật khung giờ; thông báo sinh viên nếu lịch đã `BOOKED` |
| `POST /api/meeting-slots/{slot_id}/book` | `STUDENT` (thành viên nhóm) | Đặt lịch của đúng GVHD (khóa `FOR UPDATE`, mỗi nhóm tối đa 1 lịch sắp diễn ra `409`); báo GVHD và các thành viên khác |
| `POST /api/meeting-slots/{slot_id}/cancel-booking` | `STUDENT` (thành viên nhóm) | Hủy đặt lịch khi còn `≥ MEETING_CANCEL_MIN_HOURS` (mặc định 24 giờ, dưới 24 giờ trả `409`) |
| `POST /api/meeting-slots/{slot_id}/cancel` | `LECTURER` / `STUDENT` | GV hủy bất kỳ lúc nào (slot trống → xóa hẳn; slot đã đặt → `CANCELLED` + thông báo); SV hủy theo quy tắc 24 giờ |
| `DELETE /api/meeting-slots/{slot_id}` | `LECTURER` (chủ lịch) | Slot trống → xóa hẳn (`204`); slot đã đặt → chuyển `CANCELLED` (`200`) và thông báo |
| `GET /api/progress/summary` | Mọi vai trò | Dữ liệu trọng tâm tiến độ cho trang Tổng quan (task quá hạn / 7 ngày tới, báo cáo cần sửa / chờ duyệt, lịch họp sắp tới) |

### Thông báo & Health
- `GET /api/announcements` (trả thêm `is_read`, `type`, `ref_type`, `ref_id`, `project_id`)
- `POST /api/announcements/{announcement_id}/read` (đánh dấu 1 thông báo đã đọc)
- `POST /api/announcements/read-all` (đánh dấu tất cả thông báo đã đọc)
- `GET /health`

## Test

### Unit test tự động (SQLite in-memory, không cần MySQL)

```bash
cd backend
.venv/bin/python -m unittest discover -s tests -v
```

### Test đăng nhập demo

Tài khoản demo: xem bảng "Tài khoản demo" trong [README ở thư mục gốc](../README.md#tài-khoản-demo) (mật khẩu chung `Password@123`, chỉ dùng local/dev).

Unit test (`tests/test_api.py`, `tests/test_sprint3.py`, `tests/test_sprint4.py`) dùng dữ liệu riêng trong SQLite, không phụ thuộc file seed.
