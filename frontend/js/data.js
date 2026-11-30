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
            /** body: {phone} -> user. Người dùng chỉ tự sửa được số điện thoại */
            update: (body) => (useMock() ? GPM.mock.updateProfile(GPM.currentUser(), body) : GPM.api("/api/auth/me", { method: "PATCH", body })),
            /** body: {current_password, new_password} -> 204. Sai mật khẩu hiện tại: 400 (không dùng 401) */
            changePassword: (body) => (useMock()
                ? GPM.mock.changePassword(GPM.currentUser(), body)
                : GPM.api("/api/auth/change-password", { method: "POST", body })),
        },

        users: {
            list: () => (useMock() ? GPM.mock.listUsers() : GPM.api("/api/users")),
            create: (body) => (useMock() ? GPM.mock.createUser(body) : GPM.api("/api/users", { method: "POST", body })),
            update: (id, body) => (useMock() ? GPM.mock.updateUser(id, body) : GPM.api(`/api/users/${id}`, { method: "PUT", body })),
            unlock: (id) => (useMock() ? GPM.mock.unlockUser(id) : GPM.api(`/api/users/${id}/unlock`, { method: "POST" })),
            /** rows: [{line, email, full_name, user_code, phone, roles[]}] -> {total, success, errors[{line, code, message}]} */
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
              Backend trả học kỳ và đợt ở hai API riêng nên ghép lại ở đây:
              GET /api/v1/semesters + GET /api/v1/semesters/{id}/periods cho từng học kỳ.
            */
            list: () => (useMock() ? GPM.mock.listSemesters() : listSemestersWithPeriods()),
            save: (id, body) => (useMock()
                ? GPM.mock.saveSemester(id, body)
                : GPM.api(id ? `/api/semesters/${id}` : "/api/semesters", { method: id ? "PUT" : "POST", body })),
            savePeriod: (semesterId, periodId, body) => (useMock()
                ? GPM.mock.savePeriod(semesterId, periodId, body)
                : GPM.api(periodId ? `/api/periods/${periodId}` : `/api/semesters/${semesterId}/periods`, { method: periodId ? "PUT" : "POST", body })),
            /** -> {topics:[{id, title, lecturer, max_students, registered, status}], projects:[{id, topic, advisor, students[], status, final_score}]} */
            archive: (id) => (useMock() ? GPM.mock.getArchive(id) : getArchive(id)),
        },
    };

    async function listSemestersWithPeriods() {
        const semesters = await GPM.api("/api/semesters");
        const periods = await Promise.all(semesters.map((s) => GPM.api(`/api/semesters/${s.id}/periods`)));
        return semesters.map((s, i) => ({ ...s, periods: periods[i] }));
    }

    /* Backend có GET /semesters/{id}/topics và /projects; đổi tên trường cho khớp trang Lưu trữ */
    async function getArchive(id) {
        const [topics, projects] = await Promise.all([
            GPM.api(`/api/semesters/${id}/topics`),
            GPM.api(`/api/semesters/${id}/projects`),
        ]);
        // Số SV đã nhận của đề tài = số thành viên đồ án làm đề tài đó
        const taken = {};
        projects.forEach((p) => { taken[p.topic_id] = (taken[p.topic_id] || 0) + p.students.length; });
        return {
            topics: topics.map((t) => ({
                id: t.id, title: t.title, lecturer: t.lecturer_name,
                max_students: t.max_students, registered: taken[t.id] || 0, status: t.status,
            })),
            projects: projects.map((p) => ({
                id: p.id, topic: p.topic_title, advisor: p.advisor_name,
                students: p.students, status: p.status,
                final_score: p.final_score ?? null,   // backend chưa trả điểm -> hiện "—"
            })),
        };
    }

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
