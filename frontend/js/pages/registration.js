/*
  S3.2 — Sinh viên xem lại & GỬI nguyện vọng 1-2-3, theo dõi kết quả.
  Đề tài thường được chọn ở trang Danh sách đề tài (bản nháp GPM.prefDraft); trang này điền sẵn bản nháp,
  cho đổi thứ tự / ghi chú rồi gửi. Mọi thay đổi trong form cũng ghi vào bản nháp, nên rời trang không mất.
*/
(function () {
    const me = GPM.mountShell({ active: "registration", title: "Đăng ký nguyện vọng" });
    if (!me) return;
    const { esc, icon } = GPM;
    const ui = GPM.topicUI;
    const D = GPM.prefDraft;
    const MAX = D.MAX;
    const MSG_MAX = 250;

    const content = document.getElementById("content");
    let state = null;          // GET /api/registrations/me
    let catalog = [];          // đề tài đã duyệt của đợt
    let submitted = [];        // nguyện vọng đã gửi (đang chờ duyệt)
    let prefs = [];            // [{topic_id, message, q}] đang soạn (= bản nháp)
    let tab = "list";

    const params = new URLSearchParams(location.search);
    const addId = Number(params.get("add")) || null;

    async function load() {
        content.innerHTML = ui.loading(5);
        try {
            [state, catalog] = await Promise.all([
                GPM.data.registrations.mine(),
                GPM.data.topics.catalog().then((d) => d.topics),
            ]);
        } catch (err) {
            content.innerHTML = ui.errorBox(err);
            return;
        }
        submitted = D.submitted(state.registrations);
        if (state.can_edit) {
            prefs = D.current(me.email, state.period.id, submitted);
        } else {
            D.clear(me.email, state.period.id);
            prefs = submitted.map((p) => ({ ...p }));
        }
        if (addId && state.can_edit) {
            if (!prefs.some((p) => p.topic_id === addId) && prefs.length < MAX) prefs.push({ topic_id: addId, message: "" });
            saveDraft();
            history.replaceState(null, "", location.pathname + (GPM.previewRole() ? `?preview=${GPM.previewRole()}` : ""));
        }
        // Mở thẳng tab gửi khi: đến từ nút "Xem lại & gửi", có thay đổi chưa gửi, hoặc chưa đăng ký gì
        if (state.can_edit && (location.hash === "#gui" || addId || isDirty() || !state.registrations.length)) tab = "form";
        render();
    }

    const isDirty = () => state.can_edit && !D.same(prefs.filter((p) => p.topic_id), submitted);

    /* Ghi form hiện tại vào bản nháp (bỏ ô chưa chọn đề tài) và cập nhật dải "chưa gửi" */
    function saveDraft() {
        if (!state.can_edit) return;
        D.save(me.email, state.period.id, prefs.filter((p) => p.topic_id), submitted);
        updateDraftStatus();
    }

    /* Bỏ bản nháp, quay về bản đã gửi */
    function discardDraft() {
        D.clear(me.email, state.period.id);
        prefs = submitted.map((p) => ({ ...p }));
    }

    function draftNotice() {
        if (!isDirty()) return "";
        return `<div class="callout callout-warning">${icon("alert")}<div class="callout-body">
            <p><strong>Bạn có thay đổi chưa gửi.</strong> Giảng viên chỉ thấy nguyện vọng sau khi bạn bấm <strong>Gửi nguyện vọng</strong>.</p></div></div>`;
    }

    function updateDraftStatus() {
        const box = document.getElementById("draft-status");
        if (box) box.innerHTML = draftNotice();
        const reset = document.getElementById("reset-btn");
        if (reset) reset.disabled = !isDirty();
        const formTab = document.getElementById("tab-form");
        if (formTab) formTab.querySelector(".tab-dot").hidden = !isDirty();
    }

    const topicById = (id) => catalog.find((t) => t.id === id);
    const rejectedIds = () => new Set(state.registrations.filter((r) => r.status === "REJECTED").map((r) => r.topic_id));

    /* ---------- Khung trang ---------- */
    function render() {
        const reg = state.period.registration;
        const pending = state.registrations.filter((r) => r.status === "PENDING").length;
        document.getElementById("subtitle").textContent =
            `${state.period.name}. Chọn từ 1 đến 3 đề tài theo thứ tự ưu tiên; giảng viên xét nguyện vọng và nhận sinh viên vào đề tài.`;

        content.innerHTML = `
            ${ui.windowCallout(reg, {
                name: "đăng ký đề tài",
                open: "Đang mở đăng ký nguyện vọng.",
                upcoming: "Chưa tới thời gian đăng ký.",
                closed: "Đã hết thời gian đăng ký, không sửa nguyện vọng được nữa.",
            })}
            ${state.accepted ? acceptedHtml(state.accepted) : ""}
            <section class="card">
                <div class="tabs" role="tablist" aria-label="Nguyện vọng">
                    <button type="button" class="tab" role="tab" id="tab-list" aria-controls="panel" data-tab="list">Nguyện vọng đã đăng ký <span class="tab-count">${state.registrations.length}</span></button>
                    <button type="button" class="tab" role="tab" id="tab-form" aria-controls="panel" data-tab="form">Đăng ký nguyện vọng${pending ? ` <span class="tab-count">${pending}/${MAX}</span>` : ""}<span class="tab-dot" title="Có thay đổi chưa gửi" ${isDirty() ? "" : "hidden"}><span class="sr-only">(có thay đổi chưa gửi)</span></span></button>
                </div>
                <div class="tab-panel card-body" id="panel" role="tabpanel"></div>
            </section>`;

        const tabs = content.querySelector(".tabs");
        tabs.addEventListener("click", (e) => {
            const t = e.target.closest(".tab");
            if (t) { tab = t.dataset.tab; renderPanel(); }
        });
        tabs.addEventListener("keydown", (e) => {
            if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
            tab = tab === "list" ? "form" : "list";
            renderPanel();
            document.getElementById(`tab-${tab}`).focus();
        });
        renderPanel();
    }

    function acceptedHtml(a) {
        return `<section class="accepted-hero" aria-label="Đề tài đã được nhận">
            <p class="eyebrow">Bạn đã được nhận vào đề tài</p>
            <p class="hero-title">${esc(a.topic_title)}</p>
            <div class="props">
                <span class="prop">${icon("user")}<span class="prop-label">GVHD</span> ${esc(a.advisor_name)}</span>
                <span class="prop">${icon("mail")}<a class="link" href="mailto:${esc(a.advisor_email)}">${esc(a.advisor_email)}</a></span>
                ${a.teammates.length ? `<span class="prop">${icon("users")}<span class="prop-label">Cùng nhóm</span> ${a.teammates.map(esc).join(", ")}</span>` : ""}
            </div>
        </section>`;
    }

    function renderPanel() {
        content.querySelectorAll(".tab").forEach((t) => {
            const on = t.dataset.tab === tab;
            t.setAttribute("aria-selected", String(on));
            t.tabIndex = on ? 0 : -1;
        });
        const panel = document.getElementById("panel");
        panel.setAttribute("aria-labelledby", `tab-${tab}`);
        if (tab === "list") renderList(panel);
        else renderForm(panel);
    }

    /* ---------- Tab 1: nguyện vọng đã đăng ký ---------- */
    function renderList(panel) {
        const regs = state.registrations;
        const notice = isDirty()
            ? `<div class="callout callout-warning list-notice">${icon("alert")}<div class="callout-body">
                <p><strong>Bạn có thay đổi chưa gửi.</strong> Bảng dưới là nguyện vọng giảng viên đang thấy.</p>
                <button type="button" class="btn btn-sm" data-go-form>Xem lại &amp; gửi</button></div></div>`
            : "";
        if (!regs.length) {
            panel.innerHTML = `${notice}<div class="empty">${icon("inbox")}<h3>Bạn chưa gửi nguyện vọng nào</h3>
                ${state.can_edit ? (notice ? "" : `<p>Chọn đề tài ở <a class="link" href="${GPM.pageHref("topics")}">Danh sách đề tài</a>.</p>`) : `<p>${esc(state.blocked_reason || "")}</p>`}</div>`;
            panel.querySelector("[data-go-form]")?.addEventListener("click", () => { tab = "form"; renderPanel(); });
            return;
        }
        panel.innerHTML = `${notice}<div class="table-wrap"><table class="table table-stack">
            <thead><tr><th scope="col">NV</th><th scope="col">Đề tài</th><th scope="col">Trạng thái</th><th scope="col">Phản hồi</th><th scope="col" class="col-actions"><span class="sr-only">Thao tác</span></th></tr></thead>
            <tbody>${regs.map((r) => `<tr>
                <td><span class="nv-badge${r.preference_rank === 1 ? " is-first" : ""}">NV${r.preference_rank}</span></td>
                <td data-label="Đề tài"><div class="cell-main">${esc(r.topic_title)}</div>
                    <div class="cell-sub">${esc(r.lecturer_name)} · ${esc(r.department_name)}</div></td>
                <td data-label="Trạng thái">${GPM.badge(GPM.PREFERENCE_STATUS, r.status)}</td>
                <td data-label="Phản hồi">${feedback(r)}</td>
                <td class="col-actions">${r.status === "PENDING" && state.can_edit
                    ? `<button type="button" class="btn btn-ghost btn-sm" data-cancel="${r.id}">Huỷ</button>` : ""}</td>
            </tr>`).join("")}</tbody></table></div>`;
        panel.querySelector("[data-go-form]")?.addEventListener("click", () => { tab = "form"; renderPanel(); });
    }

    function feedback(r) {
        if (r.status === "PENDING") {
            // Quy tắc NV trên xét trước (áp dụng tới hết mốc đăng ký)
            const reg = state.period.registration;
            const ranks = state.registrations
                .filter((x) => x.status === "PENDING" && x.preference_rank < r.preference_rank)
                .map((x) => x.preference_rank);
            const higher = ranks.length ? Math.min(...ranks) : null;
            const wait = higher && (!reg || reg.state !== "closed")
                ? `<div class="cell-sub">Được xét sau khi NV${higher} có kết quả</div>` : "";
            return `${wait}<span class="cell-sub">Gửi ${GPM.fmtDateTime(r.created_at)}</span>`;
        }
        const who = r.decided_by_name ? `${esc(r.decided_by_name)} · ` : "";
        const when = r.decided_at ? GPM.fmtDateTime(r.decided_at) : "";
        return `${r.decision_note ? `<div>${esc(r.decision_note)}</div>` : ""}${who || when ? `<div class="cell-sub">${who}${when}</div>` : ""}`;
    }

    content.addEventListener("click", async (e) => {
        const btn = e.target.closest("[data-cancel]");
        if (!btn) return;
        const r = state.registrations.find((x) => x.id === Number(btn.dataset.cancel));
        const ok = await GPM.confirm({
            title: "Huỷ nguyện vọng?",
            message: `Huỷ NV${r.preference_rank} "${r.topic_title}". Bạn vẫn có thể chọn lại đề tài này khi đợt đăng ký còn mở.`,
            confirmLabel: "Huỷ nguyện vọng",
            danger: true,
        });
        if (!ok) return;
        GPM.busy(btn, true);
        try {
            state = await GPM.data.registrations.cancel(r.id);
            submitted = D.submitted(state.registrations);
            // Đề tài vừa huỷ cũng bỏ khỏi bản nháp; phần còn lại của bản nháp giữ nguyên
            prefs = prefs.filter((p) => p.topic_id !== r.topic_id);
            saveDraft();
            render();
            GPM.toast("Đã huỷ nguyện vọng");
        } catch (err) {
            GPM.busy(btn, false);
            GPM.toast(err.message, "danger", 6000);
        }
    });

    /* ---------- Tab 2: form đăng ký ---------- */
    function renderForm(panel) {
        if (!state.can_edit) {
            panel.innerHTML = `<div class="callout">${icon("lock")}<div class="callout-body"><p>${esc(state.blocked_reason)}</p></div></div>`;
            return;
        }
        panel.innerHTML = `<form id="pref-form" class="form-stack" novalidate>
            <div class="callout">${icon("info")}<div class="callout-body">
                <p><strong>Chú ý:</strong></p>
                <ul class="notice-list">
                    <li>Chọn / đổi đề tài ở <a class="link" href="${GPM.pageHref("topics")}">Danh sách đề tài</a> (nút <strong>Thêm vào NV</strong>). Trang này để xem lại, sắp thứ tự, ghi chú và gửi.</li>
                    <li>Tối đa ${MAX} đề tài theo thứ tự ưu tiên. <strong>NV trên được xét trước:</strong> giảng viên NV2 chỉ nhận bạn được khi NV1 đã có kết quả (bị từ chối / bạn huỷ), tương tự NV3 chờ NV2 — áp dụng tới hết mốc đăng ký.</li>
                    <li>Mỗi nguyện vọng có ô ghi chú: nêu kinh nghiệm, hoặc đề xuất hướng làm / ý tưởng riêng để giảng viên cân nhắc (với đề tài mở càng nên ghi).</li>
                    <li>Nguyện vọng chỉ có hiệu lực sau khi bấm <strong>Gửi nguyện vọng</strong>. Khi được nhận vào một đề tài, các nguyện vọng còn lại tự huỷ.</li>
                </ul>
            </div></div>
            <div id="draft-status" aria-live="polite">${draftNotice()}</div>
            <div class="pref-list" id="pref-list"></div>
            <div class="form-bar">
                <button type="button" class="btn btn-secondary" id="reset-btn" ${isDirty() ? "" : "disabled"}>Huỷ thay đổi</button>
                <button type="submit" class="btn" id="save-btn">${icon("check")}Gửi nguyện vọng</button>
            </div>
        </form>`;
        renderSlots();
        const form = document.getElementById("pref-form");
        form.addEventListener("submit", save);
        document.getElementById("reset-btn").addEventListener("click", () => {
            discardDraft();
            renderSlots();
            updateDraftStatus();
            GPM.toast("Đã quay về nguyện vọng đã gửi", "info");
        });
    }

    /*
      Vấn đề khiến một nguyện vọng không gửi được (đề tài thay đổi sau khi chọn vào bản nháp), hoặc null.
      Chọn / đổi đề tài chỉ làm ở trang Danh sách đề tài; trang này chỉ xem lại, sắp thứ tự, ghi chú, gửi.
    */
    function problemOf(p) {
        const t = topicById(p.topic_id);
        if (!t) return "Đề tài không còn mở đăng ký. Bỏ nguyện vọng này để gửi.";
        if (rejectedIds().has(t.id)) return "Giảng viên đã từ chối bạn ở đề tài này. Bỏ nguyện vọng này để gửi.";
        if (t.is_full) return "Đề tài vừa đủ số lượng sinh viên. Bỏ nguyện vọng này để gửi.";
        return null;
    }

    function renderSlots() {
        const box = document.getElementById("pref-list");
        const topicsHref = GPM.pageHref("topics");
        if (!prefs.length) {
            box.innerHTML = `<div class="empty">${icon("book")}<h3>Chưa chọn đề tài nào</h3>
                <p>Vào Danh sách đề tài, bấm <strong>Thêm vào NV</strong> ở tối đa ${MAX} đề tài, rồi quay lại đây để gửi.</p>
                <a class="btn btn-sm" href="${topicsHref}">${icon("book")}Đến Danh sách đề tài</a></div>`;
            return;
        }
        box.innerHTML = prefs.map((p, i) => {
            const t = topicById(p.topic_id);
            const problem = problemOf(p);
            return `<div class="pref-slot${problem ? " has-problem" : ""}" data-index="${i}">
                <span class="pref-rank" id="rank-${i}">NV${i + 1}</span>
                <div class="pref-body">
                    <div>
                        <p class="pref-title" id="pref-title-${i}">${t ? esc(t.title) : "Đề tài không còn trong danh sách"}</p>
                        ${t ? `<p class="pref-topic-meta">${esc(ui.lecturerName(t.lecturer))} · ${esc(t.department_name)} · ${t.approved_count}/${t.max_students} sinh viên${t.required_skills ? ` · ${esc(t.required_skills)}` : ""}</p>` : ""}
                        ${problem ? `<p class="field-error">${esc(problem)}</p>` : ""}
                    </div>
                    <div class="field">
                        <label class="label" for="pref-msg-${i}">Ghi chú / đề xuất cho giảng viên <span class="muted text-sm">(không bắt buộc)</span></label>
                        <textarea class="textarea" id="pref-msg-${i}" data-msg="${i}" maxlength="${MSG_MAX}" rows="3" data-count="pref-count-${i}"
                            placeholder="Hướng làm hoặc ý tưởng bạn muốn đề xuất cho đề tài, kinh nghiệm, kỹ năng liên quan…">${esc(p.message)}</textarea>
                        <div class="field-foot"><span class="counter" id="pref-count-${i}"></span></div>
                    </div>
                </div>
                <div class="pref-actions">
                    <button type="button" class="btn btn-ghost btn-icon" data-move="${i}:-1" aria-label="Đưa NV${i + 1} lên trên" ${i === 0 ? "disabled" : ""}>${icon("chevronUp")}</button>
                    <button type="button" class="btn btn-ghost btn-icon" data-move="${i}:1" aria-label="Đưa NV${i + 1} xuống dưới" ${i === prefs.length - 1 ? "disabled" : ""}>${icon("chevronDown")}</button>
                    <button type="button" class="btn btn-ghost btn-icon" data-remove="${i}" aria-label="Bỏ NV${i + 1}">${icon("x")}</button>
                </div>
            </div>`;
        }).join("") + (prefs.length < MAX
            ? `<a class="pref-add" href="${topicsHref}">${icon("plus")}Chọn thêm đề tài ở Danh sách đề tài (còn ${MAX - prefs.length} nguyện vọng)</a>`
            : "");
        ui.bindCounters(box);
    }

    content.addEventListener("input", (e) => {
        const ta = e.target.closest("[data-msg]");
        if (ta) {
            prefs[Number(ta.dataset.msg)].message = ta.value;
            saveDraft();
        }
    });

    content.addEventListener("click", (e) => {
        const btn = e.target.closest("[data-remove], [data-move]");
        if (!btn || !document.getElementById("pref-list")) return;
        if (btn.dataset.remove) {
            const i = Number(btn.dataset.remove);
            prefs.splice(i, 1);
            renderSlots();
            saveDraft();
            const next = document.querySelector(`[data-remove="${Math.min(i, prefs.length - 1)}"]`);
            (next || document.querySelector(".pref-add, #pref-list .btn") || document.getElementById("save-btn")).focus();
        } else if (btn.dataset.move) {
            const [i, d] = btn.dataset.move.split(":").map(Number);
            [prefs[i], prefs[i + d]] = [prefs[i + d], prefs[i]];
            renderSlots();
            saveDraft();
            const target = document.querySelector(`[data-move="${i + d}:${d}"]`);
            (target && !target.disabled ? target : document.querySelector(`[data-move="${i + d}:${-d}"]`)).focus();
        }
    });

    async function save(e) {
        e.preventDefault();
        const form = e.target;
        GPM.clearErrors(form);
        const chosen = prefs.filter((p) => p.topic_id);
        if (!chosen.length) {
            GPM.formError(form, submitted.length
                ? "Chưa có đề tài nào để gửi. Muốn rút hết nguyện vọng đã gửi, bấm Huỷ ở từng dòng trong tab Nguyện vọng đã đăng ký."
                : "Chưa có đề tài nào. Chọn đề tài ở Danh sách đề tài trước.");
            return;
        }
        const bad = prefs.findIndex((p) => problemOf(p));
        if (bad >= 0) {
            GPM.formError(form, `NV${bad + 1}: ${problemOf(prefs[bad])}`);
            document.querySelector(`[data-remove="${bad}"]`).focus();
            return;
        }
        const btn = document.getElementById("save-btn");
        GPM.busy(btn, true);
        try {
            state = await GPM.data.registrations.save(chosen.map((p) => ({ topic_id: p.topic_id, message: p.message.trim() || null })));
            submitted = D.submitted(state.registrations);
            discardDraft();   // đã gửi: bản nháp không còn cần
            tab = "list";
            render();
            GPM.toast(`Đã gửi ${chosen.length} nguyện vọng cho giảng viên`);
        } catch (err) {
            GPM.busy(btn, false);
            GPM.formError(form, err.message);
            // Đề tài vừa đủ người trong lúc chọn: tải lại danh sách để cập nhật số chỗ
            if (/đủ số lượng/.test(err.message)) {
                catalog = (await GPM.data.topics.catalog().catch(() => ({ topics: catalog }))).topics;
                renderSlots();
            }
        }
    }

    load();
})();
