# Activity Diagram — Hệ thống Quản lý Đồ án

Mỗi sơ đồ mô tả luồng hoạt động từ điểm bắt đầu đến kết thúc, các điều kiện rẽ nhánh (hình thoi) và bảng/cột dữ liệu chịu tác động ở từng bước.

Chú giải màu: 🟦 Sinh viên · 🟩 Giảng viên · 🟧 Giáo vụ · 🟪 Chủ nhiệm bộ môn · ⬜ Admin · ⚪ Hệ thống (viền xám) · ◇ Điều kiện rẽ nhánh · nét đứt = hệ thống bên ngoài.

## AD1. Đăng nhập (Use case A1)

Luồng đăng nhập bằng email `.edu` với cơ chế khóa tạm thời sau 3 lần nhập sai mật khẩu, tách riêng thông báo tài khoản bị vô hiệu hóa (`DISABLED`) và đổi mật khẩu lần đầu (US1.1).

```mermaid
flowchart TD
  S(["Bắt đầu"]):::term --> A["Nhập email .edu và mật khẩu"]:::usr
  A --> B{"Email tồn tại?"}:::dec
  B -->|"Không"| X1["Báo sai thông tin đăng nhập"]:::sys
  B -->|"Có"| C{"locked_until<br/>còn hiệu lực?"}:::dec
  C -->|"Có"| X2["Báo tài khoản đang bị khóa tạm thời<br/>(hoặc liên hệ Giáo vụ / Admin)"]:::sys
  C -->|"Không"| D{"Mật khẩu đúng?"}:::dec
  D -->|"Không"| D2{"status = ACTIVE?"}:::dec
  D2 -->|"Không"| X1
  D2 -->|"Có"| F["failed_login_count + 1"]:::sys
  F --> G{"failed_login_count ≥ 3?"}:::dec
  G -->|"Có"| H["Đặt locked_until = NOW + 15 phút"]:::sys
  H --> X3["Báo bị khóa 15 phút"]:::sys
  G -->|"Không"| X4["Báo sai mật khẩu"]:::sys
  D -->|"Có"| E1{"status = ACTIVE?"}:::dec
  E1 -->|"Không"| X5["Báo tài khoản đã bị vô hiệu hóa<br/>(liên hệ Giáo vụ / Admin)"]:::sys
  E1 -->|"Có"| E2{"Có vai trò trong<br/>user_roles?"}:::dec
  E2 -->|"Không"| X6["Báo tài khoản chưa được gán vai trò"]:::sys
  E2 -->|"Có"| I["Reset failed_login_count = 0<br/>ghi last_login_at"]:::sys
  I --> J{"must_change_password = 1?"}:::dec
  J -->|"Có"| K["Bắt buộc đổi mật khẩu lần đầu"]:::usr
  K --> L["Cấp Access JWT theo user_roles"]:::sys
  J -->|"Không"| L
  L --> E(["Kết thúc"]):::term
  X1 --> E
  X2 --> E
  X3 --> E
  X4 --> E
  X5 --> E
  X6 --> E
  classDef term fill:#263238,stroke:#263238,color:#fff
  classDef usr fill:#FFF8E1,stroke:#F9A825,color:#000
  classDef sv fill:#E3F2FD,stroke:#1E88E5,color:#000
  classDef gv fill:#E8F5E9,stroke:#43A047,color:#000
  classDef gvu fill:#FFF3E0,stroke:#EF6C00,color:#000
  classDef cnbm fill:#F3E5F5,stroke:#8E24AA,color:#000
  classDef adm fill:#ECEFF1,stroke:#546E7A,color:#000
  classDef sys fill:#FFFFFF,stroke:#78909C,color:#000
  classDef ext fill:#ECEFF1,stroke:#546E7A,stroke-dasharray: 4 3,color:#000
  classDef dec fill:#FFFDE7,stroke:#FBC02D,color:#000
```

**Dấu vết trong DB**

- `users`: đọc `email`, `status`, `password_hash`; ghi `failed_login_count`, `locked_until`, `last_login_at`, `must_change_password`.
- `user_roles` + `roles`: lấy danh sách vai trò đưa vào ngữ cảnh phiên và `role_permissions` + `resources` cho ma trận quyền.

## AD2. Import người dùng từ Excel/CSV (Use case A5)

Admin tạo tài khoản hàng loạt; các dòng lỗi được ghi nhận riêng để tiếp tục xử lý phần còn lại (US1.2).

```mermaid
flowchart TD
  S(["Bắt đầu"]):::term --> A["Admin chọn file .xlsx / .csv"]:::adm
  A --> B{"Đúng định dạng?"}:::dec
  B -->|"Không"| X["Từ chối file"]:::sys
  B -->|"Có"| C["Tạo user_import_batches<br/>status = PROCESSING"]:::sys
  C --> D["Đọc dòng tiếp theo"]:::sys
  D --> E{"Còn dòng?"}:::dec
  E -->|"Có"| F{"Email, mã SV/GV hợp lệ<br/>và chưa tồn tại?"}:::dec
  F -->|"Không"| G["Ghi user_import_errors<br/>line_no, error_code, raw_data"]:::sys
  G --> D
  F -->|"Có"| H["Tạo users (mật khẩu mặc định,<br/>must_change_password = 1)<br/>+ hồ sơ + user_roles"]:::sys
  H --> D
  E -->|"Hết"| I["Cập nhật total/success/error_rows<br/>status = COMPLETED"]:::sys
  I --> J["Gửi email mật khẩu mặc định<br/>(Dịch vụ Email)"]:::ext
  J --> K["Hiển thị kết quả và cảnh báo các dòng lỗi"]:::adm
  K --> Z(["Kết thúc"]):::term
  X --> Z
  classDef term fill:#263238,stroke:#263238,color:#fff
  classDef usr fill:#FFF8E1,stroke:#F9A825,color:#000
  classDef sv fill:#E3F2FD,stroke:#1E88E5,color:#000
  classDef gv fill:#E8F5E9,stroke:#43A047,color:#000
  classDef gvu fill:#FFF3E0,stroke:#EF6C00,color:#000
  classDef cnbm fill:#F3E5F5,stroke:#8E24AA,color:#000
  classDef adm fill:#ECEFF1,stroke:#546E7A,color:#000
  classDef sys fill:#FFFFFF,stroke:#78909C,color:#000
  classDef ext fill:#ECEFF1,stroke:#546E7A,stroke-dasharray: 4 3,color:#000
  classDef dec fill:#FFFDE7,stroke:#FBC02D,color:#000
```

**Dấu vết trong DB**

- `user_import_batches`: 1 dòng mỗi lần import (`total_rows`, `success_rows`, `error_rows`).
- `user_import_errors`: `error_code` ∈ `DUPLICATE_EMAIL`, `DUPLICATE_CODE`, `INVALID_FORMAT`, `OTHER`; `raw_data` (JSON) lưu nguyên dữ liệu dòng lỗi.
- `users.email`, `student_profiles.student_code`, `lecturer_profiles.lecturer_code` có ràng buộc UNIQUE để phát hiện trùng lặp.

## AD3. Tạo, sửa, xóa và duyệt đề tài (Use case C1a, C1b, C2)

Giảng viên tạo đề tài và gửi bộ môn duyệt (`PENDING_APPROVAL`, không có bước lưu nháp), Chủ nhiệm bộ môn cùng khoa duyệt (`APPROVED`), yêu cầu sửa (`REVISION_REQUESTED`) hoặc từ chối (`REJECTED`); GV chỉ sửa được đề tài đang chờ duyệt / cần chỉnh sửa và chỉ xóa được đề tài chưa duyệt, chưa có SV đăng ký (US2.1, US2.2).

```mermaid
flowchart TD
  S(["Bắt đầu"]):::term --> P0{"Đang trong mốc<br/>TOPIC_PROPOSAL?"}:::dec
  P0 -->|"Không"| P0_ERR["Chặn: ngoài thời gian đề xuất đề tài"]:::sys
  P0_ERR --> Z(["Kết thúc"]):::term
  P0 -->|"Có"| A["GV nhập form: tên, mô tả,<br/>kỹ năng, số SV tối đa"]:::gv
  A --> B{"Dữ liệu hợp lệ?<br/>1 ≤ max_students ≤ 5"}:::dec
  B -->|"Không"| A
  B -->|"Có"| C["Lưu topics<br/>status = PENDING_APPROVAL"]:::sys
  C --> D["Thông báo CNBM cùng khoa có đề tài chờ duyệt"]:::sys
  D --> EDIT_CHK{"GV sửa / xóa<br/>trước khi CNBM duyệt?"}:::dec
  EDIT_CHK -->|"Sửa"| A
  EDIT_CHK -->|"Xóa đề tài"| DEL_OK{"Trạng thái thuộc PENDING_APPROVAL /<br/>REVISION_REQUESTED / REJECTED<br/>và chưa có SV đăng ký?"}:::dec
  DEL_OK -->|"Có"| DEL_DO["Xóa topics và topic_reviews"]:::sys
  DEL_DO --> Z
  DEL_OK -->|"Không"| DEL_ERR["Chặn xóa: đề tài đã duyệt<br/>hoặc đã có SV đăng ký"]:::sys
  DEL_ERR --> Z
  EDIT_CHK -->|"Không"| E["CNBM xem xét đề tài"]:::cnbm
  E --> F{"Quyết định"}:::dec
  F -->|"Chấp nhận"| G["Ghi topic_reviews = APPROVED<br/>topics.status = APPROVED"]:::sys
  G --> H["Đề tài hiển thị công khai cho SV<br/>v_topic_availability<br/>(GV không sửa / xóa được nữa)"]:::sys
  H --> Z
  F -->|"Từ chối"| I["CNBM nhập lý do từ chối"]:::cnbm
  I --> I2{"Có lý do?"}:::dec
  I2 -->|"Không"| I
  I2 -->|"Có"| M["Ghi topic_reviews = REJECTED + note<br/>topics.status = REJECTED"]:::sys
  M --> M2["Thông báo GV"]:::sys
  M2 --> Z
  F -->|"Yêu cầu sửa"| J["CNBM nhập nội dung cần sửa"]:::cnbm
  J --> J2{"Có nội dung?"}:::dec
  J2 -->|"Không"| J
  J2 -->|"Có"| N["Ghi topic_reviews = REVISION_REQUESTED + note<br/>topics.status = REVISION_REQUESTED"]:::sys
  N --> N1["Thông báo GV"]:::sys
  N1 --> N2["GV sửa đề tài và gửi lại<br/>(được sửa đến hết mốc TOPIC_REGISTRATION)"]:::gv
  N2 --> C
  classDef term fill:#263238,stroke:#263238,color:#fff
  classDef usr fill:#FFF8E1,stroke:#F9A825,color:#000
  classDef sv fill:#E3F2FD,stroke:#1E88E5,color:#000
  classDef gv fill:#E8F5E9,stroke:#43A047,color:#000
  classDef gvu fill:#FFF3E0,stroke:#EF6C00,color:#000
  classDef cnbm fill:#F3E5F5,stroke:#8E24AA,color:#000
  classDef adm fill:#ECEFF1,stroke:#546E7A,color:#000
  classDef sys fill:#FFFFFF,stroke:#78909C,color:#000
  classDef ext fill:#ECEFF1,stroke:#546E7A,stroke-dasharray: 4 3,color:#000
  classDef dec fill:#FFFDE7,stroke:#FBC02D,color:#000
```

**Dấu vết trong DB**

- `topics`: `status` bắt đầu ở `PENDING_APPROVAL` → `APPROVED` / `REJECTED` / `REVISION_REQUESTED`; khi GV sửa từ `REVISION_REQUESTED` và gửi lại, trạng thái trở về `PENDING_APPROVAL` (ENUM trong `01-schema.sql` không có `DRAFT`).
- `topic_reviews`: thêm mới một dòng cho mỗi quyết định; CHECK `chk_topic_reviews_note` yêu cầu bắt buộc có `note` khi từ chối hoặc yêu cầu sửa.
- `v_topic_availability`: view chỉ đọc phục vụ hiển thị danh mục đề tài `APPROVED` cho sinh viên.
- Cột `department_id` của `topics` xác định CNBM phụ trách duyệt theo khoa.

## AD4. Đăng ký đề tài theo nguyện vọng 1–3 và duyệt đăng ký (Use case C4, C5, C6a, C6b)

Sinh viên đăng ký 1–3 nguyện vọng theo thứ tự ưu tiên; giảng viên xét duyệt theo quy tắc NV trên được xét trước (trong mốc đăng ký) và tạo đồ án khi nhận sinh viên (US2.3).

```mermaid
flowchart TD
  S(["Bắt đầu"]):::term --> A["SV chọn 1–3 đề tài theo thứ tự NV1–NV3<br/>(kèm ghi chú cho từng GV) và bấm gửi"]:::sv
  A --> B{"Đang mở mốc đăng ký<br/>và SV chưa được nhận?"}:::dec
  B -->|"Không"| X1["Báo: ngoài mốc đăng ký<br/>hoặc SV đã có đề tài"]:::sys
  B -->|"Có"| C{"1–3 NV hợp lệ, không trùng<br/>và chưa bị từ chối ở đề tài đó?"}:::dec
  C -->|"Không"| X2["Báo lỗi danh sách nguyện vọng"]:::sys
  C -->|"Có"| D{"Mỗi đề tài status = APPROVED<br/>và còn chỗ?"}:::dec
  D -->|"Không"| X3["Báo: đề tài chưa duyệt hoặc đã đủ"]:::sys
  D -->|"Có"| E["Lưu topic_registrations<br/>preference_rank 1–3, status = PENDING<br/>(thay thế các NV PENDING cũ)"]:::sys
  E --> ACT{"Hành động tiếp theo?"}:::dec
  ACT -->|"SV hủy 1 NV đang PENDING<br/>(trong mốc đăng ký)"| Q["topic_registrations = CANCELLED<br/>(Sinh viên tự hủy)"]:::sv
  Q --> Z(["Kết thúc"]):::term
  ACT -->|"GV xem và xét duyệt"| F["GV xem nguyện vọng vào đề tài của mình<br/>(ưu tiên NV nhận được ngay lên đầu)"]:::gv
  F --> H{"Quyết định"}:::dec
  H -->|"Từ chối"| I["GV nhập lý do bắt buộc"]:::gv
  I --> I2{"Có lý do?"}:::dec
  I2 -->|"Không"| I
  I2 -->|"Có"| I3["registrations = REJECTED<br/>decided_by, decision_note, decided_at"]:::sys
  I3 --> K1["Thông báo SV bị từ chối<br/>(mở khóa NV dưới nếu có)"]:::sys
  K1 --> Z
  H -->|"Chấp nhận"| J{"Đề tài còn chỗ và SV<br/>chưa thuộc đồ án nào?"}:::dec
  J -->|"Không"| X4["Báo lỗi: đã đủ SV<br/>hoặc SV đã có đề tài"]:::sys
  J -->|"Có"| J2{"Trong mốc ĐK và còn NV trên<br/>(rank nhỏ hơn) đang PENDING?"}:::dec
  J2 -->|"Có"| X5["Chặn: chờ NV trên xét xong<br/>hoặc hết mốc đăng ký"]:::sys
  J2 -->|"Không"| L["registrations = APPROVED<br/>decided_by, decided_at"]:::sys
  L --> M{"Đồ án của đề tài<br/>đã tồn tại?"}:::dec
  M -->|"Chưa"| N["Tạo thesis_projects<br/>advisor_id = GV của đề tài"]:::sys
  N --> O["Thêm SV vào thesis_project_members<br/>mỗi SV 1 đồ án / đợt"]:::sys
  M -->|"Rồi"| O
  O --> P["Tự hủy các NV PENDING khác<br/>của SV trong đợt (CANCELLED)"]:::sys
  P --> R{"Đề tài vừa đủ<br/>max_students?"}:::dec
  R -->|"Có"| R2["Tự từ chối các NV PENDING còn lại<br/>vào đề tài này và thông báo các SV đó"]:::sys
  R2 --> K2["Thông báo SV được nhận"]:::sys
  R -->|"Không"| K2
  K2 --> Z
  X1 --> Z
  X2 --> Z
  X3 --> Z
  X4 --> Z
  X5 --> Z
  classDef term fill:#263238,stroke:#263238,color:#fff
  classDef usr fill:#FFF8E1,stroke:#F9A825,color:#000
  classDef sv fill:#E3F2FD,stroke:#1E88E5,color:#000
  classDef gv fill:#E8F5E9,stroke:#43A047,color:#000
  classDef gvu fill:#FFF3E0,stroke:#EF6C00,color:#000
  classDef cnbm fill:#F3E5F5,stroke:#8E24AA,color:#000
  classDef adm fill:#ECEFF1,stroke:#546E7A,color:#000
  classDef sys fill:#FFFFFF,stroke:#78909C,color:#000
  classDef ext fill:#ECEFF1,stroke:#546E7A,stroke-dasharray: 4 3,color:#000
  classDef dec fill:#FFFDE7,stroke:#FBC02D,color:#000
```

**Dấu vết trong DB**

- `topic_registrations`: cột `preference_rank` (CHECK `chk_reg_rank`: giá trị `1..3`), cột sinh `pending_rank_key` + UNIQUE `uq_reg_student_pending_rank` (mỗi SV tối đa 1 NV `PENDING` cho mỗi thứ hạng 1, 2, 3) và `pending_topic_key` + UNIQUE `uq_reg_student_pending_topic` (không đăng ký trùng 1 đề tài đang `PENDING`).
- Hai trigger `trg_topic_reg_bi` (khi SV gửi) và `trg_topic_reg_bu` (khi GV duyệt) khóa dòng `topics ... FOR UPDATE` và chặn nếu đề tài chưa `APPROVED` hoặc đã đủ `max_students`.
- `thesis_projects.topic_id` UNIQUE → mỗi đề tài đúng một đồ án; `thesis_project_members` UNIQUE `(student_id, period_id)` → mỗi SV chỉ thuộc một đồ án trong một đợt.
- Quy tắc **NV trên xét trước** (chỉ áp dụng khi chưa hết mốc đăng ký), tự động hủy các NV `PENDING` khác của SV khi được nhận, và tự động từ chối các NV chờ còn lại khi đề tài vừa đủ `max_students` được xử lý trong cùng transaction.

## AD5. Giao task và theo dõi tiến độ (Use case D1, D2, D3, D4)

Giảng viên tạo mốc theo tuần/tháng, giao task; sinh viên cập nhật trạng thái; hệ thống tính động trạng thái "quá hạn" khi truy vấn tiến độ (kể cả khi task đang ở `TODO`) (US3.1).

```mermaid
flowchart TD
  S(["Bắt đầu"]):::term --> A["GV tạo mốc tiến độ<br/>tuần / tháng / tùy chỉnh, due_date"]:::gv
  A --> B["Lưu project_milestones"]:::sys
  B --> C["GV tạo task: tiêu đề, mức ưu tiên, deadline,<br/>mốc, người nhận hoặc cả nhóm"]:::gv
  C --> D{"Người nhận thuộc nhóm?<br/>Mốc thuộc cùng đồ án?"}:::dec
  D -->|"Không"| X["DB từ chối (khóa ngoại ghép)"]:::sys
  X --> C
  D -->|"Có"| E["Lưu tasks status = TODO"]:::sys
  E --> F["Tạo notifications TASK_ASSIGNED cho SV"]:::sys
  F --> G["SV thực hiện và cập nhật status<br/>IN_PROGRESS → DONE, completed_at"]:::sv
  F --> H{"Khi xem tiến độ:<br/>deadline < NOW và status ≠ DONE?"}:::dec
  H -->|"Có"| I["Hiển thị Quá hạn"]:::sys
  H -->|"Không"| J["Hiển thị tiến độ bình thường"]:::sys
  G --> Z(["Kết thúc"]):::term
  I --> Z
  J --> Z
  classDef term fill:#263238,stroke:#263238,color:#fff
  classDef usr fill:#FFF8E1,stroke:#F9A825,color:#000
  classDef sv fill:#E3F2FD,stroke:#1E88E5,color:#000
  classDef gv fill:#E8F5E9,stroke:#43A047,color:#000
  classDef gvu fill:#FFF3E0,stroke:#EF6C00,color:#000
  classDef cnbm fill:#F3E5F5,stroke:#8E24AA,color:#000
  classDef adm fill:#ECEFF1,stroke:#546E7A,color:#000
  classDef sys fill:#FFFFFF,stroke:#78909C,color:#000
  classDef ext fill:#ECEFF1,stroke:#546E7A,stroke-dasharray: 4 3,color:#000
  classDef dec fill:#FFFDE7,stroke:#FBC02D,color:#000
```

**Dấu vết trong DB**

- `project_milestones.milestone_type` ∈ `WEEKLY`, `MONTHLY`, `CUSTOM`: GV tạo mốc định kỳ theo tuần/tháng hoặc tùy chỉnh.
- `tasks`: khóa ngoại ghép `(milestone_id, project_id)` và `(project_id, assignee_id)` đảm bảo task thuộc đúng đồ án và thành viên nhóm.
- Trạng thái "Quá hạn" được tính động từ biểu thức `status <> 'DONE' AND deadline < NOW()`, áp dụng cho mọi task chưa `DONE` (kể cả `TODO` lẫn `IN_PROGRESS`).

## AD6. Nộp và duyệt báo cáo tiến độ (Use case D5, D6, D7)

SV nộp báo cáo kèm file và/hoặc link theo mốc; GV duyệt hoặc yêu cầu sửa; nộp lại tạo phiên bản mới (US3.2).

```mermaid
flowchart TD
  S(["Bắt đầu"]):::term --> A["SV chọn mốc tiến độ, nhập tiêu đề, nội dung"]:::sv
  A --> C{"Đính kèm?"}:::dec
  C -->|"File"| D{"PDF hoặc DOCX<br/>và ≤ 20MB?"}:::dec
  D -->|"Không"| X["Báo lỗi tệp đính kèm"]:::sys
  X --> C
  D -->|"Có"| C2["Thêm vào danh sách đính kèm"]:::sys
  C -->|"Link"| F{"URL bắt đầu bằng http(s)://?"}:::dec
  F -->|"Không"| X
  F -->|"Có"| C2
  C2 --> C
  C -->|"Gửi báo cáo"| H["Lưu progress_reports (SUBMITTED, version_no)<br/>+ report_attachments trong 1 transaction"]:::sys
  H --> I["Thông báo GV"]:::sys
  I --> J["GV xem báo cáo, file, link"]:::gv
  J --> K{"Quyết định"}:::dec
  K -->|"Duyệt"| L["status = APPROVED<br/>feedback, reviewed_by, reviewed_at"]:::sys
  L --> Z(["Kết thúc"]):::term
  K -->|"Yêu cầu sửa"| M["status = REVISION_REQUESTED + feedback"]:::sys
  M --> N["Thông báo SV"]:::sys
  N --> O["SV chỉnh sửa và nộp lại<br/>dòng mới, version_no + 1"]:::sv
  O --> C
  classDef term fill:#263238,stroke:#263238,color:#fff
  classDef usr fill:#FFF8E1,stroke:#F9A825,color:#000
  classDef sv fill:#E3F2FD,stroke:#1E88E5,color:#000
  classDef gv fill:#E8F5E9,stroke:#43A047,color:#000
  classDef gvu fill:#FFF3E0,stroke:#EF6C00,color:#000
  classDef cnbm fill:#F3E5F5,stroke:#8E24AA,color:#000
  classDef adm fill:#ECEFF1,stroke:#546E7A,color:#000
  classDef sys fill:#FFFFFF,stroke:#78909C,color:#000
  classDef ext fill:#ECEFF1,stroke:#546E7A,stroke-dasharray: 4 3,color:#000
  classDef dec fill:#FFFDE7,stroke:#FBC02D,color:#000
```

**Dấu vết trong DB**

- `report_attachments`: CHECK `chk_attachment_shape` kiểm tra loại tệp PDF/DOCX, dung lượng ≤ 20 971 520 byte và định dạng liên kết `http(s)://`.
- `progress_reports`: UNIQUE `(project_id, report_type, milestone_key, version_no)`; mỗi lần nộp lại tạo một dòng phiên bản mới (`version_no + 1`).
- CHECK `chk_reports_reviewed`: khi đã duyệt hoặc yêu cầu sửa bắt buộc có `reviewed_by`.
- Báo cáo cuối kỳ sử dụng chung luồng này với `report_type = 'FINAL'`.

## AD7. Tạo slot và đặt lịch họp (Use case E1, E2, E3)

GV mở khung giờ rảnh, SV đặt lịch họp; cơ chế cập nhật nguyên tử đảm bảo mỗi slot chỉ được đặt bởi một sinh viên (US3.3).

```mermaid
flowchart TD
  S(["Bắt đầu"]):::term --> A["GV chọn khung giờ rảnh<br/>vd chiều thứ 6, 14:00–16:00"]:::gv
  A --> B{"Họp online hay trực tiếp?"}:::dec
  B -->|"Online"| C0{"Cách tạo link?"}:::dec
  C0 -->|"Tự động"| C1["Tạo link họp tự động<br/>(Google Meet / Teams)"]:::ext
  C0 -->|"Nhập tay"| C2["GV nhập tay meeting_link"]:::gv
  B -->|"Trực tiếp"| D["Chọn phòng họp<br/>room_id bắt buộc"]:::gv
  C1 --> E{"GV đã có slot bắt đầu cùng giờ?"}:::dec
  C2 --> E
  D --> E
  E -->|"Có"| X1["Báo trùng slot, chọn giờ khác"]:::sys
  X1 --> A
  E -->|"Không"| F["Tạo các slot 30 phút<br/>status = AVAILABLE"]:::sys
  F --> G["Hiển thị Calendar của nhóm đồ án"]:::sys
  G --> H["SV trong nhóm chọn slot và xác nhận"]:::sv
  H --> I{"UPDATE ... WHERE status = AVAILABLE<br/>ảnh hưởng đúng 1 dòng?"}:::dec
  I -->|"Không"| X2["Báo slot vừa bị đặt, chọn slot khác"]:::sys
  X2 --> G
  I -->|"Có"| J["slot = BOOKED<br/>project_id, booked_by, booked_at"]:::sys
  J --> K["Thông báo GV và SV"]:::sys
  K --> Z(["Kết thúc"]):::term
  classDef term fill:#263238,stroke:#263238,color:#fff
  classDef usr fill:#FFF8E1,stroke:#F9A825,color:#000
  classDef sv fill:#E3F2FD,stroke:#1E88E5,color:#000
  classDef gv fill:#E8F5E9,stroke:#43A047,color:#000
  classDef gvu fill:#FFF3E0,stroke:#EF6C00,color:#000
  classDef cnbm fill:#F3E5F5,stroke:#8E24AA,color:#000
  classDef adm fill:#ECEFF1,stroke:#546E7A,color:#000
  classDef sys fill:#FFFFFF,stroke:#78909C,color:#000
  classDef ext fill:#ECEFF1,stroke:#546E7A,stroke-dasharray: 4 3,color:#000
  classDef dec fill:#FFFDE7,stroke:#FBC02D,color:#000
```

**Dấu vết trong DB**

- `meeting_slots`: UNIQUE `(lecturer_id, start_at)` chống trùng slot của GV; CHECK `chk_slots_room` (họp `OFFLINE` bắt buộc có phòng); CHECK `chk_slots_booked` (`BOOKED` bắt buộc có nhóm và người đặt).
- Khóa ngoại ghép `(project_id, lecturer_id)` đảm bảo chỉ nhóm do GV đó hướng dẫn mới đặt được; `(project_id, booked_by)` đảm bảo người đặt thuộc nhóm.
- Tranh chấp đặt slot đồng thời được xử lý bằng câu lệnh `UPDATE ... WHERE id = ? AND status = 'AVAILABLE'` kiểm tra số dòng bị ảnh hưởng.
- Link Google Meet/Teams do dịch vụ ngoài tạo hoặc GV nhập tay và lưu tại `meeting_link`.

## AD8. Tổ chức hội đồng và xem lịch bảo vệ (Use case F1, F2, F3, F4, F5)

Giáo vụ lập hội đồng, hệ thống kiểm tra xung đột phòng/giờ/giảng viên, Chủ nhiệm khoa chốt hội đồng, sinh viên và giảng viên xem lịch bảo vệ (US4.1, US4.2).

```mermaid
flowchart TD
  S(["Bắt đầu"]):::term --> A["Giáo vụ chốt danh sách đồ án đủ điều kiện<br/>thesis_projects = ELIGIBLE_FOR_DEFENSE"]:::gvu
  A --> B["Giáo vụ tạo hội đồng: mã, phòng, ngày giờ<br/>defense_councils = DRAFT"]:::gvu
  B --> B2{"Phòng họp bị trùng giờ<br/>với hội đồng khác?"}:::dec
  B2 -->|"Có"| X0["Báo lỗi trùng phòng, chọn phòng/giờ khác"]:::sys
  X0 --> B
  B2 -->|"Không"| C["Thêm thành viên: Chủ tịch, Thư ký, Ủy viên<br/>council_members"]:::gvu
  C --> D{"GV trùng giờ hội đồng khác<br/>hoặc đã có Chủ tịch/Thư ký?"}:::dec
  D -->|"Có"| X1["Báo lỗi, chọn GV khác"]:::sys
  X1 --> C
  D -->|"Không"| E["Xếp lượt bảo vệ từng đồ án:<br/>thứ tự, giờ, GV phản biện<br/>defense_sessions"]:::gvu
  E --> F{"Giờ lượt nằm trong khung giờ HĐ,<br/>phản biện khác GVHD và không trùng lịch?"}:::dec
  F -->|"Không"| X2["Báo lỗi, chọn giờ hoặc phản biện khác"]:::sys
  X2 --> E
  F -->|"Có"| G["Gửi Chủ nhiệm khoa xem xét<br/>(thông báo COUNCIL_PENDING)"]:::gvu
  G --> H{"Chủ nhiệm khoa chốt hội đồng?"}:::dec
  H -->|"Không"| I["Trả Giáo vụ chỉnh sửa<br/>hội đồng vẫn DRAFT"]:::cnbm
  I --> C
  H -->|"Có"| J["status = APPROVED<br/>approved_by, approved_at"]:::sys
  J --> K["Thông báo SV và GV liên quan"]:::sys
  K --> L1["SV xem Thông tin bảo vệ: GV + vai trò,<br/>giờ, phòng, đếm ngược, sơ đồ phòng"]:::sv
  K --> L2["GV, CNBM, Chủ nhiệm khoa, Giáo vụ xem lịch<br/>hội đồng và danh sách bảo vệ"]:::usr
  L1 --> Z(["Kết thúc"]):::term
  L2 --> Z
  classDef term fill:#263238,stroke:#263238,color:#fff
  classDef usr fill:#FFF8E1,stroke:#F9A825,color:#000
  classDef sv fill:#E3F2FD,stroke:#1E88E5,color:#000
  classDef gv fill:#E8F5E9,stroke:#43A047,color:#000
  classDef gvu fill:#FFF3E0,stroke:#EF6C00,color:#000
  classDef cnbm fill:#F3E5F5,stroke:#8E24AA,color:#000
  classDef adm fill:#ECEFF1,stroke:#546E7A,color:#000
  classDef sys fill:#FFFFFF,stroke:#78909C,color:#000
  classDef ext fill:#ECEFF1,stroke:#546E7A,stroke-dasharray: 4 3,color:#000
  classDef dec fill:#FFFDE7,stroke:#FBC02D,color:#000
```

**Dấu vết trong DB**

- `council_members`: UNIQUE `uq_council_one_chair_one_secretary` và trigger `trg_council_members_bi` kiểm tra trùng lịch giảng viên giữa các hội đồng và giới hạn mỗi hội đồng một Chủ tịch, một Thư ký.
- `defense_sessions`: trigger `trg_defense_sessions_bi` chặn phản biện trùng GVHD, trùng giờ hoặc tham gia hội đồng khác cùng giờ; UNIQUE `project_id` đảm bảo mỗi đồ án có một lượt bảo vệ.
- CHECK `chk_councils_approved`: trạng thái `APPROVED` bắt buộc có `approved_by` và `approved_at`.
- Ràng buộc kiểm tra trùng phòng giữa các hội đồng và khung giờ của từng lượt bảo vệ nằm trong khung giờ hội đồng được kiểm tra ở tầng nghiệp vụ.

## AD9. Chấm điểm và tổng kết (Use case G2, G3, G4, G5)

Mỗi người chấm nhập phiếu điểm theo barem của vai trò; điểm tổng kết được tổng hợp theo trọng số từ ba vai trò (US4.3).

```mermaid
flowchart TD
  S(["Bắt đầu"]):::term --> A["Người chấm mở phiếu điểm cho từng SV<br/>vai trò: Hướng dẫn / Phản biện / Hội đồng"]:::gv
  A --> B["Nạp barem theo đợt và vai trò<br/>grade_rubrics, rubric_criteria"]:::sys
  B --> C["Nhập điểm và nhận xét từng tiêu chí"]:::gv
  C --> D{"0 ≤ điểm ≤ max_score từng tiêu chí<br/>và tổng 0–10?"}:::dec
  D -->|"Không"| X["Báo lỗi điểm"]:::sys
  X --> C
  D -->|"Có"| E["Tính total_score<br/>Lưu grades = DRAFT + grade_details"]:::sys
  E --> F["Nhập nhận xét chung, nộp phiếu<br/>status = SUBMITTED"]:::gv
  F --> G{"Là điểm bảo vệ hội đồng?"}:::dec
  G -->|"Có"| H["Giáo vụ điều chỉnh nếu cần"]:::gvu
  H --> I["Chủ tịch chốt điểm<br/>status = APPROVED<br/>(Chủ nhiệm khoa mở khóa khi cần sửa)"]:::cnbm
  I --> J
  G -->|"Không"| J["Gộp điểm: trung bình mỗi vai trò,<br/>nhân trọng số<br/>v_student_final_scores"]:::sys
  J --> K{"roles_graded = 3?"}:::dec
  K -->|"Chưa đủ"| L["Hiển thị điểm tạm"]:::sys
  K -->|"Đủ"| M["Hiển thị điểm tổng kết"]:::sys
  L --> N["SV, GV, Giáo vụ, CNBM, Chủ nhiệm khoa xem điểm<br/>và nhận xét theo quyền"]:::usr
  M --> N
  N --> Z(["Kết thúc"]):::term
  classDef term fill:#263238,stroke:#263238,color:#fff
  classDef usr fill:#FFF8E1,stroke:#F9A825,color:#000
  classDef sv fill:#E3F2FD,stroke:#1E88E5,color:#000
  classDef gv fill:#E8F5E9,stroke:#43A047,color:#000
  classDef gvu fill:#FFF3E0,stroke:#EF6C00,color:#000
  classDef cnbm fill:#F3E5F5,stroke:#8E24AA,color:#000
  classDef adm fill:#ECEFF1,stroke:#546E7A,color:#000
  classDef sys fill:#FFFFFF,stroke:#78909C,color:#000
  classDef ext fill:#ECEFF1,stroke:#546E7A,stroke-dasharray: 4 3,color:#000
  classDef dec fill:#FFFDE7,stroke:#FBC02D,color:#000
```

**Dấu vết trong DB**

- `grades`: mỗi phiếu tương ứng 1 người chấm × 1 SV × 1 vai trò (UNIQUE `uq_grades_once`); khóa ngoại ghép `(rubric_id, grader_role)` đảm bảo sử dụng đúng barem theo vai trò.
- CHECK `chk_grades_score` đảm bảo `total_score` nằm trong khoảng `0–10`; kiểm tra điểm từng tiêu chí `≤ max_score` và khớp `total_score` được thực hiện ở tầng nghiệp vụ.
- `v_student_final_scores` tổng hợp điểm từ các phiếu có trạng thái `SUBMITTED` và `APPROVED`; khi `roles_graded < 3`, hệ thống hiển thị điểm tạm.

## AD10. Quản lý học kỳ, đợt đồ án và mốc thời gian (Use case B1, B2)

Giáo vụ Khoa tạo/cập nhật học kỳ (tối đa 1 học kỳ hiện tại) và thiết lập đợt đồ án với 4 mốc thời gian không chồng lấn (PB-03).

```mermaid
flowchart TD
  S(["Bắt đầu"]):::term --> A["Giáo vụ nhập thông tin học kỳ:<br/>mã, tên, start_date, end_date, is_current"]:::gvu
  A --> B{"end_date > start_date<br/>và mã chưa trùng?"}:::dec
  B -->|"Không"| X1["Báo lỗi thông tin học kỳ"]:::sys
  X1 --> A
  B -->|"Có"| C{"is_current = 1?"}:::dec
  C -->|"Có"| D["Bỏ cờ is_current của học kỳ cũ"]:::sys
  D --> E["Lưu semesters"]:::sys
  C -->|"Không"| E
  E --> F["Giáo vụ tạo/sửa đợt đồ án và 4 mốc:<br/>Đề xuất, Đăng ký, Nộp báo cáo, Bảo vệ"]:::gvu
  F --> G{"Tên đợt chưa trùng và các mốc<br/>nằm trong ngày học kỳ, không chồng lấn?"}:::dec
  G -->|"Không"| X2["Báo lỗi khoảng ngày hoặc thứ tự mốc"]:::sys
  X2 --> F
  G -->|"Có"| H["Lưu thesis_periods và period_milestones"]:::sys
  H --> I["Hệ thống tự động mở/khóa chức năng<br/>theo thời gian hiện tại của từng mốc"]:::sys
  I --> Z(["Kết thúc"]):::term
  classDef term fill:#263238,stroke:#263238,color:#fff
  classDef gvu fill:#FFF3E0,stroke:#EF6C00,color:#000
  classDef sys fill:#FFFFFF,stroke:#78909C,color:#000
  classDef dec fill:#FFFDE7,stroke:#FBC02D,color:#000
```

**Dấu vết trong DB**

- `semesters`: UNIQUE `uq_semesters_code` (mã học kỳ), cột sinh `current_key` + UNIQUE `uq_semesters_one_current` đảm bảo tối đa 1 học kỳ hiện tại; CHECK `chk_semesters_dates` (`end_date > start_date`).
- `thesis_periods`: UNIQUE `uq_periods_semester_name` `(semester_id, name)`.
- `period_milestones`: CHECK `chk_period_milestones_time` (`end_at >= start_at`); thứ tự không chồng lấn giữa `TOPIC_PROPOSAL` → `TOPIC_REGISTRATION` → `REPORT_SUBMISSION` → `DEFENSE` và nằm trong phạm vi ngày học kỳ được kiểm tra ở tầng ứng dụng.

## AD11. Phân công sinh viên chưa có đề tài (Use case C8)

Sau khi hết mốc đăng ký, Chủ nhiệm bộ môn xem danh sách sinh viên toàn trường chưa có đề tài và xếp vào đề tài đã duyệt, còn chỗ thuộc bộ môn mình (PB-09).

```mermaid
flowchart TD
  S(["Bắt đầu"]):::term --> A["CNBM xem danh sách SV toàn trường chưa có đề tài<br/>và đề tài còn chỗ của bộ môn mình"]:::cnbm
  A --> B{"Đã hết mốc đăng ký<br/>TOPIC_REGISTRATION?"}:::dec
  B -->|"Chưa"| X1["Khóa nút Phân công (chỉ xem)"]:::sys
  X1 --> Z(["Kết thúc"]):::term
  B -->|"Rồi"| C["CNBM chọn SV, đề tài của bộ môn<br/>và nhập ghi chú (tùy chọn)"]:::cnbm
  C --> D{"Đề tài thuộc bộ môn CNBM,<br/>APPROVED và còn chỗ?"}:::dec
  D -->|"Không"| X2["Báo lỗi điều kiện đề tài"]:::sys
  X2 --> C
  D -->|"Có"| E{"SV chưa có trong<br/>thesis_project_members?"}:::dec
  E -->|"Đã có"| X3["Báo lỗi: SV đã được phân công<br/>(nêu rõ đề tài, người, thời điểm)"]:::sys
  X3 --> A
  E -->|"Chưa"| F["Ghi topic_registrations = APPROVED<br/>+ tạo/gắn thesis_projects & members"]:::sys
  F --> G["Tự hủy các NV PENDING khác của SV<br/>và tự từ chối NV chờ nếu đề tài vừa đủ"]:::sys
  G --> H["Thông báo SV và GV hướng dẫn"]:::sys
  H --> Z
  classDef term fill:#263238,stroke:#263238,color:#fff
  classDef cnbm fill:#F3E5F5,stroke:#8E24AA,color:#000
  classDef sys fill:#FFFFFF,stroke:#78909C,color:#000
  classDef dec fill:#FFFDE7,stroke:#FBC02D,color:#000
```

**Dấu vết trong DB**

- `thesis_project_members`: khóa duy nhất `uq_member_one_project_per_period` `(student_id, period_id)` chặn trường hợp hai Chủ nhiệm bộ môn cùng phân công một sinh viên tại cùng thời điểm.
- `topic_registrations`: ghi một bản ghi `APPROVED` với `decision_note = 'Chủ nhiệm bộ môn phân công'` để đồng bộ số chỗ đã nhận (`approved_count`) và lịch sử của sinh viên.
- `notifications`: gửi thông báo `TOPIC_ASSIGNED` cho cả sinh viên và giảng viên hướng dẫn.
