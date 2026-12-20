# Hệ thống quản lý đồ án tốt nghiệp

Ứng dụng web quản lý quy trình đồ án tốt nghiệp (tài khoản & phân quyền RBAC, học kỳ & đợt đồ án, đề xuất/duyệt/đăng ký đề tài, theo dõi tiến độ, hội đồng & chấm điểm).

## Cấu trúc thư mục

- [`backend/`](backend/README.md) — FastAPI backend (SQLAlchemy 2, Pydantic 2, PyMySQL, JWT, bcrypt) và phục vụ static frontend.
- [`frontend/`](frontend/README.md) — Giao diện HTML/CSS/JS thuần, không cần bước build.
- [`database/`](database/docs/ERD.md) — Docker Compose (MySQL 8.4 + Adminer), script khởi tạo schema/seed và tài liệu ERD.
- [`docs/`](docs/product_vision.md) — Tài liệu quản lý dự án, đặc tả & sơ đồ UML:
  - Quản lý dự án: [Product Vision](docs/product_vision.md) · [Product Backlog](docs/product_backlog.md) · [Sprint Backlogs](docs/sprint_backlogs.md) · [User Stories](docs/user_stories.md) · [Bảng truy vết (RTM)](docs/traceability_matrix.md) · [Mức độ hoàn thành từng Sprint](docs/sprint_progress.md) · [Mẫu thiết kế (Design Patterns)](docs/design_patterns.md)
  - Chi tiết theo Sprint: [Sprint 3 — báo cáo](docs/sprint3_bao_cao_cong_viec.md) · [Sprint 3 — luồng & kiểm thử](docs/sprint3_luong_hoat_dong_va_kiem_thu.md) · [Sprint 4 — backlog chi tiết](docs/sprint4_backlog.md) · [Quy chuẩn Git](docs/quy_chuan_git.md)
  - Sơ đồ UML: [`docs/diagrams/`](docs/diagrams/use-case-diagram.md)

## Chạy hệ thống local

### Nâng cấp volume đã có trước FIX-05

Với database cũ, kiểm tra cột `users.staff_code` trước khi cập nhật backend. Nếu cột chưa tồn tại, chạy [migration FIX-05](database/db/migrations/005-staff-code.sql) một lần. Database tạo mới đã có cột này. Không cần reset dữ liệu.

Lệnh PowerShell dưới đây dùng cấu hình của container MySQL đang chạy.

```powershell
"SHOW COLUMNS FROM users LIKE 'staff_code';" | docker compose exec -T mysql sh -c 'MYSQL_PWD="$MYSQL_PASSWORD" mysql -u "$MYSQL_USER" "$MYSQL_DATABASE"'
# Chỉ chạy khi truy vấn trên thành công và không có dòng nào
Get-Content -Raw database/db/migrations/005-staff-code.sql | docker compose exec -T mysql sh -c 'MYSQL_PWD="$MYSQL_PASSWORD" mysql -u "$MYSQL_USER" "$MYSQL_DATABASE"'
```

### FIX-16 — Nguyện vọng theo đợt

Database mới đã có FIX-16. Với database cũ, sao lưu trước và tạm dừng ghi trong lúc chạy [migration 016](database/db/migrations/016-registration-period.sql). MySQL tự commit DDL. Dùng tài khoản quản trị để tạo trigger, không cần cấp thêm quyền cho ứng dụng.

```powershell
"SHOW COLUMNS FROM topic_registrations LIKE 'period_id';" | docker compose exec -T mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot "$MYSQL_DATABASE"'
# Chỉ chạy một lần khi truy vấn trên thành công và chưa có cột period_id
Get-Content -Raw database/db/migrations/016-registration-period.sql | docker compose exec -T mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot "$MYSQL_DATABASE"'
"SHOW INDEX FROM topic_registrations WHERE Key_name='uq_reg_student_pending_rank'; SHOW TRIGGERS LIKE 'topic_registrations';" | docker compose exec -T mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot "$MYSQL_DATABASE"'
```

Kiểm tra khóa duy nhất gồm `period_id` và `pending_rank_key`, đồng thời có trigger `trg_reg_period_bi`. Nếu thiếu thành phần sau khi chạy, kiểm tra lỗi migration trước khi cho phép ghi lại. Không cần xóa volume. Cập nhật backend để số nguyện vọng khác đang chờ chỉ tính trong đợt đang xét.

### Cách 1: Chạy toàn bộ bằng Docker (khuyên dùng — Linux, Windows, macOS)

Chỉ cần cài Docker Desktop (Windows/macOS) hoặc Docker Engine + Docker Compose (Linux), không cần cài Python:

```bash
docker compose up -d --build
```

Sau khi lệnh chạy xong, **không cần chạy thêm `uvicorn` hay lệnh khởi động nào khác** (container `thesis_backend` tự động chạy sẵn server web + API):

1. Lần đầu khởi tạo, đợi khoảng **15–40 giây** để MySQL nạp schema/seed và backend khởi động. Có thể kiểm tra trạng thái bằng:
   ```bash
   docker compose ps
   ```
   *(Thấy cả `thesis_mysql` và `thesis_backend` ở trạng thái `healthy` là sẵn sàng; xem log nếu cần bằng `docker compose logs -f backend`.)*
2. Mở trình duyệt truy cập:
   - **Giao diện web:** `http://127.0.0.1:8000/login.html` (đăng nhập bằng các tài khoản demo ở mục bên dưới)
   - **Swagger API Docs:** `http://127.0.0.1:8000/docs`
   - **Health check:** `http://127.0.0.1:8000/health`

Các lệnh hay dùng khác:
- Bật kèm Adminer (`http://127.0.0.1:8081`): `docker compose --profile tools up -d --build`
- Chạy unit test trong container: `docker compose exec backend python -m unittest discover -s tests -v`
- Dừng hệ thống (giữ dữ liệu DB): `docker compose down`
- Reset DB để nạp lại schema/seed mới: `docker compose down -v && docker compose up -d --build`

*(Nếu trước đó đã chạy riêng `database/docker-compose.yml`, chạy `cd database && docker compose down` trước khi bật stack ở thư mục gốc để tránh trùng tên container/cổng 3306.)*

### Cách 2: Chạy nhanh bằng script (Linux / macOS / WSL)

```bash
./run-demo.sh
```

Script tự kiểm tra `backend/.env` và `backend/.venv`, bật MySQL Docker, chờ database `healthy` rồi khởi chạy FastAPI kèm giao diện web. Hỗ trợ thêm `./run-demo.sh --reset-db` (nạp lại schema/seed mới), `./run-demo.sh --tools` (bật kèm Adminer), `./run-demo.sh --help`.

### Cách 3: Chạy thủ công (dev local)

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

Dữ liệu mẫu trong `database/db/init/03-seed-demo.sql` dùng chung mật khẩu **`Password@123`** (chỉ dùng cho môi trường dev/local).

Quy ước email: giảng viên `<tên>.<chữ cái đầu họ + tên đệm>@demo.edu.vn` (vd `duc.tv`); sinh viên thêm 6 số cuối MSSV, đuôi `@sis.demo.edu.vn` (vd `duc.nm224012`). Đề tài của đợt hiện tại lấy theo trang "Định hướng đề tài" của 7 giảng viên.

| Email | Vai trò | Ghi chú |
|---|---|---|
| `admin@demo.edu.vn` | `ADMIN` | Quản trị hệ thống |
| `ha.nguyen@demo.edu.vn` | `ACADEMIC_STAFF` | Giáo vụ khoa |
| `duc.tv@demo.edu.vn` | `LECTURER`, `HEAD_OF_DEPT` | Trần Vĩnh Đức — Chủ nhiệm Bộ môn An ninh mạng |
| `ngoc.tn@demo.edu.vn` | `LECTURER`, `HEAD_OF_DEPT` | Trần Nguyên Ngọc — Chủ nhiệm Bộ môn Hệ thống nhúng |
| `phuong.nh@demo.edu.vn` | `LECTURER`, `HEAD_OF_FACULTY` | Nguyễn Hồng Phương — giảng viên kiêm **Chủ nhiệm khoa KHMT** (vai trò gán cho demo): chốt / mở lại / mở khóa điểm hội đồng chủ đề KHMT |
| `vinh.lt@demo.edu.vn` | `LECTURER`, `HEAD_OF_FACULTY` | Lã Thế Vinh — giảng viên kiêm **Chủ nhiệm khoa KTMT** (vai trò gán cho demo): hội đồng chủ đề KTMT (ATKGS01, AIOT01) |
| `thanh.nt@demo.edu.vn` | `LECTURER` | Nguyễn Tiến Thành (KHMT) — có nguyện vọng chờ duyệt |
| `oanh.nt@demo.edu.vn` | `LECTURER` | Nguyễn Thị Oanh (KHMT) — có đề tài bị yêu cầu chỉnh sửa và bị từ chối |
| `trung.tt@demo.edu.vn` | `LECTURER` | Trịnh Thành Trung (KHMT) — có đề tài chờ duyệt |
| `lan.nth@demo.edu.vn`, `vui.lb@demo.edu.vn` | `LECTURER` | Khoa Kỹ thuật Máy tính |
| `quan.lm234906@sis.demo.edu.vn` | `STUDENT` | Chưa đăng ký nguyện vọng nào (demo đăng ký từ đầu) |
| `nam.lh224388@sis.demo.edu.vn` | `STUDENT` | Đang chờ duyệt NV1 + NV2 |
| `uyen.mp235218@sis.demo.edu.vn` | `STUDENT` | Đã được nhận vào đề tài |
| `duc.nm224012@sis.demo.edu.vn` | `STUDENT` | Nhóm đồ án đã có tiến độ, lịch bảo vệ, điểm (dữ liệu Sprint 4–5) |
| `thao.dp225036@sis.demo.edu.vn` | `STUDENT` | Bắt buộc đổi mật khẩu lần đầu |
| `kien.hv225172@sis.demo.edu.vn` | `STUDENT` | Đang bị khóa tạm thời 15 phút |

### Mốc thời gian của đợt hiện tại (HK 2026.1)

- Đề xuất đề tài: 23/11 – 05/12/2026 (đã đóng) · Đăng ký đề tài: **06/12 – 20/12/2026 (đang mở)**.
- Sprint 2 không cho hai mốc chồng nhau, nên giảng viên chỉ tạo đề tài **mới** trong mốc đề xuất (đề tài bị yêu cầu chỉnh sửa vẫn sửa được tới hết mốc đăng ký). Muốn demo tạo đề tài mới: đăng nhập giáo vụ, vào **Học kỳ & đợt đồ án**, dời mốc đề xuất sang ngày hiện tại (và mốc đăng ký ra sau).
- Sau khi demo, đưa dữ liệu về ban đầu: `docker compose down -v && docker compose up -d --build`.
