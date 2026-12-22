/* S2.3 — Học kỳ & đợt đồ án */
(function () {
    const me = GPM.mountShell({ active: "semesters", title: "Học kỳ & đợt đồ án" });
    if (!me) return;
    const { esc, icon } = GPM;

    const MILESTONES = [
        { type: "TOPIC_PROPOSAL", required: true },
        { type: "TOPIC_REGISTRATION", required: true },
        { type: "REPORT_SUBMISSION", required: false },
        { type: "DEFENSE", required: false },
    ];

    const listBox = document.getElementById("list");
    let semesters = [];

    /* ---------- Hiển thị ---------- */
    function phaseOf(s, now = new Date()) {
        if (s.is_current) return ["Hiện tại", "success"];
        if (s.is_archived) return ["Đã kết thúc", ""];
        if (GPM.toDate(s.start_date) > now) return ["Sắp tới", "info"];
        return ["Đang diễn ra", "info"];
    }

    function render() {
        if (!semesters.length) {
            listBox.innerHTML = `<section class="empty">${icon("calendar")}
                <h3>Chưa có học kỳ nào</h3>
                <p>Tạo học kỳ đầu tiên, sau đó thêm đợt đồ án và đặt các mốc thời gian.</p>
                <button type="button" class="btn btn-sm" data-create>${icon("plus")}Tạo học kỳ</button></section>`;
            return;
        }
        const sorted = [...semesters].sort((a, b) => (b.is_current - a.is_current) || (GPM.toDate(b.start_date) - GPM.toDate(a.start_date)));
        listBox.innerHTML = sorted.map((s) => {
            const [phase, tone] = phaseOf(s);
            const periods = s.periods.length
                ? s.periods.map((p) => `<div class="period">
                        <div class="period-head">
                            <div>
                                <p class="period-name">${esc(p.name)}</p>
                                ${p.description ? `<p class="period-desc">${esc(p.description)}</p>` : ""}
                            </div>
                            ${s.is_archived ? "" : `<button type="button" class="btn btn-sm btn-ghost" data-edit-period="${s.id}:${p.id}">${icon("pencil", "icon-sm")}Sửa đợt</button>`}
                        </div>
                        ${GPM.renderTimeline(p.milestones)}
                    </div>`).join("")
                : `<div class="period-empty"><p class="text-sm">Học kỳ này chưa có đợt đồ án.</p></div>`;
            // Mỗi học kỳ là một mục trên trang (không khung): tiêu đề + dòng thuộc tính + các đợt
            return `<section class="sem-block" aria-labelledby="sem-${s.id}">
                <div class="sem-head">
                    <div class="semester-title">
                        <h2 id="sem-${s.id}">${esc(s.name)}</h2>
                        <span class="badge${tone ? ` badge-${tone}` : ""}">${esc(phase)}</span>
                    </div>
                    ${s.is_archived ? `<span class="text-sm muted">Chỉ đọc</span>` : `<div class="row sem-actions">
                        <button type="button" class="btn btn-sm btn-ghost" data-edit="${s.id}">${icon("pencil", "icon-sm")}Sửa học kỳ</button>
                        <button type="button" class="btn btn-sm btn-ghost" data-add-period="${s.id}">${icon("plus", "icon-sm")}Thêm đợt</button>
                    </div>`}
                </div>
                <div class="props">
                    <span class="prop"><span class="prop-label">Mã</span> <span class="num">${esc(s.code)}</span></span>
                    <span class="prop">${icon("calendar")}<span class="num">${GPM.fmtDate(s.start_date)} – ${GPM.fmtDate(s.end_date)}</span></span>
                    <span class="prop"><span class="prop-label">Đợt</span> <span class="num">${s.periods.length}</span></span>
                </div>
                <div class="sem-periods">${periods}</div>
            </section>`;
        }).join("");
    }

    async function load() {
        listBox.innerHTML = `<section class="stack" aria-busy="true" aria-label="Đang tải">
            ${'<span class="skeleton"></span>'.repeat(4)}</section>`;
        try {
            semesters = await GPM.data.semesters.list();
            render();
        } catch (err) {
            listBox.innerHTML = `<div class="alert alert-danger" role="alert">${icon("alert")}<p>${esc(err.message)}</p></div>`;
        }
    }

    /* ---------- Form học kỳ ---------- */
    function openSemesterForm(semester) {
        const editing = !!semester;
        const v = (k) => esc(editing ? semester[k] ?? "" : "");
        const close = GPM.openModal({
            title: editing ? "Sửa học kỳ" : "Tạo học kỳ",
            body: `<form class="form-stack" id="sem-form" novalidate>
                <div class="form-grid">
                    <div class="field">
                        <label class="label" for="s-code">Mã học kỳ <span class="required" aria-hidden="true">*</span></label>
                        <input class="input num" id="s-code" name="code" value="${v("code")}" inputmode="numeric" maxlength="5" placeholder="20261">
                        <p class="hint">5 chữ số: năm + kỳ, ví dụ 20261</p>
                    </div>
                    <div class="field">
                        <label class="label" for="s-name">Tên học kỳ <span class="required" aria-hidden="true">*</span></label>
                        <input class="input" id="s-name" name="name" value="${v("name")}" maxlength="100" placeholder="Học kỳ 2026.1">
                    </div>
                    <div class="field">
                        <label class="label" for="s-start">Ngày bắt đầu <span class="required" aria-hidden="true">*</span></label>
                        <input class="input" id="s-start" name="start_date" type="date" value="${v("start_date")}">
                    </div>
                    <div class="field">
                        <label class="label" for="s-end">Ngày kết thúc <span class="required" aria-hidden="true">*</span></label>
                        <input class="input" id="s-end" name="end_date" type="date" value="${v("end_date")}">
                    </div>
                </div>
                <label class="checkbox"><input type="checkbox" name="is_current"${editing && semester.is_current ? " checked" : ""}>Đặt làm học kỳ hiện tại</label>
                <p class="hint" style="margin-top: -8px">Chỉ có một học kỳ hiện tại. Học kỳ hiện tại cũ sẽ tự bỏ đánh dấu.</p>
            </form>`,
            actions: [
                { label: "Huỷ", variant: "secondary" },
                { label: editing ? "Lưu thay đổi" : "Tạo học kỳ", onClick: () => form.requestSubmit() },
            ],
        });

        const form = document.getElementById("sem-form");
        const submitBtn = document.querySelector(".modal-footer .btn:last-child");
        // Gợi ý tên từ mã: 20261 -> Học kỳ 2026.1
        form.code.addEventListener("input", () => {
            const m = form.code.value.match(/^(\d{4})(\d)$/);
            if (m && !form.name.value.trim()) form.name.value = `Học kỳ ${m[1]}.${m[2]}`;
        });

        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            GPM.clearErrors(form);
            let first = null;
            const bad = (el, msg) => { GPM.setFieldError(el, msg); first = first || el; };
            const code = form.code.value.trim();
            const name = form.name.value.trim();
            if (!/^\d{5}$/.test(code)) bad(form.code, "Mã gồm 5 chữ số, ví dụ 20261");
            if (!name) bad(form.name, "Nhập tên học kỳ");
            if (!form.start_date.value) bad(form.start_date, "Chọn ngày bắt đầu");
            if (!form.end_date.value) bad(form.end_date, "Chọn ngày kết thúc");
            else if (form.start_date.value && form.end_date.value <= form.start_date.value) bad(form.end_date, "Phải sau ngày bắt đầu");
            if (editing && !first) {
                // Không để mốc của đợt nằm ngoài học kỳ sau khi đổi ngày
                const outside = semester.periods.some((p) => p.milestones.some((m) =>
                    m.start_at.slice(0, 10) < form.start_date.value || m.end_at.slice(0, 10) > form.end_date.value));
                if (outside) bad(form.end_date, "Có mốc của đợt đồ án nằm ngoài khoảng ngày mới. Sửa mốc trước.");
            }
            if (first) { first.focus(); return; }

            const body = { code, name, start_date: form.start_date.value, end_date: form.end_date.value, is_current: form.is_current.checked };
            // So sánh ngày YYYY-MM-DD theo múi giờ lưu trữ của máy chủ.
            const today = new Date().toLocaleDateString("sv-SE", { timeZone: "Asia/Ho_Chi_Minh" });
            if (!body.is_current && body.end_date < today) {
                const confirmed = await GPM.confirm({
                    title: "Lưu trữ học kỳ ngay?",
                    message: `Học kỳ ${code} đã kết thúc ngày ${GPM.fmtDate(body.end_date)}. Sau khi lưu, bạn chỉ có thể xem, không thể sửa hoặc đặt lại làm học kỳ hiện tại. Chọn Huỷ để kiểm tra lại ngày.`,
                    confirmLabel: editing ? "Xác nhận lưu trữ" : "Tạo và lưu trữ",
                    danger: true,
                });
                if (!confirmed) {
                    form.end_date.focus();
                    return;
                }
            }
            GPM.busy(submitBtn, true);
            try {
                await GPM.data.semesters.save(editing ? semester.id : null, body);
                close();
                // Đổi kỳ hiện tại có thể làm kỳ trước trở thành chỉ đọc.
                await load();
                GPM.toast(editing ? "Đã lưu học kỳ" : `Đã tạo ${name}`);
            } catch (err) {
                GPM.busy(submitBtn, false);
                GPM.formError(form, err.message);
            }
        });
    }

    /* ---------- Form đợt đồ án + mốc ---------- */
    function openPeriodForm(semester, period) {
        const editing = !!period;
        const find = (type) => (editing ? period.milestones.find((m) => m.type === type) : null);
        const min = `${semester.start_date}T00:00`;
        const max = `${semester.end_date}T23:59`;
        const rows = MILESTONES.map(({ type, required }) => {
            const m = find(type);
            const star = required ? ' <span class="required" aria-hidden="true">*</span>' : ' <span class="muted text-sm">(không bắt buộc)</span>';
            return `<div class="milestone-label" id="ml-${type}">${esc(GPM.MILESTONE_TYPES[type])}${star}</div>
                <div class="field" data-edge-label="Bắt đầu"><input class="input" type="datetime-local" id="m-${type}-start" data-type="${type}" data-edge="start"
                    value="${esc(m ? m.start_at.slice(0, 16) : "")}" min="${min}" max="${max}" aria-labelledby="ml-${type} h-start"></div>
                <div class="field" data-edge-label="Kết thúc"><input class="input" type="datetime-local" id="m-${type}-end" data-type="${type}" data-edge="end"
                    value="${esc(m ? m.end_at.slice(0, 16) : "")}" min="${min}" max="${max}" aria-labelledby="ml-${type} h-end"></div>`;
        }).join("");

        const close = GPM.openModal({
            title: editing ? "Sửa đợt đồ án" : `Thêm đợt — ${semester.name}`,
            size: "lg",
            body: `<form class="form-stack" id="period-form" novalidate>
                <div class="field">
                    <label class="label" for="p-name">Tên đợt <span class="required" aria-hidden="true">*</span></label>
                    <input class="input" id="p-name" name="name" maxlength="150" value="${esc(editing ? period.name : `Đợt đồ án tốt nghiệp HK ${semester.name.replace(/^Học kỳ\s*/, "")}`)}">
                </div>
                <div class="field">
                    <label class="label" for="p-desc">Mô tả</label>
                    <input class="input" id="p-desc" name="description" maxlength="500" value="${esc(editing ? period.description || "" : "")}">
                </div>
                <p class="form-section-title">Mốc thời gian</p>
                <p class="hint" style="margin-top: -12px">Trong khoảng ${GPM.fmtDate(semester.start_date)} – ${GPM.fmtDate(semester.end_date)}. Sinh viên chỉ đăng ký được trong mốc "Sinh viên đăng ký đề tài".</p>
                <div class="milestone-grid">
                    <span class="col-head">Mốc</span><span class="col-head" id="h-start">Bắt đầu</span><span class="col-head" id="h-end">Kết thúc</span>
                    ${rows}
                </div>
            </form>`,
            actions: [
                { label: "Huỷ", variant: "secondary" },
                { label: editing ? "Lưu thay đổi" : "Thêm đợt", onClick: () => form.requestSubmit() },
            ],
        });

        const form = document.getElementById("period-form");
        const submitBtn = document.querySelector(".modal-footer .btn:last-child");
        const input = (type, edge) => form.querySelector(`#m-${type}-${edge}`);

        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            GPM.clearErrors(form);
            let first = null;
            const bad = (el, msg) => { GPM.setFieldError(el, msg); first = first || el; };
            const name = form.name.value.trim();
            if (!name) bad(form.name, "Nhập tên đợt");

            const milestones = [];
            MILESTONES.forEach(({ type, required }) => {
                const s = input(type, "start");
                const en = input(type, "end");
                if (!s.value && !en.value) {
                    if (required) bad(s, "Chọn thời gian bắt đầu và kết thúc");
                    return;
                }
                if (!s.value) { bad(s, "Chọn thời gian bắt đầu"); return; }
                if (!en.value) { bad(en, "Chọn thời gian kết thúc"); return; }
                if (en.value <= s.value) { bad(en, "Phải sau thời gian bắt đầu"); return; }
                if (s.value < min || en.value > max) { bad(s, "Nằm ngoài khoảng thời gian của học kỳ"); return; }
                milestones.push({ type, start_at: s.value, end_at: en.value });
            });

            // Thứ tự nghiệp vụ: đề xuất xong mới đăng ký; nộp báo cáo trước khi bảo vệ
            const get = (t) => milestones.find((m) => m.type === t);
            const order = [["TOPIC_PROPOSAL", "TOPIC_REGISTRATION", "Đăng ký chỉ bắt đầu sau khi hết hạn đề xuất đề tài"],
                ["TOPIC_REGISTRATION", "REPORT_SUBMISSION", "Nộp báo cáo phải sau khi hết hạn đăng ký"],
                ["REPORT_SUBMISSION", "DEFENSE", "Bảo vệ phải sau khi hết hạn nộp báo cáo"]];
            order.forEach(([a, b, msg]) => {
                if (get(a) && get(b) && get(b).start_at < get(a).end_at) bad(input(b, "start"), msg);
            });
            if (first) { first.focus(); return; }

            const body = { name, description: form.description.value.trim() || null, milestones };
            GPM.busy(submitBtn, true);
            try {
                const saved = await GPM.data.semesters.savePeriod(semester.id, editing ? period.id : null, body);
                if (editing) Object.assign(period, saved);
                else semester.periods.push(saved);
                close();
                render();
                GPM.toast(editing ? "Đã lưu đợt đồ án" : "Đã thêm đợt đồ án");
            } catch (err) {
                GPM.busy(submitBtn, false);
                GPM.formError(form, err.message);
            }
        });
    }

    /* ---------- Sự kiện ---------- */
    document.getElementById("create-btn").addEventListener("click", () => openSemesterForm(null));
    listBox.addEventListener("click", (e) => {
        const btn = e.target.closest("button");
        if (!btn) return;
        const d = btn.dataset;
        if ("create" in d) return openSemesterForm(null);
        if (d.edit) return openSemesterForm(semesters.find((s) => s.id === Number(d.edit)));
        if (d.addPeriod) return openPeriodForm(semesters.find((s) => s.id === Number(d.addPeriod)), null);
        if (d.editPeriod) {
            const [sid, pid] = d.editPeriod.split(":").map(Number);
            const s = semesters.find((x) => x.id === sid);
            return openPeriodForm(s, s.periods.find((p) => p.id === pid));
        }
        return undefined;
    });

    load();
})();
