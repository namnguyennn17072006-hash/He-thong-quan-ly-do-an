/*
  Lớp dữ liệu: các trang chỉ gọi GPM.data.*, không gọi fetch trực tiếp.
  - Chế độ xem thử (?preview=...) -> dữ liệu mẫu trong js/mock.js
  - Bình thường -> gọi API (danh sách endpoint xem frontend/README.md, mục "API frontend đang gọi")
  Khi backend chốt endpoint khác, chỉ cần sửa file này.
*/
(function () {
    const GPM = (window.GPM = window.GPM || {});
    const useMock = () => !!GPM.previewRole();

    /* Trang Sprint 3 chỉ chạy với API thật */
    function needApi(path, options) {
        if (useMock()) {
            return Promise.reject(new GPM.ApiError(0, "Trang này chưa có dữ liệu xem thử. Bỏ ?preview khỏi địa chỉ và đăng nhập bằng tài khoản demo."));
        }
        return GPM.api(path, options);
    }

    /* ---------- Đổi dữ liệu Sprint 3 về dạng khối "trọng tâm" ở trang Tổng quan ---------- */
    function toStudentFocus(d) {
        const acc = d.accepted;
        const shown = d.registrations.filter((r) => r.status !== "CANCELLED" || !acc);
        return {
            period: d.period.name,
            status: acc ? "APPROVED" : (d.registrations.some((r) => r.status === "PENDING") ? "PENDING" : null),
            topic: acc ? { title: acc.topic_title, advisor: acc.advisor_name, advisor_email: acc.advisor_email } : null,
            teammates: acc ? acc.teammates : [],
            preferences: shown
                .sort((a, b) => a.preference_rank - b.preference_rank)
                .map((r) => ({ priority: r.preference_rank, title: r.topic_title, lecturer: r.lecturer_name, status: r.status })),
            registration: d.period.registration,
            // Để trang Tổng quan nhắc "có thay đổi chưa gửi" (bản nháp ở GPM.prefDraft)
            periodId: d.period.id,
            canEdit: d.can_edit,
            submitted: d.registrations.filter((r) => r.status === "PENDING")
                .sort((a, b) => a.preference_rank - b.preference_rank)
                .map((r) => ({ topic_id: r.topic_id, message: r.message || "" })),
        };
    }

    function toLecturerFocus(d) {
        return {
            topics: d.topics.map((t) => {
                const last = t.reviews[0];
                return {
                    title: t.title, status: t.status, max_students: t.max_students, students: t.students,
                    pending: t.pending_count,
                    note: ["REVISION_REQUESTED", "REJECTED"].includes(t.status) && last ? last.note : null,
                };
            }),
        };
    }

    function toHeadFocus(d) {
        const count = (s) => d.topics.filter((t) => t.status === s).length;
        const stat = d.stats[0] || null;
        return {
            approved: count("APPROVED"),
            rejected: count("REJECTED"),
            revision: count("REVISION_REQUESTED"),
            pending: d.topics.filter((t) => t.status === "PENDING_APPROVAL")
                .sort((a, b) => GPM.toDate(a.updated_at) - GPM.toDate(b.updated_at))
                .map((t) => ({ title: t.title, lecturer: t.lecturer.full_name, submitted_at: t.updated_at })),
            // Chỗ trong đề tài của khoa + sinh viên toàn trường chưa có đề tài (không đếm "sinh viên của khoa")
            seats: stat ? { total: stat.seats_total, taken: stat.seats_taken, unassigned: stat.students_unassigned } : null,
        };
    }

    GPM.data = {
        /* Tài khoản của người đang đăng nhập (trang Hồ sơ) */
        profile: {
            /** -> {id, email, full_name, user_code, phone, roles[], must_change_password} */
            get: () => (useMock() ? GPM.mock.getProfile(GPM.currentUser()) : GPM.api("/api/auth/me")),
            /** body: {current_password, new_password}. Sai mật khẩu hiện tại: 400 (không dùng 401) */
            changePassword: (body) => (useMock()
                ? GPM.mock.changePassword(GPM.currentUser(), body)
                : GPM.api("/api/auth/change-password", { method: "POST", body })),
        },

        users: {
            list: () => (useMock() ? GPM.mock.listUsers() : GPM.api("/api/users")),
            create: (body) => (useMock() ? GPM.mock.createUser(body) : GPM.api("/api/users", { method: "POST", body })),
            update: (id, body) => (useMock() ? GPM.mock.updateUser(id, body) : GPM.api(`/api/users/${id}`, { method: "PUT", body })),
            unlock: (id) => (useMock() ? GPM.mock.unlockUser(id) : GPM.api(`/api/users/${id}/unlock`, { method: "POST" })),
            /** rows: [{line, email, full_name, user_code, phone, roles[]}] -> {total, success, created[{line, email, full_name, user_code, initial_password}], errors[{line, code, message}]} */
            importRows: (rows) => (useMock() ? GPM.mock.importUsers(rows) : GPM.api("/api/users/import", { method: "POST", body: { rows } })),
        },

        /*
          Sprint 3 — đề tài & nguyện vọng. Mọi lời gọi làm việc trên đợt đồ án của học kỳ hiện tại.
          Kết quả danh sách có dạng {period: {id, name, semester_name, proposal, registration}, topics: [...]},
          trong đó proposal / registration = {type, name, start_at, end_at, state: upcoming|open|closed} hoặc null.
          Chế độ xem thử chưa có dữ liệu mẫu cho các trang này (chỉ khối "trọng tâm" ở Tổng quan có).
        */
        topics: {
            /** Đề tài đã duyệt (mọi vai trò). Sinh viên: mỗi đề tài kèm my_registration {id, preference_rank, status} */
            catalog: () => needApi("/api/topics"),
            /** Đề tài của giảng viên đang đăng nhập (mọi trạng thái, kèm reviews[] và students[]) */
            mine: () => needApi("/api/topics/mine"),
            /** Đề tài thuộc bộ môn của CNBM (mọi trạng thái), kèm stats: [{seats_total, seats_taken, students_unassigned}] */
            review: () => needApi("/api/topics/review"),
            /** body: {title, description, required_skills, max_students} */
            save: (id, body) => needApi(id ? `/api/topics/${id}` : "/api/topics", { method: id ? "PUT" : "POST", body }),
            remove: (id) => needApi(`/api/topics/${id}`, { method: "DELETE" }),
            /** body: {decision: APPROVED | REJECTED | REVISION_REQUESTED, note} */
            decide: (id, body) => needApi(`/api/topics/${id}/review`, { method: "POST", body }),
        },

        registrations: {
            /** -> {period, registrations[], accepted|null, can_edit, blocked_reason} */
            mine: () => needApi("/api/registrations/me"),
            /** preferences: [{topic_id, message}] theo thứ tự NV1..NV3 -> như mine() */
            save: (preferences) => needApi("/api/registrations/me", { method: "PUT", body: { preferences } }),
            cancel: (id) => needApi(`/api/registrations/${id}/cancel`, { method: "POST" }),
            /** Giảng viên: -> {period, topics: [{id, title, max_students, approved_count, is_full, registrations[]}]} */
            incoming: () => needApi("/api/registrations/incoming"),
            /** body: {decision: APPROVED | REJECTED, note} -> như incoming() */
            decide: (id, body) => needApi(`/api/registrations/${id}/decision`, { method: "POST", body }),
        },

        /*
          Sinh viên toàn trường chưa có đề tài. CNBM: phân công vào đề tài còn chỗ của khoa mình (sau mốc đăng ký).
          Giáo vụ: chỉ xem (scope = "STAFF").
        */
        assignments: {
            /** -> {period, scope: HEAD|STAFF, department_name, students_total, can_assign, blocked_reason, students[], topics[]} */
            overview: () => needApi("/api/assignments"),
            /** body: {student_id, topic_id, note} -> như overview() */
            assign: (body) => needApi("/api/assignments", { method: "POST", body }),
        },

        /*
          Khối "trọng tâm" theo vai trò ở trang Tổng quan. Chế độ xem thử dùng dữ liệu mẫu;
          bình thường đổi dữ liệu API Sprint 3 về đúng dạng trang Tổng quan đang vẽ.
        */
        focus: {
            student: () => (useMock() ? GPM.mock.focus("student") : GPM.api("/api/registrations/me").then(toStudentFocus)),
            lecturer: () => (useMock() ? GPM.mock.focus("lecturer") : GPM.api("/api/topics/mine").then(toLecturerFocus)),
            head: () => (useMock() ? GPM.mock.focus("head") : GPM.api("/api/topics/review").then(toHeadFocus)),
        },

        announcements: {
            /** -> [{id, source, title, body, pinned, created_at}] — backend tự lọc theo vai trò người gọi */
            list: (roles) => (useMock() ? GPM.mock.listAnnouncements(roles) : GPM.api("/api/announcements")),
        },

        semesters: {
            /**
              -> [{id, code, name, start_date, end_date, is_current, periods:[{id, name, description, milestones:[{type, start_at, end_at}]}]}]
              GET /api/semesters đã trả kèm periods và milestones của từng học kỳ.
            */
            list: () => (useMock() ? GPM.mock.listSemesters() : GPM.api("/api/semesters")),
            save: (id, body) => (useMock()
                ? GPM.mock.saveSemester(id, body)
                : GPM.api(id ? `/api/semesters/${id}` : "/api/semesters", { method: id ? "PUT" : "POST", body })),
            savePeriod: (semesterId, periodId, body) => (useMock()
                ? GPM.mock.savePeriod(semesterId, periodId, body)
                : GPM.api(periodId ? `/api/periods/${periodId}` : `/api/semesters/${semesterId}/periods`, { method: periodId ? "PUT" : "POST", body })),
            /**
              -> {topics:[{id, title, lecturer, max_students, registered, status}], projects:[{id, topic, advisor, students[], status, final_score}]}
              Gồm cả đề tài đã đóng (CLOSED) của kỳ cũ; backend tự ẩn final_score với tài khoản chỉ là sinh viên.
            */
            archive: (id) => (useMock() ? GPM.mock.getArchive(id) : GPM.api(`/api/semesters/${id}/archive`)),
        },
    };

    /* ---------- Nhãn tiếng Việt cho mã trạng thái ---------- */
    GPM.MILESTONE_TYPES = {
        TOPIC_PROPOSAL: "GV đề xuất đề tài",
        TOPIC_REGISTRATION: "Sinh viên đăng ký đề tài",
        REPORT_SUBMISSION: "Nộp báo cáo cuối kỳ",
        DEFENSE: "Bảo vệ trước hội đồng",
    };

    GPM.TOPIC_STATUS = {
        PENDING_APPROVAL: ["Chờ duyệt", "warning"],
        APPROVED: ["Đã duyệt", "success"],
        REVISION_REQUESTED: ["Cần chỉnh sửa", "info"],
        REJECTED: ["Từ chối", "danger"],
        CLOSED: ["Đã đóng", ""],
    };

    /* Quyết định của Chủ nhiệm bộ môn (lịch sử duyệt) */
    GPM.REVIEW_DECISION = {
        APPROVED: ["Duyệt", "success"],
        REVISION_REQUESTED: ["Yêu cầu sửa", "info"],
        REJECTED: ["Từ chối", "danger"],
    };

    /* Trạng thái nguyện vọng: backend dùng APPROVED; ACCEPTED giữ cho dữ liệu xem thử cũ */
    GPM.PREFERENCE_STATUS = {
        PENDING: ["Chờ giảng viên duyệt", "warning"],
        APPROVED: ["Được nhận", "success"],
        ACCEPTED: ["Được nhận", "success"],
        REJECTED: ["Bị từ chối", "danger"],
        CANCELLED: ["Đã huỷ", ""],   // sinh viên tự huỷ, hoặc tự huỷ khi được nhận vào nguyện vọng khác
    };

    GPM.PROJECT_STATUS = {
        IN_PROGRESS: ["Đang thực hiện", "info"],
        ELIGIBLE_FOR_DEFENSE: ["Đủ điều kiện bảo vệ", "warning"],
        DEFENDED: ["Đã bảo vệ", "success"],
        CANCELLED: ["Đã huỷ", "danger"],
    };

    GPM.badge = function (map, code) {
        const [label, tone] = map[code] || [code, ""];
        return `<span class="badge${tone ? ` badge-${tone}` : ""}">${GPM.esc(label)}</span>`;
    };
})();
