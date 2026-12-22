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

### Cách 1: Chạy toàn bộ bằng Docker (khuyên dùng — Linux, Windows, macOS)

Chỉ cần cài Docker Desktop (Windows/macOS) hoặc Docker Engine + Docker Compose (Linux), không cần cài Python:

```bash
docker compose up -d --build
```

Lần đầu chạy bản này, Docker tự tạo volume `mysql_demo` và nạp [schema](database/db/init/01-schema.sql), [dữ liệu tham chiếu](database/db/init/02-seed-reference.sql) và [dữ liệu demo](database/db/init/03-seed-demo.sql). Cả hai cách chạy MySQL bằng Compose đều dùng chung volume này. Không cần chạy SQL thủ công. Dữ liệu từ volume cũ không được nhập vào bản demo. Các lần khởi động sau giữ dữ liệu đã thay đổi.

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
- Đặt lại demo (**xóa dữ liệu MySQL và file đã nộp**): `docker compose down -v && docker compose up -d --build`

Nếu đang chạy MySQL riêng, từ thư mục gốc chạy `docker compose -f database/docker-compose.yml down` trước khi chuyển sang cách 1. Lệnh này giữ lại dữ liệu.

### Cách 2: Chạy nhanh bằng script (Linux / macOS / WSL)

```bash
./run-demo.sh
```

Script tự kiểm tra `backend/.env` và `backend/.venv`, chạy Compose từ thư mục gốc như cách 3, chờ MySQL `healthy` rồi khởi chạy FastAPI kèm giao diện web. Dùng `./run-demo.sh --tools` để bật Adminer hoặc `./run-demo.sh --help` để xem các tùy chọn. **`./run-demo.sh --reset-db` xóa dữ liệu MySQL dùng chung của cả ba cách chạy** rồi nạp lại dữ liệu mẫu.

### Cách 3: Chạy thủ công (dev local)

Chạy từng khối lệnh từ thư mục gốc của dự án.

#### 1. Khởi động MySQL (Docker)

```bash
docker compose -f database/docker-compose.yml up -d
docker compose -f database/docker-compose.yml ps
```

Đợi container `thesis_mysql` chuyển sang trạng thái `healthy`.

Có thể bật thêm Adminer quản lý DB tại `http://127.0.0.1:8081`:

```bash
docker compose -f database/docker-compose.yml --profile tools up -d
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

- Đề xuất đề tài: 23/11 – 05/12/2026 · Đăng ký đề tài: **06/12 – 20/12/2026**.
- Sprint 2 không cho hai mốc chồng nhau, nên giảng viên chỉ tạo đề tài **mới** trong mốc đề xuất (đề tài bị yêu cầu chỉnh sửa vẫn sửa được tới hết mốc đăng ký). Muốn demo tạo đề tài mới: đăng nhập giáo vụ, vào **Học kỳ & đợt đồ án**, dời mốc đề xuất sang ngày hiện tại (và mốc đăng ký ra sau).
- Để đặt lại demo và xóa cả file đã nộp, chạy ở thư mục gốc: `docker compose down -v && docker compose up -d --build`.
