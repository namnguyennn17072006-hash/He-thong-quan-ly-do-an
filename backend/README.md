# Backend

FastAPI backend (Python 3.11+) dùng SQLAlchemy 2, Pydantic 2 và MySQL 8.

## Chạy local

```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Đảm bảo MySQL từ `database/docker-compose.yml` đang chạy và đã nạp schema/seed. API docs: `http://127.0.0.1:8000/docs`.

## API

- `POST /api/v1/auth/login` (JSON `{ "email": "...", "password": "..." }`)
- `GET /api/v1/auth/me` (Bearer token)
- `GET /api/v1/auth/admin-check` (ADMIN role required; RBAC smoke test)
- `GET /api/v1/semesters` (hỗ trợ `?current_only=true`)
- `GET /api/v1/semesters/current`
- `GET /api/v1/semesters/{id}`
- `GET /api/v1/semesters/{id}/periods`
- `GET /api/v1/semesters/{id}/topics` (chỉ đề tài đã duyệt; `?include_unapproved=true` để lấy tất cả)
- `GET /api/v1/semesters/{id}/projects`
- `GET /health`

Alembic, JWT và bcrypt được khai báo trong dependencies để sẵn sàng cho bước tiếp theo. Schema hiện tại vẫn do các script SQL trong `database/db/init` khởi tạo; cần tạo baseline migration trước khi chuyển hoàn toàn việc quản lý schema sang Alembic.

### Test đăng nhập demo

Tài khoản demo trong `03-seed-demo.sql` dùng mật khẩu `Password@123` (chỉ dùng local/dev). Lấy access token từ login rồi truyền `Authorization: Bearer <token>` cho `/auth/me` hoặc `/auth/admin-check`. Sau khi thay `requirements.txt`, cài lại bằng `python -m pip install -r requirements.txt`.
