/* Trang tổng quan theo vai trò (bố cục kiểu Notion Home) */
(function () {
    const user = GPM.mountShell({ active: "dashboard", title: "Tổng quan" });
    if (!user) return;
    const { esc, icon } = GPM;
    const now = new Date();
    const DAY = 24 * 60 * 60 * 1000;
    const has = (...roles) => GPM.hasRole(user, ...roles);
    const daysUntil = (d) => Math.max(0, Math.ceil((GPM.toDate(d) - now) / DAY));
    const WEEKDAYS = ["Chủ nhật", "Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy"];

    /* ---------- Dòng thuộc tính dưới tiêu đề ---------- */
    const props = [
        `<span class="prop">${icon("calendar")}${WEEKDAYS[now.getDay()]}, ${GPM.fmtDate(now)}</span>`,
        `<span class="prop">${icon("user")}${esc(GPM.ROLE_LABELS[GPM.primaryRole(user)])}</span>`,
    ];
    function renderProps(extra = []) {
        document.getElementById("props").innerHTML = [...props, ...extra].join("");
    }
    renderProps();

    /* ---------- Truy cập gần đây ---------- */
    const SUGGESTED = ["progress", "reports", "meetings", "registration", "myTopics", "topicReview", "reviewRegistrations", "assign", "councils", "users", "semesters", "archive", "import", "profile"];
    const PAGE_DESC = {
        councils: "Lập, chốt lịch hội đồng bảo vệ",
        assign: "Xếp sinh viên chưa có đề tài",
        registration: "Chọn nguyện vọng 1-2-3",
        myTopics: "Đề xuất, sửa đề tài",
        topicReview: "Duyệt đề tài của bộ môn",
        reviewRegistrations: "Nhận sinh viên vào đề tài",
        users: "Thêm, sửa, khoá tài khoản",
        import: "Tạo tài khoản từ Excel",
        semesters: "Học kỳ, đợt và mốc thời gian",
        archive: "Đề tài, đồ án kỳ trước",
        profile: "Thông tin, đổi mật khẩu",
        topics: "Đề tài kỳ hiện tại",
        progress: "Mốc tiến độ, task của nhóm",
        reports: "Nộp, duyệt báo cáo tiến độ",
        meetings: "Đặt lịch họp với GVHD",
    };
    function renderRecent() {
        const recent = GPM.recentPages().filter((r) => GPM.canSee(user, r.id));
        const ids = recent.map((r) => r.id);
        // Chưa mở trang nào thì gợi ý theo vai trò
        SUGGESTED.forEach((id) => { if (ids.length < 4 && !ids.includes(id) && GPM.canSee(user, id)) ids.push(id); });
        const when = Object.fromEntries(recent.map((r) => [r.id, r.at]));
        document.getElementById("recent").innerHTML = ids.slice(0, 4).map((id) => {
            const page = GPM.PAGES[id];
            const meta = when[id] ? `Đã mở ${GPM.fmtDate(when[id])}` : PAGE_DESC[id] || "";
            return `<a class="tile" href="${GPM.pageHref(id)}">
                <span class="tile-icon">${icon(page.icon)}</span>
                <span class="tile-title">${esc(page.label)}</span>
                <span class="tile-meta">${esc(meta)}</span>
            </a>`;
        }).join("");
    }

    /* ---------- Việc của bạn: sinh từ các mốc của đợt theo vai trò ---------- */
    const TASKS = {
        STUDENT: {
            TOPIC_REGISTRATION: "Đăng ký nguyện vọng đề tài",
            REPORT_SUBMISSION: "Nộp báo cáo cuối kỳ",
            DEFENSE: "Bảo vệ trước hội đồng",
        },
        LECTURER: {
            TOPIC_PROPOSAL: "Đề xuất đề tài cho đợt",
            TOPIC_REGISTRATION: "Xét duyệt sinh viên đăng ký",
            REPORT_SUBMISSION: "Nhận báo cáo của sinh viên hướng dẫn",
            DEFENSE: "Tham gia hội đồng, chấm điểm",
        },
        HEAD_OF_DEPT: {
            TOPIC_PROPOSAL: "Duyệt đề tài của bộ môn",
        },
        HEAD_OF_FACULTY: {
            DEFENSE: "Chốt lịch hội đồng bảo vệ",
        },
        ACADEMIC_STAFF: {
            TOPIC_PROPOSAL: "Theo dõi giảng viên đề xuất đề tài",
            TOPIC_REGISTRATION: "Theo dõi sinh viên đăng ký",
            REPORT_SUBMISSION: "Tổ chức hội đồng và xếp lịch bảo vệ",
            DEFENSE: "Điều phối buổi bảo vệ",
        },
        ADMIN: {
            TOPIC_REGISTRATION: "Hỗ trợ tài khoản trong đợt đăng ký",
        },
    };

    function tasksFor(milestones) {
        return milestones
            .map((m) => ({ ...m, label: user.roles.map((r) => TASKS[r] && TASKS[r][m.type]).find(Boolean) }))
            .filter((t) => t.label)
            .sort((a, b) => GPM.toDate(a.start_at) - GPM.toDate(b.start_at));
    }

    function renderTodo(current, extra = []) {
        const box = document.getElementById("todo");
        const tasks = current && current.periods[0] ? tasksFor(current.periods[0].milestones) : [];
        const items = extra.map((x) => `<li class="todo-item is-open">
                <span class="todo-check" aria-hidden="true"></span>
                <div class="todo-text">
                    <a class="todo-label todo-link" href="${x.href}">${esc(x.label)}</a>
                    <p class="todo-date">${esc(x.note)}</p>
                </div>
            </li>`);
        tasks.forEach((t) => {
            const start = GPM.toDate(t.start_at);
            const end = GPM.toDate(t.end_at);
            let state;
            let badge;
            if (end < now) { state = "done"; badge = ""; }
            else if (start <= now) { state = "open"; badge = `<span class="badge badge-success">Còn ${daysUntil(t.end_at)} ngày</span>`; }
            else { state = "next"; badge = `<span class="badge">Sau ${daysUntil(t.start_at)} ngày</span>`; }
            items.push(`<li class="todo-item is-${state}">
                <span class="todo-check" aria-hidden="true">${state === "done" ? icon("check") : ""}</span>
                <div class="todo-text">
                    <p class="todo-label">${esc(t.label)}<span class="sr-only">${state === "done" ? " (đã qua)" : ""}</span></p>
                    <p class="todo-date num">${GPM.fmtRange(t.start_at, t.end_at)}</p>
                </div>
                ${badge}
            </li>`);
        });
        box.innerHTML = items.length ? items.join("") : '<li class="muted text-sm">Không có việc nào theo mốc của đợt hiện tại.</li>';
    }

    /* ---------- Giai đoạn hiện tại (callout) ---------- */
    function phaseInfo(milestones) {
        const sorted = [...milestones].sort((a, b) => GPM.toDate(a.start_at) - GPM.toDate(b.start_at));
        const open = sorted.find((m) => GPM.toDate(m.start_at) <= now && GPM.toDate(m.end_at) >= now);
        const next = sorted.find((m) => GPM.toDate(m.start_at) > now);
        const name = (m) => GPM.MILESTONE_TYPES[m.type] || m.type;
        if (open) {
            return { tone: "success", title: `${name(open)} đang mở`, detail: `Hạn chót ${GPM.fmtDateTime(open.end_at)}.`, count: daysUntil(open.end_at), unit: "ngày còn lại" };
        }
        if (next) {
            const regDone = sorted.some((m) => m.type === "TOPIC_REGISTRATION" && GPM.toDate(m.end_at) < now);
            return {
                tone: "info",
                title: regDone ? "Giai đoạn thực hiện đồ án" : "Chuẩn bị cho đợt đồ án",
                detail: `Mốc tiếp theo: ${name(next)}, bắt đầu ${GPM.fmtDate(next.start_at)}.`,
                count: daysUntil(next.start_at),
                unit: `ngày nữa`,
            };
        }
        if (sorted.length) return { tone: "", title: "Đợt đồ án đã kết thúc", detail: "Các mốc của đợt đều đã qua.", count: null };
        return { tone: "warning", title: "Đợt đồ án chưa có mốc thời gian", detail: "Giáo vụ khoa cần đặt mốc đề xuất đề tài và đăng ký cho đợt.", count: null };
    }

    function renderPhase(semester) {
        const box = document.getElementById("phase");
        if (!semester) {
            box.innerHTML = `<div class="callout callout-warning">${icon("alert")}<div class="callout-body">
                <p><strong>Chưa có học kỳ hiện tại.</strong> Giáo vụ khoa cần tạo học kỳ và đặt mốc thời gian cho đợt đồ án.</p>
                ${GPM.canSee(user, "semesters") ? `<a class="link" href="${GPM.pageHref("semesters")}">Tạo học kỳ</a>` : ""}</div></div>`;
            return;
        }
        const period = semester.periods[0] || { name: semester.name, milestones: [] };
        const info = phaseInfo(period.milestones);
        const start = GPM.toDate(semester.start_date);
        const end = GPM.toDate(semester.end_date);
        const progress = Math.min(100, Math.max(0, Math.round(((now - start) / (end - start)) * 100)));

        box.innerHTML = `<div class="callout phase${info.tone ? ` callout-${info.tone}` : ""}">
            ${icon("flag")}
            <div class="callout-body">
                <p class="phase-eyebrow">${esc(period.name)}</p>
                <p class="phase-title">${esc(info.title)}</p>
                <p class="phase-detail">${esc(info.detail)}</p>
                <div class="phase-progress">
                    <div class="progress" role="progressbar" aria-valuenow="${progress}" aria-valuemin="0" aria-valuemax="100" aria-label="Tiến độ học kỳ">
                        <span style="width: ${progress}%"></span>
                    </div>
                    <span class="text-sm num">Đã qua ${progress}% học kỳ · kết thúc ${GPM.fmtDate(semester.end_date)}</span>
                </div>
            </div>
            ${info.count !== null ? `<div class="phase-count"><span class="phase-count-value num">${info.count}</span><span class="phase-count-unit">${esc(info.unit)}</span></div>` : ""}
        </div>`;

        const ms = document.getElementById("milestones-section");
        ms.hidden = !period.milestones.length;
        document.getElementById("milestones").innerHTML = GPM.renderTimeline(period.milestones, now);
    }

    /* ---------- Thông báo ---------- */
    async function renderNews() {
        const box = document.getElementById("news");
        try {
            const list = await GPM.data.announcements.list(user.roles);
            if (!list.length) {
                box.innerHTML = '<li class="muted text-sm">Chưa có thông báo.</li>';
                return;
            }
            box.innerHTML = list.slice(0, 4).map((a) => {
                const d = GPM.toDate(a.created_at);
                const isNew = now - d < 7 * DAY;
                return `<li class="news-item">
                    <p class="news-title">${a.pinned ? `<span class="news-pin" title="Đã ghim">${icon("flag", "icon-sm")}</span>` : ""}${esc(a.title)}
                        ${isNew && !a.pinned ? '<span class="badge badge-info">Mới</span>' : ""}</p>
                    <p class="news-text">${esc(a.body)}</p>
                    <p class="news-meta">${esc(a.source)} · <time datetime="${esc(a.created_at)}">${GPM.fmtDate(d)}</time></p>
                </li>`;
            }).join("");
        } catch (err) {
            box.innerHTML = err.missing
                ? '<li class="muted text-sm">Chưa có thông báo.</li>'   // backend chưa làm API thông báo
                : `<li><div class="alert alert-danger" role="alert">${icon("alert")}<p>${esc(err.message)}</p></div></li>`;
        }
    }

    /* ---------- Trọng tâm theo vai trò ---------- */
    const focusBox = document.getElementById("focus");
    const role = user.roles[0];

    function setFocusHead(title, { preview = false, link = null } = {}) {
        document.getElementById("focus-title").textContent = title;
        document.getElementById("focus-actions").innerHTML = `
            ${preview ? '<span class="badge badge-info" title="Chế độ xem thử: dữ liệu mẫu">Dữ liệu mẫu</span>' : ""}
            ${link ? `<a class="btn btn-ghost btn-sm" href="${link.href}">${esc(link.label)}${icon("chevronRight", "icon-sm")}</a>` : ""}`;
    }

    const isPreview = !!GPM.previewRole();

    async function renderStudentFocus() {
        const link = { href: GPM.pageHref("registration"), label: "Đăng ký nguyện vọng" };
        setFocusHead("Đề tài của bạn", { link });
        const d = await GPM.data.focus.student();
        setFocusHead("Đề tài của bạn", { preview: isPreview, link });
        const reg = d.registration;
        let main;
        if (d.topic) {
            main = `<div class="focus-hero">
                    <p class="focus-hero-title">${esc(d.topic.title)}</p>
                    <div class="props">
                        ${GPM.badge(GPM.PREFERENCE_STATUS, d.status)}
                        <span class="prop">${icon("user")}<span class="prop-label">GVHD</span> ${esc(d.topic.advisor)}</span>
                        ${d.teammates.length ? `<span class="prop">${icon("users")}<span class="prop-label">Cùng nhóm</span> ${d.teammates.map(esc).join(", ")}</span>` : ""}
                        <span class="prop">${icon("mail")}<a class="link" href="mailto:${esc(d.topic.advisor_email)}">${esc(d.topic.advisor_email)}</a></span>
                    </div>
               </div>`;
        } else if (reg && reg.state === "open") {
            // Đếm ngược tới hạn đăng ký (PB-10)
            main = `<div class="focus-hero focus-hero-row">
                <span class="focus-big num">${daysUntil(reg.end_at)}</span>
                <div><p class="focus-hero-title">ngày còn lại để đăng ký nguyện vọng</p>
                    <div class="props"><span class="prop">Hạn chót ${GPM.fmtDateTime(reg.end_at)}</span></div></div>
            </div>`;
        } else {
            main = '<p class="muted">Bạn chưa được nhận vào đề tài nào.</p>';
        }
        const prefs = d.preferences.length
            ? `<ul class="focus-list">${d.preferences.map((p) => `<li>
                <span class="focus-rank num">NV${p.priority}</span>
                <span class="focus-main"><span class="focus-title">${esc(p.title)}</span><span class="focus-meta">${esc(p.lecturer)}</span></span>
                ${GPM.badge(GPM.PREFERENCE_STATUS, p.status)}
            </li>`).join("")}</ul>`
            : '<p class="muted text-sm">Bạn chưa đăng ký nguyện vọng nào.</p>';
        // Có bản nháp nguyện vọng chưa gửi (chọn ở Danh sách đề tài nhưng chưa bấm Gửi) -> nhắc
        let reminder = "";
        if (d.canEdit && GPM.prefDraft) {
            const draft = GPM.prefDraft.load(user.email, d.periodId);
            if (draft && !GPM.prefDraft.same(draft, d.submitted)) {
                reminder = `<div class="callout callout-warning">${icon("alert")}<div class="callout-body">
                    <p><strong>Bạn có ${draft.length} nguyện vọng chưa gửi.</strong> Giảng viên chỉ thấy sau khi bạn gửi.</p>
                    <a class="link" href="${GPM.pageHref("registration", "gui")}">Xem lại &amp; gửi</a></div></div>`;
            }
        }
        focusBox.innerHTML = `${reminder}${main}
            <p class="focus-sub">Nguyện vọng đã gửi · ${esc(d.period)}</p>${prefs}`;
    }

    async function renderLecturerFocus() {
        const link = { href: GPM.pageHref("myTopics"), label: "Quản lý đề tài" };
        setFocusHead("Đề tài của bạn", { link });
        const d = await GPM.data.focus.lecturer();
        setFocusHead("Đề tài của bạn", { preview: isPreview, link });
        if (!d.topics.length) {
            focusBox.innerHTML = '<p class="muted text-sm">Bạn chưa đề xuất đề tài nào trong đợt này.</p>';
            return;
        }
        const taken = d.topics.reduce((n, t) => n + t.students.length, 0);
        const slots = d.topics.filter((t) => t.status === "APPROVED").reduce((n, t) => n + t.max_students, 0);
        const waiting = d.topics.reduce((n, t) => n + (t.pending || 0), 0);
        focusBox.innerHTML = `
            <div class="props focus-props">
                <span class="prop"><span class="num">${d.topics.length}</span> đề tài</span>
                <span class="prop"><span class="prop-label">Đang hướng dẫn</span> <span class="num">${taken} / ${slots}</span> sinh viên</span>
                ${waiting ? `<a class="prop link" href="${GPM.pageHref("reviewRegistrations")}"><span class="num">${waiting}</span> nguyện vọng chờ duyệt</a>` : ""}
            </div>
            <ul class="focus-list">${d.topics.map((t) => `<li>
                <span class="focus-main">
                    <span class="focus-title">${esc(t.title)}</span>
                    <span class="focus-meta">${t.students.length ? esc(t.students.join(", ")) : esc(t.note || (t.pending ? `${t.pending} nguyện vọng chờ duyệt` : "Chưa có sinh viên"))}</span>
                </span>
                <span class="focus-count num">${t.students.length}/${t.max_students}</span>
                ${GPM.badge(GPM.TOPIC_STATUS, t.status)}
            </li>`).join("")}</ul>`;
    }

    async function renderHeadFocus() {
        const link = { href: GPM.pageHref("topicReview"), label: "Duyệt ngay" };
        setFocusHead("Đề tài chờ bạn duyệt", { link });
        const d = await GPM.data.focus.head();
        setFocusHead("Đề tài chờ bạn duyệt", { preview: isPreview, link });
        const st = d.seats;
        focusBox.innerHTML = `
            <div class="focus-hero focus-hero-row">
                <span class="focus-big num">${d.pending.length}</span>
                <div>
                    <p class="focus-hero-title">đề tài đang chờ duyệt</p>
                    <div class="props"><span class="prop"><span class="prop-label">Đã duyệt</span> <span class="num">${d.approved}</span></span>
                        ${d.revision ? `<span class="prop"><span class="prop-label">Cần chỉnh sửa</span> <span class="num">${d.revision}</span></span>` : ""}
                        <span class="prop"><span class="prop-label">Từ chối</span> <span class="num">${d.rejected}</span></span>
                        ${st ? `<span class="prop"><span class="prop-label">Chỗ đã có sinh viên</span> <span class="num">${st.taken} / ${st.total}</span></span>` : ""}
                        ${st && st.unassigned ? `<a class="prop link" href="${GPM.pageHref("assign")}"><span class="num">${st.unassigned}</span> sinh viên (toàn trường) chưa có đề tài</a>` : ""}</div>
                </div>
            </div>
            ${d.pending.length ? `<ul class="focus-list">${d.pending.map((t) => `<li>
                <span class="focus-main"><span class="focus-title">${esc(t.title)}</span><span class="focus-meta">${esc(t.lecturer)} · gửi ${GPM.fmtDate(t.submitted_at)}</span></span>
                ${GPM.badge(GPM.TOPIC_STATUS, "PENDING_APPROVAL")}
            </li>`).join("")}</ul>` : '<p class="muted text-sm">Không có đề tài nào chờ duyệt.</p>'}`;
    }

    /* Chủ nhiệm khoa: hội đồng giáo vụ đã lập, chờ chốt lịch (S5.1) */
    async function renderFacultyFocus() {
        const link = { href: GPM.pageHref("councils"), label: "Hội đồng bảo vệ" };
        setFocusHead("Hội đồng chờ bạn chốt lịch", { link });
        const d = await GPM.data.councils.list();
        // Chỉ hội đồng của khoa mình (khoa của chủ đề đề tài)
        const mine = d.councils.filter((c) => c.faculty && (d.headed_faculties || []).includes(c.faculty.id));
        const by = (st) => mine.filter((c) => c.status === st);
        const drafts = by("DRAFT");
        focusBox.innerHTML = `
            <div class="focus-hero focus-hero-row">
                <span class="focus-big num">${drafts.length}</span>
                <div>
                    <p class="focus-hero-title">hội đồng đang chờ chốt lịch</p>
                    <div class="props">
                        <span class="prop"><span class="prop-label">Đã chốt lịch</span> <span class="num">${by("APPROVED").length}</span></span>
                        <span class="prop"><span class="prop-label">Đã chốt điểm</span> <span class="num">${by("COMPLETED").length}</span></span>
                    </div>
                </div>
            </div>
            ${drafts.length ? `<ul class="focus-list">${drafts.map((c) => `<li>
                <span class="focus-main"><span class="focus-title">${esc(c.code)} · ${esc(c.name)}</span>
                <span class="focus-meta">${esc(dfWhen(c.start_at, c.end_at))} · ${c.project_count} đồ án</span></span>
                <span class="badge badge-warning">Nháp</span>
            </li>`).join("")}</ul>` : '<p class="muted text-sm">Không có hội đồng nào chờ chốt lịch.</p>'}`;
    }

    function renderStaffFocus(current) {
        setFocusHead("Tình hình đợt đồ án", { link: { href: GPM.pageHref("semesters"), label: "Học kỳ & đợt" } });
        if (!current) {
            focusBox.innerHTML = `<div class="callout callout-warning">${icon("alert")}<div class="callout-body"><p><strong>Chưa có học kỳ hiện tại.</strong> Tạo học kỳ và đợt đồ án để giảng viên bắt đầu đề xuất đề tài.</p></div></div>`;
            return;
        }
        const ALL = Object.keys(GPM.MILESTONE_TYPES);
        focusBox.innerHTML = current.periods.length ? `<ul class="focus-list">${current.periods.map((p) => {
            const have = p.milestones.map((m) => m.type);
            const missing = ALL.filter((t) => !have.includes(t));
            const next = [...p.milestones].sort((a, b) => GPM.toDate(a.start_at) - GPM.toDate(b.start_at)).find((m) => GPM.toDate(m.end_at) >= now);
            return `<li>
                <span class="focus-main">
                    <span class="focus-title">${esc(p.name)}</span>
                    <span class="focus-meta">${missing.length ? `Chưa đặt: ${missing.map((t) => GPM.MILESTONE_TYPES[t]).join(", ")}` : "Đã đặt đủ 4 mốc"}${next ? ` · Mốc tới: ${esc(GPM.MILESTONE_TYPES[next.type])} (${GPM.fmtDate(next.start_at)})` : ""}</span>
                </span>
                <span class="badge ${missing.length ? "badge-warning" : "badge-success"}">${have.length}/4 mốc</span>
            </li>`;
        }).join("")}</ul>`
            : `<div class="callout callout-warning">${icon("alert")}<div class="callout-body"><p><strong>${esc(current.name)} chưa có đợt đồ án.</strong> Thêm đợt và đặt mốc đề xuất, đăng ký.</p></div></div>`;
    }

    function renderAdminFocus(users, error) {
        setFocusHead("Tài khoản cần chú ý", { link: { href: GPM.pageHref("users"), label: "Tất cả tài khoản" } });
        if (!users) {
            focusBox.innerHTML = error && error.missing
                ? `<div class="callout">${icon("clock")}<div class="callout-body"><p>Danh sách tài khoản sẽ hiện ở đây khi backend có API quản lý tài khoản (task S2.2).</p></div></div>`
                : '<p class="muted text-sm">Không tải được danh sách tài khoản.</p>';
            return;
        }
        const flagged = users.filter((u) => !u.is_active || (u.locked_until && GPM.toDate(u.locked_until) > now));
        const recent = [...users].sort((a, b) => GPM.toDate(b.created_at) - GPM.toDate(a.created_at)).slice(0, 3);
        const row = (u, badge) => `<li>
            <span class="focus-main"><span class="focus-title">${esc(u.full_name)}</span><span class="focus-meta">${esc(u.email)}</span></span>
            ${badge}
        </li>`;
        focusBox.innerHTML = `
            ${flagged.length
                ? `<ul class="focus-list">${flagged.slice(0, 4).map((u) => row(u, u.is_active
                    ? '<span class="badge badge-warning">Khoá tạm thời</span>'
                    : '<span class="badge badge-danger">Vô hiệu hoá</span>')).join("")}</ul>`
                : '<p class="muted text-sm">Không có tài khoản nào bị khoá hoặc vô hiệu hoá.</p>'}
            <p class="focus-sub">Tạo gần đây</p>
            <ul class="focus-list">${recent.map((u) => row(u, `<span class="focus-meta">${GPM.fmtDate(u.created_at)}</span>`)).join("")}</ul>`;
    }

    function renderFocusError(err) {
        focusBox.innerHTML = `<div class="alert alert-danger" role="alert">${icon("alert")}<p>${esc(err.message)}</p></div>`;
    }

    /* ---------- Tiến độ đồ án: việc gấp (S4.4-2) ---------- */
    function hm(value) {
        const d = GPM.toDate(value);
        return `${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`;
    }
    const meetWhen = (m) => `${WEEKDAYS[GPM.toDate(m.start_at).getDay()]}, ${GPM.fmtDate(m.start_at)} · ${hm(m.start_at)}–${hm(m.end_at)}`;

    /** Một ô: tiêu đề + số + danh sách (rỗng thì câu nhắc) */
    function pfBlock(iconName, title, items, empty, more = "") {
        return `<div class="pf-block">
            <div class="pf-head">${icon(iconName)}<h3>${esc(title)}</h3>${items.length ? `<span class="badge pf-count num">${items.length}</span>` : ""}</div>
            ${items.length ? `<ul class="focus-list">${items.join("")}</ul>` : `<p class="pf-empty">${empty}</p>`}
            ${more}
        </div>`;
    }

    function dueBadge(t) {
        if (t.is_overdue) return '<span class="badge badge-danger">Quá hạn</span>';
        // Đếm theo ngày lịch như trang Mốc & task (hạn 17/12 23:59, hôm nay 12/12 → còn 5 ngày)
        const days = GPM.daysUntil(t.deadline);
        const label = days <= 0 ? "Hôm nay" : days === 1 ? "Ngày mai" : `Còn ${days} ngày`;
        return `<span class="badge badge-warning">${label}</span>`;
    }

    function studentProgressHtml(d) {
        const p = `p=${d.project.id}`;
        const tasks = d.tasks.slice(0, 5).map((t) => `<li>
            <span class="focus-main">
                <span class="focus-title"><a href="${GPM.pageHref("progress", p)}">${esc(t.title)}</a></span>
                <span class="focus-meta">${t.assignee ? "Của bạn" : "Cả nhóm"} · hạn ${GPM.fmtDateTime(t.deadline)}</span>
            </span>${dueBadge(t)}</li>`);
        const m = d.meeting;
        const meeting = m ? [`<li><span class="focus-main">
                <span class="focus-title"><a href="${GPM.pageHref("meetings")}">${esc(meetWhen(m))}</a></span>
                <span class="focus-meta">${m.mode === "OFFLINE" ? `Trực tiếp · ${esc(m.room ? m.room.name || m.room.code : "")}` : "Online"}${m.agenda ? ` · ${esc(m.agenda)}` : ""}</span>
            </span>${m.mode === "ONLINE" && m.meeting_link ? `<a class="btn btn-secondary btn-sm" href="${esc(m.meeting_link)}" target="_blank" rel="noopener noreferrer">Vào họp</a>` : ""}</li>`] : [];
        const revisions = d.revisions.map((r) => `<li><span class="focus-main">
                <span class="focus-title"><a href="${GPM.pageHref("reports", p)}">${esc(r.milestone_title)}</a></span>
                <span class="focus-meta">${esc(r.feedback || r.title)}</span>
            </span><span class="badge badge-info">Cần nộp lại</span></li>`);
        return `<div class="pf-grid">
            ${pfBlock("listChecks", "Task sắp đến hạn", tasks, "Không có task quá hạn hay đến hạn trong 7 ngày tới.",
                d.tasks.length > 5 ? `<a class="link pf-more" href="${GPM.pageHref("progress", p)}">Xem tất cả ${d.tasks.length} task</a>` : "")}
            ${pfBlock("calendarClock", "Lịch họp sắp tới", meeting, `Nhóm chưa đặt lịch. <a class="link" href="${GPM.pageHref("meetings")}">Đặt lịch họp</a>`)}
            ${pfBlock("fileText", "Báo cáo cần sửa", revisions, "Không có báo cáo nào bị yêu cầu sửa.")}
        </div>`;
    }

    function lecturerProgressHtml(d) {
        const reports = d.pending_reports.slice(0, 5).map((r) => `<li><span class="focus-main">
                <span class="focus-title"><a href="${GPM.pageHref("reports", `p=${r.project.id}`)}">${esc(r.title)}</a></span>
                <span class="focus-meta">${esc(r.project.topic_title)} · nộp ${GPM.fmtDate(r.submitted_at)}${r.version_no > 1 ? ` · lần ${r.version_no}` : ""}</span>
            </span>${r.is_late ? '<span class="badge badge-warning">Nộp muộn</span>' : ""}</li>`);
        const meetings = d.meetings.slice(0, 3).map((m) => `<li><span class="focus-main">
                <span class="focus-title"><a href="${GPM.pageHref("meetings")}">${esc(meetWhen(m))}</a></span>
                <span class="focus-meta">${m.project ? esc(m.project.topic_title) : ""} · ${m.mode === "OFFLINE" ? "Trực tiếp" : "Online"}</span>
            </span></li>`);
        const groups = d.overdue_projects.map((g) => `<li><span class="focus-main">
                <span class="focus-title"><a href="${GPM.pageHref("progress", `p=${g.id}`)}">${esc(g.topic_title)}</a></span>
            </span><span class="badge badge-danger num">${g.overdue_count} task quá hạn</span></li>`);
        return `<div class="pf-grid">
            ${pfBlock("fileText", "Báo cáo chờ duyệt", reports, "Không có báo cáo nào chờ duyệt.",
                d.pending_reports.length > 5 ? `<a class="link pf-more" href="${GPM.pageHref("reports")}">Xem tất cả</a>` : "")}
            ${pfBlock("calendarClock", "Lịch họp sắp tới", meetings, `Chưa nhóm nào đặt lịch. <a class="link" href="${GPM.pageHref("meetings")}">Mở khung giờ</a>`)}
            ${pfBlock("alert", "Nhóm có task quá hạn", groups, "Các nhóm đều đúng tiến độ.")}
        </div>`;
    }

    async function renderProgressFocus() {
        const section = document.getElementById("pf-section");
        const box = document.getElementById("pf");
        let d;
        try {
            d = await GPM.data.focus.progress();
        } catch (err) {
            if (err.missing) return;   // backend chưa có API tổng hợp tiến độ: ẩn khối
            section.hidden = false;
            box.innerHTML = `<div class="alert alert-danger" role="alert">${icon("alert")}<p>${esc(err.message)}</p></div>`;
            return;
        }
        // Sinh viên chưa có nhóm đồ án, hoặc giảng viên chưa hướng dẫn nhóm nào: không hiện
        if (role === "STUDENT" && !d.project) return;
        if (role === "LECTURER" && !d.pending_reports.length && !d.meetings.length && !d.overdue_projects.length) {
            const hasGroups = (await GPM.data.progress.projects().catch(() => ({ projects: [] }))).projects.length;
            if (!hasGroups) return;
        }
        section.hidden = false;
        document.getElementById("pf-actions").innerHTML = `
            ${isPreview ? '<span class="badge badge-info" title="Chế độ xem thử: dữ liệu mẫu">Dữ liệu mẫu</span>' : ""}
            <a class="btn btn-ghost btn-sm" href="${GPM.pageHref("progress", role === "STUDENT" ? `p=${d.project.id}` : "")}">Mốc &amp; task${icon("chevronRight", "icon-sm")}</a>`;
        if (role === "STUDENT") {
            box.innerHTML = studentProgressHtml(d);
        } else {
            box.innerHTML = lecturerProgressHtml(d);
        }
    }

    /* ---------- Bảo vệ đồ án (Sprint 5) ---------- */
    const dfWhen = (start, end) => `${WEEKDAYS[GPM.toDate(start).getDay()]}, ${GPM.fmtDate(start)} · ${hm(start)}–${hm(end)}`;
    const ROLE_SHORT = { ADVISOR: "hướng dẫn", REVIEWER: "phản biện", COUNCIL: "bảo vệ" };

    function studentDefenseHtml(item) {
        const c = item.council;
        const schedule = [`<li><span class="focus-main">
                <span class="focus-title"><a href="${GPM.pageHref("defense")}">${esc(dfWhen(item.session.start_at, item.session.end_at))}</a></span>
                <span class="focus-meta">Hội đồng ${esc(c.code)} · phòng ${esc(c.room_code)} · lượt ${item.session.order_no}</span>
            </span></li>`];
        const people = [`<li><span class="focus-main"><span class="focus-title">${esc(item.reviewer.full_name)}</span><span class="focus-meta">GV phản biện</span></span></li>`,
            ...item.members.map((m) => `<li><span class="focus-main"><span class="focus-title">${esc(m.full_name)}</span><span class="focus-meta">${esc(m.role_label)}</span></span></li>`)];
        const r = item.result;
        const result = r ? [`<li><span class="focus-main"><span class="focus-title">Điểm đồ án</span>
                <span class="focus-meta">HD ${r.advisor_score} · PB ${r.reviewer_score} · BV ${r.council_score}</span></span>
                <span class="badge badge-success num">${r.final_score.toFixed(1)}</span></li>`] : [];
        return `<div class="pf-grid">
            ${pfBlock("calendar", "Lịch bảo vệ", schedule, "")}
            ${pfBlock("users", "Hội đồng", people, "")}
            ${pfBlock("listChecks", "Kết quả", result, "Điểm hiện sau khi Chủ tịch hội đồng chốt điểm.")}
        </div>`;
    }

    function lecturerDefenseHtml(grading, mine) {
        const todo = grading.items.filter((x) => !x.locked && x.status !== "SUBMITTED");
        const groups = new Map();
        todo.forEach((x) => {
            const k = `${x.council.code}:${x.role}`;
            groups.set(k, { council: x.council, role: x.role, n: (groups.get(k) || { n: 0 }).n + 1 });
        });
        const sheets = [...groups.values()].map((g) => `<li><span class="focus-main">
                <span class="focus-title"><a href="${GPM.pageHref("grading")}">Chấm điểm ${ROLE_SHORT[g.role]}</a></span>
                <span class="focus-meta">Hội đồng ${esc(g.council.code)}</span>
            </span><span class="badge badge-warning num">${g.n} phiếu</span></li>`);
        const sched = mine.items.filter((i) => i.council.status === "APPROVED").slice(0, 4).map((i) => `<li><span class="focus-main">
                <span class="focus-title"><a href="${GPM.pageHref("defense")}">${esc(dfWhen(i.council.start_at, i.council.end_at))}</a></span>
                <span class="focus-meta">${esc(i.council.code)} · phòng ${esc(i.council.room_code)}${i.my_member_role ? ` · ${esc(GPM.COUNCIL_ROLE[i.my_member_role])}` : ""}</span>
            </span></li>`);
        const chair = mine.items.filter((i) => i.is_chair && i.council.status === "APPROVED").map((i) => `<li><span class="focus-main">
                <span class="focus-title"><a href="${GPM.pageHref("grading")}">Hội đồng ${esc(i.council.code)}</a></span>
                <span class="focus-meta">Bạn là Chủ tịch: chốt điểm khi mọi sinh viên đủ 3 đầu điểm</span>
            </span><span class="badge badge-info">Chờ chốt điểm</span></li>`);
        return `<div class="pf-grid">
            ${pfBlock("listChecks", "Phiếu điểm chưa gửi", sheets, "Không còn phiếu điểm nào cần gửi.")}
            ${pfBlock("calendar", "Lịch bảo vệ sắp tới", sched, "Chưa có hội đồng nào đã chốt lịch.")}
            ${pfBlock("users", "Chủ tịch hội đồng", chair, "Không có hội đồng nào chờ bạn chốt điểm.")}
        </div>`;
    }

    function councilsDefenseHtml(d) {
        const by = (st) => d.councils.filter((c) => c.status === st);
        const item = (c, badge) => `<li><span class="focus-main">
                <span class="focus-title"><a href="${GPM.pageHref("councils")}">${esc(c.code)} · ${esc(c.name)}</a></span>
                <span class="focus-meta">${esc(dfWhen(c.start_at, c.end_at))} · ${c.project_count} đồ án</span>
            </span>${badge}</li>`;
        const drafts = by("DRAFT").map((c) => item(c, '<span class="badge badge-warning">Chờ Chủ nhiệm khoa chốt</span>'));
        const grading = by("APPROVED").map((c) => item(c, '<span class="badge badge-info">Đang chấm</span>'));
        const waiting = d.unscheduled_projects ? [`<li><span class="focus-main">
                <span class="focus-title"><a href="${GPM.pageHref("councils")}">${d.unscheduled_projects} đồ án đủ điều kiện chưa có lịch</a></span>
                <span class="focus-meta">${role === "ACADEMIC_STAFF" ? "Lập hội đồng và xếp các đồ án này" : "Giáo vụ cần xếp vào hội đồng"}</span>
            </span></li>`] : [];
        return `<div class="pf-grid">
            ${pfBlock("flag", "Chưa có lịch", waiting, "Mọi đồ án đủ điều kiện đã có lịch.")}
            ${pfBlock("clock", "Hội đồng nháp", drafts, "Không có hội đồng nào chờ chốt lịch.")}
            ${pfBlock("listChecks", "Đang chấm điểm", grading, `Đã chốt điểm ${by("COMPLETED").length} hội đồng.`)}
        </div>`;
    }

    async function renderDefenseFocus() {
        const section = document.getElementById("df-section");
        const box = document.getElementById("df");
        let html = "";
        let link = "councils";
        try {
            if (role === "STUDENT") {
                const d = await GPM.data.defense.mine();
                if (!d.item) return;   // chưa có lịch chính thức: không hiện
                html = studentDefenseHtml(d.item);
                link = "defense";
            } else if (role === "LECTURER") {
                const [grading, mine] = await Promise.all([GPM.data.grading.list(), GPM.data.defense.mine()]);
                if (!grading.items.length && !mine.items.length) return;
                html = lecturerDefenseHtml(grading, mine);
                link = "grading";
            } else {
                const d = await GPM.data.councils.list();
                if (!d.councils.length && !d.unscheduled_projects) return;
                html = councilsDefenseHtml(d);
            }
        } catch (err) {
            return;   // xem thử / backend chưa có API: ẩn khối, không làm phiền
        }
        section.hidden = false;
        box.innerHTML = html;
        document.getElementById("df-actions").innerHTML =
            `<a class="btn btn-ghost btn-sm" href="${GPM.pageHref(link)}">${esc(GPM.PAGES[link].label)}${icon("chevronRight", "icon-sm")}</a>`;
    }

    if (role === "STUDENT") renderStudentFocus().catch(renderFocusError);
    else if (role === "LECTURER") renderLecturerFocus().catch(renderFocusError);
    else if (role === "HEAD_OF_DEPT") renderHeadFocus().catch(renderFocusError);
    else if (role === "HEAD_OF_FACULTY") renderFacultyFocus().catch(renderFocusError);
    // Giáo vụ và Admin cần dữ liệu học kỳ / tài khoản -> vẽ trong phần tải dữ liệu bên dưới

    if (role === "STUDENT" || role === "LECTURER") renderProgressFocus();
    renderDefenseFocus();

    /* ---------- Tải dữ liệu ---------- */
    renderRecent();
    renderNews();

    GPM.data.semesters.list().then(async (semesters) => {
        const current = semesters.find((s) => s.is_current);
        if (current) props.push(`<span class="prop">${icon("book")}${esc(current.name)}</span>`);
        renderProps();
        renderPhase(current);
        if (role === "ACADEMIC_STAFF") renderStaffFocus(current);

        const extraTasks = [];
        // US1.2: còn dùng mật khẩu mặc định -> nhắc đổi
        if (user.must_change_password) {
            extraTasks.push({ label: "Đổi mật khẩu mặc định", note: "Tài khoản đang dùng mật khẩu do nhà trường cấp", href: GPM.pageHref("profile", "password") });
        }
        if (has("ADMIN")) {
            let users = null, usersError = null;
            try {
                users = await GPM.data.users.list();
                const count = (role) => users.filter((u) => u.roles.includes(role)).length;
                const issues = users.filter((u) => !u.is_active || (u.locked_until && GPM.toDate(u.locked_until) > now)).length;
                // Số liệu admin đặt gọn trong dòng thuộc tính, không dùng thẻ số to
                renderProps([
                    `<span class="prop">${icon("users")}<span class="num">${users.length}</span> tài khoản</span>`,
                    `<span class="prop"><span class="prop-label">Sinh viên</span> <span class="num">${count("STUDENT")}</span></span>`,
                    `<span class="prop"><span class="prop-label">Giảng viên</span> <span class="num">${count("LECTURER")}</span></span>`,
                ]);
                if (issues) extraTasks.push({ label: `Xử lý ${issues} tài khoản bị khoá hoặc vô hiệu hoá`, note: "Mở khoá hoặc kích hoạt lại nếu cần", href: GPM.pageHref("users") });
            } catch (err) { usersError = err; /* không lấy được số liệu: bỏ qua phần đếm */ }
            renderAdminFocus(users, usersError);
        }
        renderTodo(current, extraTasks);
    }).catch((err) => {
        document.getElementById("phase").innerHTML = `<div class="alert alert-danger" role="alert">${icon("alert")}<p>${esc(err.message)}</p></div>`;
        if (role === "ACADEMIC_STAFF" || role === "ADMIN") renderFocusError(err);
        renderTodo(null);
    });
})();
