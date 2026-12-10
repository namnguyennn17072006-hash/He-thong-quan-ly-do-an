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

Tài khoản demo trong `database/db/init/03-seed-demo.sql` dùng chung mật khẩu `Password@123` (chỉ dùng local/dev):

- `admin@demo.edu.vn` (`ADMIN`)
- `ha.nguyen@demo.edu.vn` (`ACADEMIC_STAFF`)
- `an.tran@demo.edu.vn` (`LECTURER`, `HEAD_OF_DEPT`)
- `binh.le@demo.edu.vn` (`LECTURER`)
- `sv01@sis.demo.edu.vn` (`STUDENT`)
- `sv07@sis.demo.edu.vn` (`STUDENT`, `must_change_password = 1`)
- `sv08@sis.demo.edu.vn` (`STUDENT`, đang bị khóa tạm thời 15 phút)
