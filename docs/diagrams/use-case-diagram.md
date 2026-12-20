# Use Case Diagram — Hệ thống Quản lý Đồ án

## 1. Tác nhân (Actors)

| Actor | Vai trò trong DB (`roles.code`) | Mô tả chức năng chính |
|---|---|---|
| Sinh viên | `STUDENT` | Đăng ký nguyện vọng đề tài, thực hiện task, nộp báo cáo tiến độ, đặt lịch họp, xem lịch bảo vệ, xem điểm |
| Giảng viên | `LECTURER` | Đề xuất đề tài, duyệt nguyện vọng sinh viên, giao task, duyệt báo cáo, mở slot họp, chấm điểm (theo ngữ cảnh: GV hướng dẫn / phản biện / thành viên hội đồng) |
| Chủ nhiệm bộ môn | `HEAD_OF_DEPT` | Duyệt đề tài, xem nguyện vọng đăng ký, phân công sinh viên chưa có đề tài (sau mốc ĐK), xem tiến độ đồ án của bộ môn, xem hội đồng |
| Chủ nhiệm khoa | `HEAD_OF_FACULTY` | Giảng viên kiêm, mỗi khoa một người: chốt lịch / mở lại hội đồng bảo vệ, mở khóa điểm đã chốt của khoa mình (khoa của chủ đề đề tài) |
| Giáo vụ Khoa | `ACADEMIC_STAFF` | Quản lý học kỳ/đợt đồ án, lập hội đồng, xếp phòng, lên lịch bảo vệ, cấu hình barem, điều chỉnh điểm bảo vệ |
| System Admin | `ADMIN` | Cấp tài khoản, import người dùng, phân quyền |
| Dịch vụ Email, Google Meet / Teams | (hệ thống ngoài) | Gửi mật khẩu mặc định; tạo link họp trực tuyến |

Một người dùng có thể đảm nhiệm nhiều vai trò (bảng `user_roles`), chẳng hạn một giảng viên có thể đồng thời là Chủ nhiệm bộ môn; trong sơ đồ, mỗi vai trò được biểu diễn thành một tác nhân riêng.

## 2. Sơ đồ Use Case theo nhóm chức năng

Các hình elip nét liền là use case chính; các hình nét đứt là use case con (`«include»` / `«extend»`).

### 2.1 Tài khoản và phân quyền (EP1)

```mermaid
flowchart LR
  ALL["👤 Người dùng<br/>(mọi vai trò)"]:::actor
  GV["👤 Giảng viên"]:::actor
  GVU["👤 Giáo vụ Khoa"]:::actor
  CNBM["👤 Chủ nhiệm<br/>bộ môn"]:::actor
  ADM["👤 System Admin"]:::actor
  MAIL["⚙ Dịch vụ Email"]:::ext
  subgraph SYS["Hệ thống quản lý đồ án — Tài khoản và phân quyền"]
    A1(["A1. Đăng nhập"]):::uc
    A1_i1(["Kiểm tra khóa tạm thời (sai 3 lần → khóa 15 phút)"]):::sub
    A1_i2(["Cấp JWT theo vai trò"]):::sub
    A1_x1(["Đổi mật khẩu lần đầu"]):::sub
    A2(["A2. Xem và cập nhật hồ sơ cá nhân"]):::uc
    A3(["A3. Xem danh sách người dùng"]):::uc
    A4(["A4. Quản lý tài khoản (tạo, sửa, khóa, xóa)"]):::uc
    A5(["A5. Import SV/GV từ file Excel/CSV"]):::uc
    A5_i1(["Cảnh báo dòng lỗi (trùng email, mã SV)"]):::sub
    A5_i2(["Gửi email mật khẩu mặc định"]):::sub
    A6(["A6. Gán vai trò và thiết lập quyền"]):::uc
    A7(["A7. Xem thông báo"]):::uc
  end
  ALL --- A1
  A1 -.->|"«include»"| A1_i1
  A1 -.->|"«include»"| A1_i2
  A1_x1 -.->|"«extend»"| A1
  ALL --- A2
  GV --- A3
  GVU --- A3
  CNBM --- A3
  ADM --- A3
  ADM --- A4
  ADM --- A5
  A5 -.->|"«include»"| A5_i1
  A5 -.->|"«include»"| A5_i2
  A5_i2 --- MAIL
  ADM --- A6
  ALL --- A7
  classDef actor fill:#FFF3E0,stroke:#EF6C00,color:#000
  classDef ext fill:#ECEFF1,stroke:#546E7A,stroke-dasharray: 4 3,color:#000
  classDef uc fill:#E3F2FD,stroke:#1E88E5,color:#000
  classDef sub fill:#FFFFFF,stroke:#90A4AE,stroke-dasharray: 3 3,color:#000
```

### 2.2 Học kỳ và đợt đồ án

```mermaid
flowchart LR
  GVU["👤 Giáo vụ Khoa"]:::actor
  SV["👤 Sinh viên"]:::actor
  GV["👤 Giảng viên"]:::actor
  CNBM["👤 Chủ nhiệm<br/>bộ môn"]:::actor
  ADM["👤 System Admin"]:::actor
  subgraph SYS["Hệ thống quản lý đồ án — Học kỳ và đợt đồ án"]
    B1(["B1. Quản lý học kỳ và đợt đồ án"]):::uc
    B2(["B2. Thiết lập mốc thời gian của đợt"]):::uc
    B3(["B3. Xem học kỳ, mốc thời gian, đề tài/đồ án các học kỳ"]):::uc
  end
  GVU --- B1
  GVU --- B2
  SV --- B3
  GV --- B3
  CNBM --- B3
  GVU --- B3
  ADM --- B3
  classDef actor fill:#FFF3E0,stroke:#EF6C00,color:#000
  classDef ext fill:#ECEFF1,stroke:#546E7A,stroke-dasharray: 4 3,color:#000
  classDef uc fill:#E3F2FD,stroke:#1E88E5,color:#000
  classDef sub fill:#FFFFFF,stroke:#90A4AE,stroke-dasharray: 3 3,color:#000
```

### 2.3 Đề tài và đăng ký (EP2 & PB-09)

```mermaid
flowchart LR
  GV["👤 Giảng viên"]:::actor
  CNBM["👤 Chủ nhiệm<br/>bộ môn"]:::actor
  SV["👤 Sinh viên"]:::actor
  GVU["👤 Giáo vụ Khoa"]:::actor
  ADM["👤 System Admin"]:::actor
  subgraph SYS["Hệ thống quản lý đồ án — Đề tài và đăng ký"]
    C1a(["C1a. Tạo, sửa đề tài (Chờ duyệt / Cần chỉnh sửa)"]):::uc
    C1_x1(["Gửi bộ môn duyệt (Chờ bộ môn duyệt)"]):::sub
    C1b(["C1b. Xóa đề tài chưa duyệt"]):::uc
    C2(["C2. Duyệt đề tài"]):::uc
    C2_x1(["Từ chối (bắt buộc lý do)"]):::sub
    C2_x2(["Yêu cầu sửa (bắt buộc lý do)"]):::sub
    C3(["C3. Xem danh mục đề tài"]):::uc
    C4(["C4. Đăng ký đề tài theo nguyện vọng 1–3"]):::uc
    C4_i1(["Kiểm tra trong mốc đăng ký, 1–3 NV không trùng, đề tài đã duyệt và còn chỗ"]):::sub
    C5(["C5. Hủy nguyện vọng đăng ký"]):::uc
    C6a(["C6a. Chấp nhận nguyện vọng của sinh viên"]):::uc
    C6_i1(["Kiểm tra còn chỗ và NV trên đã xét xong (trong mốc ĐK)"]):::sub
    C6_i2(["Tạo đồ án, thêm SV vào nhóm và tự hủy NV khác"]):::sub
    C6b(["C6b. Từ chối nguyện vọng của sinh viên"]):::uc
    C6_i3(["Bắt buộc nhập lý do từ chối"]):::sub
    C7(["C7. Xem nguyện vọng đăng ký và danh sách chưa có đề tài"]):::uc
    C8(["C8. Phân công sinh viên chưa có đề tài (sau mốc ĐK)"]):::uc
    C8_i1(["Kiểm tra hết mốc ĐK, đề tài của bộ môn còn chỗ và thêm SV vào nhóm"]):::sub
  end
  GV --- C1a
  C1_x1 -.->|"«extend»"| C1a
  GV --- C1b
  CNBM --- C2
  C2_x1 -.->|"«extend»"| C2
  C2_x2 -.->|"«extend»"| C2
  SV --- C3
  GV --- C3
  GVU --- C3
  CNBM --- C3
  ADM --- C3
  SV --- C4
  C4 -.->|"«include»"| C4_i1
  SV --- C5
  GV --- C6a
  C6a -.->|"«include»"| C6_i1
  C6a -.->|"«include»"| C6_i2
  GV --- C6b
  C6b -.->|"«include»"| C6_i3
  GVU --- C7
  CNBM --- C7
  CNBM --- C8
  C8 -.->|"«include»"| C8_i1
  classDef actor fill:#FFF3E0,stroke:#EF6C00,color:#000
  classDef ext fill:#ECEFF1,stroke:#546E7A,stroke-dasharray: 4 3,color:#000
  classDef uc fill:#E3F2FD,stroke:#1E88E5,color:#000
  classDef sub fill:#FFFFFF,stroke:#90A4AE,stroke-dasharray: 3 3,color:#000
```

### 2.4 Tiến độ đồ án (EP3)

```mermaid
flowchart LR
  GV["👤 Giảng viên"]:::actor
  SV["👤 Sinh viên"]:::actor
  GVU["👤 Giáo vụ Khoa"]:::actor
  CNBM["👤 Chủ nhiệm<br/>bộ môn"]:::actor
  subgraph SYS["Hệ thống quản lý đồ án — Tiến độ đồ án"]
    D1(["D1. Tạo mốc tiến độ theo tuần/tháng"]):::uc
    D2(["D2. Giao và quản lý task"]):::uc
    D2_i1(["Gửi thông báo tự động tới SV"]):::sub
    D3(["D3. Xem mốc tiến độ và task"]):::uc
    D4(["D4. Cập nhật trạng thái task"]):::uc
    D5(["D5. Nộp báo cáo tiến độ theo mốc"]):::uc
    D5_x1(["Đính kèm file PDF/DOCX tối đa 20MB"]):::sub
    D5_x2(["Đính kèm link GitHub/Figma"]):::sub
    D6(["D6. Xem báo cáo tiến độ"]):::uc
    D7(["D7. Nhận xét, duyệt hoặc yêu cầu sửa báo cáo"]):::uc
  end
  GV --- D1
  GV --- D2
  D2 -.->|"«include»"| D2_i1
  SV --- D3
  GV --- D3
  GVU --- D3
  CNBM --- D3
  SV --- D4
  SV --- D5
  D5_x1 -.->|"«extend»"| D5
  D5_x2 -.->|"«extend»"| D5
  GV --- D6
  GVU --- D6
  CNBM --- D6
  GV --- D7
  classDef actor fill:#FFF3E0,stroke:#EF6C00,color:#000
  classDef ext fill:#ECEFF1,stroke:#546E7A,stroke-dasharray: 4 3,color:#000
  classDef uc fill:#E3F2FD,stroke:#1E88E5,color:#000
  classDef sub fill:#FFFFFF,stroke:#90A4AE,stroke-dasharray: 3 3,color:#000
```

### 2.5 Lịch họp với giảng viên hướng dẫn (US3.3)

```mermaid
flowchart LR
  GV["👤 Giảng viên"]:::actor
  SV["👤 Sinh viên"]:::actor
  MEET["⚙ Google Meet / Teams"]:::ext
  subgraph SYS["Hệ thống quản lý đồ án — Lịch họp với giảng viên hướng dẫn"]
    E1(["E1. Tạo slot lịch họp"]):::uc
    E1_x1(["Tạo link họp online tự động"]):::sub
    E1_x2(["Chọn phòng họp (họp trực tiếp)"]):::sub
    E2(["E2. Xem lịch họp (Calendar)"]):::uc
    E3(["E3. Đăng ký slot họp"]):::uc
    E3_i1(["Khóa slot (không SV khác đặt được)"]):::sub
    E3_i2(["Thông báo GV và SV"]):::sub
    E4(["E4. Sửa hoặc xóa slot"]):::uc
  end
  GV --- E1
  E1_x1 -.->|"«extend»"| E1
  E1_x1 --- MEET
  E1_x2 -.->|"«extend»"| E1
  SV --- E2
  GV --- E2
  SV --- E3
  E3 -.->|"«include»"| E3_i1
  E3 -.->|"«include»"| E3_i2
  GV --- E4
  classDef actor fill:#FFF3E0,stroke:#EF6C00,color:#000
  classDef ext fill:#ECEFF1,stroke:#546E7A,stroke-dasharray: 4 3,color:#000
  classDef uc fill:#E3F2FD,stroke:#1E88E5,color:#000
  classDef sub fill:#FFFFFF,stroke:#90A4AE,stroke-dasharray: 3 3,color:#000
```

### 2.6 Hội đồng bảo vệ (EP4)

```mermaid
flowchart LR
  GVU["👤 Giáo vụ Khoa"]:::actor
  CNBM["👤 Chủ nhiệm<br/>bộ môn"]:::actor
  CNK["👤 Chủ nhiệm<br/>khoa"]:::actor
  SV["👤 Sinh viên"]:::actor
  GV["👤 Giảng viên"]:::actor
  subgraph SYS["Hệ thống quản lý đồ án — Hội đồng bảo vệ"]
    F1(["F1. Chốt danh sách đồ án đủ điều kiện bảo vệ"]):::uc
    F2(["F2. Lập hội đồng, xếp phòng và giờ"]):::uc
    F3(["F3. Phân công Chủ tịch, Thư ký, ủy viên và GV phản biện"]):::uc
    F3_i1(["Kiểm tra xung đột lịch GV và phản biện khác GVHD"]):::sub
    F4(["F4. Chốt hội đồng"]):::uc
    F4_i1(["Thông báo SV/GV liên quan"]):::sub
    F5(["F5. Xem thông tin và lịch bảo vệ"]):::uc
  end
  GVU --- F1
  GVU --- F2
  GVU --- F3
  F3 -.->|"«include»"| F3_i1
  CNK --- F4
  F4 -.->|"«include»"| F4_i1
  SV --- F5
  GV --- F5
  CNBM --- F5
  CNK --- F5
  GVU --- F5
  classDef actor fill:#FFF3E0,stroke:#EF6C00,color:#000
  classDef ext fill:#ECEFF1,stroke:#546E7A,stroke-dasharray: 4 3,color:#000
  classDef uc fill:#E3F2FD,stroke:#1E88E5,color:#000
  classDef sub fill:#FFFFFF,stroke:#90A4AE,stroke-dasharray: 3 3,color:#000
```

### 2.7 Chấm điểm (US4.3)

```mermaid
flowchart LR
  GVU["👤 Giáo vụ Khoa"]:::actor
  GV["👤 Giảng viên"]:::actor
  CNBM["👤 Chủ nhiệm<br/>bộ môn"]:::actor
  CNK["👤 Chủ nhiệm<br/>khoa"]:::actor
  SV["👤 Sinh viên"]:::actor
  subgraph SYS["Hệ thống quản lý đồ án — Chấm điểm"]
    G1(["G1. Cấu hình barem chấm điểm"]):::uc
    G2(["G2. Chấm điểm và nhận xét theo vai trò"]):::uc
    G2_i1(["Tính điểm theo barem"]):::sub
    G3(["G3. Điều chỉnh điểm bảo vệ"]):::uc
    G4(["G4. Duyệt điểm bảo vệ"]):::uc
    G5(["G5. Xem điểm và điểm tổng kết"]):::uc
    G5_i1(["Tính trung bình cộng ba đầu điểm"]):::sub
  end
  GVU --- G1
  GV --- G2
  G2 -.->|"«include»"| G2_i1
  GVU --- G3
  CNK --- G4
  SV --- G5
  GV --- G5
  GVU --- G5
  CNBM --- G5
  CNK --- G5
  G5 -.->|"«include»"| G5_i1
  classDef actor fill:#FFF3E0,stroke:#EF6C00,color:#000
  classDef ext fill:#ECEFF1,stroke:#546E7A,stroke-dasharray: 4 3,color:#000
  classDef uc fill:#E3F2FD,stroke:#1E88E5,color:#000
  classDef sub fill:#FFFFFF,stroke:#90A4AE,stroke-dasharray: 3 3,color:#000
```

### 2.8 Tổng quan và Thống kê (PB-10)

```mermaid
flowchart LR
  SV["👤 Sinh viên"]:::actor
  GV["👤 Giảng viên"]:::actor
  CNBM["👤 Chủ nhiệm<br/>bộ môn"]:::actor
  GVU["👤 Giáo vụ Khoa"]:::actor
  ADM["👤 System Admin"]:::actor
  subgraph SYS["Hệ thống quản lý đồ án — Tổng quan và Thống kê"]
    H1(["H1. Xem Dashboard tổng quan và KPI theo vai trò"]):::uc
    H2(["H2. Xem thống kê đề tài, đăng ký và phân bố điểm"]):::uc
  end
  SV --- H1
  GV --- H1
  CNBM --- H1
  GVU --- H1
  ADM --- H1
  CNBM --- H2
  GVU --- H2
  classDef actor fill:#FFF3E0,stroke:#EF6C00,color:#000
  classDef uc fill:#E3F2FD,stroke:#1E88E5,color:#000
```

## 3. Bảng truy vết: Use Case ↔ Quyền ↔ Bảng dữ liệu

| ID | Use case | Actor | Quyền (resource: thao tác) | Bảng/cột DB | Ghi chú |
|---|---|---|---|---|---|
| A1 | Đăng nhập | Mọi vai trò | Xác thực tài khoản | `users` (`failed_login_count`, `locked_until`, `must_change_password`, `last_login_at`), `user_roles`, `roles` | Khóa tạm 15 phút sau 3 lần sai, cấp Access JWT |
| A2 | Xem và cập nhật hồ sơ cá nhân | Mọi vai trò | `PROFILE`: R,U (Admin: C,R,U,D) | `users`, `student_profiles`, `lecturer_profiles` |  |
| A3 | Xem danh sách người dùng | GV, Giáo vụ, CNBM, Admin | `USER_LIST`: R | `users`, `user_roles`, hồ sơ SV/GV |  |
| A4 | Quản lý tài khoản (tạo, sửa, khóa, xóa) | Admin | `USER_LIST`: C,R,U,D | `users` (`status`), hồ sơ SV/GV |  |
| A5 | Import SV/GV từ file Excel/CSV | Admin | `USER_LIST`: C | `user_import_batches`, `user_import_errors`, `users`, `user_roles`, hồ sơ SV/GV |  |
| A6 | Gán vai trò và thiết lập quyền | Admin | Quản trị phân quyền (`ADMIN`) | `user_roles`, `role_permissions`, `resources`, `roles` |  |
| A7 | Xem thông báo | Mọi vai trò | Thông báo cá nhân | `notifications` (`is_read`, `ref_type`, `ref_id`) | Mọi use case có thông báo đều ghi vào bảng này |
| B1 | Quản lý học kỳ và đợt đồ án | Giáo vụ | `ACADEMIC_STAFF` | `semesters` (`is_current`), `thesis_periods` |  |
| B2 | Thiết lập mốc thời gian của đợt | Giáo vụ | `ACADEMIC_STAFF` | `period_milestones` |  |
| B3 | Xem học kỳ, mốc thời gian, đề tài/đồ án các học kỳ | SV, GV, CNBM, Giáo vụ, Admin | `TOPIC_CATALOG`: R | `semesters`, `thesis_periods`, `period_milestones`, `topics`, `thesis_projects` |  |
| C1a | Tạo, sửa đề tài (Chờ duyệt / Cần chỉnh sửa) | GV | `TOPIC_CATALOG`: C,R,U | `topics` (`status = PENDING_APPROVAL / REVISION_REQUESTED`) | Đề tài đã `APPROVED` không sửa được |
| C1b | Xóa đề tài chưa duyệt | GV | `TOPIC_CATALOG`: D | `topics`, `topic_reviews` | Chỉ xóa khi ở `PENDING_APPROVAL` / `REVISION_REQUESTED` / `REJECTED` và chưa có SV đăng ký |
| C2 | Duyệt đề tài | CNBM | `TOPIC_CATALOG`: R,A | `topic_reviews` (`decision`, `note`), `topics.status` | CHECK `chk_topic_reviews_note` |
| C3 | Xem danh mục đề tài | SV, GV, Giáo vụ, CNBM, Admin | `TOPIC_CATALOG`: R | `topics`, `v_topic_availability` |  |
| C4 | Đăng ký đề tài theo nguyện vọng 1–3 | SV | `TOPIC_REGISTRATION`: C | `topic_registrations` (`preference_rank` 1–3, `status = PENDING`) | Trigger `trg_topic_reg_bi`, CHECK `chk_reg_rank`, UNIQUE `uq_reg_student_pending_rank`, `uq_reg_student_pending_topic` |
| C5 | Hủy nguyện vọng đăng ký | SV | `TOPIC_REGISTRATION`: U,D | `topic_registrations` (`status = CANCELLED`, `decision_note`) |  |
| C6a | Chấp nhận nguyện vọng của sinh viên | GV | `TOPIC_REGISTRATION`: R,A | `topic_registrations`, `thesis_projects`, `thesis_project_members` | Trigger `trg_topic_reg_bu`; kiểm tra NV trên (trong mốc ĐK), tự hủy NV khác của SV, tự từ chối NV chờ nếu đề tài vừa đủ |
| C6b | Từ chối nguyện vọng của sinh viên | GV | `TOPIC_REGISTRATION`: R,A | `topic_registrations` (`status = REJECTED`, `decision_note`, `decided_by`) | Bắt buộc nhập lý do từ chối |
| C7 | Xem nguyện vọng đăng ký và danh sách chưa có đề tài | Giáo vụ, CNBM | `TOPIC_REGISTRATION`: R | `topic_registrations`, `thesis_project_members` |  |
| C8 | Phân công sinh viên chưa có đề tài (sau mốc ĐK) | CNBM | `TOPIC_REGISTRATION`: A (phân công sau mốc ĐK) | `topic_registrations`, `thesis_projects`, `thesis_project_members`, `notifications` | CNBM xếp SV toàn trường chưa có đề tài vào đề tài còn chỗ của bộ môn mình |
| D1 | Tạo mốc tiến độ theo tuần/tháng | GV | `PROJECT_MILESTONE`: C,U,D | `project_milestones` (`milestone_type`, `due_date`) | Hỗ trợ theo dõi tuần/tháng |
| D2 | Giao và quản lý task | GV | `PROJECT_MILESTONE`: C,U,D | `tasks`, `notifications` |  |
| D3 | Xem mốc tiến độ và task | SV, GV, Giáo vụ, CNBM | `PROJECT_MILESTONE`: R | `project_milestones`, `tasks` |  |
| D4 | Cập nhật trạng thái task | SV | `PROJECT_MILESTONE`: U (đề xuất bổ sung cho SV) | `tasks` (`status`, `completed_at`) |  |
| D5 | Nộp báo cáo tiến độ theo mốc | SV | `PROGRESS_REPORT`: C,R,U | `progress_reports`, `report_attachments` | CHECK `chk_attachment_shape`; đính kèm file và/hoặc link là mở rộng |
| D6 | Xem báo cáo tiến độ | GV, Giáo vụ, CNBM | `PROGRESS_REPORT`: R | `progress_reports`, `report_attachments` |  |
| D7 | Nhận xét, duyệt hoặc yêu cầu sửa báo cáo | GV | `PROGRESS_REPORT`: R (đề xuất bổ sung quyền A/U cho GV) | `progress_reports` (`status`, `feedback`, `reviewed_by`, `reviewed_at`) | CHECK `chk_reports_reviewed` |
| E1 | Tạo slot lịch họp | GV | `MEETING_SLOT`: C (Tạo slot) | `meeting_slots` (`mode`, `meeting_link`, `room_id`), `rooms` |  |
| E2 | Xem lịch họp (Calendar) | SV, GV | `MEETING_SLOT`: R | `meeting_slots` |  |
| E3 | Đăng ký slot họp | SV | `MEETING_SLOT`: C (Đăng ký) | `meeting_slots` (`status = BOOKED`, `project_id`, `booked_by`, `booked_at`), `notifications` |  |
| E4 | Sửa hoặc xóa slot | GV | `MEETING_SLOT`: U,D | `meeting_slots` (`status = CANCELLED`) |  |
| F1 | Chốt danh sách đồ án đủ điều kiện bảo vệ | Giáo vụ | `ACADEMIC_STAFF` | `thesis_projects.status = ELIGIBLE_FOR_DEFENSE` |  |
| F2 | Lập hội đồng, xếp phòng và giờ | Giáo vụ | `DEFENSE_COUNCIL`: C,U,D | `defense_councils` (`status = DRAFT`), `rooms` |  |
| F3 | Phân công Chủ tịch, Thư ký, ủy viên và GV phản biện | Giáo vụ | `DEFENSE_COUNCIL`: C,U,D | `council_members`, `defense_sessions` | Trigger `trg_council_members_bi`, `trg_defense_sessions_bi` |
| F4 | Chốt hội đồng | Chủ nhiệm khoa | `DEFENSE_COUNCIL`: R,A | `defense_councils` (`status = APPROVED`, `approved_by`, `approved_at`), `notifications` |  |
| F5 | Xem thông tin và lịch bảo vệ | SV, GV, CNBM, Chủ nhiệm khoa, Giáo vụ | `DEFENSE_COUNCIL`: R | `defense_sessions`, `defense_councils`, `council_members`, `rooms` | Đếm ngược, sơ đồ phòng (`rooms.layout_image_url`) |
| G1 | Cấu hình barem chấm điểm | Giáo vụ | `ACADEMIC_STAFF` | `grade_rubrics` (`weight`), `rubric_criteria` |  |
| G2 | Chấm điểm và nhận xét theo vai trò | GV | `PROCESS_GRADE`, `DEFENSE_GRADE`: C,R,U | `grades`, `grade_details` | Hướng dẫn / Phản biện / Hội đồng |
| G3 | Điều chỉnh điểm bảo vệ | Giáo vụ | `DEFENSE_GRADE`: R,U | `grades` |  |
| G4 | Duyệt điểm bảo vệ (mở khóa điểm đã chốt) | Chủ nhiệm khoa | `DEFENSE_GRADE`: R,A | `grades` (`status = APPROVED`, `approved_by`) |  |
| G5 | Xem điểm và điểm tổng kết | SV, GV, Giáo vụ, CNBM, Chủ nhiệm khoa | `PROCESS_GRADE`, `DEFENSE_GRADE`: R | `grades`, `defense_sessions`, `council_members` |  |
| H1 | Xem Dashboard tổng quan và KPI theo vai trò | Mọi vai trò | Theo vai trò đăng nhập | `topics`, `topic_registrations`, `thesis_projects`, `period_milestones`, `notifications` |  |
| H2 | Xem thống kê đề tài, đăng ký và phân bố điểm | CNBM, Giáo vụ | `TOPIC_CATALOG`, `DEFENSE_GRADE`: R | `v_topic_availability`, `v_student_final_scores`, `thesis_project_members` |  |

Tổng cộng **43 use case** trong 8 nhóm.
