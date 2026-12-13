# Product Backlog — Sprint 1 (v2)

## 1. Phạm vi & Tổng quan Sprint 1

Tài liệu này quy định các hạng mục công việc (Product Backlog Items), tiêu chí chấp nhận (Acceptance Criteria) và quy tắc nghiệp vụ cho **Sprint 1** của hệ thống Quản lý Đồ án.

### 1.1. Các Module trong phạm vi Sprint 1
* **Auth & RBAC (Xác thực & Phân quyền):** Đăng nhập hệ thống, quản lý phiên làm việc, phân quyền 5 nhóm vai trò chuẩn trên từng màn hình và API.
* **Quản lý Kỳ đồ án & Đợt đăng ký (Academic Period / Registration Window):** Tạo kỳ đồ án, mở/đóng đợt đăng ký, cấu hình giới hạn số lượng sinh viên/nhóm và kiểm soát trạng thái hoạt động.
* **Đề xuất & Duyệt Đề tài (Topic Proposal & Approval):** Giảng viên tạo đề tài, Chủ nhiệm bộ môn duyệt/từ chối/yêu cầu chỉnh sửa, công bố danh sách đề tài đạt chuẩn.
* **Đăng ký Đề tài & Phân công Giảng viên Hướng dẫn (Registration & Assignment):** Sinh viên đăng ký nguyện vọng/đề tài, kiểm tra ràng buộc điều kiện, phê duyệt đăng ký và gán GVHD chính thức.
* **Giao diện Dashboard & Điều hướng theo Vai trò (Role-based UI & Navigation):** Hiển thị menu, widget thống kê và danh sách tác vụ tương ứng với từng vai trò người dùng.

### 1.2. Ma trận Vai trò & Quyền hạn (RBAC Summary)

| Vai trò (`roles.code`) | Tên hiển thị | Phạm vi chức năng chính trong Sprint 1 |
| :--- | :--- | :--- |
| `STUDENT` | Sinh viên | Xem danh sách đề tài đã duyệt, đăng ký đề tài trong thời gian mở đợt, theo dõi trạng thái đăng ký. |
| `LECTURER` | Giảng viên | Đề xuất đề tài mới, chỉnh sửa đề tài bị yêu cầu sửa, xem danh sách sinh viên đăng ký vào đề tài của mình. |
| `HEAD_OF_DEPT` | Chủ nhiệm bộ môn | Duyệt / từ chối / yêu cầu chỉnh sửa đề tài thuộc bộ môn; phê duyệt phân công GVHD. |
| `HEAD_OF_FACULTY` | Chủ nhiệm khoa | Giảng viên kiêm, mỗi khoa (KHMT, KTMT) một người. Chốt lịch / mở lại hội đồng bảo vệ, mở khóa điểm của khoa mình — khoa gắn với chủ đề đề tài (thêm ở Sprint 5). |
| `ACADEMIC_STAFF` | Giáo vụ Khoa | Khởi tạo và quản lý kỳ đồ án, thiết lập mốc thời gian các đợt đăng ký, quản lý danh sách sinh viên/giảng viên đủ điều kiện. |
| `ADMIN` | Quản trị hệ thống | Quản lý tài khoản, gán vai trò (`roles`), cấu hình tham số hệ thống và giám sát nhật ký truy cập. |

---

## 2. Danh sách Product Backlog (Sprint 1)

| ID | Module | User Story / Hạng mục công việc | Vai trò chính | Độ ưu tiên | Story Points | Trạng thái |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| **PB-01** | Auth & RBAC | Là người dùng hệ thống, tôi muốn đăng nhập bằng tài khoản được cấp để truy cập đúng không gian làm việc theo vai trò của mình. | Tất cả vai trò | Cao (High) | 5 | To Do |
| **PB-02** | Auth & RBAC | Là Quản trị viên, tôi muốn quản lý người dùng và gán vai trò (`STUDENT`, `LECTURER`, `HEAD_OF_DEPT`, `ACADEMIC_STAFF`, `ADMIN`) để kiểm soát quyền truy cập API & giao diện. | `ADMIN` | Cao (High) | 5 | To Do |
| **PB-03** | Kỳ đồ án | Là Giáo vụ Khoa, tôi muốn tạo và cấu hình Kỳ đồ án (tên kỳ, năm học, thời gian bắt đầu/kết thúc đợt đăng ký, số SV tối đa/đề tài) để mở đợt thực hiện đồ án. | `ACADEMIC_STAFF` | Cao (High) | 5 | To Do |
| **PB-04** | Quản lý Đề tài | Là Giảng viên, tôi muốn tạo đề xuất đề tài mới (tên đề tài, mô tả, yêu cầu kỹ năng, số lượng SV tối đa) và gửi duyệt lên Bộ môn. | `LECTURER` | Cao (High) | 5 | To Do |
| **PB-05** | Quản lý Đề tài | Là Giảng viên, tôi muốn cập nhật hoặc xóa đề tài của mình khi đề tài đang ở trạng thái Nháp (`DRAFT`) hoặc Cần chỉnh sửa (`REVISION_REQUIRED`). | `LECTURER` | Trung bình (Medium) | 3 | To Do |
| **PB-06** | Quản lý Đề tài | Là Chủ nhiệm bộ môn, tôi muốn xem danh sách đề tài chờ duyệt, thực hiện Duyệt (`APPROVED`), Từ chối (`REJECTED`) hoặc Yêu cầu chỉnh sửa (`REVISION_REQUIRED`) kèm lý do. | `HEAD_OF_DEPT` | Cao (High) | 5 | To Do |
| **PB-07** | Đăng ký Đề tài | Là Sinh viên, tôi muốn xem danh sách các đề tài đã được duyệt (`APPROVED`) trong kỳ hiện tại kèm bộ lọc theo giảng viên, chuyên ngành và số chỗ còn trống. | `STUDENT` | Cao (High) | 3 | To Do |
| **PB-08** | Đăng ký Đề tài | Là Sinh viên, tôi muốn đăng ký vào một đề tài còn trống trong thời gian mở đợt đăng ký và có thể hủy đăng ký trước khi được chốt. | `STUDENT` | Cao (High) | 8 | To Do |
| **PB-09** | Phân công GVHD | Là Chủ nhiệm bộ môn / Giảng viên, tôi muốn xác nhận sinh viên đăng ký và chốt danh sách phân công GVHD chính thức cho từng sinh viên. | `HEAD_OF_DEPT`, `LECTURER` | Cao (High) | 5 | To Do |
| **PB-10** | Dashboard UI | Là người dùng đã đăng nhập, tôi muốn thấy thanh điều hướng (Sidebar/Navbar) và trang tổng quan hiển thị đúng chức năng và số liệu theo vai trò của mình. | Tất cả vai trò | Trung bình (Medium) | 3 | To Do |

---

## 3. Chi tiết Tiêu chí Chấp nhận (Acceptance Criteria) & Nghiệp vụ

### PB-01: Đăng nhập & Quản lý phiên làm việc
* **Mô tả:** Xác thực thông tin đăng nhập (Email/Mã số + Mật khẩu), cấp phát JWT Token (Access Token & Refresh Token) và điều hướng về Dashboard tương ứng.
* **Tiêu chí chấp nhận (AC):**
  * Đăng nhập thành công với tài khoản hợp lệ, trả về thông tin user kèm danh sách `roles`.
  * Sai mật khẩu hoặc tài khoản không tồn tại hiển thị thông báo lỗi rõ ràng, không tiết lộ chi tiết nhạy cảm.
  * Tài khoản bị khóa (`INACTIVE` / `LOCKED`) không thể đăng nhập và nhận thông báo liên hệ Giáo vụ/Admin.
  * Token hết hạn tự động chuyển hướng về trang đăng nhập (`/login`).

### PB-02: Phân quyền & Quản lý Tài khoản
* **Mô tả:** Middleware kiểm tra quyền trên Backend (FastAPI) và Route Guard trên Frontend dựa trên `roles.code`.
* **Tiêu chí chấp nhận (AC):**
  * API trả về mã lỗi `401 Unauthorized` nếu thiếu hoặc sai token; trả về `403 Forbidden` nếu vai trò không được phép gọi endpoint.
  * `ADMIN` có thể tạo tài khoản mới, cập nhật thông tin, khóa/mở khóa tài khoản và gán một hoặc nhiều vai trò cho người dùng.
  * Một giảng viên có thể đồng thời giữ vai trò `LECTURER` và `HEAD_OF_DEPT`.

### PB-03: Quản lý Kỳ đồ án & Đợt đăng ký
* **Mô tả:** Thiết lập khung thời gian và tham số vận hành cho mỗi học kỳ.
* **Tiêu chí chấp nhận (AC):**
  * Tại một thời điểm chỉ có tối đa **01 Kỳ đồ án** ở trạng thái `ACTIVE`.
  * Validate logic thời gian: `registration_start < registration_end <= semester_end`.
  * Tự động khóa chức năng đăng ký đề tài của sinh viên khi thời gian hiện tại nằm ngoài khoảng `[registration_start, registration_end]`.

### PB-04 & PB-05: Đề xuất & Cập nhật Đề tài (Giảng viên)
* **Mô tả:** Quy trình khởi tạo và hoàn thiện nội dung đề tài của giảng viên.
* **Tiêu chí chấp nhận (AC):**
  * Các trường bắt buộc: Tên đề tài (tiếng Việt & tiếng Anh), Mô tả mục tiêu, Công nghệ/Yêu cầu, Số lượng sinh viên tối đa (mặc định 1–2 SV).
  * Trạng thái vòng đời đề tài: `DRAFT` $\rightarrow$ `PENDING_APPROVAL` $\rightarrow$ `APPROVED` / `REVISION_REQUIRED` / `REJECTED`.
  * Khi đề tài đã chuyển sang `APPROVED` và đã có sinh viên đăng ký, giảng viên không được tự ý xóa hoặc giảm số lượng sinh viên tối đa xuống thấp hơn số lượng đã đăng ký.

### PB-06: Phê duyệt Đề tài (Chủ nhiệm bộ môn)
* **Mô tả:** Kiểm duyệt chất lượng và tính phù hợp của đề tài trước khi công bố cho sinh viên.
* **Tiêu chí chấp nhận (AC):**
  * Chỉ hiển thị các đề tài thuộc bộ môn do `HEAD_OF_DEPT` đó quản lý.
  * Bắt buộc nhập ghi chú/lý do (`review_note`) khi chọn hành động Từ chối (`REJECTED`) hoặc Yêu cầu chỉnh sửa (`REVISION_REQUIRED`).
  * Đề tài sau khi bấm `APPROVED` ngay lập tức xuất hiện trên cổng đăng ký của sinh viên.

### PB-07 & PB-08: Tra cứu & Đăng ký Đề tài (Sinh viên)
* **Mô tả:** Cổng thông tin đề tài và luồng đăng ký trực tuyến dành cho sinh viên đủ điều kiện làm đồ án trong kỳ.
* **Tiêu chí chấp nhận (AC):**
  * Sinh viên chỉ thấy các đề tài có trạng thái `APPROVED` thuộc kỳ `ACTIVE`.
  * Mỗi sinh viên chỉ được phép có **01 đăng ký hợp lệ** (`PENDING` hoặc `CONFIRMED`) tại một thời điểm trong kỳ.
  * Hệ thống xử lý đồng thời (concurrency control) để đảm bảo không vượt quá `max_students` của đề tài khi nhiều sinh viên bấm đăng ký cùng lúc.
  * Sinh viên chỉ được phép hủy đăng ký khi đợt đăng ký còn mở và trạng thái đăng ký chưa chuyển sang `CONFIRMED`.

### PB-09: Xác nhận Đăng ký & Phân công GVHD
* **Mô tả:** Chốt danh sách sinh viên thực hiện đề tài và chính thức hóa quan hệ hướng dẫn.
* **Tiêu chí chấp nhận (AC):**
  * Giảng viên hoặc Chủ nhiệm bộ môn xác nhận (`CONFIRMED`) hoặc từ chối (`DECLINED`) yêu cầu đăng ký của sinh viên.
  * Nếu bị từ chối (`DECLINED`), trạng thái của sinh viên được giải phóng để đăng ký đề tài khác (nếu còn trong thời gian đăng ký).
  * Sau khi `CONFIRMED`, hệ thống tự động tạo bản ghi phân công hướng dẫn (`assignments`) liên kết `student_id`, `topic_id`, `lecturer_id` và `semester_id`.

### PB-10: Giao diện Dashboard & Điều hướng theo Vai trò
* **Mô tả:** Giao diện người dùng thống nhất (HTML/CSS/JS kết nối FastAPI) hiển thị động theo quyền hạn.
* **Tiêu chí chấp nhận (AC):**
  * Ẩn các menu và nút thao tác không thuộc thẩm quyền của vai trò đang đăng nhập.
  * Hiển thị các thẻ thống kê nhanh (KPI Cards) phù hợp:
    * **Sinh viên:** Trạng thái đăng ký hiện tại, thông tin GVHD, đếm ngược thời gian hết hạn đăng ký.
    * **Giảng viên:** Số đề tài đã đề xuất, số đề tài chờ duyệt, số lượng sinh viên đã đăng ký.
    * **Chủ nhiệm bộ môn / Giáo vụ:** Tổng số đề tài toàn bộ môn/khoa, số đề tài chờ duyệt, tỷ lệ sinh viên đã có đề tài.

---

## 4. Definition of Done (Tiêu chí hoàn thành Sprint 1)

1. **Code & Repository:** Toàn bộ mã nguồn Frontend và Backend được merge đầy đủ vào nhánh chính (`main`) với cấu trúc thư mục rõ ràng, không còn lỗi xung đột (conflict).
2. **Database:** Script khởi tạo bảng, ràng buộc khóa ngoại (Foreign Keys) và dữ liệu mẫu (`seed data`) cho 5 vai trò chạy thành công trên môi trường Docker.
3. **API & Bảo mật:** Tất cả API của Sprint 1 đều có kiểm tra xác thực JWT và phân quyền RBAC; tài liệu API (Swagger/OpenAPI) đầy đủ.
4. **Kiểm thử:** Vượt qua toàn bộ các kịch bản kiểm thử luồng chính (End-to-End flow): *Giáo vụ mở kỳ $\rightarrow$ Giảng viên tạo đề tài $\rightarrow$ CNBM duyệt đề tài $\rightarrow$ Sinh viên đăng ký $\rightarrow$ Xác nhận phân công GVHD*.