/*
  Lớp dữ liệu: các trang chỉ gọi GPM.data.*, không gọi fetch trực tiếp.
  - Chế độ xem thử (?preview=...) -> dữ liệu mẫu trong js/mock.js
  - Bình thường -> gọi API (danh sách endpoint xem frontend/README.md, mục "API frontend đang gọi")
  Khi backend chốt endpoint khác, chỉ cần sửa file này.
*/
(function () {
    const GPM = (window.GPM = window.GPM || {});
    const useMock = () => !!GPM.previewRole();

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
          Khối "trọng tâm" theo vai trò ở trang Tổng quan, dùng dữ liệu của Sprint 3.
          Chưa có API: chế độ xem thử trả dữ liệu mẫu, bình thường trả null (trang hiện
          "có ở Sprint 3"). Khi làm Sprint 3, thay null bằng lời gọi API tương ứng.
        */
        focus: {
            student: () => (useMock() ? GPM.mock.focus("student") : Promise.resolve(null)),   // -> GET /api/registrations/me
            lecturer: () => (useMock() ? GPM.mock.focus("lecturer") : Promise.resolve(null)), // -> GET /api/topics?mine=true
            head: () => (useMock() ? GPM.mock.focus("head") : Promise.resolve(null)),         // -> GET /api/topics?status=PENDING_APPROVAL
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

    GPM.PREFERENCE_STATUS = {
        PENDING: ["Chờ giảng viên duyệt", "warning"],
        ACCEPTED: ["Được nhận", "success"],
        REJECTED: ["Bị từ chối", "danger"],
        CANCELLED: ["Đã huỷ", ""],   // tự huỷ khi được nhận vào nguyện vọng khác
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
