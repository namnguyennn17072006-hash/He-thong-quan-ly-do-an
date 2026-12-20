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
            // Chỗ trong đề tài của bộ môn + sinh viên toàn trường chưa có đề tài (không đếm "sinh viên của khoa")
            seats: stat ? { total: stat.seats_total, taken: stat.seats_taken, unassigned: stat.students_unassigned } : null,
        };
    }

    /*
      ---------- Sprint 4: đổi dữ liệu API backend về dạng các trang đang vẽ ----------
      Backend trả dữ liệu "phẳng" (advisor_name, assignee_name, room_name...) và không trả quyền can_*.
      Các hàm dưới đây đổi tên / tính quyền theo vai trò đang chọn, cho khớp với dạng dữ liệu mẫu (js/mock.js).
      Quy tắc nghiệp vụ (24 giờ, 1 lịch/nhóm, nộp lại, hạn FINAL...) backend đã kiểm tra; frontend chỉ làm mờ nút cho rõ.
    */
    const ACTIVE_PROJECT = ["IN_PROGRESS", "ELIGIBLE_FOR_DEFENSE"];
    const CANCEL_MIN_HOURS = 24;   // Q3 — trùng MEETING_CANCEL_MIN_HOURS của backend
    const meId = () => (GPM.currentUser() || {}).id;
    const pad2 = (n) => String(n).padStart(2, "0");
    /** Date -> "YYYY-MM-DDTHH:MM:SS" giờ máy (backend lưu giờ Việt Nam, không múi giờ) */
    const localIso = (d) => `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}T${pad2(d.getHours())}:${pad2(d.getMinutes())}:00`;
    const person = (id, fullName) => (id ? { id, full_name: fullName || `Người dùng #${id}` } : null);
    const byMilestoneDue = (a, b) => a.due_date.localeCompare(b.due_date) || a.sort_order - b.sort_order;

    /** Vai trò Giảng viên của người kiêm CNBM: chỉ lấy đồ án mình hướng dẫn */
    const projectQuery = () => (activeRole() === "LECTURER" ? { scope: "mine" } : {});

    function toProject(p) {
        const s = p.summary || {};
        return {
            id: p.id, topic_title: p.topic_title, status: p.status, period_id: p.period_id,
            advisor: person(p.advisor_id, p.advisor_name),
            members: (p.members || []).map((m) => ({ id: m.student_id, full_name: m.full_name, student_code: m.student_code })),
            task_total: p.task_total ?? s.task_total ?? 0,
            task_done: p.task_done_count ?? s.task_done ?? 0,
            overdue_count: p.overdue_task_count ?? s.task_overdue ?? 0,
            pending_reports: p.pending_report_count
                ?? (p.progress_reports ? p.progress_reports.filter((r) => r.status === "SUBMITTED").length : 0),
        };
    }

    const toTask = (t) => ({ ...t, assignee: person(t.assignee_id, t.assignee_name) });
    const toRoom = (x) => (x.room_id ? { id: x.room_id, code: x.room_code, name: x.room_name } : null);

    async function projectList() {
        const res = await GPM.api("/api/projects", { query: projectQuery() });
        return { period: res.period, scope: activeRole(), projects: res.projects.map(toProject) };
    }

    /** Quyền theo vai trò đang chọn */
    function projectRights(d) {
        const role = activeRole();
        const me = meId();
        const active = ACTIVE_PROJECT.includes(d.status);
        const manage = role === "LECTURER" && d.advisor_id === me && active;
        const member = role === "STUDENT" && (d.members || []).some((m) => m.student_id === me) && active;
        return { me, manage, member };
    }

    async function projectDetail(id) {
        const d = await GPM.api(`/api/projects/${id}`);
        const { me, manage, member } = projectRights(d);
        // Q2/R6: SV đổi task của mình hoặc task cả nhóm; task đã xong chỉ GV mở lại
        const canUpdate = (t) => manage || (member && (!t.assignee_id || t.assignee_id === me) && t.status !== "DONE");
        return {
            project: toProject(d),
            me_id: me,
            can_manage: manage,
            can_update_status: member,
            milestones: [...d.milestones].sort(byMilestoneDue),
            tasks: d.tasks.map((t) => ({ ...toTask(t), can_update_status: canUpdate(t) }))
                .sort((a, b) => a.deadline.localeCompare(b.deadline)),
        };
    }

    async function reportList(projectId) {
        const d = await GPM.api(`/api/projects/${projectId}`);
        const { me, manage, member } = projectRights(d);
        return {
            project: toProject(d),
            me_id: me,
            can_submit: member,
            can_review: manage,
            can_revoke_eligibility: manage && d.can_revoke_eligibility,
            milestones: [...d.milestones].sort(byMilestoneDue)
                .map((m) => ({ id: m.id, title: m.title, due_date: m.due_date, description: m.description })),
            final_window: d.final_window || null,
            reports: d.progress_reports.map((r) => ({
                ...r,
                submitted_by: person(r.submitted_by, r.submitted_by_name),
                reviewed_by: person(r.reviewed_by, r.reviewed_by_name),
            })).sort((a, b) => b.version_no - a.version_no),
        };
    }

    /** File -> base64 (bỏ phần "data:...;base64,") */
    function fileToBase64(file) {
        return new Promise((resolve, reject) => {
            const reader = new FileReader();
            reader.onload = () => resolve(String(reader.result).split(",", 2)[1] || "");
            reader.onerror = () => reject(new GPM.ApiError(0, `Không đọc được file "${file.name}"`));
            reader.readAsDataURL(file);
        });
    }

    /** Gửi JSON, file đọc thành base64 trong attachments[] (backend nhận cả JSON lẫn multipart) */
    async function submitReport(projectId, data) {
        const files = await Promise.all(data.files.map(async (f) => ({
            kind: "FILE", file_name: f.name, mime_type: f.type || null, content_base64: await fileToBase64(f),
        })));
        return GPM.api(`/api/projects/${projectId}/reports`, {
            method: "POST",
            body: {
                report_type: data.report_type,
                milestone_id: data.report_type === "FINAL" ? null : Number(data.milestone_id),
                title: data.title,
                content: data.content || null,
                attachments: [...files, ...data.links.map((url) => ({ kind: "LINK", url }))],
            },
        });
    }

    /* ---------- Lịch họp ---------- */
    /** SV: nhóm của mình + GVHD; GV: các nhóm mình hướng dẫn (để hiện thành viên) */
    async function meetingContext() {
        const role = activeRole();
        const res = await GPM.api("/api/projects", { query: projectQuery() });
        const projects = res.projects.filter((p) => p.status !== "CANCELLED");
        if (role === "STUDENT") {
            const p = projects.find((x) => ACTIVE_PROJECT.includes(x.status)) || projects[0] || null;
            return { role, projects, myProject: p, lecturer: p ? person(p.advisor_id, p.advisor_name) : null };
        }
        return { role, projects, myProject: null, lecturer: role === "LECTURER" ? person(meId(), (GPM.currentUser() || {}).full_name) : null };
    }

    function slotQuery(ctx, extra) {
        const q = { ...extra };
        if (ctx.lecturer) q.lecturer_id = ctx.lecturer.id;
        return q;
    }

    async function meetingWeek(from, to) {
        const ctx = await meetingContext();
        const isLecturer = ctx.role === "LECTURER";
        const now = new Date();
        const base = {
            me_id: meId(), role: ctx.role, cancel_min_hours: CANCEL_MIN_HOURS,
            lecturer: ctx.lecturer,
            project: ctx.myProject ? { id: ctx.myProject.id, topic_title: ctx.myProject.topic_title } : null,
        };
        if (!ctx.lecturer) return { ...base, upcoming: [], slots: [] };

        const [weekSlots, booked] = await Promise.all([
            GPM.api("/api/meeting-slots", { query: slotQuery(ctx, { from_dt: `${from}T00:00:00`, to_dt: `${to}T23:59:59`, include_cancelled: true }) }),
            GPM.api("/api/meeting-slots", { query: slotQuery(ctx, { status: "BOOKED", from_dt: localIso(now) }) }),
        ]);
        const myPid = ctx.myProject && ctx.myProject.id;
        const groupUpcoming = myPid && booked.some((x) => x.project_id === myPid && GPM.toDate(x.start_at) > now);
        const projectOf = (id) => ctx.projects.find((p) => p.id === id);

        const view = (x) => {
            const start = GPM.toDate(x.start_at);
            const future = start > now;
            const mine = isLecturer || (!!myPid && x.project_id === myPid);
            const proj = mine && x.project_id ? projectOf(x.project_id) : null;
            const out = {
                id: x.id, start_at: x.start_at, end_at: x.end_at, mode: x.mode, meeting_link: x.meeting_link,
                room: toRoom(x), agenda: x.agenda, status: x.status, is_mine: mine,
                project: mine && x.project_id ? {
                    id: x.project_id, topic_title: x.topic_title || (proj && proj.topic_title),
                    members: proj ? proj.members.map((m) => ({ id: m.student_id, full_name: m.full_name })) : [],
                } : null,
                booked_by: mine ? person(x.booked_by, x.booked_by_name) : null,
                booked_at: mine ? x.booked_at : null,
                can_book: false, can_cancel: false, can_delete: false, block_reason: null,
            };
            if (isLecturer) {
                out.can_cancel = x.status === "BOOKED" && future;
                out.can_delete = x.status === "AVAILABLE" && future;
            } else if (myPid) {
                if (x.status === "AVAILABLE") {
                    if (!future) out.block_reason = "Slot đã qua.";
                    else if (groupUpcoming) out.block_reason = "Nhóm đã có lịch họp sắp diễn ra. Huỷ lịch đó trước nếu muốn đổi giờ.";   // Q14
                    else out.can_book = true;
                } else if (x.status === "BOOKED" && mine && future) {
                    if (start - now >= CANCEL_MIN_HOURS * 3600 * 1000) out.can_cancel = true;   // Q3
                    else out.block_reason = `Còn dưới ${CANCEL_MIN_HOURS} giờ, liên hệ giảng viên để huỷ.`;
                }
            }
            return out;
        };

        // Slot đã huỷ chỉ giữ khi đã từng có nhóm đặt (giống dữ liệu mẫu)
        const shown = weekSlots.filter((x) => x.status !== "CANCELLED" || x.project_id);
        const upcoming = booked.filter((x) => isLecturer || x.project_id === myPid);
        return { ...base, upcoming: upcoming.map(view), slots: shown.map(view) };
    }

    /** GV mở khung giờ: backend tự chia slot 30 phút -> {created, skipped[{start_at, reason}]} */
    async function openMeetingSlots(body) {
        const res = await GPM.api("/api/meeting-slots", { method: "POST", body });
        // Trang đã hiện giờ bên cạnh lý do -> bỏ " lúc HH:MM" trong lý do của backend
        return { created: res.created || [], skipped: (res.skipped || []).map((x) => ({ ...x, reason: String(x.reason || "").replace(/\s*lúc \d{1,2}:\d{2}/, "").toLowerCase() })) };
    }

    /* ---------- Khối "Tiến độ đồ án" ở Tổng quan (GET /api/progress/summary) ---------- */
    async function progressSummary() {
        const role = activeRole();
        if (role !== "STUDENT" && role !== "LECTURER") return { role };
        const s = await GPM.api("/api/progress/summary");
        const meetingView = (x) => ({
            id: x.id, start_at: x.start_at, end_at: x.end_at, mode: x.mode, meeting_link: x.meeting_link,
            room: toRoom(x), agenda: x.agenda,
            project: x.project_id ? { id: x.project_id, topic_title: x.topic_title } : null,
        });
        const byStart = (a, b) => a.start_at.localeCompare(b.start_at);
        if (role === "STUDENT") {
            if (!s.project) return { role, project: null, tasks: [], meeting: null, revisions: [] };
            const tasks = [...(s.overdue_tasks || []), ...(s.due_soon_tasks || [])]
                .sort((a, b) => a.deadline.localeCompare(b.deadline))
                .map((t) => ({ id: t.id, title: t.title, deadline: t.deadline, is_overdue: t.is_overdue, status: t.status, assignee: person(t.assignee_id, t.assignee_name) }));
            const next = [...(s.upcoming_meetings || [])].sort(byStart)[0];
            return {
                role,
                project: { id: s.project.id, topic_title: s.project.topic_title },
                tasks,
                meeting: next ? meetingView(next) : null,
                revisions: (s.revision_reports || []).map((r) => ({ id: r.id, title: r.title, version_no: r.version_no, feedback: r.feedback,
                    milestone_title: r.milestone_title || "Báo cáo cuối kỳ" })),
            };
        }
        return {
            role,
            pending_reports: (s.pending_reports || []).map((r) => ({ id: r.id, title: r.title, version_no: r.version_no,
                submitted_at: r.submitted_at, is_late: r.is_late, project: { id: r.project_id, topic_title: r.topic_title } })),
            meetings: [...(s.upcoming_meetings || [])].sort(byStart).slice(0, 5).map(meetingView),
            overdue_projects: (s.overdue_projects || []).map((p) => ({ id: p.id, topic_title: p.topic_title, overdue_count: p.overdue_task_count })),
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
            units: () => useMock() ? GPM.mock.userUnits() : GPM.api("/api/users/units"),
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
            /** Danh mục chủ đề -> [{id, code, name}] (Sprint 5: gom đồ án vào hội đồng theo chủ đề) */
            themes: () => needApi("/api/topics/themes"),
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
          Sinh viên toàn trường chưa có đề tài. CNBM: phân công vào đề tài còn chỗ của bộ môn mình (sau mốc đăng ký).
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
            /** -> {period: {id, name}, scope, projects: [project]} — GV: nhóm mình hướng dẫn; SV: nhóm của mình; CNBM: nhóm của bộ môn; giáo vụ: tất cả */
            projects: () => (useMock() ? GPM.mock.progressProjects() : projectList()),
            /** -> {project, me_id, can_manage, can_update_status, milestones: [milestone], tasks: [task + can_update_status]} */
            detail: (id) => (useMock() ? GPM.mock.progressDetail(id) : projectDetail(id)),
            /** body: {title, description, milestone_type, due_date} */
            saveMilestone: (projectId, id, body) => (useMock() ? GPM.mock.saveMilestone(projectId, id, body)
                : GPM.api(id ? `/api/milestones/${id}` : `/api/projects/${projectId}/milestones`, { method: id ? "PUT" : "POST", body })),
            /** body: {milestone_type: WEEKLY|MONTHLY, first_due_date, count (1–20), title_prefix, start_number} -> [milestone] */
            bulkMilestones: (projectId, body) => (useMock() ? GPM.mock.bulkMilestones(projectId, body)
                : GPM.api(`/api/projects/${projectId}/milestones/bulk`, { method: "POST", body: {
                    milestone_type: body.milestone_type, start_date: body.first_due_date, count: Number(body.count),
                    title_prefix: body.title_prefix, start_index: Number(body.start_number || 1) } })),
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
            setEligibility: (id, eligible) => useMock() ? GPM.mock.setEligibility(id, eligible)
                : GPM.api(`/api/projects/${id}/status`, {
                    method: "PATCH", body: { status: eligible ? "ELIGIBLE_FOR_DEFENSE" : "IN_PROGRESS" },
                }),
            /**
              -> {project, me_id, can_submit, can_review,
                  milestones: [{id, title, due_date}],
                  final_window: {start_at, end_at, is_open}|null   (mốc REPORT_SUBMISSION của đợt, Q15),
                  reports: [report]}
            */
            list: (projectId) => (useMock() ? GPM.mock.reportList(projectId) : reportList(projectId)),
            /**
              data: {report_type, milestone_id|null, title, content, links: [url], files: [File]}
              Gửi JSON, file đọc thành base64 trong attachments[] (ReportCreateRequest của backend). -> report
            */
            submit: (projectId, data) => (useMock() ? GPM.mock.submitReport(projectId, data) : submitReport(projectId, data)),
            /** body: {decision: APPROVED|REVISION_REQUESTED, feedback, mark_eligible} — yêu cầu sửa bắt buộc feedback; mark_eligible chỉ cho FINAL + APPROVED -> report */
            review: (id, body) => {
                const payload = {
                    decision: body.decision,
                    feedback: body.feedback ?? null,
                    mark_eligible: Boolean(body.mark_eligible),
                };
                return useMock()
                    ? GPM.mock.reviewReport(id, payload)
                    : GPM.api(`/api/reports/${id}/review`, { method: "POST", body: payload });
            },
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
            week: (from, to) => (useMock() ? GPM.mock.meetingWeek(from, to) : meetingWeek(from, to)),
            /**
              GV mở khung giờ, backend chia slot 30 phút.
              body: {date, start_time: "HH:MM", end_time: "HH:MM", mode, meeting_link|null, room_id|null, agenda|null}
              -> {created: [slot], skipped: [{start_at, reason}]}
            */
            open: (body) => (useMock() ? GPM.mock.openMeetingSlots(body) : openMeetingSlots(body)),
            /** SV đặt slot. Slot vừa bị nhóm khác đặt -> 409 */
            book: (id) => (useMock() ? GPM.mock.bookMeetingSlot(id)
                : GPM.api(`/api/meeting-slots/${id}/book`, { method: "POST", body: {} })),
            /** SV huỷ (còn ≥ 24 giờ) -> slot trống lại; GV huỷ slot đã đặt -> CANCELLED */
            cancel: (id) => (useMock() ? GPM.mock.cancelMeetingSlot(id)
                : GPM.api(`/api/meeting-slots/${id}/${activeRole() === "STUDENT" ? "cancel-booking" : "cancel"}`, { method: "POST" })),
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
            progress: () => (useMock() ? GPM.mock.progressSummary() : progressSummary()),
        },

        /*
          Sprint 5 — hội đồng bảo vệ (S5.1), lịch bảo vệ (S5.2), chấm điểm (S5.3). Quy tắc: docs/sprint5_backlog.md.
          council = {id, code, name, room_id, room_code, room_name, start_at, end_at, status: DRAFT|APPROVED|COMPLETED|CANCELLED,
                     status_label, members: [{lecturer_id, full_name, role: CHAIR|SECRETARY|MEMBER, role_label, department_name}],
                     sessions: [{id, order_no, start_at, end_at, project_id, topic_title, advisor_id, advisor_name,
                                 reviewer_id, reviewer_name, students: [{student_id, full_name, student_code}]}],
                     chair_id, has_grades, can_edit, can_cancel, can_approve, can_reopen, can_finalize, can_unlock}
        */
        councils: {
            /** Giáo vụ, Chủ nhiệm khoa, CNBM -> {period: {id, name, defense}, councils: [council], unscheduled_projects, can_create, limits} */
            list: () => needApi("/api/councils"),
            /** Giáo vụ: dữ liệu form -> {rooms, lecturers, projects: đồ án đủ điều kiện chưa có lịch (kèm của hội đồng đang sửa)} */
            options: (councilId) => needApi("/api/councils/options", { query: councilId ? { council_id: councilId } : {} }),
            get: (id) => needApi(`/api/councils/${id}`),
            /** body: {code, name, room_id, date, start_time, end_time, slot_minutes, members: [{lecturer_id, role}], sessions: [{project_id, reviewer_id}]} */
            save: (id, body) => needApi(id ? `/api/councils/${id}` : "/api/councils", { method: id ? "PUT" : "POST", body }),
            /**
              Gợi ý thành viên + GV phản biện (giữ người đã chọn nếu hợp lệ).
              body: {council_id, date, start_time, end_time, slot_minutes, member_count, project_ids, keep_members, keep_reviewers}
              -> {members: [{lecturer_id, role, full_name}], sessions: [{project_id, reviewer_id, reviewer_name, start_at, end_at}], warnings: []}
            */
            suggest: (body) => needApi("/api/councils/suggest", { method: "POST", body }),
            approve: (id) => needApi(`/api/councils/${id}/approve`, { method: "POST" }),
            reopen: (id) => needApi(`/api/councils/${id}/reopen`, { method: "POST" }),
            cancel: (id) => needApi(`/api/councils/${id}/cancel`, { method: "POST" }),
            /** -> {council, rows: [{student_id, student_name, topic_title, advisor, reviewer, council: [sheet], council_score, final_score, complete}], complete, missing} */
            scores: (id) => needApi(`/api/councils/${id}/scores`),
            /** Chủ tịch hội đồng chốt điểm -> như scores() */
            finalize: (id) => needApi(`/api/councils/${id}/finalize`, { method: "POST" }),
            /** Chủ nhiệm khoa mở khóa điểm đã chốt -> như scores() */
            unlock: (id) => needApi(`/api/councils/${id}/unlock`, { method: "POST" }),
        },

        defense: {
            /** SV -> {role, period, item|null}; GV -> {role, period, items: [{council, members, my_member_role, is_chair, sessions}]} */
            mine: () => needApi("/api/defense/me", { query: { as_role: activeRole() } }),
        },

        grading: {
            /** GV -> {period, items: [{council, session, project, student, role: ADVISOR|REVIEWER|COUNCIL, score, comment, status, locked}], chair_council_ids} */
            list: () => needApi("/api/grading"),
            /** body: {project_id, student_id, role, score, comment, submit} -> item */
            save: (body) => needApi("/api/grading", { method: "PUT", body }),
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
              -> [{id, code, name, start_date, end_date, is_current, is_archived, periods:[{id, name, description, milestones:[{type, start_at, end_at}]}]}]
              GET /api/semesters đã trả kèm periods và milestones của từng học kỳ.
            */
            list: async () => {
                if (!useMock()) return GPM.api("/api/semesters");
                return (await GPM.mock.listSemesters()).map((s) => ({
                    ...s, is_archived: !s.is_current && GPM.daysUntil(s.end_date) < 0,
                }));
            },
            save: (id, body) => (useMock()
                ? GPM.mock.saveSemester(id, body)
                : GPM.api(id ? `/api/semesters/${id}` : "/api/semesters", { method: id ? "PUT" : "POST", body })),
            savePeriod: (semesterId, periodId, body) => (useMock()
                ? GPM.mock.savePeriod(semesterId, periodId, body)
                : GPM.api(periodId ? `/api/periods/${periodId}` : `/api/semesters/${semesterId}/periods`, { method: periodId ? "PUT" : "POST", body })),
            /**
              -> {topics:[{id, title, lecturer, max_students, registered, status}], projects:[{id, topic, advisor, students[], status, final_score}]}
              Mọi trạng thái đề tài của kỳ cũ. final_score là điểm trung bình nhóm đã chốt, ẩn với tài khoản chỉ là sinh viên.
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

    /* Sprint 5 — hội đồng & phiếu điểm */
    GPM.COUNCIL_STATUS = {
        DRAFT: ["Nháp", "warning"],
        APPROVED: ["Đã chốt lịch", "info"],
        COMPLETED: ["Đã chốt điểm", "success"],
        CANCELLED: ["Đã hủy", ""],
    };

    GPM.COUNCIL_ROLE = { CHAIR: "Chủ tịch", SECRETARY: "Thư ký", MEMBER: "Ủy viên" };

    GPM.GRADE_ROLE = {
        ADVISOR: ["Hướng dẫn", "info"],
        REVIEWER: ["Phản biện", "warning"],
        COUNCIL: ["Bảo vệ", "success"],
    };

    GPM.GRADE_STATUS = {
        DRAFT: ["Nháp", "warning"],
        SUBMITTED: ["Đã gửi", "info"],
        APPROVED: ["Đã chốt", "success"],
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
