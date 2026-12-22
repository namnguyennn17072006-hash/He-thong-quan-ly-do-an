-- =====================================================================
--  HỆ THỐNG QUẢN LÝ ĐỒ ÁN TỐT NGHIỆP  -  MySQL 8.x schema
--  Quy ước
--   * Bảng/cột: snake_case, số nhiều cho bảng (users, topics...).
--   * Khóa chính: id BIGINT UNSIGNED AUTO_INCREMENT (trừ bảng liên kết dùng PK ghép).
--   * Thời gian: DATETIME theo giờ máy chủ (container chạy +07:00).
--   * Trạng thái: ENUM, giá trị IN HOA tiếng Anh; nhãn tiếng Việt xử lý ở UI.
--   * FK ghép (vd: (project_id, period_id)) dùng để DB tự chặn dữ liệu lệch nhau.
--   * Mật khẩu: chỉ lưu hash (bcrypt/argon2), KHÔNG lưu mật khẩu thô.
-- =====================================================================

SET NAMES utf8mb4;

-- ---------------------------------------------------------------------
-- 1. PHÂN QUYỀN (RBAC)  -- sheet "RBAC Matrix"
-- ---------------------------------------------------------------------
CREATE TABLE roles (
  id          SMALLINT UNSIGNED NOT NULL AUTO_INCREMENT,
  code        VARCHAR(30)  NOT NULL COMMENT 'STUDENT, LECTURER, HEAD_OF_DEPT, ACADEMIC_STAFF, ADMIN, HEAD_OF_FACULTY',
  name        VARCHAR(100) NOT NULL,
  description VARCHAR(500) NULL,
  PRIMARY KEY (id),
  UNIQUE KEY uq_roles_code (code)
) ENGINE=InnoDB COMMENT='Vai trò (tác nhân) của hệ thống';

CREATE TABLE resources (
  id         SMALLINT UNSIGNED NOT NULL AUTO_INCREMENT,
  code       VARCHAR(40)  NOT NULL COMMENT 'Mã dữ liệu/nghiệp vụ, vd: TOPIC_CATALOG',
  group_name VARCHAR(100) NOT NULL COMMENT 'Nhóm chức năng trong RBAC Matrix',
  name       VARCHAR(150) NOT NULL,
  PRIMARY KEY (id),
  UNIQUE KEY uq_resources_code (code)
) ENGINE=InnoDB COMMENT='Dữ liệu/nghiệp vụ được phân quyền (hàng của RBAC Matrix)';

CREATE TABLE role_permissions (
  role_id      SMALLINT UNSIGNED NOT NULL,
  resource_id  SMALLINT UNSIGNED NOT NULL,
  can_create   TINYINT(1) NOT NULL DEFAULT 0 COMMENT 'C',
  can_read     TINYINT(1) NOT NULL DEFAULT 0 COMMENT 'R',
  can_update   TINYINT(1) NOT NULL DEFAULT 0 COMMENT 'U',
  can_delete   TINYINT(1) NOT NULL DEFAULT 0 COMMENT 'D',
  can_approve  TINYINT(1) NOT NULL DEFAULT 0 COMMENT 'A',
  note         VARCHAR(255) NULL COMMENT 'Ghi chú phạm vi quyền, vd: C = Đăng ký (SV)',
  PRIMARY KEY (role_id, resource_id),
  CONSTRAINT fk_rp_role     FOREIGN KEY (role_id)     REFERENCES roles (id)     ON DELETE CASCADE,
  CONSTRAINT fk_rp_resource FOREIGN KEY (resource_id) REFERENCES resources (id) ON DELETE CASCADE
) ENGINE=InnoDB COMMENT='Ma trận quyền C/R/U/D/A theo vai trò';

-- ---------------------------------------------------------------------
-- 2. TÀI KHOẢN & NGƯỜI DÙNG  -- EP1 (US1.1, US1.2)
-- ---------------------------------------------------------------------
CREATE TABLE departments (
  id         BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  code       VARCHAR(20)  NOT NULL,
  name       VARCHAR(150) NOT NULL,
  PRIMARY KEY (id),
  UNIQUE KEY uq_departments_code (code)
) ENGINE=InnoDB COMMENT='Khoa / Bộ môn';

CREATE TABLE users (
  id                   BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  email                VARCHAR(255) NOT NULL COMMENT 'Email đuôi .edu do trường cấp (kiểm tra định dạng ở backend)',
  staff_code           VARCHAR(20) NULL UNIQUE,
  password_hash        VARCHAR(255) NOT NULL,
  full_name            VARCHAR(150) NOT NULL,
  phone                VARCHAR(20)  NULL,
  status               ENUM('ACTIVE','DISABLED') NOT NULL DEFAULT 'ACTIVE',
  failed_login_count   TINYINT UNSIGNED NOT NULL DEFAULT 0 COMMENT 'Sai mật khẩu liên tiếp; backend khóa khi >= 3',
  locked_until         DATETIME NULL COMMENT 'Khóa tạm thời 15 phút sau 3 lần sai (US1.1)',
  must_change_password TINYINT(1) NOT NULL DEFAULT 1 COMMENT '1 = đang dùng mật khẩu mặc định (US1.2)',
  last_login_at        DATETIME NULL,
  created_at           DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at           DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_users_email (email)
) ENGINE=InnoDB COMMENT='Tài khoản đăng nhập (mọi vai trò)';

CREATE TABLE user_roles (
  user_id    BIGINT UNSIGNED  NOT NULL,
  role_id    SMALLINT UNSIGNED NOT NULL,
  PRIMARY KEY (user_id, role_id),
  KEY idx_user_roles_role (role_id),
  CONSTRAINT fk_ur_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
  CONSTRAINT fk_ur_role FOREIGN KEY (role_id) REFERENCES roles (id)
) ENGINE=InnoDB COMMENT='Một người có thể có nhiều vai trò (vd: GV kiêm Chủ nhiệm bộ môn)';

CREATE TABLE student_profiles (
  user_id       BIGINT UNSIGNED NOT NULL,
  student_code  VARCHAR(20) NOT NULL COMMENT 'Mã số sinh viên',
  class_name    VARCHAR(50) NULL,
  cohort        VARCHAR(10) NULL COMMENT 'Khóa',
  department_id BIGINT UNSIGNED NOT NULL,
  PRIMARY KEY (user_id),
  UNIQUE KEY uq_student_code (student_code),
  KEY idx_student_department (department_id),
  CONSTRAINT fk_sp_user       FOREIGN KEY (user_id)       REFERENCES users (id) ON DELETE CASCADE,
  CONSTRAINT fk_sp_department FOREIGN KEY (department_id) REFERENCES departments (id)
) ENGINE=InnoDB COMMENT='Hồ sơ sinh viên';

CREATE TABLE lecturer_profiles (
  user_id        BIGINT UNSIGNED NOT NULL,
  lecturer_code  VARCHAR(20) NOT NULL COMMENT 'Mã giảng viên',
  academic_title VARCHAR(50) NULL COMMENT 'Học hàm/học vị: ThS, TS, PGS...',
  expertise      VARCHAR(255) NULL COMMENT 'Lĩnh vực chuyên môn',
  department_id  BIGINT UNSIGNED NOT NULL,
  PRIMARY KEY (user_id),
  UNIQUE KEY uq_lecturer_code (lecturer_code),
  KEY idx_lecturer_department (department_id),
  CONSTRAINT fk_lp_user       FOREIGN KEY (user_id)       REFERENCES users (id) ON DELETE CASCADE,
  CONSTRAINT fk_lp_department FOREIGN KEY (department_id) REFERENCES departments (id)
) ENGINE=InnoDB COMMENT='Hồ sơ giảng viên (hướng dẫn / phản biện / hội đồng)';

CREATE TABLE user_import_batches (
  id           BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  imported_by  BIGINT UNSIGNED NOT NULL,
  file_name    VARCHAR(255) NOT NULL COMMENT '.xlsx hoặc .csv',
  total_rows   INT UNSIGNED NOT NULL DEFAULT 0,
  success_rows INT UNSIGNED NOT NULL DEFAULT 0,
  error_rows   INT UNSIGNED NOT NULL DEFAULT 0,
  created_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_import_batches_user (imported_by),
  CONSTRAINT fk_import_user FOREIGN KEY (imported_by) REFERENCES users (id)
) ENGINE=InnoDB COMMENT='Lịch sử import SV/GV hàng loạt từ Excel/CSV (US1.2)';

CREATE TABLE user_import_errors (
  id            BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  batch_id      BIGINT UNSIGNED NOT NULL,
  line_no       INT UNSIGNED NOT NULL COMMENT 'Số dòng trong file',
  error_code    ENUM('DUPLICATE_EMAIL','DUPLICATE_CODE','INVALID_FORMAT','OTHER') NOT NULL,
  error_message VARCHAR(500) NOT NULL,
  raw_data      JSON NULL COMMENT 'Nội dung dòng lỗi để cảnh báo cho Admin',
  PRIMARY KEY (id),
  KEY idx_import_errors_batch (batch_id),
  CONSTRAINT fk_import_err_batch FOREIGN KEY (batch_id) REFERENCES user_import_batches (id) ON DELETE CASCADE
) ENGINE=InnoDB COMMENT='Các dòng lỗi (trùng email, trùng mã SV...) khi import';

-- ---------------------------------------------------------------------
-- 3. HỌC KỲ & ĐỢT ĐỒ ÁN  -- góp ý của cô: quản lý theo học kỳ
-- ---------------------------------------------------------------------
CREATE TABLE semesters (
  id          BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  code        VARCHAR(10)  NOT NULL COMMENT 'vd: 20261',
  name        VARCHAR(100) NOT NULL,
  start_date  DATE NOT NULL,
  end_date    DATE NOT NULL,
  is_current  TINYINT(1) NOT NULL DEFAULT 0,
  current_key TINYINT GENERATED ALWAYS AS (IF(is_current = 1, 1, NULL)) STORED,
  PRIMARY KEY (id),
  UNIQUE KEY uq_semesters_code (code),
  UNIQUE KEY uq_semesters_one_current (current_key),      -- chỉ 1 học kỳ hiện tại
  CONSTRAINT chk_semesters_dates CHECK (end_date > start_date)
) ENGINE=InnoDB COMMENT='Học kỳ';

CREATE TABLE thesis_periods (
  id          BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  semester_id BIGINT UNSIGNED NOT NULL,
  name        VARCHAR(150) NOT NULL,
  description VARCHAR(500) NULL,
  PRIMARY KEY (id),
  UNIQUE KEY uq_periods_semester_name (semester_id, name),
  CONSTRAINT fk_periods_semester FOREIGN KEY (semester_id) REFERENCES semesters (id)
) ENGINE=InnoDB COMMENT='Đợt đồ án trong một học kỳ';

CREATE TABLE period_milestones (
  id        BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  period_id BIGINT UNSIGNED NOT NULL,
  type      ENUM('TOPIC_PROPOSAL','TOPIC_REGISTRATION','REPORT_SUBMISSION','DEFENSE','OTHER') NOT NULL,
  name      VARCHAR(150) NOT NULL,
  start_at  DATETIME NOT NULL,
  end_at    DATETIME NOT NULL,
  PRIMARY KEY (id),
  KEY idx_period_milestones_period (period_id, start_at),
  CONSTRAINT chk_period_milestones_time CHECK (end_at >= start_at),
  CONSTRAINT fk_period_milestones_period FOREIGN KEY (period_id) REFERENCES thesis_periods (id) ON DELETE CASCADE
) ENGINE=InnoDB COMMENT='Mốc thời gian của đợt (đề xuất đề tài, đăng ký, nộp báo cáo, bảo vệ)';

-- ---------------------------------------------------------------------
-- 4. ĐỀ TÀI & ĐĂNG KÝ  -- EP2 (US2.1, US2.2, US2.3)
-- ---------------------------------------------------------------------
CREATE TABLE faculties (
  id         BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  code       VARCHAR(20)  NOT NULL,
  name       VARCHAR(150) NOT NULL,
  head_id    BIGINT UNSIGNED NULL COMMENT 'Chủ nhiệm khoa: một giảng viên kiêm (có vai trò HEAD_OF_FACULTY)',
  PRIMARY KEY (id),
  UNIQUE KEY uq_faculties_code (code),
  CONSTRAINT fk_faculties_head FOREIGN KEY (head_id) REFERENCES users (id)
) ENGINE=InnoDB COMMENT='Khoa (KHMT, KTMT). Khoa gắn với CHỦ ĐỀ đề tài, không gắn với giảng viên / bộ môn (Sprint 5)';

CREATE TABLE topic_themes (
  id         BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  code       VARCHAR(30)  NOT NULL,
  name       VARCHAR(150) NOT NULL,
  faculty_id BIGINT UNSIGNED NULL COMMENT 'Khoa phụ trách chủ đề: hội đồng gom theo chủ đề nên thuộc một khoa',
  is_active  TINYINT(1) NOT NULL DEFAULT 1,
  sort_order SMALLINT UNSIGNED NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  UNIQUE KEY uq_topic_themes_code (code),
  KEY idx_topic_themes_faculty (faculty_id),
  CONSTRAINT fk_topic_themes_faculty FOREIGN KEY (faculty_id) REFERENCES faculties (id)
) ENGINE=InnoDB COMMENT='Chủ đề / hướng đề tài (AIoT, An toàn không gian số...): gom đồ án vào hội đồng bảo vệ (Sprint 5)';

CREATE TABLE topics (
  id              BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  period_id       BIGINT UNSIGNED NOT NULL,
  department_id   BIGINT UNSIGNED NOT NULL,
  lecturer_id     BIGINT UNSIGNED NOT NULL COMMENT 'GV đề xuất = GV hướng dẫn',
  theme_id        BIGINT UNSIGNED NULL COMMENT 'Chủ đề do GV chọn khi đề xuất',
  title           VARCHAR(255) NOT NULL,
  description     TEXT NOT NULL,
  required_skills VARCHAR(500) NULL,
  max_students    TINYINT UNSIGNED NOT NULL DEFAULT 1,
  status          ENUM('PENDING_APPROVAL','APPROVED','REJECTED','REVISION_REQUESTED','CLOSED')
                  NOT NULL DEFAULT 'PENDING_APPROVAL' COMMENT 'Mặc định: Chờ bộ môn duyệt (US2.1)',
  created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_topics_id_period (id, period_id),          -- để FK ghép từ thesis_projects
  KEY idx_topics_period_status (period_id, status),
  KEY idx_topics_lecturer (lecturer_id),
  KEY idx_topics_department (department_id),
  KEY idx_topics_theme (theme_id),
  CONSTRAINT chk_topics_max CHECK (max_students >= 1),
  CONSTRAINT fk_topics_theme      FOREIGN KEY (theme_id)      REFERENCES topic_themes (id),
  CONSTRAINT fk_topics_period     FOREIGN KEY (period_id)     REFERENCES thesis_periods (id),
  CONSTRAINT fk_topics_department FOREIGN KEY (department_id) REFERENCES departments (id),
  CONSTRAINT fk_topics_lecturer   FOREIGN KEY (lecturer_id)   REFERENCES lecturer_profiles (user_id)
) ENGINE=InnoDB COMMENT='Đề tài do giảng viên đề xuất theo đợt đồ án';

CREATE TABLE topic_reviews (
  id          BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  topic_id    BIGINT UNSIGNED NOT NULL,
  reviewer_id BIGINT UNSIGNED NOT NULL COMMENT 'Chủ nhiệm bộ môn',
  decision    ENUM('APPROVED','REJECTED','REVISION_REQUESTED') NOT NULL,
  note        VARCHAR(1000) NULL,
  created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_topic_reviews_topic (topic_id, created_at),
  KEY idx_topic_reviews_reviewer (reviewer_id),
  -- US2.2: từ chối (và yêu cầu sửa) bắt buộc có lý do
  CONSTRAINT chk_topic_reviews_note CHECK (decision = 'APPROVED' OR (note IS NOT NULL AND CHAR_LENGTH(TRIM(note)) > 0)),
  CONSTRAINT fk_topic_reviews_topic    FOREIGN KEY (topic_id)    REFERENCES topics (id) ON DELETE CASCADE,
  CONSTRAINT fk_topic_reviews_reviewer FOREIGN KEY (reviewer_id) REFERENCES users (id)
) ENGINE=InnoDB COMMENT='Lịch sử duyệt đề tài của bộ môn (mỗi lần duyệt/từ chối/yêu cầu sửa)';

CREATE TABLE topic_registrations (
  id                BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  topic_id          BIGINT UNSIGNED NOT NULL,
  period_id         BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT 'Populated by trg_reg_period_bi',
  student_id        BIGINT UNSIGNED NOT NULL,
  preference_rank   TINYINT UNSIGNED NOT NULL COMMENT 'Nguyện vọng 1-2-3',
  message           VARCHAR(1000) NULL COMMENT 'Lời nhắn của SV gửi GV',
  status            ENUM('PENDING','APPROVED','REJECTED','CANCELLED') NOT NULL DEFAULT 'PENDING',
  decided_by        BIGINT UNSIGNED NULL,
  decision_note     VARCHAR(1000) NULL,
  decided_at        DATETIME NULL,
  created_at        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  pending_rank_key  VARCHAR(30) GENERATED ALWAYS AS (
    IF(status = 'PENDING', CONCAT(student_id, '-', preference_rank), NULL)
  ) STORED,
  pending_topic_key VARCHAR(45) GENERATED ALWAYS AS (
    IF(status = 'PENDING', CONCAT(student_id, '-', topic_id), NULL)
  ) STORED,
  PRIMARY KEY (id),
  UNIQUE KEY uq_reg_student_pending_rank (period_id, pending_rank_key),
  UNIQUE KEY uq_reg_student_pending_topic (pending_topic_key),
  KEY idx_reg_topic_status (topic_id, status),
  KEY idx_reg_student (student_id, status),
  KEY idx_reg_decided_by (decided_by),
  CONSTRAINT chk_reg_rank CHECK (preference_rank BETWEEN 1 AND 3),
  CONSTRAINT fk_reg_topic_period FOREIGN KEY (topic_id, period_id) REFERENCES topics (id, period_id),
  CONSTRAINT fk_reg_student    FOREIGN KEY (student_id) REFERENCES student_profiles (user_id),
  CONSTRAINT fk_reg_decided_by FOREIGN KEY (decided_by) REFERENCES users (id)
) ENGINE=InnoDB COMMENT='Yêu cầu đăng ký đề tài của sinh viên (tối đa 3 nguyện vọng)';
-- ---------------------------------------------------------------------
-- 5. ĐỒ ÁN (NHÓM) = đề tài đã có sinh viên thực hiện
-- ---------------------------------------------------------------------
CREATE TABLE thesis_projects (
  id         BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  topic_id   BIGINT UNSIGNED NOT NULL,
  period_id  BIGINT UNSIGNED NOT NULL,
  advisor_id BIGINT UNSIGNED NOT NULL COMMENT 'Giảng viên hướng dẫn',
  status     ENUM('IN_PROGRESS','ELIGIBLE_FOR_DEFENSE','DEFENDED','CANCELLED') NOT NULL DEFAULT 'IN_PROGRESS'
             COMMENT 'ELIGIBLE_FOR_DEFENSE = đủ điều kiện bảo vệ (User Flow 2)',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_projects_topic (topic_id),
  UNIQUE KEY uq_projects_id_period (id, period_id),
  UNIQUE KEY uq_projects_id_advisor (id, advisor_id),
  KEY idx_projects_advisor (advisor_id),
  CONSTRAINT fk_projects_topic   FOREIGN KEY (topic_id, period_id) REFERENCES topics (id, period_id),
  CONSTRAINT fk_projects_advisor FOREIGN KEY (advisor_id) REFERENCES lecturer_profiles (user_id)
) ENGINE=InnoDB COMMENT='Đồ án: 1 đề tài -> 1 nhóm sinh viên thực hiện';

CREATE TABLE thesis_project_members (
  project_id BIGINT UNSIGNED NOT NULL,
  student_id BIGINT UNSIGNED NOT NULL,
  period_id  BIGINT UNSIGNED NOT NULL,
  joined_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (project_id, student_id),
  UNIQUE KEY uq_member_one_project_per_period (student_id, period_id),   -- 1 SV chỉ 1 đồ án / đợt
  CONSTRAINT fk_members_project FOREIGN KEY (project_id, period_id) REFERENCES thesis_projects (id, period_id) ON DELETE CASCADE,
  CONSTRAINT fk_members_student FOREIGN KEY (student_id) REFERENCES student_profiles (user_id)
) ENGINE=InnoDB COMMENT='Sinh viên thuộc nhóm đồ án';

-- ---------------------------------------------------------------------
-- 6. TIẾN ĐỘ  -- EP3 (US3.1, US3.2)
-- ---------------------------------------------------------------------
CREATE TABLE project_milestones (
  id             BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  project_id     BIGINT UNSIGNED NOT NULL,
  title          VARCHAR(255) NOT NULL,
  description    TEXT NULL,
  milestone_type ENUM('WEEKLY','MONTHLY','CUSTOM') NOT NULL DEFAULT 'CUSTOM'
                 COMMENT 'Hỗ trợ theo dõi tiến độ theo tuần / tháng',
  due_date       DATE NOT NULL,
  sort_order     SMALLINT UNSIGNED NOT NULL DEFAULT 0,
  created_by     BIGINT UNSIGNED NOT NULL,
  created_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_milestones_id_project (id, project_id),
  KEY idx_milestones_project_due (project_id, due_date),
  KEY idx_milestones_created_by (created_by),
  CONSTRAINT fk_milestones_project    FOREIGN KEY (project_id) REFERENCES thesis_projects (id) ON DELETE CASCADE,
  CONSTRAINT fk_milestones_created_by FOREIGN KEY (created_by) REFERENCES users (id)
) ENGINE=InnoDB COMMENT='Cột mốc tiến độ do GV tạo cho từng đồ án';

CREATE TABLE tasks (
  id           BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  project_id   BIGINT UNSIGNED NOT NULL,
  milestone_id BIGINT UNSIGNED NULL,
  title        VARCHAR(255) NOT NULL,
  description  TEXT NULL,
  priority     ENUM('LOW','MEDIUM','HIGH') NOT NULL DEFAULT 'MEDIUM',
  deadline     DATETIME NOT NULL,
  status       ENUM('TODO','IN_PROGRESS','DONE') NOT NULL DEFAULT 'TODO' COMMENT 'Quá hạn = deadline < NOW() và chưa DONE (tính ở truy vấn)',
  assignee_id  BIGINT UNSIGNED NULL COMMENT 'SV được giao; NULL = cả nhóm',
  created_by   BIGINT UNSIGNED NOT NULL,
  completed_at DATETIME NULL,
  created_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_tasks_project_deadline (project_id, deadline),
  KEY idx_tasks_milestone (milestone_id, project_id),
  KEY idx_tasks_assignee (assignee_id, status),
  KEY idx_tasks_created_by (created_by),
  CONSTRAINT fk_tasks_milestone  FOREIGN KEY (milestone_id, project_id) REFERENCES project_milestones (id, project_id) ON DELETE CASCADE,
  CONSTRAINT fk_tasks_project    FOREIGN KEY (project_id)  REFERENCES thesis_projects (id) ON DELETE CASCADE,
  CONSTRAINT fk_tasks_assignee   FOREIGN KEY (project_id, assignee_id) REFERENCES thesis_project_members (project_id, student_id) ON DELETE CASCADE,
  CONSTRAINT fk_tasks_created_by FOREIGN KEY (created_by) REFERENCES users (id)
) ENGINE=InnoDB COMMENT='Task giao cho sinh viên (US3.1)';

CREATE TABLE progress_reports (
  id           BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  project_id   BIGINT UNSIGNED NOT NULL,
  milestone_id BIGINT UNSIGNED NULL COMMENT 'NULL chỉ dành cho báo cáo cuối kỳ (FINAL)',
  report_type  ENUM('PROGRESS','FINAL') NOT NULL DEFAULT 'PROGRESS',
  version_no   SMALLINT UNSIGNED NOT NULL DEFAULT 1 COMMENT 'Nộp lại sau khi bị yêu cầu chỉnh sửa -> tăng version',
  submitted_by BIGINT UNSIGNED NOT NULL,
  title        VARCHAR(255) NOT NULL,
  content      TEXT NULL,
  status       ENUM('SUBMITTED','APPROVED','REVISION_REQUESTED') NOT NULL DEFAULT 'SUBMITTED',
  feedback     TEXT NULL,
  reviewed_by  BIGINT UNSIGNED NULL,
  reviewed_at  DATETIME NULL,
  submitted_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  milestone_key BIGINT UNSIGNED GENERATED ALWAYS AS (IFNULL(milestone_id, 0)) STORED,
  PRIMARY KEY (id),
  UNIQUE KEY uq_reports_version (project_id, report_type, milestone_key, version_no),
  KEY idx_reports_milestone (milestone_id, project_id),
  KEY idx_reports_submitted_by (project_id, submitted_by),
  KEY idx_reports_reviewed_by (reviewed_by),
  CONSTRAINT chk_reports_milestone CHECK (report_type = 'FINAL' OR milestone_id IS NOT NULL),
  CONSTRAINT chk_reports_reviewed  CHECK (status = 'SUBMITTED' OR reviewed_by IS NOT NULL),
  CONSTRAINT fk_reports_project      FOREIGN KEY (project_id) REFERENCES thesis_projects (id) ON DELETE CASCADE,
  CONSTRAINT fk_reports_milestone    FOREIGN KEY (milestone_id, project_id) REFERENCES project_milestones (id, project_id) ,
  CONSTRAINT fk_reports_submitted_by FOREIGN KEY (project_id, submitted_by) REFERENCES thesis_project_members (project_id, student_id) ON DELETE CASCADE,
  CONSTRAINT fk_reports_reviewed_by  FOREIGN KEY (reviewed_by) REFERENCES users (id)
) ENGINE=InnoDB COMMENT='Báo cáo tiến độ theo mốc / báo cáo cuối kỳ (US3.2)';

CREATE TABLE report_attachments (
  id              BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  report_id       BIGINT UNSIGNED NOT NULL,
  kind            ENUM('FILE','LINK') NOT NULL,
  file_name       VARCHAR(255) NULL,
  storage_path    VARCHAR(500) NULL COMMENT 'Đường dẫn/khóa object trong nơi lưu file',
  mime_type       VARCHAR(100) NULL,
  file_size_bytes INT UNSIGNED NULL,
  url             VARCHAR(500) NULL COMMENT 'Link GitHub / Figma...',
  PRIMARY KEY (id),
  KEY idx_attachments_report (report_id),
  -- US3.2: file PDF/DOCX tối đa 20MB; hoặc đính kèm link
  CONSTRAINT chk_attachment_shape CHECK (
    (kind = 'FILE' AND file_name IS NOT NULL AND storage_path IS NOT NULL AND file_size_bytes IS NOT NULL
       AND file_size_bytes <= 20971520
       AND mime_type IN ('application/pdf','application/vnd.openxmlformats-officedocument.wordprocessingml.document')
       AND url IS NULL)
    OR
    (kind = 'LINK' AND url IS NOT NULL AND url REGEXP '^https?://'
       AND file_name IS NULL AND storage_path IS NULL AND file_size_bytes IS NULL AND mime_type IS NULL)
  ),
  CONSTRAINT fk_attachments_report FOREIGN KEY (report_id) REFERENCES progress_reports (id) ON DELETE CASCADE
) ENGINE=InnoDB COMMENT='File/link đính kèm báo cáo';

-- ---------------------------------------------------------------------
-- 7. LỊCH HỌP  -- US3.3
-- ---------------------------------------------------------------------
CREATE TABLE rooms (
  id               BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  code             VARCHAR(30)  NOT NULL COMMENT 'vd: D6-101',
  building         VARCHAR(50)  NULL,
  name             VARCHAR(100) NULL,
  capacity         SMALLINT UNSIGNED NULL,
  layout_image_url VARCHAR(500) NULL COMMENT 'Sơ đồ phòng họp (US4.2)',
  is_active        TINYINT(1) NOT NULL DEFAULT 1,
  PRIMARY KEY (id),
  UNIQUE KEY uq_rooms_code (code)
) ENGINE=InnoDB COMMENT='Phòng họp / phòng bảo vệ';

CREATE TABLE meeting_slots (
  id           BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  lecturer_id  BIGINT UNSIGNED NOT NULL,
  start_at     DATETIME NOT NULL,
  end_at       DATETIME NOT NULL,
  mode         ENUM('ONLINE','OFFLINE') NOT NULL DEFAULT 'ONLINE',
  meeting_link VARCHAR(500) NULL COMMENT 'Google Meet/Teams (tự tạo hoặc nhập tay)',
  room_id      BIGINT UNSIGNED NULL,
  agenda       VARCHAR(500) NULL,
  status       ENUM('AVAILABLE','BOOKED','CANCELLED') NOT NULL DEFAULT 'AVAILABLE',
  project_id   BIGINT UNSIGNED NULL COMMENT 'Nhóm đã đặt slot',
  booked_by    BIGINT UNSIGNED NULL,
  booked_at    DATETIME NULL,
  created_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_slots_lecturer_start (lecturer_id, start_at),
  KEY idx_slots_status_start (status, start_at),
  KEY idx_slots_project (project_id),
  KEY idx_slots_room (room_id),
  CONSTRAINT chk_slots_time    CHECK (end_at > start_at),
  CONSTRAINT chk_slots_room    CHECK (mode <> 'OFFLINE' OR room_id IS NOT NULL),
  -- SV đặt slot -> khóa slot, không ai khác đặt được (US3.3)
  CONSTRAINT chk_slots_booked  CHECK (status <> 'BOOKED' OR (project_id IS NOT NULL AND booked_by IS NOT NULL AND booked_at IS NOT NULL)),
  CONSTRAINT fk_slots_lecturer FOREIGN KEY (lecturer_id) REFERENCES lecturer_profiles (user_id),
  CONSTRAINT fk_slots_room     FOREIGN KEY (room_id) REFERENCES rooms (id),
  CONSTRAINT fk_slots_project  FOREIGN KEY (project_id, lecturer_id) REFERENCES thesis_projects (id, advisor_id),
  CONSTRAINT fk_slots_booker   FOREIGN KEY (project_id, booked_by) REFERENCES thesis_project_members (project_id, student_id)
) ENGINE=InnoDB COMMENT='Slot lịch họp GV tạo (mặc định 30 phút) cho SV đăng ký';

-- ---------------------------------------------------------------------
-- 8. HỘI ĐỒNG BẢO VỆ  -- EP4 (US4.1, US4.2)
-- ---------------------------------------------------------------------
CREATE TABLE defense_councils (
  id          BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  period_id   BIGINT UNSIGNED NOT NULL,
  code        VARCHAR(30)  NOT NULL,
  name        VARCHAR(150) NOT NULL,
  room_id     BIGINT UNSIGNED NOT NULL,
  start_at    DATETIME NOT NULL,
  end_at      DATETIME NOT NULL,
  status      ENUM('DRAFT','APPROVED','COMPLETED','CANCELLED') NOT NULL DEFAULT 'DRAFT'
              COMMENT 'DRAFT: Giáo vụ lập; APPROVED: Chủ nhiệm bộ môn chốt',
  created_by  BIGINT UNSIGNED NOT NULL COMMENT 'Giáo vụ Khoa',
  approved_by BIGINT UNSIGNED NULL COMMENT 'Chủ nhiệm bộ môn',
  approved_at DATETIME NULL,
  created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_councils_period_code (period_id, code),
  KEY idx_councils_room_time (room_id, start_at),
  KEY idx_councils_created_by (created_by),
  KEY idx_councils_approved_by (approved_by),
  CONSTRAINT chk_councils_time     CHECK (end_at > start_at),
  CONSTRAINT chk_councils_approved CHECK (status <> 'APPROVED' OR (approved_by IS NOT NULL AND approved_at IS NOT NULL)),
  CONSTRAINT fk_councils_period      FOREIGN KEY (period_id)   REFERENCES thesis_periods (id),
  CONSTRAINT fk_councils_room        FOREIGN KEY (room_id)     REFERENCES rooms (id),
  CONSTRAINT fk_councils_created_by  FOREIGN KEY (created_by)  REFERENCES users (id),
  CONSTRAINT fk_councils_approved_by FOREIGN KEY (approved_by) REFERENCES users (id)
) ENGINE=InnoDB COMMENT='Hội đồng bảo vệ (phòng + khung giờ)';

CREATE TABLE council_members (
  council_id  BIGINT UNSIGNED NOT NULL,
  lecturer_id BIGINT UNSIGNED NOT NULL,
  role        ENUM('CHAIR','SECRETARY','MEMBER') NOT NULL,
  unique_role VARCHAR(10) GENERATED ALWAYS AS (IF(role = 'MEMBER', NULL, role)) STORED,
  PRIMARY KEY (council_id, lecturer_id),
  UNIQUE KEY uq_council_one_chair_one_secretary (council_id, unique_role),  -- mỗi HĐ 1 Chủ tịch, 1 Thư ký
  KEY idx_council_members_lecturer (lecturer_id),
  CONSTRAINT fk_cm_council  FOREIGN KEY (council_id)  REFERENCES defense_councils (id) ON DELETE CASCADE,
  CONSTRAINT fk_cm_lecturer FOREIGN KEY (lecturer_id) REFERENCES lecturer_profiles (user_id)
) ENGINE=InnoDB COMMENT='Thành viên hội đồng: Chủ tịch, Thư ký, Ủy viên';

CREATE TABLE defense_sessions (
  id          BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  council_id  BIGINT UNSIGNED NOT NULL,
  project_id  BIGINT UNSIGNED NOT NULL,
  reviewer_id BIGINT UNSIGNED NOT NULL COMMENT 'Giảng viên phản biện',
  order_no    SMALLINT UNSIGNED NOT NULL COMMENT 'Thứ tự bảo vệ trong hội đồng',
  start_at    DATETIME NOT NULL,
  end_at      DATETIME NOT NULL,
  PRIMARY KEY (id),
  UNIQUE KEY uq_sessions_project (project_id),
  UNIQUE KEY uq_sessions_council_order (council_id, order_no),
  KEY idx_sessions_reviewer_time (reviewer_id, start_at),
  CONSTRAINT chk_sessions_time CHECK (end_at > start_at),
  CONSTRAINT fk_sessions_council  FOREIGN KEY (council_id)  REFERENCES defense_councils (id) ON DELETE CASCADE,
  CONSTRAINT fk_sessions_project  FOREIGN KEY (project_id)  REFERENCES thesis_projects (id),
  CONSTRAINT fk_sessions_reviewer FOREIGN KEY (reviewer_id) REFERENCES lecturer_profiles (user_id)
) ENGINE=InnoDB COMMENT='Lượt bảo vệ của từng đồ án trong hội đồng + GV phản biện';

-- ---------------------------------------------------------------------
-- 9. CHẤM ĐIỂM  -- US4.3
-- ---------------------------------------------------------------------
CREATE TABLE grade_rubrics (
  id         BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  period_id  BIGINT UNSIGNED NOT NULL,
  grader_role ENUM('ADVISOR','REVIEWER','COUNCIL') NOT NULL COMMENT 'Hướng dẫn / Phản biện / Hội đồng',
  name       VARCHAR(150) NOT NULL,
  weight     DECIMAL(5,2) NOT NULL DEFAULT 1.00 COMMENT 'Trọng số tương đối khi tính điểm tổng (1:1:1 = trung bình cộng)',
  is_active  TINYINT(1) NOT NULL DEFAULT 1,
  PRIMARY KEY (id),
  UNIQUE KEY uq_rubrics_period_role (period_id, grader_role),
  UNIQUE KEY uq_rubrics_id_role (id, grader_role),
  CONSTRAINT chk_rubrics_weight CHECK (weight > 0),
  CONSTRAINT fk_rubrics_period FOREIGN KEY (period_id) REFERENCES thesis_periods (id)
) ENGINE=InnoDB COMMENT='Barem chấm điểm theo vai trò chấm, theo đợt';

CREATE TABLE rubric_criteria (
  id          BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  rubric_id   BIGINT UNSIGNED NOT NULL,
  name        VARCHAR(200) NOT NULL,
  description VARCHAR(500) NULL,
  max_score   DECIMAL(4,2) NOT NULL,
  sort_order  SMALLINT UNSIGNED NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_criteria_rubric (rubric_id, sort_order),
  CONSTRAINT chk_criteria_max CHECK (max_score > 0),
  CONSTRAINT fk_criteria_rubric FOREIGN KEY (rubric_id) REFERENCES grade_rubrics (id) ON DELETE CASCADE
) ENGINE=InnoDB COMMENT='Tiêu chí của barem';

CREATE TABLE grades (
  id           BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  project_id   BIGINT UNSIGNED NOT NULL,
  student_id   BIGINT UNSIGNED NOT NULL,
  rubric_id    BIGINT UNSIGNED NOT NULL,
  grader_role  ENUM('ADVISOR','REVIEWER','COUNCIL') NOT NULL,
  grader_id    BIGINT UNSIGNED NOT NULL,
  total_score  DECIMAL(4,2) NOT NULL,
  comment      TEXT NULL COMMENT 'Nhận xét riêng cho từng vai trò',
  status       ENUM('DRAFT','SUBMITTED','APPROVED') NOT NULL DEFAULT 'DRAFT',
  submitted_at DATETIME NULL,
  approved_by  BIGINT UNSIGNED NULL,
  approved_at  DATETIME NULL,
  created_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_grades_once (project_id, student_id, grader_role, grader_id),
  KEY idx_grades_student (student_id, grader_role),
  KEY idx_grades_rubric (rubric_id, grader_role),
  KEY idx_grades_grader (grader_id),
  KEY idx_grades_approved_by (approved_by),
  CONSTRAINT chk_grades_score CHECK (total_score BETWEEN 0 AND 10),
  CONSTRAINT fk_grades_member   FOREIGN KEY (project_id, student_id) REFERENCES thesis_project_members (project_id, student_id),
  CONSTRAINT fk_grades_rubric   FOREIGN KEY (rubric_id, grader_role) REFERENCES grade_rubrics (id, grader_role),
  CONSTRAINT fk_grades_grader   FOREIGN KEY (grader_id)   REFERENCES lecturer_profiles (user_id),
  CONSTRAINT fk_grades_approver FOREIGN KEY (approved_by) REFERENCES users (id)
) ENGINE=InnoDB COMMENT='Phiếu điểm: 1 người chấm x 1 sinh viên x 1 vai trò';

CREATE TABLE grade_details (
  grade_id     BIGINT UNSIGNED NOT NULL,
  criterion_id BIGINT UNSIGNED NOT NULL,
  score        DECIMAL(4,2) NOT NULL,
  comment      VARCHAR(500) NULL,
  PRIMARY KEY (grade_id, criterion_id),
  KEY idx_grade_details_criterion (criterion_id),
  CONSTRAINT chk_grade_details_score CHECK (score >= 0),
  CONSTRAINT fk_gd_grade     FOREIGN KEY (grade_id)     REFERENCES grades (id) ON DELETE CASCADE,
  CONSTRAINT fk_gd_criterion FOREIGN KEY (criterion_id) REFERENCES rubric_criteria (id)
) ENGINE=InnoDB COMMENT='Điểm từng tiêu chí trong phiếu điểm';

-- ---------------------------------------------------------------------
-- 10. THÔNG BÁO
-- ---------------------------------------------------------------------
CREATE TABLE notifications (
  id         BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  user_id    BIGINT UNSIGNED NOT NULL,
  type       VARCHAR(50)  NOT NULL COMMENT 'TASK_ASSIGNED, MEETING_BOOKED, DEFENSE_SCHEDULED...',
  title      VARCHAR(200) NOT NULL,
  body       VARCHAR(1000) NULL,
  ref_type   VARCHAR(50) NULL COMMENT 'Đối tượng liên quan: TASK, MEETING_SLOT, DEFENSE_SESSION...',
  ref_id     BIGINT UNSIGNED NULL,
  is_read    TINYINT(1) NOT NULL DEFAULT 0,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_notifications_user (user_id, is_read, created_at),
  CONSTRAINT fk_notifications_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
) ENGINE=InnoDB COMMENT='Thông báo trong hệ thống (giao task, đặt lịch họp, lịch bảo vệ...)';

-- ---------------------------------------------------------------------
-- 11. VIEW HỖ TRỢ
-- ---------------------------------------------------------------------
-- Số chỗ còn lại của đề tài (US2.3: không cho đăng ký nếu đã đủ SV)
CREATE VIEW v_topic_availability AS
SELECT t.id AS topic_id, t.period_id, t.title, t.lecturer_id, t.status, t.max_students,
       CAST(COALESCE(SUM(r.status = 'APPROVED'), 0) AS SIGNED) AS approved_count,
       CAST(t.max_students - COALESCE(SUM(r.status = 'APPROVED'), 0) AS SIGNED) AS slots_left
FROM topics t
LEFT JOIN topic_registrations r ON r.topic_id = t.id
GROUP BY t.id;

-- Điểm tổng kết (US4.3): trung bình điểm các người chấm trong từng vai trò,
-- rồi gộp 3 vai trò theo trọng số của barem. roles_graded < 3 = chưa chấm đủ.
CREATE VIEW v_student_final_scores AS
SELECT s.project_id, s.student_id,
       MAX(CASE WHEN s.grader_role = 'ADVISOR'  THEN s.avg_score END) AS advisor_score,
       MAX(CASE WHEN s.grader_role = 'REVIEWER' THEN s.avg_score END) AS reviewer_score,
       MAX(CASE WHEN s.grader_role = 'COUNCIL'  THEN s.avg_score END) AS council_score,
       COUNT(*) AS roles_graded,
       ROUND(SUM(s.avg_score * r.weight) / SUM(r.weight), 2) AS final_score
FROM (
  SELECT project_id, student_id, grader_role, AVG(total_score) AS avg_score
  FROM grades
  WHERE status IN ('SUBMITTED','APPROVED')
  GROUP BY project_id, student_id, grader_role
) s
JOIN thesis_projects p ON p.id = s.project_id
JOIN grade_rubrics   r ON r.period_id = p.period_id AND r.grader_role = s.grader_role
GROUP BY s.project_id, s.student_id;

-- ---------------------------------------------------------------------
-- 12. TRIGGER: lớp chặn cuối cho các tiêu chí chấp nhận (AC) quan trọng
--     Backend vẫn nên kiểm tra trước để trả lỗi thân thiện; đặt trong transaction.
-- ---------------------------------------------------------------------
DELIMITER $$

-- US2.3: không đăng ký đề tài chưa duyệt / đã đủ số lượng SV (có khóa dòng FOR UPDATE)
CREATE TRIGGER trg_topic_reg_bi BEFORE INSERT ON topic_registrations
FOR EACH ROW
BEGIN
  DECLARE v_status VARCHAR(30);
  DECLARE v_max    INT;
  DECLARE v_taken  INT;
  SELECT status, max_students INTO v_status, v_max
  FROM topics WHERE id = NEW.topic_id FOR UPDATE;
  IF v_status <> 'APPROVED' THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Đề tài chưa được duyệt hoặc đã đóng, không thể đăng ký';
  END IF;
  SELECT COUNT(*) INTO v_taken
  FROM topic_registrations WHERE topic_id = NEW.topic_id AND status = 'APPROVED';
  IF v_taken >= v_max THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Đề tài đã đủ số lượng sinh viên';
  END IF;
END$$

-- Dùng đợt của đề tài đã khóa, kể cả khi ứng dụng cũ không truyền period_id.
CREATE TRIGGER trg_reg_period_bi BEFORE INSERT ON topic_registrations
FOR EACH ROW FOLLOWS trg_topic_reg_bi
SET NEW.period_id = (SELECT period_id FROM topics WHERE id = NEW.topic_id)$$

-- Khi GV duyệt (PENDING -> APPROVED) cũng khóa dòng và kiểm tra trạng thái + số lượng tối đa
CREATE TRIGGER trg_topic_reg_bu BEFORE UPDATE ON topic_registrations
FOR EACH ROW
BEGIN
  DECLARE v_status VARCHAR(30);
  DECLARE v_max    INT;
  DECLARE v_taken  INT;
  IF NEW.status = 'APPROVED' AND OLD.status <> 'APPROVED' THEN
    SELECT status, max_students INTO v_status, v_max
    FROM topics WHERE id = NEW.topic_id FOR UPDATE;
    IF v_status <> 'APPROVED' THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Đề tài chưa được duyệt hoặc đã đóng';
    END IF;
    SELECT COUNT(*) INTO v_taken FROM topic_registrations
      WHERE topic_id = NEW.topic_id AND status = 'APPROVED' AND id <> NEW.id;
    IF v_taken >= v_max THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Đề tài đã đủ số lượng sinh viên được duyệt';
    END IF;
  END IF;
END$$

-- US4.1: GV không trùng giờ ở 2 hội đồng khác nhau (INSERT & UPDATE)
CREATE TRIGGER trg_council_members_bi BEFORE INSERT ON council_members
FOR EACH ROW
BEGIN
  DECLARE v_start DATETIME;
  DECLARE v_end   DATETIME;
  SELECT start_at, end_at INTO v_start, v_end FROM defense_councils WHERE id = NEW.council_id;
  IF EXISTS (
    SELECT 1 FROM council_members cm
    JOIN defense_councils c ON c.id = cm.council_id
    WHERE cm.lecturer_id = NEW.lecturer_id AND c.id <> NEW.council_id AND c.status <> 'CANCELLED'
      AND c.start_at < v_end AND c.end_at > v_start
  ) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Giảng viên bị trùng lịch với hội đồng khác';
  END IF;
END$$

CREATE TRIGGER trg_council_members_bu BEFORE UPDATE ON council_members
FOR EACH ROW
BEGIN
  DECLARE v_start DATETIME;
  DECLARE v_end   DATETIME;
  IF NEW.lecturer_id <> OLD.lecturer_id OR NEW.council_id <> OLD.council_id THEN
    SELECT start_at, end_at INTO v_start, v_end FROM defense_councils WHERE id = NEW.council_id;
    IF EXISTS (
      SELECT 1 FROM council_members cm
      JOIN defense_councils c ON c.id = cm.council_id
      WHERE cm.lecturer_id = NEW.lecturer_id AND c.id <> NEW.council_id AND c.status <> 'CANCELLED'
        AND c.start_at < v_end AND c.end_at > v_start
    ) THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Giảng viên bị trùng lịch với hội đồng khác';
    END IF;
  END IF;
END$$

-- US4.1: GV phản biện không trùng GVHD và không trùng giờ với lượt/hội đồng khác (INSERT & UPDATE)
CREATE TRIGGER trg_defense_sessions_bi BEFORE INSERT ON defense_sessions
FOR EACH ROW
BEGIN
  DECLARE v_advisor BIGINT UNSIGNED;
  DECLARE v_faculty BIGINT UNSIGNED;
  SELECT advisor_id INTO v_advisor FROM thesis_projects WHERE id = NEW.project_id;
  IF v_advisor = NEW.reviewer_id THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'GV phản biện không được trùng GV hướng dẫn';
  END IF;
  IF EXISTS (
    SELECT 1 FROM defense_sessions s
    JOIN defense_councils c ON c.id = s.council_id
    WHERE s.reviewer_id = NEW.reviewer_id AND c.status <> 'CANCELLED'
      AND s.start_at < NEW.end_at AND s.end_at > NEW.start_at
  ) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'GV phản biện bị trùng lịch với lượt bảo vệ khác';
  END IF;
  IF EXISTS (
    SELECT 1 FROM council_members cm
    JOIN defense_councils c ON c.id = cm.council_id
    WHERE cm.lecturer_id = NEW.reviewer_id AND c.id <> NEW.council_id AND c.status <> 'CANCELLED'
      AND c.start_at < NEW.end_at AND c.end_at > NEW.start_at
  ) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'GV phản biện đang ở hội đồng khác cùng khung giờ';
  END IF;
  -- R4b (Sprint 5): một hội đồng chỉ gồm đồ án của một khoa; khoa của đồ án = khoa của chủ đề đề tài
  SELECT th.faculty_id INTO v_faculty FROM thesis_projects p JOIN topics t ON t.id = p.topic_id
  LEFT JOIN topic_themes th ON th.id = t.theme_id WHERE p.id = NEW.project_id;
  IF v_faculty IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Đề tài chưa có chủ đề thuộc khoa nào nên chưa xếp vào hội đồng được';
  END IF;
  IF EXISTS (
    SELECT 1 FROM defense_sessions s JOIN thesis_projects p ON p.id = s.project_id JOIN topics t ON t.id = p.topic_id
    LEFT JOIN topic_themes th ON th.id = t.theme_id
    WHERE s.council_id = NEW.council_id AND s.project_id <> NEW.project_id AND (th.faculty_id IS NULL OR th.faculty_id <> v_faculty)
  ) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Một hội đồng chỉ gồm đồ án của một khoa';
  END IF;
END$$

CREATE TRIGGER trg_defense_sessions_bu BEFORE UPDATE ON defense_sessions
FOR EACH ROW
BEGIN
  DECLARE v_advisor BIGINT UNSIGNED;
  DECLARE v_faculty BIGINT UNSIGNED;
  IF NEW.project_id <> OLD.project_id OR NEW.reviewer_id <> OLD.reviewer_id
     OR NEW.council_id <> OLD.council_id OR NEW.start_at <> OLD.start_at OR NEW.end_at <> OLD.end_at THEN
    SELECT advisor_id INTO v_advisor FROM thesis_projects WHERE id = NEW.project_id;
    IF v_advisor = NEW.reviewer_id THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'GV phản biện không được trùng GV hướng dẫn';
    END IF;
    IF EXISTS (
      SELECT 1 FROM defense_sessions s
      JOIN defense_councils c ON c.id = s.council_id
      WHERE s.reviewer_id = NEW.reviewer_id AND s.id <> NEW.id AND c.status <> 'CANCELLED'
        AND s.start_at < NEW.end_at AND s.end_at > NEW.start_at
    ) THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'GV phản biện bị trùng lịch với lượt bảo vệ khác';
    END IF;
    IF EXISTS (
      SELECT 1 FROM council_members cm
      JOIN defense_councils c ON c.id = cm.council_id
      WHERE cm.lecturer_id = NEW.reviewer_id AND c.id <> NEW.council_id AND c.status <> 'CANCELLED'
        AND c.start_at < NEW.end_at AND c.end_at > NEW.start_at
    ) THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'GV phản biện đang ở hội đồng khác cùng khung giờ';
    END IF;
  END IF;
  IF NEW.project_id <> OLD.project_id OR NEW.council_id <> OLD.council_id THEN
    -- R4b (Sprint 5): một hội đồng chỉ gồm đồ án của một khoa; khoa của đồ án = khoa của chủ đề đề tài
    SELECT th.faculty_id INTO v_faculty FROM thesis_projects p JOIN topics t ON t.id = p.topic_id
    LEFT JOIN topic_themes th ON th.id = t.theme_id WHERE p.id = NEW.project_id;
    IF v_faculty IS NULL THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Đề tài chưa có chủ đề thuộc khoa nào nên chưa xếp vào hội đồng được';
    END IF;
    IF EXISTS (
      SELECT 1 FROM defense_sessions s JOIN thesis_projects p ON p.id = s.project_id JOIN topics t ON t.id = p.topic_id
      LEFT JOIN topic_themes th ON th.id = t.theme_id
      WHERE s.council_id = NEW.council_id AND s.id <> NEW.id AND (th.faculty_id IS NULL OR th.faculty_id <> v_faculty)
    ) THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Một hội đồng chỉ gồm đồ án của một khoa';
    END IF;
  END IF;
END$$

-- US4.1: Đổi khung giờ hoặc khôi phục hội đồng đã hủy cũng kiểm tra trùng lịch thành viên / phản biện
CREATE TRIGGER trg_defense_councils_bu BEFORE UPDATE ON defense_councils
FOR EACH ROW
BEGIN
  IF NEW.status <> 'CANCELLED'
     AND (NEW.start_at <> OLD.start_at OR NEW.end_at <> OLD.end_at OR OLD.status = 'CANCELLED') THEN
    IF EXISTS (
      SELECT 1 FROM council_members cm_cur
      JOIN council_members cm_other ON cm_other.lecturer_id = cm_cur.lecturer_id
      JOIN defense_councils c_other ON c_other.id = cm_other.council_id
      WHERE cm_cur.council_id = NEW.id AND c_other.id <> NEW.id AND c_other.status <> 'CANCELLED'
        AND c_other.start_at < NEW.end_at AND c_other.end_at > NEW.start_at
    ) THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Khung giờ mới làm trùng lịch thành viên hội đồng';
    END IF;
    IF EXISTS (
      SELECT 1 FROM council_members cm_cur
      JOIN defense_sessions s_other ON s_other.reviewer_id = cm_cur.lecturer_id
      JOIN defense_councils c_other ON c_other.id = s_other.council_id
      WHERE cm_cur.council_id = NEW.id AND c_other.id <> NEW.id AND c_other.status <> 'CANCELLED'
        AND s_other.start_at < NEW.end_at AND s_other.end_at > NEW.start_at
    ) THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Khung giờ mới làm trùng lịch phản biện của thành viên hội đồng';
    END IF;
  END IF;
END$$

-- US4.3: Barem chấm điểm phải cùng đợt với đồ án và đang kích hoạt
CREATE TRIGGER trg_grades_bi BEFORE INSERT ON grades
FOR EACH ROW
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM thesis_projects p
    JOIN grade_rubrics r ON r.period_id = p.period_id
    WHERE p.id = NEW.project_id AND r.id = NEW.rubric_id AND r.is_active = 1
  ) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Barem không thuộc đợt đồ án này hoặc đã ngưng sử dụng';
  END IF;
END$$

CREATE TRIGGER trg_grades_bu BEFORE UPDATE ON grades
FOR EACH ROW
BEGIN
  IF NEW.project_id <> OLD.project_id OR NEW.rubric_id <> OLD.rubric_id THEN
    IF NOT EXISTS (
      SELECT 1 FROM thesis_projects p
      JOIN grade_rubrics r ON r.period_id = p.period_id
      WHERE p.id = NEW.project_id AND r.id = NEW.rubric_id AND r.is_active = 1
    ) THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Barem không thuộc đợt đồ án này hoặc đã ngưng sử dụng';
    END IF;
  END IF;
END$$

-- US4.3: Tiêu chí chấm phải thuộc barem của phiếu điểm và không vượt max_score
CREATE TRIGGER trg_grade_details_bi BEFORE INSERT ON grade_details
FOR EACH ROW
BEGIN
  DECLARE v_max DECIMAL(4,2);
  SELECT rc.max_score INTO v_max
  FROM grades g
  JOIN rubric_criteria rc ON rc.rubric_id = g.rubric_id
  WHERE g.id = NEW.grade_id AND rc.id = NEW.criterion_id;

  IF v_max IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Tiêu chí chấm không thuộc barem của phiếu điểm này';
  END IF;
  IF NEW.score > v_max THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Điểm tiêu chí vượt quá điểm tối đa của barem';
  END IF;
END$$

CREATE TRIGGER trg_grade_details_bu BEFORE UPDATE ON grade_details
FOR EACH ROW
BEGIN
  DECLARE v_max DECIMAL(4,2);
  IF NEW.grade_id <> OLD.grade_id OR NEW.criterion_id <> OLD.criterion_id OR NEW.score <> OLD.score THEN
    SELECT rc.max_score INTO v_max
    FROM grades g
    JOIN rubric_criteria rc ON rc.rubric_id = g.rubric_id
    WHERE g.id = NEW.grade_id AND rc.id = NEW.criterion_id;

    IF v_max IS NULL THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Tiêu chí chấm không thuộc barem của phiếu điểm này';
    END IF;
    IF NEW.score > v_max THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Điểm tiêu chí vượt quá điểm tối đa của barem';
    END IF;
  END IF;
END$$

DELIMITER ;
