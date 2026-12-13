-- =====================================================================
--  DỮ LIỆU DEMO (dùng cho dev/test)
--  Mật khẩu của TẤT CẢ tài khoản demo: Password@123
--
--  Quy ước email:
--    Giảng viên: <tên>.<chữ cái đầu họ + tên đệm>@demo.edu.vn          vd duc.tv@demo.edu.vn
--    Sinh viên:  <tên>.<chữ cái đầu họ + tên đệm><6 số cuối MSSV>@sis.demo.edu.vn
--                                                                       vd duc.nm224012@sis.demo.edu.vn
--  MSSV: 2022xxxx / 2023xxxx, xxxx trong khoảng 4000–5500.
--  Đề tài lấy theo trang "Định hướng đề tài" của 7 giảng viên (tóm tắt lại cho demo).
--
--  Đợt hiện tại (HK 2026.1): mốc đề xuất 23/11–05/12/2026 (đã đóng),
--  mốc đăng ký 06/12–20/12/2026 (đang mở). Sprint 2 không cho hai mốc chồng nhau;
--  muốn demo giảng viên tạo đề tài mới, giáo vụ dời mốc ở trang "Học kỳ & đợt đồ án".
-- =====================================================================
SET NAMES utf8mb4;

-- Đơn vị là BỘ MÔN (Chủ nhiệm bộ môn quản lý). Tên demo, giữ mã CS / CE để không ảnh hưởng chỗ khác.
INSERT INTO departments (id, code, name) VALUES
  (1, 'CS', 'Bộ môn An ninh mạng'),
  (2, 'CE', 'Bộ môn Hệ thống nhúng');

-- ---------- Tài khoản ----------
-- Giữ nguyên id 1..17 (dữ liệu tiến độ / hội đồng / điểm bên dưới tham chiếu theo id), thêm sinh viên 18..29.
INSERT INTO users (id, email, password_hash, full_name, phone, status, failed_login_count, locked_until, must_change_password) VALUES
  (1,  'admin@demo.edu.vn',                '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Quản trị hệ thống',     NULL,         'ACTIVE', 0, NULL, 0),
  (2,  'duc.tv@demo.edu.vn',               '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Trần Vĩnh Đức',         '0900000002', 'ACTIVE', 0, NULL, 0),
  (3,  'thanh.nt@demo.edu.vn',             '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Nguyễn Tiến Thành',     '0900000003', 'ACTIVE', 0, NULL, 0),
  (4,  'trung.tt@demo.edu.vn',             '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Trịnh Thành Trung',     '0900000004', 'ACTIVE', 0, NULL, 0),
  (5,  'oanh.nt@demo.edu.vn',              '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Nguyễn Thị Oanh',       '0900000005', 'ACTIVE', 0, NULL, 0),
  (6,  'lan.nth@demo.edu.vn',              '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Nguyễn Thị Hoàng Lan',  '0900000006', 'ACTIVE', 0, NULL, 0),
  (7,  'ha.nguyen@demo.edu.vn',            '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Nguyễn Thu Hà',         '0900000007', 'ACTIVE', 0, NULL, 0),
  (8,  'duc.nm224012@sis.demo.edu.vn',     '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Nguyễn Minh Đức',       '0911000001', 'ACTIVE', 0, NULL, 0),
  (9,  'trang.tt224157@sis.demo.edu.vn',   '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Trần Thu Trang',        '0911000002', 'ACTIVE', 0, NULL, 0),
  (10, 'nam.lh224388@sis.demo.edu.vn',     '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Lê Hoàng Nam',          '0911000003', 'ACTIVE', 0, NULL, 0),
  (11, 'huy.pg224521@sis.demo.edu.vn',     '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Phạm Gia Huy',          NULL,         'ACTIVE', 0, NULL, 0),
  (12, 'ngoc.tn@demo.edu.vn',              '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Trần Nguyên Ngọc',      '0900000012', 'ACTIVE', 0, NULL, 0),
  (13, 'vui.lb@demo.edu.vn',               '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Lê Bá Vui',             '0900000013', 'ACTIVE', 0, NULL, 0),
  (14, 'anh.vn224693@sis.demo.edu.vn',     '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Vũ Ngọc Anh',           '0911000005', 'ACTIVE', 0, NULL, 0),
  (15, 'manh.nd224810@sis.demo.edu.vn',    '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Ngô Đức Mạnh',          '0911000006', 'ACTIVE', 0, NULL, 0),
  (16, 'thao.dp225036@sis.demo.edu.vn',    '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Đặng Phương Thảo',      NULL,         'ACTIVE', 0, NULL, 1), -- Bắt buộc đổi mật khẩu lần đầu
  (17, 'kien.hv225172@sis.demo.edu.vn',    '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Hoàng Văn Kiên',        NULL,         'ACTIVE', 3, DATE_ADD(NOW(), INTERVAL 15 MINUTE), 0), -- Đang bị khóa 15p
  (18, 'nhung.bth234055@sis.demo.edu.vn',  '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Bùi Thị Hồng Nhung',    NULL,         'ACTIVE', 0, NULL, 0),
  (19, 'khanh.dv234126@sis.demo.edu.vn',   '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Đỗ Văn Khánh',          NULL,         'ACTIVE', 0, NULL, 0),
  (20, 'tam.lt234297@sis.demo.edu.vn',     '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Lý Thanh Tâm',          NULL,         'ACTIVE', 0, NULL, 0),
  (21, 'bao.pq234368@sis.demo.edu.vn',     '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Phan Quốc Bảo',         NULL,         'ACTIVE', 0, NULL, 0),
  (22, 'linh.tm234439@sis.demo.edu.vn',    '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Trịnh Mai Linh',        NULL,         'ACTIVE', 0, NULL, 0),
  (23, 'phuc.vd234582@sis.demo.edu.vn',    '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Vương Đình Phúc',       NULL,         'ACTIVE', 0, NULL, 0),
  (24, 'han.hn234640@sis.demo.edu.vn',     '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Hồ Ngọc Hân',           NULL,         'ACTIVE', 0, NULL, 0),
  (25, 'son.dc234771@sis.demo.edu.vn',     '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Đinh Công Sơn',         NULL,         'ACTIVE', 0, NULL, 0),
  (26, 'ha.ctt234815@sis.demo.edu.vn',     '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Cao Thị Thu Hà',        NULL,         'ACTIVE', 0, NULL, 0),
  (27, 'quan.lm234906@sis.demo.edu.vn',    '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Lưu Minh Quân',         NULL,         'ACTIVE', 0, NULL, 0),
  (28, 'long.th235033@sis.demo.edu.vn',    '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Tạ Hoàng Long',         NULL,         'ACTIVE', 0, NULL, 0),
  (29, 'uyen.mp235218@sis.demo.edu.vn',    '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Mai Phương Uyên',       NULL,         'ACTIVE', 0, NULL, 0);

-- 1 STUDENT, 2 LECTURER, 3 HEAD_OF_DEPT, 4 ACADEMIC_STAFF, 5 ADMIN, 6 HEAD_OF_FACULTY (giảng viên kiêm, gán ở cuối mục Sprint 5)
INSERT INTO user_roles (user_id, role_id) VALUES
  (1, 5),
  (2, 2), (2, 3),            -- Trần Vĩnh Đức: GV kiêm Chủ nhiệm Bộ môn An ninh mạng
  (3, 2), (4, 2), (5, 2), (6, 2),
  (7, 4),
  (12, 2), (12, 3),          -- Trần Nguyên Ngọc: GV kiêm Chủ nhiệm Bộ môn Hệ thống nhúng
  (13, 2),
  (8, 1), (9, 1), (10, 1), (11, 1), (14, 1), (15, 1), (16, 1), (17, 1),
  (18, 1), (19, 1), (20, 1), (21, 1), (22, 1), (23, 1), (24, 1), (25, 1), (26, 1), (27, 1), (28, 1), (29, 1);

-- Học vị để trống (chưa có dữ liệu); chuyên môn rút ra từ hướng đề tài của từng giảng viên
INSERT INTO lecturer_profiles (user_id, lecturer_code, academic_title, expertise, department_id) VALUES
  (2,  'GV001', NULL, 'Blockchain, lý thuyết tính toán, tổ hợp và đồ thị', 1),
  (3,  'GV002', NULL, 'Thị giác máy tính, mô phỏng chuyển động 3D',         1),
  (4,  'GV003', NULL, 'Trò chơi, thực tế ảo, mô phỏng',                     1),
  (5,  'GV004', NULL, 'Phân tích video, học máy trong y tế',                1),
  (6,  'GV005', NULL, 'Xử lý ảnh và video, giấu tin, học sâu',              2),
  (12, 'GV006', NULL, 'Viễn thám, xử lý ảnh vệ tinh và drone',              2),
  (13, 'GV007', NULL, 'Hệ nhúng, IoT, ứng dụng di động',                    2);

-- Lớp theo chương trình thật của trường: IT1 (KHMT), IT2 (KTMT), IT-E6, IT-E7, IT-E10, IT-EP (Việt–Pháp)…
-- Nhiều chương trình không gắn rõ với một khoa, nên department_id của sinh viên chỉ để tham khảo:
-- phân công không dựa vào nó (CNBM xếp sinh viên toàn trường vào đề tài còn chỗ của bộ môn mình).
INSERT INTO student_profiles (user_id, student_code, class_name, cohort, department_id) VALUES
  (8,  '20224012', 'IT1-01 K67',    'K67', 1),
  (9,  '20224157', 'IT1-01 K67',    'K67', 1),
  (10, '20224388', 'IT-E10 01 K67', 'K67', 1),
  (11, '20224521', 'IT-E6 01 K67',  'K67', 1),
  (14, '20224693', 'IT1-02 K67',    'K67', 1),
  (15, '20224810', 'IT2-01 K67',    'K67', 2),
  (16, '20225036', 'IT-EP 01 K67',  'K67', 2),
  (17, '20225172', 'IT1-02 K67',    'K67', 1),
  (18, '20234055', 'IT1-01 K68',    'K68', 1),
  (19, '20234126', 'IT-E7 01 K68',  'K68', 1),
  (20, '20234297', 'IT-E10 01 K68', 'K68', 1),
  (21, '20234368', 'IT1-02 K68',    'K68', 1),
  (22, '20234439', 'IT-E6 01 K68',  'K68', 1),
  (23, '20234582', 'IT2-01 K68',    'K68', 2),
  (24, '20234640', 'IT-EP 01 K68',  'K68', 2),
  (25, '20234771', 'IT2-02 K68',    'K68', 2),
  (26, '20234815', 'IT-E7 01 K68',  'K68', 2),
  (27, '20234906', 'IT1-01 K68',    'K68', 1),
  (28, '20235033', 'IT2-02 K68',    'K68', 2),
  (29, '20235218', 'IT-E6 01 K68',  'K68', 2);

INSERT INTO user_import_batches (id, imported_by, file_name, total_rows, success_rows, error_rows) VALUES
  (1, 1, 'danh_sach_sv_k67.xlsx', 9, 8, 1);
INSERT INTO user_import_errors (batch_id, line_no, error_code, error_message, raw_data) VALUES
  (1, 4, 'DUPLICATE_EMAIL', 'Email trang.tt224157@sis.demo.edu.vn đã tồn tại',
   JSON_OBJECT('email', 'trang.tt224157@sis.demo.edu.vn', 'student_code', '20224999', 'full_name', 'Trần Thu Trang'));

-- ---------- Học kỳ & đợt đồ án ----------
INSERT INTO semesters (id, code, name, start_date, end_date, is_current) VALUES
  (1, '20252', 'Học kỳ 2025.2', '2026-02-02', '2026-06-14', 0),
  (2, '20261', 'Học kỳ 2026.1', '2026-08-24', '2027-01-10', 1);

INSERT INTO thesis_periods (id, semester_id, name, description) VALUES
  (1, 1, 'Đợt đồ án tốt nghiệp HK 2025.2', 'Đợt đã kết thúc - dùng để xem đề tài/đồ án cũ'),
  (2, 2, 'Đợt đồ án tốt nghiệp HK 2026.1', 'Đợt hiện tại');

INSERT INTO period_milestones (period_id, type, name, start_at, end_at) VALUES
  (2, 'TOPIC_PROPOSAL',     'GV đề xuất đề tài',        '2026-11-23 00:00:00', '2026-12-05 23:59:59'),
  (2, 'TOPIC_REGISTRATION', 'Sinh viên đăng ký đề tài', '2026-12-06 00:00:00', '2026-12-20 23:59:59'),
  (2, 'REPORT_SUBMISSION',  'Nộp báo cáo cuối kỳ',      '2026-12-28 00:00:00', '2027-01-03 23:59:59'),
  (2, 'DEFENSE',            'Bảo vệ trước hội đồng',    '2027-01-05 00:00:00', '2027-01-09 23:59:59');

-- ---------- Chủ đề đề tài (Sprint 5: gom đồ án theo chủ đề vào hội đồng) ----------
-- Chủ đề của từng đề tài gán ngay trước mục Hội đồng bảo vệ (UPDATE topics SET theme_id ...).
-- ---------- Khoa ----------
-- Khoa gắn với CHỦ ĐỀ đề tài, không gắn với giảng viên / bộ môn (vd giảng viên Bộ môn An ninh mạng vẫn hướng dẫn
-- đề tài Blockchain của KHMT). Hội đồng gom theo chủ đề nên thuộc một khoa. Chủ nhiệm khoa (head_id) là giảng viên kiêm,
-- gán ở cuối mục Sprint 5 (sau khi có tài khoản giảng viên 41, 46).
INSERT INTO faculties (id, code, name, head_id) VALUES
  (1, 'KHMT', 'Khoa Khoa học Máy tính', NULL),
  (2, 'KTMT', 'Khoa Kỹ thuật Máy tính', NULL);

INSERT INTO topic_themes (id, code, name, faculty_id, sort_order) VALUES
  (1, 'AIOT',       'Trí tuệ nhân tạo và Internet vạn vật (AIoT)', 2, 1),
  (2, 'ATKGS',      'An toàn không gian số',                      2, 2),
  (3, 'BLOCKCHAIN', 'Blockchain và ứng dụng',                     1, 3),
  (4, 'AI',         'Trí tuệ nhân tạo và học máy',                1, 4),
  (5, 'CV',         'Thị giác máy tính và xử lý ảnh, video',      1, 5),
  (6, 'GAME',       'Đồ họa, trò chơi và thực tế ảo',             1, 6),
  (7, 'RS',         'Viễn thám và dữ liệu không gian',            2, 7),
  (8, 'SE',         'Công nghệ phần mềm và hệ thống thông tin',   1, 8);

-- ---------- Đề tài ----------
-- Kỳ hiện tại: 26 đề tài của 7 giảng viên — 20 đã duyệt, 3 chờ duyệt, 2 cần chỉnh sửa, 1 bị từ chối.
-- Đề tài 2 và 7 đã có nhóm đồ án (dữ liệu tiến độ / hội đồng / điểm của Sprint 4–5 dùng 2 nhóm này).
INSERT INTO topics (id, period_id, department_id, lecturer_id, title, description, required_skills, max_students, status, created_at, updated_at) VALUES
  -- Kỳ cũ
  (1,  1, 1, 3,  'Hệ thống gợi ý môn học cho sinh viên', 'Đề tài của đợt trước (dữ liệu lịch sử).', 'Python, SQL', 2, 'CLOSED', '2026-02-10 09:00:00', '2026-06-14 00:00:00'),

  -- Nguyễn Tiến Thành (CS)
  (2,  2, 1, 3,  'Hệ thống quản lý và theo dõi đồ án tốt nghiệp',
       'Xây dựng web app đăng ký đề tài, theo dõi tiến độ và tổ chức hội đồng bảo vệ (đề tài mở: sinh viên đề xuất hướng làm cụ thể với giảng viên).',
       'Python, FastAPI, MySQL, HTML/CSS/JS', 2, 'APPROVED', '2026-11-24 09:00:00', '2026-11-26 10:00:00'),
  (9,  2, 1, 3,  'Chấm tính chuẩn của động tác đi đều, đi nhanh trong quân đội',
       'Phần mềm nhận chiều cao, hình ảnh cơ thể và tên động tác, quay video người tập qua camera rồi so sánh với dữ liệu chuẩn hiển thị dạng 3D để chấm điểm và hướng dẫn người tập thực hiện đúng động tác theo quy định.',
       'Python, Matplotlib, EasyMocap, SMPL, C# (MVVM)', 3, 'APPROVED', '2026-11-24 09:30:00', '2026-11-26 10:05:00'),

  -- Trần Vĩnh Đức (CS, Chủ nhiệm bộ môn)
  (3,  2, 1, 2,  'Chứng minh không lộ tri thức (ZKP) và ứng dụng',
       'Tìm hiểu các hệ chứng minh không lộ tri thức (zk-SNARK, zk-STARK) và cài đặt thử nghiệm một ứng dụng cụ thể như xác thực danh tính hoặc giao dịch ẩn danh trên blockchain.',
       'Mật mã học, toán rời rạc, Rust hoặc Circom', 2, 'APPROVED', '2026-11-25 08:00:00', '2026-11-27 09:00:00'),
  (10, 2, 1, 2,  'Ứng dụng Blockchain trong tài chính',
       'Cài đặt bằng Solidity trên nền tảng Ethereum/BSC các ứng dụng tài chính phi tập trung: lending pool (cho vay và đi vay), sàn đổi tiền mã hoá phi tập trung, và các vấn đề an toàn trong ứng dụng tài chính.',
       'Solidity, Ethereum, JavaScript', 5, 'APPROVED', '2026-11-25 08:15:00', '2026-11-27 09:05:00'),
  (11, 2, 1, 2,  'Ứng dụng trí tuệ nhân tạo hỗ trợ chứng minh hình thức trên Lean 4',
       'Xây dựng quy trình cộng tác người – máy: con người phát biểu khái niệm và định lý, mô hình ngôn ngữ lớn sinh các bước chứng minh trên Lean 4 và Mathlib, nhận phản hồi trực tiếp từ trình biên dịch để sửa; thử nghiệm trên một số kết quả về đồ thị và tổ hợp.',
       'Lean 4, Python, LLM', 2, 'APPROVED', '2026-11-25 08:30:00', '2026-11-27 09:10:00'),

  -- Trịnh Thành Trung (CS)
  (4,  2, 1, 4,  'Xây dựng thư viện trí tuệ nhân tạo cho nhân vật trong trò chơi',
       'Xây dựng bộ thư viện giúp nhân vật NPC có góc nhìn riêng về thế giới và tự ra quyết định theo từng tình huống. Thư viện được đóng gói để tích hợp vào nhiều trò chơi khác nhau.',
       'C#, Unity, AI trong game', 2, 'PENDING_APPROVAL', '2026-12-04 15:20:00', '2026-12-04 15:20:00'),
  (12, 2, 1, 4,  'Ứng dụng thực tế ảo (VR) trong giáo dục',
       'Xây dựng ứng dụng thực tế ảo phục vụ giáo dục và mô phỏng; sinh viên tham gia các dự án VR tại EdTech Centre như xây dựng tương tác trong VR, hỗ trợ bài giảng thực hành.',
       'Unity, C#, VR SDK', 2, 'APPROVED', '2026-11-26 10:00:00', '2026-11-28 08:00:00'),
  (13, 2, 1, 4,  'Mô phỏng hành vi con người trong giao thông',
       'Nghiên cứu hệ đa tác tử và phân tích hành vi con người trong giao thông (điều khiển phương tiện, luồng giao thông), xây dựng giả thuyết hành vi và kiểm chứng trong môi trường mô phỏng có kiểm soát.',
       'Python hoặc C#, hệ đa tác tử, mô phỏng', 2, 'APPROVED', '2026-11-26 10:10:00', '2026-11-28 08:05:00'),
  (14, 2, 1, 4,  'Tạo địa hình không giới hạn',
       'Phát triển ứng dụng đồ hoạ tự động sinh các loại địa hình ngẫu nhiên hoặc theo mẫu cho trước; mở rộng cho phép địa hình thay đổi khi người dùng tác động (cháy, nổ...).',
       'C++ hoặc C#, đồ hoạ máy tính, procedural generation', 1, 'APPROVED', '2026-11-26 10:20:00', '2026-11-28 08:10:00'),

  -- Nguyễn Thị Oanh (CS)
  (5,  2, 1, 5,  'Phát hiện giai đoạn phát triển của ký sinh trùng sốt rét trên tế bào máu',
       'Xây dựng mô hình phát hiện và đếm tế bào hồng cầu nhiễm ký sinh trùng sốt rét theo từng giai đoạn phát triển trên ảnh lam máu nhuộm màu. Cần xử lý mất cân bằng giữa các lớp và sự nhập nhằng giữa các giai đoạn.',
       'Python, PyTorch, thị giác máy tính', 3, 'REVISION_REQUESTED', '2026-11-27 14:00:00', '2026-12-03 09:00:00'),
  (6,  2, 1, 5,  'Nhận dạng mống mắt',
       'Tìm hiểu, đánh giá các tập dữ liệu và phương pháp đã có cho bài toán nhận dạng mống mắt, đề xuất và đánh giá phương pháp cải tiến, xây dựng ứng dụng demo.',
       'Thị giác máy tính, học máy', 2, 'REJECTED', '2026-11-27 14:10:00', '2026-12-03 09:10:00'),
  (15, 2, 1, 5,  'Phân tích video giám sát tuân thủ quy trình vệ sinh trong chăm sóc y tế',
       'Phát hiện và phân vùng đối tượng trong khu vực chăm sóc y tế, theo vết và nhận dạng chuỗi hoạt động để kiểm tra việc tuân thủ quy trình vệ sinh; xây dựng ứng dụng hỗ trợ giám sát cho người dùng cuối.',
       'Python, PyTorch, theo vết đối tượng', 3, 'APPROVED', '2026-11-27 14:20:00', '2026-11-29 10:00:00'),
  (16, 2, 1, 5,  'Thích ứng miền cho bài toán phân vùng ngữ nghĩa',
       'Nghiên cứu kỹ thuật domain adaptation, học bán giám sát và tự giám sát để tận dụng dữ liệu tổng hợp hoặc miền gần (GTA5, Synthia sang Cityscapes) khi miền đích có ít hoặc không có nhãn.',
       'Python, PyTorch, phân vùng ngữ nghĩa', 3, 'APPROVED', '2026-11-27 14:30:00', '2026-11-29 10:05:00'),
  (17, 2, 1, 5,  'Nhận dạng ngôn ngữ cử chỉ hỗ trợ người khiếm thính',
       'Nghiên cứu các phương pháp nhận dạng ngôn ngữ cử chỉ ở mức từ hoặc mức câu để hỗ trợ giao tiếp với người khiếm thính.',
       'Python, học sâu, xử lý video', 2, 'APPROVED', '2026-11-27 14:40:00', '2026-11-29 10:10:00'),

  -- Nguyễn Thị Hoàng Lan (CE)
  (18, 2, 2, 6,  'Mã hoá bảo mật ảnh và ứng dụng',
       'Nghiên cứu các thuật toán mã hoá ảnh, đánh giá độ an toàn và hiệu năng, xây dựng ứng dụng truyền và lưu trữ ảnh có mã hoá.',
       'Python hoặc C++, mật mã, xử lý ảnh', 2, 'APPROVED', '2026-11-28 09:00:00', '2026-11-30 14:00:00'),
  (19, 2, 2, 6,  'Giấu tin trong video và ứng dụng',
       'Tìm hiểu các kỹ thuật giấu tin trong video, đánh giá khả năng chống phát hiện và chịu nén, xây dựng ứng dụng minh hoạ.',
       'Python, xử lý video, FFmpeg', 2, 'APPROVED', '2026-11-28 09:10:00', '2026-11-30 14:05:00'),
  (20, 2, 2, 6,  'Phát triển website truyền video trực tuyến dùng HLS và MPEG-DASH',
       'Xây dựng website phát video theo chuẩn HLS / MPEG-DASH, hỗ trợ tự động điều chỉnh chất lượng theo băng thông của người xem.',
       'JavaScript, Node.js, FFmpeg', 2, 'PENDING_APPROVAL', '2026-12-05 10:00:00', '2026-12-05 10:00:00'),
  (21, 2, 2, 6,  'Nhận dạng cảm xúc dùng mô hình hợp nhất đa thể thức',
       'Kết hợp nhiều nguồn dữ liệu (khuôn mặt, giọng nói, văn bản) trong mô hình học sâu đa thể thức để nhận dạng cảm xúc người dùng.',
       'Python, PyTorch, học sâu đa thể thức', 2, 'APPROVED', '2026-11-28 09:20:00', '2026-11-30 14:10:00'),

  -- Trần Nguyên Ngọc (CE, Chủ nhiệm bộ môn)
  (8,  2, 2, 12, 'Đánh giá ảnh hưởng của góc chiếu mặt trời lên sinh trưởng rừng nhiệt đới Đông Nam Á bằng ảnh vệ tinh MODIS',
       'Xử lý ảnh MODIS và dữ liệu mô hình hoá BRDF để chuẩn hoá dữ liệu về cùng một góc chiếu, từ đó đánh giá sai khác ảnh hưởng thế nào đến tín hiệu của rừng nhiệt đới theo mùa và theo năm. Kết quả tốt có thể công bố trên tạp chí khoa học.',
       'Python, xử lý ảnh viễn thám, Google Earth Engine', 1, 'APPROVED', '2026-11-25 13:00:00', '2026-11-27 15:00:00'),
  (22, 2, 2, 12, 'Đánh giá ảnh hưởng của đảo nhiệt lên các thành phố Việt Nam bằng ảnh vệ tinh Himawari-8',
       'Tính nhiệt độ bề mặt từ dữ liệu tầm nhiệt Himawari-8 (10 phút/ảnh), lọc nhiễu do mây, phát hiện các đợt thời tiết khắc nghiệt và đánh giá chênh lệch nhiệt độ giữa nội đô và ngoại ô.',
       'Python, xử lý ảnh viễn thám, phân tích chuỗi thời gian', 2, 'APPROVED', '2026-11-25 13:10:00', '2026-11-27 15:05:00'),
  (23, 2, 2, 12, 'Phân loại bề mặt ảnh vệ tinh và ảnh drone bằng học sâu',
       'Áp dụng các mô hình học sâu để phân loại bề mặt trên ảnh vệ tinh / drone, giải quyết các khó khăn như chênh lệch cường độ sáng (bóng râm) và vật thể bị che khuất.',
       'Python, PyTorch, phân vùng ảnh', 3, 'APPROVED', '2026-11-25 13:20:00', '2026-11-27 15:10:00'),
  (24, 2, 2, 12, 'Tính toán chiều cao vật thể từ mô hình bề mặt số dựng từ ảnh drone',
       'Từ ảnh ghép chụp bằng drone và mô hình bề mặt số (DSM), tính chính xác độ cao từng vật thể bằng thuật toán truyền thống hoặc mô hình học sâu (ví dụ Diffusion), phục vụ đo thể tích toà nhà, sinh khối rừng.',
       'Python, xử lý ảnh, học sâu', 2, 'PENDING_APPROVAL', '2026-12-05 16:00:00', '2026-12-05 16:00:00'),

  -- Lê Bá Vui (CE)
  (7,  2, 2, 13, 'Hệ thống giám sát bất thường lưu lượng mạng IoT',
       'Phát hiện tấn công DDoS trên thiết bị biên bằng học máy.',
       'C++, Python, Networking', 2, 'APPROVED', '2026-11-24 11:00:00', '2026-11-26 16:00:00'),
  (25, 2, 2, 13, 'Ứng dụng điểm danh sinh viên trên nền tảng Zalo Mini App',
       'Lập trình Zalo Mini App cho sinh viên điểm danh (dùng thông tin xác thực, vị trí và số điện thoại để giảm gian lận) và ứng dụng quản lý dành cho giảng viên.',
       'JavaScript, React, Zalo Mini App', 1, 'APPROVED', '2026-11-24 11:10:00', '2026-11-26 16:05:00'),
  (26, 2, 2, 13, 'Xây dựng module điều khiển khoá cửa điện tử',
       'Hệ thống phần cứng và phần mềm khoá cửa: mở bằng vân tay, mã số, thẻ RFID; ứng dụng di động mở khoá từ xa, tạo khoá tạm thời; server lưu người dùng và lịch sử hoạt động.',
       'C/C++ nhúng, Android hoặc Flutter, RFID', 1, 'APPROVED', '2026-11-24 11:20:00', '2026-11-26 16:10:00'),
  (27, 2, 2, 13, 'Thiết kế và chế tạo thiết bị chống trộm laptop',
       'Thiết bị cắm cổng USB, cảnh báo khi phát hiện chuyển động nhanh hoặc bị rút ra; ứng dụng trên máy tính phát âm thanh cảnh báo và gửi thông báo tới điện thoại của chủ máy.',
       'Vi điều khiển, C, USB HID', 1, 'REVISION_REQUESTED', '2026-11-29 08:00:00', '2026-12-02 11:00:00');

-- ---------- Lịch sử duyệt đề tài (CNBM Bộ môn An ninh mạng: id 2, Bộ môn Hệ thống nhúng: id 12) ----------
INSERT INTO topic_reviews (topic_id, reviewer_id, decision, note, created_at) VALUES
  (2,  2,  'APPROVED', NULL, '2026-11-26 10:00:00'),
  (9,  2,  'APPROVED', 'Đề tài có tính ứng dụng thực tế, cần làm rõ cách đo độ chuẩn', '2026-11-26 10:05:00'),
  (3,  2,  'APPROVED', NULL, '2026-11-27 09:00:00'),
  (10, 2,  'APPROVED', NULL, '2026-11-27 09:05:00'),
  (11, 2,  'APPROVED', NULL, '2026-11-27 09:10:00'),
  (12, 2,  'APPROVED', NULL, '2026-11-28 08:00:00'),
  (13, 2,  'APPROVED', NULL, '2026-11-28 08:05:00'),
  (14, 2,  'APPROVED', NULL, '2026-11-28 08:10:00'),
  (15, 2,  'APPROVED', NULL, '2026-11-29 10:00:00'),
  (16, 2,  'APPROVED', NULL, '2026-11-29 10:05:00'),
  (17, 2,  'APPROVED', NULL, '2026-11-29 10:10:00'),
  (5,  2,  'REVISION_REQUESTED', 'Bổ sung nguồn dữ liệu ảnh lam máu và tiêu chí đánh giá mô hình', '2026-12-03 09:00:00'),
  (6,  2,  'REJECTED', 'Trùng hướng với đề tài nhận dạng sinh trắc học đang triển khai ở Bộ môn Hệ thống nhúng, đề nghị phối hợp thay vì mở đề tài mới', '2026-12-03 09:10:00'),
  (7,  12, 'APPROVED', 'Đề tài có tính ứng dụng thực tế cao', '2026-11-26 16:00:00'),
  (25, 12, 'APPROVED', NULL, '2026-11-26 16:05:00'),
  (26, 12, 'APPROVED', NULL, '2026-11-26 16:10:00'),
  (8,  12, 'APPROVED', NULL, '2026-11-27 15:00:00'),
  (22, 12, 'APPROVED', NULL, '2026-11-27 15:05:00'),
  (23, 12, 'APPROVED', NULL, '2026-11-27 15:10:00'),
  (18, 12, 'APPROVED', NULL, '2026-11-30 14:00:00'),
  (19, 12, 'APPROVED', NULL, '2026-11-30 14:05:00'),
  (21, 12, 'APPROVED', NULL, '2026-11-30 14:10:00'),
  (27, 12, 'REVISION_REQUESTED', 'Bổ sung phương án cấp nguồn khi laptop tắt máy và tiêu chí đánh giá độ nhạy cảm biến', '2026-12-02 11:00:00');

-- ---------- Đăng ký nguyện vọng (đủ trạng thái: chờ duyệt, được nhận, bị từ chối, đã huỷ) ----------
-- Trigger chặn INSERT vào đề tài đã đủ người, kể cả dòng REJECTED/CANCELLED:
-- với mỗi đề tài, ghi các dòng đã từ chối / đã huỷ TRƯỚC các dòng APPROVED.
INSERT INTO topic_registrations (topic_id, student_id, preference_rank, status, decided_by, decision_note, decided_at, message, created_at) VALUES
  -- Nhóm đồ án đề tài 2 (2 chỗ, đã đủ): Đức + Trang; Anh (NV2) bị từ chối
  (2,  14, 2, 'REJECTED',  3,    'Đề tài đã ưu tiên nhóm đăng ký nguyện vọng 1', '2026-12-06 09:04:00', 'Em xin đăng ký dự phòng NV2', '2026-12-06 07:40:00'),
  (2,  8,  1, 'APPROVED',  3,    NULL, '2026-12-06 09:00:00', 'Em muốn làm đề tài này cùng nhóm', '2026-12-06 07:30:00'),
  (2,  9,  1, 'APPROVED',  3,    NULL, '2026-12-06 09:05:00', 'Em cùng nhóm với bạn Đức',        '2026-12-06 07:32:00'),
  -- Nhóm đồ án đề tài 7: Mạnh
  (7,  15, 1, 'APPROVED',  13,   NULL, '2026-12-06 10:00:00', 'Em có nền tảng về mạng và Linux', '2026-12-06 07:50:00'),
  -- Uyên được nhận vào đề tài 18 (NV1); NV2 tự huỷ
  (26, 29, 2, 'CANCELLED', NULL, 'Tự huỷ: bạn đã được nhận vào đề tài khác', NULL, NULL, '2026-12-06 08:01:00'),
  (18, 29, 1, 'APPROVED',  6,    NULL, '2026-12-06 11:15:00', 'Em đã làm project mã hoá AES cho ảnh y tế', '2026-12-06 08:00:00'),
  -- Thảo tự huỷ nguyện vọng ở đề tài 8
  (8,  16, 1, 'CANCELLED', NULL, 'Sinh viên tự huỷ', NULL, 'Em xin rút đăng ký để chuyển sang đề tài khác', '2026-12-06 08:05:00'),
  -- Đang chờ duyệt: đề tài 8 (1 chỗ) có 3 nguyện vọng -> nhận 1 người thì 2 người còn lại tự bị từ chối
  (8,  18, 1, 'PENDING',   NULL, NULL, NULL, 'Em quan tâm viễn thám và đã dùng Google Earth Engine', '2026-12-06 08:10:00'),
  (8,  21, 1, 'PENDING',   NULL, NULL, NULL, NULL,                                                    '2026-12-06 08:12:00'),
  (8,  10, 2, 'PENDING',   NULL, NULL, NULL, 'Nguyện vọng 2 nếu em không trúng đề tài ZKP',           '2026-12-06 08:20:00'),
  (3,  10, 1, 'PENDING',   NULL, NULL, NULL, 'Em đã học môn Mật mã ứng dụng và làm bài tập về zk-SNARK', '2026-12-06 08:19:00'),
  (3,  11, 1, 'PENDING',   NULL, NULL, NULL, 'Em muốn tìm hiểu sâu về chứng minh không lộ tri thức',  '2026-12-06 08:25:00'),
  (16, 14, 1, 'PENDING',   NULL, NULL, NULL, NULL,                                                    '2026-12-06 08:30:00'),
  (9,  19, 1, 'PENDING',   NULL, NULL, NULL, 'Em từng làm project nhận dạng tư thế với MediaPipe',    '2026-12-06 08:35:00'),
  (9,  22, 1, 'PENDING',   NULL, NULL, NULL, NULL,                                                    '2026-12-06 08:40:00'),
  (15, 20, 1, 'PENDING',   NULL, NULL, NULL, 'Em quan tâm ứng dụng AI trong y tế',                    '2026-12-06 08:45:00'),
  (9,  20, 2, 'PENDING',   NULL, NULL, NULL, NULL,                                                    '2026-12-06 08:46:00'),
  (23, 21, 2, 'PENDING',   NULL, NULL, NULL, NULL,                                                    '2026-12-06 08:50:00'),
  (25, 23, 1, 'PENDING',   NULL, NULL, NULL, 'Em đã làm Zalo Mini App cho câu lạc bộ',                '2026-12-06 08:55:00'),
  (25, 28, 1, 'PENDING',   NULL, NULL, NULL, NULL,                                                    '2026-12-06 09:00:00'),
  (26, 28, 2, 'PENDING',   NULL, NULL, NULL, NULL,                                                    '2026-12-06 09:01:00'),
  (22, 24, 1, 'PENDING',   NULL, NULL, NULL, 'Em quan tâm biến đổi khí hậu đô thị',                   '2026-12-06 09:10:00'),
  (19, 25, 1, 'PENDING',   NULL, NULL, NULL, NULL,                                                    '2026-12-06 09:15:00'),
  (22, 25, 2, 'PENDING',   NULL, NULL, NULL, NULL,                                                    '2026-12-06 09:16:00'),
  (19, 26, 1, 'PENDING',   NULL, NULL, NULL, 'Em có kinh nghiệm xử lý video bằng FFmpeg',             '2026-12-06 09:20:00');
-- Chưa đăng ký gì: Lưu Minh Quân (27) — dùng để demo sinh viên đăng ký từ đầu.

-- ---------- Đồ án (nhóm) ----------
INSERT INTO thesis_projects (id, topic_id, period_id, advisor_id, status) VALUES
  (1, 2,  2, 3,  'ELIGIBLE_FOR_DEFENSE'), -- Nhóm CS đã đủ điều kiện bảo vệ
  (2, 7,  2, 13, 'IN_PROGRESS'),          -- Nhóm CE đang thực hiện
  (3, 1,  1, 3,  'DEFENDED'),             -- Đồ án kỳ cũ (dữ liệu lịch sử)
  (4, 18, 2, 6,  'IN_PROGRESS');          -- Uyên vừa được nhận ở Sprint 3

INSERT INTO thesis_project_members (project_id, student_id, period_id) VALUES
  (1, 8,  2),
  (1, 9,  2),
  (2, 15, 2),
  (3, 14, 1),
  (4, 29, 2);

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

-- submitted_at ghi rõ: nếu bỏ trống MySQL lấy giờ tạo DB, báo cáo nào cũng thành "nộp muộn"
INSERT INTO progress_reports (id, project_id, milestone_id, report_type, version_no, submitted_by, title, content, status, feedback, reviewed_by, reviewed_at, submitted_at) VALUES
  (1, 1, 1,    'PROGRESS', 1, 8,  'Báo cáo tiến độ tuần 6', 'Đã hoàn thành đặc tả yêu cầu và ERD.', 'APPROVED',           'ERD ổn, bổ sung thêm ràng buộc cho bảng đăng ký.', 3, '2026-11-09 10:00:00', '2026-11-08 21:00:00'),
  (2, 1, 2,    'PROGRESS', 1, 9,  'Báo cáo tiến độ tuần 8 (v1)', 'Hoàn thành API đăng nhập.', 'REVISION_REQUESTED', 'Cần bổ sung cơ chế khóa tài khoản 15 phút khi sai 3 lần.', 3, '2026-11-20 14:00:00', '2026-11-19 22:10:00'),
  (3, 1, 2,    'PROGRESS', 2, 9,  'Báo cáo tiến độ tuần 8 (v2)', 'Đã bổ sung khóa tài khoản và unit test.', 'APPROVED',        'Đạt yêu cầu.', 3, '2026-11-22 09:30:00', '2026-11-21 20:15:00'),
  (4, 1, NULL, 'FINAL',    1, 8,  'Báo cáo tổng kết đồ án tốt nghiệp', 'Toàn văn báo cáo và source code.', 'APPROVED',      'Đủ điều kiện ra bảo vệ trước hội đồng.', 3, '2026-12-24 16:00:00', '2026-12-23 10:00:00'),
  (5, 2, 4,    'PROGRESS', 1, 15, 'Báo cáo tuần 7: Tiền xử lý dữ liệu', 'Đã tải và làm sạch 60% dữ liệu.', 'SUBMITTED',     NULL, NULL, NULL, '2026-11-15 20:00:00');

INSERT INTO report_attachments (report_id, kind, file_name, storage_path, mime_type, file_size_bytes, url) VALUES
  -- File mẫu có thật trong backend/uploads/demo/. storage_path tính từ thư mục uploads (UPLOAD_DIR) nên ghi demo/...
  (1, 'FILE', 'bao_cao_tuan6.pdf',       'demo/bao_cao_tuan6.pdf',         'application/pdf', 803, NULL),
  (1, 'LINK', NULL, NULL, NULL, NULL, 'https://github.com/example-team/thesis-system'),
  (3, 'FILE', 'bao_cao_tuan8_v2.docx',   'demo/bao_cao_tuan8_v2.docx',     'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 1170, NULL),
  (4, 'FILE', 'bao_cao_tot_nghiep.pdf',  'demo/bao_cao_tot_nghiep.pdf',    'application/pdf', 786, NULL),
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

-- ---------- Barem chấm điểm ----------
-- Điểm đồ án = trung bình cộng 3 đầu điểm (hướng dẫn, phản biện, bảo vệ) -> trọng số 1 : 1 : 1.
-- Sprint 5 chấm một điểm tổng 0–10 mỗi người; tiêu chí chi tiết (rubric_criteria) giữ cho bản sau.
-- Hội đồng, lượt bảo vệ và phiếu điểm: xem phần SPRINT 5 ở cuối file.
INSERT INTO grade_rubrics (id, period_id, grader_role, name, weight) VALUES
  (1, 2, 'ADVISOR',  'Barem GV hướng dẫn (HK 2026.1)', 1.00),
  (2, 2, 'REVIEWER', 'Barem GV phản biện (HK 2026.1)', 1.00),
  (3, 2, 'COUNCIL',  'Barem Hội đồng (HK 2026.1)',     1.00);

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

-- ---------- Thông báo ----------
INSERT INTO notifications (user_id, type, title, body, ref_type, ref_id, is_read) VALUES
  (9,  'TASK_ASSIGNED',     'Bạn được giao task mới',       'Cài đặt đăng nhập JWT + khóa tài khoản - hạn 22/11/2026', 'TASK', 2, 1),
  (3,  'MEETING_BOOKED',    'Sinh viên đã đặt lịch họp',    'Nguyễn Minh Đức đặt slot 13/11/2026 14:00-14:30',           'MEETING_SLOT', 1, 1),
  (8,  'DEFENSE_SCHEDULED', 'Lịch bảo vệ chính thức',       'Hội đồng ATKGS01 đã được chốt: 06/01/2027 08:00–11:40, phòng D6-101. Xem chi tiết ở trang Lịch bảo vệ.', 'DEFENSE_COUNCIL', 1, 0),
  (9,  'DEFENSE_SCHEDULED', 'Lịch bảo vệ chính thức',       'Hội đồng ATKGS01 đã được chốt: 06/01/2027 08:00–11:40, phòng D6-101. Xem chi tiết ở trang Lịch bảo vệ.', 'DEFENSE_COUNCIL', 1, 0),
  (15, 'TASK_ASSIGNED',     'Bạn được giao task mới',       'Tiền xử lý gói tin PCAP - hạn 15/11/2026',                 'TASK', 4, 0),
  -- Sprint 3
  (2,  'TOPIC_SUBMITTED',       'Có đề tài chờ duyệt',          'Trịnh Thành Trung đã gửi đề tài "Xây dựng thư viện trí tuệ nhân tạo cho nhân vật trong trò chơi"', 'TOPIC', 4, 0),
  (12, 'TOPIC_SUBMITTED',       'Có đề tài chờ duyệt',          'Nguyễn Thị Hoàng Lan đã gửi đề tài "Phát triển website truyền video trực tuyến dùng HLS và MPEG-DASH"', 'TOPIC', 20, 0),
  (5,  'TOPIC_REVIEWED',        'Đề tài cần chỉnh sửa',         'Đề tài "Phát hiện giai đoạn phát triển của ký sinh trùng sốt rét trên tế bào máu" cần chỉnh sửa. Ghi chú: Bổ sung nguồn dữ liệu ảnh lam máu và tiêu chí đánh giá mô hình', 'TOPIC', 5, 0),
  (13, 'TOPIC_REVIEWED',        'Đề tài cần chỉnh sửa',         'Đề tài "Thiết kế và chế tạo thiết bị chống trộm laptop" cần chỉnh sửa. Ghi chú: Bổ sung phương án cấp nguồn khi laptop tắt máy và tiêu chí đánh giá độ nhạy cảm biến', 'TOPIC', 27, 0),
  (29, 'REGISTRATION_APPROVED', 'Bạn đã được nhận vào đề tài',  'Nguyễn Thị Hoàng Lan đã nhận bạn vào đề tài "Mã hoá bảo mật ảnh và ứng dụng". Các nguyện vọng khác của bạn được tự huỷ.', 'TOPIC_REGISTRATION', NULL, 0),
  (14, 'REGISTRATION_REJECTED', 'Nguyện vọng bị từ chối',       'Giảng viên đã từ chối nguyện vọng của bạn ở đề tài "Hệ thống quản lý và theo dõi đồ án tốt nghiệp". Lý do: Đề tài đã ưu tiên nhóm đăng ký nguyện vọng 1', 'TOPIC_REGISTRATION', NULL, 0);

-- =====================================================================
--  SPRINT 4 - TIẾN ĐỘ ĐỒ ÁN (thêm vào cuối, không sửa dữ liệu phía trên)
--  Giờ tính theo thời điểm tạo DB (NOW()) để ngày demo nào cũng dùng được:
--  chạy `docker compose down -v` rồi `docker compose up -d --build` ngay trước buổi demo.
--  Không ghi id cố định để tránh trùng với dữ liệu phía trên.
--
--  Nhóm 1 (thanh.nt; duc.nm224012, trang.tt224157): chưa có lịch sắp tới
--     -> demo đặt slot, hai bạn cùng bấm đặt một slot, huỷ khi còn > 24 giờ.
--  Nhóm 2 (vui.lb; manh.nd224810): đã đặt một lịch chỉ còn vài giờ nữa
--     -> demo không huỷ được (< 24 giờ) và không đặt thêm được (tối đa 1 lịch sắp diễn ra).
--  Nhóm 4 (lan.nth; uyen.mp235218): để trống -> demo GV lập mốc, giao task từ đầu.
-- =====================================================================
SET @day2 = DATE(NOW()) + INTERVAL 2 DAY;
SET @day3 = DATE(NOW()) + INTERVAL 3 DAY;
SET @soon = CAST(DATE_FORMAT(NOW() + INTERVAL 5 HOUR, '%Y-%m-%d %H:00:00') AS DATETIME);

-- ---------- Mốc tiến độ mới cho nhóm 2 (mốc cũ đã qua hạn) ----------
INSERT INTO project_milestones (project_id, title, description, milestone_type, due_date, sort_order, created_by) VALUES
  (2, 'Tuần 11: Huấn luyện mô hình phát hiện xâm nhập', 'Huấn luyện và đánh giá mô hình trên tập CIC-IDS đã chuẩn hóa', 'WEEKLY', DATE(NOW()) + INTERVAL 10 DAY, 2, 13);
SET @ms_ce = LAST_INSERT_ID();

-- ---------- Task sắp đến hạn ----------
INSERT INTO tasks (project_id, milestone_id, title, description, priority, deadline, status, assignee_id, created_by) VALUES
  (1, 3,      'Viết chương 4: Kết quả thử nghiệm',      'Tổng hợp số liệu kiểm thử end-to-end',     'HIGH',   TIMESTAMP(@day3, '23:59:00'),                      'TODO',        8,    3),
  (1, 3,      'Chuẩn bị slide bảo vệ',                  'Cả nhóm cùng làm, tối đa 15 slide',         'MEDIUM', TIMESTAMP(DATE(NOW()) + INTERVAL 5 DAY, '23:59:00'), 'TODO',        NULL, 3), -- Task giao cả nhóm
  (2, @ms_ce, 'Huấn luyện mô hình Random Forest',       'So sánh với mô hình cơ sở, ghi lại F1-score', 'HIGH',   TIMESTAMP(@day3, '23:59:00'),                      'IN_PROGRESS', 15,   13);

-- ---------- Lịch họp trong tương lai ----------
INSERT INTO meeting_slots (lecturer_id, start_at, end_at, mode, meeting_link, room_id, agenda, status, project_id, booked_by, booked_at) VALUES
  -- thanh.nt (GVHD nhóm 1): 3 slot online + 1 slot trực tiếp, đều còn trống
  (3,  TIMESTAMP(@day2, '14:00:00'), TIMESTAMP(@day2, '14:30:00'), 'ONLINE',  'https://meet.google.com/abc-defg-hij', NULL, 'Góp ý báo cáo cuối kỳ', 'AVAILABLE', NULL, NULL, NULL),
  (3,  TIMESTAMP(@day2, '14:30:00'), TIMESTAMP(@day2, '15:00:00'), 'ONLINE',  'https://meet.google.com/abc-defg-hij', NULL, 'Góp ý báo cáo cuối kỳ', 'AVAILABLE', NULL, NULL, NULL),
  (3,  TIMESTAMP(@day2, '15:00:00'), TIMESTAMP(@day2, '15:30:00'), 'ONLINE',  'https://meet.google.com/abc-defg-hij', NULL, 'Góp ý báo cáo cuối kỳ', 'AVAILABLE', NULL, NULL, NULL),
  (3,  TIMESTAMP(@day2, '15:30:00'), TIMESTAMP(@day2, '16:00:00'), 'OFFLINE', NULL, 1,                                     'Chạy thử demo trước bảo vệ', 'AVAILABLE', NULL, NULL, NULL),
  -- vui.lb (GVHD nhóm 2): nhóm 2 đã đặt một lịch chỉ còn vài giờ nữa + 2 slot trống
  (13, @soon, @soon + INTERVAL 30 MINUTE,                          'ONLINE',  'https://meet.google.com/xyz-uvwx-123', NULL, 'Rà kết quả huấn luyện mô hình', 'BOOKED', 2, 15, NOW() - INTERVAL 1 DAY),
  (13, TIMESTAMP(@day3, '09:00:00'), TIMESTAMP(@day3, '09:30:00'), 'OFFLINE', NULL, 3,                                     NULL, 'AVAILABLE', NULL, NULL, NULL),
  (13, TIMESTAMP(@day3, '09:30:00'), TIMESTAMP(@day3, '10:00:00'), 'ONLINE',  'https://meet.google.com/xyz-uvwx-123', NULL, NULL, 'AVAILABLE', NULL, NULL, NULL);

-- ---------- Thông báo Sprint 4 ----------
INSERT INTO notifications (user_id, type, title, body, ref_type, ref_id, is_read) VALUES
  (8,  'TASK_ASSIGNED',  'Bạn được giao task mới',    'Viết chương 4: Kết quả thử nghiệm - hạn trong 3 ngày tới', 'TASK', NULL, 0),
  (8,  'TASK_ASSIGNED',  'Nhóm bạn được giao task mới', 'Chuẩn bị slide bảo vệ - giao cả nhóm',                  'TASK', NULL, 0),
  (9,  'TASK_ASSIGNED',  'Nhóm bạn được giao task mới', 'Chuẩn bị slide bảo vệ - giao cả nhóm',                  'TASK', NULL, 0),
  (15, 'TASK_ASSIGNED',  'Bạn được giao task mới',    'Huấn luyện mô hình Random Forest - hạn trong 3 ngày tới',  'TASK', NULL, 0),
  (13, 'MEETING_BOOKED', 'Sinh viên đã đặt lịch họp', 'Ngô Đức Mạnh đã đặt lịch họp (chỉ còn vài giờ nữa)',                     'MEETING_SLOT', NULL, 0);

-- =====================================================================
--  SPRINT 5 - HỘI ĐỒNG BẢO VỆ & CHẤM ĐIỂM (thêm vào cuối)
--  Tên đề tài lấy theo các hội đồng thật (AIoT, An toàn không gian số, Blockchain);
--  sinh viên là tên demo. Mỗi đồ án đã có báo cáo cuối kỳ được duyệt và được GVHD
--  xác nhận "Đủ điều kiện bảo vệ".
--
--  Kịch bản demo:
--   1. ATKGS01 (ĐÃ CHỐT LỊCH, đang chấm): chủ tịch ngoc.tn chưa chốt điểm được vì còn thiếu
--      điểm bảo vệ của lan.nth và điểm phản biện của duc.tv (đang lưu nháp) cho Lê Minh Châu.
--      -> lan.nth, duc.tv vào "Chấm điểm" gửi điểm -> ngoc.tn bấm "Chốt điểm"
--      -> sinh viên (vd chau.lm224265) thấy điểm ở "Lịch bảo vệ".
--   2. AIOT01 (NHÁP): CNBM (duc.tv / ngoc.tn) mở "Hội đồng bảo vệ" và bấm "Chốt".
--   3. Ba đồ án chưa có lịch: 2 đồ án chủ đề Blockchain (AMM V3, ví NFT) + 1 đồ án An toàn
--      không gian số (ký số PKI). Giáo vụ ha.nguyen lọc chủ đề Blockchain, "Chọn tất cả", bấm "Gợi ý"
--      (gợi ý ngày 08/01/2027; GVHD duc.tv, trung.tt không được ngồi hội đồng này).
-- =====================================================================
INSERT INTO users (id, email, password_hash, full_name, phone, status, failed_login_count, locked_until, must_change_password) VALUES
  (30, 'dang.nh224201@sis.demo.edu.vn',   '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Nguyễn Hải Đăng',  NULL, 'ACTIVE', 0, NULL, 0),
  (31, 'viet.tq224233@sis.demo.edu.vn',   '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Trần Quốc Việt',   NULL, 'ACTIVE', 0, NULL, 0),
  (32, 'chau.lm224265@sis.demo.edu.vn',   '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Lê Minh Châu',     NULL, 'ACTIVE', 0, NULL, 0),
  (33, 'hang.pt224297@sis.demo.edu.vn',   '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Phạm Thu Hằng',    NULL, 'ACTIVE', 0, NULL, 0),
  (34, 'khai.dq224329@sis.demo.edu.vn',   '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Đỗ Quang Khải',    NULL, 'ACTIVE', 0, NULL, 0),
  (35, 'vy.vt224361@sis.demo.edu.vn',     '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Vũ Thảo Vy',       NULL, 'ACTIVE', 0, NULL, 0),
  (36, 'thang.bd224393@sis.demo.edu.vn',  '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Bùi Đức Thắng',    NULL, 'ACTIVE', 0, NULL, 0),
  (37, 'anh.hm224425@sis.demo.edu.vn',    '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Hoàng Mai Anh',    NULL, 'ACTIVE', 0, NULL, 0),
  (38, 'kiet.nt224457@sis.demo.edu.vn',   '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Ngô Tuấn Kiệt',    NULL, 'ACTIVE', 0, NULL, 0);

INSERT INTO user_roles (user_id, role_id) VALUES
  (30, 1), (31, 1), (32, 1), (33, 1), (34, 1), (35, 1), (36, 1), (37, 1), (38, 1);

INSERT INTO student_profiles (user_id, student_code, class_name, cohort, department_id) VALUES
  (30, '20224201', 'IT1-02 K67',    'K67', 1),
  (31, '20224233', 'IT-E6 01 K67',  'K67', 1),
  (32, '20224265', 'IT1-01 K67',    'K67', 1),
  (33, '20224297', 'IT2-01 K67',    'K67', 2),
  (34, '20224329', 'IT2-02 K67',    'K67', 2),
  (35, '20224361', 'IT-E7 01 K67',  'K67', 2),
  (36, '20224393', 'IT-E10 01 K67', 'K67', 1),
  (37, '20224425', 'IT-EP 01 K67',  'K67', 1),
  (38, '20224457', 'IT1-02 K67',    'K67', 1);

-- Đề tài đã có sinh viên làm: duyệt -> nhận sinh viên -> đóng (không còn hiện ở danh sách đăng ký)
INSERT INTO topics (id, period_id, department_id, lecturer_id, title, description, required_skills, max_students, status, created_at, updated_at) VALUES
  (28, 2, 1, 2,  'Thiết kế và xây dựng hệ thống Antivirus phòng chống virus máy tính',
       'Xây dựng bộ quét mã độc dựa trên chữ ký và hành vi, cơ chế cách ly tệp nghi ngờ và cập nhật cơ sở dữ liệu chữ ký.', 'C/C++, Python, phân tích mã độc', 1, 'APPROVED', '2026-11-24 09:00:00', '2026-11-26 09:00:00'),
  (29, 2, 1, 3,  'Ứng dụng LLM trong chatbot để đối phó kẻ lừa đảo',
       'Chatbot dùng mô hình ngôn ngữ lớn để nhận diện kịch bản lừa đảo qua tin nhắn và tự động trò chuyện kéo dài thời gian của kẻ lừa đảo.', 'Python, LLM, xử lý ngôn ngữ tự nhiên', 1, 'APPROVED', '2026-11-24 09:10:00', '2026-11-26 09:05:00'),
  (30, 2, 1, 5,  'Xây dựng công cụ phát hiện nguy cơ webshell trong hệ thống web',
       'Phát hiện webshell trên máy chủ web bằng kết hợp phân tích tĩnh mã nguồn và học máy trên nhật ký truy cập.', 'Python, PHP, học máy', 1, 'APPROVED', '2026-11-24 09:20:00', '2026-11-26 09:10:00'),
  (31, 2, 2, 13, 'Xây dựng hệ thống phát hiện ong vò vẽ',
       'Thiết bị nhúng gắn camera phát hiện ong vò vẽ bằng mô hình học sâu thu gọn, gửi cảnh báo về ứng dụng di động.', 'Hệ nhúng, Python, học sâu', 1, 'APPROVED', '2026-11-24 09:30:00', '2026-11-26 09:15:00'),
  (32, 2, 2, 6,  'Hệ thống quản lý camera giám sát an ninh',
       'Quản lý nhiều luồng camera, phát hiện sự kiện bất thường trên video và lưu trữ có chọn lọc.', 'Python, xử lý video, FFmpeg', 1, 'APPROVED', '2026-11-24 09:40:00', '2026-11-26 09:20:00'),
  (33, 2, 2, 13, 'Xây dựng hệ thống quản lý vào ra bằng thẻ RFID và mã QR',
       'Thiết bị đọc thẻ RFID và mã QR tại cửa ra vào, máy chủ lưu lịch sử và ứng dụng quản trị phân quyền theo khu vực.', 'Vi điều khiển, RFID, Node.js', 1, 'APPROVED', '2026-11-24 09:50:00', '2026-11-26 09:25:00'),
  (34, 2, 1, 2,  'Liquidity Optimization Application for AMM V3 on the Cosmos Ecosystem',
       'Ứng dụng tối ưu vị thế thanh khoản tập trung cho sàn AMM V3 trên hệ sinh thái Cosmos, mô phỏng lợi nhuận và rủi ro.', 'Go, CosmWasm, DeFi', 1, 'APPROVED', '2026-11-25 08:00:00', '2026-11-27 08:00:00'),
  (35, 2, 1, 4,  'Phát triển ứng dụng ví tiền điện tử tích hợp NFT và DeFi',
       'Ví tiền điện tử trên di động quản lý token, NFT và kết nối các giao thức DeFi; chú trọng an toàn khóa bí mật.', 'React Native, Solidity, Web3', 1, 'APPROVED', '2026-11-25 08:10:00', '2026-11-27 08:05:00'),
  (36, 2, 1, 2,  'Xây dựng hệ thống kí số dựa trên cơ sở PKI',
       'Hệ thống cấp phát chứng thư số nội bộ và ký số văn bản PDF dựa trên hạ tầng khóa công khai (PKI).', 'Java hoặc Python, mật mã, PKI', 1, 'APPROVED', '2026-11-25 08:20:00', '2026-11-27 08:10:00');

INSERT INTO topic_reviews (topic_id, reviewer_id, decision, note, created_at) VALUES
  (28, 2, 'APPROVED', NULL, '2026-11-26 09:00:00'), (29, 2, 'APPROVED', NULL, '2026-11-26 09:05:00'),
  (30, 2, 'APPROVED', NULL, '2026-11-26 09:10:00'), (31, 12, 'APPROVED', NULL, '2026-11-26 09:15:00'),
  (32, 12, 'APPROVED', NULL, '2026-11-26 09:20:00'), (33, 12, 'APPROVED', NULL, '2026-11-26 09:25:00'),
  (34, 2, 'APPROVED', NULL, '2026-11-27 08:00:00'), (35, 2, 'APPROVED', NULL, '2026-11-27 08:05:00'),
  (36, 2, 'APPROVED', NULL, '2026-11-27 08:10:00');

INSERT INTO topic_registrations (topic_id, student_id, preference_rank, status, decided_by, decision_note, decided_at, message, created_at) VALUES
  (28, 30, 1, 'APPROVED', 2,  NULL, '2026-12-06 10:00:00', NULL, '2026-12-06 07:00:00'),
  (29, 31, 1, 'APPROVED', 3,  NULL, '2026-12-06 10:05:00', NULL, '2026-12-06 07:01:00'),
  (30, 32, 1, 'APPROVED', 5,  NULL, '2026-12-06 10:10:00', NULL, '2026-12-06 07:02:00'),
  (31, 33, 1, 'APPROVED', 13, NULL, '2026-12-06 10:15:00', NULL, '2026-12-06 07:03:00'),
  (32, 34, 1, 'APPROVED', 6,  NULL, '2026-12-06 10:20:00', NULL, '2026-12-06 07:04:00'),
  (33, 35, 1, 'APPROVED', 13, NULL, '2026-12-06 10:25:00', NULL, '2026-12-06 07:05:00'),
  (34, 36, 1, 'APPROVED', 2,  NULL, '2026-12-06 10:30:00', NULL, '2026-12-06 07:06:00'),
  (35, 37, 1, 'APPROVED', 4,  NULL, '2026-12-06 10:35:00', NULL, '2026-12-06 07:07:00'),
  (36, 38, 1, 'APPROVED', 2,  NULL, '2026-12-06 10:40:00', NULL, '2026-12-06 07:08:00');

UPDATE topics SET status = 'CLOSED' WHERE id BETWEEN 28 AND 36;

INSERT INTO thesis_projects (id, topic_id, period_id, advisor_id, status) VALUES
  (5,  28, 2, 2,  'ELIGIBLE_FOR_DEFENSE'),
  (6,  29, 2, 3,  'ELIGIBLE_FOR_DEFENSE'),
  (7,  30, 2, 5,  'ELIGIBLE_FOR_DEFENSE'),
  (8,  31, 2, 13, 'ELIGIBLE_FOR_DEFENSE'),
  (9,  32, 2, 6,  'ELIGIBLE_FOR_DEFENSE'),
  (10, 33, 2, 13, 'ELIGIBLE_FOR_DEFENSE'),
  (11, 34, 2, 2,  'ELIGIBLE_FOR_DEFENSE'),
  (12, 35, 2, 4,  'ELIGIBLE_FOR_DEFENSE'),
  (13, 36, 2, 2,  'ELIGIBLE_FOR_DEFENSE');

INSERT INTO thesis_project_members (project_id, student_id, period_id) VALUES
  (5, 30, 2), (6, 31, 2), (7, 32, 2), (8, 33, 2), (9, 34, 2), (10, 35, 2), (11, 36, 2), (12, 37, 2), (13, 38, 2);

-- Báo cáo cuối kỳ đã duyệt: điều kiện để GVHD xác nhận "Đủ điều kiện bảo vệ" (Sprint 4)
INSERT INTO progress_reports (id, project_id, milestone_id, report_type, version_no, submitted_by, title, content, status, feedback, reviewed_by, reviewed_at, submitted_at) VALUES
  (6,  5,  NULL, 'FINAL', 1, 30, 'Báo cáo tổng kết đồ án tốt nghiệp', 'Toàn văn báo cáo và mã nguồn.', 'APPROVED', 'Đủ điều kiện bảo vệ.', 2,  '2026-12-12 09:00:00', '2026-12-11 20:00:00'),
  (7,  6,  NULL, 'FINAL', 1, 31, 'Báo cáo tổng kết đồ án tốt nghiệp', 'Toàn văn báo cáo và mã nguồn.', 'APPROVED', 'Đủ điều kiện bảo vệ.', 3,  '2026-12-12 09:05:00', '2026-12-11 20:05:00'),
  (8,  7,  NULL, 'FINAL', 1, 32, 'Báo cáo tổng kết đồ án tốt nghiệp', 'Toàn văn báo cáo và mã nguồn.', 'APPROVED', 'Đủ điều kiện bảo vệ.', 5,  '2026-12-12 09:10:00', '2026-12-11 20:10:00'),
  (9,  8,  NULL, 'FINAL', 1, 33, 'Báo cáo tổng kết đồ án tốt nghiệp', 'Toàn văn báo cáo và mã nguồn.', 'APPROVED', 'Đủ điều kiện bảo vệ.', 13, '2026-12-12 09:15:00', '2026-12-11 20:15:00'),
  (10, 9,  NULL, 'FINAL', 1, 34, 'Báo cáo tổng kết đồ án tốt nghiệp', 'Toàn văn báo cáo và mã nguồn.', 'APPROVED', 'Đủ điều kiện bảo vệ.', 6,  '2026-12-12 09:20:00', '2026-12-11 20:20:00'),
  (11, 10, NULL, 'FINAL', 1, 35, 'Báo cáo tổng kết đồ án tốt nghiệp', 'Toàn văn báo cáo và mã nguồn.', 'APPROVED', 'Đủ điều kiện bảo vệ.', 13, '2026-12-12 09:25:00', '2026-12-11 20:25:00'),
  (12, 11, NULL, 'FINAL', 1, 36, 'Báo cáo tổng kết đồ án tốt nghiệp', 'Toàn văn báo cáo và mã nguồn.', 'APPROVED', 'Đủ điều kiện bảo vệ.', 2,  '2026-12-12 09:30:00', '2026-12-11 20:30:00'),
  (13, 12, NULL, 'FINAL', 1, 37, 'Báo cáo tổng kết đồ án tốt nghiệp', 'Toàn văn báo cáo và mã nguồn.', 'APPROVED', 'Đủ điều kiện bảo vệ.', 4,  '2026-12-12 09:35:00', '2026-12-11 20:35:00'),
  (14, 13, NULL, 'FINAL', 1, 38, 'Báo cáo tổng kết đồ án tốt nghiệp', 'Toàn văn báo cáo và mã nguồn.', 'APPROVED', 'Đủ điều kiện bảo vệ.', 2,  '2026-12-12 09:40:00', '2026-12-11 20:40:00');

INSERT INTO report_attachments (report_id, kind, url) VALUES
  (6, 'LINK', 'https://github.com/example-team/antivirus'),      (7, 'LINK', 'https://github.com/example-team/scam-chatbot'),
  (8, 'LINK', 'https://github.com/example-team/webshell-detector'), (9, 'LINK', 'https://github.com/example-team/hornet-detector'),
  (10, 'LINK', 'https://github.com/example-team/camera-manager'), (11, 'LINK', 'https://github.com/example-team/rfid-access'),
  (12, 'LINK', 'https://github.com/example-team/amm-v3-cosmos'),  (13, 'LINK', 'https://github.com/example-team/nft-defi-wallet'),
  (14, 'LINK', 'https://github.com/example-team/pki-signing');

-- ---------- Chủ đề của từng đề tài ----------
-- Gán TRƯỚC khi xếp hội đồng: trigger trg_defense_sessions_bi kiểm R4b (một hội đồng một khoa, khoa = khoa của chủ đề),
-- nên dữ liệu mẫu sai khoa sẽ báo lỗi ngay khi nạp. Đề tài 2 (Quản lý đồ án) nằm trong ATKGS01 (KTMT) nên xếp vào
-- An toàn không gian số.
UPDATE topics SET theme_id = CASE
  WHEN id IN (7, 26, 27, 31, 32, 33)         THEN 1  -- AIoT
  WHEN id IN (2, 18, 19, 28, 29, 30, 36)     THEN 2  -- An toàn không gian số
  WHEN id IN (3, 10, 34, 35)                 THEN 3  -- Blockchain
  WHEN id IN (11, 21)                        THEN 4  -- Trí tuệ nhân tạo
  WHEN id IN (5, 6, 9, 15, 16, 17)           THEN 5  -- Thị giác máy tính
  WHEN id IN (4, 12, 13, 14)                 THEN 6  -- Đồ họa, trò chơi, VR
  WHEN id IN (8, 22, 23, 24)                 THEN 7  -- Viễn thám
  ELSE 8                                             -- Công nghệ phần mềm (1, 20, 25)
END;

-- ---------- Hội đồng bảo vệ ----------
-- Giáo vụ (id 7) lập. ATKGS01 (An toàn không gian số -> KTMT) do Chủ nhiệm khoa KTMT (id 46) chốt: approved_by
-- tạm ghi 2, đổi sang 46 ở cuối mục Sprint 5 (tài khoản 46 tạo sau). GVHD của các đồ án KHÔNG ngồi hội đồng tương ứng (R6).
INSERT INTO defense_councils (id, period_id, code, name, room_id, start_at, end_at, status, created_by, approved_by, approved_at) VALUES
  (1, 2, 'ATKGS01', 'Hội đồng An toàn không gian số 01',   1, '2027-01-06 08:00:00', '2027-01-06 11:40:00', 'APPROVED', 7, 2, '2026-12-12 10:00:00'),
  (2, 2, 'AIOT01',  'Hội đồng Trí tuệ nhân tạo và IoT 01', 2, '2027-01-07 08:00:00', '2027-01-07 11:40:00', 'DRAFT',    7, NULL, NULL);

INSERT INTO council_members (council_id, lecturer_id, role) VALUES
  (1, 12, 'CHAIR'), (1, 4, 'SECRETARY'), (1, 6, 'MEMBER'),
  (2, 2,  'CHAIR'), (2, 5, 'SECRETARY'), (2, 3, 'MEMBER');

-- Mỗi lượt 40 phút, xếp liên tiếp (R7)
INSERT INTO defense_sessions (council_id, project_id, reviewer_id, order_no, start_at, end_at) VALUES
  (1, 1,  5,  1, '2027-01-06 08:00:00', '2027-01-06 08:40:00'),   -- Quản lý đồ án (GVHD thanh.nt) - PB oanh.nt
  (1, 5,  3,  2, '2027-01-06 08:40:00', '2027-01-06 09:20:00'),   -- Antivirus (GVHD duc.tv) - PB thanh.nt
  (1, 6,  2,  3, '2027-01-06 09:20:00', '2027-01-06 10:00:00'),   -- Chatbot LLM (GVHD thanh.nt) - PB duc.tv
  (1, 7,  2,  4, '2027-01-06 10:00:00', '2027-01-06 10:40:00'),   -- Webshell (GVHD oanh.nt) - PB duc.tv
  (2, 8,  6,  1, '2027-01-07 08:00:00', '2027-01-07 08:40:00'),   -- Ong vò vẽ (GVHD vui.lb) - PB lan.nth
  (2, 9,  13, 2, '2027-01-07 08:40:00', '2027-01-07 09:20:00'),   -- Camera giám sát (GVHD lan.nth) - PB vui.lb
  (2, 10, 12, 3, '2027-01-07 09:20:00', '2027-01-07 10:00:00');   -- RFID & QR (GVHD vui.lb) - PB ngoc.tn

-- ---------- Phiếu điểm ATKGS01 (một điểm tổng 0–10 + nhận xét; rubric 1 HD, 2 PB, 3 HĐ) ----------
-- Lê Minh Châu (32) còn thiếu: điểm phản biện của duc.tv (đang NHÁP) và điểm bảo vệ của lan.nth (chưa chấm).
INSERT INTO grades (project_id, student_id, rubric_id, grader_role, grader_id, total_score, comment, status, submitted_at) VALUES
  (1, 8,  1, 'ADVISOR',  3,  8.50, 'Làm việc chủ động, tiến độ đều.',                     'SUBMITTED', '2026-12-12 09:00:00'),
  (1, 8,  2, 'REVIEWER', 5,  7.00, 'Giải pháp hợp lý, cần bổ sung đánh giá thực nghiệm.', 'SUBMITTED', '2026-12-12 09:10:00'),
  (1, 8,  3, 'COUNCIL',  12, 8.20, 'Trình bày mạch lạc, trả lời tốt câu hỏi.',            'SUBMITTED', '2026-12-12 09:20:00'),
  (1, 8,  3, 'COUNCIL',  4,  8.00, 'Hệ thống hoàn thiện, CSDL chặt chẽ.',                 'SUBMITTED', '2026-12-12 09:21:00'),
  (1, 8,  3, 'COUNCIL',  6,  8.40, NULL,                                                  'SUBMITTED', '2026-12-12 09:22:00'),
  (1, 9,  1, 'ADVISOR',  3,  8.00, 'Hoàn thành tốt phần xác thực và phân quyền.',         'SUBMITTED', '2026-12-12 09:01:00'),
  (1, 9,  2, 'REVIEWER', 5,  7.50, NULL,                                                  'SUBMITTED', '2026-12-12 09:11:00'),
  (1, 9,  3, 'COUNCIL',  12, 7.80, NULL,                                                  'SUBMITTED', '2026-12-12 09:23:00'),
  (1, 9,  3, 'COUNCIL',  4,  8.00, NULL,                                                  'SUBMITTED', '2026-12-12 09:24:00'),
  (1, 9,  3, 'COUNCIL',  6,  7.60, NULL,                                                  'SUBMITTED', '2026-12-12 09:25:00'),
  (5, 30, 1, 'ADVISOR',  2,  8.00, 'Nắm chắc kiến thức phân tích mã độc.',                'SUBMITTED', '2026-12-12 09:02:00'),
  (5, 30, 2, 'REVIEWER', 3,  7.50, 'Cần so sánh với các phần mềm diệt virus hiện có.',    'SUBMITTED', '2026-12-12 09:12:00'),
  (5, 30, 3, 'COUNCIL',  12, 8.00, NULL,                                                  'SUBMITTED', '2026-12-12 09:26:00'),
  (5, 30, 3, 'COUNCIL',  4,  7.50, NULL,                                                  'SUBMITTED', '2026-12-12 09:27:00'),
  (5, 30, 3, 'COUNCIL',  6,  8.00, NULL,                                                  'SUBMITTED', '2026-12-12 09:28:00'),
  (6, 31, 1, 'ADVISOR',  3,  9.00, 'Chủ động đề xuất kịch bản thử nghiệm thực tế.',       'SUBMITTED', '2026-12-12 09:03:00'),
  (6, 31, 2, 'REVIEWER', 2,  8.50, 'Kết quả tốt, nên công bố bộ dữ liệu kịch bản.',       'SUBMITTED', '2026-12-12 09:13:00'),
  (6, 31, 3, 'COUNCIL',  12, 9.00, NULL,                                                  'SUBMITTED', '2026-12-12 09:29:00'),
  (6, 31, 3, 'COUNCIL',  4,  8.80, NULL,                                                  'SUBMITTED', '2026-12-12 09:30:00'),
  (6, 31, 3, 'COUNCIL',  6,  9.20, NULL,                                                  'SUBMITTED', '2026-12-12 09:31:00'),
  (7, 32, 1, 'ADVISOR',  5,  7.50, 'Tiến độ ổn, phần đánh giá còn mỏng.',                 'SUBMITTED', '2026-12-12 09:04:00'),
  (7, 32, 2, 'REVIEWER', 2,  7.00, 'Đang hoàn thiện nhận xét phản biện.',                 'DRAFT',     NULL),
  (7, 32, 3, 'COUNCIL',  12, 7.50, NULL,                                                  'SUBMITTED', '2026-12-12 09:32:00'),
  (7, 32, 3, 'COUNCIL',  4,  7.00, NULL,                                                  'SUBMITTED', '2026-12-12 09:33:00');

INSERT INTO notifications (user_id, type, title, body, ref_type, ref_id, is_read) VALUES
  (30, 'DEFENSE_SCHEDULED', 'Lịch bảo vệ chính thức', 'Hội đồng ATKGS01 đã được chốt: 06/01/2027 08:00–11:40, phòng D6-101. Xem chi tiết ở trang Lịch bảo vệ.', 'DEFENSE_COUNCIL', 1, 0),
  (31, 'DEFENSE_SCHEDULED', 'Lịch bảo vệ chính thức', 'Hội đồng ATKGS01 đã được chốt: 06/01/2027 08:00–11:40, phòng D6-101. Xem chi tiết ở trang Lịch bảo vệ.', 'DEFENSE_COUNCIL', 1, 0),
  (32, 'DEFENSE_SCHEDULED', 'Lịch bảo vệ chính thức', 'Hội đồng ATKGS01 đã được chốt: 06/01/2027 08:00–11:40, phòng D6-101. Xem chi tiết ở trang Lịch bảo vệ.', 'DEFENSE_COUNCIL', 1, 0),
  (12, 'DEFENSE_SCHEDULED', 'Bạn là Chủ tịch hội đồng ATKGS01', '06/01/2027 08:00–11:40, phòng D6-101. Chốt điểm khi các thành viên đã chấm đủ.', 'DEFENSE_COUNCIL', 1, 0);

-- =====================================================================
--  SPRINT 5 (bổ sung) - THÊM GIẢNG VIÊN & ĐỒ ÁN CHỜ XẾP HỘI ĐỒNG
--  9 giảng viên theo trang "Định hướng đề tài" (số 8–16); tên đề tài theo các hội đồng
--  Blockchain01, Blockchain02, Dinhvi, DLL. Sinh viên là tên demo.
--  -> 14 đồ án đủ điều kiện chưa có lịch: giáo vụ lập được 4 hội đồng theo chủ đề.
-- =====================================================================
INSERT INTO departments (id, code, name) VALUES (3, 'DS', 'Bộ môn Khoa học dữ liệu');

INSERT INTO topic_themes (id, code, name, faculty_id, sort_order) VALUES
  (9,  'DLL',    'Dữ liệu lớn và khai phá dữ liệu', 1, 9),
  (10, 'DINHVI', 'Định vị và mạng cảm biến',        2, 10);

INSERT INTO users (id, email, password_hash, full_name, phone, status, failed_login_count, locked_until, must_change_password) VALUES
  (39, 'dung.ct@demo.edu.vn',    '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Cao Tuấn Dũng',        '0900000039', 'ACTIVE', 0, NULL, 0),
  (40, 'hung.tt@demo.edu.vn',    '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Trần Thế Hùng',        '0900000040', 'ACTIVE', 0, NULL, 0),
  (41, 'phuong.nh@demo.edu.vn',  '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Nguyễn Hồng Phương',   '0900000041', 'ACTIVE', 0, NULL, 0),
  (42, 'hieu.nk@demo.edu.vn',    '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Nguyễn Kiêm Hiếu',     '0900000042', 'ACTIVE', 0, NULL, 0),
  (43, 'trang.ntt@demo.edu.vn',  '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Nguyễn Thị Thu Trang', '0900000043', 'ACTIVE', 0, NULL, 0),
  (44, 'trung.nt@demo.edu.vn',   '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Ngô Thành Trung',      '0900000044', 'ACTIVE', 0, NULL, 0),
  (45, 'thuan.nd@demo.edu.vn',   '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Nguyễn Đình Thuận',    '0900000045', 'ACTIVE', 0, NULL, 0),
  (46, 'vinh.lt@demo.edu.vn',    '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Lã Thế Vinh',          '0900000046', 'ACTIVE', 0, NULL, 0),
  (47, 'hiep.hv@demo.edu.vn',    '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Hoàng Văn Hiệp',       '0900000047', 'ACTIVE', 0, NULL, 0),
  (48, 'minh.dq224601@sis.demo.edu.vn',  '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Đào Quang Minh',  NULL, 'ACTIVE', 0, NULL, 0),
  (49, 'linh.pk224633@sis.demo.edu.vn',  '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Phan Khánh Linh', NULL, 'ACTIVE', 0, NULL, 0),
  (50, 'bao.tg224665@sis.demo.edu.vn',   '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Trương Gia Bảo',  NULL, 'ACTIVE', 0, NULL, 0),
  (51, 'huong.lt224697@sis.demo.edu.vn', '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Lê Thu Hương',    NULL, 'ACTIVE', 0, NULL, 0),
  (52, 'tai.nd224729@sis.demo.edu.vn',   '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Nguyễn Đức Tài',  NULL, 'ACTIVE', 0, NULL, 0),
  (53, 'ngoc.hb224761@sis.demo.edu.vn',  '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Hồ Bảo Ngọc',     NULL, 'ACTIVE', 0, NULL, 0),
  (54, 'phuc.vh224793@sis.demo.edu.vn',  '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Vũ Hoàng Phúc',   NULL, 'ACTIVE', 0, NULL, 0),
  (55, 'phuong.dm224825@sis.demo.edu.vn','$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Đinh Mai Phương', NULL, 'ACTIVE', 0, NULL, 0),
  (56, 'anh.lt224857@sis.demo.edu.vn',   '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Lương Tuấn Anh',  NULL, 'ACTIVE', 0, NULL, 0),
  (57, 'hieu.km224889@sis.demo.edu.vn',  '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Kiều Minh Hiếu',  NULL, 'ACTIVE', 0, NULL, 0),
  (58, 'giang.tt224921@sis.demo.edu.vn', '$2b$10$AdCNYR2CTjpsypjen.AFWOAf.tgsBLzmeVtg.l2KpsTamVmOtqtam', 'Tạ Thu Giang',    NULL, 'ACTIVE', 0, NULL, 0);

INSERT INTO user_roles (user_id, role_id) VALUES
  (39, 2), (39, 3),          -- Cao Tuấn Dũng: GV kiêm Chủ nhiệm Bộ môn Khoa học dữ liệu
  (40, 2), (41, 2), (42, 2), (43, 2), (44, 2), (45, 2), (46, 2), (47, 2),
  (48, 1), (49, 1), (50, 1), (51, 1), (52, 1), (53, 1), (54, 1), (55, 1), (56, 1), (57, 1), (58, 1);

-- Chủ nhiệm khoa: giảng viên kiêm (vai trò gán cho demo). Nguyễn Hồng Phương -> KHMT, Lã Thế Vinh -> KTMT
INSERT INTO user_roles (user_id, role_id) VALUES (41, 6), (46, 6);
UPDATE faculties SET head_id = 41 WHERE id = 1;
UPDATE faculties SET head_id = 46 WHERE id = 2;
UPDATE defense_councils SET approved_by = 46 WHERE id = 1;
INSERT INTO notifications (user_id, type, title, body, ref_type, ref_id, is_read) VALUES
  (46, 'COUNCIL_PENDING', 'Có hội đồng chờ chốt lịch', 'Giáo vụ đã lập hội đồng AIOT01. Xem lại rồi bấm Chốt lịch ở trang Hội đồng bảo vệ.', 'DEFENSE_COUNCIL', 2, 0);

INSERT INTO lecturer_profiles (user_id, lecturer_code, academic_title, expertise, department_id) VALUES
  (39, 'GV008', NULL, 'Agentic AI, mô hình ngôn ngữ lớn, đồ thị tri thức, chatbot',        3),
  (40, 'GV009', NULL, 'Tối ưu hóa, mô hình ngôn ngữ lớn, hệ gợi ý, học tăng cường',       3),
  (41, 'GV010', NULL, 'Khai phá dữ liệu, hệ gợi ý sản phẩm, lập trình ứng dụng',          3),
  (42, 'GV011', NULL, 'Xử lý ngôn ngữ tự nhiên, khai phá văn bản',                        3),
  (43, 'GV012', NULL, 'Kiểm thử phần mềm, xử lý tiếng nói tiếng Việt',                    3),
  (44, 'GV013', NULL, 'Thị giác máy tính 3D, sinh trắc học, đồ họa máy tính',             2),
  (45, 'GV014', NULL, 'IoT, định vị vệ tinh (GNSS), hệ thống lập trình trực tuyến',       2),
  (46, 'GV015', NULL, 'Định vị dẫn đường, hệ nhúng Android, điều tra số',                 2),
  (47, 'GV016', NULL, 'Định vị GPS, xử lý tín hiệu số, giám sát phương tiện',             2);

INSERT INTO student_profiles (user_id, student_code, class_name, cohort, department_id) VALUES
  (48, '20224601', 'IT1-01 K67',    'K67', 1), (49, '20224633', 'IT-E6 01 K67',  'K67', 3),
  (50, '20224665', 'IT1-02 K67',    'K67', 1), (51, '20224697', 'IT-E10 01 K67', 'K67', 3),
  (52, '20224729', 'IT1-01 K67',    'K67', 1), (53, '20224761', 'IT-EP 01 K67',  'K67', 3),
  (54, '20224793', 'IT2-01 K67',    'K67', 2), (55, '20224825', 'IT2-02 K67',    'K67', 2),
  (56, '20224857', 'IT-E7 01 K67',  'K67', 3), (57, '20224889', 'IT1-02 K67',    'K67', 3),
  (58, '20224921', 'IT-E6 01 K67',  'K67', 3);

INSERT INTO topics (id, period_id, department_id, lecturer_id, theme_id, title, description, required_skills, max_students, status, created_at, updated_at) VALUES
  (37, 2, 1, 2,  3,  'Xây dựng website thương mại điện tử ứng dụng công nghệ blockchain',
       'Website bán hàng thanh toán bằng tiền mã hóa, lưu lịch sử đơn hàng trên blockchain để minh bạch và chống sửa đổi.', 'Solidity, Web3, ReactJS', 1, 'APPROVED', '2026-11-25 09:00:00', '2026-11-27 09:00:00'),
  (38, 2, 3, 40, 3,  'Development of a Multi-Factor Scoring Model for Evaluating Investment Potential of NFTs',
       'Mô hình chấm điểm nhiều yếu tố (thanh khoản, cộng đồng, độ hiếm, lịch sử giao dịch) để đánh giá tiềm năng đầu tư của NFT.', 'Python, học máy, dữ liệu on-chain', 1, 'APPROVED', '2026-11-25 09:10:00', '2026-11-27 09:05:00'),
  (39, 2, 3, 41, 3,  'Hệ thống NFT marketplace trên mạng SUI',
       'Sàn giao dịch NFT trên blockchain SUI: đúc, niêm yết, đấu giá và mua bán NFT bằng hợp đồng thông minh Move.', 'Move, SUI, TypeScript', 1, 'APPROVED', '2026-11-25 09:20:00', '2026-11-27 09:10:00'),
  (40, 2, 3, 39, 3,  'Phát triển ứng dụng đa nền tảng để sáng tác, đầu tư và chia sẻ truyện sử dụng công nghệ AI và Blockchain',
       'Ứng dụng cho phép sáng tác truyện với trợ giúp của AI, phát hành chương truyện dưới dạng NFT và chia sẻ doanh thu cho người đầu tư.', 'Flutter, LLM, Solidity', 1, 'APPROVED', '2026-11-25 09:30:00', '2026-11-27 09:15:00'),
  (41, 2, 1, 2,  3,  'Xây dựng hệ thống giao dịch phi tập trung Tokens và NFTs',
       'Sàn giao dịch phi tập trung hỗ trợ hoán đổi token và mua bán NFT, cung cấp thanh khoản theo mô hình AMM.', 'Solidity, Ethereum, ReactJS', 1, 'APPROVED', '2026-11-25 09:40:00', '2026-11-27 09:20:00'),
  (42, 2, 3, 43, 3,  'Manage License and Storage of Digital Assets Dapp',
       'Ứng dụng phi tập trung quản lý giấy phép sử dụng và lưu trữ tài sản số trên IPFS, kiểm thử tự động hợp đồng thông minh.', 'Solidity, IPFS, kiểm thử tự động', 1, 'APPROVED', '2026-11-25 09:50:00', '2026-11-27 09:25:00'),
  (43, 2, 2, 46, 10, 'Thiết bị giám sát hành trình tích hợp chống giả mạo tín hiệu định vị GNSS',
       'Thiết bị giám sát hành trình cho phương tiện, phát hiện tín hiệu GNSS bị giả mạo (spoofing) và cảnh báo về máy chủ.', 'Hệ nhúng, GNSS, xử lý tín hiệu', 1, 'APPROVED', '2026-11-26 08:00:00', '2026-11-28 08:00:00'),
  (44, 2, 2, 47, 10, 'Giải thuật heuristic giải bài toán Q bao phủ và Q kết nối trong mạng cảm biến không dây',
       'Đề xuất giải thuật heuristic bố trí nút cảm biến sao cho mỗi mục tiêu được Q cảm biến bao phủ và mạng giữ Q đường kết nối.', 'C++ hoặc Python, giải thuật, mô phỏng mạng', 1, 'APPROVED', '2026-11-26 08:10:00', '2026-11-28 08:05:00'),
  (45, 2, 3, 42, 9,  'Developing a Chatbot for recruitment data on social network',
       'Thu thập tin tuyển dụng từ mạng xã hội, chuẩn hóa dữ liệu và xây dựng chatbot hỏi đáp việc làm bằng xử lý ngôn ngữ tự nhiên.', 'Python, NLP, crawler', 1, 'APPROVED', '2026-11-26 08:20:00', '2026-11-28 08:10:00'),
  (46, 2, 3, 41, 9,  'Xây dựng hệ thống hồ dữ liệu phân tích dữ liệu chuyến bay sử dụng các thành phần của hệ sinh thái Hadoop',
       'Hồ dữ liệu (data lake) cho dữ liệu chuyến bay với HDFS, Spark, Hive; trực quan hóa chỉ số đúng giờ và trễ chuyến.', 'Hadoop, Spark, Hive', 1, 'APPROVED', '2026-11-26 08:30:00', '2026-11-28 08:15:00'),
  (47, 2, 3, 40, 9,  'Product Recommendation System on E-Commerce Platforms Based on Big Data',
       'Hệ gợi ý sản phẩm cho sàn thương mại điện tử trên dữ liệu lớn: lọc cộng tác, mô hình học sâu, đánh giá ngoại tuyến và trực tuyến.', 'Spark, Python, hệ gợi ý', 1, 'APPROVED', '2026-11-26 08:40:00', '2026-11-28 08:20:00');

INSERT INTO topic_reviews (topic_id, reviewer_id, decision, note, created_at) VALUES
  (37, 2, 'APPROVED', NULL, '2026-11-27 09:00:00'), (38, 39, 'APPROVED', NULL, '2026-11-27 09:05:00'),
  (39, 39, 'APPROVED', NULL, '2026-11-27 09:10:00'), (40, 2, 'APPROVED', NULL, '2026-11-27 09:15:00'),
  (41, 2, 'APPROVED', NULL, '2026-11-27 09:20:00'), (42, 39, 'APPROVED', NULL, '2026-11-27 09:25:00'),
  (43, 12, 'APPROVED', NULL, '2026-11-28 08:00:00'), (44, 12, 'APPROVED', NULL, '2026-11-28 08:05:00'),
  (45, 39, 'APPROVED', NULL, '2026-11-28 08:10:00'), (46, 39, 'APPROVED', NULL, '2026-11-28 08:15:00'),
  (47, 39, 'APPROVED', NULL, '2026-11-28 08:20:00');

INSERT INTO topic_registrations (topic_id, student_id, preference_rank, status, decided_by, decision_note, decided_at, message, created_at) VALUES
  (37, 48, 1, 'APPROVED', 2,  NULL, '2026-12-06 11:00:00', NULL, '2026-12-06 07:10:00'),
  (38, 49, 1, 'APPROVED', 40, NULL, '2026-12-06 11:05:00', NULL, '2026-12-06 07:11:00'),
  (39, 50, 1, 'APPROVED', 41, NULL, '2026-12-06 11:10:00', NULL, '2026-12-06 07:12:00'),
  (40, 51, 1, 'APPROVED', 39, NULL, '2026-12-06 11:15:00', NULL, '2026-12-06 07:13:00'),
  (41, 52, 1, 'APPROVED', 2,  NULL, '2026-12-06 11:20:00', NULL, '2026-12-06 07:14:00'),
  (42, 53, 1, 'APPROVED', 43, NULL, '2026-12-06 11:25:00', NULL, '2026-12-06 07:15:00'),
  (43, 54, 1, 'APPROVED', 46, NULL, '2026-12-06 11:30:00', NULL, '2026-12-06 07:16:00'),
  (44, 55, 1, 'APPROVED', 47, NULL, '2026-12-06 11:35:00', NULL, '2026-12-06 07:17:00'),
  (45, 56, 1, 'APPROVED', 42, NULL, '2026-12-06 11:40:00', NULL, '2026-12-06 07:18:00'),
  (46, 57, 1, 'APPROVED', 41, NULL, '2026-12-06 11:45:00', NULL, '2026-12-06 07:19:00'),
  (47, 58, 1, 'APPROVED', 40, NULL, '2026-12-06 11:50:00', NULL, '2026-12-06 07:20:00');

UPDATE topics SET status = 'CLOSED' WHERE id BETWEEN 37 AND 47;

INSERT INTO thesis_projects (id, topic_id, period_id, advisor_id, status) VALUES
  (14, 37, 2, 2,  'ELIGIBLE_FOR_DEFENSE'), (15, 38, 2, 40, 'ELIGIBLE_FOR_DEFENSE'),
  (16, 39, 2, 41, 'ELIGIBLE_FOR_DEFENSE'), (17, 40, 2, 39, 'ELIGIBLE_FOR_DEFENSE'),
  (18, 41, 2, 2,  'ELIGIBLE_FOR_DEFENSE'), (19, 42, 2, 43, 'ELIGIBLE_FOR_DEFENSE'),
  (20, 43, 2, 46, 'ELIGIBLE_FOR_DEFENSE'), (21, 44, 2, 47, 'ELIGIBLE_FOR_DEFENSE'),
  (22, 45, 2, 42, 'ELIGIBLE_FOR_DEFENSE'), (23, 46, 2, 41, 'ELIGIBLE_FOR_DEFENSE'),
  (24, 47, 2, 40, 'ELIGIBLE_FOR_DEFENSE');

INSERT INTO thesis_project_members (project_id, student_id, period_id) VALUES
  (14, 48, 2), (15, 49, 2), (16, 50, 2), (17, 51, 2), (18, 52, 2), (19, 53, 2),
  (20, 54, 2), (21, 55, 2), (22, 56, 2), (23, 57, 2), (24, 58, 2);

INSERT INTO progress_reports (id, project_id, milestone_id, report_type, version_no, submitted_by, title, content, status, feedback, reviewed_by, reviewed_at, submitted_at) VALUES
  (15, 14, NULL, 'FINAL', 1, 48, 'Báo cáo tổng kết đồ án tốt nghiệp', 'Toàn văn báo cáo và mã nguồn.', 'APPROVED', 'Đủ điều kiện bảo vệ.', 2,  '2026-12-12 10:00:00', '2026-12-11 21:00:00'),
  (16, 15, NULL, 'FINAL', 1, 49, 'Báo cáo tổng kết đồ án tốt nghiệp', 'Toàn văn báo cáo và mã nguồn.', 'APPROVED', 'Đủ điều kiện bảo vệ.', 40, '2026-12-12 10:05:00', '2026-12-11 21:05:00'),
  (17, 16, NULL, 'FINAL', 1, 50, 'Báo cáo tổng kết đồ án tốt nghiệp', 'Toàn văn báo cáo và mã nguồn.', 'APPROVED', 'Đủ điều kiện bảo vệ.', 41, '2026-12-12 10:10:00', '2026-12-11 21:10:00'),
  (18, 17, NULL, 'FINAL', 1, 51, 'Báo cáo tổng kết đồ án tốt nghiệp', 'Toàn văn báo cáo và mã nguồn.', 'APPROVED', 'Đủ điều kiện bảo vệ.', 39, '2026-12-12 10:15:00', '2026-12-11 21:15:00'),
  (19, 18, NULL, 'FINAL', 1, 52, 'Báo cáo tổng kết đồ án tốt nghiệp', 'Toàn văn báo cáo và mã nguồn.', 'APPROVED', 'Đủ điều kiện bảo vệ.', 2,  '2026-12-12 10:20:00', '2026-12-11 21:20:00'),
  (20, 19, NULL, 'FINAL', 1, 53, 'Báo cáo tổng kết đồ án tốt nghiệp', 'Toàn văn báo cáo và mã nguồn.', 'APPROVED', 'Đủ điều kiện bảo vệ.', 43, '2026-12-12 10:25:00', '2026-12-11 21:25:00'),
  (21, 20, NULL, 'FINAL', 1, 54, 'Báo cáo tổng kết đồ án tốt nghiệp', 'Toàn văn báo cáo và mã nguồn.', 'APPROVED', 'Đủ điều kiện bảo vệ.', 46, '2026-12-12 10:30:00', '2026-12-11 21:30:00'),
  (22, 21, NULL, 'FINAL', 1, 55, 'Báo cáo tổng kết đồ án tốt nghiệp', 'Toàn văn báo cáo và mã nguồn.', 'APPROVED', 'Đủ điều kiện bảo vệ.', 47, '2026-12-12 10:35:00', '2026-12-11 21:35:00'),
  (23, 22, NULL, 'FINAL', 1, 56, 'Báo cáo tổng kết đồ án tốt nghiệp', 'Toàn văn báo cáo và mã nguồn.', 'APPROVED', 'Đủ điều kiện bảo vệ.', 42, '2026-12-12 10:40:00', '2026-12-11 21:40:00'),
  (24, 23, NULL, 'FINAL', 1, 57, 'Báo cáo tổng kết đồ án tốt nghiệp', 'Toàn văn báo cáo và mã nguồn.', 'APPROVED', 'Đủ điều kiện bảo vệ.', 41, '2026-12-12 10:45:00', '2026-12-11 21:45:00'),
  (25, 24, NULL, 'FINAL', 1, 58, 'Báo cáo tổng kết đồ án tốt nghiệp', 'Toàn văn báo cáo và mã nguồn.', 'APPROVED', 'Đủ điều kiện bảo vệ.', 40, '2026-12-12 10:50:00', '2026-12-11 21:50:00');

INSERT INTO report_attachments (report_id, kind, url) VALUES
  (15, 'LINK', 'https://github.com/example-team/blockchain-ecommerce'), (16, 'LINK', 'https://github.com/example-team/nft-scoring'),
  (17, 'LINK', 'https://github.com/example-team/sui-nft-marketplace'),  (18, 'LINK', 'https://github.com/example-team/ai-story-nft'),
  (19, 'LINK', 'https://github.com/example-team/dex-tokens-nfts'),      (20, 'LINK', 'https://github.com/example-team/digital-asset-dapp'),
  (21, 'LINK', 'https://github.com/example-team/gnss-anti-spoofing'),   (22, 'LINK', 'https://github.com/example-team/q-coverage-wsn'),
  (23, 'LINK', 'https://github.com/example-team/recruit-chatbot'),      (24, 'LINK', 'https://github.com/example-team/flight-data-lake'),
  (25, 'LINK', 'https://github.com/example-team/bigdata-recsys');
