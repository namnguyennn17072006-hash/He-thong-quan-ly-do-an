-- Dữ liệu tham chiếu (bắt buộc cho mọi môi trường): vai trò + ma trận quyền.
-- Sinh từ sheet 'Danh sách Tác nhân' và 'RBAC Matrix' trong Dac_ta_Yeu_cau_Sprint1_v2.xlsx
SET NAMES utf8mb4;

INSERT INTO roles (id, code, name, description) VALUES
  (1, 'STUDENT', 'Sinh viên (Student)', 'Người thực hiện đồ án: đăng ký đề tài, nộp báo cáo, đặt lịch họp, xem lịch bảo vệ và xem điểm.'),
  (2, 'LECTURER', 'Giảng viên hướng dẫn / Phản biện (Lecturer)', 'Ra đề tài, duyệt sinh viên, giao task, theo dõi tiến độ, lên lịch họp và chấm điểm.'),
  (3, 'HEAD_OF_DEPT', 'Chủ nhiệm bộ môn / Quản lý Khoa (Head of Dept)', 'Kiểm duyệt danh sách đề tài, phân công phản biện, chốt hội đồng và thống kê.'),
  (4, 'ACADEMIC_STAFF', 'Giáo vụ Khoa (Academic Staff)', 'Tổ chức hội đồng, phân công phòng ốc, lên lịch bảo vệ chính thức.'),
  (5, 'ADMIN', 'Quản trị hệ thống (System Admin)', 'Thiết lập môi trường, cấp phát tài khoản, phân quyền và bảo trì dữ liệu.');

INSERT INTO resources (id, code, group_name, name) VALUES
  (1, 'PROFILE', 'Tài khoản', 'Thông tin cá nhân (Profile)'),
  (2, 'USER_LIST', 'Tài khoản', 'Danh sách người dùng'),
  (3, 'TOPIC_CATALOG', 'Đề tài Đồ án', 'Danh mục Đề tài / Ý tưởng'),
  (4, 'TOPIC_REGISTRATION', 'Đề tài Đồ án', 'Yêu cầu đăng ký đề tài'),
  (5, 'PROJECT_MILESTONE', 'Tiến độ & Tương tác', 'Kế hoạch / Cột mốc (Milestone)'),
  (6, 'PROGRESS_REPORT', 'Tiến độ & Tương tác', 'Báo cáo tiến độ / File đính kèm'),
  (7, 'MEETING_SLOT', 'Tiến độ & Tương tác', 'Lịch họp (Meeting Slots)'),
  (8, 'DEFENSE_COUNCIL', 'Hội đồng & Đánh giá', 'Quản lý Hội đồng Bảo vệ'),
  (9, 'PROCESS_GRADE', 'Hội đồng & Đánh giá', 'Điểm quá trình & Nhận xét'),
  (10, 'DEFENSE_GRADE', 'Hội đồng & Đánh giá', 'Điểm bảo vệ Hội đồng');

INSERT INTO role_permissions (role_id, resource_id, can_create, can_read, can_update, can_delete, can_approve, note) VALUES
  (1, 1, 0, 1, 1, 0, 0, NULL),
  (2, 1, 0, 1, 1, 0, 0, NULL),
  (4, 1, 0, 1, 1, 0, 0, NULL),
  (3, 1, 0, 1, 1, 0, 0, NULL),
  (5, 1, 1, 1, 1, 1, 0, NULL),
  (2, 2, 0, 1, 0, 0, 0, NULL),
  (4, 2, 0, 1, 0, 0, 0, NULL),
  (3, 2, 0, 1, 0, 0, 0, NULL),
  (5, 2, 1, 1, 1, 1, 0, NULL),
  (1, 3, 0, 1, 0, 0, 0, NULL),
  (2, 3, 1, 1, 1, 1, 0, NULL),
  (4, 3, 0, 1, 0, 0, 0, NULL),
  (3, 3, 0, 1, 0, 0, 1, NULL),
  (5, 3, 0, 1, 0, 0, 0, NULL),
  (1, 4, 1, 1, 1, 1, 0, NULL),
  (2, 4, 0, 1, 0, 0, 1, NULL),
  (4, 4, 0, 1, 0, 0, 0, NULL),
  (3, 4, 0, 1, 0, 0, 0, NULL),
  (1, 5, 0, 1, 1, 0, 0, 'U = Chỉ đổi trạng thái task của mình / cả nhóm (Sprint 4 - Q2)'),
  (2, 5, 1, 1, 1, 1, 0, NULL),
  (4, 5, 0, 1, 0, 0, 0, NULL),
  (3, 5, 0, 1, 0, 0, 0, NULL),
  (1, 6, 1, 1, 0, 0, 0, 'C = Nộp báo cáo; nộp lại = tạo phiên bản mới (Sprint 4 - Q5)'),
  (2, 6, 0, 1, 1, 0, 1, 'U/A = Nhận xét, duyệt / yêu cầu sửa (Sprint 4 - Q1)'),
  (4, 6, 0, 1, 0, 0, 0, NULL),
  (3, 6, 0, 1, 0, 0, 0, NULL),
  (1, 7, 1, 1, 1, 0, 0, 'C = Đặt slot; U = Huỷ trước 24 giờ (Sprint 4 - Q3)'),
  (2, 7, 1, 1, 1, 1, 0, 'C = Tạo slot'),
  (1, 8, 0, 1, 0, 0, 0, NULL),
  (2, 8, 0, 1, 0, 0, 0, NULL),
  (4, 8, 1, 1, 1, 1, 0, NULL),
  (3, 8, 0, 1, 0, 0, 1, NULL),
  (1, 9, 0, 1, 0, 0, 0, NULL),
  (2, 9, 1, 1, 1, 0, 0, NULL),
  (4, 9, 0, 1, 0, 0, 0, NULL),
  (3, 9, 0, 1, 0, 0, 0, NULL),
  (1, 10, 0, 1, 0, 0, 0, NULL),
  (2, 10, 1, 1, 1, 0, 0, NULL),
  (4, 10, 0, 1, 1, 0, 0, NULL),
  (3, 10, 0, 1, 0, 0, 1, NULL);
