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

Link CSS / JS có đuôi `?v=...` để trình duyệt không dùng bản cũ đã lưu. Khi sửa file mà trình duyệt vẫn chạy bản cũ, đổi số này ở mọi trang HTML và trong `css/main.css` (thay hàng loạt một chuỗi).

Khai báo trang trong `PAGES` ở `js/layout.js` (và thêm id vào `NAV` nếu cần hiện ở sidebar). Trang có `ready: false` sẽ tạm trỏ tới `soon.html` ("Đang phát triển"); làm xong thì đổi thành `ready: true`. Link giữa các trang nên dùng `GPM.pageHref("id")`.

## Màn hình Sprint 2

| Trang | Task | Vai trò | Chức năng |
|---|---|---|---|
| `login.html` | S2.1 | Tất cả | Đăng nhập, báo lỗi sai mật khẩu / khoá 15 phút / vô hiệu hoá |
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

Mọi lời gọi nằm trong `js/data.js`. Nhóm backend đối chiếu danh sách này; endpoint nào khác thì chỉ cần sửa `js/data.js`.

| Phương thức & đường dẫn | Gửi | Nhận |
|---|---|---|
| `POST /api/auth/login` | `{email, password}` | `{access_token, user: {id, full_name, email, roles[], must_change_password}}` |
| `GET /api/users` | | `[{id, email, full_name, user_code, phone, roles[], is_active, locked_until}]` |
| `POST /api/users` | `{full_name, email, user_code, phone, roles[], password, must_change_password}` | user |
| `PUT /api/users/{id}` | các trường cần đổi, `new_password` nếu đặt lại | user |
| `POST /api/users/{id}/unlock` | | user |
| `POST /api/users/import` | `{rows: [{line, email, full_name, user_code, phone, roles[]}]}` | `{total, success, errors: [{line, code, message}]}` |
| `GET /api/semesters` | | `[{id, code, name, start_date, end_date, is_current, periods: [{id, name, description, milestones: [{type, start_at, end_at}]}]}]` |
| `POST /api/semesters`, `PUT /api/semesters/{id}` | `{code, name, start_date, end_date, is_current}` | semester |
| `POST /api/semesters/{id}/periods`, `PUT /api/periods/{id}` | `{name, description, milestones: [...]}` | period |
| `GET /api/announcements` | | `[{id, source, title, body, pinned, created_at}]` — chỉ các thông báo vai trò người gọi được xem |
| `GET /api/semesters/{id}/archive` | | `{topics: [{id, title, lecturer, max_students, registered, status}], projects: [{id, topic, advisor, students[], status, final_score}]}` |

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
