/*
  S4.1 — Mốc tiến độ & task
  - GVHD (vai trò Giảng viên): lập mốc (một mốc / nhiều mốc theo tuần, tháng), giao task, sửa, xoá, mở lại task đã xong
  - Sinh viên: đổi trạng thái task của mình và task giao cả nhóm (không mở lại task đã xong)
  - CNBM, giáo vụ: chỉ xem
  Địa chỉ #p=<id> mở thẳng một nhóm (dùng cho link từ thông báo).
*/
(function () {
    const me = GPM.mountShell({ active: "progress", title: "Mốc & task" });
    if (!me) return;
    const { esc, icon } = GPM;
    const ui = GPM.topicUI;
    const role = me.roles[0];

    const pickerBox = document.getElementById("picker");
    const content = document.getElementById("content");

    let overview = null;   // {period, projects}
    let detail = null;     // {project, me_id, can_manage, can_update_status, milestones, tasks}
    let currentId = null;
    const filters = { assignee: "", status: "", overdue: false };

    const ACTIVE = ["IN_PROGRESS", "ELIGIBLE_FOR_DEFENSE"];
    const DAY = 24 * 60 * 60 * 1000;

    /* ---------- Ngày giờ ---------- */
    const pad = (n) => String(n).padStart(2, "0");
    const toDateInput = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
    const startOfToday = () => { const d = new Date(); d.setHours(0, 0, 0, 0); return d; };
    /** Số ngày từ hôm nay tới ngày (âm = đã qua) */
    const daysUntil = (value) => Math.round((GPM.toDate(String(value).slice(0, 10)) - startOfToday()) / DAY);

    function dueText(value, done) {
        const n = daysUntil(value);
        if (done) return "";
        if (n < 0) return `quá ${-n} ngày`;
        if (n === 0) return "hôm nay";
        if (n === 1) return "ngày mai";
        return n <= 14 ? `còn ${n} ngày` : "";
    }

    /* ---------- Tải dữ liệu ---------- */
    async function loadOverview() {
        content.innerHTML = ui.loading(6);
        try {
            overview = await GPM.data.progress.projects();
        } catch (err) {
            content.innerHTML = ui.errorBox(err);
            return;
        }
        document.getElementById("subtitle").textContent = `${overview.period.name}. ${subtitleFor(role)}`;

        const { projects } = overview;
        if (!projects.length) {
            pickerBox.innerHTML = "";
            content.innerHTML = emptyOverview();
            return;
        }
        const fromHash = Number((location.hash.match(/p=(\d+)/) || [])[1]);
        currentId = projects.some((p) => p.id === fromHash) ? fromHash : projects[0].id;
        renderPicker();
        loadDetail();
    }

    async function loadDetail({ keepScroll = false } = {}) {
        const y = window.scrollY;
        if (!keepScroll) content.innerHTML = ui.loading(6);
        try {
            detail = await GPM.data.progress.detail(currentId);
        } catch (err) {
            content.innerHTML = ui.errorBox(err);
            return;
        }
        // Cập nhật số liệu ở thanh chọn nhóm
        const idx = overview.projects.findIndex((p) => p.id === currentId);
        if (idx >= 0) { overview.projects[idx] = detail.project; renderPicker(); }
        render();
        if (keepScroll) window.scrollTo(0, y);
    }

    function subtitleFor(r) {
        if (r === "STUDENT") return "Cập nhật trạng thái task để giảng viên hướng dẫn nắm được tiến độ.";
        if (r === "LECTURER") return "Lập mốc tiến độ và giao task cho các nhóm bạn hướng dẫn.";
        return "Xem tiến độ các nhóm đồ án.";
    }

    function emptyOverview() {
        const text = {
            STUDENT: ["Bạn chưa có nhóm đồ án", `Khi được giảng viên nhận vào đề tài, mốc và task của nhóm sẽ hiện ở đây. <a class="link" href="${GPM.pageHref("registration")}">Xem nguyện vọng của bạn</a>.`],
            LECTURER: ["Bạn chưa hướng dẫn nhóm nào trong đợt này", "Nhóm đồ án được tạo khi bạn nhận sinh viên vào đề tài của mình."],
        }[role] || ["Chưa có nhóm đồ án nào", "Nhóm đồ án được tạo khi giảng viên nhận sinh viên vào đề tài."];
        return `<section class="empty">${icon("target")}<h3>${text[0]}</h3><p>${text[1]}</p></section>`;
    }

    /* ---------- Chọn nhóm ---------- */
    const membersText = (p) => p.members.map((m) => m.full_name).join(", ");

    function renderPicker() {
        const { projects } = overview;
        if (projects.length === 1) { pickerBox.innerHTML = ""; return; }
        if (projects.length <= 5) {
            pickerBox.innerHTML = `<div class="tabs project-picker" role="tablist" aria-label="Nhóm đồ án">${projects.map((p) => `
                <button type="button" class="tab" role="tab" data-project="${p.id}" aria-selected="${p.id === currentId}" title="${esc(p.topic_title)} — ${esc(membersText(p))}">
                    <span class="tab-label">${esc(p.topic_title)}</span>
                    ${p.overdue_count ? `<span class="tab-count is-danger" title="Task quá hạn">${p.overdue_count}</span>` : ""}
                </button>`).join("")}</div>`;
            return;
        }
        pickerBox.innerHTML = `<div class="project-select">
            <label class="label" for="project-select">Nhóm đồ án</label>
            <select class="select" id="project-select">${projects.map((p) => `
                <option value="${p.id}"${p.id === currentId ? " selected" : ""}>${esc(p.topic_title)} — ${esc(membersText(p))}${p.overdue_count ? ` (${p.overdue_count} quá hạn)` : ""}</option>`).join("")}
            </select></div>`;
    }

    function selectProject(id) {
        if (id === currentId) return;
        currentId = id;
        filters.assignee = "";
        history.replaceState(null, "", `${location.pathname}${location.search}#p=${id}`);
        renderPicker();
        loadDetail();
    }

    /* ---------- Vẽ chi tiết một nhóm ---------- */
    function render() {
        const { project, milestones, tasks } = detail;
        content.innerHTML = `
            ${summaryHtml(project)}
            ${noticeHtml(project)}
            ${toolbarHtml(project)}
            <div id="board">${boardHtml(milestones, tasks)}</div>`;
    }

    function summaryHtml(p) {
        const pct = p.task_total ? Math.round((p.task_done / p.task_total) * 100) : 0;
        return `<section class="project-summary" aria-labelledby="project-title">
            <div class="project-title-row">
                <h2 class="project-title" id="project-title">${esc(p.topic_title)}</h2>
                ${GPM.badge(GPM.PROJECT_STATUS, p.status)}
            </div>
            <div class="props">
                <span class="prop"><span class="prop-label">GVHD</span> ${esc(p.advisor.full_name)}</span>
                <span class="prop">${icon("users")}<span class="prop-label">Thành viên</span> ${esc(membersText(p))}</span>
                ${p.overdue_count ? `<span class="prop"><span class="badge badge-danger">${p.overdue_count} task quá hạn</span></span>` : ""}
            </div>
            <div class="progress-line">
                <div class="progress-bar" role="progressbar" aria-label="Task đã xong" aria-valuemin="0" aria-valuemax="${p.task_total}" aria-valuenow="${p.task_done}"><span style="width:${pct}%"></span></div>
                <span class="progress-text"><span class="num">${p.task_done}/${p.task_total}</span> task xong</span>
            </div>
        </section>`;
    }

    function noticeHtml(p) {
        let text = "";
        if (!ACTIVE.includes(p.status)) text = "Đồ án đã kết thúc: chỉ xem được mốc và task.";
        else if (role === "HEAD_OF_DEPT" || role === "ACADEMIC_STAFF") text = `Bạn đang xem với vai trò ${GPM.ROLE_LABELS[role]}: chỉ xem, không thay đổi được.`;
        else if (detail.can_update_status) text = "Bạn đổi được trạng thái task của mình và task giao cả nhóm. Task đã xong chỉ giảng viên mở lại được.";
        else if (role === "LECTURER" && !detail.can_manage) text = "Bạn không phải giảng viên hướng dẫn của nhóm này: chỉ xem.";
        return text ? `<div class="callout callout-info">${icon("info")}<div class="callout-body"><p>${esc(text)}</p></div></div>` : "";
    }

    function toolbarHtml(p) {
        const options = (list, value) => list.map(([v, label]) => `<option value="${esc(v)}"${String(v) === value ? " selected" : ""}>${esc(label)}</option>`).join("");
        const people = [["", "Mọi người"], ["group", "Task cả nhóm"],
            ...(role === "STUDENT" ? [["mine", "Task của tôi"]] : []),
            ...p.members.map((m) => [String(m.id), m.full_name])];
        const statuses = [["", "Mọi trạng thái"], ["open", "Chưa xong"], ["TODO", "Chưa làm"], ["IN_PROGRESS", "Đang làm"], ["DONE", "Xong"]];
        const manage = detail.can_manage ? `<div class="toolbar-end">
                <button type="button" class="btn btn-secondary btn-sm" id="add-ms">${icon("plus", "icon-sm")}Thêm mốc${icon("chevronDown", "icon-sm")}</button>
                <button type="button" class="btn btn-sm" id="add-task">${icon("plus", "icon-sm")}Giao task</button>
            </div>` : "";
        return `<div class="progress-toolbar" role="group" aria-label="Lọc task">
            <select class="select select-sm" id="f-assignee" aria-label="Lọc theo người nhận">${options(people, filters.assignee)}</select>
            <select class="select select-sm" id="f-status" aria-label="Lọc theo trạng thái">${options(statuses, filters.status)}</select>
            <label class="checkbox text-sm"><input type="checkbox" id="f-overdue"${filters.overdue ? " checked" : ""}> Chỉ task quá hạn</label>
            ${manage}
        </div>`;
    }

    function matches(t) {
        const a = filters.assignee;
        if (a === "group" && t.assignee) return false;
        if (a === "mine" && t.assignee && t.assignee.id !== detail.me_id) return false;
        if (a && !["group", "mine"].includes(a) && (!t.assignee || String(t.assignee.id) !== a)) return false;
        if (filters.status === "open" && t.status === "DONE") return false;
        if (filters.status && filters.status !== "open" && t.status !== filters.status) return false;
        if (filters.overdue && !t.is_overdue) return false;
        return true;
    }

    const filtering = () => !!(filters.assignee || filters.status || filters.overdue);

    function boardHtml(milestones, tasks) {
        if (!milestones.length && !tasks.length) {
            return `<section class="empty">${icon("flag")}<h3>Nhóm chưa có mốc tiến độ nào</h3>
                <p>${detail.can_manage ? "Bấm Thêm mốc để lập kế hoạch theo tuần hoặc theo tháng, rồi giao task cho từng mốc." : "Giảng viên hướng dẫn chưa lập mốc cho nhóm."}</p></section>`;
        }
        const shown = tasks.filter(matches);
        const sections = milestones.map((m) => {
            const all = tasks.filter((t) => t.milestone_id === m.id);
            const list = shown.filter((t) => t.milestone_id === m.id);
            if (filtering() && !list.length) return "";
            return milestoneHtml(m, all, list);
        });
        const loose = shown.filter((t) => !t.milestone_id);
        if (loose.length || (!filtering() && tasks.some((t) => !t.milestone_id))) {
            sections.push(`<section class="ms" aria-labelledby="ms-none">
                <header class="ms-head"><div><h3 class="ms-title" id="ms-none">Task không thuộc mốc</h3></div></header>
                <ul class="task-list">${loose.map(taskHtml).join("")}</ul></section>`);
        }
        const html = sections.join("");
        return html || `<section class="empty">${icon("filter")}<h3>Không có task nào khớp bộ lọc</h3>
            <p><button type="button" class="link-btn" id="clear-filters">Bỏ lọc</button></p></section>`;
    }

    function milestoneHtml(m, all, list) {
        const done = all.filter((t) => t.status === "DONE").length;
        const n = daysUntil(m.due_date);
        let state = "";
        if (all.length && done === all.length) state = '<span class="badge badge-success">Hoàn thành</span>';
        else if (n < 0) state = '<span class="badge badge-warning">Đã qua hạn</span>';
        else if (n <= 7) state = `<span class="badge badge-info">${n === 0 ? "Hạn hôm nay" : `Còn ${n} ngày`}</span>`;
        const actions = detail.can_manage ? `<div class="ms-actions">
                <button type="button" class="btn btn-ghost btn-sm" data-add-task="${m.id}">${icon("plus", "icon-sm")}Task</button>
                <button type="button" class="btn btn-ghost btn-icon btn-sm" data-ms-menu="${m.id}" aria-label="Thao tác với mốc ${esc(m.title)}">${icon("more")}</button>
            </div>` : "";
        return `<section class="ms" aria-labelledby="ms-${m.id}">
            <header class="ms-head">
                <div>
                    <h3 class="ms-title" id="ms-${m.id}">${esc(m.title)}</h3>
                    <div class="ms-meta">
                        <span>${esc(GPM.MILESTONE_KIND[m.milestone_type] || m.milestone_type)}</span>
                        <span>Hạn <span class="num">${GPM.fmtDate(m.due_date)}</span></span>
                        <span><span class="num">${done}/${all.length}</span> task xong</span>
                        ${state}
                    </div>
                    ${m.description ? `<p class="ms-desc">${esc(m.description)}</p>` : ""}
                </div>
                ${actions}
            </header>
            ${list.length ? `<ul class="task-list">${list.map(taskHtml).join("")}</ul>`
                : `<p class="ms-empty">Chưa có task trong mốc này.</p>`}
        </section>`;
    }

    function statusControl(t) {
        if (!t.can_update_status) {
            const hint = t.status === "DONE" && detail.can_update_status ? ' title="Chỉ giảng viên mở lại được task đã xong"' : "";
            return `<span${hint}>${GPM.badge(GPM.TASK_STATUS, t.status)}</span>`;
        }
        const opts = Object.entries(GPM.TASK_STATUS).map(([code, [label]]) =>
            `<option value="${code}"${code === t.status ? " selected" : ""}>${esc(label)}</option>`).join("");
        return `<select class="select select-sm" data-status="${t.id}" aria-label="Trạng thái của task ${esc(t.title)}">${opts}</select>`;
    }

    function taskHtml(t) {
        const due = dueText(t.deadline, t.status === "DONE");
        const who = t.assignee ? esc(t.assignee.full_name) : "Cả nhóm";
        const actions = detail.can_manage ? `<div class="task-actions">
                <button type="button" class="btn btn-ghost btn-icon btn-sm" data-edit-task="${t.id}" aria-label="Sửa task ${esc(t.title)}">${icon("pencil", "icon-sm")}</button>
                <button type="button" class="btn btn-ghost btn-icon btn-sm" data-delete-task="${t.id}" aria-label="Xoá task ${esc(t.title)}">${icon("trash", "icon-sm")}</button>
            </div>` : "<span></span>";
        return `<li class="task-row${t.is_overdue ? " is-overdue" : ""}${t.status === "DONE" ? " is-done" : ""}">
            <div class="task-status">${statusControl(t)}</div>
            <div class="task-main">
                <p class="task-title">${esc(t.title)}</p>
                <div class="task-meta">
                    ${GPM.badge(GPM.TASK_PRIORITY, t.priority)}
                    <span>${icon(t.assignee ? "user" : "users")}${who}</span>
                    <span class="task-due${t.is_overdue ? " is-overdue" : ""}">${icon("clock")}<span class="num">${GPM.fmtDateTime(t.deadline)}</span>${due ? ` · ${due}` : ""}</span>
                    ${t.is_overdue ? '<span class="badge badge-danger">Quá hạn</span>' : ""}
                    ${t.status === "DONE" && t.completed_at ? `<span>Xong lúc <span class="num">${GPM.fmtDateTime(t.completed_at)}</span></span>` : ""}
                </div>
                ${t.description ? `<p class="task-desc">${esc(t.description)}</p>` : ""}
            </div>
            ${actions}
        </li>`;
    }

    /* ---------- Đổi trạng thái task ---------- */
    async function changeStatus(select) {
        const id = Number(select.dataset.status);
        const task = detail.tasks.find((t) => t.id === id);
        const next = select.value;
        if (next === task.status) return;
        if (next === "DONE" && role === "STUDENT") {
            const ok = await GPM.confirm({
                title: "Đánh dấu task đã xong?",
                message: `Sau khi đánh dấu xong, chỉ giảng viên hướng dẫn mở lại được task "${task.title}".`,
                confirmLabel: "Đã xong",
            });
            if (!ok) { select.value = task.status; return; }
        }
        select.disabled = true;
        try {
            await GPM.data.progress.setTaskStatus(id, next);
            GPM.toast(`Đã chuyển sang "${GPM.TASK_STATUS[next][0]}"`);
            loadDetail({ keepScroll: true });
        } catch (err) {
            select.value = task.status;
            select.disabled = false;
            GPM.toast(err.message, "danger", 6000);
        }
    }

    /* ---------- Form mốc ---------- */
    function openMilestoneForm(ms) {
        const editing = !!ms;
        const type = editing ? ms.milestone_type : "CUSTOM";
        const close = GPM.openModal({
            title: editing ? "Sửa mốc tiến độ" : "Thêm mốc tiến độ",
            body: `<form class="form-stack" id="ms-form" novalidate>
                <div class="field">
                    <label class="label" for="ms-title">Tiêu đề <span class="required" aria-hidden="true">*</span></label>
                    <input class="input" id="ms-title" name="title" maxlength="255" value="${esc(editing ? ms.title : "")}" placeholder="Ví dụ: Tuần 11: Huấn luyện mô hình">
                </div>
                <div class="form-grid">
                    <div class="field">
                        <label class="label" for="ms-type">Loại mốc</label>
                        <select class="select" id="ms-type" name="milestone_type">
                            ${Object.entries(GPM.MILESTONE_KIND).map(([v, l]) => `<option value="${v}"${v === type ? " selected" : ""}>${l}</option>`).join("")}
                        </select>
                    </div>
                    <div class="field">
                        <label class="label" for="ms-due">Hạn <span class="required" aria-hidden="true">*</span></label>
                        <input class="input" type="date" id="ms-due" name="due_date" value="${editing ? ms.due_date : ""}">
                    </div>
                </div>
                <div class="field">
                    <label class="label" for="ms-desc">Mô tả</label>
                    <textarea class="textarea" id="ms-desc" name="description" rows="3" maxlength="1000" placeholder="Nhóm cần nộp hoặc hoàn thành gì ở mốc này">${esc(editing ? ms.description || "" : "")}</textarea>
                </div>
            </form>`,
            actions: [
                { label: "Huỷ", variant: "secondary" },
                { label: editing ? "Lưu" : "Thêm mốc", onClick: () => form.requestSubmit() },
            ],
        });
        const form = document.getElementById("ms-form");
        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            GPM.clearErrors(form);
            const f = form.elements;
            const title = f.title.value.trim();
            let bad = null;
            if (title.length < 3) { GPM.setFieldError(f.title, "Tiêu đề cần ít nhất 3 ký tự"); bad = bad || f.title; }
            if (!f.due_date.value) { GPM.setFieldError(f.due_date, "Chọn hạn của mốc"); bad = bad || f.due_date; }
            if (bad) { bad.focus(); return; }
            await submit(form, () => GPM.data.progress.saveMilestone(currentId, editing ? ms.id : null, {
                title, milestone_type: f.milestone_type.value, due_date: f.due_date.value,
                description: f.description.value.trim() || null,
            }), close, editing ? "Đã lưu mốc" : "Đã thêm mốc");
        });
    }

    function openBulkForm() {
        const first = new Date();
        first.setDate(first.getDate() + 7);
        const close = GPM.openModal({
            title: "Tạo nhiều mốc",
            body: `<form class="form-stack" id="bulk-form" novalidate>
                <p class="hint">Tạo sẵn các mốc cách đều theo tuần hoặc theo tháng. Sửa lại tiêu đề, mô tả từng mốc sau.</p>
                <div class="form-grid">
                    <div class="field">
                        <label class="label" for="bk-type">Lặp lại</label>
                        <select class="select" id="bk-type" name="milestone_type">
                            <option value="WEEKLY">Mỗi tuần</option>
                            <option value="MONTHLY">Mỗi tháng</option>
                        </select>
                    </div>
                    <div class="field">
                        <label class="label" for="bk-first">Hạn của mốc đầu tiên <span class="required" aria-hidden="true">*</span></label>
                        <input class="input" type="date" id="bk-first" name="first_due_date" value="${toDateInput(first)}">
                    </div>
                    <div class="field">
                        <label class="label" for="bk-prefix">Tiêu đề</label>
                        <input class="input" id="bk-prefix" name="title_prefix" maxlength="100" value="Tuần">
                    </div>
                    <div class="field">
                        <label class="label" for="bk-start">Bắt đầu đánh số từ</label>
                        <input class="input" type="number" id="bk-start" name="start_number" min="1" max="99" value="1">
                    </div>
                    <div class="field">
                        <label class="label" for="bk-count">Số mốc <span class="required" aria-hidden="true">*</span></label>
                        <input class="input" type="number" id="bk-count" name="count" min="1" max="20" value="4">
                    </div>
                </div>
                <div><p class="label">Sẽ tạo</p><ol class="bulk-preview" id="bk-preview"></ol></div>
            </form>`,
            actions: [
                { label: "Huỷ", variant: "secondary" },
                { label: "Tạo các mốc", onClick: () => form.requestSubmit() },
            ],
        });
        const form = document.getElementById("bulk-form");
        const f = form.elements;
        let prefixTouched = false;

        function plan() {
            const count = Math.min(20, Math.max(0, Number(f.count.value) || 0));
            const start = Math.max(1, Number(f.start_number.value) || 1);
            const out = [];
            if (!f.first_due_date.value) return out;
            for (let i = 0; i < count; i += 1) {
                const d = GPM.toDate(f.first_due_date.value);
                if (f.milestone_type.value === "MONTHLY") d.setMonth(d.getMonth() + i);
                else d.setDate(d.getDate() + 7 * i);
                out.push({ title: `${f.title_prefix.value.trim() || "Mốc"} ${start + i}`, due: d });
            }
            return out;
        }
        function preview() {
            const items = plan();
            document.getElementById("bk-preview").innerHTML = items.length
                ? items.map((m) => `<li><span>${esc(m.title)}</span><span class="num muted">${GPM.fmtDate(m.due)}</span></li>`).join("")
                : '<li class="muted">Nhập hạn của mốc đầu tiên và số mốc.</li>';
        }
        f.title_prefix.addEventListener("input", () => { prefixTouched = true; });
        f.milestone_type.addEventListener("change", () => {
            if (!prefixTouched) f.title_prefix.value = f.milestone_type.value === "MONTHLY" ? "Tháng" : "Tuần";
        });
        form.addEventListener("input", preview);
        form.addEventListener("change", preview);
        preview();

        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            GPM.clearErrors(form);
            const count = Number(f.count.value);
            let bad = null;
            if (!f.first_due_date.value) { GPM.setFieldError(f.first_due_date, "Chọn hạn của mốc đầu tiên"); bad = bad || f.first_due_date; }
            if (!(Number.isInteger(count) && count >= 1 && count <= 20)) { GPM.setFieldError(f.count, "Từ 1 đến 20 mốc"); bad = bad || f.count; }
            if (bad) { bad.focus(); return; }
            await submit(form, () => GPM.data.progress.bulkMilestones(currentId, {
                milestone_type: f.milestone_type.value, first_due_date: f.first_due_date.value, count,
                title_prefix: f.title_prefix.value.trim() || "Mốc", start_number: Math.max(1, Number(f.start_number.value) || 1),
            }), close, `Đã tạo ${count} mốc`);
        });
    }

    /* ---------- Form task ---------- */
    function openTaskForm(task, milestoneId) {
        const editing = !!task;
        const { project, milestones } = detail;
        const msId = editing ? task.milestone_id : milestoneId || null;
        const ms = milestones.find((m) => m.id === msId);
        // Hạn mặc định: hết ngày của mốc, hoặc 7 ngày nữa
        let deadline = editing ? String(task.deadline).slice(0, 16) : "";
        if (!deadline) {
            const d = ms ? GPM.toDate(ms.due_date) : new Date(Date.now() + 7 * DAY);
            deadline = `${toDateInput(d)}T23:59`;
        }
        const assignee = editing && task.assignee ? task.assignee.id : "";
        const priority = editing ? task.priority : "MEDIUM";
        const close = GPM.openModal({
            title: editing ? "Sửa task" : "Giao task",
            size: "lg",
            body: `<form class="form-stack" id="task-form" novalidate>
                <div class="field">
                    <label class="label" for="tk-title">Tiêu đề <span class="required" aria-hidden="true">*</span></label>
                    <input class="input" id="tk-title" name="title" maxlength="255" value="${esc(editing ? task.title : "")}" placeholder="Ví dụ: Viết chương 4: Kết quả thử nghiệm">
                </div>
                <div class="form-grid">
                    <div class="field">
                        <label class="label" for="tk-assignee">Người nhận</label>
                        <select class="select" id="tk-assignee" name="assignee_id">
                            <option value="">Cả nhóm</option>
                            ${project.members.map((m) => `<option value="${m.id}"${m.id === assignee ? " selected" : ""}>${esc(m.full_name)}</option>`).join("")}
                        </select>
                    </div>
                    <div class="field">
                        <label class="label" for="tk-ms">Thuộc mốc</label>
                        <select class="select" id="tk-ms" name="milestone_id">
                            <option value="">Không thuộc mốc nào</option>
                            ${milestones.map((m) => `<option value="${m.id}"${m.id === msId ? " selected" : ""}>${esc(m.title)} (hạn ${GPM.fmtDate(m.due_date)})</option>`).join("")}
                        </select>
                    </div>
                    <div class="field">
                        <label class="label" for="tk-deadline">Hạn hoàn thành <span class="required" aria-hidden="true">*</span></label>
                        <input class="input" type="datetime-local" id="tk-deadline" name="deadline" value="${deadline}">
                    </div>
                    <div class="field">
                        <label class="label" for="tk-priority">Mức ưu tiên</label>
                        <select class="select" id="tk-priority" name="priority">
                            ${["HIGH", "MEDIUM", "LOW"].map((v) => `<option value="${v}"${v === priority ? " selected" : ""}>${GPM.TASK_PRIORITY[v][0]}</option>`).join("")}
                        </select>
                    </div>
                </div>
                <div class="field">
                    <label class="label" for="tk-desc">Mô tả</label>
                    <textarea class="textarea" id="tk-desc" name="description" rows="4" maxlength="2000" data-count="tk-desc-count" placeholder="Yêu cầu cụ thể, kết quả cần nộp">${esc(editing ? task.description || "" : "")}</textarea>
                    <div class="field-foot"><p class="hint">${editing ? "" : "Người nhận (hoặc cả nhóm) nhận được thông báo khi bạn giao task."}</p><span class="counter" id="tk-desc-count"></span></div>
                </div>
            </form>`,
            actions: [
                { label: "Huỷ", variant: "secondary" },
                { label: editing ? "Lưu" : "Giao task", onClick: () => form.requestSubmit() },
            ],
        });
        const form = document.getElementById("task-form");
        ui.bindCounters(form);
        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            GPM.clearErrors(form);
            const f = form.elements;
            const title = f.title.value.trim();
            let bad = null;
            if (title.length < 3) { GPM.setFieldError(f.title, "Tiêu đề cần ít nhất 3 ký tự"); bad = bad || f.title; }
            if (!f.deadline.value) { GPM.setFieldError(f.deadline, "Chọn hạn hoàn thành"); bad = bad || f.deadline; }
            if (bad) { bad.focus(); return; }
            await submit(form, () => GPM.data.progress.saveTask(currentId, editing ? task.id : null, {
                title,
                description: f.description.value.trim() || null,
                priority: f.priority.value,
                deadline: `${f.deadline.value}:00`,
                milestone_id: f.milestone_id.value ? Number(f.milestone_id.value) : null,
                assignee_id: f.assignee_id.value ? Number(f.assignee_id.value) : null,
            }), close, editing ? "Đã lưu task" : "Đã giao task");
        });
    }

    /** Gửi form trong hộp thoại: khoá nút, báo lỗi máy chủ ngay trong form */
    async function submit(form, call, close, message) {
        const btn = document.querySelector(".modal-footer .btn:last-child");
        GPM.busy(btn, true);
        try {
            await call();
            close();
            GPM.toast(message);
            loadDetail({ keepScroll: true });
        } catch (err) {
            GPM.busy(btn, false);
            GPM.formError(form, err.message);
        }
    }

    /* ---------- Xoá ---------- */
    async function removeMilestone(ms) {
        const n = detail.tasks.filter((t) => t.milestone_id === ms.id).length;
        const ok = await GPM.confirm({
            title: "Xoá mốc?",
            message: n ? `Xoá "${ms.title}" cùng ${n} task trong mốc. Không khôi phục được.` : `Xoá "${ms.title}". Không khôi phục được.`,
            confirmLabel: "Xoá mốc",
            danger: true,
        });
        if (!ok) return;
        try {
            await GPM.data.progress.removeMilestone(ms.id);
            GPM.toast("Đã xoá mốc");
            loadDetail({ keepScroll: true });
        } catch (err) {
            GPM.toast(err.message, "danger", 6000);
        }
    }

    async function removeTask(task) {
        const ok = await GPM.confirm({ title: "Xoá task?", message: `Xoá "${task.title}". Không khôi phục được.`, confirmLabel: "Xoá task", danger: true });
        if (!ok) return;
        try {
            await GPM.data.progress.removeTask(task.id);
            GPM.toast("Đã xoá task");
            loadDetail({ keepScroll: true });
        } catch (err) {
            GPM.toast(err.message, "danger", 6000);
        }
    }

    /* ---------- Sự kiện ---------- */
    pickerBox.addEventListener("click", (e) => {
        const tab = e.target.closest("[data-project]");
        if (tab) selectProject(Number(tab.dataset.project));
    });
    pickerBox.addEventListener("change", (e) => {
        if (e.target.id === "project-select") selectProject(Number(e.target.value));
    });

    content.addEventListener("change", (e) => {
        const el = e.target;
        if (el.matches("[data-status]")) { changeStatus(el); return; }
        if (el.id === "f-assignee") filters.assignee = el.value;
        else if (el.id === "f-status") filters.status = el.value;
        else if (el.id === "f-overdue") filters.overdue = el.checked;
        else return;
        document.getElementById("board").innerHTML = boardHtml(detail.milestones, detail.tasks);
    });

    content.addEventListener("click", (e) => {
        const btn = e.target.closest("button");
        if (!btn) return;
        const findTask = (id) => detail.tasks.find((t) => t.id === Number(id));
        const findMs = (id) => detail.milestones.find((m) => m.id === Number(id));
        if (btn.id === "add-task") openTaskForm(null, null);
        else if (btn.id === "add-ms") {
            GPM.openMenu(btn, [
                { label: "Một mốc", icon: "flag", onSelect: () => openMilestoneForm(null) },
                { label: "Nhiều mốc theo tuần / tháng", icon: "calendar", onSelect: openBulkForm },
            ], { align: "right" });
        } else if (btn.id === "clear-filters") {
            Object.assign(filters, { assignee: "", status: "", overdue: false });
            render();
        } else if (btn.dataset.addTask) openTaskForm(null, Number(btn.dataset.addTask));
        else if (btn.dataset.editTask) openTaskForm(findTask(btn.dataset.editTask));
        else if (btn.dataset.deleteTask) removeTask(findTask(btn.dataset.deleteTask));
        else if (btn.dataset.msMenu) {
            const ms = findMs(btn.dataset.msMenu);
            GPM.openMenu(btn, [
                { label: "Sửa mốc", icon: "pencil", onSelect: () => openMilestoneForm(ms) },
                { label: "Xoá mốc", icon: "trash", danger: true, onSelect: () => removeMilestone(ms) },
            ], { align: "right" });
        }
    });

    loadOverview();
})();
