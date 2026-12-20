# User Stories — Hệ thống Quản lý Đồ án Tốt nghiệp

> **Đầu mục quản lý dự án (4):** Tài liệu này tổng hợp đầy đủ **User Stories** và **Tiêu chí chấp nhận (Acceptance Criteria — AC)** cho toàn bộ **Hệ thống Quản lý Đồ án Tốt nghiệp**, được đối chiếu thống nhất từ:
- Mã nguồn thực tế (`backend/app/`, `frontend/`, `backend/tests/`) đã triển khai và kiểm thử trong **Sprint 2–4**;
- Lược đồ cơ sở dữ liệu và dữ liệu tham chiếu (`database/db/init/01-schema.sql`, `02-seed-reference.sql`, `03-seed-demo.sql`);
- Tài liệu đặc tả, backlog & sơ đồ hệ thống (`docs/Dac_ta_Yeu_cau_Sprint1_v2.xlsx`, `docs/product_backlog.md`, `docs/sprint3_*.md`, `docs/sprint4_backlog.md`, `docs/diagrams/`).

---

## 1. Danh sách Tác nhân (Actors)

| Vai trò | Mã vai trò (`roles.code`) | Trách nhiệm chính trong hệ thống |
| :--- | :--- | :--- |
| **Sinh viên** | `STUDENT` | Xem danh mục đề tài đã duyệt, đăng ký 1–3 nguyện vọng, theo dõi kết quả, thực hiện task, nộp báo cáo tiến độ/cuối kỳ, đặt lịch họp, xem lịch bảo vệ, xem điểm và tra cứu học kỳ cũ. |
| **Giảng viên** | `LECTURER` | Đề xuất/sửa/xóa đề tài, xét duyệt nguyện vọng sinh viên, tạo mốc & giao task, duyệt báo cáo, mở slot lịch họp, tham gia hướng dẫn / phản biện / hội đồng và chấm điểm. |
| **Chủ nhiệm bộ môn** | `HEAD_OF_DEPT` | Làm việc trong **bộ môn mình** (bộ môn của giảng viên ra đề): kiểm duyệt đề tài, phân công sinh viên toàn trường chưa có đề tài vào đề tài còn chỗ của bộ môn sau mốc đăng ký, xem tiến độ / báo cáo của bộ môn, theo dõi thống kê. Hội đồng bảo vệ: chỉ xem. |
| **Chủ nhiệm khoa** *(Sprint 5)* | `HEAD_OF_FACULTY` | Giảng viên kiêm, mỗi khoa (KHMT, KTMT) một người. Khoa gắn với **chủ đề đề tài**; chốt lịch / mở lại hội đồng bảo vệ và mở khóa điểm đã chốt của khoa mình. |
| **Giáo vụ Khoa** | `ACADEMIC_STAFF` | Một người chung cho 2 khoa. Quản lý học kỳ, đợt đồ án và các mốc thời gian; theo dõi sinh viên chưa có đề tài; lập / sửa / hủy hội đồng bảo vệ, xếp đồ án và chọn GV phản biện. |
| **Quản trị hệ thống** | `ADMIN` | Quản lý tài khoản, gán một hoặc nhiều vai trò (RBAC), mở khóa/vô hiệu hóa tài khoản, nhập danh sách SV/GV hàng loạt từ Excel/CSV và cấu hình học kỳ khi cần. |
| **Hệ thống bên ngoài** *(kế hoạch tích hợp)* | `Email`, `Google Meet / Teams` | Gửi email mật khẩu mặc định khi tạo/import tài khoản; tự động tạo liên kết họp trực tuyến cho các slot lịch họp. *(Trong bản MVP hiện tại: hệ thống trả `initial_password` một lần cho Admin, GV nhập tay link họp theo Q12 và gửi thông báo trong ứng dụng qua bảng `notifications`.)* |

> **Ghi chú về đa vai trò:** Một người dùng có thể kiêm nhiều vai trò trong bảng `user_roles` (ví dụ: Giảng viên kiêm Chủ nhiệm bộ môn, hoặc Giảng viên kiêm Chủ nhiệm khoa). Trên giao diện, người dùng chọn một vai trò hoạt động tại nút **Vai trò** ở thanh trên; menu, quyền xem trang và khối trọng tâm ở Tổng quan thay đổi theo vai trò đang chọn.

---

## 2. Bảng tổng hợp User Stories toàn hệ thống

| Mã US | Epic | Tên chức năng | Vai trò chính | Ưu tiên | Giai đoạn | Trạng thái |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| **US-1.1** | EP1 | Đăng nhập & khóa tạm thời | Mọi vai trò | Cao | Sprint 2 | Đã hoàn thành |
| **US-1.2** | EP1 | Xem hồ sơ cá nhân & đổi mật khẩu | Mọi vai trò | Cao | Sprint 2 | Đã hoàn thành |
| **US-1.3** | EP1 | Chuyển đổi vai trò & đăng xuất | Mọi vai trò | Trung bình | Sprint 2 | Đã hoàn thành |
| **US-1.4** | EP1 | Quản lý tài khoản & phân quyền | `ADMIN` | Cao | Sprint 2 | Đã hoàn thành |
| **US-1.5** | EP1 | Nhập tài khoản hàng loạt (Excel/CSV) | `ADMIN` | Cao | Sprint 2 | Đã hoàn thành |
| **US-2.1** | EP2 | Quản lý học kỳ & học kỳ hiện tại | `ACADEMIC_STAFF`, `ADMIN` | Cao | Sprint 2 | Đã hoàn thành |
| **US-2.2** | EP2 | Quản lý đợt đồ án & 4 mốc thời gian | `ACADEMIC_STAFF`, `ADMIN` | Cao | Sprint 2 | Đã hoàn thành |
| **US-2.3** | EP2 | Tra cứu học kỳ cũ (Lưu trữ) | Mọi vai trò | Trung bình | Sprint 2 | Đã hoàn thành |
| **US-3.1** | EP3 | Đề xuất, chỉnh sửa & xóa đề tài | `LECTURER` | Cao | Sprint 3 | Đã hoàn thành |
| **US-3.2** | EP3 | Duyệt đề tài thuộc bộ môn | `HEAD_OF_DEPT` | Cao | Sprint 3 | Đã hoàn thành |
| **US-3.3** | EP3 | Xem danh mục đề tài & bản nháp NV | Mọi vai trò / `STUDENT` | Cao | Sprint 3 | Đã hoàn thành |
| **US-3.4** | EP3 | Xem lại, gửi & hủy nguyện vọng 1–3 | `STUDENT` | Cao | Sprint 3 | Đã hoàn thành |
| **US-3.5** | EP3 | Xét duyệt nguyện vọng của sinh viên | `LECTURER` | Cao | Sprint 3 | Đã hoàn thành |
| **US-3.6** | EP3 | Phân công đề tài cho SV chưa có đề tài | `HEAD_OF_DEPT`, `ACADEMIC_STAFF` | Cao | Sprint 3 | Đã hoàn thành |
| **US-4.1** | EP4 | Xem trang Tổng quan (Dashboard) & khối trọng tâm | Mọi vai trò | Trung bình | Sprint 2–4 | Đã hoàn thành |
| **US-4.2** | EP4 | Chuông thông báo & đánh dấu đã đọc | Mọi vai trò | Trung bình | Sprint 2–4 | Đã hoàn thành |
| **US-5.1** | EP5 | Xem nhóm đồ án, tạo mốc tiến độ & giao task | `LECTURER` (quản lý), `STUDENT` / `HEAD_OF_DEPT` / `ACADEMIC_STAFF` (xem) | Cao | Sprint 4 | Đã hoàn thành |
| **US-5.2** | EP5 | Theo dõi, lọc & cập nhật trạng thái task | `STUDENT`, `LECTURER`, `ACADEMIC_STAFF`, `HEAD_OF_DEPT` | Cao | Sprint 4 | Đã hoàn thành |
| **US-5.3** | EP5 | Nộp & nộp lại báo cáo tiến độ, báo cáo cuối kỳ | `STUDENT` | Cao | Sprint 4 | Đã hoàn thành |
| **US-5.4** | EP5 | Xem lịch sử, nhận xét & duyệt báo cáo | `LECTURER`, `ACADEMIC_STAFF`, `HEAD_OF_DEPT` | Cao | Sprint 4 | Đã hoàn thành |
| **US-5.5** | EP5 | Tạo khung giờ, sửa & hủy slot lịch họp | `LECTURER` | Trung bình | Sprint 4 | Đã hoàn thành |
| **US-5.6** | EP5 | Xem lịch tuần, đặt & hủy lịch họp hướng dẫn | `STUDENT`, `LECTURER` | Trung bình | Sprint 4 | Đã hoàn thành |
| **US-6.1** | EP6 | Lập hội đồng, xếp phòng & lịch bảo vệ | `ACADEMIC_STAFF` | Cao | Sprint 5 | Đã hoàn thành |
| **US-6.2** | EP6 | Chốt lịch / mở lại hội đồng bảo vệ | `HEAD_OF_FACULTY` | Cao | Sprint 5 | Đã hoàn thành |
| **US-6.3** | EP6 | Xem thông tin & lịch bảo vệ | `STUDENT`, `LECTURER` | Cao | Sprint 5 | Đã hoàn thành |
| **US-6.4** | EP6 | Cấu hình barem & tiêu chí chấm điểm | `ACADEMIC_STAFF` | Trung bình | Sprint 5 | Ngoài phạm vi (backlog sau) |
| **US-6.5** | EP6 | Chấm điểm, chủ tịch chốt điểm, mở khóa điểm | `LECTURER`, `HEAD_OF_FACULTY` | Cao | Sprint 5 | Đã hoàn thành |
| **US-6.6** | EP6 | Xem điểm thành phần & điểm tổng kết | `STUDENT`, `LECTURER` (+ bảng điểm: Giáo vụ, Chủ nhiệm khoa, CNBM) | Cao | Sprint 5 | Đã hoàn thành |

> **Tổng quan tiến độ:** **27 / 28 User Stories đã hoàn thành** đầy đủ Backend, Frontend, Database và Unit Test (EP1–EP6, Sprint 2–5). **US-6.4** (giao diện cấu hình barem nhiều tiêu chí) chuyển sang backlog sau; Sprint 5 chấm theo 3 đầu điểm 0–10.

---

## 3. Chi tiết User Stories theo từng Epic

---

### EP1: Xác thực, Tài khoản & Phân quyền (RBAC) — *Sprint 2 (Đã hoàn thành)*

#### US-1.1: Đăng nhập hệ thống & cơ chế khóa tạm thời
- **Vai trò:** Mọi vai trò (`STUDENT`, `LECTURER`, `HEAD_OF_DEPT`, `HEAD_OF_FACULTY`, `ACADEMIC_STAFF`, `ADMIN`)
- **User Story:** Là một người dùng của trường, tôi muốn đăng nhập bằng email do trường cấp và mật khẩu để truy cập đúng không gian làm việc theo vai trò của mình.
- **Tiêu chí chấp nhận (AC):**
  1. Hỗ trợ đăng nhập bằng email trường cấp (`@*.edu` / `@*.edu.vn`, chuẩn hóa về chữ thường) và mật khẩu (tối đa 72 byte theo chuẩn `bcrypt`).
  2. Sai email hoặc sai mật khẩu trả `401 Unauthorized` với thông báo chung (*"Email hoặc mật khẩu không đúng"*), không tiết lộ tài khoản có tồn tại hay không.
  3. Nhập sai mật khẩu **3 lần liên tiếp** đối với tài khoản `ACTIVE`: hệ thống tăng `failed_login_count`, đặt `locked_until = NOW + 15 phút` và trả `423 Locked`.
  4. Tài khoản đang trong thời gian `locked_until` không thể đăng nhập và hiển thị thông báo tạm khóa (`423`).
  5. Tài khoản bị vô hiệu hóa (`status = DISABLED`) khi nhập đúng mật khẩu sẽ bị chặn (`403 Forbidden`) và thông báo liên hệ Giáo vụ khoa / Quản trị hệ thống; tài khoản chưa có vai trò cũng trả `403`.
  6. Đăng nhập thành công: đặt lại `failed_login_count = 0`, `locked_until = NULL`, cập nhật `last_login_at`, cấp **JWT Access Token** kèm danh sách `roles` và cờ `must_change_password`.
  7. Nếu `must_change_password = true`, giao diện tự động chuyển thẳng sang trang đổi mật khẩu (`profile.html#password`); ngược lại chuyển vào `dashboard.html`.
- **Tham chiếu:** `frontend/login.html`, `POST /api/auth/login`, bảng `users`, `user_roles`, `roles`.

#### US-1.2: Xem hồ sơ cá nhân & đổi mật khẩu
- **Vai trò:** Mọi vai trò
- **User Story:** Là một người dùng đã đăng nhập, tôi muốn xem thông tin tài khoản và đổi mật khẩu (đặc biệt khi dùng mật khẩu mặc định) để đảm bảo an toàn cho tài khoản của mình.
- **Tiêu chí chấp nhận (AC):**
  1. Hiển thị họ tên, email, danh sách tất cả vai trò, số điện thoại (và mã số nếu API trả về) ở chế độ chỉ đọc; nhắc liên hệ Giáo vụ/Admin khi cần sửa thông tin hành chính.
  2. Khi `must_change_password = true` (tạo mới, nhập danh sách hoặc đặt lại mật khẩu), người dùng chỉ được xem hồ sơ, đổi mật khẩu hoặc đăng xuất. API nghiệp vụ trả `403` kể cả với phiên đang mở. Sau khi đổi thành công, hệ thống đưa người dùng về Tổng quan.
  3. Đổi mật khẩu yêu cầu nhập mật khẩu hiện tại, mật khẩu mới và xác nhận mật khẩu mới (có nút hiện/ẩn mật khẩu).
  4. Chính sách mật khẩu mới: tối thiểu **8 ký tự**, tối đa 72 byte, gồm **cả chữ cái và chữ số**, và phải **khác mật khẩu hiện tại**.
  5. Nhập sai mật khẩu hiện tại trả `400 Bad Request` (không trả `401` để tránh đăng xuất nhầm phiên làm việc).
  6. Đổi thành công: lưu hash `bcrypt` mới, cập nhật `must_change_password = 0` và ẩn cảnh báo mật khẩu mặc định.
- **Tham chiếu:** `frontend/profile.html`, `GET /api/auth/me`, `POST /api/auth/change-password`.

#### US-1.3: Chuyển đổi vai trò làm việc, kiểm soát quyền truy cập & đăng xuất
- **Vai trò:** Mọi vai trò
- **User Story:** Là một người dùng có thể kiêm nhiều vai trò (ví dụ Giảng viên kiêm Chủ nhiệm bộ môn), tôi muốn chuyển đổi vai trò làm việc linh hoạt và chỉ nhìn thấy các chức năng thuộc thẩm quyền để thao tác chính xác, không nhầm ngữ cảnh.
- **Tiêu chí chấp nhận (AC):**
  1. Sidebar tự động ẩn các mục không thuộc vai trò đang hoạt động.
  2. Người có từ 2 vai trò trở lên có nút **Vai trò** trên thanh topbar để chuyển đổi ngữ cảnh; nếu trang hiện tại không dành cho vai trò mới, tự động điều hướng về `dashboard.html`.
  3. Truy cập trực tiếp URL trang không thuộc vai trò được phép hiển thị màn hình thông báo *"Bạn không có quyền xem trang này"* (gợi ý chuyển vai trò nếu tài khoản có vai trò phù hợp).
  4. Backend kiểm tra JWT (`401`) và vai trò qua `require_roles(...)` (`403`) độc lập với Frontend; khi nhận `401` ở mọi API trừ login, Frontend tự động xóa phiên và chuyển về `login.html`.
  5. Người dùng có thể bấm **Đăng xuất** ở menu tài khoản để xóa token và quay về `login.html`.
- **Tham chiếu:** `frontend/js/layout.js`, `frontend/js/session.js`, `backend/app/api/dependencies.py`.

#### US-1.4: Quản lý tài khoản & phân quyền người dùng
- **Vai trò:** Quản trị hệ thống (`ADMIN`)
- **User Story:** Là Quản trị hệ thống, tôi muốn xem, tìm kiếm, tạo mới, chỉnh sửa, gán vai trò, đặt lại mật khẩu, mở khóa và vô hiệu hóa/kích hoạt tài khoản để kiểm soát toàn bộ người dùng trong hệ thống.
- **Tiêu chí chấp nhận (AC):**
  1. Hiển thị danh sách tài khoản có phân trang (10 dòng/trang), tìm kiếm theo họ tên/email/mã số, lọc theo vai trò và trạng thái (`Hoạt động` / `Khóa tạm thời` / `Vô hiệu hóa`), kèm số liệu tổng tài khoản, số SV, số GV và số tài khoản cần xử lý.
  2. Tạo tài khoản mới bắt buộc: họ tên (≤ 150 ký tự), email `.edu`/`.edu.vn` duy nhất, ít nhất 1 vai trò, mật khẩu ban đầu (có nút sinh mật khẩu ngẫu nhiên ≥ 8 ký tự gồm chữ & số, tự bật `must_change_password = true`). Mã số (≤ 20 ký tự, duy nhất) và bộ môn bắt buộc với SV/GV, kể cả người kiêm chức vụ. Admin và Giáo vụ không kiêm SV/GV có thể để trống mã số. Số điện thoại tùy chọn.
  3. Sửa tài khoản cho phép cập nhật thông tin, gán nhiều vai trò cùng lúc, hoặc tick **Đặt lại mật khẩu** (tự động đặt `must_change_password = 1`).
  4. Tự động đồng bộ bảng `student_profiles` / `lecturer_profiles` theo vai trò và bộ môn. Một tài khoản dùng một loại hồ sơ SV hoặc GV. Chặn xóa/đổi hồ sơ nếu tài khoản đã liên kết đề tài hoặc đồ án (`409`).
  5. Hỗ trợ **Mở khóa** tài khoản đang bị khóa tạm (`failed_login_count = 0`, `locked_until = NULL`) và **Vô hiệu hóa / Kích hoạt lại** (`ACTIVE` ↔ `DISABLED`, giữ nguyên dữ liệu lịch sử).
  6. Chặn Admin tự vô hiệu hóa tài khoản của chính mình và chặn tự bỏ vai trò `ADMIN` của chính mình (`400`).
  7. Chủ nhiệm bộ môn và Chủ nhiệm khoa tự động kiêm Giảng viên. Mỗi bộ môn và mỗi khoa có tối đa một Chủ nhiệm. Phạm vi bộ môn theo hồ sơ GV, khoa phụ trách theo `faculties.head_id`, độc lập với bộ môn.
  8. Admin xác nhận chuyển giao trên tài khoản người nhận trước khi gỡ chức vụ, đổi bộ môn của CNBM hoặc vô hiệu hóa người đang phụ trách. Người cũ giữ vai trò GV và các quyền khác. Quyền Chủ nhiệm khoa chỉ bị gỡ khi không còn phụ trách khoa nào. Nếu người phụ trách đã thay đổi, từ chối toàn bộ giao dịch (`409`).
- **Tham chiếu:** `GET /api/users/units`, `frontend/users.html`, `GET/POST /api/users`, `PUT /api/users/{id}`, `POST /api/users/{id}/unlock`, bảng `users`, `user_roles`, `student_profiles`, `lecturer_profiles`.

#### US-1.5: Nhập danh sách người dùng hàng loạt từ Excel / CSV
- **Vai trò:** Quản trị hệ thống (`ADMIN`)
- **User Story:** Là Quản trị hệ thống, tôi muốn nhập danh sách sinh viên và giảng viên từ file Excel hoặc CSV kèm kiểm tra lỗi từng dòng để khởi tạo tài khoản hàng loạt nhanh chóng và chính xác.
- **Tiêu chí chấp nhận (AC):**
  1. Quy trình 3 bước rõ ràng: **(1) Chọn file** → **(2) Xem trước & kiểm tra** → **(3) Kết quả nhập**.
  2. Hỗ trợ kéo thả hoặc chọn file `.xlsx`, `.xls`, `.csv` (dung lượng ≤ 5 MB, tối đa 2.000 dòng dữ liệu); cung cấp nút **Tải file mẫu CSV** (UTF-8 BOM mở đúng tiếng Việt trên Excel).
  3. Các cột bắt buộc gồm `email`, `ho_ten`, `vai_tro`, `ma_so` và `ma_bo_mon`. Hỗ trợ bí danh cột và tên vai trò tiếng Việt/tiếng Anh. Mỗi dòng chỉ được nhập một vai trò Sinh viên hoặc Giảng viên. Số điện thoại tùy chọn.
  4. Kiểm tra và báo lỗi từng dòng trước khi nhập: thiếu cột bắt buộc, thiếu họ tên/email/vai trò, email không phải đuôi `.edu`/`.edu.vn`, trùng email hoặc trùng mã số (trong file hoặc đã tồn tại trong DB), sai định dạng mã số, vai trò không hợp lệ, thiếu mã số hoặc mã bộ môn không tồn tại. Admin bổ nhiệm chức vụ riêng trên giao diện quản lý tài khoản.
  5. Cho phép nhập các dòng hợp lệ và bỏ qua dòng lỗi; mỗi tài khoản tạo mới được sinh mật khẩu tạm ngẫu nhiên (`must_change_password = 1`) và trả về một lần duy nhất trong danh sách `created[].initial_password` để Admin cấp cho người dùng *(tích hợp dịch vụ gửi Email SMTP tự động được quy hoạch ở giai đoạn mở rộng)*.
  6. Lưu lịch sử đợt nhập vào `user_import_batches` và chi tiết từng dòng lỗi vào `user_import_errors` (`DUPLICATE_EMAIL`, `DUPLICATE_CODE`, `INVALID_FORMAT`, `OTHER` + `raw_data` JSON).
  7. Bước kết quả hiển thị số dòng thành công/lỗi và cho phép **Tải danh sách lỗi (.csv)** để Admin sửa lại.
- **Tham chiếu:** `frontend/users-import.html`, `POST /api/users/import`, bảng `user_import_batches`, `user_import_errors`.

---

### EP2: Quản lý Học kỳ, Đợt đồ án & Lưu trữ — *Sprint 2 (Đã hoàn thành)*

#### US-2.1: Quản lý học kỳ & đánh dấu học kỳ hiện tại
- **Vai trò:** Giáo vụ Khoa (`ACADEMIC_STAFF`), Quản trị hệ thống (`ADMIN`)
- **User Story:** Là Giáo vụ Khoa, tôi muốn tạo, cập nhật các học kỳ và đánh dấu học kỳ hiện tại để tổ chức quản lý đồ án tách biệt theo từng kỳ học.
- **Tiêu chí chấp nhận (AC):**
  1. Tạo/sửa học kỳ với: Mã học kỳ (5 chữ số duy nhất, vd `20261`, tự gợi ý tên `Học kỳ 2026.1`), Tên học kỳ, Ngày bắt đầu, Ngày kết thúc (`end_date > start_date`), tùy chọn *Đặt làm học kỳ hiện tại* (`is_current`).
  2. Tại một thời điểm chỉ tồn tại **tối đa 01 học kỳ hiện tại** (được bảo đảm ở DB qua `UNIQUE uq_semesters_one_current`); khi đánh dấu học kỳ mới là hiện tại, học kỳ hiện tại cũ tự bỏ đánh dấu.
  3. Khi sửa ngày bắt đầu/kết thúc học kỳ, hệ thống chặn (`400`) nếu có bất kỳ mốc thời gian nào của các đợt đồ án thuộc học kỳ đó bị nằm ngoài khoảng ngày mới.
  4. Hiển thị danh sách học kỳ kèm badge trạng thái (`Hiện tại`, `Đang diễn ra`, `Sắp tới`, `Đã kết thúc`) và số đợt đồ án.
- **Tham chiếu:** `frontend/semesters.html`, `GET/POST /api/semesters`, `GET /api/semesters/current`, `PUT /api/semesters/{id}`, bảng `semesters`.

#### US-2.2: Quản lý đợt đồ án & thiết lập các mốc thời gian
- **Vai trò:** Giáo vụ Khoa (`ACADEMIC_STAFF`), Quản trị hệ thống (`ADMIN`)
- **User Story:** Là Giáo vụ Khoa, tôi muốn tạo các đợt đồ án trong học kỳ và thiết lập các mốc thời gian để kiểm soát tự động thời điểm đề xuất, đăng ký, nộp báo cáo và bảo vệ.
- **Tiêu chí chấp nhận (AC):**
  1. Mỗi đợt thuộc một học kỳ, tên đợt là duy nhất trong học kỳ đó (`409` nếu trùng), có thể kèm mô tả (≤ 500 ký tự).
  2. Cấu hình 4 mốc thời gian chuẩn (`period_milestones`):
     - `TOPIC_PROPOSAL` (*GV đề xuất đề tài*) — bắt buộc trên UI;
     - `TOPIC_REGISTRATION` (*Sinh viên đăng ký đề tài*) — bắt buộc trên UI;
     - `REPORT_SUBMISSION` (*Nộp báo cáo cuối kỳ*) — tùy chọn;
     - `DEFENSE` (*Bảo vệ trước hội đồng*) — tùy chọn.
  3. Mọi mốc phải có `end_at > start_at`, không trùng loại mốc trong cùng đợt, và nằm hoàn toàn trong khoảng `[start_date, end_date]` của học kỳ.
  4. Ràng buộc thứ tự nghiệp vụ không chồng chéo: `TOPIC_PROPOSAL.end_at <= TOPIC_REGISTRATION.start_at`, `TOPIC_REGISTRATION.end_at <= REPORT_SUBMISSION.start_at`, `REPORT_SUBMISSION.end_at <= DEFENSE.start_at`.
  5. Thời gian các mốc tự động chi phối trạng thái `upcoming | open | closed` cho toàn bộ chức năng đề xuất, đăng ký và phân công đề tài.
- **Tham chiếu:** `frontend/semesters.html`, `POST /api/semesters/{id}/periods`, `PUT /api/periods/{id}`, bảng `thesis_periods`, `period_milestones`.

#### US-2.3: Tra cứu học kỳ cũ (Lưu trữ chỉ đọc)
- **Vai trò:** Mọi vai trò
- **User Story:** Là người dùng hệ thống, tôi muốn tra cứu danh sách đề tài, đồ án và mốc thời gian của các học kỳ đã kết thúc để tham khảo và đối chiếu dữ liệu lịch sử.
- **Tiêu chí chấp nhận (AC):**
  1. Chỉ hiển thị học kỳ có `is_archived = true` ở chế độ chỉ đọc. Học kỳ phải hết ngày kết thúc theo giờ Việt Nam và không còn là học kỳ hiện tại. API lưu trữ trả `400` nếu chưa đủ điều kiện, `404` nếu không tìm thấy học kỳ.
   - Sau khi kiểm tra quyền, API ghi phải kiểm tra học kỳ của bản ghi trong cùng giao dịch. Khi học kỳ đã lưu trữ, trả `409` kèm thông báo “Học kỳ đã được lưu trữ. Không thể thay đổi dữ liệu của học kỳ này.” Không cho sửa hoặc kích hoạt lại học kỳ, thêm/sửa đợt, thay đổi đề tài, nguyện vọng, phân công, đồ án, tiến độ, báo cáo, lịch họp gắn với đồ án, hội đồng hoặc điểm (kể cả mở khóa). Không phát sinh thông báo nghiệp vụ khi từ chối. Các kỳ chưa lưu trữ vẫn áp dụng quy định từng nghiệp vụ.
  2. Hỗ trợ mở trực tiếp một học kỳ qua URL (`archive.html?semester={id}`).
  3. Hiển thị thông tin học kỳ, timeline mốc thời gian và 2 tab dữ liệu có thanh tìm kiếm không phân biệt dấu:
     - Tab **Đề tài** hiển thị tên đề tài, giảng viên, số SV đã đăng ký / tối đa và trạng thái. Mọi vai trò đều xem được tất cả trạng thái, kể cả chờ duyệt, yêu cầu sửa, từ chối và đã đóng.
     - Tab **Đồ án** hiển thị tên đồ án, danh sách SV, GVHD, trạng thái và điểm trung bình nhóm. Hệ thống lấy trung bình điểm tổng kết chính thức của từng thành viên, làm tròn đến hai chữ số thập phân theo `ROUND_HALF_UP`. Chỉ hiển thị điểm khi hội đồng đã chốt và đủ phiếu đã duyệt cho cả nhóm. Các trường hợp còn lại hiển thị `—`.
  4. Với tài khoản chỉ có vai trò `STUDENT`, API trả `final_score = null` và giao diện ẩn cột điểm.
- **Tham chiếu:** `frontend/archive.html`, `GET /api/semesters/{id}/archive`, `GET /api/semesters/{id}/topics`, `GET /api/semesters/{id}/projects`.

---

### EP3: Đề xuất, Duyệt, Đăng ký Nguyện vọng & Phân công Đề tài — *Sprint 3 (Đã hoàn thành)*

#### US-3.1: Đề xuất, chỉnh sửa và xóa đề tài
- **Vai trò:** Giảng viên (`LECTURER`)
- **User Story:** Là Giảng viên, tôi muốn tạo đề xuất đề tài mới, chỉnh sửa hoặc gửi lại đề tài theo yêu cầu của bộ môn và xóa đề tài chưa duyệt để sinh viên có danh mục đề tài chất lượng để lựa chọn.
- **Tiêu chí chấp nhận (AC):**
  1. Chỉ Giảng viên có hồ sơ giảng viên (`lecturer_profiles`) mới được tạo đề tài; đề tài tự động gắn với đợt đồ án hiện tại và bộ môn của giảng viên. Khoa phụ trách hội đồng được xác định theo chủ đề đề tài.
  2. Khi tạo, sửa hoặc gửi lại, GV phải chọn chủ đề đang hoạt động và có khoa phụ trách. Các trường khác gồm Tên đề tài (5–255 ký tự), Mô tả (20–5.000 ký tự), Yêu cầu kỹ năng (tùy chọn, ≤ 500 ký tự), Số SV tối đa (**1–5 sinh viên**).
  3. Trạng thái mặc định khi gửi là `PENDING_APPROVAL` (không tách trạng thái nháp để tránh đề tài kẹt); hệ thống tự gửi thông báo `TOPIC_SUBMITTED` tới các CNBM cùng bộ môn.
  4. **Ràng buộc theo mốc thời gian:**
     - Tạo mới đề tài và sửa đề tài đang `PENDING_APPROVAL`: chỉ thực hiện trong mốc **Đề xuất đề tài (`TOPIC_PROPOSAL`)** (sửa khi chờ duyệt không gửi lại thông báo lặp cho CNBM).
     - Sửa và gửi lại đề tài `REVISION_REQUESTED`: được phép tới **hết mốc đăng ký (`TOPIC_REGISTRATION`)**; sau khi lưu, đề tài quay về `PENDING_APPROVAL` và thông báo lại CNBM.
  5. Chỉ chủ đề tài mới được sửa/xóa đề tài của mình (`403` nếu GV khác); chỉ xóa được đề tài ở trạng thái `PENDING_APPROVAL`, `REVISION_REQUESTED` hoặc `REJECTED` và **chưa có sinh viên nào đăng ký** (xóa luôn `topic_reviews` liên quan).
  6. Trang *Đề tài của tôi* sắp xếp ưu tiên đề tài `REVISION_REQUESTED` lên đầu, hiển thị rõ hộp lý do từ chối/yêu cầu sửa, danh sách sinh viên đã nhận, số NV chờ duyệt và lịch sử duyệt.
- **Tham chiếu:** `frontend/my-topics.html`, `GET /api/topics/mine`, `POST /api/topics`, `PUT/DELETE /api/topics/{id}`, bảng `topics`, `topic_reviews`.

#### US-3.2: Duyệt đề tài thuộc bộ môn
- **Vai trò:** Chủ nhiệm bộ môn (`HEAD_OF_DEPT`)
- **User Story:** Là Chủ nhiệm bộ môn, tôi muốn xem xét và duyệt, yêu cầu chỉnh sửa hoặc từ chối các đề tài của giảng viên trong bộ môn mình để đảm bảo chất lượng và phạm vi đồ án trước khi công bố cho sinh viên.
- **Tiêu chí chấp nhận (AC):**
  1. Chỉ hiển thị và cho phép duyệt các đề tài thuộc **đúng bộ môn** của CNBM đang đăng nhập (`403` nếu khác bộ môn).
  2. Giao diện phân 4 tab theo trạng thái (`Chờ duyệt`, `Cần chỉnh sửa`, `Đã duyệt`, `Từ chối`), hỗ trợ tìm kiếm theo tên đề tài/giảng viên/kỹ năng; tab *Chờ duyệt* xếp đề tài gửi sớm nhất lên đầu và gắn nhãn *"Gửi lại sau chỉnh sửa"* (tự mở lịch sử duyệt) nếu đề tài từng được xét trước đó.
  3. Hiển thị thống kê: tổng số đề tài của bộ môn, tỷ lệ **chỗ trong đề tài đã duyệt của bộ môn đã có sinh viên (`seats_taken / seats_total`)**, và liên kết số **sinh viên toàn trường chưa có đề tài (`students_unassigned`)**.
  4. Chỉ duyệt được đề tài đang `PENDING_APPROVAL` (`409` nếu đã xử lý). Khi phê duyệt, hệ thống kiểm tra lại chủ đề. Nếu thiếu chủ đề, chủ đề đã ngừng hoạt động hoặc chưa được gán khoa, trả `400` và giữ trạng thái chờ duyệt. CNBM vẫn có thể yêu cầu sửa hoặc từ chối. Việc duyệt không bị khóa theo mốc thời gian.
  5. Ba quyết định: `APPROVED` (ghi chú tùy chọn → công bố ngay trên danh mục đề tài cho sinh viên), `REVISION_REQUESTED` và `REJECTED` (**bắt buộc nhập lý do** ≤ 1.000 ký tự, kiểm tra cả ở Pydantic và DB `CHECK chk_topic_reviews_note`).
  6. Mỗi lần duyệt đều lưu 1 bản ghi lịch sử vào `topic_reviews` và gửi thông báo `TOPIC_REVIEWED` kèm ghi chú cho giảng viên ra đề.
- **Tham chiếu:** `frontend/topic-review.html`, `GET /api/topics/review`, `POST /api/topics/{id}/review`, bảng `topics`, `topic_reviews`, `notifications`.

#### US-3.3: Xem danh mục đề tài & soạn bản nháp nguyện vọng
- **Vai trò:** Mọi vai trò (chọn nguyện vọng dành riêng cho `STUDENT`)
- **User Story:** Là Sinh viên (hoặc người dùng khác), tôi muốn tìm kiếm, lọc danh sách đề tài đã duyệt theo giảng viên và chọn tối đa 3 đề tài vào giỏ nguyện vọng nháp để cân nhắc sắp xếp thứ tự ưu tiên trước khi gửi chính thức.
- **Tiêu chí chấp nhận (AC):**
  1. Chỉ hiển thị các đề tài có trạng thái `APPROVED` của đợt hiện tại, nhóm theo từng giảng viên hướng dẫn (hiển thị khoa, chuyên môn, email).
  2. Tìm kiếm không phân biệt dấu tiếng Việt, **xếp hạng kết quả theo độ liên quan** (tên đề tài > tên giảng viên > kỹ năng > mô tả) và **tô sáng từ khớp**; bộ lọc theo Khoa, Giảng viên, Tình trạng (`Còn chỗ` / `Đã đủ`), và *Đề tài tôi đã chọn* (với SV).
  3. Đối với Sinh viên trong mốc đăng ký và chưa được nhận vào đề tài nào:
     - Có nút **Thêm vào NV1/NV2/NV3** ở đề tài còn chỗ và chưa bị giảng viên từ chối; khi đủ 3 NV thì các đề tài khác vô hiệu hóa nút với nhãn *"Đã đủ 3 nguyện vọng"*.
     - Khung **Nguyện vọng của bạn** cho phép đổi thứ tự ưu tiên (↑/↓), bỏ đề tài, hiển thị trạng thái *Chưa gửi* / *Đã gửi* và nút **Xem lại & gửi**.
  4. Bản nháp được lưu cục bộ trên trình duyệt (`localStorage` theo `email + period_id`); giảng viên chưa thấy cho tới khi sinh viên bấm gửi chính thức. Khi bản nháp khác bản đã gửi, hệ thống hiện cảnh báo *"chưa gửi"* ở Danh sách đề tài, Đăng ký nguyện vọng và Tổng quan.
- **Tham chiếu:** `frontend/topics.html`, `GET /api/topics`, `frontend/js/topic-ui.js`.

#### US-3.4: Xem lại, gửi và hủy nguyện vọng 1–3
- **Vai trò:** Sinh viên (`STUDENT`)
- **User Story:** Là Sinh viên, tôi muốn xem lại danh sách 1–3 nguyện vọng theo thứ tự ưu tiên, viết ghi chú hoặc đề xuất hướng làm cho từng giảng viên, gửi đăng ký và theo dõi phản hồi hoặc hủy nguyện vọng khi cần.
- **Tiêu chí chấp nhận (AC):**
  1. Chỉ được gửi/sửa/hủy nguyện vọng khi **mốc Đăng ký đề tài đang mở (`open`)** và sinh viên **chưa được nhận** vào đồ án nào trong đợt.
     - Mỗi sinh viên chỉ có một nguyện vọng `PENDING` cho mỗi thứ hạng trong **cùng đợt**. Nguyện vọng còn chờ ở đợt khác không chặn đăng ký và không được tính vào số nguyện vọng khác đang chờ của đợt này. Khi sinh viên được nhận, giữ nguyên dữ liệu các đợt khác.
  2. Tab **Đăng ký nguyện vọng** nạp bản nháp từ Danh sách đề tài (không chọn đề tài mới tại đây), cho phép đổi thứ tự NV1–NV3, bỏ NV, nhập **Ghi chú / đề xuất ý tưởng ≤ 250 ký tự** cho mỗi NV, hoặc bấm **Huỷ thay đổi** để quay về bản đã gửi.
  3. Báo trước ngay trên thẻ NV nếu đề tài vừa đủ chỗ, không còn mở hoặc đã từng từ chối sinh viên; yêu cầu từ **1 đến 3 đề tài không trùng lặp** (`422`/`400` nếu vi phạm).
  4. Bấm **Gửi nguyện vọng** (`PUT /api/registrations/me`): thay thế toàn bộ các NV đang `PENDING` bằng danh sách mới theo thứ tự rank 1..3 (giữ nguyên `created_at` của các đề tài vẫn giữ lại để không bị tụt thứ tự xếp hàng; không ảnh hưởng các NV đã xử lý).
  5. Tab **Nguyện vọng đã đăng ký** hiển thị trạng thái (`Chờ giảng viên duyệt`, `Được nhận`, `Bị từ chối`, `Đã huỷ`), phản hồi/lý do của giảng viên, ghi chú *"Được xét sau khi NV trên có kết quả"* nếu có NV ưu tiên cao hơn đang chờ, và nút **Huỷ** từng NV đang `PENDING` (chuyển sang `CANCELLED` với ghi chú *"Sinh viên tự huỷ"* — sau khi hủy vẫn có thể chọn lại đề tài đó nếu mốc còn mở).
  6. Khi đã được nhận (hoặc được phân công), hiển thị khối nổi bật *"Bạn đã được nhận vào đề tài"* kèm tên đề tài, GVHD, email GVHD và danh sách thành viên cùng nhóm, đồng thời khóa chỉnh sửa nguyện vọng.
- **Tham chiếu:** `frontend/registration.html`, `GET/PUT /api/registrations/me`, `POST /api/registrations/{id}/cancel`, bảng `topic_registrations`, trigger `trg_topic_reg_bi`.

#### US-3.5: Xét duyệt nguyện vọng của sinh viên
- **Vai trò:** Giảng viên (`LECTURER`)
- **User Story:** Là Giảng viên, tôi muốn xem danh sách sinh viên đăng ký vào các đề tài đã duyệt của mình và chấp nhận hoặc từ chối theo đúng thứ tự nguyện vọng để tuyển chọn nhóm sinh viên phù hợp.
- **Tiêu chí chấp nhận (AC):**
  1. Hiển thị nguyện vọng nhóm theo từng đề tài đã duyệt của giảng viên (kèm MSSV, lớp, khoa, email, thứ hạng NV, ghi chú của SV, số NV khác SV đang chờ); hỗ trợ checkbox *Chỉ hiện nguyện vọng chờ duyệt*.
  2. Thứ tự sắp xếp: **NV nhận được ngay lên đầu** (NV1 trước, ai gửi trước xếp trước) → NV đang chờ NV trên → Đã nhận → Đã xử lý gần nhất.
  3. **Quy tắc "NV trên được xét trước":** Trong thời gian mốc đăng ký chưa kết thúc, giảng viên chỉ được bấm **Nhận** đối với NV thứ `k` khi các NV `1..k-1` của sinh viên đó không còn `PENDING` (nếu còn chờ, nút Nhận bị khóa mờ, ghi *"Chờ NVx của sinh viên được xét…"* nhưng không tiết lộ tên giảng viên NV trên; Backend cũng chặn trả `409`). **Từ chối** luôn thực hiện được. Khi **hết mốc đăng ký**, quy tắc tự động mở khóa hết.
  4. **Khi bấm Nhận** (hộp thoại xác nhận nêu rõ hệ quả — thực thi trong 1 ACID transaction có khóa dòng `SELECT ... FOR UPDATE`):
     - Kiểm tra đề tài còn chỗ (`approved < max_students`) và sinh viên chưa thuộc nhóm đồ án nào trong đợt (`UNIQUE (student_id, period_id)`).
     - Cập nhật NV thành `APPROVED`; tạo bản ghi `thesis_projects` nếu đề tài chưa có đồ án (`advisor_id = GV`), thêm SV vào `thesis_project_members`.
     - **Tự động hủy (`CANCELLED`)** tất cả NV `PENDING` khác của sinh viên trong đợt.
     - Nếu đề tài **vừa đủ `max_students`**, **tự động từ chối (`REJECTED`)** mọi NV `PENDING` còn lại vào đề tài này kèm lý do *"Đề tài đã đủ số lượng sinh viên"* và gửi thông báo cho các SV đó.
     - Gửi thông báo `REGISTRATION_APPROVED` cho sinh viên được nhận.
  5. **Khi bấm Từ chối:** Bắt buộc nhập lý do (≤ 1.000 ký tự), cập nhật `REJECTED` + `decision_note`, gửi thông báo `REGISTRATION_REJECTED` cho sinh viên (sinh viên không thể đăng ký lại đề tài này nhưng NV dưới của sinh viên được mở khóa).
- **Tham chiếu:** `frontend/review-registrations.html`, `GET /api/registrations/incoming`, `POST /api/registrations/{id}/decision`, bảng `topic_registrations`, `thesis_projects`, `thesis_project_members`, trigger `trg_topic_reg_bu`.

#### US-3.6: Phân công đề tài cho sinh viên chưa có đề tài
- **Vai trò:** Chủ nhiệm bộ môn (`HEAD_OF_DEPT`), Giáo vụ Khoa (`ACADEMIC_STAFF` — chỉ xem)
- **User Story:** Là Chủ nhiệm bộ môn, tôi muốn xem danh sách sinh viên toàn trường chưa có đề tài sau khi hết hạn đăng ký và phân công họ vào các đề tài còn chỗ của bộ môn mình để đảm bảo mọi sinh viên đều có đề tài thực hiện.
- **Tiêu chí chấp nhận (AC):**
  1. Hiển thị toàn bộ sinh viên (`ACTIVE`) **toàn trường** chưa thuộc `thesis_project_members` trong đợt hiện tại (vì nhiều chương trình như IT-E6, IT-E7, IT-E10, IT-EP không gắn cố định một khoa), kèm chương trình/lớp, tình trạng nguyện vọng (`Chưa gửi nguyện vọng` / `Còn nguyện vọng đang chờ` / `Bị từ chối / huỷ hết`), tìm kiếm và bộ lọc theo chương trình & tình trạng.
  2. **Phân tách quyền:**
     - **CNBM (`HEAD_OF_DEPT`)**: thấy đề tài còn chỗ **của bộ môn mình** và có nút **Phân công**.
     - **Giáo vụ Khoa (`ACADEMIC_STAFF`)**: thấy cùng danh sách sinh viên và đề tài còn chỗ toàn trường ở chế độ **chỉ xem** (`can_assign = false`, `POST /api/assignments` trả `403`) để theo dõi và đôn đốc.
  3. Chỉ cho phép phân công **sau khi hết mốc đăng ký (`registration.state == 'closed'`)**; trong mốc đăng ký nút Phân công bị khóa mờ để tránh tranh chỗ với sinh viên.
  4. Khi CNBM phân công vào 1 đề tài đã duyệt, còn chỗ, thuộc bộ môn mình (kèm ghi chú tùy chọn ≤ 500 ký tự): không cần giảng viên đồng ý; hệ thống ghi một dòng `topic_registrations` trạng thái `APPROVED` (ghi chú *"Chủ nhiệm bộ môn phân công"*), gọi chung luồng xếp nhóm (tạo đồ án nếu chưa có, tự hủy NV đang chờ của SV, tự từ chối NV chờ vào đề tài nếu vừa đủ chỗ), và gửi thông báo `TOPIC_ASSIGNED` tới cả **Sinh viên** và **Giảng viên hướng dẫn**.
  5. **Xử lý trùng khi 2 CNBM cùng chọn 1 sinh viên:** Ai phân công trước được; người sau bị chặn với lỗi `409` nói rõ *"Sinh viên đã được phân công vào đề tài '...' bởi <tên CNBM> lúc <giờ>"* và tự tải lại danh sách. Trang cũng tự tải lại khi người dùng quay lại tab trình duyệt (`visibilitychange`).
- **Tham chiếu:** `frontend/assign.html`, `GET/POST /api/assignments`, bảng `thesis_projects`, `thesis_project_members`, `topic_registrations`, `notifications`.

---

### EP4: Trang Tổng quan (Dashboard) & Thông báo hệ thống — *Sprint 2–4 (Đã hoàn thành)*

#### US-4.1: Xem trang Tổng quan & việc cần làm theo vai trò
- **Vai trò:** Mọi vai trò
- **User Story:** Là người dùng đã đăng nhập, tôi muốn xem trang Tổng quan hiển thị giai đoạn hiện tại của học kỳ, các việc cần làm theo mốc thời gian và số liệu trọng tâm đúng với vai trò của mình để nắm bắt nhanh tiến độ công việc.
- **Tiêu chí chấp nhận (AC):**
  1. Hiển thị ngày hiện tại, vai trò đang dùng, tên học kỳ hiện tại, thanh tiến độ học kỳ (%), callout giai đoạn hiện tại (đếm ngược số ngày còn lại/sắp tới) và timeline các mốc của đợt.
  2. Hiển thị tối đa 4 ô **Truy cập gần đây** (gợi ý theo vai trò nếu chưa truy cập trang nào) và danh sách **Việc của bạn** sinh tự động từ các mốc theo vai trò (kèm nhắc đổi mật khẩu mặc định nếu `must_change_password = true`).
  3. Khối **Trọng tâm đề tài/quản lý** thay đổi động theo vai trò đang hoạt động:
     - **Sinh viên:** Đề tài đã được nhận (GVHD, email, thành viên nhóm) hoặc đếm ngược hạn đăng ký; danh sách nguyện vọng đã gửi; dải cảnh báo nếu có bản nháp nguyện vọng chưa gửi.
     - **Giảng viên:** Tổng số đề tài, tỷ lệ SV đã nhận / tổng chỗ, số NV chờ duyệt (link sang Duyệt đăng ký) và danh sách đề tài kèm trạng thái.
     - **Chủ nhiệm bộ môn:** Số đề tài chờ duyệt, thống kê đã duyệt / cần sửa / từ chối, chỗ trong đề tài bộ môn đã có SV, số SV toàn trường chưa có đề tài (link sang Phân công).
     - **Giáo vụ Khoa:** Tình hình cấu hình 4 mốc của từng đợt trong học kỳ hiện tại.
     - **Admin:** Số lượng tài khoản (tổng, SV, GV), danh sách tài khoản bị khóa tạm / vô hiệu hóa cần chú ý và tài khoản tạo gần đây.
  4. **Khối Trọng tâm Tiến độ đồ án (Sprint 4 — S4.4-2, `GET /api/progress/summary`):**
     - **Sinh viên (khi đã có nhóm):** Hiển thị 3 ô việc gấp gồm *Task quá hạn & sắp đến hạn trong 7 ngày tới* (đếm theo ngày lịch khớp trang Mốc & task), *Lịch họp sắp tới* (kèm nút *Vào họp* nếu là Online) và *Báo cáo bị yêu cầu sửa* (bản mới nhất của từng mốc).
     - **Giảng viên:** Hiển thị *Báo cáo chờ duyệt*, *Lịch họp đã đặt sắp tới* và danh sách *Nhóm có task quá hạn*.
     - **CNBM / Giáo vụ:** Tầng API `GET /api/progress/summary` đã trả thống kê số nhóm có task quá hạn và tổng báo cáo chờ duyệt trong phạm vi quản lý (nhánh `MANAGER`); tuy nhiên giao diện Dashboard hiện tại (`frontend/js/pages/dashboard.js`, `frontend/js/data.js`) mới hiển thị khối Trọng tâm Tiến độ cho `STUDENT` và `LECTURER` *(lưu ý: tài khoản kiêm `LECTURER` + `HEAD_OF_DEPT` hiện ưu tiên nhánh `LECTURER` ở API này)*.
- **Tham chiếu:** `frontend/dashboard.html`, `frontend/js/pages/dashboard.js`, `frontend/js/data.js`, `GET /api/progress/summary`, `backend/app/api/routes/progress.py`.

#### US-4.2: Chuông thông báo cá nhân & đánh dấu đã đọc
- **Vai trò:** Mọi vai trò
- **User Story:** Là người dùng hệ thống, tôi muốn nhận, xem và đánh dấu đã đọc các thông báo sự kiện liên quan đến mình ngay trên thanh trên và trang Tổng quan để không bỏ lỡ kết quả duyệt, phân công, task, báo cáo hoặc lịch họp.
- **Tiêu chí chấp nhận (AC):**
  1. Mọi sự kiện nghiệp vụ quan trọng (`TOPIC_SUBMITTED`, `TOPIC_REVIEWED`, `REGISTRATION_APPROVED`, `REGISTRATION_REJECTED`, `TOPIC_ASSIGNED`, `TASK_ASSIGNED`, `REPORT_SUBMITTED`, `REPORT_REVIEWED`, `MEETING_BOOKED`, `MEETING_CANCELLED`, và Sprint 5: `DEFENSE_SCHEDULED`...) đều ghi bản ghi vào bảng `notifications` theo đúng `user_id`, `ref_type`, `ref_id`.
  2. API `GET /api/announcements` trả danh sách thông báo của người đang đăng nhập (hỗ trợ `?unread_only=true`, `?limit=` mặc định 50, tối đa 200; ưu tiên chưa đọc trước, mới nhất trước), gắn nhãn nguồn tiếng Việt theo `ref_type` và tự ánh xạ hàng loạt `project_id` liên quan (tránh N+1 query).
  3. **Biểu tượng chuông thông báo trên thanh topbar (Sprint 4 — S4.4-1):** Hiển thị badge số thông báo chưa đọc (`1..9+`), danh sách dropdown kèm thời gian tương đối, nút **"Đánh dấu tất cả đã đọc"** (`POST /api/announcements/read-all`).
  4. Khi bấm vào một thông báo: tự động gọi `POST /api/announcements/{id}/read` và điều hướng thẳng tới trang nghiệp vụ liên quan (`progress.html#p={project_id}`, `reports.html#p={project_id}`, `meetings.html`, `topic-review.html`, `my-topics.html`, `review-registrations.html`, `registration.html`).
  5. Trang Tổng quan hiển thị các thông báo mới nhất (gắn badge *Mới* nếu trong vòng 7 ngày).
- **Tham chiếu:** `frontend/js/layout.js`, `frontend/dashboard.html`, `GET /api/announcements`, `POST /api/announcements/{id}/read`, `POST /api/announcements/read-all`, `backend/app/api/routes/announcements.py`, bảng `notifications`.

---

### EP5: Quản lý Tiến độ Đồ án & Lịch họp Hướng dẫn — *Sprint 4 (Đã hoàn thành)*

#### US-5.1: Xem nhóm đồ án, tạo mốc tiến độ & giao công việc (Task)
- **Vai trò:** Giảng viên (`LECTURER` — quản lý), Sinh viên / CNBM / Giáo vụ (`STUDENT`, `HEAD_OF_DEPT`, `ACADEMIC_STAFF` — xem theo phạm vi)
- **User Story:** Là Giảng viên hướng dẫn, tôi muốn xem danh sách các nhóm đồ án mình phụ trách, lập các cột mốc tiến độ (đơn lẻ hoặc hàng loạt theo tuần/tháng) và giao task có hạn và mức ưu tiên cho từng sinh viên hoặc cả nhóm để quản lý sát tiến độ làm đồ án.
- **Tiêu chí chấp nhận (AC):**
  1. **Phạm vi xem nhóm đồ án (`GET /api/projects`, `GET /api/projects/me`, `GET /api/projects/{id}`):** GV chỉ thấy các nhóm mình là `advisor_id`; SV vào thẳng nhóm của mình trong đợt hiện tại (chưa có nhóm thì hiển thị thông báo kèm link sang Đăng ký nguyện vọng); Giáo vụ thấy mọi nhóm của đợt (chỉ xem); CNBM thấy các nhóm có đề tài thuộc bộ môn mình (chỉ xem). Người không thuộc phạm vi bị chặn `403`. Mỗi nhóm hiển thị tên đề tài, thành viên, số task quá hạn (`overdue_task_count`) và số báo cáo chờ duyệt (`pending_report_count`).
  2. Chỉ **GVHD của nhóm** mới được tạo/sửa/xóa mốc (`project_milestones`) và task (`tasks`). GVHD có thể xác nhận đủ điều kiện bảo vệ khi duyệt báo cáo cuối kỳ hoặc sau đó tại trang Báo cáo tiến độ. Khi chưa xếp hội đồng hoặc đã hủy hội đồng và chưa xếp lại, GVHD được thu hồi xác nhận. Đồ án về `IN_PROGRESS`, báo cáo vẫn `APPROVED` và GVHD có thể xác nhận lại. Hội đồng còn hiệu lực, kể cả nháp, chặn thu hồi (`409`). Nhóm nhận thông báo khi thay đổi điều kiện bảo vệ. Đồ án `DEFENDED` hoặc `CANCELLED` chỉ cho phép xem (Q10/R14).
  3. **Mốc tiến độ:** Gồm tiêu đề (≥ 3 ký tự, bắt buộc), mô tả, loại (`WEEKLY`, `MONTHLY`, `CUSTOM`), hạn (`due_date`, bắt buộc), `sort_order`. Hỗ trợ **tạo hàng loạt 1–20 mốc** (`POST /api/projects/{id}/milestones/bulk`) theo tuần hoặc tháng bắt đầu từ một ngày cho trước.
  4. **Quy tắc xóa mốc (R5):** Nếu mốc đã có báo cáo nộp thì chặn (`409`); nếu mốc chỉ có task thì hỏi xác nhận và xóa kèm các task thuộc mốc đó.
  5. **Giao task:** Gồm tiêu đề (≥ 3 ký tự, bắt buộc), mô tả, mức ưu tiên (`LOW`, `MEDIUM`, `HIGH`), `deadline` (bắt buộc), `milestone_id` (tùy chọn, phải thuộc cùng đồ án), `assignee_id` (1 SV thuộc nhóm hoặc `NULL` = giao cả nhóm); trạng thái mặc định `TODO`. Ràng buộc kiểm tra ở cả Backend và khóa ngoại ghép DB (`fk_tasks_milestone`, `fk_tasks_assignee`).
  6. Ngay khi giao task, hệ thống tự động tạo thông báo `TASK_ASSIGNED` gửi đến sinh viên được giao (hoặc toàn bộ thành viên nhóm nếu giao cả nhóm).
- **Tham chiếu:** `frontend/progress.html`, `frontend/js/pages/progress.js`, `backend/app/api/routes/projects.py` (`GET/POST /api/projects/{id}/milestones`, `POST .../milestones/bulk`, `PUT/DELETE /api/milestones/{id}`, `POST /api/projects/{id}/tasks`, `PUT/DELETE /api/tasks/{id}`, `PATCH /api/projects/{id}/status`), bảng `thesis_projects`, `project_milestones`, `tasks`, `test_sprint4.py`, `docs/sprint4_backlog.md` (`S4.1-1`–`S4.1-3`).

#### US-5.2: Theo dõi, lọc & cập nhật trạng thái công việc (Task)
- **Vai trò:** Sinh viên (`STUDENT`), Giảng viên (`LECTURER`), Giáo vụ Khoa (`ACADEMIC_STAFF`), Chủ nhiệm bộ môn (`HEAD_OF_DEPT`)
- **User Story:** Là Sinh viên, tôi muốn xem, lọc các mốc tiến độ và danh sách task được giao, rồi tự cập nhật trạng thái thực hiện để Giảng viên hướng dẫn nắm bắt kịp thời tiến độ của nhóm.
- **Tiêu chí chấp nhận (AC):**
  1. Thành viên nhóm đồ án, GVHD, CNBM bộ môn và Giáo vụ xem được mốc tiến độ và danh sách task (`PROJECT_MILESTONE: R`); hỗ trợ lọc task theo mốc (`milestone_id`), người nhận (`assignee_id`), trạng thái (`status`) và *chỉ hiện task quá hạn* (`overdue_only=true`).
  2. Sinh viên chỉ được đổi trạng thái (`PATCH /api/tasks/{id}/status`) cho task giao cho **chính mình** hoặc **cả nhóm** theo luồng `TODO → IN_PROGRESS → DONE` (và lùi `IN_PROGRESS → TODO`); không được sửa tiêu đề, mô tả, hạn, ưu tiên, người nhận (`403`).
  3. Khi chuyển sang `DONE`, hệ thống ghi `completed_at`. **Chỉ GVHD mới có quyền mở lại task đã `DONE`** (xóa `completed_at`); sinh viên cố mở lại task đã `DONE` bị chặn `403` (Q2/R6).
  4. Hệ thống tự động suy diễn khi đọc (không lưu DB) và gắn nhãn **"Quá hạn" (`is_overdue = true`)** cho mọi task thỏa `status <> 'DONE' AND deadline < NOW()` (Q4).
- **Tham chiếu:** `frontend/progress.html`, `GET /api/projects/{id}/tasks`, `PATCH /api/tasks/{id}/status`, `PUT /api/tasks/{id}`, bảng `tasks`, `project_milestones`, `02-seed-reference.sql` (`PROJECT_MILESTONE: U` cho SV), `docs/sprint4_backlog.md` (`S4.1-4`).

#### US-5.3: Nộp & nộp lại báo cáo tiến độ, báo cáo cuối kỳ
- **Vai trò:** Sinh viên (`STUDENT`)
- **User Story:** Là Sinh viên, tôi muốn nộp báo cáo tiến độ theo từng mốc (và báo cáo cuối kỳ trong khung thời gian quy định) kèm tệp PDF/DOCX hoặc liên kết GitHub/Figma, và nộp lại phiên bản mới khi được yêu cầu chỉnh sửa để báo cáo kết quả cho Giảng viên hướng dẫn.
- **Tiêu chí chấp nhận (AC):**
  1. Thành viên nhóm đồ án (đang `IN_PROGRESS`/`ELIGIBLE_FOR_DEFENSE`) tạo báo cáo (`POST /api/projects/{id}/reports`, hỗ trợ cả `multipart/form-data` và `application/json`) loại `PROGRESS` (bắt buộc gắn `milestone_id`) hoặc `FINAL` (không gắn mốc), gồm tiêu đề (bắt buộc), nội dung và **ít nhất 1 đính kèm** (R7); trạng thái mặc định `SUBMITTED`.
  2. Hỗ trợ nhiều đính kèm (`report_attachments`) lưu trong **cùng 1 transaction** với báo cáo (lỗi một phần thì hủy cả):
     - Loại `FILE`: chỉ chấp nhận **PDF** hoặc **DOCX**, dung lượng **≤ 20 MB** (20.971.520 byte), **kiểm tra nội dung thực tế của tệp** (magic bytes `%PDF-` / cấu trúc ZIP chứa `[Content_Types].xml` và ít nhất một tệp trong thư mục `word/`) chứ không chỉ kiểm tra đuôi file.
     - Loại `LINK`: URL hợp lệ bắt đầu bằng `http://` hoặc `https://` (vd: GitHub, Figma, Google Drive).
     - Kiểm tra cả ở Backend và DB (`CHECK chk_attachment_shape`). Khi báo cáo còn `SUBMITTED`, sinh viên có thể bổ sung hoặc gỡ đính kèm (`POST /api/reports/{id}/attachments`, `.../upload`, `DELETE /api/attachments/{id}`) nhưng luôn giữ tối thiểu 1 đính kèm.
  3. **Nộp muộn:** Nộp sau hạn của mốc vẫn được phép, hệ thống tự đánh dấu nhãn **Nộp muộn (`is_late = true`)**.
  4. **Quy tắc nộp lại theo phiên bản (Q5/Q11/R8):** Chỉ cho phép nộp lại khi phiên bản mới nhất của mốc đó (hoặc của `FINAL`) đang ở trạng thái `REVISION_REQUESTED`. Khi nộp lại, hệ thống tạo bản ghi mới tăng `version_no + 1` (duy nhất theo `(project_id, report_type, milestone_key, version_no)`) và giữ nguyên lịch sử bản cũ. Khi bản mới nhất đang `SUBMITTED` hoặc `APPROVED` thì chặn nộp thêm (`409`).
  5. **Báo cáo cuối kỳ (`FINAL`, Q15/R11):** Chỉ được nộp trong mốc **"Nộp báo cáo cuối kỳ" (`period_milestones.type = REPORT_SUBMISSION`)** của đợt (kiểm tra qua `GET /api/projects/{id}/final-window`); ngoài khung thời gian bị chặn.
  6. Sau khi nộp thành công, hệ thống tự động gửi thông báo `REPORT_SUBMITTED` tới Giảng viên hướng dẫn.
- **Tham chiếu:** `frontend/reports.html`, `frontend/js/pages/reports.js`, `POST /api/projects/{id}/reports`, `GET /api/projects/{id}/final-window`, `POST /api/reports/{id}/attachments`, `POST /api/reports/{id}/attachments/upload`, `DELETE /api/attachments/{id}`, bảng `progress_reports`, `report_attachments`, `test_sprint4.py`, `docs/sprint4_backlog.md` (`S4.2-1`, `S4.2-2`).

#### US-5.4: Xem lịch sử, nhận xét & duyệt báo cáo
- **Vai trò:** Giảng viên (`LECTURER`), Giáo vụ Khoa (`ACADEMIC_STAFF` — chỉ xem), Chủ nhiệm bộ môn (`HEAD_OF_DEPT` — chỉ xem)
- **User Story:** Là Giảng viên hướng dẫn, tôi muốn xem lịch sử các phiên bản báo cáo theo mốc, tải tệp/mở liên kết đính kèm và duyệt hoặc yêu cầu sinh viên chỉnh sửa kèm nhận xét để đảm bảo chất lượng đồ án qua từng giai đoạn.
- **Tiêu chí chấp nhận (AC):**
  1. Thành viên nhóm, GVHD, CNBM bộ môn và Giáo vụ xem được lịch sử phiên bản báo cáo theo từng mốc và riêng mục *Báo cáo cuối kỳ* (`GET /api/projects/{id}/reports`, `GET /api/reports/{id}`), phiên bản mới nhất hiển thị trên cùng kèm trạng thái, nhãn nộp muộn và nhận xét.
  2. Tải tệp đính kèm (`GET /api/attachments/{id}` hoặc `.../download`) kiểm tra quyền xem nhóm đồ án (`403` với người không có quyền) và chống path traversal.
  3. Chỉ GVHD của nhóm được duyệt bản báo cáo đang ở trạng thái `SUBMITTED` (`POST /api/reports/{id}/review`) với 2 quyết định: `APPROVED` (Duyệt) hoặc `REVISION_REQUESTED` (**bắt buộc nhập nhận xét `feedback`**), lưu `reviewed_by`, `reviewed_at` (`CHECK chk_reports_reviewed`).
  4. Sau khi duyệt/yêu cầu sửa, hệ thống gửi thông báo `REPORT_REVIEWED` kèm nhận xét đến toàn bộ sinh viên trong nhóm.
- **Tham chiếu:** `frontend/reports.html`, `GET /api/projects/{id}/reports`, `GET /api/reports/{id}`, `POST /api/reports/{id}/review`, `GET /api/attachments/{id}`, bảng `progress_reports`, `02-seed-reference.sql` (`PROGRESS_REPORT: U, A` cho GV), `docs/sprint4_backlog.md` (`S4.2-3`, `S4.2-4`).

#### US-5.5: Tạo khung giờ, sửa & hủy slot lịch họp hướng dẫn
- **Vai trò:** Giảng viên (`LECTURER`)
- **User Story:** Là Giảng viên hướng dẫn, tôi muốn mở các khung giờ rảnh (họp online hoặc trực tiếp tại phòng) để hệ thống tự chia thành các slot 30 phút cho sinh viên chủ động chọn lịch trao đổi mà không cần nhắn tin sắp lịch thủ công.
- **Tiêu chí chấp nhận (AC):**
  1. Giảng viên nhập ngày, giờ bắt đầu, giờ kết thúc, hình thức (`ONLINE` hoặc `OFFLINE`), nội dung dự kiến (`agenda`): hệ thống tự chia thành các slot **30 phút liên tiếp** trong tương lai (phần lẻ dưới 30 phút bị bỏ), trạng thái mặc định `AVAILABLE`, trả về `{created, skipped}` (hoặc tạo slot đơn `start_at`/`end_at`).
  2. **Chế độ họp (`mode`):**
     - `ONLINE`: Giảng viên **nhập tay liên kết họp (`meeting_link`)** (Google Meet / Microsoft Teams — theo quyết định Q12; tự động gọi API tạo link để giai đoạn sau).
     - `OFFLINE`: bắt buộc chọn phòng họp đang hoạt động từ danh sách `GET /api/rooms` (`room_id IS NOT NULL`, `CHECK chk_slots_room`); kiểm tra không trùng khung giờ phòng họp với lịch trực tiếp khác.
  3. Chống trùng khung giờ của cùng một giảng viên (`UNIQUE (lecturer_id, start_at)` và kiểm tra giao nhau); khi mở khung giờ hàng loạt, slot trùng sẽ bị bỏ qua và báo rõ *"Đã có slot lúc HH:MM"*.
  4. **Sửa / Hủy slot bởi Giảng viên (Q13):**
     - Cập nhật slot (`PUT /api/meeting-slots/{id}`): nếu slot đã `BOOKED` thì thông báo tới sinh viên trong nhóm.
     - Hủy/xóa slot (`DELETE /api/meeting-slots/{id}` hoặc `POST /api/meeting-slots/{id}/cancel`, thực hiện bất kỳ lúc nào): slot **trống (`AVAILABLE`) → xóa hẳn** khỏi bảng; slot **đã có nhóm đặt (`BOOKED`) → chuyển `CANCELLED`** để giữ lịch sử và gửi thông báo `MEETING_CANCELLED` tới cả nhóm. Khi GV tạo lại slot đúng `start_at` của dòng `CANCELLED`, hệ thống **tái sử dụng dòng `CANCELLED`** đó.
- **Tham chiếu:** `frontend/meetings.html`, `frontend/js/pages/meetings.js`, `GET /api/rooms`, `POST /api/meeting-slots`, `PUT/DELETE /api/meeting-slots/{id}`, `POST /api/meeting-slots/{id}/cancel`, `backend/app/api/routes/meetings.py`, bảng `meeting_slots`, `rooms`, `test_sprint4.py`, `docs/sprint4_backlog.md` (`S4.3-1`, `S4.3-4`).

#### US-5.6: Xem lịch tuần, đặt & hủy lịch họp hướng dẫn
- **Vai trò:** Sinh viên (`STUDENT`), Giảng viên (`LECTURER`)
- **User Story:** Là Sinh viên, tôi muốn xem lịch rảnh của Giảng viên hướng dẫn theo từng tuần, đăng ký một slot phù hợp cho nhóm mình và hủy khi có việc đột xuất (trước hạn quy định) để chủ động trao đổi tiến độ với giảng viên.
- **Tiêu chí chấp nhận (AC):**
  1. **Xem lịch dạng tuần (`GET /api/meeting-slots`):** Chuyển được tuần trước/tuần sau; phân biệt rõ màu sắc trạng thái (*Trống* / *Nhóm mình đã đặt* / *Nhóm khác đã đặt* / *Đã hủy*). GV thấy tất cả slot của mình kèm tên nhóm đã đặt; SV chỉ thấy slot của **GVHD nhóm mình** và hệ thống **ẩn hoàn toàn thông tin nhóm khác** (`project_id`, `topic_title`, `booked_by`, `meeting_link`, `agenda`) để bảo mật.
  2. **Đặt slot (`POST /api/meeting-slots/{id}/book`):** Chỉ sinh viên thuộc nhóm đồ án (đang `IN_PROGRESS`/`ELIGIBLE_FOR_DEFENSE`) do giảng viên đó hướng dẫn mới đặt được slot `AVAILABLE` trong tương lai (bảo đảm bởi khóa ngoại ghép `(project_id, lecturer_id)` và `(project_id, booked_by)`).
  3. **Giới hạn mỗi nhóm & chống tranh chấp đồng thời (Q14/R12):** Mỗi nhóm chỉ được giữ **tối đa 1 lịch họp sắp diễn ra** (`409` nếu đặt thêm). Khi đặt slot, backend khóa dòng `SELECT ... FOR UPDATE` trong transaction; nếu hai nhóm bấm đặt cùng lúc, chỉ một nhóm thành công (slot chuyển `BOOKED`, lưu `project_id`, `booked_by`, `booked_at`), nhóm kia nhận `409` (*"Slot vừa có nhóm khác đặt..."*) và lịch tự tải lại.
  4. Đặt lịch thành công tự động gửi thông báo `MEETING_BOOKED` tới Giảng viên hướng dẫn và các thành viên còn lại trong nhóm.
  5. **Quy tắc hủy lịch 24 giờ cho Sinh viên (Q3/R13):** Thành viên nhóm hủy được lịch nhóm mình đã đặt (`POST /api/meeting-slots/{id}/cancel` hoặc `/cancel-booking`) khi còn **ít nhất `MEETING_CANCEL_MIN_HOURS` (mặc định 24 giờ)** trước giờ họp → slot trở lại `AVAILABLE` (xóa thông tin đặt) và gửi thông báo `MEETING_CANCELLED` tới GVHD. Khi còn dưới 24 giờ: nút hủy khóa mờ kèm lý do và gọi API trực tiếp trả `409`.
- **Tham chiếu:** `frontend/meetings.html`, `GET /api/meeting-slots`, `POST /api/meeting-slots/{id}/book`, `POST /api/meeting-slots/{id}/cancel`, `POST /api/meeting-slots/{id}/cancel-booking`, `backend/app/core/config.py` (`meeting_cancel_min_hours`), bảng `meeting_slots`, `02-seed-reference.sql` (`MEETING_SLOT: U` cho SV), `test_sprint4.py`, `docs/sprint4_backlog.md` (`S4.3-2`–`S4.3-4`).

---

### EP6: Tổ chức Hội đồng Bảo vệ & Chấm điểm Tổng kết — *Sprint 5 (Đã hoàn thành)*

> **Quyết định nghiệp vụ Sprint 5:** Cơ cấu có **2 khoa (KHMT, KTMT)**; khoa gắn với **chủ đề đề tài** (`topic_themes.faculty_id`), không gắn với giảng viên / bộ môn. Hội đồng gom theo chủ đề nên **mỗi hội đồng chỉ gồm đồ án của một khoa**. Vai trò "Chủ nhiệm bộ môn / Quản lý Khoa" của đặc tả Sprint 1 được tách thành **Chủ nhiệm bộ môn** (Sprint 2–4) và **Chủ nhiệm khoa** (`HEAD_OF_FACULTY`, giảng viên kiêm, mỗi khoa một người, `faculties.head_id`). Chi tiết quy tắc R1–R19, Q1–Q20: [`sprint5_backlog.md`](sprint5_backlog.md).

#### US-6.1: Lập Hội đồng bảo vệ
- **Vai trò:** Giáo vụ Khoa (`ACADEMIC_STAFF`, một người chung cho 2 khoa)
- **User Story:** Là Giáo vụ Khoa, tôi muốn tạo hội đồng (phòng, ngày giờ), chọn thành viên và xếp các đồ án đủ điều kiện kèm giảng viên phản biện để chuẩn bị đầy đủ cho kỳ bảo vệ.
- **Tiêu chí chấp nhận (AC):**
  1. Chỉ xếp đồ án **"Đủ điều kiện bảo vệ"** (`ELIGIBLE_FOR_DEFENSE`, GVHD xác nhận ở Sprint 4), chưa có lịch; tối đa 10 đồ án mỗi hội đồng.
  2. **Mỗi hội đồng chỉ gồm đồ án của một khoa** (khoa của chủ đề đề tài); lẫn 2 khoa → `400` (R4b). Form chọn đồ án lọc theo chủ đề (nhãn KHMT / KTMT), "Chọn tất cả" tự điền mã và tên hội đồng.
  3. Hội đồng ở trạng thái `DRAFT`: mã duy nhất trong đợt, 1 phòng, 1 ngày, nằm trong mốc bảo vệ; 3–5 thành viên gồm đúng 1 Chủ tịch, 1 Thư ký, ≥ 1 Ủy viên. Thành viên không giới hạn khoa.
  4. GV phản biện khác GVHD; GVHD không ngồi hội đồng có đồ án mình hướng dẫn; không trùng phòng, không trùng giờ giảng viên (thành viên / phản biện) với hội đồng khác. Lượt mặc định 40 phút, tự bỏ qua nghỉ trưa 12:00–13:30.
  5. Nút **Gợi ý** chọn thành viên & phản biện rảnh, ít việc, ưu tiên cùng bộ môn.
  6. Giáo vụ sửa được khi còn `DRAFT`; **hủy** được khi chưa có phiếu điểm. Lưu xong → thông báo `COUNCIL_PENDING` cho **Chủ nhiệm khoa của khoa hội đồng**.
- **Tham chiếu:** `defense_councils`, `council_members`, `defense_sessions`, `rooms`, `topic_themes`, `faculties`, `backend/app/api/routes/defense.py`, `frontend/councils.html`, `F1`–`F3`, `AD8`, *User Flow 2*.

#### US-6.2: Chốt lịch Hội đồng bảo vệ
- **Vai trò:** Chủ nhiệm khoa (`HEAD_OF_FACULTY`)
- **User Story:** Là Chủ nhiệm khoa, tôi muốn rà soát và chốt lịch các hội đồng của khoa mình để công bố lịch bảo vệ chính thức cho giảng viên và sinh viên.
- **Tiêu chí chấp nhận (AC):**
  1. Chỉ Chủ nhiệm khoa **của khoa hội đồng** thấy nút và gọi được **Chốt lịch** / **Mở lại**; Chủ nhiệm khoa khác, CNBM, Giáo vụ → `403`. CNBM chỉ xem hội đồng.
  2. Chốt lịch: kiểm tra lại toàn bộ quy tắc lập hội đồng, chuyển `APPROVED`, lưu `approved_by`, `approved_at`; gửi `DEFENSE_SCHEDULED` tới sinh viên, GVHD, GV phản biện, thành viên.
  3. Đã chốt thì khóa sửa; Chủ nhiệm khoa **mở lại** về `DRAFT` (khi chưa có phiếu điểm) để Giáo vụ sửa, rồi chốt lại.
  4. Trang Tổng quan của Chủ nhiệm khoa có khối "Hội đồng chờ bạn chốt lịch" (chỉ hội đồng khoa mình).
- **Tham chiếu:** `defense_councils`, `faculties.head_id`, `notifications`, `F4`, `AD8`.

#### US-6.3: Xem thông tin và lịch bảo vệ
- **Vai trò:** Sinh viên (`STUDENT`), Giảng viên (`LECTURER`) — Giáo vụ, Chủ nhiệm khoa, CNBM xem ở trang Hội đồng bảo vệ
- **User Story:** Là Sinh viên (hoặc Giảng viên), tôi muốn xem lịch bảo vệ của mình gồm thời gian, phòng, đề tài, GVHD, GV phản biện và thành viên hội đồng để chuẩn bị và có mặt đúng giờ.
- **Tiêu chí chấp nhận (AC):**
  1. Sinh viên chỉ thấy lượt của mình **khi hội đồng đã chốt** (R12).
  2. Giảng viên thấy hội đồng mình ngồi, lượt mình phản biện, đồ án mình hướng dẫn, kèm vai trò của mình (R13).
  3. *Đồng hồ đếm ngược và sơ đồ phòng của đặc tả ban đầu: chuyển sang "Ngoài phạm vi" Sprint 5.*
- **Tham chiếu:** `GET /api/defense/me`, `frontend/defense.html`, `F5`, `AD8`.

#### US-6.4: Cấu hình barem & tiêu chí chấm điểm *(Ngoài phạm vi Sprint 5)*
- **Vai trò:** Giáo vụ Khoa (`ACADEMIC_STAFF`)
- **Quyết định:** Sprint 5 chấm theo cách của Bách Khoa: mỗi đầu điểm là **một điểm 0–10** kèm nhận xét, điểm đồ án = trung bình cộng 3 đầu điểm. Barem 3 vai trò (`grade_rubrics`) có sẵn trong dữ liệu mẫu theo đợt; **giao diện cấu hình barem nhiều tiêu chí** (`rubric_criteria`) chuyển sang backlog sau.
- **Tham chiếu:** `grade_rubrics`, `rubric_criteria`, `G1`, mục "Ngoài phạm vi" của `sprint5_backlog.md`.

#### US-6.5: Chấm điểm, chốt điểm và mở khóa điểm
- **Vai trò:** Giảng viên (`LECTURER`: GVHD, GV phản biện, thành viên, Chủ tịch hội đồng), Chủ nhiệm khoa (`HEAD_OF_FACULTY`)
- **User Story:** Là Giảng viên, tôi muốn chấm điểm và nhận xét theo vai trò của mình (Hướng dẫn / Phản biện / Bảo vệ); Chủ tịch hội đồng chốt điểm cả hội đồng; Chủ nhiệm khoa mở khóa khi cần sửa.
- **Tiêu chí chấp nhận (AC):**
  1. Mỗi phiếu: 1 điểm 0–10 (tối đa 2 chữ số thập phân) + nhận xét cho từng sinh viên; lưu nháp hoặc gửi, sửa được tới khi chốt. Chỉ chấm khi hội đồng đã chốt lịch.
  2. Điểm hướng dẫn: GVHD; điểm phản biện: GV phản biện; điểm bảo vệ: mỗi thành viên (GV phản biện ngồi hội đồng không chấm điểm bảo vệ đồ án mình phản biện).
  3. **Chủ tịch hội đồng** chốt điểm khi mọi sinh viên đủ 3 đầu điểm → phiếu khóa, đồ án "Đã bảo vệ", hội đồng "Đã chốt điểm".
  4. **Chủ nhiệm khoa của khoa hội đồng** mở khóa điểm để sửa. Chủ tịch và từng sinh viên của hội đồng nhận thông báo. CNBM, Chủ nhiệm khoa khác → `403`.
  5. *Giáo vụ điều chỉnh điểm của đặc tả ban đầu: không làm (giữ nguyên tắc người lập hội đồng không sửa điểm).*
- **Tham chiếu:** `grades`, `GET/PUT /api/grading`, `POST /api/councils/{id}/finalize`, `POST /api/councils/{id}/unlock`, `frontend/grading.html`, `G2`–`G4`, `AD9`.

#### US-6.6: Xem điểm thành phần & điểm tổng kết đồ án
- **Vai trò:** Sinh viên (`STUDENT`), Giảng viên (`LECTURER`) — Giáo vụ, Chủ nhiệm khoa, CNBM xem bảng điểm hội đồng
- **User Story:** Là Sinh viên, tôi muốn xem điểm hướng dẫn, phản biện, bảo vệ và điểm đồ án sau khi hội đồng chốt điểm.
- **Tiêu chí chấp nhận (AC):**
  1. Sinh viên chỉ thấy điểm **sau khi Chủ tịch chốt điểm**. Mỗi lần chốt, thông báo hướng dẫn sinh viên vào Lịch bảo vệ và không ghi giá trị điểm. Khi mở khóa, hệ thống ẩn kết quả, đánh dấu thông báo công bố cũ của sinh viên đã hết hiệu lực, giữ trạng thái đã đọc và gửi thông báo mới về việc điều chỉnh. Điểm chỉ hiện lại sau khi chốt lại.
  2. Tính bằng `Decimal`, làm tròn theo `ROUND_HALF_UP` ở cả hai bước. Khi đủ phiếu hợp lệ, lấy trung bình điểm của các thành viên được chấm bảo vệ và làm tròn đến 2 chữ số thập phân (R17). Dùng chính điểm bảo vệ này để tính **điểm đồ án = (Hướng dẫn + Phản biện + Bảo vệ) / 3**, làm tròn đến 1 chữ số thập phân (R18). Ba đầu điểm có vai trò ngang nhau. Quy tắc áp dụng cho cả kết quả đã chốt và học kỳ lưu trữ, giữ nguyên điểm thành phần.
  3. Bảng điểm hội đồng cho Giáo vụ, Chủ nhiệm khoa, CNBM, Chủ tịch: số phiếu đã gửi / cần có của từng sinh viên.
- **Tham chiếu:** `GET /api/councils/{id}/scores`, `GET /api/defense/me`, `G5`, `AD9`.

---

## 4. Ghi chú đồng bộ giữa các tài liệu trong dự án

Trong quá trình tổng hợp từ toàn bộ dự án, tài liệu này lấy **mã nguồn thực tế + schema MySQL (`01-schema.sql`, `02-seed-reference.sql`) + các quyết định đã chốt ở Sprint 3 & Sprint 4** làm chuẩn nguồn chân lý:
1. **Nguyện vọng đăng ký (US-3.3 – US-3.5):** Áp dụng mô hình **1–3 nguyện vọng theo thứ tự ưu tiên** và quy tắc **NV trên được xét trước** trong mốc đăng ký (thay cho bản nháp cũ 1 đề tài trong `Dac_ta_Yeu_cau_Sprint1_v2.xlsx`).
2. **Vòng đời đề tài (US-3.1 – US-3.2):** Sử dụng đúng trạng thái trong DB là `PENDING_APPROVAL → APPROVED / REVISION_REQUESTED / REJECTED / CLOSED` (không dùng `DRAFT` / `REVISION_REQUIRED`).
3. **Phân công sinh viên chưa có đề tài (US-3.6):** CNBM phân công sinh viên toàn trường chưa có đề tài vào đề tài còn chỗ của bộ môn mình **sau khi hết mốc đăng ký**; Giáo vụ chỉ xem để theo dõi.
4. **Cập nhật RBAC ở Sprint 4 (US-5.2, US-5.4, US-5.6):** Đã cập nhật đồng bộ bảng `role_permissions` trong `database/db/init/02-seed-reference.sql` — bổ sung quyền `U, A` cho Giảng viên trên `PROGRESS_REPORT`, quyền `U` cho Sinh viên trên `PROJECT_MILESTONE` (đổi trạng thái task) và `MEETING_SLOT` (hủy lịch trước 24 giờ).
. **Vai trò hội đồng (Sprint 5):** Đặc tả Sprint 1 gộp một vai trò "Chủ nhiệm bộ môn / Quản lý Khoa"; Sprint 5 tách thành **Chủ nhiệm bộ môn** (`HEAD_OF_DEPT`, phạm vi bộ môn — Sprint 2–4) và **Chủ nhiệm khoa** (`HEAD_OF_FACULTY`, giảng viên kiêm, phạm vi khoa của chủ đề — Sprint 5). Cùng đợt rà soát đã sửa 2 lỗi phân quyền: GV / CNBM xem được đề tài chưa duyệt của mọi bộ môn (US-2.3, Sprint 2) và CNBM xem được lịch họp GV bộ môn khác (US-5.6, Sprint 4).
