/* S3.1 — Chủ nhiệm bộ môn duyệt đề tài của bộ môn */
(function () {
    const me = GPM.mountShell({ active: "topicReview", title: "Duyệt đề tài" });
    if (!me) return;
    const { esc, icon } = GPM;
    const ui = GPM.topicUI;

    const TABS = [
        { key: "PENDING_APPROVAL", label: "Chờ duyệt" },
        { key: "REVISION_REQUESTED", label: "Cần chỉnh sửa" },
        { key: "APPROVED", label: "Đã duyệt" },
        { key: "REJECTED", label: "Từ chối" },
    ];
    const DECISIONS = {
        APPROVED: { title: "Duyệt đề tài", button: "Duyệt", variant: "", needNote: false, toast: "Đã duyệt đề tài" },
        REVISION_REQUESTED: { title: "Yêu cầu chỉnh sửa", button: "Gửi yêu cầu sửa", variant: "", needNote: true, toast: "Đã gửi yêu cầu chỉnh sửa" },
        REJECTED: { title: "Từ chối đề tài", button: "Từ chối", variant: "danger", needNote: true, toast: "Đã từ chối đề tài" },
    };

    const card = document.getElementById("panel-card");
    const panel = document.getElementById("panel");
    const tabsBox = document.getElementById("tabs");
    const statusBox = document.getElementById("status");
    const qInput = document.getElementById("q");
    let data = null;
    let tab = "PENDING_APPROVAL";
    let query = "";

    async function load() {
        statusBox.innerHTML = ui.loading(6);
        try {
            data = await GPM.data.topics.review();
        } catch (err) {
            statusBox.innerHTML = ui.errorBox(err);
            return;
        }
        statusBox.innerHTML = "";
        card.hidden = false;
        render();
    }

    function render() {
        const { period, topics, stats } = data;
        const dept = topics[0] ? topics[0].department_name : (stats[0] && stats[0].department_name) || "bộ môn";
        document.getElementById("subtitle").textContent =
            `${period.name} · ${dept}. Đề tài được duyệt sẽ hiện ngay cho sinh viên đăng ký.`;
        const s = stats[0];
        // Chỗ trong đề tài của bộ môn (không đếm "sinh viên của khoa": nhiều chương trình không gắn với một khoa)
        const pct = s && s.seats_total ? Math.round((s.seats_taken / s.seats_total) * 100) : 0;
        document.getElementById("props").innerHTML = `
            <span class="prop"><span class="num">${topics.length}</span> đề tài</span>
            ${s ? `<span class="prop">${icon("users")}<span class="num">${s.seats_taken} / ${s.seats_total}</span> chỗ trong đề tài của bộ môn đã có sinh viên (${pct}%)</span>` : ""}
            ${s && s.students_unassigned ? `<a class="prop link" href="${GPM.pageHref("assign")}"><span class="num">${s.students_unassigned}</span> sinh viên (toàn trường) chưa có đề tài</a>` : ""}
            <span class="prop"><span class="prop-label">Đề xuất</span> ${period.proposal ? `<span class="num">${GPM.fmtRange(period.proposal.start_at, period.proposal.end_at)}</span>` : "chưa đặt mốc"}</span>`;

        tabsBox.innerHTML = TABS.map((t) => {
            const n = topics.filter((x) => x.status === t.key).length;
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
        const q = GPM.normalize(query.trim());
        const list = data.topics
            .filter((t) => t.status === tab)
            .filter((t) => !q || [t.title, t.lecturer.full_name, t.required_skills].some((f) => GPM.normalize(f).includes(q)))
            // Chờ duyệt: gửi sớm nhất lên đầu
            .sort((a, b) => (tab === "PENDING_APPROVAL" ? GPM.toDate(a.updated_at) - GPM.toDate(b.updated_at) : a.title.localeCompare(b.title, "vi")));
        if (!list.length) {
            const label = TABS.find((t) => t.key === tab).label.toLowerCase();
            panel.innerHTML = `<div class="empty">${icon(tab === "PENDING_APPROVAL" ? "check" : "inbox")}
                <h3>${q ? "Không có đề tài phù hợp" : `Không có đề tài ${label}`}</h3>
                ${tab === "PENDING_APPROVAL" && !q ? "<p>Đề tài giảng viên gửi lên sẽ hiện ở đây.</p>" : ""}</div>`;
            return;
        }
        panel.innerHTML = list.map(cardHtml).join("");
        ui.bindExpanders(panel);
    }

    function cardHtml(t) {
        const pending = t.status === "PENDING_APPROVAL";
        const resubmitted = pending && t.reviews.length > 0;
        return `<article class="topic-card" aria-labelledby="rv-${t.id}">
            <div class="topic-card-head">
                <div class="topic-card-title">
                    <h2 class="topic-title" id="rv-${t.id}">${esc(t.title)}</h2>
                    ${GPM.badge(GPM.TOPIC_STATUS, t.status)}
                    ${resubmitted ? '<span class="badge badge-info">Gửi lại sau chỉnh sửa</span>' : ""}
                </div>
                ${pending ? `<div class="topic-card-actions">
                    <button type="button" class="btn btn-sm btn-ghost" data-decide="REJECTED:${t.id}">Từ chối</button>
                    <button type="button" class="btn btn-sm btn-secondary" data-decide="REVISION_REQUESTED:${t.id}">Yêu cầu sửa</button>
                    <button type="button" class="btn btn-sm" data-decide="APPROVED:${t.id}">${icon("check", "icon-sm")}Duyệt</button>
                </div>` : ""}
            </div>
            <div class="props">
                <span class="prop">${icon("user")}${esc(ui.lecturerName(t.lecturer))}</span>
                ${t.lecturer.expertise ? `<span class="prop prop-label">${esc(t.lecturer.expertise)}</span>` : ""}
                ${t.theme_name ? `<span class="tag">${esc(t.theme_name)}</span>` : '<span class="badge badge-warning">Chưa chọn chủ đề</span>'}
                <span class="prop"><span class="prop-label">Tối đa</span> <span class="num">${t.max_students}</span> sinh viên</span>
                ${t.status === "APPROVED" ? `<span class="prop">${ui.slots(t)}</span>` : ""}
                <span class="prop"><span class="prop-label">${pending ? "Gửi lúc" : "Cập nhật"}</span> <span class="num">${GPM.fmtDateTime(t.updated_at)}</span></span>
            </div>
            ${ui.description(t.description, `r${t.id}`)}
            ${t.required_skills ? `<p class="text-sm topic-students"><span class="muted">Yêu cầu kỹ năng:</span> ${esc(t.required_skills)}</p>` : ""}
            ${t.students.length ? `<p class="text-sm topic-students"><span class="muted">Sinh viên đã nhận:</span> ${t.students.map(esc).join(", ")}</p>` : ""}
            ${t.reviews.length ? `<details${resubmitted ? " open" : ""}><summary>Lịch sử duyệt (${t.reviews.length})</summary>${ui.reviewList(t.reviews)}</details>` : ""}
        </article>`;
    }

    function decide(decision, topic) {
        const cfg = DECISIONS[decision];
        const close = GPM.openModal({
            title: cfg.title,
            body: `<form class="form-stack" id="decide-form" novalidate>
                <p><strong>${esc(topic.title)}</strong><br><span class="text-sm">${esc(topic.lecturer.full_name)}</span></p>
                <div class="field">
                    <label class="label" for="decide-note">${cfg.needNote ? 'Lý do <span class="required" aria-hidden="true">*</span>' : 'Ghi chú cho giảng viên <span class="muted text-sm">(không bắt buộc)</span>'}</label>
                    <textarea class="textarea" id="decide-note" name="note" rows="3" maxlength="1000" data-count="decide-count"
                        placeholder="${cfg.needNote ? "Nêu rõ điểm cần sửa hoặc lý do để giảng viên biết" : "Nhận xét thêm (nếu có)"}"></textarea>
                    <div class="field-foot"><p class="hint">Giảng viên nhận được thông báo kèm ghi chú này.</p><span class="counter" id="decide-count"></span></div>
                </div>
            </form>`,
            actions: [
                { label: "Huỷ", variant: "secondary" },
                { label: cfg.button, variant: cfg.variant, onClick: () => form.requestSubmit() },
            ],
        });
        const form = document.getElementById("decide-form");
        const submitBtn = document.querySelector(".modal-footer .btn:last-child");
        ui.bindCounters(form);
        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            GPM.clearErrors(form);
            const noteInput = form.elements.note;
            const note = noteInput.value.trim();
            if (cfg.needNote && !note) {
                GPM.setFieldError(noteInput, "Nhập lý do khi từ chối hoặc yêu cầu chỉnh sửa");
                noteInput.focus();
                return;
            }
            GPM.busy(submitBtn, true);
            try {
                const updated = await GPM.data.topics.decide(topic.id, { decision, note: note || null });
                Object.assign(topic, updated);
                close();
                render();
                GPM.toast(cfg.toast);
            } catch (err) {
                GPM.busy(submitBtn, false);
                GPM.formError(form, err.message);
                if (err.status === 409) load();
            }
        });
    }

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
    qInput.addEventListener("input", () => { query = qInput.value; renderPanel(); });
    panel.addEventListener("click", (e) => {
        const btn = e.target.closest("button[data-decide]");
        if (!btn) return;
        const [decision, id] = btn.dataset.decide.split(":");
        decide(decision, data.topics.find((t) => t.id === Number(id)));
    });

    load();
})();
