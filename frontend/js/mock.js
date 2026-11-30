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

    function load() {
        try {
            const raw = sessionStorage.getItem(STORE_KEY);
            if (raw) return JSON.parse(raw);
        } catch { /* bỏ qua */ }
        return JSON.parse(JSON.stringify(SEED));
    }

    let db = load();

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

    GPM.mock = {
        reset() {
            db = JSON.parse(JSON.stringify(SEED));
            save();
        },

        /* ---------- Hồ sơ của người đang xem thử ---------- */
        // Người xem thử không có trong danh sách tài khoản mẫu thì giữ hồ sơ riêng trong db.profiles
        async getProfile(me) {
            const user = db.users.find((u) => u.email === me.email) || (db.profiles || {})[me.email];
            return delay({ must_change_password: false, phone: null, ...me, ...user, roles: me.roles });
        },

        async updateProfile(me, data) {
            let user = db.users.find((u) => u.email === me.email);
            if (!user) {
                db.profiles = db.profiles || {};
                user = db.profiles[me.email] = db.profiles[me.email] || {};
            }
            user.phone = data.phone || null;
            save();
            return delay({ ...me, ...user, roles: me.roles });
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
        async listUsers() {
            return delay(db.users);
        },

        async createUser(data) {
            if (db.users.some((u) => u.email === data.email)) fail(409, "Email đã được dùng cho tài khoản khác");
            if (data.user_code && db.users.some((u) => u.user_code === data.user_code)) fail(409, "Mã số đã được dùng cho tài khoản khác");
            const user = {
                id: nextId(), email: data.email, full_name: data.full_name, user_code: data.user_code || null,
                phone: data.phone || null, roles: data.roles, is_active: data.is_active !== false,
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
            ["email", "full_name", "user_code", "phone", "roles", "is_active"].forEach((key) => {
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
            const errors = [];
            let success = 0;
            rows.forEach((row) => {
                if (db.users.some((u) => u.email === row.email)) {
                    errors.push({ line: row.line, code: "DUPLICATE_EMAIL", message: `Email ${row.email} đã tồn tại` });
                } else if (row.user_code && db.users.some((u) => u.user_code === row.user_code)) {
                    errors.push({ line: row.line, code: "DUPLICATE_CODE", message: `Mã số ${row.user_code} đã tồn tại` });
                } else {
                    db.users.push({
                        id: nextId(), email: row.email, full_name: row.full_name, user_code: row.user_code || null,
                        phone: row.phone || null, roles: row.roles, is_active: true, locked_until: null,
                        created_at: new Date().toISOString(),
                    });
                    success += 1;
                }
            });
            save();
            return delay({ total: rows.length, success, errors });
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

        async getArchive(semesterId) {
            return delay(db.archive[semesterId] || { topics: [], projects: [] });
        },
    };
})();
