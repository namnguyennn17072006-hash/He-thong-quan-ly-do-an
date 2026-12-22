/* S3.1 — Giảng viên đề xuất, sửa, xoá đề tài của mình */
(function () {
    const me = GPM.mountShell({ active: "myTopics", title: "Đề tài của tôi" });
    if (!me) return;
    const { esc, icon } = GPM;
    const ui = GPM.topicUI;

    const listBox = document.getElementById("list");
    const createBtn = document.getElementById("create-btn");
    let data = null;

    // Thứ tự hiển thị: việc cần làm (sửa theo yêu cầu) lên đầu
    const ORDER = { REVISION_REQUESTED: 0, PENDING_APPROVAL: 1, APPROVED: 2, REJECTED: 3, CLOSED: 4 };

    const isOpen = (w) => !!w && w.state === "open";

    /* Giống quy tắc backend: chờ duyệt sửa trong mốc đề xuất; cần chỉnh sửa thì sửa được tới hết mốc đăng ký */
    function canEdit(t) {
        const { proposal, registration } = data.period;
        if (t.status === "PENDING_APPROVAL") return isOpen(proposal);
        if (t.status === "REVISION_REQUESTED") return isOpen(proposal) || !registration || registration.state !== "closed";
        return false;
    }

    const canDelete = (t) => ["PENDING_APPROVAL", "REVISION_REQUESTED", "REJECTED"].includes(t.status) && !t.pending_count && !t.approved_count;

    async function load() {
        listBox.innerHTML = ui.loading(5);
        try {
            data = await GPM.data.topics.mine();
        } catch (err) {
            listBox.innerHTML = ui.errorBox(err);
            return;
        }
        render();
    }

    function render() {
        const { period, topics } = data;
        document.getElementById("subtitle").textContent =
            `${period.name}. Đề tài được Chủ nhiệm bộ môn duyệt thì sinh viên mới thấy và đăng ký được.`;
        document.getElementById("window").innerHTML = ui.windowCallout(period.proposal, {
            name: "đề xuất đề tài",
            open: "Đang mở đề xuất đề tài.",
            upcoming: "Chưa tới thời gian đề xuất đề tài.",
            closed: "Đã hết thời gian đề xuất đề tài mới. Đề tài bị yêu cầu chỉnh sửa vẫn sửa và gửi lại được đến hết đợt đăng ký.",
        });
        createBtn.hidden = false;
        createBtn.disabled = !isOpen(period.proposal);
        createBtn.title = createBtn.disabled ? "Ngoài thời gian đề xuất đề tài" : "";

        const count = (s) => topics.filter((t) => t.status === s).length;
        const taken = topics.reduce((n, t) => n + t.approved_count, 0);
        const seats = topics.filter((t) => t.status === "APPROVED").reduce((n, t) => n + t.max_students, 0);
        document.getElementById("props").innerHTML = `
            <span class="prop"><span class="num">${topics.length}</span> đề tài</span>
            <span class="prop"><span class="prop-label">Đã duyệt</span> <span class="num">${count("APPROVED")}</span></span>
            <span class="prop"><span class="prop-label">Chờ duyệt</span> <span class="num">${count("PENDING_APPROVAL")}</span></span>
            ${count("REVISION_REQUESTED") ? `<span class="prop"><span class="prop-label">Cần chỉnh sửa</span> <span class="num">${count("REVISION_REQUESTED")}</span></span>` : ""}
            <span class="prop">${icon("users")}<span class="prop-label">Đã nhận</span> <span class="num">${taken} / ${seats}</span> sinh viên</span>`;

        if (!topics.length) {
            listBox.innerHTML = `<section class="empty">${icon("book")}<h3>Bạn chưa đề xuất đề tài nào trong đợt này</h3>
                <p>${isOpen(period.proposal) ? "Bấm Đề xuất đề tài để gửi đề tài đầu tiên lên bộ môn." : "Đề tài mới chỉ gửi được trong mốc đề xuất đề tài."}</p></section>`;
            return;
        }
        const sorted = [...topics].sort((a, b) => (ORDER[a.status] - ORDER[b.status]) || a.title.localeCompare(b.title, "vi"));
        listBox.innerHTML = sorted.map(cardHtml).join("");
        ui.bindExpanders(listBox);
    }

    function cardHtml(t) {
        const last = t.reviews[0];
        const flagged = (t.status === "REVISION_REQUESTED" || t.status === "REJECTED") && last && last.note;
        const actions = [
            canEdit(t) ? `<button type="button" class="btn btn-sm ${t.status === "REVISION_REQUESTED" ? "" : "btn-ghost"}" data-edit="${t.id}">${icon("pencil", "icon-sm")}${t.status === "REVISION_REQUESTED" ? "Sửa và gửi lại" : "Sửa"}</button>` : "",
            canDelete(t) ? `<button type="button" class="btn btn-sm btn-ghost" data-delete="${t.id}">${icon("trash", "icon-sm")}Xoá</button>` : "",
        ].join("");
        return `<article class="topic-card" aria-labelledby="mt-${t.id}">
            <div class="topic-card-head">
                <div class="topic-card-title">
                    <h2 class="topic-title" id="mt-${t.id}">${esc(t.title)}</h2>
                    ${GPM.badge(GPM.TOPIC_STATUS, t.status)}
                </div>
                ${actions ? `<div class="topic-card-actions">${actions}</div>` : ""}
            </div>
            <div class="props">
                ${t.theme_name ? `<span class="tag">${esc(t.theme_name)}</span>` : '<span class="badge badge-warning">Chưa chọn chủ đề</span>'}
                <span class="prop"><span class="prop-label">Tối đa</span> <span class="num">${t.max_students}</span> sinh viên</span>
                ${t.status === "APPROVED" ? `<span class="prop">${ui.slots(t)}</span>` : ""}
                ${t.pending_count ? `<a class="prop link" href="${GPM.pageHref("reviewRegistrations")}"><span class="num">${t.pending_count}</span> nguyện vọng chờ bạn duyệt</a>` : ""}
                ${t.required_skills ? `<span class="prop"><span class="prop-label">Kỹ năng</span> ${esc(t.required_skills)}</span>` : ""}
                <span class="prop"><span class="prop-label">Cập nhật</span> <span class="num">${GPM.fmtDateTime(t.updated_at)}</span></span>
            </div>
            ${flagged ? `<div class="callout ${t.status === "REJECTED" ? "callout-danger" : "callout-info"}">${icon(t.status === "REJECTED" ? "ban" : "info")}<div class="callout-body">
                <p><strong>${t.status === "REJECTED" ? "Lý do từ chối" : "Bộ môn yêu cầu chỉnh sửa"}:</strong> ${esc(last.note)}</p>
                <p class="text-sm muted">${esc(last.reviewer_name)} · ${GPM.fmtDateTime(last.created_at)}</p></div></div>` : ""}
            ${ui.description(t.description, `m${t.id}`)}
            ${t.students.length ? `<p class="text-sm topic-students"><span class="muted">Sinh viên đã nhận:</span> ${t.students.map(esc).join(", ")}</p>` : ""}
            ${t.reviews.length ? `<details><summary>Lịch sử duyệt (${t.reviews.length})</summary>${ui.reviewList(t.reviews)}</details>` : ""}
        </article>`;
    }

    /* ---------- Form đề xuất / sửa ---------- */
    /*
      Ba trường hợp, mỗi trường hợp một nút:
      - Đề xuất mới:      "Gửi đề tài"        -> Chờ duyệt, báo CNBM
      - Sửa khi chờ duyệt: "Lưu thay đổi"      -> vẫn Chờ duyệt (CNBM chưa xét nên không báo lại)
      - Sửa khi bị yêu cầu: "Lưu và gửi lại"   -> về Chờ duyệt, báo CNBM
    */
    const MODES = {
        create: { title: "Đề xuất đề tài", button: "Gửi đề tài", toast: "Đã gửi đề tài lên bộ môn",
            hint: "Sau khi gửi, đề tài ở trạng thái <strong>Chờ duyệt</strong> và Chủ nhiệm bộ môn nhận được thông báo." },
        pending: { title: "Sửa đề tài", button: "Lưu thay đổi", toast: "Đã lưu thay đổi",
            hint: "Đề tài vẫn ở trạng thái <strong>Chờ duyệt</strong>; bộ môn sẽ xét bản mới nhất." },
        revision: { title: "Sửa và gửi lại đề tài", button: "Lưu và gửi lại", toast: "Đã gửi lại để bộ môn duyệt",
            hint: "Sau khi lưu, đề tài quay về <strong>Chờ duyệt</strong> và Chủ nhiệm bộ môn nhận được thông báo." },
    };

    async function openForm(topic) {
        let themes;
        try { themes = await GPM.data.topics.themes(); } catch (err) { GPM.toast(err.message, "danger", 6000); return; }
        if (!themes.length) {
            GPM.toast("Chưa có chủ đề đang hoạt động thuộc khoa nào. Vui lòng liên hệ Giáo vụ.", "danger", 6000);
            return;
        }
        const editing = !!topic;
        const mode = MODES[!editing ? "create" : topic.status === "REVISION_REQUESTED" ? "revision" : "pending"];
        const v = (k, d = "") => esc(editing ? topic[k] ?? d : d);
        const max = editing ? topic.max_students : 2;
        const close = GPM.openModal({
            title: mode.title,
            size: "lg",
            body: `<form class="form-stack" id="topic-form" novalidate>
                ${editing && topic.status === "REVISION_REQUESTED" && topic.reviews[0]
                    ? `<div class="callout callout-info">${icon("info")}<div class="callout-body"><p><strong>Yêu cầu của bộ môn:</strong> ${esc(topic.reviews[0].note || "")}</p></div></div>` : ""}
                <div class="field">
                    <label class="label" for="f-title">Tên đề tài <span class="required" aria-hidden="true">*</span></label>
                    <input class="input" id="f-title" name="title" maxlength="255" value="${v("title")}" placeholder="Ví dụ: Nhận dạng ngôn ngữ cử chỉ hỗ trợ người khiếm thính">
                </div>
                <div class="field">
                    <label class="label" for="f-desc">Mô tả <span class="required" aria-hidden="true">*</span></label>
                    <textarea class="textarea" id="f-desc" name="description" rows="6" maxlength="5000" data-count="f-desc-count"
                        placeholder="Mục tiêu, nội dung công việc chính, kết quả mong đợi">${v("description")}</textarea>
                    <div class="field-foot"><p class="hint">Ít nhất 20 ký tự. Sinh viên đọc mô tả này để chọn đề tài.</p><span class="counter" id="f-desc-count"></span></div>
                </div>
                <div class="field">
                    <label class="label" for="f-theme">Chủ đề <span class="required" aria-hidden="true">*</span></label>
                    <select class="select" id="f-theme" name="theme_id" required>
                        <option value="">Chọn chủ đề…</option>
                        ${themes.map((th) => `<option value="${th.id}"${editing && topic.theme_id === th.id ? " selected" : ""}>${esc(th.name)} · ${esc(th.faculty_code)}</option>`).join("")}
                    </select>
                    <p class="hint">${editing && !themes.some(th => th.id === topic.theme_id)
                        ? "Đề tài chưa có chủ đề hợp lệ. Hãy chọn lại trước khi gửi."
                        : "Chủ đề xác định khoa phụ trách hội đồng bảo vệ."}</p>
                </div>
                <div class="form-grid">
                    <div class="field">
                        <label class="label" for="f-skills">Yêu cầu kỹ năng</label>
                        <input class="input" id="f-skills" name="required_skills" maxlength="500" value="${v("required_skills")}" placeholder="Python, PyTorch, xử lý ảnh">
                    </div>
                    <div class="field">
                        <label class="label" for="f-max">Số sinh viên tối đa <span class="required" aria-hidden="true">*</span></label>
                        <select class="select" id="f-max" name="max_students">
                            ${[1, 2, 3, 4, 5].map((n) => `<option value="${n}"${n === max ? " selected" : ""}>${n} sinh viên</option>`).join("")}
                        </select>
                    </div>
                </div>
                <p class="hint">${mode.hint}</p>
            </form>`,
            actions: [
                { label: "Huỷ", variant: "secondary" },
                { label: mode.button, onClick: () => form.requestSubmit() },
            ],
        });

        const form = document.getElementById("topic-form");
        const submitBtn = document.querySelector(".modal-footer .btn:last-child");
        ui.bindCounters(form);
        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            GPM.clearErrors(form);
            let first = null;
            const bad = (el, msg) => { GPM.setFieldError(el, msg); first = first || el; };
            // form.elements.x thay vì form.x: form.title trùng thuộc tính title có sẵn của phần tử
            const f = form.elements;
            const title = f.title.value.trim();
            const description = f.description.value.trim();
            if (title.length < 5) bad(f.title, "Tên đề tài cần ít nhất 5 ký tự");
            if (description.length < 20) bad(f.description, "Mô tả cần ít nhất 20 ký tự: nêu mục tiêu và nội dung chính");
            if (!f.theme_id.value) bad(f.theme_id, "Chọn chủ đề của đề tài");
            if (first) { first.focus(); return; }
            GPM.busy(submitBtn, true);
            try {
                await GPM.data.topics.save(editing ? topic.id : null, {
                    title, description, theme_id: Number(f.theme_id.value),
                    required_skills: f.required_skills.value.trim() || null,
                    max_students: Number(f.max_students.value),
                });
                close();
                GPM.toast(mode.toast);
                load();
            } catch (err) {
                GPM.busy(submitBtn, false);
                GPM.formError(form, err.message);
            }
        });
    }

    async function remove(topic) {
        const ok = await GPM.confirm({
            title: "Xoá đề tài?",
            message: `Xoá "${topic.title}" cùng lịch sử duyệt. Không khôi phục được.`,
            confirmLabel: "Xoá đề tài",
            danger: true,
        });
        if (!ok) return;
        try {
            await GPM.data.topics.remove(topic.id);
            GPM.toast("Đã xoá đề tài");
            load();
        } catch (err) {
            GPM.toast(err.message, "danger", 6000);
        }
    }

    createBtn.addEventListener("click", () => openForm(null));
    listBox.addEventListener("click", (e) => {
        const btn = e.target.closest("button[data-edit], button[data-delete]");
        if (!btn) return;
        const id = Number(btn.dataset.edit || btn.dataset.delete);
        const topic = data.topics.find((t) => t.id === id);
        if (btn.dataset.edit) openForm(topic);
        else remove(topic);
    });

    load();
})();
