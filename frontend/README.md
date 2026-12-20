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
- `dashboard.html?preview=HEAD_OF_FACULTY`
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

Link CSS / JS có đuôi `?v=...` để trình duyệt không dùng bản cũ đã lưu. Khi sửa file mà trình duyệt vẫn chạy bản cũ, đổi số này (hiện là `20261206` ở các trang HTML; `css/main.css` vẫn nạp component bằng `20261130` vì các file đó chưa đổi) — thay hàng loạt một chuỗi.

Khai báo trang trong `PAGES` ở `js/layout.js` (và thêm id vào `NAV` nếu cần hiện ở sidebar). Trang có `ready: false` sẽ tạm trỏ tới `soon.html` ("Đang phát triển"); làm xong thì đổi thành `ready: true`. Link giữa các trang nên dùng `GPM.pageHref("id")`.

## Màn hình Sprint 2

| Trang | Task | Vai trò | Chức năng |
|---|---|---|---|
| `login.html` | S2.1 | Tất cả | Đăng nhập, báo lỗi sai mật khẩu / khoá 15 phút / vô hiệu hoá; tài khoản có `must_change_password` vào thẳng `profile.html#password` |
| `profile.html` | S2.1 | Tất cả | Xem thông tin tài khoản và vai trò (chỉ xem, Admin sửa ở trang Tài khoản); đổi mật khẩu (kiểm tra ≥ 8 ký tự, có chữ và số, khác mật khẩu cũ, nhập lại khớp); nhắc khi còn dùng mật khẩu nhà trường cấp. Xem thử: mật khẩu hiện tại là `Password@123` |
| `users.html` | S2.2 | Admin | Tìm, lọc theo vai trò và trạng thái, phân trang; thêm / sửa; chọn bộ môn và khoa phụ trách, xác nhận chuyển giao chức vụ, đặt lại mật khẩu; mở khoá; vô hiệu hoá / kích hoạt |
| `users-import.html` | S2.2 | Admin | Nhập SV hoặc GV có mã số và mã bộ môn từ .xlsx / .xls / .csv; kiểm tra từng dòng trước khi nhập (thiếu cột, email sai, trùng trong file, trùng tài khoản có sẵn, vai trò sai); tải file mẫu; tải danh sách lỗi |
| `semesters.html` | S2.3 | Giáo vụ, Admin | Tạo / sửa học kỳ, đặt học kỳ hiện tại; thêm / sửa đợt đồ án với 4 mốc; kiểm tra mốc nằm trong học kỳ và đúng thứ tự |
| `archive.html` | S2.4 | Tất cả | Chọn học kỳ đã kết thúc; xem mốc, đề tài, đồ án (tài khoản sinh viên không thấy điểm); link sang đề tài kỳ hiện tại |

Với `?preview=...`, các trang dùng dữ liệu mẫu trong `js/mock.js` (thêm / sửa được, giữ trong tab cho tới khi đóng; nút "Khôi phục dữ liệu mẫu" ở `styleguide.html` đưa về ban đầu). Bỏ `?preview` thì gọi API thật.

## Màn hình Sprint 3

Năm trang dùng chung `css/pages/topics.css` và `js/topic-ui.js` (khối báo mốc thời gian, số chỗ, lịch sử duyệt, mô tả thu gọn). Các trang này chỉ chạy với API thật (chưa có dữ liệu xem thử).

| Trang | Task | Vai trò | Chức năng |
|---|---|---|---|
| `topics.html` | S3.2 | Tất cả | Đề tài đã duyệt của đợt hiện tại, nhóm theo giảng viên (kiểu trang "Định hướng đề tài"); tìm kiếm có xếp hạng + tô chữ khớp; lọc theo khoa, giảng viên, còn chỗ / đã đủ, đề tài đã chọn. Sinh viên: nút **Thêm vào NV** đưa đề tài vào khung "Nguyện vọng của bạn" (bản nháp, sắp thứ tự / bỏ được), nút **Xem lại & gửi** |
| `registration.html` | S3.2 | Sinh viên | Bước xem lại & gửi + xem kết quả (không chọn đề tài ở đây — chọn ở `topics.html`). Tab "Đăng ký nguyện vọng" hiện bản nháp dạng thẻ: đổi thứ tự, bỏ, ghi chú / đề xuất cho giảng viên ≤ 250 ký tự, báo nguyện vọng không gửi được (đề tài vừa đủ / bị từ chối), **Gửi nguyện vọng**; tab "Nguyện vọng đã đăng ký" (trạng thái, phản hồi của giảng viên, huỷ). Khoá ngoài mốc đăng ký hoặc khi đã được nhận |

**Bản nháp nguyện vọng** (`GPM.prefDraft` trong `js/topic-ui.js`): lưu trên trình duyệt theo tài khoản + đợt (`localStorage`, khoá `gpm_pref_draft:<email>:<period_id>`), chỉ gửi lên backend khi bấm **Gửi nguyện vọng** (`PUT /api/registrations/me`). Bản nháp khác bản đã gửi thì Danh sách đề tài, Đăng ký nguyện vọng và Tổng quan hiện nhắc "chưa gửi". Đổi máy / trình duyệt thì bản nháp không đi theo (bản đã gửi thì có).
| `my-topics.html` | S3.1 | Giảng viên | Chọn chủ đề đang hoạt động có khoa phụ trách khi tạo và sửa đề tài. Đề xuất trong mốc đề xuất, sửa / xoá đề tài chưa duyệt, "Sửa và gửi lại" khi bộ môn yêu cầu, xem lịch sử duyệt và sinh viên đã nhận |
| `review-registrations.html` | S3.3 | Giảng viên | Nguyện vọng theo từng đề tài (nhận được ngay xếp trước, NV1 trước, ai đăng ký trước xếp trước); nguyện vọng đang chờ NV trên của sinh viên (`waiting_for_rank`) có nút Nhận mờ và ghi lý do; Nhận (hộp thoại nói rõ NV khác tự huỷ, đề tài đủ thì tự từ chối phần còn lại) / Từ chối (bắt buộc lý do) |
| `assign.html` | PB-09 | CNBM, Giáo vụ (chỉ xem) | Sinh viên toàn trường chưa có đề tài (chương trình / lớp, tình trạng nguyện vọng), lọc theo chương trình; CNBM **Phân công** vào đề tài còn chỗ của bộ môn mình — chỉ sau khi hết mốc đăng ký; tự tải lại khi quay lại tab |
| `topic-review.html` | S3.1 | Chủ nhiệm bộ môn | Tab theo trạng thái; Duyệt / Yêu cầu sửa / Từ chối (hai lựa chọn sau bắt buộc lý do); đánh dấu đề tài gửi lại sau chỉnh sửa; tỷ lệ chỗ trong đề tài của bộ môn đã có sinh viên, số sinh viên toàn trường chưa có đề tài |

## Theo vai trò

- **Vai trò đang dùng:** người có nhiều vai trò (vd giảng viên kiêm chủ nhiệm bộ môn) chọn một vai trò ở nút "Vai trò" trên thanh trên. Menu, quyền xem trang và trang Tổng quan đổi theo vai trò đang chọn. `GPM.mountShell()` trả về người dùng với `roles = [vai trò đang dùng]`, `allRoles` = mọi vai trò.
- **Trang Tổng quan** có khối "trọng tâm" riêng: Sinh viên – đề tài & nguyện vọng (đếm ngược hạn đăng ký khi chưa có đề tài); Giảng viên – đề tài của tôi và số nguyện vọng chờ duyệt; Chủ nhiệm bộ môn – đề tài chờ duyệt và số sinh viên đã có đề tài; Giáo vụ – tình hình các đợt; Admin – tài khoản cần chú ý.
- Khối của Sinh viên / Giảng viên / Chủ nhiệm bộ môn lấy dữ liệu API Sprint 3 (`GPM.data.focus` trong `js/data.js` đổi dữ liệu về dạng trang Tổng quan vẽ). Ở chế độ xem thử vẫn dùng dữ liệu mẫu, kèm nhãn "Dữ liệu mẫu".

## API frontend đang gọi

Mọi lời gọi nằm trong `js/data.js`. Trong code viết `/api/...`; `GPM.api` (trong `js/session.js`) đổi tiền tố `/api/` thành `GPM.API_BASE` (hiện là `/api`, khớp backend FastAPI nhánh `feature/backend`). Backend đổi tiền tố thì sửa `GPM.API_BASE`; endpoint nào khác thì chỉ cần sửa `js/data.js`.

Chạy cùng backend: `uvicorn app.main:app` trong `backend/` rồi mở http://127.0.0.1:8000. Backend tự phục vụ thư mục `frontend/` nên không cần chạy server riêng.

Backend đã có đủ API cho các màn hình Sprint 2 và Sprint 3:

| Phương thức & đường dẫn | Dùng ở | Gửi | Nhận |
|---|---|---|---|
| `POST /api/auth/login` | Đăng nhập | `{email, password}` | `{access_token, user: {id, full_name, email, phone, roles[], must_change_password}}`; 401 sai mật khẩu, 423 đang khoá, 403 vô hiệu hoá |
| `GET /api/auth/me` | Hồ sơ | | `{id, email, full_name, phone, roles[], must_change_password}` |
| `POST /api/auth/change-password` | Hồ sơ | `{current_password, new_password}` | đặt `must_change_password = 0`; sai mật khẩu hiện tại trả **400** (không dùng 401 vì frontend gặp 401 sẽ đăng xuất) |
| `GET /api/users` | Tài khoản | | `[{id, email, full_name, user_code, phone, roles[], is_active, locked_until, must_change_password, created_at}]` |
| `POST /api/users` | Tài khoản | `{full_name, email, user_code, phone, roles[], password, must_change_password}` | user |
| `PUT /api/users/{id}` | Tài khoản | các trường cần đổi, `new_password` nếu đặt lại | user |
| `POST /api/users/{id}/unlock` | Tài khoản | | user |
| `POST /api/users/import` | Nhập danh sách | `{rows: [{line, email, full_name, user_code, phone, roles[]}]}` | `{total, success, created: [{line, email, full_name, user_code, initial_password}], errors: [{line, code, message}]}` |
| `GET /api/semesters` | Học kỳ, Học kỳ cũ, Tổng quan | | `[{id, code, name, start_date, end_date, is_current, is_archived, periods: [{id, name, description, milestones: [...]}]}]` |
| `POST /api/semesters`, `PUT /api/semesters/{id}` | Học kỳ | `{code, name, start_date, end_date, is_current}` | semester |
| `POST /api/semesters/{id}/periods`, `PUT /api/periods/{id}` | Học kỳ | `{name, description, milestones: [...]}` | period |
| `GET /api/semesters/{id}/archive` | Học kỳ cũ | | Chỉ chọn kỳ có `is_archived = true`. `topics` gồm mọi trạng thái. `projects[].final_score` là điểm trung bình nhóm khi đủ điểm đã chốt, hiển thị `—` nếu chưa có. Tài khoản chỉ là sinh viên không thấy cột điểm. |
| `GET /api/announcements` | Tổng quan | | `[{id, source, title, body, pinned, created_at}]` — thông báo của người đang đăng nhập |
| `GET /api/topics` | Danh sách đề tài, Đăng ký nguyện vọng | | `{period, topics: [{id, title, description, required_skills, max_students, approved_count, pending_count, is_full, lecturer: {...}, department_name, my_registration}]}` |
| `GET /api/topics/mine` | Đề tài của tôi, Tổng quan | | như trên, mọi trạng thái, kèm `reviews[]`, `students[]` |
| `GET /api/topics/review` | Duyệt đề tài, Tổng quan | | như trên + `stats: [{students_total, students_with_topic}]` |
| `POST /api/topics`, `PUT /api/topics/{id}` | Đề tài của tôi | `{title, description, required_skills, max_students}` | topic |
| `DELETE /api/topics/{id}` | Đề tài của tôi | | 204 |
| `POST /api/topics/{id}/review` | Duyệt đề tài | `{decision, note}` | topic (kèm `reviews[]`) |
| `GET /api/registrations/me` | Đăng ký nguyện vọng, Tổng quan | | `{period, registrations[], accepted, can_edit, blocked_reason}` |
| `PUT /api/registrations/me` | Đăng ký nguyện vọng | `{preferences: [{topic_id, message}]}` | như GET |
| `POST /api/registrations/{id}/cancel` | Đăng ký nguyện vọng | | như GET |
| `GET /api/registrations/incoming` | Duyệt đăng ký | | `{period, topics: [{id, title, max_students, approved_count, is_full, registrations[]}]}` |
| `POST /api/registrations/{id}/decision` | Duyệt đăng ký | `{decision, note}` | như GET incoming |

`period` = `{id, name, semester_name, proposal, registration}`; mỗi mốc `{start_at, end_at, state: upcoming | open | closed}` hoặc `null`. Chi tiết quy tắc xem `backend/README.md`.

Trang Hồ sơ chỉ hiện mã số khi `/auth/me` có trả `user_code` (hiện chưa trả nên dòng này ẩn).

- Mã vai trò: `STUDENT`, `LECTURER`, `HEAD_OF_DEPT`, `HEAD_OF_FACULTY`, `ACADEMIC_STAFF`, `ADMIN` (nhận cả `HEAD_OF_DEPARTMENT`, `SYSTEM_ADMIN`).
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
