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

### Quản lý tài khoản (`ADMIN`)
- `GET /api/users` (hỗ trợ `?role=...&q=...`)
- `POST /api/users`
- `PUT /api/users/{user_id}`
- `POST /api/users/{user_id}/unlock`
- `POST /api/users/import` (`{ "rows": [{ "line", "email", "full_name", "user_code", "phone", "roles" }] }`) — trả thêm `created` (kèm `initial_password` một lần duy nhất) và `errors`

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
- `GET /api/semesters/{semester_id}/archive` (ẩn `final_score` với tài khoản chỉ có vai trò `STUDENT`)

### Sprint 3 — Đề tài & nguyện vọng 1-2-3 (`app/api/routes/topics.py`)

Mọi endpoint làm việc trên đợt đồ án (đầu tiên) của học kỳ hiện tại. Kết quả danh sách kèm `period: {id, name, semester_name, proposal, registration}`, trong đó `proposal` / `registration` là mốc `{type, name, start_at, end_at, state: upcoming|open|closed}` hoặc `null`.

| Endpoint | Vai trò | Ghi chú |
|---|---|---|
| `GET /api/topics` | Mọi vai trò | Đề tài đã duyệt; sinh viên có thêm `my_registration` cho đề tài đã chọn |
| `GET /api/topics/mine` | `LECTURER` | Đề tài của mình (mọi trạng thái), kèm `reviews[]`, `students[]` |
| `GET /api/topics/review` | `HEAD_OF_DEPT` | Đề tài thuộc bộ môn của mình + `stats` (`seats_total` / `seats_taken`: chỗ trong đề tài của khoa; `students_unassigned`: sinh viên toàn trường chưa có đề tài) |
| `POST /api/topics` | `LECTURER` | `{title, description, required_skills, max_students (1-5)}` — chỉ trong mốc đề xuất; trạng thái `PENDING_APPROVAL` |
| `PUT /api/topics/{id}` | `LECTURER` (chủ đề tài) | Sửa đề tài chờ duyệt (trong mốc đề xuất) hoặc cần chỉnh sửa (tới hết mốc đăng ký); sửa xong quay về `PENDING_APPROVAL` |
| `DELETE /api/topics/{id}` | `LECTURER` (chủ đề tài) | Chỉ đề tài chưa được duyệt và chưa có đăng ký |
| `POST /api/topics/{id}/review` | `HEAD_OF_DEPT` cùng bộ môn | `{decision: APPROVED \| REJECTED \| REVISION_REQUESTED, note}` — từ chối / yêu cầu sửa bắt buộc `note`; lưu vào `topic_reviews` |
| `GET /api/registrations/me` | `STUDENT` | `{registrations[], accepted, can_edit, blocked_reason}` |
| `PUT /api/registrations/me` | `STUDENT` | `{preferences: [{topic_id, message}]}` theo thứ tự NV1..NV3 (1-3 đề tài); thay toàn bộ nguyện vọng đang chờ; chỉ trong mốc đăng ký |
| `POST /api/registrations/{id}/cancel` | `STUDENT` | Huỷ nguyện vọng đang chờ, trong mốc đăng ký |
| `GET /api/registrations/incoming` | `LECTURER` | Nguyện vọng vào các đề tài đã duyệt của mình (NV1 trước, ai đăng ký trước xếp trước) |
| `POST /api/registrations/{id}/decision` | `LECTURER` (chủ đề tài) | `{decision: APPROVED \| REJECTED, note}` — từ chối bắt buộc `note` |
| `GET /api/assignments` | `HEAD_OF_DEPT`, `ACADEMIC_STAFF` | Sinh viên **toàn trường** chưa có đề tài trong đợt (`registration_state`: `NONE` / `PENDING` / `NO_RESULT`) + đề tài còn chỗ (CNBM: của khoa mình, `scope = HEAD`; giáo vụ: toàn trường, `scope = STAFF`, chỉ xem) |
| `POST /api/assignments` | `HEAD_OF_DEPT` | `{student_id, topic_id, note}` — chỉ sau khi hết mốc đăng ký; sinh viên bất kỳ (không xét khoa của sinh viên vì nhiều chương trình không gắn với một khoa); đề tài phải của khoa CNBM, đã duyệt, còn chỗ; ghi nguyện vọng `APPROVED` ("Chủ nhiệm bộ môn phân công") rồi xếp vào nhóm như khi giảng viên nhận. Sinh viên đã có đề tài → 409 nói rõ đề tài / người / thời điểm |

Khi giảng viên **chấp nhận** một nguyện vọng (một transaction, khoá dòng đề tài bằng `FOR UPDATE`):
1. Kiểm tra đề tài còn chỗ, sinh viên chưa được nhận ở đề tài khác trong đợt, và **NV trên xét trước**: nguyện vọng thứ k chỉ nhận được khi các NV 1..k-1 của sinh viên không còn `PENDING` (409 nếu vi phạm). Quy tắc chỉ áp dụng tới hết mốc đăng ký. `GET /api/registrations/incoming` trả `waiting_for_rank` (NV đang chặn, hoặc `null`) cho từng nguyện vọng.
2. Tạo `thesis_projects` cho đề tài nếu chưa có, thêm sinh viên vào `thesis_project_members` (khoá duy nhất `(student_id, period_id)` chặn hai giảng viên nhận cùng một sinh viên).
3. Tự huỷ (`CANCELLED`) các nguyện vọng khác đang chờ của sinh viên.
4. Đề tài vừa đủ người: tự từ chối (`REJECTED`, ghi chú "Đề tài đã đủ số lượng sinh viên") các nguyện vọng còn chờ vào đề tài.

Các thao tác duyệt / quyết định đều ghi `notifications` cho người liên quan (hiện ở khối Thông báo của trang Tổng quan).

### Thông báo & Health
- `GET /api/announcements` (đọc từ `notifications` của người dùng hiện tại)
- `GET /health`

## Test

### Unit test tự động (SQLite in-memory, không cần MySQL)

```bash
cd backend
.venv/bin/python -m unittest discover -s tests -v
```

### Test đăng nhập demo

Tài khoản demo: xem bảng "Tài khoản demo" trong [README ở thư mục gốc](../README.md#tài-khoản-demo) (mật khẩu chung `Password@123`, chỉ dùng local/dev).

Unit test (`tests/test_api.py`, `tests/test_sprint3.py`) dùng dữ liệu riêng trong SQLite, không phụ thuộc file seed.
