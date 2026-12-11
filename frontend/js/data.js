/*
  Lớp dữ liệu: các trang chỉ gọi GPM.data.*, không gọi fetch trực tiếp.
  - Chế độ xem thử (?preview=...) -> dữ liệu mẫu trong js/mock.js
  - Bình thường -> gọi API (danh sách endpoint xem frontend/README.md, mục "API frontend đang gọi")
  Khi backend chốt endpoint khác, chỉ cần sửa file này.
*/
(function () {
    const GPM = (window.GPM = window.GPM || {});
    const useMock = () => !!GPM.previewRole();
    /* Vai trò đang chọn ở thanh trên (layout.js) */
    const activeRole = () => GPM.activeRole(GPM.currentUser());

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
          Sprint 4 — tiến độ đồ án: mốc & task (S4.1). Đề xuất hợp đồng API cho backend (việc 0.2 trong backlog).
          Người có nhiều vai trò (GV kiêm CNBM) gửi kèm ?role= để backend biết đang xem với vai trò nào.
          project = {id, topic_title, status, advisor: {id, full_name}, members: [{id, full_name, student_code}],
                     task_total, task_done, overdue_count}
          milestone = {id, project_id, title, description, milestone_type: WEEKLY|MONTHLY|CUSTOM, due_date, sort_order}
          task = {id, project_id, milestone_id, title, description, priority: LOW|MEDIUM|HIGH, deadline,
                  status: TODO|IN_PROGRESS|DONE, assignee: {id, full_name}|null (null = cả nhóm), completed_at, is_overdue}
        */
        progress: {
            /** -> {period: {id, name}, scope, projects: [project]} — GV: nhóm mình hướng dẫn; SV: nhóm của mình; CNBM: nhóm của khoa; giáo vụ: tất cả */
            projects: () => (useMock() ? GPM.mock.progressProjects()
                : GPM.api("/api/projects", { query: { role: activeRole() } })),
            /** -> {project, me_id, can_manage, can_update_status, milestones: [milestone], tasks: [task + can_update_status]} */
            detail: (id) => (useMock() ? GPM.mock.progressDetail(id)
                : GPM.api(`/api/projects/${id}`, { query: { role: activeRole() } })),
            /** body: {title, description, milestone_type, due_date} */
            saveMilestone: (projectId, id, body) => (useMock() ? GPM.mock.saveMilestone(projectId, id, body)
                : GPM.api(id ? `/api/milestones/${id}` : `/api/projects/${projectId}/milestones`, { method: id ? "PUT" : "POST", body })),
            /** body: {milestone_type: WEEKLY|MONTHLY, first_due_date, count (1–20), title_prefix, start_number} -> [milestone] */
            bulkMilestones: (projectId, body) => (useMock() ? GPM.mock.bulkMilestones(projectId, body)
                : GPM.api(`/api/projects/${projectId}/milestones/bulk`, { method: "POST", body })),
            /** Mốc đã có báo cáo -> 409. Task trong mốc bị xoá theo. */
            removeMilestone: (id) => (useMock() ? GPM.mock.removeMilestone(id)
                : GPM.api(`/api/milestones/${id}`, { method: "DELETE" })),
            /** body: {title, description, priority, deadline, milestone_id|null, assignee_id|null} */
            saveTask: (projectId, id, body) => (useMock() ? GPM.mock.saveTask(projectId, id, body)
                : GPM.api(id ? `/api/tasks/${id}` : `/api/projects/${projectId}/tasks`, { method: id ? "PUT" : "POST", body })),
            removeTask: (id) => (useMock() ? GPM.mock.removeTask(id)
                : GPM.api(`/api/tasks/${id}`, { method: "DELETE" })),
            /** Sinh viên chỉ được gọi API này (Q2) -> task */
            setTaskStatus: (id, status) => (useMock() ? GPM.mock.setTaskStatus(id, status)
                : GPM.api(`/api/tasks/${id}/status`, { method: "PATCH", body: { status } })),
        },

        /*
          Sprint 4 — báo cáo tiến độ (S4.2). Danh sách nhóm dùng lại progress.projects() (có thêm pending_reports).
          report = {id, project_id, milestone_id|null, report_type: PROGRESS|FINAL, version_no, title, content,
                    status: SUBMITTED|APPROVED|REVISION_REQUESTED, feedback, submitted_by: {id, full_name}, submitted_at,
                    reviewed_by: {id, full_name}|null, reviewed_at, is_late,
                    attachments: [{id, kind: FILE|LINK, file_name, mime_type, file_size_bytes, url}]}
        */
        reports: {
            /**
              -> {project, me_id, can_submit, can_review,
                  milestones: [{id, title, due_date}],
                  final_window: {start_at, end_at, is_open}|null   (mốc REPORT_SUBMISSION của đợt, Q15),
                  reports: [report]}
            */
            list: (projectId) => (useMock() ? GPM.mock.reportList(projectId)
                : GPM.api(`/api/projects/${projectId}/reports`, { query: { role: activeRole() } })),
            /**
              data: {report_type, milestone_id|null, title, content, links: [url], files: [File]}
              Gửi multipart/form-data: các trường chữ + "links" lặp lại + "files" lặp lại. -> report
            */
            submit: (projectId, data) => {
                if (useMock()) return GPM.mock.submitReport(projectId, data);
                const form = new FormData();
                form.append("report_type", data.report_type);
                if (data.milestone_id) form.append("milestone_id", data.milestone_id);
                form.append("title", data.title);
                if (data.content) form.append("content", data.content);
                data.links.forEach((url) => form.append("links", url));
                data.files.forEach((file) => form.append("files", file, file.name));
                return GPM.api(`/api/projects/${projectId}/reports`, { method: "POST", body: form });
            },
            /** body: {decision: APPROVED|REVISION_REQUESTED, feedback} — yêu cầu sửa bắt buộc feedback -> report */
            review: (id, body) => (useMock() ? GPM.mock.reviewReport(id, body)
                : GPM.api(`/api/reports/${id}/review`, { method: "POST", body })),
            /** Tải file đính kèm (cần token nên không dùng link thường) */
            download: (att) => (useMock() ? GPM.mock.downloadAttachment(att)
                : GPM.download(`/api/attachments/${att.id}/download`, att.file_name)),
        },

        /*
          Sprint 4 — lịch họp với GVHD (S4.3). Slot 30 phút; GV mở khung giờ, nhóm sinh viên đặt.
          slot = {id, start_at, end_at, mode: ONLINE|OFFLINE, meeting_link, room: {id, code, name}|null, agenda,
                  status: AVAILABLE|BOOKED|CANCELLED, is_mine (nhóm mình đặt — với GV luôn true),
                  project: {id, topic_title, members: [{id, full_name}]}|null  (SV không thấy nhóm khác: null),
                  booked_by: {id, full_name}|null, booked_at,
                  can_book, can_cancel, can_delete, block_reason (lý do không đặt / huỷ được)}
        */
        meetings: {
            /**
              from, to: "YYYY-MM-DD" (cả hai ngày) ->
              {me_id, role, cancel_min_hours, lecturer: {id, full_name}|null (SV: GVHD của nhóm),
               project: {id, topic_title}|null (SV: nhóm của mình), upcoming: [slot] (lịch đã đặt sắp tới), slots: [slot]}
            */
            week: (from, to) => (useMock() ? GPM.mock.meetingWeek(from, to)
                : GPM.api("/api/meeting-slots", { query: { from, to, role: activeRole() } })),
            /**
              GV mở khung giờ, backend chia slot 30 phút.
              body: {date, start_time: "HH:MM", end_time: "HH:MM", mode, meeting_link|null, room_id|null, agenda|null}
              -> {created: [slot], skipped: [{start_at, reason}]}
            */
            open: (body) => (useMock() ? GPM.mock.openMeetingSlots(body)
                : GPM.api("/api/meeting-slots", { method: "POST", body })),
            /** SV đặt slot. Slot vừa bị nhóm khác đặt -> 409 */
            book: (id) => (useMock() ? GPM.mock.bookMeetingSlot(id)
                : GPM.api(`/api/meeting-slots/${id}/book`, { method: "POST" })),
            /** SV huỷ (còn ≥ 24 giờ) -> slot trống lại; GV huỷ slot đã đặt -> CANCELLED */
            cancel: (id) => (useMock() ? GPM.mock.cancelMeetingSlot(id)
                : GPM.api(`/api/meeting-slots/${id}/cancel`, { method: "POST" })),
            /** GV xoá slot còn trống */
            remove: (id) => (useMock() ? GPM.mock.removeMeetingSlot(id)
                : GPM.api(`/api/meeting-slots/${id}`, { method: "DELETE" })),
            /** -> [{id, code, name, building, capacity}] */
            rooms: () => (useMock() ? GPM.mock.listRooms() : GPM.api("/api/rooms")),
        },

        /*
          Khối "trọng tâm" theo vai trò ở trang Tổng quan. Chế độ xem thử dùng dữ liệu mẫu;
          bình thường đổi dữ liệu API Sprint 3 về đúng dạng trang Tổng quan đang vẽ.
        */
        focus: {
            student: () => (useMock() ? GPM.mock.focus("student") : GPM.api("/api/registrations/me").then(toStudentFocus)),
            lecturer: () => (useMock() ? GPM.mock.focus("lecturer") : GPM.api("/api/topics/mine").then(toLecturerFocus)),
            head: () => (useMock() ? GPM.mock.focus("head") : GPM.api("/api/topics/review").then(toHeadFocus)),
            /**
              Sprint 4 (S4.4-2) — việc gấp về tiến độ đồ án, theo vai trò đang chọn:
              SV -> {role: "STUDENT", project: {id, topic_title}|null,
                     tasks: [{id, title, deadline, is_overdue, assignee: {id, full_name}|null}]  (quá hạn + hạn trong 7 ngày, chưa xong),
                     meeting: slot|null  (lịch họp sắp tới của nhóm),
                     revisions: [{id, title, milestone_title, feedback, version_no}]  (báo cáo đang bị yêu cầu sửa)}
              GV -> {role: "LECTURER",
                     pending_reports: [{id, title, version_no, submitted_at, is_late, project: {id, topic_title}}],
                     meetings: [{id, start_at, end_at, mode, project: {id, topic_title}}]  (lịch đã đặt sắp tới),
                     overdue_projects: [{id, topic_title, overdue_count}]}
            */
            progress: () => (useMock() ? GPM.mock.progressSummary()
                : GPM.api("/api/progress/summary", { query: { role: activeRole() } })),
        },

        announcements: {
            /** -> [{id, source, title, body, pinned, created_at}] — backend tự lọc theo vai trò người gọi */
            list: (roles) => (useMock() ? GPM.mock.listAnnouncements(roles) : GPM.api("/api/announcements")),
        },

        /*
          Sprint 4 (S4.4-1) — chuông thông báo. Dùng lại GET /api/announcements, backend bổ sung các trường:
          {id, source, title, body, created_at, is_read, type, ref_type, ref_id, project_id}
          (project_id để mở đúng nhóm ở trang Mốc & task / Báo cáo; ngày họp lấy theo ref_id nếu cần).
        */
        notifications: {
            list: () => (useMock() ? GPM.mock.listNotifications() : GPM.api("/api/announcements")),
            read: (id) => (useMock() ? GPM.mock.readNotification(id)
                : GPM.api(`/api/announcements/${id}/read`, { method: "POST" })),
            readAll: () => (useMock() ? GPM.mock.readAllNotifications()
                : GPM.api("/api/announcements/read-all", { method: "POST" })),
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

    /* Sprint 4 — task & mốc tiến độ */
    GPM.TASK_STATUS = {
        TODO: ["Chưa làm", ""],
        IN_PROGRESS: ["Đang làm", "info"],
        DONE: ["Xong", "success"],
    };

    GPM.TASK_PRIORITY = {
        HIGH: ["Ưu tiên cao", "danger"],
        MEDIUM: ["Trung bình", "warning"],
        LOW: ["Thấp", ""],
    };

    GPM.REPORT_STATUS = {
        SUBMITTED: ["Chờ duyệt", "warning"],
        APPROVED: ["Đã duyệt", "success"],
        REVISION_REQUESTED: ["Cần sửa", "info"],
    };

    GPM.SLOT_STATUS = {
        AVAILABLE: ["Trống", "success"],
        BOOKED: ["Đã đặt", "info"],
        CANCELLED: ["Đã huỷ", ""],
    };

    GPM.MILESTONE_KIND = {
        WEEKLY: "Theo tuần",
        MONTHLY: "Theo tháng",
        CUSTOM: "Tuỳ chỉnh",
    };

    GPM.badge = function (map, code) {
        const [label, tone] = map[code] || [code, ""];
        return `<span class="badge${tone ? ` badge-${tone}` : ""}">${GPM.esc(label)}</span>`;
    };
})();
