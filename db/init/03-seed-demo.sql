-- =====================================================================
--  DỮ LIỆU DEMO (chỉ dùng cho dev/test) - xóa file này khỏi db/init khi deploy thật.
--  Mật khẩu của TẤT CẢ tài khoản demo: Password@123
--  Barem & ngày tháng bên dưới là dữ liệu mẫu, không phải quy định của khoa.
-- =====================================================================
SET NAMES utf8mb4;

INSERT INTO departments (id, code, name) VALUES
  (1, 'CS', 'Khoa Khoa học Máy tính'),
  (2, 'CE', 'Khoa Kỹ thuật Máy tính');

-- ---------- Tài khoản ----------
INSERT INTO users (id, email, password_hash, full_name, phone, must_change_password) VALUES
  (1,  'admin@demo.edu.vn',        '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Quản trị hệ thống',  NULL, 0),
  (2,  'an.tran@demo.edu.vn',      '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Trần Văn An',        '0900000002', 0),
  (3,  'binh.le@demo.edu.vn',      '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Lê Thị Bình',        '0900000003', 0),
  (4,  'cuong.pham@demo.edu.vn',   '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Phạm Quốc Cường',    '0900000004', 0),
  (5,  'dung.vu@demo.edu.vn',      '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Vũ Tiến Dũng',       '0900000005', 0),
  (6,  'em.hoang@demo.edu.vn',     '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Hoàng Minh Em',      '0900000006', 0),
  (7,  'ha.nguyen@demo.edu.vn',    '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Nguyễn Thu Hà',      '0900000007', 0),
  (8,  'sv01@sis.demo.edu.vn',     '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Nguyễn Minh Đức',    NULL, 0),
  (9,  'sv02@sis.demo.edu.vn',     '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Trần Thu Trang',     NULL, 0),
  (10, 'sv03@sis.demo.edu.vn',     '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Lê Hoàng Nam',       NULL, 0),
  (11, 'sv04@sis.demo.edu.vn',     '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Phạm Gia Huy',       NULL, 0);

-- 1 STUDENT, 2 LECTURER, 3 HEAD_OF_DEPT, 4 ACADEMIC_STAFF, 5 ADMIN
INSERT INTO user_roles (user_id, role_id) VALUES
  (1, 5),
  (2, 2), (2, 3),            -- Trần Văn An: giảng viên kiêm Chủ nhiệm bộ môn
  (3, 2), (4, 2), (5, 2), (6, 2),
  (7, 4),
  (8, 1), (9, 1), (10, 1), (11, 1);

INSERT INTO lecturer_profiles (user_id, lecturer_code, academic_title, expertise, department_id) VALUES
  (2, 'GV001', 'TS',  'Hệ thống thông tin',            1),
  (3, 'GV002', 'ThS', 'Công nghệ phần mềm',            1),
  (4, 'GV003', 'PGS', 'Trí tuệ nhân tạo, NLP',         1),
  (5, 'GV004', 'TS',  'Dữ liệu lớn, học máy',          1),
  (6, 'GV005', 'ThS', 'Công nghệ giáo dục',            1);

INSERT INTO student_profiles (user_id, student_code, class_name, cohort, department_id) VALUES
  (8,  '20226001', 'IT-E10 01', 'K67', 1),
  (9,  '20226002', 'IT-E10 01', 'K67', 1),
  (10, '20226003', 'IT-E10 02', 'K67', 1),
  (11, '20226004', 'IT-E10 02', 'K67', 1);

INSERT INTO user_import_batches (id, imported_by, file_name, total_rows, success_rows, error_rows, status, completed_at) VALUES
  (1, 1, 'danh_sach_sv_k67.xlsx', 5, 4, 1, 'COMPLETED', NOW());
INSERT INTO user_import_errors (batch_id, line_no, error_code, error_message, raw_data) VALUES
  (1, 4, 'DUPLICATE_EMAIL', 'Email sv02@sis.demo.edu.vn đã tồn tại',
   JSON_OBJECT('email', 'sv02@sis.demo.edu.vn', 'student_code', '20226099', 'full_name', 'Trần Thu Trang'));

-- ---------- Học kỳ & đợt đồ án ----------
INSERT INTO semesters (id, code, name, start_date, end_date, is_current) VALUES
  (1, '20252', 'Học kỳ 2025.2', '2026-02-02', '2026-06-14', 0),
  (2, '20261', 'Học kỳ 2026.1', '2026-08-24', '2027-01-10', 1);

INSERT INTO thesis_periods (id, semester_id, name, description) VALUES
  (1, 1, 'Đợt đồ án tốt nghiệp HK 2025.2', 'Đợt đã kết thúc - dùng để xem đề tài/đồ án cũ'),
  (2, 2, 'Đợt đồ án tốt nghiệp HK 2026.1', 'Đợt hiện tại');

INSERT INTO period_milestones (period_id, type, name, start_at, end_at) VALUES
  (2, 'TOPIC_PROPOSAL',     'GV đề xuất đề tài',          '2026-09-07 00:00:00', '2026-09-20 23:59:59'),
  (2, 'TOPIC_REGISTRATION', 'Sinh viên đăng ký đề tài',   '2026-09-21 00:00:00', '2026-10-04 23:59:59'),
  (2, 'REPORT_SUBMISSION',  'Nộp báo cáo cuối kỳ',        '2026-12-28 00:00:00', '2027-01-03 23:59:59'),
  (2, 'DEFENSE',            'Bảo vệ trước hội đồng',      '2027-01-05 00:00:00', '2027-01-09 23:59:59');

-- ---------- Đề tài ----------
INSERT INTO topics (id, period_id, department_id, lecturer_id, title, description, required_skills, max_students, status) VALUES
  (1, 1, 1, 3, 'Hệ thống gợi ý môn học cho sinh viên', 'Đề tài của đợt trước (dữ liệu lịch sử).', 'Python, SQL', 2, 'CLOSED'),
  (2, 2, 1, 3, 'Hệ thống quản lý và theo dõi đồ án tốt nghiệp', 'Xây dựng web app đăng ký đề tài, theo dõi tiến độ và tổ chức hội đồng bảo vệ.', 'Java/Node.js, MySQL, React', 2, 'APPROVED'),
  (3, 2, 1, 4, 'Phát hiện tin giả bằng mô hình ngôn ngữ', 'Fine-tune mô hình transformer cho bài toán phân loại tin giả tiếng Việt.', 'Python, PyTorch, NLP', 1, 'APPROVED'),
  (4, 2, 1, 5, 'Chatbot hỗ trợ tư vấn tuyển sinh', 'Chatbot RAG trả lời câu hỏi tuyển sinh.', 'Python, LLM API', 2, 'PENDING_APPROVAL'),
  (5, 2, 1, 6, 'Nền tảng học tập thích ứng', 'Gợi ý lộ trình học theo năng lực người học.', 'Python, Web', 1, 'REVISION_REQUESTED');

INSERT INTO topic_reviews (topic_id, reviewer_id, decision, note) VALUES
  (2, 2, 'APPROVED', NULL),
  (3, 2, 'APPROVED', NULL),
  (5, 2, 'REVISION_REQUESTED', 'Cần làm rõ phạm vi và tiêu chí đánh giá của đề tài');

-- Đề tài 2 (tối đa 2 SV) đã đủ người -> thử đăng ký tiếp sẽ bị trigger chặn
INSERT INTO topic_registrations (topic_id, student_id, status, decided_by, decided_at, message) VALUES
  (2, 8,  'APPROVED', 3, '2026-10-05 09:00:00', 'Em muốn làm đề tài này cùng nhóm'),
  (2, 9,  'APPROVED', 3, '2026-10-05 09:05:00', NULL),
  (3, 10, 'PENDING',  NULL, NULL, 'Em quan tâm NLP và đã làm project phát hiện tin giả');

-- ---------- Đồ án (nhóm) ----------
INSERT INTO thesis_projects (id, topic_id, period_id, advisor_id, status) VALUES (1, 2, 2, 3, 'IN_PROGRESS');
INSERT INTO thesis_project_members (project_id, student_id, period_id) VALUES (1, 8, 2), (1, 9, 2);

-- ---------- Tiến độ ----------
INSERT INTO project_milestones (id, project_id, title, description, milestone_type, due_date, sort_order, created_by) VALUES
  (1, 1, 'Tuần 6: Đặc tả yêu cầu & thiết kế CSDL',        'Nộp đặc tả và ERD',                     'WEEKLY',  '2026-11-08', 1, 3),
  (2, 1, 'Tuần 8: Đăng nhập & phân quyền',                'Hoàn thành chức năng đăng nhập JWT',    'WEEKLY',  '2026-11-22', 2, 3),
  (3, 1, 'Báo cáo tháng 12: Hoàn thiện chức năng đề tài', 'Tổng kết tiến độ cuối tháng',           'MONTHLY', '2026-12-20', 3, 3);

INSERT INTO tasks (project_id, milestone_id, title, description, priority, deadline, status, assignee_id, created_by, completed_at) VALUES
  (1, 1, 'Vẽ ERD và script tạo CSDL',                'Đủ cho toàn bộ chức năng Sprint 1', 'HIGH',   '2026-11-08 23:59:00', 'DONE',        8, 3, '2026-11-07 20:30:00'),
  (1, 2, 'Cài đặt đăng nhập JWT + khóa tài khoản',   'Sai mật khẩu 3 lần khóa 15 phút',   'MEDIUM', '2026-11-22 23:59:00', 'IN_PROGRESS', 9, 3, NULL);

INSERT INTO progress_reports (id, project_id, milestone_id, report_type, version_no, submitted_by, title, content, status, feedback, reviewed_by, reviewed_at) VALUES
  (1, 1, 1, 'PROGRESS', 1, 8, 'Báo cáo tiến độ tuần 6', 'Đã hoàn thành đặc tả yêu cầu và ERD.', 'APPROVED', 'ERD ổn, bổ sung thêm ràng buộc cho bảng đăng ký.', 3, '2026-11-09 10:00:00');

INSERT INTO report_attachments (report_id, kind, file_name, storage_path, mime_type, file_size_bytes, url) VALUES
  (1, 'FILE', 'bao_cao_tuan6.pdf', 'uploads/2026/11/bao_cao_tuan6.pdf', 'application/pdf', 2411724, NULL),
  (1, 'LINK', NULL, NULL, NULL, NULL, 'https://github.com/example-team/thesis-system');

-- ---------- Phòng & lịch họp ----------
INSERT INTO rooms (id, code, building, name, capacity) VALUES
  (1, 'D6-101', 'D6', 'Phòng D6-101', 40),
  (2, 'D9-301', 'D9', 'Phòng D9-301', 30);

INSERT INTO meeting_slots (lecturer_id, start_at, end_at, mode, meeting_link, room_id, agenda, status, project_id, booked_by, booked_at) VALUES
  (3, '2026-11-13 14:00:00', '2026-11-13 14:30:00', 'ONLINE',  'https://meet.google.com/abc-defg-hij', NULL, 'Báo cáo tiến độ tuần 8', 'BOOKED', 1, 8, '2026-11-10 09:12:00'),
  (3, '2026-11-13 14:30:00', '2026-11-13 15:00:00', 'ONLINE',  'https://meet.google.com/abc-defg-hij', NULL, NULL, 'AVAILABLE', NULL, NULL, NULL),
  (3, '2026-11-13 15:00:00', '2026-11-13 15:30:00', 'OFFLINE', NULL, 1, NULL, 'AVAILABLE', NULL, NULL, NULL);

-- ---------- Hội đồng bảo vệ ----------
INSERT INTO defense_councils (id, period_id, code, name, room_id, start_at, end_at, status, created_by) VALUES
  (1, 2, 'HD01', 'Hội đồng bảo vệ số 01', 1, '2027-01-06 08:00:00', '2027-01-06 11:30:00', 'DRAFT', 7);
INSERT INTO council_members (council_id, lecturer_id, role) VALUES (1, 2, 'CHAIR'), (1, 4, 'SECRETARY'), (1, 6, 'MEMBER');
INSERT INTO defense_sessions (council_id, project_id, reviewer_id, order_no, start_at, end_at) VALUES
  (1, 1, 5, 1, '2027-01-06 08:00:00', '2027-01-06 08:45:00');

-- ---------- Barem & điểm (barem MẪU) ----------
INSERT INTO grade_rubrics (id, period_id, grader_role, name, weight) VALUES
  (1, 2, 'ADVISOR',  'Barem GV hướng dẫn (mẫu)', 1.00),
  (2, 2, 'REVIEWER', 'Barem GV phản biện (mẫu)', 1.00),
  (3, 2, 'COUNCIL',  'Barem Hội đồng (mẫu)',     1.00);
INSERT INTO rubric_criteria (id, rubric_id, name, max_score, sort_order) VALUES
  (1, 1, 'Thái độ và tiến độ làm việc', 2.00, 1),
  (2, 1, 'Nội dung chuyên môn',         4.00, 2),
  (3, 1, 'Kết quả sản phẩm',            3.00, 3),
  (4, 1, 'Báo cáo và trình bày',        1.00, 4),
  (5, 2, 'Tính cấp thiết và phù hợp của đề tài', 2.00, 1),
  (6, 2, 'Chất lượng nội dung và giải pháp',     5.00, 2),
  (7, 2, 'Hình thức báo cáo',                    3.00, 3),
  (8, 3, 'Trình bày và thuyết minh',    3.00, 1),
  (9, 3, 'Trả lời câu hỏi',             4.00, 2),
  (10,3, 'Kết quả và ý nghĩa thực tiễn',3.00, 3);

INSERT INTO grades (id, project_id, student_id, rubric_id, grader_role, grader_id, total_score, comment, status, submitted_at) VALUES
  (1, 1, 8, 1, 'ADVISOR',  3, 8.50, 'Làm việc chủ động, tiến độ đều.',            'SUBMITTED', NOW()),
  (2, 1, 8, 2, 'REVIEWER', 5, 7.00, 'Giải pháp hợp lý, cần bổ sung đánh giá thực nghiệm.', 'SUBMITTED', NOW());
INSERT INTO grade_details (grade_id, criterion_id, score) VALUES
  (1, 1, 1.80), (1, 2, 3.50), (1, 3, 2.40), (1, 4, 0.80),
  (2, 5, 1.50), (2, 6, 3.50), (2, 7, 2.00);

-- ---------- Thông báo ----------
INSERT INTO notifications (user_id, type, title, body, ref_type, ref_id) VALUES
  (9, 'TASK_ASSIGNED',  'Bạn được giao task mới', 'Cài đặt đăng nhập JWT + khóa tài khoản - hạn 22/11/2026', 'TASK', 2),
  (3, 'MEETING_BOOKED', 'Sinh viên đã đặt lịch họp', 'Nguyễn Minh Đức đặt slot 13/11/2026 14:00-14:30', 'MEETING_SLOT', 1);
