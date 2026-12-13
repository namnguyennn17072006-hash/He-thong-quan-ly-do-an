/*
  PB-09 — Phân công đề tài cho sinh viên chưa có đề tài.
  Không phân công theo "khoa của sinh viên" (nhiều chương trình như IT-E6, IT-E10, Việt–Pháp không gắn rõ với
  một khoa). CNBM thấy sinh viên TOÀN TRƯỜNG chưa có đề tài và xếp vào đề tài còn chỗ CỦA BỘ MÔN MÌNH, chỉ sau
  khi hết mốc đăng ký. Giáo vụ xem cùng danh sách (chỉ đọc). Hai CNBM chọn trùng: ai ghi trước được.
*/
(function () {
    const me = GPM.mountShell({ active: "assign", title: "Phân công đề tài" });
    if (!me) return;
    const { esc, icon } = GPM;
    const ui = GPM.topicUI;

    const STATE = {
        NONE: ["Chưa gửi nguyện vọng", ""],
        PENDING: ["Còn nguyện vọng đang chờ", "warning"],
        NO_RESULT: ["Bị từ chối / huỷ hết", "danger"],
    };

    const card = document.getElementById("panel-card");
    const listBox = document.getElementById("list");
    const statusBox = document.getElementById("status");
    const qInput = document.getElementById("q");
    const filterBox = document.getElementById("filters");
    let data = null;
    let query = "";
    const filters = {};
    let filtersMounted = false;

    /** Chương trình từ tên lớp: "IT-E10 01 K68" -> "IT-E10", "IT1-02 K67" -> "IT1" */
    function programOf(className) {
        const m = String(className || "").match(/^(IT-E\d+|IT-EP|IT\d+)/i);
        return m ? m[1].toUpperCase() : (String(className || "").split(/[\s-]/)[0] || "Khác");
    }

    async function load({ quiet = false } = {}) {
        if (!quiet) statusBox.innerHTML = ui.loading(5);
        try {
            data = await GPM.data.assignments.overview();
        } catch (err) {
            if (!quiet) statusBox.innerHTML = ui.errorBox(err);
            return;
        }
        statusBox.innerHTML = "";
        card.hidden = false;
        render();
    }

    function render() {
        const { period, students, topics } = data;
        const isHead = data.scope === "HEAD";
        document.getElementById("subtitle").textContent = isHead
            ? `${period.name} · ${data.department_name}. Sinh viên toàn trường chưa có đề tài; bạn xếp họ vào đề tài còn chỗ của bộ môn mình. Giảng viên hướng dẫn nhận thông báo.`
            : `${period.name}. Sinh viên toàn trường chưa có đề tài — để theo dõi và nhắc Chủ nhiệm các bộ môn phân công.`;
        let callout;
        if (data.can_assign) {
            callout = `<div class="callout callout-success">${icon("check")}<div class="callout-body"><p><strong>Đã hết mốc đăng ký.</strong> Có thể phân công. Sinh viên được CNBM bộ môn khác phân công trước sẽ tự biến khỏi danh sách.</p></div></div>`;
        } else {
            callout = `<div class="callout callout-info">${icon(isHead ? "clock" : "info")}<div class="callout-body"><p>${isHead ? "<strong>Chưa phân công được.</strong> " : ""}${esc(data.blocked_reason)}</p></div></div>`;
        }
        document.getElementById("window").innerHTML = callout;
        const seats = topics.reduce((n, t) => n + t.slots_left, 0);
        document.getElementById("props").innerHTML = `
            <span class="prop">${icon("users")}<span class="num">${students.length} / ${data.students_total}</span> sinh viên (toàn trường) chưa có đề tài</span>
            <span class="prop"><span class="num">${seats}</span> chỗ trống ở <span class="num">${topics.length}</span> đề tài ${isHead ? "của bộ môn" : "toàn trường"}</span>`;
        mountFilters();
        renderList();
    }

    function mountFilters() {
        if (filtersMounted) return;
        filtersMounted = true;
        const programs = [...new Set(data.students.map((s) => programOf(s.class_name)))].sort();
        GPM.mountFilters(filterBox, {
            filters: [
                { key: "program", label: "Chương trình", options: programs.map((p) => ({ value: p, label: p })) },
                { key: "state", label: "Nguyện vọng", options: Object.entries(STATE).map(([value, [label]]) => ({ value, label })) },
            ],
            state: filters,
            onChange: renderList,
        });
    }

    function renderList() {
        const isHead = data.scope === "HEAD";
        const q = GPM.normalize(query.trim());
        const list = data.students.filter((s) => (!filters.state || s.registration_state === filters.state)
            && (!filters.program || programOf(s.class_name) === filters.program)
            && (!q || [s.full_name, s.student_code, s.class_name, s.email].some((f) => GPM.normalize(f).includes(q))));
        if (!data.students.length) {
            listBox.innerHTML = `<div class="empty">${icon("check")}<h3>Tất cả sinh viên đã có đề tài</h3></div>`;
            return;
        }
        if (!list.length) {
            listBox.innerHTML = `<div class="empty">${icon("search")}<h3>Không có sinh viên phù hợp</h3></div>`;
            return;
        }
        const canAssign = data.can_assign && data.topics.length;
        const disabledTitle = !data.can_assign ? "Chỉ phân công sau khi hết mốc đăng ký" : "Bộ môn không còn đề tài nào còn chỗ";
        listBox.innerHTML = `<div class="table-wrap"><table class="table table-stack">
            <thead><tr><th scope="col">Sinh viên</th><th scope="col">MSSV</th><th scope="col">Chương trình / lớp</th><th scope="col">Nguyện vọng</th>
                ${isHead ? '<th scope="col" class="col-actions"><span class="sr-only">Thao tác</span></th>' : ""}</tr></thead>
            <tbody>${list.map((s) => `<tr>
                <td><div class="cell-main">${esc(s.full_name)}</div><div class="cell-sub">${esc(s.email)}</div></td>
                <td data-label="MSSV" class="num">${esc(s.student_code)}</td>
                <td data-label="Chương trình"><span class="tag">${esc(programOf(s.class_name))}</span> <span class="cell-sub">${esc(s.class_name || "")}</span></td>
                <td data-label="Nguyện vọng">${GPM.badge(STATE, s.registration_state)}
                    ${s.pending_count ? `<div class="cell-sub">${s.pending_count} NV đang chờ</div>` : ""}</td>
                ${isHead ? `<td class="col-actions"><button type="button" class="btn btn-sm" data-assign="${s.id}" ${canAssign ? "" : `disabled title="${disabledTitle}"`}>Phân công</button></td>` : ""}
            </tr>`).join("")}</tbody></table></div>`;
    }

    function openAssign(student) {
        const close = GPM.openModal({
            title: "Phân công đề tài",
            body: `<form class="form-stack" id="assign-form" novalidate>
                <p><strong>${esc(student.full_name)}</strong> · ${esc(student.student_code)}${student.class_name ? ` · ${esc(student.class_name)}` : ""}</p>
                ${student.pending_count ? `<div class="callout callout-warning">${icon("alert")}<div class="callout-body"><p>Sinh viên còn ${student.pending_count} nguyện vọng đang chờ; các nguyện vọng này sẽ tự huỷ sau khi phân công.</p></div></div>` : ""}
                <div class="field">
                    <label class="label" for="assign-topic">Đề tài của bộ môn <span class="required" aria-hidden="true">*</span></label>
                    <select class="select" id="assign-topic" name="topic">
                        <option value="">Chọn đề tài còn chỗ…</option>
                        ${data.topics.map((t) => `<option value="${t.id}">${esc(`${t.title} — ${t.lecturer_name} (còn ${t.slots_left}/${t.max_students} chỗ)`)}</option>`).join("")}
                    </select>
                </div>
                <div class="field">
                    <label class="label" for="assign-note">Ghi chú <span class="muted text-sm">(không bắt buộc)</span></label>
                    <textarea class="textarea" id="assign-note" name="note" rows="2" maxlength="500" data-count="assign-count"
                        placeholder="Ví dụ: đã trao đổi với giảng viên hướng dẫn"></textarea>
                    <div class="field-foot"><p class="hint">Sinh viên và giảng viên hướng dẫn nhận thông báo.</p><span class="counter" id="assign-count"></span></div>
                </div>
            </form>`,
            actions: [
                { label: "Huỷ", variant: "secondary" },
                { label: "Phân công", onClick: () => form.requestSubmit() },
            ],
        });
        const form = document.getElementById("assign-form");
        const submitBtn = document.querySelector(".modal-footer .btn:last-child");
        ui.bindCounters(form);
        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            GPM.clearErrors(form);
            const select = form.elements.topic;
            if (!select.value) {
                GPM.setFieldError(select, "Chọn đề tài");
                select.focus();
                return;
            }
            const topic = data.topics.find((t) => t.id === Number(select.value));
            GPM.busy(submitBtn, true);
            try {
                data = await GPM.data.assignments.assign({
                    student_id: student.id, topic_id: topic.id, note: form.elements.note.value.trim() || null,
                });
                close();
                render();
                GPM.toast(`Đã phân công ${student.full_name} vào "${topic.title}"`);
            } catch (err) {
                GPM.busy(submitBtn, false);
                // Vd: CNBM bộ môn khác vừa phân công sinh viên này -> báo rõ ai, đề tài nào; tải lại danh sách
                GPM.formError(form, err.message);
                if (err.status === 409) load({ quiet: true });
            }
        });
    }

    qInput.addEventListener("input", () => { query = qInput.value; renderList(); });
    listBox.addEventListener("click", (e) => {
        const btn = e.target.closest("button[data-assign]");
        if (btn) openAssign(data.students.find((s) => s.id === Number(btn.dataset.assign)));
    });
    // Quay lại tab: tải lại để không làm việc trên danh sách cũ (CNBM khác có thể vừa phân công)
    document.addEventListener("visibilitychange", () => {
        if (document.visibilityState === "visible" && data && !document.querySelector(".modal")) load({ quiet: true });
    });

    load();
})();
