# Frontend

HTML + CSS + JavaScript thuần, không cần build.

## Chạy thử

Trang dùng `fetch` nên cần mở qua một server, không mở trực tiếp file:

```powershell
cd frontend
python -m http.server 5500
```

Rồi mở http://127.0.0.1:5500 (hoặc dùng Live Server của VS Code).

Chưa có backend vẫn xem được khung app bằng tham số `?preview=` (chỉ có tác dụng trên `localhost` / `127.0.0.1`):

- `dashboard.html?preview=STUDENT`
- `dashboard.html?preview=LECTURER`
- `dashboard.html?preview=HEAD_OF_DEPT`
- `dashboard.html?preview=ACADEMIC_STAFF`
- `dashboard.html?preview=ADMIN`

Toàn bộ thành phần giao diện có ở `styleguide.html`.

## Cấu trúc

```
css/
  variables.css        token: màu, chữ, khoảng cách, bo góc, chuyển động
  reset.css, global.css
  components/          button, form, card, badge, table, feedback (alert, modal, toast, empty), timeline
  layout/app-shell.css sidebar + thanh trên
  pages/               CSS riêng từng trang
  main.css             nạp tất cả phần chung — mỗi trang chỉ cần link file này + file của trang
js/
  icons.js     GPM.icon("users"), <svg data-icon="..."> + GPM.renderIcons()
  ui.js        GPM.esc, GPM.toast, GPM.openModal, GPM.confirm
  session.js   GPM.api, GPM.currentUser, GPM.hasRole, vai trò
  layout.js    GPM.mountShell({ active, title }) — dựng sidebar + thanh trên
  login.js     trang đăng nhập
```

## Làm một trang mới trong app

```html
<link rel="stylesheet" href="css/main.css">
...
<main class="app-main"><div class="page">
    <header class="page-header"><div><h1>Tài khoản</h1></div></header>
    ...
</div></main>
<script src="js/icons.js"></script>
<script src="js/ui.js"></script>
<script src="js/session.js"></script>
<script src="js/layout.js"></script>
<script>
    const user = GPM.mountShell({ active: "users", title: "Tài khoản" });
</script>
```

Link CSS / JS có đuôi `?v=...` để trình duyệt không dùng bản cũ đã lưu. Khi sửa file mà trình duyệt vẫn chạy bản cũ, đổi số này (hiện là `20261126c`) ở mọi trang HTML và trong `css/main.css` (thay hàng loạt một chuỗi).

Khai báo trang trong `PAGES` ở `js/layout.js` (và thêm id vào `NAV` nếu cần hiện ở sidebar). Trang có `ready: false` sẽ tạm trỏ tới `soon.html` ("Đang phát triển"); làm xong thì đổi thành `ready: true`. Link giữa các trang nên dùng `GPM.pageHref("id")`.

## Màn hình Sprint 2

| Trang | Task | Vai trò | Chức năng |
|---|---|---|---|
| `login.html` | S2.1 | Tất cả | Đăng nhập, báo lỗi sai mật khẩu / khoá 15 phút / vô hiệu hoá; tài khoản có `must_change_password` vào thẳng `profile.html#password` |
| `profile.html` | S2.1 | Tất cả | Xem thông tin tài khoản và vai trò; tự sửa số điện thoại; đổi mật khẩu (kiểm tra ≥ 8 ký tự, có chữ và số, khác mật khẩu cũ, nhập lại khớp); nhắc khi còn dùng mật khẩu nhà trường cấp. Xem thử: mật khẩu hiện tại là `Password@123` |
| `users.html` | S2.2 | Admin | Tìm, lọc theo vai trò và trạng thái, phân trang; thêm / sửa; gán nhiều vai trò; đặt lại mật khẩu; mở khoá; vô hiệu hoá / kích hoạt |
| `users-import.html` | S2.2 | Admin | Nhập từ .xlsx / .xls / .csv; kiểm tra từng dòng trước khi nhập (thiếu cột, email sai, trùng trong file, trùng tài khoản có sẵn, vai trò sai); tải file mẫu; tải danh sách lỗi |
| `semesters.html` | S2.3 | Giáo vụ, Admin | Tạo / sửa học kỳ, đặt học kỳ hiện tại; thêm / sửa đợt đồ án với 4 mốc; kiểm tra mốc nằm trong học kỳ và đúng thứ tự |
| `archive.html` | S2.4 | Tất cả | Chọn học kỳ đã kết thúc; xem mốc, đề tài, đồ án (tài khoản sinh viên không thấy điểm); link sang đề tài kỳ hiện tại |

Với `?preview=...`, các trang dùng dữ liệu mẫu trong `js/mock.js` (thêm / sửa được, giữ trong tab cho tới khi đóng; nút "Khôi phục dữ liệu mẫu" ở `styleguide.html` đưa về ban đầu). Bỏ `?preview` thì gọi API thật.

## Theo vai trò

- **Vai trò đang dùng:** người có nhiều vai trò (vd giảng viên kiêm chủ nhiệm bộ môn) chọn một vai trò ở nút "Vai trò" trên thanh trên. Menu, quyền xem trang và trang Tổng quan đổi theo vai trò đang chọn. `GPM.mountShell()` trả về người dùng với `roles = [vai trò đang dùng]`, `allRoles` = mọi vai trò.
- **Trang Tổng quan** có khối "trọng tâm" riêng: Sinh viên – đề tài & nguyện vọng; Giảng viên – đề tài của tôi; Chủ nhiệm bộ môn – đề tài chờ duyệt; Giáo vụ – tình hình các đợt; Admin – tài khoản cần chú ý.
- Khối của Sinh viên / Giảng viên / Chủ nhiệm bộ môn dùng dữ liệu Sprint 3. Ở chế độ xem thử hiện dữ liệu mẫu kèm nhãn "Xem trước Sprint 3"; ngoài chế độ xem thử hiện thông báo "có ở Sprint 3" cho tới khi nối API (`GPM.data.focus` trong `js/data.js`).
- Các trang Sprint 3 đã có trong menu với nhãn "Sắp có" (`ready: false` trong `PAGES`).

## API frontend đang gọi

Mọi lời gọi nằm trong `js/data.js`. Trong code viết `/api/...`; `GPM.api` (trong `js/session.js`) tự đổi thành `/api/v1/...` cho khớp backend FastAPI (`GPM.API_BASE`). Endpoint nào khác thì chỉ cần sửa `js/data.js`.

Chạy cùng backend: `uvicorn app.main:app` trong `backend/` rồi mở http://127.0.0.1:8000. Backend tự phục vụ thư mục `frontend/` nên không cần chạy server riêng.

**Backend đã có** (nhánh `feature/backend`):

| Phương thức & đường dẫn | Gửi | Nhận |
|---|---|---|
| `POST /api/v1/auth/login` | `{email, password}` | `{access_token, user: {id, full_name, email, phone, roles[], must_change_password}}`; lỗi 401 sai mật khẩu, 423 đang khoá |
| `GET /api/v1/semesters` | | `[{id, code, name, start_date, end_date, is_current}]` |
| `GET /api/v1/semesters/{id}/periods` | | `[{id, name, description, milestones: [{id, type, name, start_at, end_at}]}]` — frontend gọi cho từng học kỳ rồi ghép vào `periods` |
| `GET /api/v1/semesters/{id}/topics` | | `[{id, title, lecturer_name, max_students, status, ...}]` — trang Lưu trữ |
| `GET /api/v1/semesters/{id}/projects` | | `[{id, topic_id, topic_title, advisor_name, status, students[]}]` — trang Lưu trữ (số SV của đề tài tính từ đây) |

**Frontend cần, backend chưa có** — khi gọi, backend trả 404 "Not Found" / 405, trang hiện "Backend chưa có chức năng này" (thông báo trên Tổng quan thì hiện "Chưa có thông báo"):

| Phương thức & đường dẫn | Gửi | Nhận |
|---|---|---|
| `GET /api/v1/users` | | `[{id, email, full_name, user_code, phone, roles[], is_active, locked_until, created_at}]` |
| `POST /api/v1/users` | `{full_name, email, user_code, phone, roles[], password, must_change_password}` | user |
| `PUT /api/v1/users/{id}` | các trường cần đổi, `new_password` nếu đặt lại | user |
| `POST /api/v1/users/{id}/unlock` | | user |
| `POST /api/v1/users/import` | `{rows: [{line, email, full_name, user_code, phone, roles[]}]}` | `{total, success, errors: [{line, code, message}]}` |
| `POST /api/v1/semesters`, `PUT /api/v1/semesters/{id}` | `{code, name, start_date, end_date, is_current}` | semester |
| `POST /api/v1/semesters/{id}/periods`, `PUT /api/v1/periods/{id}` | `{name, description, milestones: [...]}` | period |
| `GET /api/v1/announcements` | | `[{id, source, title, body, pinned, created_at}]` — chỉ các thông báo vai trò người gọi được xem |
| trường `final_score` trong `/semesters/{id}/projects` | | điểm tổng kết (từ view `v_student_final_scores`); chưa có thì cột Điểm hiện "—" |

Trang Hồ sơ dùng `GET /api/v1/auth/me` (đã có) và cần thêm hai API:

| Phương thức & đường dẫn | Gửi | Nhận |
|---|---|---|
| `PATCH /api/v1/auth/me` | `{phone}` | user (như `/auth/me`) |
| `POST /api/v1/auth/change-password` | `{current_password, new_password}` | 204; đặt `must_change_password = 0`. Sai mật khẩu hiện tại trả **400** `{detail: "Mật khẩu hiện tại không đúng"}` — không dùng 401 vì frontend gặp 401 sẽ đăng xuất |

`/auth/me` nên trả thêm `user_code` để trang Hồ sơ hiện mã số (chưa có thì ẩn dòng này).

- Mã vai trò: `STUDENT`, `LECTURER`, `HEAD_OF_DEPT`, `ACADEMIC_STAFF`, `ADMIN` (nhận cả `HEAD_OF_DEPARTMENT`, `SYSTEM_ADMIN`).
- `milestones[].type`: `TOPIC_PROPOSAL`, `TOPIC_REGISTRATION`, `REPORT_SUBMISSION`, `DEFENSE` — theo bảng `period_milestones` trong `database/db/init/01-schema.sql`.
- Lỗi trả về dạng `{detail: "thông báo"}`; frontend hiện nguyên thông báo này.
- Đọc file Excel dùng thư viện SheetJS tải từ `cdn.sheetjs.com` khi người dùng chọn file .xlsx / .xls (CSV đọc trực tiếp, không cần thư viện).

## Quy tắc

- Chỉ dùng biến trong `variables.css`, không tự đặt mã màu hay cỡ chữ.
- Mỗi màn hình một nút chính (navy). Đỏ thương hiệu chỉ cho logo và vạch nhấn; nút đỏ chỉ cho thao tác không hoàn tác.
- Dữ liệu từ API luôn qua `GPM.esc()` trước khi đưa vào `innerHTML`.
- Badge trạng thái luôn kèm chữ, không chỉ dùng màu.
- Chữ tiếng Việt viết hoa đầu câu, không viết hoa toàn bộ, không dấu chấm than.

Phong cách giao diện tham khảo Notion: nền trắng, chữ đen ấm `#37352F`, font hệ thống (Segoe UI trên Windows, không cần tải font), nội dung 16px, nút / bảng / menu 14px, tiêu đề trang 40px đậm, nhãn trạng thái pastel, ít khung. Giữ riêng: nút chính màu navy và đỏ Bách Khoa cho logo / vạch nhấn.

Nguyên tắc thiết kế theo [unslop](https://github.com/heydamir/unslop) (Damir Sokolovsky, CC BY 4.0); icon theo [lucide](https://lucide.dev) (ISC).
