/*
  Dữ liệu mẫu cho chế độ xem thử (?preview=..., chỉ trên localhost).
  Lấy theo database/db/init/03-seed-demo.sql, thêm vài bản ghi cho học kỳ cũ.
  Thay đổi trong lúc xem thử được giữ trong sessionStorage (đóng tab là mất).
*/
(function () {
    const GPM = (window.GPM = window.GPM || {});
    const STORE_KEY = "gpm_mock_v1";

    const SEED = {
        users: [
            { id: 1, email: "admin@hust.edu.vn", full_name: "Quản trị hệ thống", user_code: null, phone: null, roles: ["ADMIN"], is_active: true, locked_until: null, created_at: "2026-08-01T08:00:00" },
            { id: 2, email: "an.tran@hust.edu.vn", full_name: "Trần Văn An", user_code: "GV001", phone: "0900000002", roles: ["LECTURER", "HEAD_OF_DEPT"], is_active: true, locked_until: null, created_at: "2026-08-01T08:05:00" },
            { id: 3, email: "binh.le@hust.edu.vn", full_name: "Lê Thị Bình", user_code: "GV002", phone: "0900000003", roles: ["LECTURER"], is_active: true, locked_until: null, created_at: "2026-08-01T08:06:00" },
            { id: 4, email: "cuong.pham@hust.edu.vn", full_name: "Phạm Quốc Cường", user_code: "GV003", phone: "0900000004", roles: ["LECTURER"], is_active: true, locked_until: null, created_at: "2026-08-01T08:07:00" },
            { id: 5, email: "dung.vu@hust.edu.vn", full_name: "Vũ Tiến Dũng", user_code: "GV004", phone: "0900000005", roles: ["LECTURER"], is_active: true, locked_until: "2099-01-01T00:00:00", created_at: "2026-08-01T08:08:00" },
            { id: 6, email: "em.hoang@hust.edu.vn", full_name: "Hoàng Minh Em", user_code: "GV005", phone: "0900000006", roles: ["LECTURER"], is_active: false, locked_until: null, created_at: "2026-08-01T08:09:00" },
            { id: 7, email: "ha.nguyen@hust.edu.vn", full_name: "Nguyễn Thu Hà", user_code: null, phone: "0900000007", roles: ["ACADEMIC_STAFF"], is_active: true, locked_until: null, created_at: "2026-08-01T08:10:00" },
            { id: 8, email: "duc.nm226001@sis.hust.edu.vn", full_name: "Nguyễn Minh Đức", user_code: "20226001", phone: null, roles: ["STUDENT"], is_active: true, locked_until: null, created_at: "2026-09-01T09:00:00" },
            { id: 9, email: "trang.tt226002@sis.hust.edu.vn", full_name: "Trần Thu Trang", user_code: "20226002", phone: null, roles: ["STUDENT"], is_active: true, locked_until: null, created_at: "2026-09-01T09:00:00" },
            { id: 10, email: "nam.lh226003@sis.hust.edu.vn", full_name: "Lê Hoàng Nam", user_code: "20226003", phone: null, roles: ["STUDENT"], is_active: true, locked_until: null, created_at: "2026-09-01T09:00:00" },
            { id: 11, email: "huy.pg226004@sis.hust.edu.vn", full_name: "Phạm Gia Huy", user_code: "20226004", phone: null, roles: ["STUDENT"], is_active: true, locked_until: null, created_at: "2026-09-01T09:00:00" },
            { id: 12, email: "linh.dt226005@sis.hust.edu.vn", full_name: "Đỗ Thùy Linh", user_code: "20226005", phone: null, roles: ["STUDENT"], is_active: true, locked_until: null, created_at: "2026-09-01T09:00:00" },
            { id: 13, email: "quan.bm226006@sis.hust.edu.vn", full_name: "Bùi Minh Quân", user_code: "20226006", phone: null, roles: ["STUDENT"], is_active: true, locked_until: null, created_at: "2026-09-01T09:00:00" },
            { id: 14, email: "mai.vt226007@sis.hust.edu.vn", full_name: "Vũ Thanh Mai", user_code: "20226007", phone: null, roles: ["STUDENT"], is_active: true, locked_until: null, created_at: "2026-09-01T09:00:00" },
            { id: 15, email: "khoa.nd226008@sis.hust.edu.vn", full_name: "Nguyễn Đăng Khoa", user_code: "20226008", phone: null, roles: ["STUDENT"], is_active: true, locked_until: null, created_at: "2026-09-01T09:00:00" },
        ],
        semesters: [
            {
                id: 1, code: "20251", name: "Học kỳ 2025.1", start_date: "2025-09-08", end_date: "2026-01-18", is_current: false,
                periods: [{
                    id: 3, name: "Đợt đồ án tốt nghiệp HK 2025.1", description: "Đợt đã kết thúc",
                    milestones: [
                        { type: "TOPIC_PROPOSAL", start_at: "2025-09-15T00:00", end_at: "2025-09-28T23:59" },
                        { type: "TOPIC_REGISTRATION", start_at: "2025-09-29T00:00", end_at: "2025-10-12T23:59" },
                        { type: "REPORT_SUBMISSION", start_at: "2026-01-02T00:00", end_at: "2026-01-08T23:59" },
                        { type: "DEFENSE", start_at: "2026-01-12T00:00", end_at: "2026-01-16T23:59" },
                    ],
                }],
            },
            {
                id: 2, code: "20252", name: "Học kỳ 2025.2", start_date: "2026-02-02", end_date: "2026-06-14", is_current: false,
                periods: [{
                    id: 1, name: "Đợt đồ án tốt nghiệp HK 2025.2", description: "Đợt đã kết thúc — dùng để xem đề tài/đồ án cũ",
                    milestones: [
                        { type: "TOPIC_PROPOSAL", start_at: "2026-02-09T00:00", end_at: "2026-02-22T23:59" },
                        { type: "TOPIC_REGISTRATION", start_at: "2026-02-23T00:00", end_at: "2026-03-08T23:59" },
                        { type: "REPORT_SUBMISSION", start_at: "2026-05-25T00:00", end_at: "2026-05-31T23:59" },
                        { type: "DEFENSE", start_at: "2026-06-03T00:00", end_at: "2026-06-07T23:59" },
                    ],
                }],
            },
            {
                id: 3, code: "20261", name: "Học kỳ 2026.1", start_date: "2026-08-24", end_date: "2027-01-10", is_current: true,
                periods: [{
                    id: 2, name: "Đợt đồ án tốt nghiệp HK 2026.1", description: "Đợt hiện tại",
                    milestones: [
                        { type: "TOPIC_PROPOSAL", start_at: "2026-09-07T00:00", end_at: "2026-09-20T23:59" },
                        { type: "TOPIC_REGISTRATION", start_at: "2026-09-21T00:00", end_at: "2026-10-04T23:59" },
                        { type: "REPORT_SUBMISSION", start_at: "2026-12-28T00:00", end_at: "2027-01-03T23:59" },
                        { type: "DEFENSE", start_at: "2027-01-05T00:00", end_at: "2027-01-09T23:59" },
                    ],
                }],
            },
        ],
        // Đề tài & đồ án của các kỳ (chỉ đọc ở màn hình Học kỳ cũ)
        archive: {
            1: {
                topics: [
                    { id: 101, title: "Ứng dụng nhận diện biển số xe trong bãi đỗ", lecturer: "Phạm Quốc Cường", max_students: 2, registered: 2, status: "CLOSED" },
                    { id: 102, title: "Hệ thống điểm danh bằng khuôn mặt", lecturer: "Lê Thị Bình", max_students: 1, registered: 1, status: "CLOSED" },
                    { id: 103, title: "Website bán sách tích hợp gợi ý", lecturer: "Hoàng Minh Em", max_students: 2, registered: 0, status: "REJECTED" },
                ],
                projects: [
                    { id: 201, topic: "Ứng dụng nhận diện biển số xe trong bãi đỗ", advisor: "Phạm Quốc Cường", students: ["Đặng Văn Toàn", "Lý Thị Hoa"], status: "DEFENDED", final_score: 8.4 },
                    { id: 202, topic: "Hệ thống điểm danh bằng khuôn mặt", advisor: "Lê Thị Bình", students: ["Ngô Quang Vinh"], status: "DEFENDED", final_score: 7.9 },
                ],
            },
            2: {
                topics: [
                    { id: 1, title: "Hệ thống gợi ý môn học cho sinh viên", lecturer: "Lê Thị Bình", max_students: 2, registered: 2, status: "CLOSED" },
                    { id: 104, title: "Phân tích cảm xúc bình luận tiếng Việt", lecturer: "Phạm Quốc Cường", max_students: 1, registered: 1, status: "CLOSED" },
                    { id: 105, title: "Quản lý phòng thí nghiệm bằng IoT", lecturer: "Vũ Tiến Dũng", max_students: 2, registered: 1, status: "CLOSED" },
                ],
                projects: [
                    { id: 203, topic: "Hệ thống gợi ý môn học cho sinh viên", advisor: "Lê Thị Bình", students: ["Phan Anh Tuấn", "Cao Thị Yến"], status: "DEFENDED", final_score: 8.1 },
                    { id: 204, topic: "Phân tích cảm xúc bình luận tiếng Việt", advisor: "Phạm Quốc Cường", students: ["Trịnh Hải Long"], status: "DEFENDED", final_score: 8.7 },
                    { id: 205, topic: "Quản lý phòng thí nghiệm bằng IoT", advisor: "Vũ Tiến Dũng", students: ["Đinh Thu Phương"], status: "CANCELLED", final_score: null },
                ],
            },
            3: { topics: [], projects: [] },
        },
        // Thông báo chung của khoa / bộ môn. audience: null = mọi người, hoặc danh sách vai trò được xem
        announcements: [
            { id: 1, source: "Giáo vụ khoa", audience: null, pinned: true, created_at: "2026-11-20T09:00:00",
              title: "Hạn nộp báo cáo cuối kỳ đợt HK 2026.1",
              body: "Sinh viên nộp báo cáo cuối kỳ từ 28/12/2026 đến 23:59 ngày 03/01/2027. Báo cáo định dạng PDF, tối đa 20 MB, kèm link mã nguồn." },
            { id: 2, source: "Bộ môn Công nghệ phần mềm", audience: ["LECTURER", "HEAD_OF_DEPT"], pinned: false, created_at: "2026-11-18T14:30:00",
              title: "Đăng ký tham gia hội đồng bảo vệ",
              body: "Giảng viên đăng ký khung giờ có thể tham gia hội đồng (05/01 – 09/01/2027) trước ngày 05/12/2026 để Giáo vụ xếp lịch." },
            { id: 3, source: "Giáo vụ khoa", audience: ["STUDENT"], pinned: false, created_at: "2026-11-12T08:15:00",
              title: "Báo cáo tiến độ giữa kỳ với giảng viên hướng dẫn",
              body: "Mỗi nhóm cần có ít nhất một buổi báo cáo tiến độ với GVHD trước ngày 30/11/2026. Đặt lịch họp trực tiếp với giảng viên." },
            { id: 4, source: "Phòng Đào tạo", audience: null, pinned: false, created_at: "2026-10-06T10:00:00",
              title: "Công bố danh sách phân công đề tài HK 2026.1",
              body: "Danh sách sinh viên và đề tài sau đợt đăng ký đã được chốt. Sinh viên kiểm tra thông tin đề tài và GVHD của mình." },
            { id: 5, source: "Quản trị hệ thống", audience: ["ADMIN", "ACADEMIC_STAFF"], pinned: false, created_at: "2026-09-02T16:45:00",
              title: "Đã nhập tài khoản sinh viên khoá K67",
              body: "1 248 tài khoản sinh viên K67 đã được tạo. Sinh viên đăng nhập bằng email trường và đổi mật khẩu ở lần đầu." },
        ],
        /*
          Dữ liệu xem trước cho Sprint 3 (đề tài, đăng ký) — chỉ để hiển thị khối "trọng tâm"
          ở trang Tổng quan. Khi Sprint 3 có API thì thay trong js/data.js (GPM.data.focus).
        */
        focus: {
            student: {
                period: "Đợt đồ án tốt nghiệp HK 2026.1",
                status: "ACCEPTED",
                topic: { title: "Hệ thống quản lý và theo dõi đồ án tốt nghiệp", advisor: "Lê Thị Bình", advisor_email: "binh.le@hust.edu.vn" },
                teammates: ["Trần Thu Trang"],
                preferences: [
                    { priority: 1, title: "Hệ thống quản lý và theo dõi đồ án tốt nghiệp", lecturer: "Lê Thị Bình", status: "ACCEPTED" },
                    { priority: 2, title: "Chatbot hỗ trợ tư vấn tuyển sinh", lecturer: "Vũ Tiến Dũng", status: "CANCELLED" },
                    { priority: 3, title: "Nền tảng học tập thích ứng", lecturer: "Hoàng Minh Em", status: "CANCELLED" },
                ],
            },
            lecturer: {
                topics: [
                    { title: "Hệ thống quản lý và theo dõi đồ án tốt nghiệp", status: "APPROVED", max_students: 2, students: ["Nguyễn Minh Đức", "Trần Thu Trang"] },
                    { title: "Ứng dụng di động điểm danh bằng mã QR", status: "APPROVED", max_students: 2, students: ["Lê Hoàng Nam"] },
                    { title: "Trợ lý ảo hỏi đáp quy chế đào tạo", status: "REVISION_REQUESTED", max_students: 1, students: [], note: "Bộ môn yêu cầu làm rõ nguồn dữ liệu quy chế" },
                ],
            },
            head: {
                approved: 12,
                rejected: 2,
                pending: [
                    { title: "Chatbot hỗ trợ tư vấn tuyển sinh", lecturer: "Vũ Tiến Dũng", submitted_at: "2026-09-15T10:15:00" },
                    { title: "Hệ thống gợi ý bài tập lập trình", lecturer: "Phạm Quốc Cường", submitted_at: "2026-09-18T15:40:00" },
                    { title: "Phân tích nhật ký hệ thống bằng học máy", lecturer: "Lê Thị Bình", submitted_at: "2026-09-19T09:05:00" },
                ],
            },
        },
        nextId: 1000,
    };

    /*
      Sprint 4 — tiến độ đồ án (mốc, task). Ngày tính theo lúc mở trang để luôn có
      task quá hạn / sắp đến hạn. Người xem thử: SV = Nguyễn Minh Đức (8), GV = Lê Thị Bình (3),
      GV kiêm CNBM = Trần Văn An (2), giáo vụ = Nguyễn Thu Hà (7).
    */
    const rel = (days, time = "23:59:00") => {
        const d = new Date();
        d.setDate(d.getDate() + days);
        const p = (n) => String(n).padStart(2, "0");
        return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}T${time}`;
    };
    const relDate = (days) => rel(days).slice(0, 10);
    /* Giờ hiện tại dạng "YYYY-MM-DDTHH:mm:ss" theo giờ máy (backend trả giờ Việt Nam, không kèm múi giờ) */
    const nowLocal = () => {
        const d = new Date();
        const p = (n) => String(n).padStart(2, "0");
        return `${rel(0, `${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())}`)}`;
    };

    SEED.progress = {
        period: { id: 2, name: "Đợt đồ án tốt nghiệp HK 2026.1" },
        projects: [
            { id: 1, topic_title: "Hệ thống quản lý và theo dõi đồ án tốt nghiệp", status: "IN_PROGRESS", advisor_id: 3, member_ids: [8, 9] },
            { id: 2, topic_title: "Ứng dụng di động điểm danh bằng mã QR", status: "IN_PROGRESS", advisor_id: 3, member_ids: [10] },
            { id: 3, topic_title: "Chatbot hỗ trợ tư vấn tuyển sinh", status: "IN_PROGRESS", advisor_id: 2, member_ids: [11] },
        ],
        milestones: [
            { id: 1, project_id: 1, title: "Tuần 6: Đặc tả yêu cầu & thiết kế CSDL", description: "Nộp đặc tả và ERD", milestone_type: "WEEKLY", due_date: relDate(-30), sort_order: 1 },
            { id: 2, project_id: 1, title: "Tuần 8: Đăng nhập & phân quyền", description: "Hoàn thành đăng nhập JWT, khoá tài khoản", milestone_type: "WEEKLY", due_date: relDate(-16), sort_order: 2 },
            { id: 3, project_id: 1, title: "Tuần 10: Đề tài & đăng ký nguyện vọng", description: null, milestone_type: "WEEKLY", due_date: relDate(-2), sort_order: 3 },
            { id: 4, project_id: 1, title: "Tháng 12: Hoàn thiện & kiểm thử", description: "Tổng kết tiến độ cuối tháng", milestone_type: "MONTHLY", due_date: relDate(12), sort_order: 4 },
            { id: 5, project_id: 2, title: "Tuần 9: Chức năng quét mã QR", description: null, milestone_type: "WEEKLY", due_date: relDate(5), sort_order: 1 },
        ],
        tasks: [
            { id: 1, project_id: 1, milestone_id: 1, title: "Vẽ ERD và script tạo CSDL", description: "Đủ cho toàn bộ chức năng Sprint 1", priority: "HIGH", deadline: rel(-31), status: "DONE", assignee_id: 8, completed_at: rel(-32, "20:30:00") },
            { id: 2, project_id: 1, milestone_id: 2, title: "Cài đặt đăng nhập JWT + khoá tài khoản", description: "Sai mật khẩu 3 lần khoá 15 phút", priority: "MEDIUM", deadline: rel(-16), status: "DONE", assignee_id: 9, completed_at: rel(-17, "18:00:00") },
            { id: 3, project_id: 1, milestone_id: 3, title: "Trang danh sách đề tài", description: "Tìm kiếm, lọc theo khoa, giảng viên, còn chỗ", priority: "HIGH", deadline: rel(-2), status: "IN_PROGRESS", assignee_id: 8, completed_at: null },
            { id: 4, project_id: 1, milestone_id: 3, title: "API đăng ký nguyện vọng 1-2-3", description: null, priority: "HIGH", deadline: rel(-2), status: "DONE", assignee_id: 9, completed_at: rel(-3, "21:15:00") },
            { id: 5, project_id: 1, milestone_id: 4, title: "Viết chương 4: Kết quả thử nghiệm", description: "Tổng hợp số liệu kiểm thử end-to-end", priority: "HIGH", deadline: rel(3), status: "TODO", assignee_id: 8, completed_at: null },
            { id: 6, project_id: 1, milestone_id: 4, title: "Chuẩn bị slide bảo vệ", description: "Cả nhóm cùng làm, tối đa 15 slide", priority: "MEDIUM", deadline: rel(5), status: "TODO", assignee_id: null, completed_at: null },
            { id: 7, project_id: 1, milestone_id: null, title: "Cập nhật README hướng dẫn cài đặt", description: null, priority: "LOW", deadline: rel(7), status: "TODO", assignee_id: 9, completed_at: null },
            { id: 8, project_id: 2, milestone_id: 5, title: "Màn hình quét mã QR", description: null, priority: "HIGH", deadline: rel(4), status: "IN_PROGRESS", assignee_id: 10, completed_at: null },
            { id: 9, project_id: 2, milestone_id: 5, title: "Thiết kế CSDL điểm danh", description: null, priority: "MEDIUM", deadline: rel(-1), status: "TODO", assignee_id: 10, completed_at: null },
        ],
    };

    /*
      Báo cáo tiến độ (S4.2). Nhóm 1: mốc 1 đã duyệt sau khi sửa (2 phiên bản), mốc 2 đang bị yêu cầu sửa
      (SV nộp lại được), mốc 3 chờ duyệt và nộp muộn (SV không nộp thêm được), mốc 4 chưa nộp. Nhóm 2: mốc 5 chờ duyệt.
      Đợt có mốc "Nộp báo cáo cuối kỳ" đang mở để thử báo cáo FINAL.
    */
    const PDF = "application/pdf";
    const DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document";
    SEED.reports = {
        final_window: { start_at: rel(-3, "00:00:00"), end_at: rel(20) },
        items: [
            { id: 1, project_id: 1, milestone_id: 1, report_type: "PROGRESS", version_no: 1, submitted_by: 8, title: "Báo cáo tuần 6: Đặc tả & ERD",
              content: "Hoàn thành đặc tả use case và bản ERD đầu tiên.", status: "REVISION_REQUESTED",
              feedback: "ERD thiếu bảng lưu lịch sử duyệt đề tài. Bổ sung và giải thích khoá ngoại.", reviewed_by: 3, reviewed_at: rel(-32, "10:00:00"), submitted_at: rel(-33, "21:00:00"),
              attachments: [{ id: 1, kind: "FILE", file_name: "bao_cao_tuan6.pdf", mime_type: PDF, file_size_bytes: 803, url: null }] },
            { id: 2, project_id: 1, milestone_id: 1, report_type: "PROGRESS", version_no: 2, submitted_by: 8, title: "Báo cáo tuần 6 (bổ sung ERD)",
              content: "Đã thêm bảng topic_reviews và mô tả khoá ngoại.", status: "APPROVED",
              feedback: "Đạt.", reviewed_by: 3, reviewed_at: rel(-29, "09:30:00"), submitted_at: rel(-30, "22:10:00"),
              attachments: [{ id: 2, kind: "FILE", file_name: "bao_cao_tuan6_v2.pdf", mime_type: PDF, file_size_bytes: 1170, url: null },
                            { id: 3, kind: "LINK", file_name: null, mime_type: null, file_size_bytes: null, url: "https://github.com/example/thesis-mgmt/pull/12" }] },
            { id: 3, project_id: 1, milestone_id: 2, report_type: "PROGRESS", version_no: 1, submitted_by: 9, title: "Báo cáo tuần 8: Đăng nhập & phân quyền",
              content: "Đăng nhập JWT, khoá tài khoản sau 3 lần sai.", status: "REVISION_REQUESTED",
              feedback: "Thiếu kết quả kiểm thử trường hợp khoá tài khoản. Bổ sung ảnh chụp hoặc bảng test case.", reviewed_by: 3, reviewed_at: rel(-14, "15:00:00"), submitted_at: rel(-16, "20:00:00"),
              attachments: [{ id: 4, kind: "FILE", file_name: "bao_cao_tuan8_v2.docx", mime_type: DOCX, file_size_bytes: 786, url: null }] },
            { id: 4, project_id: 1, milestone_id: 3, report_type: "PROGRESS", version_no: 1, submitted_by: 8, title: "Báo cáo tuần 10: Đề tài & nguyện vọng",
              content: "Xong trang danh sách đề tài; API nguyện vọng đã có, còn trang duyệt.", status: "SUBMITTED",
              feedback: null, reviewed_by: null, reviewed_at: null, submitted_at: rel(-1, "08:45:00"),
              attachments: [{ id: 5, kind: "LINK", file_name: null, mime_type: null, file_size_bytes: null, url: "https://www.figma.com/file/example/thesis-ui" }] },
            { id: 5, project_id: 2, milestone_id: 5, report_type: "PROGRESS", version_no: 1, submitted_by: 10, title: "Báo cáo tuần 9: Quét mã QR",
              content: "Màn hình quét chạy trên Android, chưa xử lý mã hết hạn.", status: "SUBMITTED",
              feedback: null, reviewed_by: null, reviewed_at: null, submitted_at: rel(0, "07:30:00"),
              attachments: [{ id: 6, kind: "FILE", file_name: "bao_cao_tot_nghiep.pdf", mime_type: PDF, file_size_bytes: 803, url: null }] },
        ],
    };

    /*
      Lịch họp (S4.3). GV Lê Thị Bình (3) hướng dẫn nhóm 1 và 2; GV Trần Văn An (2) hướng dẫn nhóm 3.
      Nhóm 1 (SV xem thử) đã đặt một lịch sau 3 ngày (huỷ được). Nhóm 2 đặt lịch sau khoảng 5 giờ (dưới 24 giờ).
    */
    const MEET = "https://meet.google.com/abc-defg-hij";
    const soon = (() => {
        const d = new Date(Date.now() + 5 * 3600 * 1000);
        return `${String(d.getHours()).padStart(2, "0")}:00:00`;
    })();
    const soonDay = new Date(Date.now() + 5 * 3600 * 1000).getDate() === new Date().getDate() ? 0 : 1;
    const slot = (id, lecturer, day, time, extra) => {
        const start = rel(day, `${time}:00`);
        const [h, m] = time.split(":").map(Number);
        const endMin = h * 60 + m + 30;
        const end = rel(day, `${String(Math.floor(endMin / 60)).padStart(2, "0")}:${String(endMin % 60).padStart(2, "0")}:00`);
        return { id, lecturer_id: lecturer, start_at: start, end_at: end, mode: "ONLINE", meeting_link: MEET, room_id: null, agenda: null,
            status: "AVAILABLE", project_id: null, booked_by: null, booked_at: null, ...extra };
    };
    SEED.meetings = {
        rooms: [
            { id: 1, code: "D6-101", building: "D6", name: "Phòng D6-101", capacity: 40 },
            { id: 2, code: "D9-301", building: "D9", name: "Phòng D9-301", capacity: 30 },
            { id: 3, code: "B1-204", building: "B1", name: "Phòng Lab B1-204", capacity: 25 },
        ],
        slots: [
            slot(1, 3, -3, "14:00", { status: "BOOKED", project_id: 1, booked_by: 8, booked_at: rel(-6, "09:12:00"), agenda: "Báo cáo tiến độ tuần 10" }),
            slot(2, 3, 1, "09:00", { agenda: "Trao đổi tiến độ" }),
            slot(3, 3, 1, "09:30", { agenda: "Trao đổi tiến độ" }),
            slot(4, 3, 1, "10:00", { status: "BOOKED", project_id: 2, booked_by: 10, booked_at: rel(-1, "20:00:00"), agenda: "Trao đổi tiến độ" }),
            slot(5, 3, 1, "10:30", { status: "CANCELLED", project_id: 1, booked_by: 9, booked_at: rel(-2, "10:00:00"), agenda: "Trao đổi tiến độ" }),
            slot(6, 3, 2, "14:00", { mode: "OFFLINE", meeting_link: null, room_id: 1, agenda: "Góp ý bản nháp báo cáo" }),
            slot(7, 3, 2, "14:30", { mode: "OFFLINE", meeting_link: null, room_id: 1, agenda: "Góp ý bản nháp báo cáo" }),
            slot(8, 3, 3, "15:00", { status: "BOOKED", project_id: 1, booked_by: 8, booked_at: rel(-1, "21:30:00"), agenda: "Chạy thử demo" }),
            slot(9, 3, 3, "15:30", { agenda: "Chạy thử demo" }),
            slot(10, 3, soonDay, soon.slice(0, 5), { status: "BOOKED", project_id: 2, booked_by: 10, booked_at: rel(-2, "08:00:00"), agenda: "Kiểm tra màn hình quét QR" }),
            slot(11, 2, 2, "09:00", { agenda: "Hỗ trợ nhóm chatbot" }),
        ],
    };

    /*
      Thông báo cho chuông (S4.4-1), theo người xem thử: SV 8, GV 3, GV kiêm CNBM 2. Giáo vụ (7) chưa có thông báo nào.
      Các thao tác ở chế độ xem thử (giao task, nộp / duyệt báo cáo, đặt / huỷ lịch) tự tạo thêm thông báo.
    */
    const note = (id, user_id, type, title, body, ref_type, ref_id, project_id, created_at, is_read = false) =>
        ({ id, user_id, type, title, body, ref_type, ref_id, project_id, created_at, is_read });
    SEED.notifications = [
        note(1, 8, "TASK_ASSIGNED", "Bạn được giao task mới", "Viết chương 4: Kết quả thử nghiệm — hạn trong 3 ngày tới", "TASK", 5, 1, rel(-1, "08:15:00")),
        note(2, 8, "TASK_ASSIGNED", "Nhóm bạn được giao task mới", "Chuẩn bị slide bảo vệ — giao cả nhóm", "TASK", 6, 1, rel(-2, "16:40:00")),
        note(3, 8, "MEETING_BOOKED", "Nhóm đã đặt lịch họp", "Nguyễn Minh Đức đã đặt lịch họp với Lê Thị Bình", "MEETING_SLOT", 8, 1, rel(-1, "21:30:00")),
        note(4, 8, "REPORT_REVIEWED", "Báo cáo cần sửa", "Báo cáo tuần 8: Đăng nhập & phân quyền — Thiếu kết quả kiểm thử trường hợp khoá tài khoản.", "PROGRESS_REPORT", 3, 1, rel(-14, "15:00:00"), true),
        note(5, 8, "REGISTRATION_APPROVED", "Bạn đã được nhận vào đề tài", "Lê Thị Bình đã nhận bạn vào đề tài \"Hệ thống quản lý và theo dõi đồ án tốt nghiệp\".", "TOPIC_REGISTRATION", null, null, rel(-60, "10:00:00"), true),
        note(6, 3, "REPORT_SUBMITTED", "Nhóm nộp báo cáo", "Lê Hoàng Nam nộp \"Báo cáo tuần 9: Quét mã QR\"", "PROGRESS_REPORT", 5, 2, rel(0, "07:30:00")),
        note(7, 3, "REPORT_SUBMITTED", "Nhóm nộp báo cáo", "Nguyễn Minh Đức nộp \"Báo cáo tuần 10: Đề tài & nguyện vọng\" (nộp muộn)", "PROGRESS_REPORT", 4, 1, rel(-1, "08:45:00")),
        note(8, 3, "MEETING_BOOKED", "Sinh viên đã đặt lịch họp", "Nhóm \"Ứng dụng di động điểm danh bằng mã QR\" đặt lịch họp (chỉ còn vài giờ nữa)", "MEETING_SLOT", 10, 2, rel(-2, "08:00:00")),
        note(9, 3, "MEETING_BOOKED", "Sinh viên đã đặt lịch họp", "Nhóm \"Hệ thống quản lý và theo dõi đồ án tốt nghiệp\" đặt lịch họp", "MEETING_SLOT", 8, 1, rel(-1, "21:30:00"), true),
        note(10, 2, "TOPIC_SUBMITTED", "Có đề tài chờ duyệt", "Trịnh Thành Trung đã gửi đề tài \"Xây dựng thư viện trí tuệ nhân tạo cho nhân vật trong trò chơi\"", "TOPIC", 4, null, rel(-3, "09:00:00")),
    ];

    function load() {
        try {
            const raw = sessionStorage.getItem(STORE_KEY);
            if (raw) return JSON.parse(raw);
        } catch { /* bỏ qua */ }
        return JSON.parse(JSON.stringify(SEED));
    }

    const departments = ["CS", "CE", "DS"].map((code, index) => ({
        id: index + 1, code, name: ["An ninh mạng", "Hệ thống nhúng", "Khoa học dữ liệu"][index],
    }));
    const faculties = [{ id: 1, code: "KHMT", name: "Khoa học máy tính" },
                       { id: 2, code: "KTMT", name: "Kỹ thuật máy tính" }];
    for (const u of SEED.users) {
        if (u.user_code) u.department_id = u.id === 2 ? 1 : u.id % 3 + 1;
        u.faculty_ids = [];
    }
    let db = load();
    for (const u of db.users) {
        u.faculty_ids ??= [];
        u.department_id ??= SEED.users.find(s => s.email === u.email)?.department_id;
    }

    function userUnits() {
        return {
            departments: departments.map(d => ({ ...d, head_id: db.users.find(u =>
                u.department_id === d.id && u.roles.includes("HEAD_OF_DEPT"))?.id })),
            faculties: faculties.map(f => ({ ...f, head_id: db.users.find(u => u.faculty_ids?.includes(f.id))?.id })),
        };
    }

    function assign(data, user) {
        const roles = [...(data.roles || user.roles)];
        const dept = "department_id" in data ? data.department_id : user?.department_id;
        const ids = data.faculty_ids || user?.faculty_ids || [];
        const head = roles.includes("HEAD_OF_DEPT");
        const dean = roles.includes("HEAD_OF_FACULTY");
        if (user && (user.faculty_ids?.some(id => !ids.includes(id)) ||
            (user.roles.includes("HEAD_OF_DEPT") && (!head || dept !== user.department_id))))
            fail(409, "Hãy chuyển giao chức vụ trước");
        if ((head || dean) && !(data.is_active ?? user?.is_active ?? true)) fail(409, "Hãy chuyển giao chức vụ trước");
        if ((head || dean) && !roles.includes("LECTURER")) roles.push("LECTURER");
        if (roles.includes("LECTURER") && roles.includes("STUDENT")) fail(400, "Chỉ chọn một loại hồ sơ");
        if (roles.some(r => ["LECTURER", "STUDENT"].includes(r)) &&
            (!("user_code" in data ? data.user_code : user?.user_code) || !departments.some(d => d.id === dept)))
            fail(400, "Cần mã số và bộ môn");
        if (dean !== Boolean(ids.length) || ids.some(id => !faculties.some(f => f.id === id)))
            fail(400, "Kiểm tra khoa phụ trách");
        const changes = [];
        for (const [kind, units] of Object.entries(userUnits())) {
            for (const unit of units) {
                if (!(kind === "departments" ? head && dept === unit.id : ids.includes(unit.id))) continue;
                if (!unit.head_id || unit.head_id === user?.id) continue;
                if (data.confirmed_heads?.[kind + ":" + unit.id] !== unit.head_id)
                    fail(409, "Cần xác nhận người chuyển giao");
                changes.push([kind, unit]);
            }
        }
        for (const [kind, unit] of changes) {
            const old = db.users.find(u => u.id === unit.head_id);
            if (kind === "faculties") {
                old.faculty_ids = old.faculty_ids.filter(id => id !== unit.id);
                if (old.faculty_ids.length) continue;
            }
            old.roles = old.roles.filter(r => r !== (kind === "departments" ? "HEAD_OF_DEPT" : "HEAD_OF_FACULTY"));
        }
        return { roles, department_id: dept, faculty_ids: ids };
    }
    // Phiên xem thử mở từ trước Sprint 4 chưa có phần tiến độ
    if (!db.progress) db.progress = JSON.parse(JSON.stringify(SEED.progress));
    if (!db.reports) db.reports = JSON.parse(JSON.stringify(SEED.reports));
    if (!db.meetings) db.meetings = JSON.parse(JSON.stringify(SEED.meetings));
    if (!db.notifications) db.notifications = JSON.parse(JSON.stringify(SEED.notifications));
    /* File sinh viên chọn khi nộp thử: chỉ giữ trong bộ nhớ của tab, tải lại trang là mất */
    const uploadedFiles = new Map();

    function save() {
        try { sessionStorage.setItem(STORE_KEY, JSON.stringify(db)); } catch { /* bỏ qua */ }
    }

    function clone(value) {
        return JSON.parse(JSON.stringify(value));
    }

    function fail(status, message) {
        throw new GPM.ApiError(status, message);
    }

    /* Giả lập độ trễ mạng để thấy trạng thái đang tải */
    function delay(value) {
        return new Promise((resolve) => setTimeout(() => resolve(clone(value)), 250));
    }

    function nextId() {
        db.nextId += 1;
        return db.nextId;
    }

    /* ---------- Hỗ trợ phần tiến độ (Sprint 4) ---------- */
    const PREVIEW_IDS = { STUDENT: 8, LECTURER: 3, HEAD_OF_DEPT: 2, HEAD_OF_FACULTY: 46, ACADEMIC_STAFF: 7, ADMIN: 1 };
    const ACTIVE_PROJECT = ["IN_PROGRESS", "ELIGIBLE_FOR_DEFENSE"];
    /* Giống MEETING_CANCEL_MIN_HOURS của backend (Q3) */
    const CANCEL_MIN_HOURS = 24;

    /* Người đang xem thử + vai trò đang chọn ở thanh trên */
    function viewer() {
        const user = GPM.currentUser();
        return { id: PREVIEW_IDS[GPM.previewRole()], role: GPM.activeRole ? GPM.activeRole(user) : GPM.primaryRole(user) };
    }

    function pick(obj, keys) {
        const out = {};
        keys.forEach((k) => { if (k in obj) out[k] = obj[k]; });
        return out;
    }

    function person(id) {
        const u = db.users.find((x) => x.id === id);
        return u ? { id: u.id, full_name: u.full_name, student_code: u.user_code } : { id, full_name: `Người dùng #${id}`, student_code: null };
    }

    const isOverdue = (t) => t.status !== "DONE" && GPM.toDate(t.deadline) < new Date();

    function taskView(t) {
        return { ...t, assignee: t.assignee_id ? person(t.assignee_id) : null, is_overdue: isOverdue(t) };
    }

    function projectView(p) {
        const tasks = db.progress.tasks.filter((t) => t.project_id === p.id);
        return {
            id: p.id, topic_title: p.topic_title, status: p.status,
            advisor: person(p.advisor_id), members: p.member_ids.map(person),
            task_total: tasks.length, task_done: tasks.filter((t) => t.status === "DONE").length,
            overdue_count: tasks.filter(isOverdue).length,
            pending_reports: db.reports.items.filter((r) => r.project_id === p.id && r.status === "SUBMITTED").length,
        };
    }

    function canView(p, v) {
        if (v.role === "STUDENT") return p.member_ids.includes(v.id);
        if (v.role === "LECTURER") return p.advisor_id === v.id;
        return v.role === "HEAD_OF_DEPT" || v.role === "ACADEMIC_STAFF";
    }

    function findProject(id, v) {
        const p = db.progress.projects.find((x) => x.id === id);
        if (!p) fail(404, "Không tìm thấy nhóm đồ án");
        if (!canView(p, v)) fail(403, "Bạn không có quyền xem nhóm này");
        return p;
    }

    /* Chỉ GVHD của nhóm (đang dùng vai trò Giảng viên) được lập mốc, giao task */
    function requireManage(projectId) {
        const v = viewer();
        const p = findProject(projectId, v);
        if (!(v.role === "LECTURER" && p.advisor_id === v.id)) fail(403, "Chỉ giảng viên hướng dẫn của nhóm được thay đổi");
        if (!ACTIVE_PROJECT.includes(p.status)) fail(409, "Đồ án đã kết thúc, chỉ xem được");
        return p;
    }

    /* Tạo thông báo như backend (S4.4): bỏ qua người tự làm thao tác */
    const SOURCE = { TASK: "Tiến độ đồ án", PROGRESS_REPORT: "Tiến độ đồ án", MEETING_SLOT: "Lịch họp hướng dẫn",
        TOPIC: "Đề tài đồ án", TOPIC_REGISTRATION: "Đăng ký đề tài" };
    function notify(userIds, type, title, body, refType, refId, projectId) {
        const me = viewer().id;
        [...new Set(userIds)].filter((id) => id && id !== me).forEach((user_id) => {
            db.notifications.push({ id: nextId(), user_id, type, title, body, ref_type: refType, ref_id: refId,
                project_id: projectId, created_at: nowLocal(), is_read: false });
        });
    }

    GPM.mock = {
        reset() {
            db = JSON.parse(JSON.stringify(SEED));
            save();
        },

        /* ---------- Hồ sơ của người đang xem thử ---------- */
        async getProfile(me) {
            const user = db.users.find((u) => u.email === me.email);
            return delay({ must_change_password: false, phone: null, ...me, ...user, roles: me.roles });
        },

        /* Mật khẩu mẫu của mọi tài khoản giống seed: Password@123 */
        async changePassword(me, data) {
            db.passwords = db.passwords || {};
            const currentPassword = db.passwords[me.email] || "Password@123";
            if (data.current_password !== currentPassword) fail(400, "Mật khẩu hiện tại không đúng");
            if (data.new_password === data.current_password) fail(400, "Mật khẩu mới phải khác mật khẩu hiện tại");
            db.passwords[me.email] = data.new_password;
            save();
            return delay(null);
        },

        /* ---------- Tài khoản ---------- */
        async userUnits() { return delay(userUnits()); },
        async listUsers() {
            return delay(db.users);
        },

        async createUser(data) {
            if (db.users.some((u) => u.email === data.email)) fail(409, "Email đã được dùng cho tài khoản khác");
            if (data.user_code && db.users.some((u) => u.user_code === data.user_code)) fail(409, "Mã số đã được dùng cho tài khoản khác");
            const user = {
                id: nextId(), email: data.email, full_name: data.full_name, user_code: data.user_code || null,
                phone: data.phone || null, ...assign(data), is_active: data.is_active !== false,
                locked_until: null, created_at: new Date().toISOString(),
            };
            db.users.push(user);
            save();
            return delay(user);
        },

        async updateUser(id, data) {
            const user = db.users.find((u) => u.id === id);
            if (!user) fail(404, "Không tìm thấy tài khoản");
            if (data.email && db.users.some((u) => u.email === data.email && u.id !== id)) fail(409, "Email đã được dùng cho tài khoản khác");
            if (data.user_code && db.users.some((u) => u.user_code === data.user_code && u.id !== id)) fail(409, "Mã số đã được dùng cho tài khoản khác");
            Object.assign(user, assign(data, user));
            ["email", "full_name", "user_code", "phone", "is_active"].forEach((key) => {
                if (key in data) user[key] = data[key];
            });
            save();
            return delay(user);
        },

        async unlockUser(id) {
            const user = db.users.find((u) => u.id === id);
            if (!user) fail(404, "Không tìm thấy tài khoản");
            user.locked_until = null;
            save();
            return delay(user);
        },

        async importUsers(rows) {
            const created = [];
            const errors = [];
            let success = 0;
            rows.forEach((row) => {
                const department = departments.find(d => d.code === row.department_code?.toUpperCase());
                if (!department || !row.user_code || row.roles.length !== 1 || !["STUDENT", "LECTURER"].includes(row.roles[0])) {
                    errors.push({ line: row.line, code: "INVALID_FORMAT", message: "Kiểm tra vai trò, mã số và mã bộ môn" });
                } else if (db.users.some((u) => u.email === row.email)) {
                    errors.push({ line: row.line, code: "DUPLICATE_EMAIL", message: `Email ${row.email} đã tồn tại` });
                } else if (row.user_code && db.users.some((u) => u.user_code === row.user_code)) {
                    errors.push({ line: row.line, code: "DUPLICATE_CODE", message: `Mã số ${row.user_code} đã tồn tại` });
                } else {
                    const id = nextId();
                    db.users.push({
                        id, email: row.email, full_name: row.full_name, user_code: row.user_code || null,
                        phone: row.phone || null, roles: row.roles, department_id: department.id, faculty_ids: [], is_active: true, locked_until: null,
                        created_at: new Date().toISOString(),
                    });
                    created.push({
                        line: row.line,
                        email: row.email,
                        full_name: row.full_name,
                        user_code: row.user_code || null,
                        initial_password: `DemoPass${id}`,
                    });
                    success += 1;
                }
            });
            save();
            return delay({ total: rows.length, success, created, errors });
        },

        /* ---------- Học kỳ & đợt ---------- */
        async listSemesters() {
            return delay(db.semesters);
        },

        async saveSemester(id, data) {
            if (db.semesters.some((s) => s.code === data.code && s.id !== id)) fail(409, `Đã có học kỳ mã ${data.code}`);
            if (data.is_current) db.semesters.forEach((s) => { s.is_current = false; });
            let semester;
            if (id) {
                semester = db.semesters.find((s) => s.id === id);
                if (!semester) fail(404, "Không tìm thấy học kỳ");
                Object.assign(semester, data);
            } else {
                semester = { id: nextId(), periods: [], ...data };
                db.semesters.push(semester);
                db.archive[semester.id] = { topics: [], projects: [] };
            }
            save();
            return delay(semester);
        },

        async savePeriod(semesterId, periodId, data) {
            const semester = db.semesters.find((s) => s.id === semesterId);
            if (!semester) fail(404, "Không tìm thấy học kỳ");
            if (semester.periods.some((p) => p.name === data.name && p.id !== periodId)) fail(409, "Học kỳ này đã có đợt cùng tên");
            let period;
            if (periodId) {
                period = semester.periods.find((p) => p.id === periodId);
                if (!period) fail(404, "Không tìm thấy đợt đồ án");
                Object.assign(period, data);
            } else {
                period = { id: nextId(), ...data };
                semester.periods.push(period);
            }
            save();
            return delay(period);
        },

        /* ---------- Xem trước Sprint 3 (luôn lấy từ SEED, không sửa được) ---------- */
        async focus(kind) {
            return delay(SEED.focus[kind]);
        },

        /* ---------- Thông báo ---------- */
        async listAnnouncements(roles) {
            const visible = (db.announcements || SEED.announcements)
                .filter((a) => !a.audience || a.audience.some((r) => roles.includes(r)))
                .sort((a, b) => (b.pinned - a.pinned) || (new Date(b.created_at) - new Date(a.created_at)));
            return delay(visible);
        },

        /* ---------- Sprint 4: tiến độ đồ án (mốc & task) ---------- */
        async progressProjects() {
            const v = viewer();
            const list = db.progress.projects.filter((p) => canView(p, v)).map(projectView);
            return delay({ period: db.progress.period, scope: v.role, projects: list });
        },

        async progressDetail(projectId) {
            const v = viewer();
            const p = findProject(projectId, v);
            const active = ACTIVE_PROJECT.includes(p.status);
            const manage = v.role === "LECTURER" && p.advisor_id === v.id && active;
            const member = v.role === "STUDENT" && p.member_ids.includes(v.id) && active;
            // Mỗi task tự cho biết người đang xem đổi được trạng thái không (Q2, R6)
            const canUpdate = (t) => manage || (member && (!t.assignee_id || t.assignee_id === v.id) && t.status !== "DONE");
            return delay({
                project: projectView(p),
                me_id: v.id,
                can_manage: manage,
                can_update_status: member,
                milestones: db.progress.milestones.filter((m) => m.project_id === p.id)
                    .sort((a, b) => a.due_date.localeCompare(b.due_date) || a.sort_order - b.sort_order),
                tasks: db.progress.tasks.filter((t) => t.project_id === p.id)
                    .map((t) => ({ ...taskView(t), can_update_status: canUpdate(t) }))
                    .sort((a, b) => a.deadline.localeCompare(b.deadline)),
            });
        },

        async saveMilestone(projectId, id, body) {
            const p = requireManage(projectId);
            if (!body.title || body.title.trim().length < 3) fail(422, "Tiêu đề mốc cần ít nhất 3 ký tự");
            if (!body.due_date) fail(422, "Chọn hạn của mốc");
            let m;
            if (id) {
                m = db.progress.milestones.find((x) => x.id === id && x.project_id === p.id);
                if (!m) fail(404, "Không tìm thấy mốc");
                Object.assign(m, pick(body, ["title", "description", "milestone_type", "due_date"]));
            } else {
                const count = db.progress.milestones.filter((x) => x.project_id === p.id).length;
                m = { id: nextId(), project_id: p.id, sort_order: count + 1, description: null, milestone_type: "CUSTOM", ...pick(body, ["title", "description", "milestone_type", "due_date"]) };
                db.progress.milestones.push(m);
            }
            save();
            return delay(m);
        },

        /** body: {milestone_type: WEEKLY|MONTHLY, first_due_date, count (1–20), title_prefix, start_number} */
        async bulkMilestones(projectId, body) {
            const p = requireManage(projectId);
            const count = Number(body.count);
            if (!(count >= 1 && count <= 20)) fail(422, "Số mốc từ 1 đến 20");
            if (!body.first_due_date) fail(422, "Chọn hạn của mốc đầu tiên");
            const created = [];
            let order = db.progress.milestones.filter((x) => x.project_id === p.id).length;
            for (let i = 0; i < count; i += 1) {
                const d = GPM.toDate(body.first_due_date);
                if (body.milestone_type === "MONTHLY") d.setMonth(d.getMonth() + i);
                else d.setDate(d.getDate() + 7 * i);
                const due = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
                order += 1;
                const m = { id: nextId(), project_id: p.id, title: `${body.title_prefix} ${Number(body.start_number || 1) + i}`, description: null,
                    milestone_type: body.milestone_type, due_date: due, sort_order: order };
                db.progress.milestones.push(m);
                created.push(m);
            }
            save();
            return delay(created);
        },

        async removeMilestone(id) {
            const m = db.progress.milestones.find((x) => x.id === id);
            if (!m) fail(404, "Không tìm thấy mốc");
            requireManage(m.project_id);
            if (db.reports.items.some((r) => r.milestone_id === id)) fail(409, "Mốc đã có báo cáo, không xoá được");
            db.progress.tasks = db.progress.tasks.filter((t) => t.milestone_id !== id);
            db.progress.milestones = db.progress.milestones.filter((x) => x.id !== id);
            save();
            return delay(null);
        },

        async saveTask(projectId, id, body) {
            const p = requireManage(projectId);
            if (!body.title || body.title.trim().length < 3) fail(422, "Tiêu đề task cần ít nhất 3 ký tự");
            if (!body.deadline) fail(422, "Chọn hạn hoàn thành");
            if (body.assignee_id && !p.member_ids.includes(body.assignee_id)) fail(422, "Người nhận không thuộc nhóm đồ án này");
            if (body.milestone_id && !db.progress.milestones.some((m) => m.id === body.milestone_id && m.project_id === p.id)) fail(422, "Mốc không thuộc đồ án này");
            const fields = pick(body, ["title", "description", "priority", "deadline", "milestone_id", "assignee_id"]);
            let t;
            if (id) {
                t = db.progress.tasks.find((x) => x.id === id && x.project_id === p.id);
                if (!t) fail(404, "Không tìm thấy task");
                Object.assign(t, fields);
            } else {
                t = { id: nextId(), project_id: p.id, status: "TODO", completed_at: null, description: null, priority: "MEDIUM", milestone_id: null, assignee_id: null, ...fields };
                db.progress.tasks.push(t);
                notify(t.assignee_id ? [t.assignee_id] : p.member_ids, "TASK_ASSIGNED",
                    t.assignee_id ? "Bạn được giao task mới" : "Nhóm bạn được giao task mới",
                    `${t.title} — hạn ${GPM.fmtDateTime(t.deadline)}`, "TASK", t.id, p.id);
            }
            save();
            return delay(taskView(t));
        },

        async removeTask(id) {
            const t = db.progress.tasks.find((x) => x.id === id);
            if (!t) fail(404, "Không tìm thấy task");
            requireManage(t.project_id);
            db.progress.tasks = db.progress.tasks.filter((x) => x.id !== id);
            save();
            return delay(null);
        },

        /** Sinh viên: chỉ task của mình / cả nhóm, không mở lại task đã xong. GVHD: đổi tự do. */
        async setTaskStatus(id, status) {
            const v = viewer();
            const t = db.progress.tasks.find((x) => x.id === id);
            if (!t) fail(404, "Không tìm thấy task");
            const p = findProject(t.project_id, v);
            if (!ACTIVE_PROJECT.includes(p.status)) fail(409, "Đồ án đã kết thúc, chỉ xem được");
            if (!["TODO", "IN_PROGRESS", "DONE"].includes(status)) fail(422, "Trạng thái không hợp lệ");
            if (v.role === "STUDENT") {
                if (t.assignee_id && t.assignee_id !== v.id) fail(403, "Task này giao cho bạn khác trong nhóm");
                if (t.status === "DONE" && status !== "DONE") fail(403, "Chỉ giảng viên mở lại được task đã xong");
            } else if (!(v.role === "LECTURER" && p.advisor_id === v.id)) {
                fail(403, "Bạn chỉ được xem tiến độ của nhóm này");
            }
            t.status = status;
            t.completed_at = status === "DONE" ? (t.completed_at || nowLocal()) : null;
            save();
            return delay(taskView(t));
        },

        /* ---------- Sprint 4: báo cáo tiến độ ---------- */
        async reportList(projectId) {
            const v = viewer();
            const p = findProject(projectId, v);
            const active = ACTIVE_PROJECT.includes(p.status);
            const w = db.reports.final_window;
            const now = new Date();
            const reportView = (r) => {
                const ms = db.progress.milestones.find((m) => m.id === r.milestone_id);
                const due = ms ? GPM.toDate(`${ms.due_date}T23:59:59`) : (r.report_type === "FINAL" && w ? GPM.toDate(w.end_at) : null);
                return { ...r, submitted_by: person(r.submitted_by), reviewed_by: r.reviewed_by ? person(r.reviewed_by) : null,
                    is_late: !!due && GPM.toDate(r.submitted_at) > due };
            };
            return delay({
                project: projectView(p),
                me_id: v.id,
                can_submit: v.role === "STUDENT" && p.member_ids.includes(v.id) && active,
                can_review: v.role === "LECTURER" && p.advisor_id === v.id && active,
                can_revoke_eligibility: p.status === "ELIGIBLE_FOR_DEFENSE",
                milestones: db.progress.milestones.filter((m) => m.project_id === p.id)
                    .sort((a, b) => a.due_date.localeCompare(b.due_date) || a.sort_order - b.sort_order)
                    .map((m) => pick(m, ["id", "title", "due_date", "description"])),
                final_window: w ? { ...w, is_open: GPM.toDate(w.start_at) <= now && now <= GPM.toDate(w.end_at) } : null,
                reports: db.reports.items.filter((r) => r.project_id === p.id).map(reportView)
                    .sort((a, b) => b.version_no - a.version_no),
            });
        },

        /** data: {report_type, milestone_id, title, content, links: [url], files: [File]} — kiểm tra giống backend (R7, R8, R11) */
        async submitReport(projectId, data) {
            const v = viewer();
            const p = findProject(projectId, v);
            if (!(v.role === "STUDENT" && p.member_ids.includes(v.id))) fail(403, "Chỉ thành viên nhóm được nộp báo cáo");
            if (!ACTIVE_PROJECT.includes(p.status)) fail(409, "Đồ án đã kết thúc, chỉ xem được");
            const type = data.report_type === "FINAL" ? "FINAL" : "PROGRESS";
            const msId = type === "FINAL" ? null : Number(data.milestone_id);
            if (type === "PROGRESS" && !db.progress.milestones.some((m) => m.id === msId && m.project_id === p.id)) fail(422, "Chọn mốc của nhóm");
            if (type === "FINAL") {
                const w = db.reports.final_window;
                const now = new Date();
                if (!w || now < GPM.toDate(w.start_at) || now > GPM.toDate(w.end_at)) fail(409, "Chưa đến hoặc đã hết thời gian nộp báo cáo cuối kỳ");
            }
            if (!data.title || data.title.trim().length < 3) fail(422, "Tiêu đề cần ít nhất 3 ký tự");
            const links = data.links || [];
            const files = data.files || [];
            if (!links.length && !files.length) fail(422, "Cần ít nhất 1 file hoặc link đính kèm");
            if (links.some((u) => !/^https?:\/\/\S+$/i.test(u))) fail(422, "Link phải bắt đầu bằng http:// hoặc https://");
            files.forEach((f) => {
                if (![PDF, DOCX].includes(f.type) && !/\.(pdf|docx)$/i.test(f.name)) fail(422, `"${f.name}" không phải PDF hoặc DOCX`);
                if (f.size > 20 * 1024 * 1024) fail(422, `"${f.name}" lớn hơn 20 MB`);
            });
            const same = db.reports.items.filter((r) => r.project_id === p.id && r.report_type === type && (r.milestone_id || null) === msId);
            const latest = same.sort((a, b) => b.version_no - a.version_no)[0];
            if (latest && latest.status === "SUBMITTED") fail(409, "Báo cáo đang chờ giảng viên duyệt, chưa nộp thêm được");
            if (latest && latest.status === "APPROVED") fail(409, "Báo cáo đã được duyệt");
            const r = {
                id: nextId(), project_id: p.id, milestone_id: msId, report_type: type, version_no: latest ? latest.version_no + 1 : 1,
                submitted_by: v.id, title: data.title.trim(), content: data.content || null, status: "SUBMITTED",
                feedback: null, reviewed_by: null, reviewed_at: null, submitted_at: nowLocal(),
                attachments: [
                    ...files.map((f) => {
                        const id = nextId();
                        uploadedFiles.set(id, f);
                        return { id, kind: "FILE", file_name: f.name, mime_type: f.type || (/\.pdf$/i.test(f.name) ? PDF : DOCX), file_size_bytes: f.size, url: null };
                    }),
                    ...links.map((url) => ({ id: nextId(), kind: "LINK", file_name: null, mime_type: null, file_size_bytes: null, url })),
                ],
            };
            db.reports.items.push(r);
            notify([p.advisor_id], "REPORT_SUBMITTED", r.version_no > 1 ? "Nhóm nộp lại báo cáo" : "Nhóm nộp báo cáo",
                `${person(v.id).full_name} nộp "${r.title}"`, "PROGRESS_REPORT", r.id, p.id);
            save();
            return delay(r);
        },

        async setEligibility(id, eligible) {
            const v = viewer();
            const p = findProject(id, v);
            if (v.role !== "LECTURER" || p.advisor_id !== v.id) fail(403, "Chỉ GVHD được xác nhận");
            if (!ACTIVE_PROJECT.includes(p.status)) fail(409, "Đồ án đã kết thúc");
            if (eligible && !db.reports.items.some((r) => r.project_id === id && r.report_type === "FINAL" && r.status === "APPROVED")) {
                fail(400, "Cần duyệt báo cáo cuối kỳ trước khi xác nhận");
            }
            p.status = eligible ? "ELIGIBLE_FOR_DEFENSE" : "IN_PROGRESS";
            save();
            return delay(projectView(p));
        },

        /** body: {decision, feedback, mark_eligible} — chỉ GVHD, chỉ bản đang SUBMITTED (R9) */
        async reviewReport(id, body) {
            const v = viewer();
            const r = db.reports.items.find((x) => x.id === id);
            if (!r) fail(404, "Không tìm thấy báo cáo");
            const p = findProject(r.project_id, v);
            if (!(v.role === "LECTURER" && p.advisor_id === v.id)) fail(403, "Chỉ giảng viên hướng dẫn của nhóm được duyệt");
            if (!ACTIVE_PROJECT.includes(p.status)) fail(409, "Đồ án đã kết thúc, chỉ xem được");
            if (r.status !== "SUBMITTED") fail(409, "Báo cáo này đã được duyệt trước đó");
            if (!["APPROVED", "REVISION_REQUESTED"].includes(body.decision)) fail(422, "Chọn Duyệt hoặc Yêu cầu sửa");
            if (body.mark_eligible && body.decision !== "APPROVED") fail(422, "Chỉ được xác nhận đủ điều kiện bảo vệ khi đồng thời duyệt báo cáo");
            if (body.mark_eligible && r.report_type !== "FINAL") fail(400, "Chỉ có thể xác nhận đủ điều kiện bảo vệ khi duyệt báo cáo cuối kỳ (FINAL)");
            const feedback = (body.feedback || "").trim();
            if (body.decision === "REVISION_REQUESTED" && !feedback) fail(422, "Nhập nhận xét để nhóm biết cần sửa gì");
            Object.assign(r, { status: body.decision, feedback: feedback || null, reviewed_by: v.id, reviewed_at: nowLocal() });
            if (body.mark_eligible && p.status !== "ELIGIBLE_FOR_DEFENSE") p.status = "ELIGIBLE_FOR_DEFENSE";
            const extra = body.mark_eligible ? " (Đồ án đã được xác nhận đủ điều kiện bảo vệ)" : "";
            notify(p.member_ids, "REPORT_REVIEWED", body.decision === "APPROVED" ? "Báo cáo đã được duyệt" : "Báo cáo cần sửa",
                `${r.title}${extra}${feedback ? ` — ${feedback}` : ""}`, "PROGRESS_REPORT", r.id, p.id);
            save();
            return delay(r);
        },

        async downloadAttachment(att) {
            const file = uploadedFiles.get(att.id);
            if (!file) fail(404, "Chế độ xem thử không có nội dung file mẫu. Với API thật, file tải về từ máy chủ.");
            GPM.saveBlob(file, att.file_name);
            return null;
        },

        /* ---------- Sprint 4: lịch họp ---------- */
        async listRooms() {
            return delay(db.meetings.rooms);
        },

        async meetingWeek(from, to) {
            const v = viewer();
            const now = new Date();
            const minMs = CANCEL_MIN_HOURS * 3600 * 1000;
            const myProject = v.role === "STUDENT" ? db.progress.projects.find((p) => p.member_ids.includes(v.id)) : null;
            const lecturerId = v.role === "LECTURER" ? v.id : (myProject ? myProject.advisor_id : null);
            const groupUpcoming = myProject && db.meetings.slots.find((x) => x.status === "BOOKED" && x.project_id === myProject.id && GPM.toDate(x.start_at) > now);

            const view = (x) => {
                const start = GPM.toDate(x.start_at);
                const future = start > now;
                const mine = v.role === "LECTURER" || (!!myProject && x.project_id === myProject.id);
                const proj = x.project_id ? db.progress.projects.find((p) => p.id === x.project_id) : null;
                const out = {
                    id: x.id, start_at: x.start_at, end_at: x.end_at, mode: x.mode, meeting_link: x.meeting_link,
                    room: x.room_id ? pick(db.meetings.rooms.find((r) => r.id === x.room_id) || {}, ["id", "code", "name"]) : null,
                    agenda: x.agenda, status: x.status, is_mine: mine,
                    project: mine && proj ? { id: proj.id, topic_title: proj.topic_title, members: proj.member_ids.map(person) } : null,
                    booked_by: mine && x.booked_by ? person(x.booked_by) : null, booked_at: mine ? x.booked_at : null,
                    can_book: false, can_cancel: false, can_delete: false, block_reason: null,
                };
                if (v.role === "LECTURER") {
                    out.can_cancel = x.status === "BOOKED" && future;
                    out.can_delete = x.status === "AVAILABLE" && future;
                } else if (myProject) {
                    if (x.status === "AVAILABLE") {
                        if (!future) out.block_reason = "Slot đã qua.";
                        else if (groupUpcoming) out.block_reason = "Nhóm đã có lịch họp sắp diễn ra. Huỷ lịch đó trước nếu muốn đổi giờ.";
                        else out.can_book = true;
                    } else if (x.status === "BOOKED" && mine && future) {
                        if (start - now >= minMs) out.can_cancel = true;
                        else out.block_reason = `Còn dưới ${CANCEL_MIN_HOURS} giờ, liên hệ giảng viên để huỷ.`;
                    }
                }
                return out;
            };

            const inWeek = (x) => x.start_at.slice(0, 10) >= from && x.start_at.slice(0, 10) <= to;
            const mineSlots = db.meetings.slots.filter((x) => x.lecturer_id === lecturerId);
            const upcoming = mineSlots.filter((x) => x.status === "BOOKED" && GPM.toDate(x.start_at) > now
                && (v.role === "LECTURER" || x.project_id === (myProject && myProject.id)));
            const byStart = (a, b) => a.start_at.localeCompare(b.start_at);
            return delay({
                me_id: v.id,
                role: v.role,
                cancel_min_hours: CANCEL_MIN_HOURS,
                lecturer: lecturerId ? person(lecturerId) : null,
                project: myProject ? { id: myProject.id, topic_title: myProject.topic_title } : null,
                upcoming: upcoming.sort(byStart).map(view),
                slots: mineSlots.filter(inWeek).sort(byStart).map(view),
            });
        },

        /** body: {date, start_time, end_time, mode, meeting_link, room_id, agenda} -> {created, skipped} (R10, Q13) */
        async openMeetingSlots(body) {
            const v = viewer();
            if (v.role !== "LECTURER") fail(403, "Chỉ giảng viên mở được khung giờ họp");
            if (!body.date || !body.start_time || !body.end_time) fail(422, "Chọn ngày, giờ bắt đầu và giờ kết thúc");
            const toMin = (t) => { const [h, m] = t.split(":").map(Number); return h * 60 + m; };
            const fromMin = toMin(body.start_time);
            const toMinV = toMin(body.end_time);
            if (toMinV - fromMin < 30) fail(422, "Khung giờ cần dài ít nhất 30 phút");
            if (body.mode === "OFFLINE" && !body.room_id) fail(422, "Họp trực tiếp cần chọn phòng");
            if (body.mode === "ONLINE" && !/^https?:\/\/\S+$/i.test(body.meeting_link || "")) fail(422, "Họp online cần link bắt đầu bằng http:// hoặc https://");
            const p = (n) => String(n).padStart(2, "0");
            const hm = (min) => `${p(Math.floor(min / 60))}:${p(min % 60)}`;
            const created = [];
            const skipped = [];
            for (let m = fromMin; m + 30 <= toMinV; m += 30) {
                const start = `${body.date}T${hm(m)}:00`;
                const end = `${body.date}T${hm(m + 30)}:00`;
                if (GPM.toDate(start) <= new Date()) { skipped.push({ start_at: start, reason: "đã qua" }); continue; }
                const same = db.meetings.slots.find((x) => x.lecturer_id === v.id && x.start_at === start);
                if (same && same.status !== "CANCELLED") { skipped.push({ start_at: start, reason: "đã có slot" }); continue; }
                const fields = { end_at: end, mode: body.mode, meeting_link: body.mode === "ONLINE" ? body.meeting_link : null,
                    room_id: body.mode === "OFFLINE" ? Number(body.room_id) : null, agenda: body.agenda || null,
                    status: "AVAILABLE", project_id: null, booked_by: null, booked_at: null };
                // Q13: giờ này từng có slot đã huỷ -> dùng lại dòng đó
                if (same) { Object.assign(same, fields); created.push(same); }
                else { const x = { id: nextId(), lecturer_id: v.id, start_at: start, ...fields }; db.meetings.slots.push(x); created.push(x); }
            }
            if (!created.length && !skipped.length) fail(422, "Khung giờ không đủ một slot 30 phút");
            save();
            return delay({ created, skipped });
        },

        async bookMeetingSlot(id) {
            const v = viewer();
            const x = db.meetings.slots.find((s) => s.id === id);
            if (!x) fail(404, "Không tìm thấy slot");
            const proj = v.role === "STUDENT" ? db.progress.projects.find((p) => p.member_ids.includes(v.id)) : null;
            if (!proj) fail(403, "Chỉ sinh viên đã có nhóm đồ án được đặt lịch");
            if (x.lecturer_id !== proj.advisor_id) fail(403, "Chỉ đặt được slot của giảng viên hướng dẫn nhóm mình");
            if (GPM.toDate(x.start_at) <= new Date()) fail(409, "Slot đã qua");
            if (x.status !== "AVAILABLE") fail(409, "Slot vừa có nhóm khác đặt, chọn slot khác");
            if (db.meetings.slots.some((s) => s.status === "BOOKED" && s.project_id === proj.id && GPM.toDate(s.start_at) > new Date())) {
                fail(409, "Nhóm đã có lịch họp sắp diễn ra");
            }
            Object.assign(x, { status: "BOOKED", project_id: proj.id, booked_by: v.id, booked_at: nowLocal() });
            notify([proj.advisor_id, ...proj.member_ids], "MEETING_BOOKED", "Đã đặt lịch họp",
                `${person(v.id).full_name} đặt lịch họp lúc ${GPM.fmtDateTime(x.start_at)} (nhóm "${proj.topic_title}")`, "MEETING_SLOT", x.id, proj.id);
            save();
            return delay(x);
        },

        async cancelMeetingSlot(id) {
            const v = viewer();
            const x = db.meetings.slots.find((s) => s.id === id);
            if (!x) fail(404, "Không tìm thấy slot");
            if (x.status !== "BOOKED") fail(409, "Slot chưa có nhóm đặt");
            if (GPM.toDate(x.start_at) <= new Date()) fail(409, "Lịch họp đã diễn ra");
            if (v.role === "LECTURER") {
                if (x.lecturer_id !== v.id) fail(403, "Đây không phải lịch của bạn");
                x.status = "CANCELLED";   // giữ lại nhóm đã đặt để xem lịch sử
                const proj = db.progress.projects.find((p) => p.id === x.project_id);
                notify(proj ? proj.member_ids : [], "MEETING_CANCELLED", "Giảng viên đã huỷ lịch họp",
                    `Lịch họp lúc ${GPM.fmtDateTime(x.start_at)} đã bị huỷ. Chọn giờ khác nếu cần.`, "MEETING_SLOT", x.id, x.project_id);
            } else {
                const proj = db.progress.projects.find((p) => p.member_ids.includes(v.id));
                if (!proj || x.project_id !== proj.id) fail(403, "Chỉ huỷ được lịch của nhóm mình");
                if (GPM.toDate(x.start_at) - new Date() < CANCEL_MIN_HOURS * 3600 * 1000) fail(409, `Còn dưới ${CANCEL_MIN_HOURS} giờ, liên hệ giảng viên để huỷ`);
                notify([proj.advisor_id, ...proj.member_ids], "MEETING_CANCELLED", "Nhóm đã huỷ lịch họp",
                    `${person(v.id).full_name} huỷ lịch họp lúc ${GPM.fmtDateTime(x.start_at)} (nhóm "${proj.topic_title}")`, "MEETING_SLOT", x.id, proj.id);
                Object.assign(x, { status: "AVAILABLE", project_id: null, booked_by: null, booked_at: null });
            }
            save();
            return delay(x);
        },

        async removeMeetingSlot(id) {
            const v = viewer();
            const x = db.meetings.slots.find((s) => s.id === id);
            if (!x) fail(404, "Không tìm thấy slot");
            if (v.role !== "LECTURER" || x.lecturer_id !== v.id) fail(403, "Đây không phải slot của bạn");
            if (x.status === "BOOKED") fail(409, "Slot đã có nhóm đặt: huỷ lịch thay vì xoá");
            db.meetings.slots = db.meetings.slots.filter((s) => s.id !== id);
            save();
            return delay(null);
        },

        /* ---------- Sprint 4: chuông thông báo + khối trọng tâm tiến độ ---------- */
        async listNotifications() {
            const v = viewer();
            const list = db.notifications.filter((n) => n.user_id === v.id)
                .sort((a, b) => (a.is_read - b.is_read) || b.created_at.localeCompare(a.created_at))
                .slice(0, 20)
                .map((n) => ({ ...n, source: SOURCE[n.ref_type] || "Hệ thống", pinned: false }));
            return delay(list);
        },

        async readNotification(id) {
            const n = db.notifications.find((x) => x.id === id && x.user_id === viewer().id);
            if (!n) fail(404, "Không tìm thấy thông báo");
            n.is_read = true;
            save();
            return delay(null);
        },

        async readAllNotifications() {
            const me = viewer().id;
            db.notifications.forEach((n) => { if (n.user_id === me) n.is_read = true; });
            save();
            return delay(null);
        },

        async progressSummary() {
            const v = viewer();
            const now = new Date();
            const upcomingBooked = (x) => x.status === "BOOKED" && GPM.toDate(x.start_at) > now;
            const meetingView = (x) => {
                const proj = db.progress.projects.find((p) => p.id === x.project_id);
                const room = x.room_id ? db.meetings.rooms.find((r) => r.id === x.room_id) : null;
                return { id: x.id, start_at: x.start_at, end_at: x.end_at, mode: x.mode, meeting_link: x.meeting_link,
                    room: room ? pick(room, ["id", "code", "name"]) : null, agenda: x.agenda,
                    project: proj ? { id: proj.id, topic_title: proj.topic_title } : null };
            };
            if (v.role === "STUDENT") {
                const p = db.progress.projects.find((x) => x.member_ids.includes(v.id));
                if (!p) return delay({ role: "STUDENT", project: null, tasks: [], meeting: null, revisions: [] });
                const week = new Date(now.getTime() + 7 * 24 * 3600 * 1000);
                const tasks = db.progress.tasks
                    .filter((t) => t.project_id === p.id && t.status !== "DONE" && (!t.assignee_id || t.assignee_id === v.id)
                        && GPM.toDate(t.deadline) <= week)
                    .sort((a, b) => a.deadline.localeCompare(b.deadline))
                    .map((t) => pick(taskView(t), ["id", "title", "deadline", "is_overdue", "assignee", "status"]));
                const meeting = db.meetings.slots.filter((x) => x.project_id === p.id && upcomingBooked(x))
                    .sort((a, b) => a.start_at.localeCompare(b.start_at))[0];
                // Mỗi mốc lấy bản mới nhất; còn đang REVISION_REQUESTED thì cần nộp lại
                const latest = {};
                db.reports.items.filter((r) => r.project_id === p.id).forEach((r) => {
                    const key = `${r.report_type}-${r.milestone_id}`;
                    if (!latest[key] || latest[key].version_no < r.version_no) latest[key] = r;
                });
                const revisions = Object.values(latest).filter((r) => r.status === "REVISION_REQUESTED").map((r) => {
                    const ms = db.progress.milestones.find((m) => m.id === r.milestone_id);
                    return { id: r.id, title: r.title, version_no: r.version_no, feedback: r.feedback,
                        milestone_title: ms ? ms.title : "Báo cáo cuối kỳ" };
                });
                return delay({ role: "STUDENT", project: { id: p.id, topic_title: p.topic_title }, tasks,
                    meeting: meeting ? meetingView(meeting) : null, revisions });
            }
            if (v.role === "LECTURER") {
                const mine = db.progress.projects.filter((p) => p.advisor_id === v.id);
                const ids = mine.map((p) => p.id);
                const pending_reports = db.reports.items.filter((r) => ids.includes(r.project_id) && r.status === "SUBMITTED")
                    .sort((a, b) => a.submitted_at.localeCompare(b.submitted_at))
                    .map((r) => {
                        const ms = db.progress.milestones.find((m) => m.id === r.milestone_id);
                        const p = mine.find((x) => x.id === r.project_id);
                        return { id: r.id, title: r.title, version_no: r.version_no, submitted_at: r.submitted_at,
                            is_late: !!ms && GPM.toDate(r.submitted_at) > GPM.toDate(`${ms.due_date}T23:59:59`),
                            project: { id: p.id, topic_title: p.topic_title } };
                    });
                const meetings = db.meetings.slots.filter((x) => x.lecturer_id === v.id && upcomingBooked(x))
                    .sort((a, b) => a.start_at.localeCompare(b.start_at)).slice(0, 5).map(meetingView);
                const overdue_projects = mine.map(projectView).filter((p) => p.overdue_count)
                    .map((p) => ({ id: p.id, topic_title: p.topic_title, overdue_count: p.overdue_count }));
                return delay({ role: "LECTURER", pending_reports, meetings, overdue_projects });
            }
            return delay({ role: v.role });
        },

        async getArchive(semesterId) {
            return delay(db.archive[semesterId] || { topics: [], projects: [] });
        },
    };
})();
