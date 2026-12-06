/* S3.3 — Giảng viên xét duyệt nguyện vọng vào các đề tài của mình */
(function () {
    const me = GPM.mountShell({ active: "reviewRegistrations", title: "Duyệt đăng ký" });
    if (!me) return;
    const { esc, icon } = GPM;
    const ui = GPM.topicUI;

    const listBox = document.getElementById("list");
    const onlyPending = document.getElementById("only-pending");
    let data = null;

    async function load() {
        listBox.innerHTML = ui.loading(6);
        try {
            data = await GPM.data.registrations.incoming();
        } catch (err) {
            listBox.innerHTML = ui.errorBox(err);
            return;
        }
        render();
    }

    function render() {
        const { period, topics } = data;
        document.getElementById("subtitle").textContent =
            `${period.name}. Nguyện vọng 1 xếp trước; cùng thứ hạng thì ai đăng ký trước xếp trước.`;
        document.getElementById("window").innerHTML = ui.windowCallout(period.registration, {
            name: "đăng ký đề tài",
            open: "Sinh viên đang đăng ký nguyện vọng.",
            upcoming: "Sinh viên chưa bắt đầu đăng ký.",
            closed: "Đợt đăng ký đã đóng. Bạn vẫn xét được các nguyện vọng còn chờ.",
        });
        const pendingRegs = topics.flatMap((t) => t.registrations.filter((r) => r.status === "PENDING"));
        const pending = pendingRegs.length;
        const waiting = pendingRegs.filter((r) => r.waiting_for_rank).length;
        const taken = topics.reduce((n, t) => n + t.approved_count, 0);
        const seats = topics.reduce((n, t) => n + t.max_students, 0);
        document.getElementById("props").innerHTML = `
            <span class="prop">${icon("inbox")}<span class="num">${pending}</span> nguyện vọng chờ duyệt${waiting ? ` (<span class="num">${waiting}</span> đang chờ NV trên của sinh viên)` : ""}</span>
            <span class="prop">${icon("users")}<span class="prop-label">Đã nhận</span> <span class="num">${taken} / ${seats}</span> sinh viên</span>
            <span class="prop"><span class="num">${topics.length}</span> đề tài đã duyệt</span>`;

        if (!topics.length) {
            listBox.innerHTML = `<section class="empty">${icon("book")}<h3>Bạn chưa có đề tài nào được duyệt</h3>
                <p>Sinh viên chỉ đăng ký được vào đề tài đã được Chủ nhiệm bộ môn duyệt.</p>
                <a class="btn btn-sm btn-secondary" href="${GPM.pageHref("myTopics")}">Đề tài của tôi</a></section>`;
            return;
        }
        const filterOn = onlyPending.checked;
        const html = topics.map((t) => sectionHtml(t, filterOn)).filter(Boolean).join("");
        listBox.innerHTML = html || `<section class="empty">${icon("check")}<h3>Không còn nguyện vọng nào chờ duyệt</h3>
            <p>Bỏ chọn "Chỉ hiện nguyện vọng chờ duyệt" để xem các nguyện vọng đã xử lý.</p></section>`;
    }

    function sectionHtml(t, filterOn) {
        const regs = filterOn ? t.registrations.filter((r) => r.status === "PENDING") : t.registrations;
        if (filterOn && !regs.length) return "";
        const accepted = t.registrations.filter((r) => r.status === "APPROVED").map((r) => r.student_name);
        return `<section class="reg-section" aria-labelledby="rt-${t.id}">
            <div class="reg-head">
                <h2 id="rt-${t.id}">${esc(t.title)}</h2>
                <span>${ui.slots(t)}</span>
            </div>
            ${accepted.length ? `<p class="reg-meta reg-accepted">Đã nhận: ${accepted.map(esc).join(", ")}</p>` : ""}
            ${regs.length ? regs.map((r) => rowHtml(t, r)).join("") : '<p class="muted text-sm reg-empty">Chưa có sinh viên đăng ký đề tài này.</p>'}
        </section>`;
    }

    function rowHtml(t, r) {
        const pending = r.status === "PENDING";
        // Quy tắc NV trên xét trước: còn NV cao hơn đang chờ thì chưa nhận được (backend cũng chặn)
        const waiting = pending && r.waiting_for_rank;
        const meta = [r.student_code, r.class_name, r.department_name].filter(Boolean).map(esc).join(" · ");
        return `<div class="reg-row${pending ? "" : " is-done"}">
            <span class="nv-badge${r.preference_rank === 1 ? " is-first" : ""}" title="Sinh viên xếp đề tài này là nguyện vọng ${r.preference_rank}">NV${r.preference_rank}</span>
            <div>
                <p class="reg-student">${esc(r.student_name)}</p>
                <p class="reg-meta">${meta} · <a class="link" href="mailto:${esc(r.student_email)}">${esc(r.student_email)}</a></p>
                <p class="reg-meta">Gửi ${GPM.fmtDateTime(r.created_at)}${pending && r.other_pending ? ` · còn ${r.other_pending} nguyện vọng khác đang chờ` : ""}</p>
                ${r.message ? `<p class="reg-message">${esc(r.message)}</p>` : ""}
                ${!pending && r.decision_note ? `<p class="reg-note">${esc(r.decision_note)}</p>` : ""}
                ${waiting ? `<p class="reg-wait" id="wait-${r.id}">${icon("clock", "icon-sm")}Chờ NV${r.waiting_for_rank} của sinh viên được xét. Bạn nhận được khi NV${r.waiting_for_rank} có kết quả hoặc khi hết mốc đăng ký.</p>` : ""}
            </div>
            <div class="reg-actions">
                ${pending
                    ? `<button type="button" class="btn btn-sm btn-secondary" data-reject="${r.id}">Từ chối</button>
                       <button type="button" class="btn btn-sm" data-accept="${r.id}" ${t.is_full || waiting ? "disabled" : ""}${waiting ? ` aria-describedby="wait-${r.id}"` : ""}>${icon("check", "icon-sm")}Nhận</button>`
                    : GPM.badge(GPM.PREFERENCE_STATUS, r.status)}
            </div>
        </div>`;
    }

    function find(id) {
        for (const t of data.topics) {
            const r = t.registrations.find((x) => x.id === id);
            if (r) return { t, r };
        }
        return null;
    }

    async function accept(btn, { t, r }) {
        const othersHere = t.registrations.filter((x) => x.status === "PENDING" && x.id !== r.id).length;
        const willFill = t.approved_count + 1 >= t.max_students;
        let message = `Nhận ${r.student_name} (${r.student_code}) vào đề tài "${t.title}".`;
        if (r.other_pending) message += ` ${r.other_pending} nguyện vọng khác của sinh viên sẽ tự huỷ.`;
        if (willFill && othersHere) message += ` Đề tài sẽ đủ ${t.max_students} sinh viên: ${othersHere} nguyện vọng còn lại bị từ chối tự động.`;
        const ok = await GPM.confirm({ title: "Nhận sinh viên?", message, confirmLabel: "Nhận sinh viên" });
        if (!ok) return;
        GPM.busy(btn, true);
        try {
            data = await GPM.data.registrations.decide(r.id, { decision: "APPROVED" });
            render();
            GPM.toast(`Đã nhận ${r.student_name}`);
        } catch (err) {
            GPM.busy(btn, false);
            GPM.toast(err.message, "danger", 6000);
            if (err.status === 409) load();
        }
    }

    function reject({ r, t }) {
        const close = GPM.openModal({
            title: "Từ chối nguyện vọng",
            body: `<form class="form-stack" id="reject-form" novalidate>
                <p>${esc(r.student_name)} (${esc(r.student_code)}) · NV${r.preference_rank} · ${esc(t.title)}</p>
                <div class="field">
                    <label class="label" for="reject-note">Lý do <span class="required" aria-hidden="true">*</span></label>
                    <textarea class="textarea" id="reject-note" name="note" maxlength="1000" rows="3" data-count="reject-count"
                        placeholder="Ví dụ: Đề tài cần kinh nghiệm C++ nhúng"></textarea>
                    <div class="field-foot"><p class="hint">Sinh viên thấy lý do này và có thể chọn đề tài khác.</p><span class="counter" id="reject-count"></span></div>
                </div>
            </form>`,
            actions: [
                { label: "Huỷ", variant: "secondary" },
                { label: "Từ chối", variant: "danger", onClick: () => form.requestSubmit() },
            ],
        });
        const form = document.getElementById("reject-form");
        const submitBtn = document.querySelector(".modal-footer .btn:last-child");
        ui.bindCounters(form);
        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            GPM.clearErrors(form);
            const noteInput = form.elements.note;
            const note = noteInput.value.trim();
            if (!note) {
                GPM.setFieldError(noteInput, "Nhập lý do để sinh viên biết");
                noteInput.focus();
                return;
            }
            GPM.busy(submitBtn, true);
            try {
                data = await GPM.data.registrations.decide(r.id, { decision: "REJECTED", note });
                close();
                render();
                GPM.toast("Đã từ chối nguyện vọng");
            } catch (err) {
                GPM.busy(submitBtn, false);
                GPM.formError(form, err.message);
            }
        });
    }

    listBox.addEventListener("click", (e) => {
        const btn = e.target.closest("button[data-accept], button[data-reject]");
        if (!btn) return;
        const found = find(Number(btn.dataset.accept || btn.dataset.reject));
        if (!found) return;
        if (btn.dataset.accept) accept(btn, found);
        else reject(found);
    });
    onlyPending.addEventListener("change", render);

    load();
})();
