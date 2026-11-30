-- =====================================================================
--  DỮ LIỆU DEMO (dùng cho dev/test)
--  Mật khẩu của TẤT CẢ tài khoản demo: Password@123
-- =====================================================================
SET NAMES utf8mb4;

INSERT INTO departments (id, code, name) VALUES
  (1, 'CS', 'Khoa Khoa học Máy tính'),
  (2, 'CE', 'Khoa Kỹ thuật Máy tính');

-- ---------- Tài khoản (1..11 giữ nguyên, 12..17 bổ sung) ----------
INSERT INTO users (id, email, password_hash, full_name, phone, status, failed_login_count, locked_until, must_change_password) VALUES
  (1,  'admin@demo.edu.vn',      '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Quản trị hệ thống', NULL,         'ACTIVE',   0, NULL, 0),
  (2,  'an.tran@demo.edu.vn',    '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Trần Văn An',       '0900000002', 'ACTIVE',   0, NULL, 0),
  (3,  'binh.le@demo.edu.vn',    '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Lê Thị Bình',       '0900000003', 'ACTIVE',   0, NULL, 0),
  (4,  'cuong.pham@demo.edu.vn', '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Phạm Quốc Cường',   '0900000004', 'ACTIVE',   0, NULL, 0),
  (5,  'dung.vu@demo.edu.vn',    '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Vũ Tiến Dũng',      '0900000005', 'ACTIVE',   0, NULL, 0),
  (6,  'em.hoang@demo.edu.vn',   '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Hoàng Minh Em',     '0900000006', 'ACTIVE',   0, NULL, 0),
  (7,  'ha.nguyen@demo.edu.vn',  '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Nguyễn Thu Hà',     '0900000007', 'ACTIVE',   0, NULL, 0),
  (8,  'sv01@sis.demo.edu.vn',   '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Nguyễn Minh Đức',   '0911000001', 'ACTIVE',   0, NULL, 0),
  (9,  'sv02@sis.demo.edu.vn',   '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Trần Thu Trang',    '0911000002', 'ACTIVE',   0, NULL, 0),
  (10, 'sv03@sis.demo.edu.vn',   '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Lê Hoàng Nam',      '0911000003', 'ACTIVE',   0, NULL, 0),
  (11, 'sv04@sis.demo.edu.vn',   '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Phạm Gia Huy',      NULL,         'ACTIVE',   0, NULL, 0),
  (12, 'minh.do@demo.edu.vn',    '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Đỗ Quang Minh',     '0900000012', 'ACTIVE',   0, NULL, 0),
  (13, 'tung.bui@demo.edu.vn',   '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Bùi Thanh Tùng',    '0900000013', 'ACTIVE',   0, NULL, 0),
  (14, 'sv05@sis.demo.edu.vn',   '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Vũ Ngọc Anh',       '0911000005', 'ACTIVE',   0, NULL, 0),
  (15, 'sv06@sis.demo.edu.vn',   '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Ngô Đức Mạnh',      '0911000006', 'ACTIVE',   0, NULL, 0),
  (16, 'sv07@sis.demo.edu.vn',   '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Đặng Phương Thảo',  NULL,         'ACTIVE',   0, NULL, 1), -- Bắt buộc đổi mật khẩu lần đầu
  (17, 'sv08@sis.demo.edu.vn',   '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Hoàng Văn Kiên',    NULL,         'ACTIVE',   3, DATE_ADD(NOW(), INTERVAL 15 MINUTE), 0); -- Đang bị khóa 15p

-- 1 STUDENT, 2 LECTURER, 3 HEAD_OF_DEPT, 4 ACADEMIC_STAFF, 5 ADMIN
INSERT INTO user_roles (user_id, role_id) VALUES
  (1, 5),
  (2, 2), (2, 3),            -- Trần Văn An: GV kiêm Chủ nhiệm BM Khoa CS
  (3, 2), (4, 2), (5, 2), (6, 2),
  (7, 4),
  (8, 1), (9, 1), (10, 1), (11, 1),
  (12, 2), (12, 3),          -- Đỗ Quang Minh: GV kiêm Chủ nhiệm BM Khoa CE
  (13, 2),
  (14, 1), (15, 1), (16, 1), (17, 1);

INSERT INTO lecturer_profiles (user_id, lecturer_code, academic_title, expertise, department_id) VALUES
  (2,  'GV001', 'TS',  'Hệ thống thông tin',            1),
  (3,  'GV002', 'ThS', 'Công nghệ phần mềm',            1),
  (4,  'GV003', 'PGS', 'Trí tuệ nhân tạo, NLP',         1),
  (5,  'GV004', 'TS',  'Dữ liệu lớn, học máy',          1),
  (6,  'GV005', 'ThS', 'Công nghệ giáo dục',            1),
  (12, 'GV006', 'PGS', 'Hệ thống nhúng & IoT',          2),
  (13, 'GV007', 'TS',  'Mạng máy tính & An toàn thông tin', 2);

INSERT INTO student_profiles (user_id, student_code, class_name, cohort, department_id) VALUES
  (8,  '20226001', 'IT-E10 01', 'K67', 1),
  (9,  '20226002', 'IT-E10 01', 'K67', 1),
  (10, '20226003', 'IT-E10 02', 'K67', 1),
  (11, '20226004', 'IT-E10 02', 'K67', 1),
  (14, '20226005', 'IT-E10 01', 'K67', 1),
  (15, '20226006', 'CE-01',     'K67', 2),
  (16, '20226007', 'CE-01',     'K67', 2),
  (17, '20226008', 'IT-E10 02', 'K67', 1);

INSERT INTO user_import_batches (id, imported_by, file_name, total_rows, success_rows, error_rows) VALUES
  (1, 1, 'danh_sach_sv_k67.xlsx', 9, 8, 1);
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
  (2, 'TOPIC_PROPOSAL',     'GV đề xuất đề tài',        '2026-09-07 00:00:00', '2026-09-20 23:59:59'),
  (2, 'TOPIC_REGISTRATION', 'Sinh viên đăng ký đề tài', '2026-09-21 00:00:00', '2026-10-04 23:59:59'),
  (2, 'REPORT_SUBMISSION',  'Nộp báo cáo cuối kỳ',      '2026-12-28 00:00:00', '2027-01-03 23:59:59'),
  (2, 'DEFENSE',            'Bảo vệ trước hội đồng',    '2027-01-05 00:00:00', '2027-01-09 23:59:59');

-- ---------- Đề tài (đủ mọi trạng thái + 2 khoa) ----------
INSERT INTO topics (id, period_id, department_id, lecturer_id, title, description, required_skills, max_students, status) VALUES
  (1, 1, 1, 3,  'Hệ thống gợi ý môn học cho sinh viên', 'Đề tài của đợt trước (dữ liệu lịch sử).', 'Python, SQL', 2, 'CLOSED'),
  (2, 2, 1, 3,  'Hệ thống quản lý và theo dõi đồ án tốt nghiệp', 'Xây dựng web app đăng ký đề tài, theo dõi tiến độ và tổ chức hội đồng bảo vệ.', 'Node.js, MySQL, React', 2, 'APPROVED'),
  (3, 2, 1, 4,  'Phát hiện tin giả bằng mô hình ngôn ngữ', 'Fine-tune mô hình transformer cho bài toán phân loại tin giả tiếng Việt.', 'Python, PyTorch, NLP', 1, 'APPROVED'),
  (4, 2, 1, 5,  'Chatbot hỗ trợ tư vấn tuyển sinh', 'Chatbot RAG trả lời câu hỏi tuyển sinh theo văn bản quy chế.', 'Python, LLM API, Vector DB', 2, 'PENDING_APPROVAL'),
  (5, 2, 1, 6,  'Nền tảng học tập thích ứng', 'Gợi ý lộ trình học theo năng lực người học.', 'Python, Web', 1, 'REVISION_REQUESTED'),
  (6, 2, 1, 5,  'Ứng dụng điểm danh bằng nhận diện khuôn mặt', 'Nhận diện khuôn mặt qua camera lớp học.', 'Python, OpenCV', 1, 'REJECTED'),
  (7, 2, 2, 13, 'Hệ thống giám sát bất thường lưu lượng mạng IoT', 'Phát hiện tấn công DDoS trên thiết bị biên bằng học máy.', 'C++, Python, Networking', 2, 'APPROVED'),
  (8, 2, 2, 12, 'Thiết kế nút cảm biến chất lượng không khí thông minh', 'Thu thập dữ liệu bụi mịn và truyền qua LoRaWAN.', 'C, Embedded, MQTT', 1, 'APPROVED');

INSERT INTO topic_reviews (topic_id, reviewer_id, decision, note) VALUES
  (2, 2,  'APPROVED', NULL),
  (3, 2,  'APPROVED', NULL),
  (5, 2,  'REVISION_REQUESTED', 'Cần làm rõ phạm vi và tiêu chí đánh giá của đề tài'),
  (6, 2,  'REJECTED', 'Nội dung trùng lặp với đề tài đã triển khai ở học kỳ trước'),
  (7, 12, 'APPROVED', 'Đề tài có tính ứng dụng thực tế cao'),
  (8, 12, 'APPROVED', NULL);

-- ---------- Đăng ký đề tài (test đủ NV 1-2-3, APPROVED, PENDING, REJECTED, CANCELLED) ----------
-- Lưu ý: đơn REJECTED trên đề tài 2 đặt trước đơn APPROVED thứ 2 để không vướng trigger đếm slot khi INSERT
INSERT INTO topic_registrations (topic_id, student_id, preference_rank, status, decided_by, decision_note, decided_at, message) VALUES
  (2, 8,  1, 'APPROVED', 3,  NULL, '2026-10-05 09:00:00', 'Em muốn làm đề tài này cùng nhóm'),
  (2, 14, 2, 'REJECTED', 3,  'Đề tài đã ưu tiên nhóm đăng ký nguyện vọng 1', '2026-10-05 09:04:00', 'Em xin đăng ký dự phòng NV2'),
  (2, 9,  1, 'APPROVED', 3,  NULL, '2026-10-05 09:05:00', 'Em cùng nhóm với bạn Đức'),
  (7, 15, 1, 'APPROVED', 13, NULL, '2026-10-05 10:00:00', 'Em có nền tảng về mạng và Linux'),
  (3, 10, 1, 'PENDING',  NULL, NULL, NULL, 'Em quan tâm NLP và đã làm project phát hiện tin giả'),
  (8, 10, 2, 'PENDING',  NULL, NULL, NULL, 'Nguyện vọng 2 của em nếu không trúng đề tài NLP'),
  (3, 11, 1, 'PENDING',  NULL, NULL, NULL, 'Em muốn tìm hiểu sâu về mô hình ngôn ngữ lớn'),
  (8, 16, 1, 'CANCELLED', NULL, NULL, NULL, 'Em xin rút đăng ký để chuyển sang đề tài khác');

-- ---------- Đồ án (nhóm) ----------
INSERT INTO thesis_projects (id, topic_id, period_id, advisor_id, status) VALUES
  (1, 2, 2, 3,  'ELIGIBLE_FOR_DEFENSE'), -- Nhóm CS đã đủ điều kiện bảo vệ
  (2, 7, 2, 13, 'IN_PROGRESS'),          -- Nhóm CE đang thực hiện
  (3, 1, 1, 3,  'DEFENDED');             -- Đồ án kỳ cũ (dữ liệu lịch sử)

INSERT INTO thesis_project_members (project_id, student_id, period_id) VALUES
  (1, 8,  2),
  (1, 9,  2),
  (2, 15, 2),
  (3, 14, 1);

-- ---------- Tiến độ: Cột mốc, Task, Báo cáo & Đính kèm ----------
INSERT INTO project_milestones (id, project_id, title, description, milestone_type, due_date, sort_order, created_by) VALUES
  (1, 1, 'Tuần 6: Đặc tả yêu cầu & thiết kế CSDL',        'Nộp đặc tả và ERD',                  'WEEKLY',  '2026-11-08', 1, 3),
  (2, 1, 'Tuần 8: Đăng nhập & phân quyền',                'Hoàn thành chức năng đăng nhập JWT', 'WEEKLY',  '2026-11-22', 2, 3),
  (3, 1, 'Báo cáo tháng 12: Hoàn thiện chức năng đề tài', 'Tổng kết tiến độ cuối tháng',        'MONTHLY', '2026-12-20', 3, 3),
  (4, 2, 'Tuần 7: Thu thập tập dữ liệu lưu lượng mạng',   'Chuẩn hóa dữ liệu CIC-IDS',          'WEEKLY',  '2026-11-15', 1, 13);

INSERT INTO tasks (project_id, milestone_id, title, description, priority, deadline, status, assignee_id, created_by, completed_at) VALUES
  (1, 1, 'Vẽ ERD và script tạo CSDL',              'Đủ cho toàn bộ chức năng Sprint 1', 'HIGH',   '2026-11-08 23:59:00', 'DONE',        8,    3,  '2026-11-07 20:30:00'),
  (1, 2, 'Cài đặt đăng nhập JWT + khóa tài khoản', 'Sai mật khẩu 3 lần khóa 15 phút',   'MEDIUM', '2026-11-22 23:59:00', 'DONE',        9,    3,  '2026-11-21 18:00:00'),
  (1, 3, 'Tích hợp luồng chấm điểm hội đồng',      'Cả nhóm cùng kiểm thử end-to-end',   'HIGH',   '2026-12-18 23:59:00', 'IN_PROGRESS', NULL, 3,  NULL), -- Task giao cả nhóm
  (2, 4, 'Tiền xử lý gói tin PCAP',                'Lọc nhiễu và trích xuất đặc trưng', 'HIGH',   '2026-11-15 23:59:00', 'IN_PROGRESS', 15,   13, NULL); -- Task quá hạn (deadline < NOW())

INSERT INTO progress_reports (id, project_id, milestone_id, report_type, version_no, submitted_by, title, content, status, feedback, reviewed_by, reviewed_at) VALUES
  (1, 1, 1,    'PROGRESS', 1, 8,  'Báo cáo tiến độ tuần 6', 'Đã hoàn thành đặc tả yêu cầu và ERD.', 'APPROVED',           'ERD ổn, bổ sung thêm ràng buộc cho bảng đăng ký.', 3, '2026-11-09 10:00:00'),
  (2, 1, 2,    'PROGRESS', 1, 9,  'Báo cáo tiến độ tuần 8 (v1)', 'Hoàn thành API đăng nhập.', 'REVISION_REQUESTED', 'Cần bổ sung cơ chế khóa tài khoản 15 phút khi sai 3 lần.', 3, '2026-11-20 14:00:00'),
  (3, 1, 2,    'PROGRESS', 2, 9,  'Báo cáo tiến độ tuần 8 (v2)', 'Đã bổ sung khóa tài khoản và unit test.', 'APPROVED',        'Đạt yêu cầu.', 3, '2026-11-22 09:30:00'),
  (4, 1, NULL, 'FINAL',    1, 8,  'Báo cáo tổng kết đồ án tốt nghiệp', 'Toàn văn báo cáo và source code.', 'APPROVED',      'Đủ điều kiện ra bảo vệ trước hội đồng.', 3, '2026-12-24 16:00:00'),
  (5, 2, 4,    'PROGRESS', 1, 15, 'Báo cáo tuần 7: Tiền xử lý dữ liệu', 'Đã tải và làm sạch 60% dữ liệu.', 'SUBMITTED',     NULL, NULL, NULL);

INSERT INTO report_attachments (report_id, kind, file_name, storage_path, mime_type, file_size_bytes, url) VALUES
  (1, 'FILE', 'bao_cao_tuan6.pdf',       'uploads/2026/11/bao_cao_tuan6.pdf',       'application/pdf', 2411724, NULL),
  (1, 'LINK', NULL, NULL, NULL, NULL, 'https://github.com/example-team/thesis-system'),
  (3, 'FILE', 'bao_cao_tuan8_v2.docx',   'uploads/2026/11/bao_cao_tuan8_v2.docx',   'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 1845200, NULL),
  (4, 'FILE', 'bao_cao_tot_nghiep.pdf',  'uploads/2026/12/bao_cao_tot_nghiep.pdf',  'application/pdf', 8540120, NULL),
  (5, 'LINK', NULL, NULL, NULL, NULL, 'https://github.com/example-ce/iot-ids-pipeline');

-- ---------- Phòng & lịch họp ----------
INSERT INTO rooms (id, code, building, name, capacity) VALUES
  (1, 'D6-101', 'D6', 'Phòng D6-101', 40),
  (2, 'D9-301', 'D9', 'Phòng D9-301', 30),
  (3, 'B1-204', 'B1', 'Phòng Lab B1-204', 25);

INSERT INTO meeting_slots (lecturer_id, start_at, end_at, mode, meeting_link, room_id, agenda, status, project_id, booked_by, booked_at) VALUES
  (3,  '2026-11-13 14:00:00', '2026-11-13 14:30:00', 'ONLINE',  'https://meet.google.com/abc-defg-hij', NULL, 'Báo cáo tiến độ tuần 8', 'BOOKED',    1, 8,  '2026-11-10 09:12:00'),
  (3,  '2026-11-13 14:30:00', '2026-11-13 15:00:00', 'ONLINE',  'https://meet.google.com/abc-defg-hij', NULL, NULL,                    'AVAILABLE', NULL, NULL, NULL),
  (3,  '2026-11-13 15:00:00', '2026-11-13 15:30:00', 'OFFLINE', NULL, 1,                                     NULL,                    'AVAILABLE', NULL, NULL, NULL),
  (13, '2026-11-18 09:00:00', '2026-11-18 09:30:00', 'OFFLINE', NULL, 3, 'Review pipeline trích xuất đặc trưng', 'BOOKED',  2, 15, '2026-11-16 20:05:00'),
  (13, '2026-11-18 09:30:00', '2026-11-18 10:00:00', 'ONLINE',  'https://meet.google.com/xyz-uvwx-123', NULL, NULL,                    'CANCELLED', NULL, NULL, NULL);

-- ---------- Hội đồng bảo vệ (1 hội đồng APPROVED, 1 hội đồng DRAFT) ----------
INSERT INTO defense_councils (id, period_id, code, name, room_id, start_at, end_at, status, created_by, approved_by, approved_at) VALUES
  (1, 2, 'HD01', 'Hội đồng bảo vệ Khoa học Máy tính 01', 1, '2027-01-06 08:00:00', '2027-01-06 11:30:00', 'APPROVED', 7, 2, '2026-12-25 10:00:00'),
  (2, 2, 'HD02', 'Hội đồng bảo vệ Kỹ thuật Máy tính 01', 2, '2027-01-07 08:00:00', '2027-01-07 11:30:00', 'DRAFT',    7, NULL, NULL);

INSERT INTO council_members (council_id, lecturer_id, role) VALUES
  (1, 2,  'CHAIR'),
  (1, 4,  'SECRETARY'),
  (1, 6,  'MEMBER'),
  (2, 12, 'CHAIR'),
  (2, 13, 'SECRETARY'),
  (2, 5,  'MEMBER');

INSERT INTO defense_sessions (council_id, project_id, reviewer_id, order_no, start_at, end_at) VALUES
  (1, 1, 5, 1, '2027-01-06 08:00:00', '2027-01-06 08:45:00');

-- ---------- Barem & điểm (tỷ lệ trọng số 1 : 1 : 2) ----------
INSERT INTO grade_rubrics (id, period_id, grader_role, name, weight) VALUES
  (1, 2, 'ADVISOR',  'Barem GV hướng dẫn (HK 2026.1)', 1.00),
  (2, 2, 'REVIEWER', 'Barem GV phản biện (HK 2026.1)', 1.00),
  (3, 2, 'COUNCIL',  'Barem Hội đồng (HK 2026.1)',     2.00);

INSERT INTO rubric_criteria (id, rubric_id, name, max_score, sort_order) VALUES
  (1,  1, 'Thái độ và tiến độ làm việc',           2.00, 1),
  (2,  1, 'Nội dung chuyên môn',                   4.00, 2),
  (3,  1, 'Kết quả sản phẩm',                      3.00, 3),
  (4,  1, 'Báo cáo và trình bày',                  1.00, 4),
  (5,  2, 'Tính cấp thiết và phù hợp của đề tài',  2.00, 1),
  (6,  2, 'Chất lượng nội dung và giải pháp',      5.00, 2),
  (7,  2, 'Hình thức báo cáo',                     3.00, 3),
  (8,  3, 'Trình bày và thuyết minh',              3.00, 1),
  (9,  3, 'Trả lời câu hỏi',                       4.00, 2),
  (10, 3, 'Kết quả và ý nghĩa thực tiễn',          3.00, 3);

-- SV 8 có đủ 3 đầu điểm (HĐ có 2 người chấm để test tính trung bình); SV 9 có điểm nháp (DRAFT)
INSERT INTO grades (id, project_id, student_id, rubric_id, grader_role, grader_id, total_score, comment, status, submitted_at, approved_by, approved_at) VALUES
  (1, 1, 8, 1, 'ADVISOR',  3, 8.50, 'Làm việc chủ động, tiến độ đều.',                 'APPROVED',  '2026-12-26 09:00:00', 2, '2026-12-27 08:00:00'),
  (2, 1, 8, 2, 'REVIEWER', 5, 7.00, 'Giải pháp hợp lý, cần bổ sung đánh giá thực nghiệm.', 'APPROVED', '2026-12-28 14:00:00', 2, '2026-12-29 08:00:00'),
  (3, 1, 8, 3, 'COUNCIL',  2, 8.20, 'Trình bày mạch lạc, trả lời tốt câu hỏi hội đồng.', 'SUBMITTED', '2027-01-06 08:50:00', NULL, NULL),
  (4, 1, 8, 3, 'COUNCIL',  4, 8.00, 'Hệ thống hoàn thiện tốt, CSDL chặt chẽ.',           'SUBMITTED', '2027-01-06 08:52:00', NULL, NULL),
  (5, 1, 9, 1, 'ADVISOR',  3, 8.00, 'Hoàn thành tốt phần xác thực và phân quyền.',      'SUBMITTED', '2026-12-26 09:05:00', NULL, NULL),
  (6, 1, 9, 2, 'REVIEWER', 5, 7.50, 'Đang lưu nháp nhận xét phản biện.',                 'DRAFT',     NULL, NULL, NULL);

INSERT INTO grade_details (grade_id, criterion_id, score) VALUES
  (1, 1, 1.80), (1, 2, 3.50), (1, 3, 2.40), (1, 4, 0.80),
  (2, 5, 1.50), (2, 6, 3.50), (2, 7, 2.00),
  (3, 8, 2.50), (3, 9, 3.20), (3, 10, 2.50),
  (4, 8, 2.40), (4, 9, 3.20), (4, 10, 2.40),
  (5, 1, 1.70), (5, 2, 3.30), (5, 3, 2.20), (5, 4, 0.80),
  (6, 5, 1.60), (6, 6, 3.80), (6, 7, 2.10);

-- ---------- Thông báo ----------
INSERT INTO notifications (user_id, type, title, body, ref_type, ref_id, is_read) VALUES
  (9,  'TASK_ASSIGNED',     'Bạn được giao task mới',       'Cài đặt đăng nhập JWT + khóa tài khoản - hạn 22/11/2026', 'TASK', 2, 1),
  (3,  'MEETING_BOOKED',    'Sinh viên đã đặt lịch họp',    'Nguyễn Minh Đức đặt slot 13/11/2026 14:00-14:30',           'MEETING_SLOT', 1, 1),
  (8,  'DEFENSE_SCHEDULED', 'Lịch bảo vệ chính thức',       'Nhóm bạn bảo vệ tại Hội đồng HD01 (Phòng D6-101) lúc 08:00 ngày 06/01/2027', 'DEFENSE_SESSION', 1, 0),
  (9,  'DEFENSE_SCHEDULED', 'Lịch bảo vệ chính thức',       'Nhóm bạn bảo vệ tại Hội đồng HD01 (Phòng D6-101) lúc 08:00 ngày 06/01/2027', 'DEFENSE_SESSION', 1, 0),
  (15, 'TASK_ASSIGNED',     'Bạn được giao task mới',       'Tiền xử lý gói tin PCAP - hạn 15/11/2026',                 'TASK', 4, 0);