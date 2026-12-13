/* S5.3 — Chấm điểm: phiếu hướng dẫn / phản biện / bảo vệ của giảng viên; Chủ tịch hội đồng xem bảng điểm và chốt điểm */
(function () {
    const me = GPM.mountShell({ active: "grading", title: "Chấm điểm" });
    if (!me) return;
    const { esc, icon } = GPM;
    const ui = GPM.topicUI;
    const dui = GPM.defenseUI;

    const TABS = [
        { key: "ADVISOR", label: "Điểm hướng dẫn", hint: "Đồ án bạn hướng dẫn." },
        { key: "REVIEWER", label: "Điểm phản biện", hint: "Đồ án bạn phản biện." },
        { key: "COUNCIL", label: "Điểm bảo vệ", hint: "Đồ án trong hội đồng bạn ngồi (trừ đồ án bạn phản biện)." },
    ];
    const card = document.getElementById("panel-card");
    const panel = document.getElementById("panel");
    const tabsBox = document.getElementById("tabs");
    const statusBox = document.getElementById("status");
    let data = null;
    let tab = null;

    async function load({ quiet } = {}) {
        if (!quiet) statusBox.innerHTML = ui.loading(5);
        try {
            data = await GPM.data.grading.list();
        } catch (err) {
            statusBox.innerHTML = ui.errorBox(err);
            return;
        }
        statusBox.innerHTML = "";
        if (!tab || !data.items.some((x) => x.role === tab)) {
            tab = (TABS.find((t) => data.items.some((x) => x.role === t.key && x.status !== "SUBMITTED" && !x.locked))
                || TABS.find((t) => data.items.some((x) => x.role === t.key)) || TABS[0]).key;
        }
        render();
        renderChair();
    }

    const todo = (x) => !x.locked && x.status !== "SUBMITTED";

    function render() {
        const items = data.items;
        document.getElementById("subtitle").textContent = `${data.period.name}. Mỗi phiếu: một điểm 0–10 và nhận xét. Gửi rồi vẫn sửa được cho tới khi Chủ tịch hội đồng chốt điểm.`;
        document.getElementById("props").innerHTML = items.length
            ? `<span class="prop"><span class="num">${items.length}</span> phiếu điểm</span>
               <span class="prop">${icon("clock")}<span class="num">${items.filter(todo).length}</span> phiếu chưa gửi</span>`
            : "";
        if (!items.length) {
            card.hidden = true;
            statusBox.innerHTML = `<section class="empty">${icon("listChecks")}<h3>Chưa có phiếu điểm nào</h3>
                <p>Phiếu điểm có khi bạn là GVHD, GV phản biện hoặc thành viên của một hội đồng đã được Chủ nhiệm bộ môn chốt lịch.</p></section>`;
            return;
        }
        card.hidden = false;
        tabsBox.innerHTML = TABS.map((t) => {
            const list = items.filter((x) => x.role === t.key);
            const left = list.filter(todo).length;
            return `<button type="button" class="tab" role="tab" id="tab-${t.key}" aria-controls="panel" data-tab="${t.key}" ${list.length ? "" : "disabled"}>
                ${t.label} <span class="tab-count">${left ? `${left}/` : ""}${list.length}</span></button>`;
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
        const cfg = TABS.find((t) => t.key === tab);
        const list = data.items.filter((x) => x.role === tab);
        panel.innerHTML = `<p class="hint panel-hint">${esc(cfg.hint)}</p><div class="table-wrap"><table class="table table-stack">
            <thead><tr><th scope="col">Hội đồng · lượt</th><th scope="col">Sinh viên</th><th scope="col">Đề tài</th><th scope="col">Điểm</th><th scope="col">Trạng thái</th>
                <th scope="col" class="col-actions"><span class="sr-only">Thao tác</span></th></tr></thead>
            <tbody>${list.map((x, i) => `<tr>
                <td><div class="cell-main mono">${esc(x.council.code)}</div><div class="cell-sub">Lượt ${x.session.order_no} · ${GPM.fmtDate(x.session.start_at)} ${dui.hm(x.session.start_at)}</div></td>
                <td data-label="Sinh viên"><div class="cell-main">${esc(x.student.full_name)}</div><div class="cell-sub num">${esc(x.student.student_code)}</div></td>
                <td data-label="Đề tài">${esc(x.project.topic_title)}</td>
                <td data-label="Điểm">${x.score === null ? '<span class="muted">—</span>' : `<strong class="num">${x.score}</strong>`}</td>
                <td data-label="Trạng thái">${x.locked ? GPM.badge(GPM.GRADE_STATUS, "APPROVED") : x.status ? GPM.badge(GPM.GRADE_STATUS, x.status) : '<span class="badge">Chưa chấm</span>'}</td>
                <td class="col-actions">${x.locked ? `<span class="muted text-sm">${icon("lock", "icon-sm")}Đã chốt</span>`
                    : `<button type="button" class="btn btn-sm${x.status === "SUBMITTED" ? " btn-secondary" : ""}" data-grade="${data.items.indexOf(x)}">${x.status === "SUBMITTED" ? "Sửa" : "Chấm"}</button>`}</td>
            </tr>`).join("")}</tbody></table></div>`;
    }

    function renderChair() {
        const box = document.getElementById("chair");
        const ids = data.chair_council_ids || [];
        if (!ids.length) { box.innerHTML = ""; return; }
        const councils = new Map();
        data.items.forEach((x) => councils.set(x.council.id, x.council));
        box.innerHTML = `<div class="callout callout-info">${icon("users")}<div class="callout-body">
            <p><strong>Bạn là Chủ tịch hội đồng.</strong> Khi mọi sinh viên đã đủ 3 đầu điểm, mở bảng điểm và bấm <strong>Chốt điểm</strong> để công bố cho sinh viên.</p>
            <div class="row chair-actions">${ids.map((id) => {
                const c = councils.get(id);
                return `<button type="button" class="btn btn-sm${c && c.status === "COMPLETED" ? " btn-secondary" : ""}" data-scores="${id}">Bảng điểm ${esc(c ? c.code : `#${id}`)}${c && c.status === "COMPLETED" ? " (đã chốt)" : ""}</button>`;
            }).join("")}</div></div></div>`;
    }

    function openGrade(x) {
        const roleLabel = GPM.GRADE_ROLE[x.role][0].toLowerCase();
        const close = GPM.openModal({
            title: `Chấm điểm ${roleLabel}`,
            body: `<form class="form-stack" id="grade-form" novalidate>
                <p><strong>${esc(x.student.full_name)}</strong> · <span class="num">${esc(x.student.student_code)}</span><br>
                    <span class="text-sm">${esc(x.project.topic_title)}</span><br>
                    <span class="text-sm muted">${esc(x.council.code)} · lượt ${x.session.order_no} · ${GPM.fmtDate(x.session.start_at)} ${dui.hm(x.session.start_at)}</span></p>
                <div class="field">
                    <label class="label" for="g-score">Điểm (0–10) <span class="required" aria-hidden="true">*</span></label>
                    <input class="input input-score" type="number" id="g-score" name="score" min="0" max="10" step="0.1" inputmode="decimal" value="${x.score ?? ""}">
                </div>
                <div class="field">
                    <label class="label" for="g-comment">Nhận xét <span class="muted text-sm">(không bắt buộc)</span></label>
                    <textarea class="textarea" id="g-comment" name="comment" rows="4" maxlength="2000" data-count="g-count">${esc(x.comment || "")}</textarea>
                    <div class="field-foot"><p class="hint">${x.role === "COUNCIL" ? "Điểm bảo vệ của sinh viên là trung bình điểm các thành viên." : "Sinh viên thấy nhận xét sau khi điểm được chốt."}</p><span class="counter" id="g-count"></span></div>
                </div>
            </form>`,
            actions: [
                { label: "Huỷ", variant: "secondary" },
                { label: "Lưu nháp", variant: "secondary", onClick: (_c, btn) => submit(false, btn) },
                { label: "Gửi điểm", onClick: (_c, btn) => submit(true, btn) },
            ],
        });
        const form = document.getElementById("grade-form");
        ui.bindCounters(form);
        form.addEventListener("submit", (e) => { e.preventDefault(); submit(true, document.querySelector(".modal-footer .btn:last-child")); });

        async function submit(send, btn) {
            GPM.clearErrors(form);
            const input = form.elements.score;
            const raw = input.value.trim().replace(",", ".");
            const score = Number(raw);
            if (raw === "" || Number.isNaN(score) || score < 0 || score > 10) {
                GPM.setFieldError(input, "Nhập điểm từ 0 đến 10");
                input.focus();
                return;
            }
            GPM.busy(btn, true);
            try {
                const saved = await GPM.data.grading.save({
                    project_id: x.project.id, student_id: x.student.id, role: x.role,
                    score: Math.round(score * 100) / 100, comment: form.elements.comment.value, submit: send,
                });
                Object.assign(x, saved);
                close();
                GPM.toast(send ? `Đã gửi điểm cho ${x.student.full_name}` : "Đã lưu nháp");
                render();
            } catch (err) {
                GPM.busy(btn, false);
                GPM.formError(form, err.message);
                if (err.status === 409) load({ quiet: true });
            }
        }
    }

    panel.addEventListener("click", (e) => {
        const btn = e.target.closest("button[data-grade]");
        if (btn) openGrade(data.items[Number(btn.dataset.grade)]);
    });
    document.getElementById("chair").addEventListener("click", (e) => {
        const btn = e.target.closest("button[data-scores]");
        if (btn) dui.openScores(Number(btn.dataset.scores), { onChange: () => load({ quiet: true }) });
    });
    tabsBox.addEventListener("click", (e) => {
        const t = e.target.closest(".tab");
        if (t && !t.disabled) { tab = t.dataset.tab; renderPanel(); }
    });

    load();
})();
