/*
  S3.2 — Danh sách đề tài đã duyệt của đợt hiện tại, nhóm theo giảng viên.
  Sinh viên chọn đề tài vào khung "Nguyện vọng của bạn" (bản nháp lưu trên trình duyệt, GPM.prefDraft),
  rồi sang trang Đăng ký nguyện vọng để xem lại, ghi chú và GỬI. Giảng viên chỉ thấy nguyện vọng đã gửi.
*/
(function () {
    const me = GPM.mountShell({ active: "topics", title: "Danh sách đề tài" });
    if (!me) return;
    const { esc, icon } = GPM;
    const ui = GPM.topicUI;
    const D = GPM.prefDraft;
    const isStudent = GPM.hasRole(me, "STUDENT");

    const listBox = document.getElementById("list");
    const panelBox = document.getElementById("pref-panel");
    const toolbar = document.getElementById("toolbar");
    const qInput = document.getElementById("q");
    const summary = document.getElementById("summary");

    let data = null;
    const filters = {};
    let query = "";

    // Chỉ dùng cho sinh viên
    let reg = null;          // GET /api/registrations/me
    let submitted = [];      // nguyện vọng đã gửi, đang chờ duyệt
    let draft = [];          // bản nháp đang soạn
    let rejected = new Set();

    async function load() {
        listBox.innerHTML = ui.loading(6);
        try {
            [data, reg] = await Promise.all([
                GPM.data.topics.catalog(),
                isStudent ? GPM.data.registrations.mine() : Promise.resolve(null),
            ]);
        } catch (err) {
            listBox.innerHTML = ui.errorBox(err);
            return;
        }
        const { period } = data;
        document.getElementById("subtitle").textContent = isStudent
            ? `${period.name}. Thêm tối đa 3 đề tài vào nguyện vọng, sắp xếp thứ tự rồi gửi cho giảng viên.`
            : `${period.name} (${period.semester_name}). Đề tài đã được bộ môn duyệt, nhóm theo giảng viên hướng dẫn.`;
        document.getElementById("window").innerHTML = ui.windowCallout(period.registration, {
            name: "đăng ký đề tài",
            open: isStudent ? "Đang mở đăng ký nguyện vọng." : "Sinh viên đang đăng ký nguyện vọng.",
            upcoming: "Chưa tới thời gian đăng ký.",
            closed: "Đã hết thời gian đăng ký.",
        });
        if (isStudent) {
            submitted = D.submitted(reg.registrations);
            rejected = new Set(reg.registrations.filter((r) => r.status === "REJECTED").map((r) => r.topic_id));
            // Không sửa được nữa (đã được nhận / hết hạn): bỏ bản nháp cũ, chỉ hiện bản đã gửi
            if (!reg.can_edit) D.clear(me.email, period.id);
            draft = reg.can_edit ? D.current(me.email, period.id, submitted) : submitted;
            document.body.classList.add("has-pref-panel");
            panelBox.hidden = false;
        }
        setupFilters();
        toolbar.hidden = false;
        render();
    }

    function setupFilters() {
        const depts = [...new Map(data.topics.map((t) => [t.department_id, t.department_name])).entries()];
        const themes = [...new Map(data.topics.filter((t) => t.theme_id).map((t) => [String(t.theme_id), t.theme_name])).entries()]
            .sort((a, b) => a[1].localeCompare(b[1], "vi"));
        const lects = [...new Map(data.topics.map((t) => [String(t.lecturer.id), t.lecturer.full_name])).entries()]
            .sort((a, b) => a[1].localeCompare(b[1], "vi"));
        const defs = [
            { key: "theme", label: "Chủ đề", options: themes.map(([v, l]) => ({ value: v, label: l })) },
            { key: "dept", label: "Bộ môn", options: depts.map(([v, l]) => ({ value: String(v), label: l })) },
            { key: "lecturer", label: "Giảng viên", options: lects.map(([v, l]) => ({ value: v, label: l })) },
            { key: "slots", label: "Tình trạng", options: [{ value: "open", label: "Còn chỗ" }, { value: "full", label: "Đã đủ" }] },
        ];
        if (isStudent) defs.push({ key: "mine", label: "Nguyện vọng", options: [{ value: "yes", label: "Đề tài tôi đã chọn" }] });
        GPM.mountFilters(document.getElementById("filters"), { filters: defs, state: filters, onChange: render });
        qInput.addEventListener("input", () => { query = qInput.value; render(); });
    }

    const draftIndex = (id) => draft.findIndex((p) => p.topic_id === id);
    const isDirty = () => !D.same(draft, submitted);
    const topicById = (id) => data.topics.find((t) => t.id === id);

    /* Lọc theo bộ lọc + từ khoá; có từ khoá thì gắn điểm liên quan (t._score) để sắp xếp */
    function visibleTopics(m) {
        return data.topics.filter((t) => {
            if (filters.theme && String(t.theme_id) !== filters.theme) return false;
            if (filters.dept && String(t.department_id) !== filters.dept) return false;
            if (filters.lecturer && String(t.lecturer.id) !== filters.lecturer) return false;
            if (filters.slots === "open" && t.is_full) return false;
            if (filters.slots === "full" && !t.is_full) return false;
            if (filters.mine && !t.my_registration && draftIndex(t.id) < 0) return false;
            t._score = m ? m.score(t) : 0;
            return !m || t._score > 0;
        });
    }

    /* ---------- Nút ở từng đề tài (sinh viên) ---------- */
    function studentSide(t) {
        const mine = t.my_registration;
        if (mine && mine.status === "APPROVED") return '<span class="badge badge-success">Bạn được nhận</span>';
        if (!reg.can_edit) {
            return mine ? `<span class="badge badge-info">NV${mine.preference_rank} · đã gửi</span>` : "";
        }
        const i = draftIndex(t.id);
        if (i >= 0) {
            return `<span class="badge badge-info">NV${i + 1}</span>
                <button type="button" class="btn btn-sm btn-ghost" data-draft-remove="${t.id}" aria-label="Bỏ đề tài khỏi nguyện vọng ${i + 1}">Bỏ</button>`;
        }
        if (rejected.has(t.id)) return '<span class="text-sm muted">Giảng viên đã từ chối</span>';
        if (t.is_full) return "";
        if (draft.length >= D.MAX) return `<button type="button" class="btn btn-sm btn-secondary" disabled title="Bỏ bớt một nguyện vọng để chọn đề tài khác">Đã đủ ${D.MAX} nguyện vọng</button>`;
        return `<button type="button" class="btn btn-sm btn-secondary" data-draft-add="${t.id}">${icon("plus", "icon-sm")}Thêm vào NV${draft.length + 1}</button>`;
    }

    function topicHtml(t, tokens) {
        return `<article class="topic-item${t.is_full ? " is-full" : ""}${isStudent && draftIndex(t.id) >= 0 ? " is-picked" : ""}" aria-labelledby="t-${t.id}">
            <div>
                <h3 class="topic-title" id="t-${t.id}">${ui.highlight(t.title, tokens)}</h3>
                ${ui.description(t.description, t.id)}
                <div class="props">
                    ${t.theme_name ? `<span class="tag">${esc(t.theme_name)}</span>` : ""}
                    ${t.required_skills ? `<span class="prop">${icon("listChecks")}<span class="prop-label">Kỹ năng</span> ${ui.highlight(t.required_skills, tokens)}</span>` : ""}
                    ${t.pending_count ? `<span class="prop"><span class="prop-label">Đang chờ duyệt</span> <span class="num">${t.pending_count}</span> nguyện vọng</span>` : ""}
                </div>
            </div>
            <div class="topic-side">
                <span>${ui.slots(t)}</span>
                ${isStudent ? `<span class="topic-actions">${studentSide(t)}</span>` : ""}
            </div>
        </article>`;
    }

    /* ---------- Khung "Nguyện vọng của bạn" ---------- */
    function renderPanel() {
        if (!isStudent) return;
        const regPage = GPM.pageHref("registration");
        if (reg.accepted) {
            panelBox.innerHTML = `<div class="pref-panel-head"><h2>Nguyện vọng của bạn</h2><span class="badge badge-success">Đã được nhận</span></div>
                <p class="text-sm">Bạn đã được nhận vào <strong>${esc(reg.accepted.topic_title)}</strong> (${esc(reg.accepted.advisor_name)}).</p>
                <a class="btn btn-secondary btn-block" href="${regPage}">Xem chi tiết</a>`;
            return;
        }
        const dirty = reg.can_edit && isDirty();
        const status = !draft.length ? "" : dirty
            ? '<span class="badge badge-warning">Chưa gửi</span>'
            : '<span class="badge badge-success">Đã gửi</span>';
        const rows = [];
        for (let i = 0; i < D.MAX; i += 1) {
            const p = draft[i];
            if (!p) {
                rows.push(`<li class="pp-row is-empty"><span class="nv-badge">NV${i + 1}</span><span class="pp-empty">${reg.can_edit ? "Chọn ở danh sách" : "—"}</span></li>`);
                continue;
            }
            const t = topicById(p.topic_id);
            rows.push(`<li class="pp-row">
                <span class="nv-badge${i === 0 ? " is-first" : ""}">NV${i + 1}</span>
                <span class="pp-main"><span class="pp-title">${t ? esc(t.title) : "Đề tài không còn trong danh sách"}</span>
                    ${t ? `<span class="pp-meta">${esc(t.lecturer.full_name)}</span>` : ""}</span>
                ${reg.can_edit ? `<span class="pp-actions">
                    <button type="button" class="btn btn-ghost btn-icon" data-draft-move="${i}:-1" aria-label="Đưa NV${i + 1} lên" ${i === 0 ? "disabled" : ""}>${icon("chevronUp", "icon-sm")}</button>
                    <button type="button" class="btn btn-ghost btn-icon" data-draft-move="${i}:1" aria-label="Đưa NV${i + 1} xuống" ${i === draft.length - 1 ? "disabled" : ""}>${icon("chevronDown", "icon-sm")}</button>
                    <button type="button" class="btn btn-ghost btn-icon" data-draft-remove="${p.topic_id}" aria-label="Bỏ NV${i + 1}">${icon("x", "icon-sm")}</button>
                </span>` : ""}
            </li>`);
        }
        let foot;
        if (!reg.can_edit) {
            foot = `<p class="hint">${esc(reg.blocked_reason || "")}</p><a class="btn btn-secondary btn-block" href="${regPage}">Xem kết quả</a>`;
        } else if (dirty) {
            foot = `<p class="hint pp-warn">Giảng viên chỉ thấy nguyện vọng sau khi bạn bấm <strong>Gửi</strong>. Ở bước tiếp theo, bạn có thể ghi chú / đề xuất ý tưởng cho từng giảng viên.</p>
                <a class="btn btn-block" href="${GPM.pageHref("registration", "gui")}">Xem lại &amp; gửi${draft.length ? ` (${draft.length})` : ""}</a>`;
        } else if (draft.length) {
            foot = `<p class="hint">Đã gửi cho giảng viên. Đổi thứ tự hoặc thêm bớt rồi gửi lại nếu muốn.</p>
                <a class="btn btn-secondary btn-block" href="${regPage}">Xem kết quả</a>`;
        } else {
            foot = `<p class="hint">Bấm <strong>Thêm vào NV</strong> ở đề tài bạn muốn, tối đa ${D.MAX} đề tài.</p>`;
        }
        // Màn hẹp: khung nằm dính đáy màn hình, chỉ hiện một dòng tóm tắt + nút
        const compact = draft.length
            ? draft.map((p, i) => `NV${i + 1}: ${(topicById(p.topic_id) || { title: "?" }).title}`).join(" · ")
            : "Chưa chọn đề tài nào";
        panelBox.innerHTML = `<div class="pref-panel-head"><h2>Nguyện vọng của bạn</h2>${status}</div>
            <p class="pp-compact text-sm">${esc(compact)}</p>
            <ol class="pp-list">${rows.join("")}</ol>
            ${foot}`;
    }

    /* ---------- Thao tác với bản nháp ---------- */
    function persist(message) {
        D.save(me.email, data.period.id, draft, submitted);
        render();
        if (message) GPM.toast(message, "info");
    }

    function onAction(e) {
        const btn = e.target.closest("[data-draft-add], [data-draft-remove], [data-draft-move]");
        if (!btn || !isStudent || !reg.can_edit) return;
        if (btn.dataset.draftAdd) {
            const id = Number(btn.dataset.draftAdd);
            if (draft.length >= D.MAX || draftIndex(id) >= 0) return;
            draft.push({ topic_id: id, message: "" });
            persist(`Đã thêm vào NV${draft.length} (chưa gửi)`);
            document.querySelector(`[data-draft-remove="${id}"]`)?.focus();
        } else if (btn.dataset.draftRemove) {
            const id = Number(btn.dataset.draftRemove);
            draft = draft.filter((p) => p.topic_id !== id);
            persist("Đã bỏ khỏi nguyện vọng (chưa gửi)");
            (document.querySelector(`[data-draft-add="${id}"]`) || qInput).focus();
        } else if (btn.dataset.draftMove) {
            const [i, d] = btn.dataset.draftMove.split(":").map(Number);
            [draft[i], draft[i + d]] = [draft[i + d], draft[i]];
            persist();
            const again = panelBox.querySelector(`[data-draft-move="${i + d}:${d}"]`);
            (again && !again.disabled ? again : panelBox.querySelector(`[data-draft-move="${i + d}:${-d}"]`))?.focus();
        }
    }
    listBox.addEventListener("click", onAction);
    panelBox.addEventListener("click", onAction);

    /* ---------- Vẽ danh sách ---------- */
    function render() {
        renderPanel();
        const m = ui.matcher(query);
        const tokens = m ? m.tokens : [];
        const topics = visibleTopics(m);
        const groups = new Map();
        topics.forEach((t) => {
            if (!groups.has(t.lecturer.id)) groups.set(t.lecturer.id, { lecturer: t.lecturer, dept: t.department_name, topics: [], best: 0 });
            const g = groups.get(t.lecturer.id);
            g.topics.push(t);
            g.best = Math.max(g.best, t._score);
        });
        const ordered = [...groups.values()];
        if (m) {
            // Có từ khoá: giảng viên có đề tài khớp nhất lên đầu, trong nhóm đề tài khớp nhất lên đầu.
            // sort() giữ nguyên thứ tự gốc (A→Z) khi bằng điểm.
            ordered.sort((a, b) => b.best - a.best);
            ordered.forEach((g) => g.topics.sort((a, b) => b._score - a._score));
        }
        const open = topics.filter((t) => !t.is_full).length;
        summary.textContent = `${m ? `Kết quả cho “${query.trim()}”: ` : ""}${topics.length} đề tài · ${groups.size} giảng viên · ${open} còn chỗ`;

        if (!data.topics.length) {
            listBox.innerHTML = `<section class="empty">${icon("book")}<h3>Chưa có đề tài nào được duyệt</h3>
                <p>Đề tài sẽ hiện ở đây sau khi Chủ nhiệm bộ môn duyệt.</p></section>`;
            return;
        }
        if (!topics.length) {
            listBox.innerHTML = `<section class="empty">${icon("search")}<h3>Không có đề tài phù hợp</h3>
                <p>Thử bỏ bớt bộ lọc hoặc đổi từ khoá.</p></section>`;
            return;
        }
        listBox.innerHTML = ordered.map((g) => `<section class="lect-group" aria-labelledby="l-${g.lecturer.id}">
            <div class="lect-head">
                <div>
                    <h2 class="lect-name" id="l-${g.lecturer.id}">${ui.highlight(ui.lecturerName(g.lecturer), tokens)}</h2>
                    <p class="lect-meta">${[g.dept, g.lecturer.expertise].filter(Boolean).map(esc).join(" · ")}</p>
                </div>
                <a class="link text-sm" href="mailto:${esc(g.lecturer.email)}">${esc(g.lecturer.email)}</a>
            </div>
            ${g.topics.map((t) => topicHtml(t, tokens)).join("")}
        </section>`).join("");
        ui.bindExpanders(listBox);
    }

    load();
})();
