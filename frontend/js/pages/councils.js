/* S5.1 — Hội đồng bảo vệ: giáo vụ lập / sửa / hủy; Chủ nhiệm khoa chốt / mở lại; CNBM chỉ xem; xem bảng điểm (S5.3) */
(function () {
    const me = GPM.mountShell({ active: "councils", title: "Hội đồng bảo vệ" });
    if (!me) return;
    const { esc, icon } = GPM;
    const ui = GPM.topicUI;
    const dui = GPM.defenseUI;
    const role = me.roles[0];

    const TABS = [
        { key: "ALL", label: "Tất cả" },
        { key: "DRAFT", label: "Nháp" },
        { key: "APPROVED", label: "Đã chốt lịch" },
        { key: "COMPLETED", label: "Đã chốt điểm" },
        { key: "CANCELLED", label: "Đã hủy" },
    ];

    const card = document.getElementById("panel-card");
    const panel = document.getElementById("panel");
    const tabsBox = document.getElementById("tabs");
    const statusBox = document.getElementById("status");
    let data = null;
    let tab = role === "HEAD_OF_FACULTY" ? "DRAFT" : "ALL";

    async function load({ quiet } = {}) {
        if (!quiet) statusBox.innerHTML = ui.loading(4);
        try {
            data = await GPM.data.councils.list();
        } catch (err) {
            statusBox.innerHTML = ui.errorBox(err);
            return;
        }
        statusBox.innerHTML = "";
        card.hidden = false;
        render();
    }

    function render() {
        const { period, councils } = data;
        const win = period.defense;
        document.getElementById("subtitle").textContent = {
            HEAD_OF_FACULTY: `${period.name}. Xem lại hội đồng giáo vụ lập rồi bấm Chốt lịch (hội đồng thuộc khoa bạn, theo chủ đề đề tài); sinh viên và giảng viên chỉ thấy lịch đã chốt.`,
            HEAD_OF_DEPT: `${period.name}. Chỉ xem: giáo vụ lập hội đồng, Chủ nhiệm khoa chốt lịch.`,
        }[role] || `${period.name}. Lập hội đồng, chọn thành viên và xếp đồ án; Chủ nhiệm khoa chốt lịch.`;
        document.getElementById("props").innerHTML = `
            <span class="prop"><span class="num">${councils.filter((c) => c.status !== "CANCELLED").length}</span> hội đồng</span>
            <span class="prop">${icon("flag")}<span class="num">${data.unscheduled_projects}</span> đồ án đủ điều kiện chưa có lịch</span>
            <span class="prop"><span class="prop-label">Mốc bảo vệ</span> ${win ? `<span class="num">${GPM.fmtRange(win.start_at, win.end_at)}</span>` : "chưa đặt"}</span>`;
        document.getElementById("header-actions").innerHTML = data.can_create
            ? `<button type="button" class="btn" id="create-btn" ${win ? "" : "disabled title=\"Đợt chưa đặt mốc bảo vệ\""}>${icon("plus", "icon-sm")}Tạo hội đồng</button>`
            : "";
        document.getElementById("window").innerHTML = win ? "" : `<div class="callout callout-warning">${icon("alert")}<div class="callout-body">
            <p><strong>Đợt đồ án chưa đặt mốc bảo vệ.</strong> Giáo vụ đặt mốc "Bảo vệ trước hội đồng" ở trang Học kỳ &amp; đợt đồ án trước khi lập hội đồng.</p></div></div>`;
        const createBtn = document.getElementById("create-btn");
        if (createBtn) createBtn.addEventListener("click", () => openForm(null));

        tabsBox.innerHTML = TABS.map((t) => {
            const n = t.key === "ALL" ? councils.length : councils.filter((c) => c.status === t.key).length;
            return `<button type="button" class="tab" role="tab" id="tab-${t.key}" aria-controls="panel" data-tab="${t.key}">${t.label} <span class="tab-count">${n}</span></button>`;
        }).join("");
        renderPanel();
    }

    function renderPanel() {
        tabsBox.querySelectorAll(".tab").forEach((t) => {
            const on = t.dataset.tab === tab;
            t.setAttribute("aria-selected", String(on));
            t.tabIndex = on ? 0 : -1;
        });
        panel.setAttribute("aria-labelledby", `tab-${tab}`);
        const list = data.councils.filter((c) => tab === "ALL" || c.status === tab);
        if (!list.length) {
            panel.innerHTML = `<div class="empty">${icon("inbox")}<h3>Không có hội đồng nào</h3>
                ${data.can_create && tab !== "CANCELLED" ? "<p>Bấm <strong>Tạo hội đồng</strong> để bắt đầu.</p>" : ""}</div>`;
            return;
        }
        panel.innerHTML = list.map(councilCard).join("");
    }

    function councilCard(c) {
        const actions = [
            c.status === "APPROVED" || c.status === "COMPLETED" ? `<button type="button" class="btn btn-sm btn-secondary" data-act="scores:${c.id}">Bảng điểm</button>` : "",
            c.can_edit ? `<button type="button" class="btn btn-sm btn-secondary" data-act="edit:${c.id}">${icon("pencil", "icon-sm")}Sửa</button>` : "",
            c.can_cancel ? `<button type="button" class="btn btn-sm btn-ghost" data-act="cancel:${c.id}">Hủy</button>` : "",
            c.can_reopen ? `<button type="button" class="btn btn-sm btn-ghost" data-act="reopen:${c.id}">Mở lại</button>` : "",
            c.can_approve ? `<button type="button" class="btn btn-sm" data-act="approve:${c.id}">${icon("check", "icon-sm")}Chốt lịch</button>` : "",
        ].join("");
        const sessions = c.sessions.length
            ? `<div class="table-wrap"><table class="table table-stack sessions-table">
                <thead><tr><th scope="col">#</th><th scope="col">Giờ</th><th scope="col">Đề tài · sinh viên</th><th scope="col">GV hướng dẫn</th><th scope="col">GV phản biện</th></tr></thead>
                <tbody>${c.sessions.map((s) => `<tr>
                    <td class="num">${s.order_no}</td>
                    <td data-label="Giờ" class="num">${dui.hm(s.start_at)}–${dui.hm(s.end_at)}</td>
                    <td><div class="cell-main">${esc(s.topic_title)}</div><div class="cell-sub">${s.theme_name ? `<span class="tag">${esc(s.theme_name)}</span> ` : ""}${s.students.map((x) => esc(x.full_name)).join(", ")}</div></td>
                    <td data-label="GVHD">${esc(s.advisor_name)}</td>
                    <td data-label="Phản biện">${esc(s.reviewer_name)}</td>
                </tr>`).join("")}</tbody></table></div>`
            : '<p class="muted text-sm">Chưa xếp đồ án nào.</p>';
        return `<article class="topic-card council-card" aria-labelledby="c-${c.id}">
            <div class="topic-card-head">
                <div class="topic-card-title">
                    <h2 class="topic-title" id="c-${c.id}"><span class="mono">${esc(c.code)}</span> · ${esc(c.name)}${c.faculty ? ` <span class="badge badge-info">${esc(c.faculty.code)}</span>` : ""}</h2>
                    ${GPM.badge(GPM.COUNCIL_STATUS, c.status)}
                </div>
                <div class="topic-card-actions">${actions}</div>
            </div>
            <div class="props">
                <span class="prop">${icon("calendar")}<span class="num">${dui.when(c.start_at, c.end_at)}</span></span>
                <span class="prop"><span class="prop-label">Phòng</span> ${esc(c.room_code)}</span>
                <span class="prop"><span class="num">${c.project_count}</span> đồ án · <span class="num">${c.student_count}</span> sinh viên</span>
                ${c.approved_by_name ? `<span class="prop"><span class="prop-label">Chốt bởi</span> ${esc(c.approved_by_name)}</span>` : ""}
            </div>
            <div class="props">${dui.memberLine(c.members)}</div>
            ${sessions}
        </article>`;
    }

    /* ---------- Hành động trên một hội đồng ---------- */
    const ACTIONS = {
        approve: { title: "Chốt lịch hội đồng", msg: (c) => `Chốt ${c.code}? Sinh viên, GV hướng dẫn, GV phản biện và thành viên hội đồng nhận thông báo; giáo vụ không sửa được nữa.`, label: "Chốt lịch", call: GPM.data.councils.approve, toast: "Đã chốt lịch hội đồng" },
        reopen: { title: "Mở lại hội đồng", msg: (c) => `Mở lại ${c.code} về Nháp để giáo vụ điều chỉnh? Mọi người nhận thông báo lịch đang được điều chỉnh.`, label: "Mở lại", call: GPM.data.councils.reopen, toast: "Đã mở lại hội đồng" },
        cancel: { title: "Hủy hội đồng", msg: (c) => `Hủy ${c.code}? Các đồ án trở lại "chưa có lịch" để xếp vào hội đồng khác.${c.status === "APPROVED" ? " Mọi người nhận thông báo hủy." : ""}`, label: "Hủy hội đồng", danger: true, call: GPM.data.councils.cancel, toast: "Đã hủy hội đồng" },
    };

    async function act(kind, council) {
        if (kind === "edit") return openForm(council);
        if (kind === "scores") return dui.openScores(council.id, { onChange: () => load({ quiet: true }) });
        const cfg = ACTIONS[kind];
        const ok = await GPM.confirm({ title: cfg.title, message: cfg.msg(council), confirmLabel: cfg.label, danger: !!cfg.danger });
        if (!ok) return;
        try {
            await cfg.call(council.id);
            GPM.toast(`${cfg.toast} ${council.code}`);
        } catch (err) {
            GPM.toast(err.message, "danger", 8000);
        }
        load({ quiet: true });
    }

    panel.addEventListener("click", (e) => {
        const btn = e.target.closest("button[data-act]");
        if (!btn) return;
        const [kind, id] = btn.dataset.act.split(":");
        act(kind, data.councils.find((c) => c.id === Number(id)));
    });
    tabsBox.addEventListener("click", (e) => {
        const t = e.target.closest(".tab");
        if (t) { tab = t.dataset.tab; renderPanel(); }
    });
    tabsBox.addEventListener("keydown", (e) => {
        if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
        const i = TABS.findIndex((t) => t.key === tab);
        tab = TABS[(i + (e.key === "ArrowRight" ? 1 : TABS.length - 1)) % TABS.length].key;
        renderPanel();
        document.getElementById(`tab-${tab}`).focus();
    });

    /*
      ---------- Form tạo / sửa hội đồng (giáo vụ) ----------
      A. Chọn đồ án theo chủ đề / bộ môn / từ khóa, "Chọn tất cả đang lọc".
      B. Ô chọn giảng viên gõ để tìm; hiện rảnh / bận THEO GIỜ (thành viên: cả khung giờ hội đồng; phản biện: đúng lượt)
         và số việc trong đợt. Lịch bận lấy từ /api/councils/options (busy); giờ từng lượt xem trước như máy chủ xếp (R7).
      C. "Gợi ý": máy chủ đề xuất thành viên + phản biện, giữ người đã chọn nếu còn hợp lệ.
      Máy chủ vẫn kiểm tra đầy đủ R2–R8 khi lưu.
    */
    const pad = (n) => String(n).padStart(2, "0");
    const isoDate = (v) => { const d = GPM.toDate(v); return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`; };
    const at = (dateStr, hhmm) => new Date(`${dateStr}T${hhmm}:00`);
    const overlap = (a1, b1, a2, b2) => a1 < b2 && b1 > a2;

    /** Xếp lượt như máy chủ: liên tiếp, bỏ qua nghỉ trưa, đánh dấu lượt quá giờ kết thúc */
    function schedule(dateStr, start, end, count, minutes, lunch) {
        const out = [];
        if (!dateStr || !start || !end || !minutes) return out;
        let cur = at(dateStr, start);
        const stop = at(dateStr, end);
        const ls = at(dateStr, lunch[0]);
        const le = at(dateStr, lunch[1]);
        const step = minutes * 60000;
        for (let i = 0; i < count; i++) {
            if (cur < le && new Date(+cur + step) > ls) cur = new Date(Math.max(+cur, +le));
            const b = new Date(+cur + step);
            out.push({ a: cur, b, over: b > stop });
            cur = b;
        }
        return out;
    }

    async function openForm(council) {
        let opts;
        try {
            opts = await GPM.data.councils.options(council && council.id);
        } catch (err) {
            GPM.toast(err.message, "danger", 6000);
            return;
        }
        const win = data.period.defense;
        const limits = data.limits;
        const first = council && council.sessions[0];
        const state = {
            date: council ? isoDate(council.start_at) : (win ? isoDate(win.start_at) : ""),
            start: council ? dui.hm(council.start_at) : "08:00",
            end: council ? dui.hm(council.end_at) : "11:40",
            slot: first ? Math.round((GPM.toDate(first.end_at) - GPM.toDate(first.start_at)) / 60000) : limits.slot_minutes,
            members: council ? council.members.map((m) => ({ lecturer_id: m.lecturer_id, role: m.role }))
                : [{ lecturer_id: null, role: "CHAIR" }, { lecturer_id: null, role: "SECRETARY" }, { lecturer_id: null, role: "MEMBER" }],
            sessions: council ? council.sessions.map((s) => ({ project_id: s.project_id, reviewer_id: s.reviewer_id })) : [],
            filter: { theme: "", dept: "", q: "" },
            warnings: [],
        };
        const busy = opts.busy.map((b) => ({ ...b, a: GPM.toDate(b.start_at), b: GPM.toDate(b.end_at) }));
        const lec = (id) => opts.lecturers.find((l) => l.id === Number(id));
        const project = (id) => opts.projects.find((p) => p.id === Number(id));
        const advisorIds = () => state.sessions.map((s) => project(s.project_id)).filter(Boolean).map((p) => p.advisor_id);
        const slots = () => schedule(state.date, state.start, state.end, state.sessions.length, state.slot, limits.lunch);
        const councilWindow = () => (state.date && state.start && state.end ? { a: at(state.date, state.start), b: at(state.date, state.end) } : null);
        const busyAt = (lid, a, b) => busy.find((x) => x.lecturer_id === lid && overlap(x.a, x.b, a, b));
        const busyText = (x) => `Bận ${dui.hm(x.a)}–${dui.hm(x.b)} · ${x.code}${x.kind === "REVIEWER" ? " (phản biện)" : ""}`;

        /* ---- B: trạng thái của một giảng viên trong ô chọn ---- */
        function memberStatus(l, rowIndex) {
            if (advisorIds().includes(l.id)) return { ok: false, text: "GVHD đồ án trong hội đồng" };
            if (state.members.some((m, i) => i !== rowIndex && m.lecturer_id === l.id)) return { ok: false, text: "Đã là thành viên" };
            const w = councilWindow();
            const x = w && busyAt(l.id, w.a, w.b);
            if (x) return { ok: false, text: busyText(x) };
            return { ok: true, text: w ? `Rảnh ${state.start}–${state.end}` : "Rảnh" };
        }
        function reviewerStatus(l, i) {
            const s = state.sessions[i];
            const p = project(s.project_id);
            if (p && l.id === p.advisor_id) return { ok: false, text: "GVHD của đồ án này" };
            const slot = slots()[i];
            const x = slot && busyAt(l.id, slot.a, slot.b);
            if (x) return { ok: false, text: busyText(x) };
            const inCouncil = state.members.some((m) => m.lecturer_id === l.id);
            return { ok: true, text: slot ? `Rảnh ${dui.hm(slot.a)}–${dui.hm(slot.b)}${inCouncil ? " · thành viên HĐ" : ""}` : "Rảnh" };
        }
        const statusFor = (key, l) => (key.startsWith("m") ? memberStatus(l, Number(key.slice(2))) : reviewerStatus(l, Number(key.slice(2))));
        const valueFor = (key) => (key.startsWith("m") ? state.members[Number(key.slice(2))].lecturer_id : state.sessions[Number(key.slice(2))].reviewer_id);

        function pickerHtml(key, label) {
            const l = lec(valueFor(key));
            const st = l ? statusFor(key, l) : null;
            return `<div class="lpick" data-picker="${key}">
                <input class="input lpick-input" type="text" autocomplete="off" role="combobox" aria-expanded="false" aria-autocomplete="list"
                    aria-label="${esc(label)}" placeholder="Gõ tên giảng viên…" value="${esc(l ? l.full_name : "")}">
                ${st ? `<span class="lpick-status${st.ok ? "" : " is-bad"}">${esc(st.text)}</span>` : ""}
                <ul class="lpick-list" role="listbox" hidden></ul>
            </div>`;
        }
        function pickerItems(key, query) {
            const q = GPM.normalize(query.trim());
            const list = opts.lecturers
                .filter((l) => !q || GPM.normalize(`${l.full_name} ${l.department_name || ""} ${l.expertise || ""}`).includes(q))
                .map((l) => ({ l, st: statusFor(key, l) }))
                .sort((x, y) => (y.st.ok - x.st.ok) || (x.l.load - y.l.load) || x.l.full_name.localeCompare(y.l.full_name, "vi"));
            if (!list.length) return '<li class="lpick-empty">Không có giảng viên phù hợp</li>';
            return list.map(({ l, st }, i) => `<li role="option" class="lpick-item${st.ok ? "" : " is-disabled"}${i === 0 && st.ok ? " is-active" : ""}"
                    data-lid="${l.id}" aria-disabled="${!st.ok}">
                <span class="lpick-name">${esc(l.full_name)}${l.is_head ? ' <span class="badge badge-plain">CNBM</span>' : ""}</span>
                <span class="lpick-meta">${esc(l.department_name || "")} · ${l.load} việc trong đợt</span>
                <span class="lpick-state${st.ok ? "" : " is-bad"}">${esc(st.text)}</span>
            </li>`).join("");
        }

        /* ---- A: chọn đồ án ---- */
        function filteredProjects() {
            const chosen = state.sessions.map((s) => Number(s.project_id));
            const q = GPM.normalize(state.filter.q.trim());
            return opts.projects.filter((p) => !chosen.includes(p.id)
                && (!state.filter.theme || String(p.theme_id || "none") === state.filter.theme)
                && (!state.filter.dept || String(p.department_id) === state.filter.dept)
                && (!q || GPM.normalize(`${p.topic_title} ${p.advisor_name} ${p.students.map((x) => x.full_name).join(" ")}`).includes(q)));
        }
        function pickerProjectsHtml() {
            const chosen = state.sessions.map((s) => Number(s.project_id));
            const free = opts.projects.filter((p) => !chosen.includes(p.id));
            const count = (fn) => free.filter(fn).length;
            const list = filteredProjects();
            const room = limits.max_projects - state.sessions.length;
            return `<div class="project-filters">
                    <select class="select" data-filter="theme" aria-label="Lọc theo chủ đề">
                        <option value="">Mọi chủ đề (${free.length})</option>
                        ${opts.themes.map((t) => `<option value="${t.id}"${state.filter.theme === String(t.id) ? " selected" : ""}>${esc(t.name)}${t.faculty_code ? ` · ${esc(t.faculty_code)}` : ""} (${count((p) => p.theme_id === t.id)})</option>`).join("")}
                        ${count((p) => !p.theme_id) ? `<option value="none"${state.filter.theme === "none" ? " selected" : ""}>Chưa có chủ đề (${count((p) => !p.theme_id)})</option>` : ""}
                    </select>
                    <select class="select" data-filter="dept" aria-label="Lọc theo bộ môn">
                        <option value="">Mọi bộ môn</option>
                        ${opts.departments.map((d) => `<option value="${d.id}"${state.filter.dept === String(d.id) ? " selected" : ""}>${esc(d.name)}</option>`).join("")}
                    </select>
                    <input class="input" type="search" data-filter="q" placeholder="Tìm đề tài, sinh viên, GVHD" aria-label="Tìm đồ án" value="${esc(state.filter.q)}">
                    <button type="button" class="btn btn-sm btn-secondary" data-pick-all ${list.length && room > 0 ? "" : "disabled"}>Chọn tất cả (${Math.min(list.length, Math.max(room, 0))})</button>
                </div>
                <ul class="project-pick">${list.length ? list.map((p) => `<li><label class="project-pick-item">
                        <input type="checkbox" class="checkbox" data-pick="${p.id}" ${room > 0 ? "" : "disabled"}>
                        <span class="project-pick-main">
                            <span class="cell-main">${esc(p.topic_title)}</span>
                            <span class="cell-sub">${p.theme_name ? `<span class="tag">${esc(p.theme_name)}</span> ` : ""}${p.students.map((x) => esc(x.full_name)).join(", ")} · GVHD ${esc(p.advisor_name)} · ${esc(p.department_name)}</span>
                        </span></label></li>`).join("")
                    : `<li class="muted text-sm project-pick-empty">${free.length ? "Không có đồ án phù hợp bộ lọc." : "Không còn đồ án đủ điều kiện nào chưa có lịch."}</li>`}</ul>
                ${room <= 0 ? `<p class="hint">Đã đủ tối đa ${limits.max_projects} đồ án.</p>` : ""}`;
        }

        function sessionsHtml() {
            if (!state.sessions.length) return '<p class="muted text-sm">Chưa chọn đồ án. Tick đồ án ở danh sách trên.</p>';
            const sl = slots();
            return state.sessions.map((s, i) => {
                const p = project(s.project_id);
                if (!p) return "";
                const slot = sl[i];
                const advisorInCouncil = state.members.some((m) => m.lecturer_id === p.advisor_id);
                return `<div class="session-row">
                    <span class="session-no num">${i + 1}</span>
                    <div class="session-main">
                        <div class="cell-main">${esc(p.topic_title)}</div>
                        <div class="cell-sub"><span class="num${slot && slot.over ? " text-danger" : ""}">${slot ? `${dui.hm(slot.a)}–${dui.hm(slot.b)}${slot.over ? " (quá giờ kết thúc)" : ""}` : ""}</span>
                            · ${p.students.map((x) => esc(x.full_name)).join(", ")} · GVHD ${esc(p.advisor_name)}</div>
                        ${advisorInCouncil ? `<p class="field-error">${esc(lec(p.advisor_id).full_name)} là GVHD nên không được ngồi hội đồng này</p>` : ""}
                    </div>
                    ${pickerHtml(`r:${i}`, `GV phản biện đồ án ${i + 1}`)}
                    <div class="session-actions">
                        <button type="button" class="btn btn-ghost btn-icon" data-move="${i}:-1" aria-label="Lên trên" ${i === 0 ? "disabled" : ""}>${icon("chevronUp")}</button>
                        <button type="button" class="btn btn-ghost btn-icon" data-move="${i}:1" aria-label="Xuống dưới" ${i === state.sessions.length - 1 ? "disabled" : ""}>${icon("chevronDown")}</button>
                        <button type="button" class="btn btn-ghost btn-icon" data-remove-session="${i}" aria-label="Bỏ đồ án ${i + 1}">${icon("trash")}</button>
                    </div>
                </div>`;
            }).join("");
        }

        function membersHtml() {
            return state.members.map((m, i) => `<div class="member-row">
                <select class="select" data-member-role="${i}" aria-label="Vai trò thành viên ${i + 1}">
                    ${Object.entries(GPM.COUNCIL_ROLE).map(([k, v]) => `<option value="${k}"${m.role === k ? " selected" : ""}>${v}</option>`).join("")}
                </select>
                ${pickerHtml(`m:${i}`, `Thành viên ${i + 1}`)}
                <button type="button" class="btn btn-ghost btn-icon" data-remove-member="${i}" aria-label="Bỏ thành viên ${i + 1}" ${state.members.length <= limits.min_members ? "disabled" : ""}>${icon("trash")}</button>
            </div>`).join("") + (state.members.length < limits.max_members
                ? `<button type="button" class="btn btn-sm btn-ghost" data-add-member>${icon("plus", "icon-sm")}Thêm ủy viên</button>` : "");
        }

        const warnHtml = () => (state.warnings.length ? `<div class="callout callout-warning">${icon("alert")}<div class="callout-body">
            ${state.warnings.map((w) => `<p>${esc(w)}</p>`).join("")}</div></div>` : "");

        const close = GPM.openModal({
            title: council ? `Sửa hội đồng ${council.code}` : "Tạo hội đồng bảo vệ",
            size: "lg",
            body: `<form class="form-stack council-form" id="council-form" novalidate>
                <div class="form-grid">
                    <div class="field"><label class="label" for="cf-code">Mã hội đồng <span class="required" aria-hidden="true">*</span></label>
                        <input class="input" id="cf-code" name="code" maxlength="30" value="${esc(council ? council.code : "")}" placeholder="vd: BLOCKCHAIN01"></div>
                    <div class="field"><label class="label" for="cf-name">Tên hội đồng <span class="required" aria-hidden="true">*</span></label>
                        <input class="input" id="cf-name" name="name" maxlength="150" value="${esc(council ? council.name : "")}" placeholder="vd: Hội đồng Blockchain và ứng dụng 01"></div>
                    <div class="field"><label class="label" for="cf-room">Phòng <span class="required" aria-hidden="true">*</span></label>
                        <select class="select" id="cf-room" name="room">${opts.rooms.map((r) => `<option value="${r.id}"${council && council.room_id === r.id ? " selected" : ""}>${esc(`${r.code} — ${r.name}${r.capacity ? ` (${r.capacity} chỗ)` : ""}`)}</option>`).join("")}</select></div>
                    <div class="field"><label class="label" for="cf-date">Ngày <span class="required" aria-hidden="true">*</span></label>
                        <input class="input" type="date" id="cf-date" name="date" data-time value="${state.date}" ${win ? `min="${isoDate(win.start_at)}" max="${isoDate(win.end_at)}"` : ""}>
                        <p class="hint">Trong mốc bảo vệ ${win ? GPM.fmtRange(win.start_at, win.end_at) : ""}</p></div>
                    <div class="field"><label class="label" for="cf-start">Bắt đầu</label>
                        <input class="input" type="time" id="cf-start" name="start" data-time value="${state.start}"></div>
                    <div class="field"><label class="label" for="cf-end">Kết thúc</label>
                        <input class="input" type="time" id="cf-end" name="end" data-time value="${state.end}"></div>
                    <div class="field"><label class="label" for="cf-slot">Mỗi lượt (phút)</label>
                        <input class="input" type="number" id="cf-slot" name="slot" data-time min="20" max="90" step="5" value="${state.slot}">
                        <p class="hint">Tự xếp liên tiếp, bỏ qua nghỉ trưa ${limits.lunch[0]}–${limits.lunch[1]}</p></div>
                </div>
                <fieldset class="form-section"><legend class="form-section-title">1. Chọn đồ án (tối đa ${limits.max_projects}) — lọc theo chủ đề để gom đồ án cùng hướng</legend>
                    <div class="stack" id="cf-picker">${pickerProjectsHtml()}</div></fieldset>
                <fieldset class="form-section"><legend class="form-section-title">2. Thứ tự bảo vệ và GV phản biện</legend>
                    <div class="suggest-bar">
                        <p class="hint">GV phản biện khác GVHD; GVHD không ngồi hội đồng có đồ án mình. Bấm <strong>Gợi ý</strong> để hệ thống chọn người rảnh, cùng bộ môn, ít việc; người bạn đã chọn được giữ nếu còn hợp lệ.</p>
                        <button type="button" class="btn btn-sm" data-suggest>${icon("tick", "icon-sm")}Gợi ý thành viên &amp; phản biện</button>
                    </div>
                    <div id="cf-warn">${warnHtml()}</div>
                    <div class="stack" id="cf-sessions">${sessionsHtml()}</div></fieldset>
                <fieldset class="form-section"><legend class="form-section-title">3. Thành viên (${limits.min_members}–${limits.max_members} người: 1 Chủ tịch, 1 Thư ký, còn lại Ủy viên)</legend>
                    <div class="stack" id="cf-members">${membersHtml()}</div></fieldset>
            </form>`,
            actions: [
                { label: "Huỷ", variant: "secondary" },
                { label: council ? "Lưu thay đổi" : "Lưu nháp", onClick: () => form.requestSubmit() },
            ],
        });
        const form = document.getElementById("council-form");
        const submitBtn = document.querySelector(".modal-footer .btn:last-child");
        const boxes = { picker: document.getElementById("cf-picker"), sessions: document.getElementById("cf-sessions"),
            members: document.getElementById("cf-members"), warn: document.getElementById("cf-warn") };
        const redraw = ({ picker = true } = {}) => {
            if (picker) boxes.picker.innerHTML = pickerProjectsHtml();
            boxes.sessions.innerHTML = sessionsHtml();
            boxes.members.innerHTML = membersHtml();
            boxes.warn.innerHTML = warnHtml();
        };
        const themeName = (id) => (opts.themes.find((t) => String(t.id) === String(id)) || {}).name;
        const themeCode = (id) => (opts.themes.find((t) => String(t.id) === String(id)) || {}).code;

        function addProjects(ids) {
            const room = limits.max_projects - state.sessions.length;
            ids.slice(0, Math.max(room, 0)).forEach((id) => state.sessions.push({ project_id: id, reviewer_id: null }));
            // Gợi ý mã / tên theo chủ đề đang lọc khi giáo vụ chưa nhập
            if (state.filter.theme && state.filter.theme !== "none") {
                if (!form.elements.name.value.trim()) form.elements.name.value = `Hội đồng ${themeName(state.filter.theme)} 01`;
                if (!form.elements.code.value.trim()) form.elements.code.value = `${themeCode(state.filter.theme)}01`;
            }
            redraw();
        }

        /* ---- Ô chọn giảng viên (combobox) ---- */
        let openPicker = null;
        function showList(box) {
            const list = box.querySelector(".lpick-list");
            const input = box.querySelector(".lpick-input");
            list.innerHTML = pickerItems(box.dataset.picker, input.dataset.typed === "1" ? input.value : "");
            list.hidden = false;
            input.setAttribute("aria-expanded", "true");
            openPicker = box;
        }
        function hideList() {
            if (!openPicker) return;
            openPicker.querySelector(".lpick-list").hidden = true;
            openPicker.querySelector(".lpick-input").setAttribute("aria-expanded", "false");
            openPicker = null;
        }
        function pick(box, lid) {
            const key = box.dataset.picker;
            const i = Number(key.slice(2));
            if (key.startsWith("m")) state.members[i].lecturer_id = lid;
            else state.sessions[i].reviewer_id = lid;
            hideList();
            redraw({ picker: false });
        }
        form.addEventListener("focusin", (e) => {
            const input = e.target.closest(".lpick-input");
            if (input) { input.dataset.typed = "0"; input.select(); showList(input.closest(".lpick")); }
        });
        form.addEventListener("input", (e) => {
            const input = e.target.closest(".lpick-input");
            if (input) { input.dataset.typed = "1"; showList(input.closest(".lpick")); return; }
            if (e.target.dataset.filter === "q") {
                state.filter.q = e.target.value;
                const pos = e.target.selectionStart;
                boxes.picker.innerHTML = pickerProjectsHtml();
                const again = boxes.picker.querySelector('[data-filter="q"]');
                again.focus();
                again.setSelectionRange(pos, pos);
            }
        });
        form.addEventListener("keydown", (e) => {
            const input = e.target.closest(".lpick-input");
            if (!input || !openPicker) return;
            const items = [...openPicker.querySelectorAll(".lpick-item:not(.is-disabled)")];
            const cur = items.findIndex((x) => x.classList.contains("is-active"));
            if (e.key === "ArrowDown" || e.key === "ArrowUp") {
                e.preventDefault();
                items.forEach((x) => x.classList.remove("is-active"));
                const next = items[(cur + (e.key === "ArrowDown" ? 1 : items.length - 1)) % items.length];
                if (next) { next.classList.add("is-active"); next.scrollIntoView({ block: "nearest" }); }
            } else if (e.key === "Enter") {
                e.preventDefault();
                if (items[cur]) pick(openPicker, Number(items[cur].dataset.lid));
            } else if (e.key === "Escape") {
                e.stopPropagation();
                hideList();
            }
        });
        form.addEventListener("mousedown", (e) => {
            const item = e.target.closest(".lpick-item");
            if (!item) return;
            e.preventDefault();
            if (!item.classList.contains("is-disabled")) pick(item.closest(".lpick"), Number(item.dataset.lid));
        });
        form.addEventListener("focusout", (e) => {
            if (openPicker && !openPicker.contains(e.relatedTarget)) {
                const box = openPicker;
                hideList();
                // Gõ dở rồi bỏ đi: trả lại tên đang chọn
                const l = lec(valueFor(box.dataset.picker));
                box.querySelector(".lpick-input").value = l ? l.full_name : "";
            }
        });

        form.addEventListener("change", (e) => {
            const t = e.target;
            if (t.dataset.memberRole !== undefined) state.members[Number(t.dataset.memberRole)].role = t.value;
            else if (t.dataset.pick !== undefined && t.checked) addProjects([Number(t.dataset.pick)]);
            else if (t.dataset.filter === "theme" || t.dataset.filter === "dept") { state.filter[t.dataset.filter] = t.value; boxes.picker.innerHTML = pickerProjectsHtml(); }
            else if (t.dataset.time !== undefined) {
                state.date = form.elements.date.value; state.start = form.elements.start.value;
                state.end = form.elements.end.value; state.slot = Number(form.elements.slot.value) || state.slot;
                redraw({ picker: false });
            }
        });
        form.addEventListener("click", async (e) => {
            const b = e.target.closest("button");
            if (!b) return;
            if (b.dataset.addMember !== undefined) { state.members.push({ lecturer_id: null, role: "MEMBER" }); redraw({ picker: false }); }
            else if (b.dataset.removeMember !== undefined) { state.members.splice(Number(b.dataset.removeMember), 1); redraw({ picker: false }); }
            else if (b.dataset.removeSession !== undefined) { state.sessions.splice(Number(b.dataset.removeSession), 1); redraw(); }
            else if (b.dataset.pickAll !== undefined) addProjects(filteredProjects().map((p) => p.id));
            else if (b.dataset.move) {
                const [i, d] = b.dataset.move.split(":").map(Number);
                [state.sessions[i], state.sessions[i + d]] = [state.sessions[i + d], state.sessions[i]];
                redraw({ picker: false });
            } else if (b.dataset.suggest !== undefined) {
                if (!state.sessions.length) { GPM.formError(form, "Chọn đồ án trước khi bấm Gợi ý"); return; }
                GPM.clearErrors(form);
                GPM.busy(b, true);
                try {
                    const res = await GPM.data.councils.suggest({
                        council_id: council ? council.id : null, date: state.date, start_time: state.start, end_time: state.end,
                        slot_minutes: state.slot, member_count: Math.max(limits.min_members, state.members.length),
                        project_ids: state.sessions.map((s) => s.project_id),
                        keep_members: state.members.filter((m) => m.lecturer_id).map((m) => ({ lecturer_id: m.lecturer_id, role: m.role })),
                        keep_reviewers: state.sessions.filter((s) => s.reviewer_id).map((s) => ({ project_id: s.project_id, reviewer_id: s.reviewer_id })),
                    });
                    state.members = res.members.map((m) => ({ lecturer_id: m.lecturer_id, role: m.role }));
                    while (state.members.length < limits.min_members) state.members.push({ lecturer_id: null, role: "MEMBER" });
                    res.sessions.forEach((s, i) => { state.sessions[i].reviewer_id = s.reviewer_id; });
                    state.warnings = res.warnings;
                    redraw({ picker: false });
                    GPM.toast(res.warnings.length ? "Đã gợi ý một phần, xem cảnh báo" : "Đã gợi ý. Kiểm tra lại trước khi lưu", res.warnings.length ? "info" : "success");
                } catch (err) {
                    GPM.formError(form, err.message);
                } finally {
                    GPM.busy(b, false);
                }
            }
        });

        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            GPM.clearErrors(form);
            const el = form.elements;
            const required = [[el.code, "Nhập mã hội đồng"], [el.name, "Nhập tên hội đồng"], [el.date, "Chọn ngày"]];
            const missing = required.find(([input]) => !input.value.trim());
            if (missing) { GPM.setFieldError(missing[0], missing[1]); missing[0].focus(); return; }
            if (state.members.some((m) => !m.lecturer_id)) { GPM.formError(form, "Chọn đủ giảng viên cho mọi thành viên (hoặc bấm Gợi ý)"); return; }
            if (state.sessions.some((s) => !s.reviewer_id)) { GPM.formError(form, "Chọn GV phản biện cho mọi đồ án (hoặc bấm Gợi ý)"); return; }
            GPM.busy(submitBtn, true);
            try {
                const saved = await GPM.data.councils.save(council && council.id, {
                    code: el.code.value, name: el.name.value, room_id: Number(el.room.value), date: state.date,
                    start_time: state.start, end_time: state.end, slot_minutes: state.slot,
                    members: state.members.map((m) => ({ lecturer_id: Number(m.lecturer_id), role: m.role })),
                    sessions: state.sessions.map((s) => ({ project_id: Number(s.project_id), reviewer_id: Number(s.reviewer_id) })),
                });
                close();
                GPM.toast(council ? `Đã lưu hội đồng ${saved.code}` : `Đã tạo hội đồng ${saved.code} (Nháp). Chủ nhiệm khoa sẽ chốt.`);
                tab = "DRAFT";
                load({ quiet: true });
            } catch (err) {
                GPM.busy(submitBtn, false);
                GPM.formError(form, err.message);
                form.closest(".modal-body").scrollTop = 0;
            }
        });
    }

    load();
})();
