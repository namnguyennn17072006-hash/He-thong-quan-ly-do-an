# Hệ thống quản lý đồ án tốt nghiệp

Ứng dụng web quản lý quy trình đồ án tốt nghiệp (tài khoản & phân quyền RBAC, học kỳ & đợt đồ án, đề xuất/duyệt/đăng ký đề tài, theo dõi tiến độ, hội đồng & chấm điểm).

## Cấu trúc thư mục

- [`backend/`](backend/README.md) — FastAPI backend (SQLAlchemy 2, Pydantic 2, PyMySQL, JWT, bcrypt) và phục vụ static frontend.
- [`frontend/`](frontend/README.md) — Giao diện HTML/CSS/JS thuần, không cần bước build.
- [`database/`](database/docs/ERD.md) — Docker Compose (MySQL 8.4 + Adminer), script khởi tạo schema/seed và tài liệu ERD.
- [`docs/`](docs/product_backlog.md) — Đặc tả yêu cầu và Product Backlog.

## Chạy hệ thống local

### Cách nhanh (1 lệnh)

```bash
./run-demo.sh
```

Script tự kiểm tra `backend/.env` và `backend/.venv`, bật MySQL Docker, chờ database `healthy` rồi khởi chạy FastAPI kèm giao diện web. Hỗ trợ thêm `./run-demo.sh --reset-db` (nạp lại schema/seed mới), `./run-demo.sh --tools` (bật kèm Adminer), `./run-demo.sh --help`.

### Cách chạy thủ công

#### 1. Khởi động MySQL (Docker)

```bash
cd database
docker compose up -d
docker compose ps
```

Đợi container `thesis_mysql` chuyển sang trạng thái `healthy`.

> **Lưu ý khi cập nhật schema/seed:** Các script trong `database/db/init/` chỉ chạy **một lần duy nhất** khi volume `mysql_data` còn trống. Nếu pull code có thay đổi schema và gặp lỗi thiếu bảng (`Table '...' doesn't exist`), hãy xóa volume cũ và khởi tạo lại *(thao tác này xóa dữ liệu hiện có trong DB local)*:
> ```bash
> cd database
> docker compose down -v
> docker compose up -d
> ```

Có thể bật thêm Adminer quản lý DB tại `http://127.0.0.1:8081`:

```bash
cd database
docker compose --profile tools up -d
```

#### 2. Chạy Backend (kèm Frontend)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Sau khi chạy:
- Giao diện web: `http://127.0.0.1:8000/login.html`
- Swagger API Docs: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

## Chạy kiểm thử (Backend)

Bộ unit test sử dụng `unittest` và SQLite in-memory (không cần bật MySQL):

```bash
cd backend
.venv/bin/python -m unittest discover -s tests -v
```

## Tài khoản demo

Dữ liệu mẫu trong `database/db/init/03-seed-demo.sql` dùng chung mật khẩu **`Password@123`** (chỉ dùng cho môi trường dev/local):

| Email | Vai trò | Ghi chú |
|---|---|---|
| `admin@demo.edu.vn` | `ADMIN` | Quản trị hệ thống |
| `ha.nguyen@demo.edu.vn` | `ACADEMIC_STAFF` | Giáo vụ khoa |
| `an.tran@demo.edu.vn` | `LECTURER`, `HEAD_OF_DEPT` | Giảng viên kiêm Chủ nhiệm bộ môn |
| `binh.le@demo.edu.vn` | `LECTURER` | Giảng viên |
| `sv01@sis.demo.edu.vn` | `STUDENT` | Sinh viên |
| `sv07@sis.demo.edu.vn` | `STUDENT` | Bắt buộc đổi mật khẩu lần đầu |
| `sv08@sis.demo.edu.vn` | `STUDENT` | Đang bị khóa tạm thời 15 phút |
