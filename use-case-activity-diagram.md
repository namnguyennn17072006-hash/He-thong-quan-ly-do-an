Ký hiệu **★** = use case/bước suy ra từ DB hoặc User Flow nhưng **chưa có trong RBAC Matrix** của đặc tả; tổng hợp ở mục 3.

## 1. Use Case Diagram

### 1.1 Tác nhân

| Actor | Vai trò trong DB (`roles.code`) | Làm gì (theo đặc tả và DB) |
|---|---|---|
| Sinh viên | `STUDENT` | Đăng ký đề tài, làm task, nộp báo cáo, đặt lịch họp, xem lịch bảo vệ, xem điểm |
| Giảng viên | `LECTURER` | Ra đề tài, duyệt sinh viên, giao task, duyệt báo cáo, mở slot họp, chấm điểm. Ngữ cảnh: GV hướng dẫn / phản biện / thành viên hội đồng |
| Chủ nhiệm bộ môn | `HEAD_OF_DEPT` | Duyệt đề tài, chốt hội đồng, duyệt điểm bảo vệ |
| Giáo vụ Khoa | `ACADEMIC_STAFF` | Tổ chức hội đồng, xếp phòng, lên lịch bảo vệ, điều chỉnh điểm bảo vệ |
| System Admin | `ADMIN` | Cấp tài khoản, import người dùng, phân quyền |
| Dịch vụ Email, Google Meet/Teams | (hệ thống ngoài) | Gửi mật khẩu mặc định; tạo link họp online |

Một người có thể giữ nhiều vai trò (bảng `user_roles`), ví dụ Trần Văn An vừa là giảng viên vừa là Chủ nhiệm bộ môn; sơ đồ vẽ mỗi vai trò thành một actor riêng.

### 1.2 Sơ đồ theo nhóm chức năng

Nền vàng nhạt = use case ★ (ngoài RBAC Matrix). Các hình nét đứt nhỏ là use case con (`include`/`extend`).

#### 1.2.1 Tài khoản và phân quyền (EP1)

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
  classDef star fill:#FFF9C4,stroke:#F9A825,color:#000
```

#### 1.2.2 Học kỳ và đợt đồ án (Góp ý của cô)

```mermaid
flowchart LR
  GVU["👤 Giáo vụ Khoa"]:::actor
  SV["👤 Sinh viên"]:::actor
  GV["👤 Giảng viên"]:::actor
  subgraph SYS["Hệ thống quản lý đồ án — Học kỳ và đợt đồ án"]
    B1(["B1. Quản lý học kỳ và đợt đồ án"]):::star
    B2(["B2. Thiết lập mốc thời gian của đợt"]):::star
    B3(["B3. Xem học kỳ, mốc thời gian, đề tài/đồ án các học kỳ"]):::uc
  end
  GVU --- B1
  GVU --- B2
  SV --- B3
  GV --- B3
  classDef actor fill:#FFF3E0,stroke:#EF6C00,color:#000
  classDef ext fill:#ECEFF1,stroke:#546E7A,stroke-dasharray: 4 3,color:#000
  classDef uc fill:#E3F2FD,stroke:#1E88E5,color:#000
  classDef sub fill:#FFFFFF,stroke:#90A4AE,stroke-dasharray: 3 3,color:#000
  classDef star fill:#FFF9C4,stroke:#F9A825,color:#000
```

#### 1.2.3 Đề tài và đăng ký (EP2)

```mermaid
flowchart LR
  GV["👤 Giảng viên"]:::actor
  CNBM["👤 Chủ nhiệm<br/>bộ môn"]:::actor
  SV["👤 Sinh viên"]:::actor
  GVU["👤 Giáo vụ Khoa"]:::actor
  ADM["👤 System Admin"]:::actor
  subgraph SYS["Hệ thống quản lý đồ án — Đề tài và đăng ký"]
    C1(["C1. Tạo, sửa, xóa đề tài"]):::uc
    C1_i1(["Gửi bộ môn duyệt (trạng thái Chờ bộ môn duyệt)"]):::sub
    C2(["C2. Duyệt đề tài"]):::uc
    C2_x1(["Từ chối (bắt buộc lý do)"]):::sub
    C2_x2(["Yêu cầu sửa (bắt buộc lý do)"]):::sub
    C3(["C3. Xem danh mục đề tài"]):::uc
    C4(["C4. Đăng ký đề tài"]):::uc
    C4_i1(["Kiểm tra đề tài đã duyệt, còn chỗ, chưa có yêu cầu chờ duyệt khác"]):::sub
    C5(["C5. Hủy yêu cầu đăng ký"]):::uc
    C6(["C6. Duyệt yêu cầu đăng ký của sinh viên"]):::uc
    C6_i1(["Tạo đồ án và thêm SV vào nhóm"]):::sub
    C7(["C7. Xem yêu cầu đăng ký"]):::uc
  end
  GV --- C1
  C1 -.->|"«include»"| C1_i1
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
  GV --- C6
  C6 -.->|"«include»"| C6_i1
  GVU --- C7
  CNBM --- C7
  classDef actor fill:#FFF3E0,stroke:#EF6C00,color:#000
  classDef ext fill:#ECEFF1,stroke:#546E7A,stroke-dasharray: 4 3,color:#000
  classDef uc fill:#E3F2FD,stroke:#1E88E5,color:#000
  classDef sub fill:#FFFFFF,stroke:#90A4AE,stroke-dasharray: 3 3,color:#000
  classDef star fill:#FFF9C4,stroke:#F9A825,color:#000
```

#### 1.2.4 Tiến độ đồ án (EP3)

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
    D4(["D4. Cập nhật trạng thái task"]):::star
    D5(["D5. Nộp báo cáo tiến độ theo mốc"]):::uc
    D5_i1(["Đính kèm file PDF/DOCX tối đa 20MB"]):::sub
    D5_x1(["Đính kèm link GitHub/Figma"]):::sub
    D6(["D6. Xem báo cáo tiến độ"]):::uc
    D7(["D7. Nhận xét, duyệt hoặc yêu cầu sửa báo cáo"]):::star
  end
  GV --- D1
  GV --- D2
  D2 -.->|"«include»"| D2_i1
  SV --- D3
  GVU --- D3
  CNBM --- D3
  SV --- D4
  SV --- D5
  D5 -.->|"«include»"| D5_i1
  D5_x1 -.->|"«extend»"| D5
  GV --- D6
  GVU --- D6
  CNBM --- D6
  GV --- D7
  classDef actor fill:#FFF3E0,stroke:#EF6C00,color:#000
  classDef ext fill:#ECEFF1,stroke:#546E7A,stroke-dasharray: 4 3,color:#000
  classDef uc fill:#E3F2FD,stroke:#1E88E5,color:#000
  classDef sub fill:#FFFFFF,stroke:#90A4AE,stroke-dasharray: 3 3,color:#000
  classDef star fill:#FFF9C4,stroke:#F9A825,color:#000
```

#### 1.2.5 Lịch họp với giảng viên hướng dẫn (US3.3)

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
  classDef star fill:#FFF9C4,stroke:#F9A825,color:#000
```

#### 1.2.6 Hội đồng bảo vệ (EP4)

```mermaid
flowchart LR
  GVU["👤 Giáo vụ Khoa"]:::actor
  CNBM["👤 Chủ nhiệm<br/>bộ môn"]:::actor
  SV["👤 Sinh viên"]:::actor
  GV["👤 Giảng viên"]:::actor
  subgraph SYS["Hệ thống quản lý đồ án — Hội đồng bảo vệ"]
    F1(["F1. Chốt danh sách đồ án đủ điều kiện bảo vệ"]):::star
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
  CNBM --- F4
  F4 -.->|"«include»"| F4_i1
  SV --- F5
  GV --- F5
  CNBM --- F5
  classDef actor fill:#FFF3E0,stroke:#EF6C00,color:#000
  classDef ext fill:#ECEFF1,stroke:#546E7A,stroke-dasharray: 4 3,color:#000
  classDef uc fill:#E3F2FD,stroke:#1E88E5,color:#000
  classDef sub fill:#FFFFFF,stroke:#90A4AE,stroke-dasharray: 3 3,color:#000
  classDef star fill:#FFF9C4,stroke:#F9A825,color:#000
```

#### 1.2.7 Chấm điểm (US4.3)

```mermaid
flowchart LR
  GVU["👤 Giáo vụ Khoa"]:::actor
  GV["👤 Giảng viên"]:::actor
  CNBM["👤 Chủ nhiệm<br/>bộ môn"]:::actor
  SV["👤 Sinh viên"]:::actor
  subgraph SYS["Hệ thống quản lý đồ án — Chấm điểm"]
    G1(["G1. Cấu hình barem chấm điểm"]):::star
    G2(["G2. Chấm điểm và nhận xét theo vai trò"]):::uc
    G2_i1(["Tính điểm theo barem"]):::sub
    G3(["G3. Điều chỉnh điểm bảo vệ"]):::uc
    G4(["G4. Duyệt điểm bảo vệ"]):::uc
    G5(["G5. Xem điểm và điểm tổng kết"]):::uc
    G5_i1(["Tính điểm trung bình môn theo trọng số"]):::sub
  end
  GVU --- G1
  GV --- G2
  G2 -.->|"«include»"| G2_i1
  GVU --- G3
  CNBM --- G4
  SV --- G5
  GV --- G5
  GVU --- G5
  CNBM --- G5
  G5 -.->|"«include»"| G5_i1
  classDef actor fill:#FFF3E0,stroke:#EF6C00,color:#000
  classDef ext fill:#ECEFF1,stroke:#546E7A,stroke-dasharray: 4 3,color:#000
  classDef uc fill:#E3F2FD,stroke:#1E88E5,color:#000
  classDef sub fill:#FFFFFF,stroke:#90A4AE,stroke-dasharray: 3 3,color:#000
  classDef star fill:#FFF9C4,stroke:#F9A825,color:#000
```

### 1.3 Bảng truy vết: use case ↔ quyền ↔ bảng dữ liệu

| ID | Use case | Actor | Quyền (resource: thao tác) | Bảng/cột DB | Ghi chú |
|---|---|---|---|---|---|
| A1 | Đăng nhập | Mọi vai trò | US1.1 | `users` (failed_login_count, locked_until, must_change_password, last_login_at), `user_roles`, `roles` |  |
| A2 | Xem và cập nhật hồ sơ cá nhân | Mọi vai trò | PROFILE: R,U (Admin: C,R,U,D) | `users`, `student_profiles`, `lecturer_profiles` |  |
| A3 | Xem danh sách người dùng | GV, Giáo vụ, CNBM, Admin | USER_LIST: R | `users`, `user_roles`, hồ sơ SV/GV |  |
| A4 | Quản lý tài khoản (tạo, sửa, khóa, xóa) | Admin | USER_LIST: C,R,U,D | `users` (status), hồ sơ SV/GV |  |
| A5 | Import SV/GV từ file Excel/CSV | Admin | USER_LIST: C | `user_import_batches`, `user_import_errors`, `users`, `user_roles`, hồ sơ SV/GV |  |
| A6 | Gán vai trò và thiết lập quyền | Admin | Mô tả tác nhân (Admin "phân quyền") | `user_roles`, `role_permissions`, `resources`, `roles` | Không có hàng riêng trong RBAC Matrix |
| A7 | Xem thông báo | Mọi vai trò | — | `notifications` (is_read, ref_type, ref_id) | Mọi use case có "thông báo" đều ghi vào bảng này |
| B1 | Quản lý học kỳ và đợt đồ án | Giáo vụ | ★ ngoài RBAC (đề xuất Giáo vụ) | `semesters` (is_current), `thesis_periods` | ★ |
| B2 | Thiết lập mốc thời gian của đợt | Giáo vụ | ★ ngoài RBAC (đề xuất Giáo vụ) | `period_milestones` | ★ |
| B3 | Xem học kỳ, mốc thời gian, đề tài/đồ án các học kỳ | SV, GV | TOPIC_CATALOG: R | `semesters`, `thesis_periods`, `period_milestones`, `topics`, `thesis_projects` | Theo góp ý: SV chọn học kỳ, xem đề tài cũ |
| C1 | Tạo, sửa, xóa đề tài | GV | TOPIC_CATALOG: C,R,U,D | `topics` (status = PENDING_APPROVAL) |  |
| C2 | Duyệt đề tài | CNBM | TOPIC_CATALOG: R,A | `topic_reviews` (decision, note), `topics.status` | CHECK chk_topic_reviews_note |
| C3 | Xem danh mục đề tài | SV, GV, Giáo vụ, CNBM, Admin | TOPIC_CATALOG: R | `topics`, `v_topic_availability` |  |
| C4 | Đăng ký đề tài | SV | TOPIC_REGISTRATION: C | `topic_registrations` (status = PENDING) | Trigger trg_topic_reg_bi, UNIQUE uq_reg_one_pending_per_student |
| C5 | Hủy yêu cầu đăng ký | SV | TOPIC_REGISTRATION: U,D | `topic_registrations` (status = CANCELLED) |  |
| C6 | Duyệt yêu cầu đăng ký của sinh viên | GV | TOPIC_REGISTRATION: R,A | `topic_registrations`, `thesis_projects`, `thesis_project_members` | Trigger trg_topic_reg_bu |
| C7 | Xem yêu cầu đăng ký | Giáo vụ, CNBM | TOPIC_REGISTRATION: R | `topic_registrations` |  |
| D1 | Tạo mốc tiến độ theo tuần/tháng | GV | PROJECT_MILESTONE: C,U,D | `project_milestones` (milestone_type, due_date) | Hỗ trợ theo dõi tuần/tháng |
| D2 | Giao và quản lý task | GV | PROJECT_MILESTONE: C,U,D | `tasks`, `notifications` |  |
| D3 | Xem mốc tiến độ và task | SV, Giáo vụ, CNBM | PROJECT_MILESTONE: R | `project_milestones`, `tasks` |  |
| D4 | Cập nhật trạng thái task | SV | ★ ngoài RBAC (SV chỉ có R) | `tasks` (status, completed_at) | ★ Cần quyết định |
| D5 | Nộp báo cáo tiến độ theo mốc | SV | PROGRESS_REPORT: C,R,U | `progress_reports`, `report_attachments` | CHECK chk_attachment_shape |
| D6 | Xem báo cáo tiến độ | GV, Giáo vụ, CNBM | PROGRESS_REPORT: R | `progress_reports`, `report_attachments` |  |
| D7 | Nhận xét, duyệt hoặc yêu cầu sửa báo cáo | GV | ★ ngoài RBAC (GV chỉ có R) | `progress_reports` (status, feedback, reviewed_by, reviewed_at) | ★ Cần quyết định |
| E1 | Tạo slot lịch họp | GV | MEETING_SLOT: C (Tạo slot) | `meeting_slots` (mode, meeting_link, room_id), `rooms` |  |
| E2 | Xem lịch họp (Calendar) | SV, GV | MEETING_SLOT: R | `meeting_slots` |  |
| E3 | Đăng ký slot họp | SV | MEETING_SLOT: C (Đăng ký) | `meeting_slots` (status = BOOKED, project_id, booked_by, booked_at), `notifications` |  |
| E4 | Sửa hoặc xóa slot | GV | MEETING_SLOT: U,D | `meeting_slots` (status = CANCELLED) |  |
| F1 | Chốt danh sách đồ án đủ điều kiện bảo vệ | Giáo vụ | ★ ngoài RBAC (suy ra từ User Flow 2) | `thesis_projects.status` = ELIGIBLE_FOR_DEFENSE | ★ Chưa có tiêu chí "đủ điều kiện" |
| F2 | Lập hội đồng, xếp phòng và giờ | Giáo vụ | DEFENSE_COUNCIL: C,U,D | `defense_councils` (status = DRAFT), `rooms` |  |
| F3 | Phân công Chủ tịch, Thư ký, ủy viên và GV phản biện | Giáo vụ | DEFENSE_COUNCIL: C,U,D | `council_members`, `defense_sessions` | Trigger trg_council_members_bi, trg_defense_sessions_bi |
| F4 | Chốt hội đồng | CNBM | DEFENSE_COUNCIL: R,A | `defense_councils` (status = APPROVED, approved_by, approved_at), `notifications` |  |
| F5 | Xem thông tin và lịch bảo vệ | SV, GV, CNBM | DEFENSE_COUNCIL: R | `defense_sessions`, `defense_councils`, `council_members`, `rooms` | Đếm ngược, sơ đồ phòng (rooms.layout_image_url) |
| G1 | Cấu hình barem chấm điểm | Giáo vụ | ★ ngoài RBAC (đề xuất Giáo vụ) | `grade_rubrics` (weight), `rubric_criteria` | ★ |
| G2 | Chấm điểm và nhận xét theo vai trò | GV | PROCESS_GRADE, DEFENSE_GRADE: C,R,U | `grades`, `grade_details` | Hướng dẫn / Phản biện / Hội đồng |
| G3 | Điều chỉnh điểm bảo vệ | Giáo vụ | DEFENSE_GRADE: R,U | `grades` |  |
| G4 | Duyệt điểm bảo vệ | CNBM | DEFENSE_GRADE: R,A | `grades` (status = APPROVED, approved_by) |  |
| G5 | Xem điểm và điểm tổng kết | SV, GV, Giáo vụ, CNBM | PROCESS_GRADE, DEFENSE_GRADE: R | `grades`, `v_student_final_scores` |  |

Tổng cộng **38 use case** trong 7 nhóm.

## 2. Activity Diagram

Mỗi sơ đồ có điểm bắt đầu/kết thúc, hình thoi là điều kiện, và ghi rõ bảng/cột được ghi ở từng bước. Hình thoi nào do DB tự chặn thì được giải thích ở phần "Dấu vết trong DB" bên dưới sơ đồ.

Chú giải màu: 🟦 Sinh viên · 🟩 Giảng viên · 🟧 Giáo vụ · 🟪 Chủ nhiệm bộ môn · ⬜ Admin · ⚪ Hệ thống (viền xám) · ◇ Điều kiện rẽ nhánh · nét đứt = hệ thống bên ngoài.

### AD1. Đăng nhập (use case A1)

Luồng đăng nhập với khóa tạm thời sau 3 lần sai (US1.1).

```mermaid
flowchart TD
  S(["Bắt đầu"]):::term --> A["Nhập email .edu và mật khẩu"]:::usr
  A --> B{"Email tồn tại<br/>và status = ACTIVE?"}:::dec
  B -->|"Không"| X1["Báo sai thông tin đăng nhập"]:::sys
  B -->|"Có"| C{"locked_until<br/>còn hiệu lực?"}:::dec
  C -->|"Có"| X2["Báo tài khoản đang bị khóa"]:::sys
  C -->|"Không"| D{"Mật khẩu đúng?"}:::dec
  D -->|"Không"| F["failed_login_count + 1"]:::sys
  F --> G{"failed_login_count ≥ 3?"}:::dec
  G -->|"Có"| H["Đặt locked_until = NOW + 15 phút"]:::sys
  H --> X3["Báo bị khóa 15 phút"]:::sys
  G -->|"Không"| X4["Báo sai mật khẩu"]:::sys
  D -->|"Có"| I["Reset failed_login_count = 0<br/>ghi last_login_at"]:::sys
  I --> J{"must_change_password = 1?"}:::dec
  J -->|"Có"| K["Bắt buộc đổi mật khẩu"]:::usr
  K --> L["Cấp JWT theo user_roles"]:::sys
  J -->|"Không"| L
  L --> E(["Kết thúc"]):::term
  X1 --> E
  X2 --> E
  X3 --> E
  X4 --> E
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
- `user_roles` + `roles`: lấy danh sách vai trò đưa vào JWT; `role_permissions` + `resources`: quyền chi tiết.
- Ghi chú khi viết SQL: MySQL tính phép gán từ trái sang phải, nên khi cập nhật `locked_until` phải so `failed_login_count >= 3` (giá trị đã được cộng 1).

### AD2. Import người dùng từ Excel/CSV (use case A5)

Admin tạo tài khoản hàng loạt, dòng lỗi được ghi lại thay vì dừng cả file (US1.2).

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

- `user_import_batches`: 1 dòng mỗi lần import (`total_rows`, `success_rows`, `error_rows`, `status`).
- `user_import_errors`: `error_code` ∈ DUPLICATE_EMAIL, DUPLICATE_CODE, INVALID_FORMAT, OTHER; `raw_data` (JSON) giữ nguyên dòng lỗi.
- `users.email`, `student_profiles.student_code`, `lecturer_profiles.lecturer_code` đều UNIQUE: đây là điều kiện rẽ nhánh "đã tồn tại".

### AD3. Tạo đề tài, gửi duyệt và công khai (use case C1, C2)

Giảng viên tạo đề tài → gửi duyệt → Chủ nhiệm bộ môn duyệt hoặc từ chối → đề tài được công khai (US2.1, US2.2).

```mermaid
flowchart TD
  S(["Bắt đầu"]):::term --> A["GV nhập form: tên, mô tả,<br/>kỹ năng, số SV tối đa"]:::gv
  A --> B{"Dữ liệu hợp lệ?<br/>max_students ≥ 1"}:::dec
  B -->|"Không"| A
  B -->|"Có"| C["Lưu topics<br/>status = PENDING_APPROVAL"]:::sys
  C --> D["Thông báo CNBM có đề tài chờ duyệt"]:::sys
  D --> E["CNBM xem xét đề tài"]:::cnbm
  E --> F{"Quyết định"}:::dec
  F -->|"Chấp nhận"| G["Ghi topic_reviews = APPROVED<br/>topics.status = APPROVED"]:::sys
  G --> H["Đề tài hiển thị công khai cho SV<br/>v_topic_availability"]:::sys
  H --> Z(["Kết thúc"]):::term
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
  N --> N2["GV sửa đề tài và gửi lại"]:::gv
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

- `topics`: `status` đi qua PENDING_APPROVAL → APPROVED / REJECTED / REVISION_REQUESTED; sau khi GV sửa thì quay về PENDING_APPROVAL.
- `topic_reviews`: thêm mới một dòng cho mỗi quyết định; CHECK `chk_topic_reviews_note` chặn từ chối/yêu cầu sửa mà không có lý do (đây chính là nhánh "Không" ở hai hình thoi).
- `v_topic_availability` chỉ để đọc; SV chỉ nên thấy đề tài `APPROVED`.
- Cột `department_id` của `topics` cho biết CNBM nào có quyền duyệt (backend kiểm tra).

### AD4. Đăng ký đề tài và duyệt đăng ký (use case C4, C5, C6)

Luồng kiểm tra 3 điều kiện trước khi nhận yêu cầu, rồi tạo đồ án khi giảng viên duyệt (US2.3).

```mermaid
flowchart TD
  S(["Bắt đầu"]):::term --> A["SV chọn đề tài đã duyệt và gửi yêu cầu<br/>(kèm lời nhắn)"]:::sv
  A --> B{"Đề tài status = APPROVED?"}:::dec
  B -->|"Không"| X1["Báo: đề tài chưa duyệt hoặc đã đóng"]:::sys
  B -->|"Có"| C{"SV đang có yêu cầu PENDING khác?"}:::dec
  C -->|"Có"| X2["Báo: chỉ được 1 yêu cầu chờ duyệt"]:::sys
  C -->|"Không"| D{"Số SV đã duyệt < max_students?"}:::dec
  D -->|"Không"| X3["Báo: đề tài đã đủ số lượng"]:::sys
  D -->|"Có"| E["Lưu topic_registrations = PENDING"]:::sys
  E --> F["Thông báo GV có yêu cầu mới"]:::sys
  F --> G["GV xem yêu cầu"]:::gv
  G --> H{"Quyết định"}:::dec
  H -->|"Từ chối"| I["registrations = REJECTED<br/>decided_by, decision_note"]:::sys
  I --> K["Thông báo SV"]:::sys
  H -->|"Duyệt"| J{"Đề tài còn chỗ?"}:::dec
  J -->|"Không"| X4["Báo lỗi: đã đủ SV được duyệt"]:::sys
  J -->|"Có"| L["registrations = APPROVED<br/>decided_by, decided_at"]:::sys
  L --> M{"Đồ án của đề tài đã tồn tại?"}:::dec
  M -->|"Chưa"| N["Tạo thesis_projects<br/>advisor_id = GV của đề tài"]:::sys
  N --> O["Thêm SV vào thesis_project_members<br/>mỗi SV 1 đồ án / đợt"]:::sys
  M -->|"Rồi"| O
  O --> K
  K --> Z(["Kết thúc"]):::term
  E -.->|"SV hủy khi còn PENDING"| Q["registrations = CANCELLED"]:::sv
  Q --> Z
  X1 --> Z
  X2 --> Z
  X3 --> Z
  X4 --> Z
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

- Ba hình thoi đầu do DB chặn: trigger `trg_topic_reg_bi` (đề tài `APPROVED`, còn chỗ) và UNIQUE `uq_reg_one_pending_per_student` (1 yêu cầu `PENDING`/SV).
- Hình thoi "còn chỗ" khi duyệt do trigger `trg_topic_reg_bu` chặn.
- `thesis_projects.topic_id` UNIQUE → mỗi đề tài đúng một đồ án; `thesis_project_members` UNIQUE `(student_id, period_id)` → mỗi SV một đồ án trong một đợt.
- Nếu nhóm chuyển sang nguyện vọng 1-2-3, bỏ hình thoi thứ hai (xem mục 3, phát hiện số 4).

### AD5. Giao task và theo dõi tiến độ (use case D1, D2, D3, D4)

Giảng viên tạo mốc theo tuần/tháng, giao task; sinh viên cập nhật; hệ thống tự suy ra "quá hạn" (US3.1).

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
  F --> G["SV làm việc, cập nhật status<br/>IN_PROGRESS → DONE, completed_at ★"]:::sv
  G --> H{"deadline < NOW<br/>và status ≠ DONE?"}:::dec
  H -->|"Có"| I["Hiển thị Quá hạn"]:::sys
  H -->|"Không"| J["Hiển thị tiến độ bình thường"]:::sys
  I --> Z(["Kết thúc"]):::term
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

- `project_milestones.milestone_type` ∈ WEEKLY, MONTHLY, CUSTOM: GV tạo mỗi tuần/tháng một mốc để theo dõi định kỳ.
- `tasks`: khóa ngoại ghép `(milestone_id, project_id)` và `(project_id, assignee_id)` tạo ra nhánh "DB từ chối".
- "Quá hạn" không phải trạng thái lưu trong DB; luôn tính bằng `status <> DONE AND deadline < NOW()`.
- ★ Bước SV cập nhật task chưa được RBAC Matrix cho phép (SV chỉ `R` trên mốc/task) — xem mục 3, phát hiện số 3.

### AD6. Nộp và duyệt báo cáo tiến độ (use case D5, D6, D7)

SV nộp báo cáo kèm file/link theo mốc; GV duyệt hoặc yêu cầu sửa; nộp lại tạo phiên bản mới (US3.2).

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
  J --> K{"Quyết định ★"}:::dec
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

- `report_attachments`: CHECK `chk_attachment_shape` là nguồn của hai hình thoi kiểm tra tệp (PDF/DOCX, ≤ 20 971 520 byte, link `http(s)://`).
- `progress_reports`: UNIQUE `(project_id, report_type, milestone_key, version_no)`; nộp lại = thêm dòng mới, không sửa dòng cũ.
- CHECK `chk_reports_reviewed`: đã duyệt/yêu cầu sửa thì bắt buộc có `reviewed_by`.
- ★ Bước GV quyết định cần quyền `U`/`A` trên `PROGRESS_REPORT`, hiện RBAC Matrix chỉ cho GV `R` — xem mục 3, phát hiện số 2.
- Báo cáo cuối kỳ dùng chung luồng này với `report_type = FINAL` và không có mốc.

### AD7. Tạo slot và đặt lịch họp (use case E1, E2, E3)

User Flow 1 trong đặc tả: GV mở khung giờ rảnh, SV đặt; chỉ một người đặt được một slot (US3.3).

```mermaid
flowchart TD
  S(["Bắt đầu"]):::term --> A["GV chọn khung giờ rảnh<br/>vd chiều thứ 6, 14:00–16:00"]:::gv
  A --> B{"Họp online hay trực tiếp?"}:::dec
  B -->|"Online"| C["Tạo link họp tự động<br/>hoặc nhập tay (meeting_link)"]:::ext
  B -->|"Trực tiếp"| D["Chọn phòng họp<br/>room_id bắt buộc"]:::gv
  C --> E{"GV đã có slot bắt đầu cùng giờ?"}:::dec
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

- `meeting_slots`: UNIQUE `(lecturer_id, start_at)` (nhánh "slot trùng"), CHECK `chk_slots_room` (OFFLINE phải có phòng), CHECK `chk_slots_booked` (BOOKED phải có nhóm + người đặt).
- Khóa ngoại ghép `(project_id, lecturer_id)` → chỉ nhóm do chính GV này hướng dẫn mới đặt được; `(project_id, booked_by)` → người đặt phải thuộc nhóm.
- Chống hai SV đặt cùng lúc: dùng một câu `UPDATE ... WHERE id = ? AND status = 'AVAILABLE'` và kiểm tra số dòng ảnh hưởng.
- Link Google Meet/Teams do dịch vụ ngoài tạo; DB chỉ lưu kết quả ở `meeting_link`.

### AD8. Tổ chức hội đồng và xem lịch bảo vệ (use case F1, F2, F3, F4, F5)

User Flow 2 trong đặc tả: Giáo vụ lập hội đồng, hệ thống kiểm tra xung đột, Chủ nhiệm bộ môn chốt, sinh viên xem (US4.1, US4.2).

```mermaid
flowchart TD
  S(["Bắt đầu"]):::term --> A["Giáo vụ chốt danh sách đồ án đủ điều kiện<br/>thesis_projects = ELIGIBLE_FOR_DEFENSE ★"]:::gvu
  A --> B["Giáo vụ tạo hội đồng: mã, phòng, ngày giờ<br/>defense_councils = DRAFT"]:::gvu
  B --> C["Thêm thành viên: Chủ tịch, Thư ký, Ủy viên<br/>council_members"]:::gvu
  C --> D{"GV trùng giờ hội đồng khác<br/>hoặc đã có Chủ tịch/Thư ký?"}:::dec
  D -->|"Có"| X1["Báo lỗi, chọn GV khác"]:::sys
  X1 --> C
  D -->|"Không"| E["Xếp lượt bảo vệ từng đồ án:<br/>thứ tự, giờ, GV phản biện<br/>defense_sessions"]:::gvu
  E --> F{"Phản biện trùng GVHD, trùng giờ<br/>hoặc ở hội đồng khác cùng giờ?"}:::dec
  F -->|"Có"| X2["Báo lỗi, chọn phản biện khác"]:::sys
  X2 --> E
  F -->|"Không"| G["Gửi CNBM xem xét"]:::gvu
  G --> H{"CNBM chốt hội đồng?"}:::dec
  H -->|"Không"| I["Trả Giáo vụ chỉnh sửa<br/>hội đồng vẫn DRAFT"]:::cnbm
  I --> C
  H -->|"Có"| J["status = APPROVED<br/>approved_by, approved_at"]:::sys
  J --> K["Thông báo SV và GV liên quan"]:::sys
  K --> L["SV xem Thông tin bảo vệ: GV + vai trò,<br/>giờ, phòng, đếm ngược, sơ đồ phòng"]:::sv
  L --> Z(["Kết thúc"]):::term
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

- `council_members`: UNIQUE `uq_council_one_chair_one_secretary` và trigger `trg_council_members_bi` tạo nên nhánh lỗi ở hình thoi thứ nhất.
- `defense_sessions`: trigger `trg_defense_sessions_bi` chặn phản biện trùng GVHD / trùng giờ / ở hội đồng khác cùng giờ (hình thoi thứ hai); UNIQUE `project_id` → mỗi đồ án một lượt.
- CHECK `chk_councils_approved`: `APPROVED` bắt buộc có `approved_by` và `approved_at`.
- DB **không** kiểm tra hai hội đồng dùng chung phòng chồng giờ, cũng không kiểm tra giờ của lượt nằm trong khung giờ hội đồng — backend phải làm.
- Chưa có trạng thái "chờ CNBM xem xét" riêng: bước "Gửi CNBM" hiện chỉ là thông báo khi hội đồng còn `DRAFT`.

### AD9. Chấm điểm và tổng kết (use case G2, G3, G4, G5)

Mỗi người chấm nhập phiếu theo barem của vai trò; điểm tổng kết gộp từ ba vai trò (US4.3).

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
  H --> I["CNBM duyệt điểm<br/>status = APPROVED"]:::cnbm
  I --> J
  G -->|"Không"| J["Gộp điểm: trung bình mỗi vai trò,<br/>nhân trọng số<br/>v_student_final_scores"]:::sys
  J --> K{"roles_graded = 3?"}:::dec
  K -->|"Chưa đủ"| L["Hiển thị điểm tạm"]:::sys
  K -->|"Đủ"| M["Hiển thị điểm tổng kết"]:::sys
  L --> N["SV xem điểm"]:::sv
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

- `grades`: mỗi phiếu = 1 người chấm × 1 SV × 1 vai trò (UNIQUE `uq_grades_once`); khóa ngoại ghép `(rubric_id, grader_role)` đảm bảo dùng đúng barem của vai trò.
- DB chỉ chặn điểm ngoài khoảng 0–10 (`chk_grades_score`) và điểm tiêu chí âm; việc điểm tiêu chí ≤ `max_score` và tổng bằng `total_score` do backend kiểm tra (hình thoi đầu tiên).
- `v_student_final_scores` lấy phiếu `SUBMITTED`/`APPROVED`; `roles_graded < 3` nghĩa là điểm tạm.
- Hiện chưa có cách phân biệt "điểm bảo vệ đã duyệt" và "chưa duyệt" trong view: view tính cả phiếu `SUBMITTED` và `APPROVED`.

## 3. Khoảng trống và mâu thuẫn phát hiện được khi suy ngược

Đối chiếu DB với đặc tả cho thấy một số chỗ cần nhóm quyết định trước khi chuyển sang Class Diagram/Implementation. Các chỗ này cũng là lý do một số use case được đánh dấu ★.

| # | Phát hiện | Bằng chứng | Đề xuất |
|---|---|---|---|
| 1 | RBAC Matrix không có hàng cho **học kỳ/đợt đồ án/mốc thời gian**, **phòng**, **barem chấm điểm** | Bảng `semesters`, `thesis_periods`, `period_milestones`, `rooms`, `grade_rubrics`, `rubric_criteria` có trong DB (B1, B2, G1 là use case ★) nhưng không resource nào trong `resources` ứng với chúng | Thêm 3 resource: `SEMESTER_PERIOD`, `ROOM`, `GRADE_RUBRIC`. Đề xuất: Giáo vụ C,R,U,D; CNBM R (riêng barem: CNBM R,A); các vai trò khác R nếu cần xem |
| 2 | Giảng viên chỉ có `R` trên **Báo cáo tiến độ** nhưng DB có luồng duyệt báo cáo | `progress_reports.status`, `feedback`, `reviewed_by`, `reviewed_at` (D7); góp ý của cô: "giảng viên xét duyệt báo cáo" | Cho GV quyền `U` hoặc `A` trên `PROGRESS_REPORT` |
| 3 | Sinh viên chỉ có `R` trên **Mốc/Task** và `C` ở Lịch họp, nhưng DB cho phép SV cập nhật task và hủy lịch họp | `tasks.status`/`completed_at` (D4); `meeting_slots` chuyển BOOKED → AVAILABLE khi hủy đặt | Quyết định: SV được `U` task của mình? SV được hủy lịch họp đã đặt (trước hạn)? Nếu không, bỏ D4 khỏi diagram và luồng AD5 |
| 4 | Đăng ký đề tài: **một yêu cầu chờ duyệt** (US2.3) hay **nguyện vọng 1-2-3** (góp ý của cô) | UNIQUE `uq_reg_one_pending_per_student` và cột `preference_rank` đang cùng tồn tại | Chốt một phương án; nếu chọn 1-2-3 thì bỏ UNIQUE đó và sửa hình thoi "yêu cầu PENDING khác" trong AD4 thành "đã đăng ký đủ 3 nguyện vọng?" |
| 5 | "Đồ án **đủ điều kiện bảo vệ**" xuất hiện ở User Flow 2 nhưng không có user story, quyền hay tiêu chí | `thesis_projects.status = ELIGIBLE_FOR_DEFENSE` (F1); không có bảng/cột lưu tiêu chí | Định nghĩa tiêu chí (vd báo cáo cuối kỳ `APPROVED`, đủ số báo cáo tiến độ được duyệt) và người chuyển trạng thái (đề xuất Giáo vụ) |
| 6 | Ai **phân công phản biện**: Chủ nhiệm bộ môn (mô tả tác nhân) hay Giáo vụ (US4.1)? | `defense_sessions.reviewer_id` chỉ có một chỗ điền; RBAC: Giáo vụ C,R,U,D hội đồng, CNBM R,A | AD8 đang theo hướng Giáo vụ chọn, CNBM xem xét và chốt. Nếu CNBM tự chọn phản biện thì cho CNBM `U` trên `DEFENSE_COUNCIL` |
| 7 | **Thống kê** của Chủ nhiệm bộ môn (mô tả tác nhân) chưa có use case/quyền/bảng | Chỉ có 2 view (`v_topic_availability`, `v_student_final_scores`) | Nếu cần thì thêm use case "Xem thống kê" và các view tổng hợp (số đề tài, tỷ lệ đăng ký, phân bố điểm) |
| 8 | View điểm tổng kết **không phân biệt điểm đã duyệt** hay chưa | `v_student_final_scores` lọc `status IN (SUBMITTED, APPROVED)` (AD9) | Nếu chỉ công bố điểm đã duyệt cho SV thì tạo view riêng chỉ lấy `APPROVED`, hoặc để backend lọc |
| 9 | Một người có **hai vai trò** (vd Trần Văn An vừa GV vừa CNBM) nhưng use case diagram vẽ hai actor riêng | `user_roles` cho phép nhiều vai trò; khi cài đặt, quyền được hợp nhất bằng cách lấy `MAX` từng cờ C/R/U/D/A qua các vai trò của người đó | Giữ hai actor riêng cho gọn trong sơ đồ |

## 4. Bước tiếp theo

- **Class Diagram (bước 3):** đã có dưới dạng ERD; nếu thầy/cô yêu cầu đúng ký hiệu UML (class, thuộc tính, cardinality) thì có thể chuyển ERD sang `classDiagram` Mermaid.
- **Implementation (bước 4):** nên chia theo đúng 7 nhóm use case (A đến G): mỗi nhóm một Router + Service + Pydantic Schema, mỗi activity diagram tương ứng một hàm Service; các hình thoi do DB chặn nên được dịch thành xử lý lỗi (vd bắt `SQLSTATE 45000` trả mã 409/422).
- Quyết định 9 điểm ở mục 3 trước, vì điểm 2, 3, 4 làm thay đổi use case và quyền cần cài đặt.
