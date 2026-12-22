/*
  S4.2 — Báo cáo tiến độ
  - Sinh viên: nộp báo cáo theo mốc (file PDF/DOCX ≤ 20 MB hoặc link), nộp lại khi bị yêu cầu sửa (phiên bản mới)
  - GVHD (vai trò Giảng viên): xem, tải file, duyệt hoặc yêu cầu sửa (bắt buộc nhận xét)
  - CNBM, giáo vụ: chỉ xem lịch sử
  Báo cáo cuối kỳ (FINAL) không gắn mốc, chỉ nộp trong thời gian "Nộp báo cáo cuối kỳ" của đợt (Q15).
  Địa chỉ #p=<id> mở thẳng một nhóm (dùng cho link từ thông báo).
*/
(function () {
    const me = GPM.mountShell({ active: "reports", title: "Báo cáo tiến độ" });
    if (!me) return;
    const { esc, icon } = GPM;
    const ui = GPM.topicUI;
    const role = me.roles[0];

    const pickerBox = document.getElementById("picker");
    const content = document.getElementById("content");

    let overview = null;   // {period, projects}
    let data = null;       // {project, me_id, can_submit, can_review, milestones, final_window, reports}
    let currentId = null;
    let filter = "";       // "" | NONE | SUBMITTED | REVISION_REQUESTED | APPROVED

    const ACTIVE = ["IN_PROGRESS", "ELIGIBLE_FOR_DEFENSE"];
    const MAX_BYTES = 20 * 1024 * 1024;
    const PDF = "application/pdf";
    const DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document";

    /* ---------- Tiện ích ---------- */
    function fmtSize(bytes) {
        if (bytes == null) return "";
        if (bytes < 1024) return `${bytes} B`;
        if (bytes < 1024 * 1024) return `${Math.round(bytes / 1024)} KB`;
        return `${(bytes / 1024 / 1024).toFixed(1).replace(".", ",")} MB`;
    }

    /** Hiện link gọn: bỏ http(s)://, cắt bớt */
    const shortUrl = (url) => url.replace(/^https?:\/\//i, "").replace(/\/$/, "");

    /** Hết ngày của hạn mốc (hạn là ngày, nộp trong ngày vẫn đúng hạn) */
    const endOfDay = (dateStr) => GPM.toDate(`${String(dateStr).slice(0, 10)}T23:59:59`);

    const membersText = (p) => p.members.map((m) => m.full_name).join(", ");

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
        // Giảng viên: mở sẵn nhóm đầu tiên có báo cáo chờ duyệt
        const firstPending = role === "LECTURER" ? projects.find((p) => p.pending_reports) : null;
        currentId = projects.some((p) => p.id === fromHash) ? fromHash : (firstPending || projects[0]).id;
        renderPicker();
        loadDetail();
    }

    async function loadDetail({ keepScroll = false } = {}) {
        const y = window.scrollY;
        if (!keepScroll) content.innerHTML = ui.loading(6);
        try {
            data = await GPM.data.reports.list(currentId);
        } catch (err) {
            content.innerHTML = ui.errorBox(err);
            return;
        }
        const idx = overview.projects.findIndex((p) => p.id === currentId);
        if (idx >= 0) { overview.projects[idx] = data.project; renderPicker(); }
        render();
        if (keepScroll) window.scrollTo(0, y);
    }

    function subtitleFor(r) {
        if (r === "STUDENT") return "Nộp báo cáo cho từng mốc để giảng viên hướng dẫn đánh giá.";
        if (r === "LECTURER") return "Xem và duyệt báo cáo của các nhóm bạn hướng dẫn.";
        return "Xem báo cáo tiến độ các nhóm đồ án.";
    }

    function emptyOverview() {
        const text = {
            STUDENT: ["Bạn chưa có nhóm đồ án", `Khi được giảng viên nhận vào đề tài, bạn nộp báo cáo tiến độ ở đây. <a class="link" href="${GPM.pageHref("registration")}">Xem nguyện vọng của bạn</a>.`],
            LECTURER: ["Bạn chưa hướng dẫn nhóm nào trong đợt này", "Nhóm đồ án được tạo khi bạn nhận sinh viên vào đề tài của mình."],
        }[role] || ["Chưa có nhóm đồ án nào", "Nhóm đồ án được tạo khi giảng viên nhận sinh viên vào đề tài."];
        return `<section class="empty">${icon("fileText")}<h3>${text[0]}</h3><p>${text[1]}</p></section>`;
    }

    /* ---------- Chọn nhóm ---------- */
    function renderPicker() {
        const { projects } = overview;
        if (projects.length === 1) { pickerBox.innerHTML = ""; return; }
        if (projects.length <= 5) {
            pickerBox.innerHTML = `<div class="tabs project-picker" role="tablist" aria-label="Nhóm đồ án">${projects.map((p) => `
                <button type="button" class="tab" role="tab" data-project="${p.id}" aria-selected="${p.id === currentId}" title="${esc(p.topic_title)} — ${esc(membersText(p))}">
                    <span class="tab-label">${esc(p.topic_title)}</span>
                    ${p.pending_reports ? `<span class="tab-count is-warning" title="Báo cáo chờ duyệt">${p.pending_reports}</span>` : ""}
                </button>`).join("")}</div>`;
            return;
        }
        pickerBox.innerHTML = `<div class="project-select">
            <label class="label" for="project-select">Nhóm đồ án</label>
            <select class="select" id="project-select">${projects.map((p) => `
                <option value="${p.id}"${p.id === currentId ? " selected" : ""}>${esc(p.topic_title)} — ${esc(membersText(p))}${p.pending_reports ? ` (${p.pending_reports} chờ duyệt)` : ""}</option>`).join("")}
            </select></div>`;
    }

    function selectProject(id) {
        if (id === currentId) return;
        currentId = id;
        history.replaceState(null, "", `${location.pathname}${location.search}#p=${id}`);
        renderPicker();
        loadDetail();
    }

    /* ---------- Gom báo cáo theo mốc ---------- */
    /** -> [{key, kind: PROGRESS|FINAL, milestone|null, versions (mới nhất trước), latest, state}] */
    function groups() {
        const byVersion = (a, b) => b.version_no - a.version_no;
        const list = data.milestones.map((m) => {
            const versions = data.reports.filter((r) => r.report_type === "PROGRESS" && r.milestone_id === m.id).sort(byVersion);
            return { key: `m${m.id}`, kind: "PROGRESS", milestone: m, versions, latest: versions[0] || null };
        });
        const finals = data.reports.filter((r) => r.report_type === "FINAL").sort(byVersion);
        if (data.final_window || finals.length) {
            list.push({ key: "final", kind: "FINAL", milestone: null, versions: finals, latest: finals[0] || null });
        }
        list.forEach((g) => { g.state = g.latest ? g.latest.status : "NONE"; });
        return list;
    }

    /* ---------- Vẽ ---------- */
    function render() {
        const all = groups();
        content.innerHTML = `
            ${summaryHtml(data.project, all)}
            ${noticeHtml(data.project)}
            ${all.length ? toolbarHtml(all) : ""}
            <div id="board">${boardHtml(all)}</div>`;
    }

    function summaryHtml(p, all) {
        const count = (s) => all.filter((g) => g.state === s).length;
        const msGroups = all.filter((g) => g.kind === "PROGRESS");
        const submitted = msGroups.filter((g) => g.latest).length;
        return `<section class="project-summary" aria-labelledby="project-title">
            <div class="project-title-row">
                <h2 class="project-title" id="project-title">${esc(p.topic_title)}</h2>
                ${GPM.badge(GPM.PROJECT_STATUS, p.status)}
            </div>
            <div class="props">
                <span class="prop"><span class="prop-label">GVHD</span> ${esc(p.advisor.full_name)}</span>
                <span class="prop">${icon("users")}<span class="prop-label">Thành viên</span> ${esc(membersText(p))}</span>
            </div>
            <div class="props">
                <span class="prop"><span class="num">${submitted}/${msGroups.length}</span>&nbsp;mốc đã nộp báo cáo</span>
                ${count("SUBMITTED") ? `<span class="prop">${GPM.badge(GPM.REPORT_STATUS, "SUBMITTED")}&nbsp;<span class="num">${count("SUBMITTED")}</span></span>` : ""}
                ${count("REVISION_REQUESTED") ? `<span class="prop">${GPM.badge(GPM.REPORT_STATUS, "REVISION_REQUESTED")}&nbsp;<span class="num">${count("REVISION_REQUESTED")}</span></span>` : ""}
                ${count("APPROVED") ? `<span class="prop">${GPM.badge(GPM.REPORT_STATUS, "APPROVED")}&nbsp;<span class="num">${count("APPROVED")}</span></span>` : ""}
            </div>
        </section>`;
    }

    function noticeHtml(p) {
        let text = "";
        if (!ACTIVE.includes(p.status)) text = "Đồ án đã kết thúc: chỉ xem được báo cáo.";
        else if (role === "HEAD_OF_DEPT" || role === "ACADEMIC_STAFF") text = `Bạn đang xem với vai trò ${GPM.ROLE_LABELS[role]}: chỉ xem, không thay đổi được.`;
        else if (data.can_submit) text = "Mỗi mốc nộp một báo cáo, kèm ít nhất một file PDF/DOCX (tối đa 20 MB) hoặc link. Khi giảng viên yêu cầu sửa, bạn nộp lại thành phiên bản mới; bản cũ vẫn được giữ.";
        else if (role === "LECTURER" && !data.can_review) text = "Bạn không phải giảng viên hướng dẫn của nhóm này: chỉ xem.";
        return text ? `<div class="callout callout-info">${icon("info")}<div class="callout-body"><p>${esc(text)}</p></div></div>` : "";
    }

    function toolbarHtml(all) {
        const opts = [["", "Mọi mốc"], ["NONE", "Chưa nộp"], ["SUBMITTED", "Chờ duyệt"], ["REVISION_REQUESTED", "Cần sửa"], ["APPROVED", "Đã duyệt"]];
        const pending = all.filter((g) => g.state === "SUBMITTED").length;
        const note = data.can_review && pending ? `<span class="toolbar-note"><span class="num">${pending}</span> báo cáo chờ bạn duyệt</span>` : "";
        return `<div class="report-toolbar" role="group" aria-label="Lọc báo cáo">
            <select class="select select-sm" id="f-state" aria-label="Lọc theo trạng thái báo cáo">
                ${opts.map(([v, l]) => `<option value="${v}"${v === filter ? " selected" : ""}>${l}</option>`).join("")}
            </select>
            ${note}
        </div>`;
    }

    function boardHtml(all) {
        if (!all.length) {
            return `<section class="empty">${icon("flag")}<h3>Nhóm chưa có mốc tiến độ nào</h3>
                <p>Báo cáo tiến độ nộp theo mốc. ${role === "LECTURER" && data.can_review ? `Lập mốc ở trang <a class="link" href="${GPM.pageHref("progress")}#p=${currentId}">Mốc &amp; task</a>.` : "Giảng viên hướng dẫn chưa lập mốc cho nhóm."}</p></section>`;
        }
        const shown = all.filter((g) => !filter || g.state === filter);
        if (!shown.length) {
            return `<section class="empty">${icon("filter")}<h3>Không có mốc nào khớp bộ lọc</h3>
                <p><button type="button" class="link-btn" id="clear-filter">Bỏ lọc</button></p></section>`;
        }
        return shown.map(groupHtml).join("");
    }

    /** Trạng thái của mốc khi chưa có báo cáo */
    function emptyState(g) {
        if (g.kind === "FINAL") return "";
        return endOfDay(g.milestone.due_date) < new Date()
            ? '<span class="badge badge-warning">Chưa nộp · đã qua hạn</span>'
            : '<span class="badge">Chưa nộp</span>';
    }

    function finalWindowText(w) {
        if (!w) return "Đợt chưa đặt thời gian nộp báo cáo cuối kỳ";
        return `Nộp từ <span class="num">${GPM.fmtDateTime(w.start_at)}</span> đến <span class="num">${GPM.fmtDateTime(w.end_at)}</span>`;
    }

    function groupHtml(g) {
        const isFinal = g.kind === "FINAL";
        const title = isFinal ? "Báo cáo cuối kỳ" : g.milestone.title;
        const w = data.final_window;
        const meta = isFinal
            ? `<span>${finalWindowText(w)}</span>${w ? (w.is_open ? '<span class="badge badge-success">Đang mở</span>' : `<span class="badge">${new Date() < GPM.toDate(w.start_at) ? "Chưa mở" : "Đã đóng"}</span>`) : ""}`
            : `<span>Hạn <span class="num">${GPM.fmtDate(g.milestone.due_date)}</span></span>`;
        const state = g.latest ? GPM.badge(GPM.REPORT_STATUS, g.state) : emptyState(g);
        const count = g.versions.length > 1 ? `<span><span class="num">${g.versions.length}</span> phiên bản</span>` : "";
        const [latest, ...older] = g.versions;
        return `<section class="ms${g.state === "SUBMITTED" ? " is-pending" : ""}" aria-labelledby="rp-${g.key}">
            <header class="ms-head">
                <div>
                    <h3 class="ms-title" id="rp-${g.key}">${esc(title)}</h3>
                    <div class="ms-meta">${meta}${count}${state}</div>
                    ${!isFinal && g.milestone.description ? `<p class="ms-desc">${esc(g.milestone.description)}</p>` : ""}
                </div>
                ${actionsHtml(g)}
            </header>
            ${latest ? versionHtml(latest, true) : `<p class="ms-empty">${isFinal ? "Nhóm chưa nộp báo cáo cuối kỳ." : "Nhóm chưa nộp báo cáo cho mốc này."}</p>`}
            ${older.length ? `<details class="rv-older">
                <summary>Xem ${older.length} phiên bản trước</summary>
                ${older.map((r) => versionHtml(r, false)).join("")}
            </details>` : ""}
        </section>`;
    }

    /** Nút bên phải tiêu đề mốc: SV nộp / nộp lại (mờ kèm lý do khi không được), GV duyệt */
    function actionsHtml(g) {
        if (data.can_review && g.kind === "FINAL" && g.state === "APPROVED") {
            const eligible = data.project.status === "ELIGIBLE_FOR_DEFENSE";
            if (eligible && !data.can_revoke_eligibility) {
                return `<div class="ms-side"><p class="hint">${icon("lock", "icon-sm")} Đã xếp hội đồng. Liên hệ Giáo vụ nếu cần điều chỉnh.</p></div>`;
            }
            return `<div class="ms-side"><button type="button" class="btn btn-sm${eligible ? " btn-secondary" : ""}"
                data-eligibility="${eligible ? "revoke" : "confirm"}">${eligible ? "Thu hồi xác nhận" : "Xác nhận đủ điều kiện bảo vệ"}</button></div>`;
        }
        if (data.can_review && g.state === "SUBMITTED") {
            return `<div class="ms-side"><button type="button" class="btn btn-sm" data-review="${g.latest.id}">${icon("check", "icon-sm")}Duyệt báo cáo</button></div>`;
        }
        if (!data.can_submit) return "";
        const reason = submitBlock(g);
        const label = g.latest ? "Nộp lại" : "Nộp báo cáo";
        if (reason) {
            return `<div class="ms-side">
                <button type="button" class="btn btn-secondary btn-sm" disabled aria-describedby="why-${g.key}">${icon("upload", "icon-sm")}${label}</button>
                <p class="hint" id="why-${g.key}">${esc(reason)}</p>
            </div>`;
        }
        return `<div class="ms-side"><button type="button" class="btn btn-sm${g.latest ? "" : " btn-secondary"}" data-submit="${g.key}">${icon("upload", "icon-sm")}${label}</button></div>`;
    }

    /** Lý do không nộp được (R8, R11), null = nộp được */
    function submitBlock(g) {
        if (g.state === "SUBMITTED") return "Đang chờ giảng viên duyệt, chưa nộp thêm được.";
        if (g.state === "APPROVED") return "Báo cáo đã được duyệt.";
        if (g.kind === "FINAL") {
            const w = data.final_window;
            if (!w) return "Đợt chưa mở thời gian nộp báo cáo cuối kỳ.";
            if (!w.is_open) return new Date() < GPM.toDate(w.start_at) ? `Mở nộp từ ${GPM.fmtDateTime(w.start_at)}.` : "Đã hết thời gian nộp báo cáo cuối kỳ.";
        }
        return null;
    }

    function versionHtml(r, isLatest) {
        const pending = r.status === "SUBMITTED";
        return `<article class="rv${isLatest ? " is-latest" : ""}${pending && isLatest ? " is-pending" : ""}">
            <div class="rv-head">
                <span class="rv-version">Lần ${r.version_no}</span>
                <span class="rv-title">${esc(r.title)}</span>
                ${GPM.badge(GPM.REPORT_STATUS, r.status)}
                ${r.is_late ? '<span class="badge badge-warning">Nộp muộn</span>' : ""}
            </div>
            <div class="rv-meta">
                <span>${icon("user")}${esc(r.submitted_by.full_name)}</span>
                <span>${icon("clock")}<span class="num">${GPM.fmtDateTime(r.submitted_at)}</span></span>
            </div>
            ${r.content ? `<p class="rv-content">${esc(r.content)}</p>` : ""}
            ${r.attachments.length ? `<div class="att-list">${r.attachments.map(attHtml).join("")}</div>` : ""}
            ${r.reviewed_by ? feedbackHtml(r) : ""}
        </article>`;
    }

    function attHtml(a) {
        if (a.kind === "LINK") {
            return `<a class="att" href="${esc(a.url)}" target="_blank" rel="noopener noreferrer" title="${esc(a.url)}">
                ${icon("link")}<span class="att-name">${esc(shortUrl(a.url))}</span></a>`;
        }
        return `<button type="button" class="att" data-att="${a.id}" title="Tải ${esc(a.file_name)}">
            ${icon("fileText")}<span class="att-name">${esc(a.file_name)}</span><span class="att-size">${fmtSize(a.file_size_bytes)}</span></button>`;
    }

    function feedbackHtml(r) {
        const tone = r.status === "APPROVED" ? "callout-success" : "callout-warning";
        const ic = r.status === "APPROVED" ? "check" : "alert";
        const who = `${r.status === "APPROVED" ? "Đã duyệt" : "Yêu cầu sửa"} · ${esc(r.reviewed_by.full_name)} · <span class="num">${GPM.fmtDateTime(r.reviewed_at)}</span>`;
        return `<div class="callout ${tone} rv-feedback">${icon(ic)}<div class="callout-body">
            <p class="rv-feedback-who">${who}</p>
            ${r.feedback ? `<p>${esc(r.feedback)}</p>` : ""}
        </div></div>`;
    }

    /* ---------- Nộp / nộp lại ---------- */
    function openSubmitForm(g) {
        const isFinal = g.kind === "FINAL";
        const prev = g.latest;   // có = nộp lại sau khi bị yêu cầu sửa
        const due = isFinal ? (data.final_window ? GPM.toDate(data.final_window.end_at) : null) : endOfDay(g.milestone.due_date);
        const late = due && due < new Date();
        const where = isFinal
            ? `Báo cáo cuối kỳ · hạn <span class="num">${data.final_window ? GPM.fmtDateTime(data.final_window.end_at) : "—"}</span>`
            : `${esc(g.milestone.title)} · hạn <span class="num">${GPM.fmtDate(g.milestone.due_date)}</span>`;
        const files = [];   // File[]
        const links = [];   // string[]

        const close = GPM.openModal({
            title: prev ? `Nộp lại báo cáo (lần ${prev.version_no + 1})` : (isFinal ? "Nộp báo cáo cuối kỳ" : "Nộp báo cáo tiến độ"),
            size: "lg",
            body: `<form class="form-stack" id="report-form" novalidate>
                <p class="hint">${where}</p>
                ${prev && prev.feedback ? `<div class="callout callout-warning">${icon("alert")}<div class="callout-body">
                    <p class="rv-feedback-who">Nhận xét của ${esc(prev.reviewed_by.full_name)} cho lần ${prev.version_no}</p><p>${esc(prev.feedback)}</p></div></div>` : ""}
                ${late ? `<div class="callout callout-warning">${icon("clock")}<div class="callout-body"><p>Đã qua hạn ${isFinal ? "nộp" : "của mốc"}: báo cáo vẫn được nhận nhưng ghi <strong>Nộp muộn</strong>.</p></div></div>` : ""}
                <div class="field">
                    <label class="label" for="rp-title">Tiêu đề <span class="required" aria-hidden="true">*</span></label>
                    <input class="input" id="rp-title" name="title" maxlength="255" value="${esc(prev ? prev.title : "")}" placeholder="${isFinal ? "Ví dụ: Báo cáo đồ án tốt nghiệp (bản cuối)" : "Ví dụ: Báo cáo tuần 10: Đăng ký nguyện vọng"}">
                </div>
                <div class="field">
                    <label class="label" for="rp-content">Nội dung</label>
                    <textarea class="textarea" id="rp-content" name="content" rows="4" maxlength="5000" data-count="rp-content-count" placeholder="${prev ? "Đã sửa những gì theo nhận xét của giảng viên" : "Đã làm được gì, còn vướng gì"}"></textarea>
                    <div class="field-foot"><span></span><span class="counter" id="rp-content-count"></span></div>
                </div>
                <fieldset class="field">
                    <legend class="label">Đính kèm <span class="required" aria-hidden="true">*</span></legend>
                    <div class="att-pick" id="att-pick">
                        <label class="dropzone" id="rp-drop">
                            ${icon("upload")}
                            <span class="dropzone-title">Chọn hoặc kéo thả file vào đây</span>
                            <span class="hint">PDF hoặc DOCX, mỗi file tối đa 20 MB</span>
                            <input type="file" id="rp-files" multiple accept=".pdf,.docx,${PDF},${DOCX}" aria-describedby="rp-files-error">
                        </label>
                        <div id="rp-file-list" class="att-chips"></div>
                        <div class="link-add">
                            <input class="input" type="url" id="rp-link" inputmode="url" placeholder="Hoặc dán link GitHub, Figma… (https://…)" aria-label="Link đính kèm">
                            <button type="button" class="btn btn-secondary" id="rp-link-add">${icon("plus", "icon-sm")}Thêm link</button>
                        </div>
                        <div id="rp-link-list" class="att-chips"></div>
                    </div>
                    <p class="field-error" id="rp-files-error" hidden></p>
                </fieldset>
            </form>`,
            actions: [
                { label: "Huỷ", variant: "secondary" },
                { label: prev ? "Nộp lại" : "Nộp báo cáo", onClick: () => form.requestSubmit() },
            ],
        });

        const form = document.getElementById("report-form");
        const fileInput = document.getElementById("rp-files");
        const drop = document.getElementById("rp-drop");
        const linkInput = document.getElementById("rp-link");
        const attError = document.getElementById("rp-files-error");
        ui.bindCounters(form);

        function showAttError(msg) {
            attError.textContent = msg || "";
            attError.hidden = !msg;
            document.getElementById("att-pick").toggleAttribute("aria-invalid", !!msg);
        }

        function renderAttachments() {
            document.getElementById("rp-file-list").innerHTML = files.map((f, i) => `
                <div class="file-chip">${icon("fileText")}<span class="file-chip-name">${esc(f.name)}</span>
                    <span class="att-size">${fmtSize(f.size)}</span>
                    <button type="button" class="btn btn-ghost btn-icon btn-sm" data-remove-file="${i}" aria-label="Bỏ file ${esc(f.name)}">${icon("x", "icon-sm")}</button>
                </div>`).join("");
            document.getElementById("rp-link-list").innerHTML = links.map((u, i) => `
                <div class="file-chip">${icon("link")}<span class="file-chip-name">${esc(u)}</span>
                    <button type="button" class="btn btn-ghost btn-icon btn-sm" data-remove-link="${i}" aria-label="Bỏ link ${esc(u)}">${icon("x", "icon-sm")}</button>
                </div>`).join("");
        }

        /** Kiểm tra trước ở trình duyệt; backend vẫn kiểm tra lại theo nội dung file (C5) */
        function addFiles(list) {
            const errors = [];
            Array.from(list).forEach((f) => {
                const okType = [PDF, DOCX].includes(f.type) || /\.(pdf|docx)$/i.test(f.name);
                if (!okType) errors.push(`"${f.name}" không phải PDF hoặc DOCX.`);
                else if (f.size > MAX_BYTES) errors.push(`"${f.name}" lớn hơn 20 MB (${fmtSize(f.size)}).`);
                else if (files.some((x) => x.name === f.name && x.size === f.size)) { /* đã chọn rồi */ }
                else files.push(f);
            });
            showAttError(errors.join(" "));
            renderAttachments();
        }

        function addLink() {
            const url = linkInput.value.trim();
            if (!url) return true;
            if (!/^https?:\/\/\S+\.\S+/i.test(url)) {
                showAttError("Link phải bắt đầu bằng http:// hoặc https://");
                linkInput.focus();
                return false;
            }
            if (!links.includes(url)) links.push(url);
            linkInput.value = "";
            showAttError("");
            renderAttachments();
            return true;
        }

        fileInput.addEventListener("change", () => { addFiles(fileInput.files); fileInput.value = ""; });
        ["dragenter", "dragover"].forEach((t) => drop.addEventListener(t, (e) => { e.preventDefault(); drop.classList.add("is-dragover"); }));
        ["dragleave", "drop"].forEach((t) => drop.addEventListener(t, (e) => { e.preventDefault(); drop.classList.remove("is-dragover"); }));
        drop.addEventListener("drop", (e) => addFiles(e.dataTransfer.files));
        document.getElementById("rp-link-add").addEventListener("click", addLink);
        linkInput.addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); addLink(); } });
        form.addEventListener("click", (e) => {
            const btn = e.target.closest("button");
            if (!btn) return;
            if (btn.dataset.removeFile) { files.splice(Number(btn.dataset.removeFile), 1); renderAttachments(); }
            if (btn.dataset.removeLink) { links.splice(Number(btn.dataset.removeLink), 1); renderAttachments(); }
        });

        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            GPM.clearErrors(form);
            const f = form.elements;
            const title = f.title.value.trim();
            let bad = null;
            if (title.length < 3) { GPM.setFieldError(f.title, "Tiêu đề cần ít nhất 3 ký tự"); bad = f.title; }
            // Link đang gõ dở mà chưa bấm "Thêm link" thì thêm luôn
            if (!addLink()) bad = bad || linkInput;
            else if (!files.length && !links.length) { showAttError("Cần ít nhất 1 file hoặc link đính kèm."); bad = bad || fileInput; }
            if (bad) { bad.focus(); return; }

            const btn = document.querySelector(".modal-footer .btn:last-child");
            GPM.busy(btn, true);
            try {
                await GPM.data.reports.submit(currentId, {
                    report_type: g.kind,
                    milestone_id: isFinal ? null : g.milestone.id,
                    title,
                    content: f.content.value.trim() || null,
                    links: [...links],
                    files: [...files],
                });
                close();
                GPM.toast(prev ? "Đã nộp lại báo cáo. Giảng viên sẽ nhận được thông báo." : "Đã nộp báo cáo. Giảng viên sẽ nhận được thông báo.");
                loadDetail({ keepScroll: true });
            } catch (err) {
                GPM.busy(btn, false);
                GPM.formError(form, err.message);
            }
        });
    }

    /* ---------- GV duyệt ---------- */
    function openReviewForm(report) {
        const g = groups().find((x) => x.latest && x.latest.id === report.id);
        const isFinal = report.report_type === "FINAL";
        const alreadyEligible = Boolean(data && data.project && data.project.status === "ELIGIBLE_FOR_DEFENSE");
        const where = isFinal ? "Báo cáo cuối kỳ" : (g && g.milestone ? g.milestone.title : "");
        const close = GPM.openModal({
            title: "Duyệt báo cáo",
            size: "lg",
            body: `<form class="form-stack" id="review-form" novalidate>
                <div class="review-head">
                    <p class="hint">${esc(where)} · lần ${report.version_no}</p>
                    <p class="rv-title">${esc(report.title)}</p>
                    <div class="rv-meta">
                        <span>${icon("user")}${esc(report.submitted_by.full_name)}</span>
                        <span>${icon("clock")}<span class="num">${GPM.fmtDateTime(report.submitted_at)}</span></span>
                        ${report.is_late ? '<span class="badge badge-warning">Nộp muộn</span>' : ""}
                    </div>
                    ${report.attachments.length ? `<div class="att-list">${report.attachments.map(attHtml).join("")}</div>` : ""}
                </div>
                <fieldset class="field">
                    <legend class="label">Kết quả <span class="required" aria-hidden="true">*</span></legend>
                    <div class="choice-group" id="rv-decision" tabindex="-1">
                        <label class="choice"><input type="radio" name="decision" value="APPROVED" checked> Duyệt</label>
                        <label class="choice"><input type="radio" name="decision" value="REVISION_REQUESTED"> Yêu cầu sửa</label>
                    </div>
                </fieldset>
                ${isFinal ? `<div class="field" id="rv-eligible-field">
                    <label class="checkbox" for="rv-eligible">
                        <input type="checkbox" id="rv-eligible" name="mark_eligible"${alreadyEligible ? " checked disabled" : ""}>
                        <span>Xác nhận đồ án đủ điều kiện bảo vệ</span>
                    </label>
                    <p class="hint">${alreadyEligible
                        ? "Đồ án đã ở trạng thái đủ điều kiện bảo vệ."
                        : "Khi chọn, đồ án chuyển sang trạng thái Đủ điều kiện bảo vệ để giáo vụ xếp lịch hội đồng."}</p>
                </div>` : ""}
                <div class="field">
                    <label class="label" for="rv-feedback">Nhận xét <span class="required" aria-hidden="true" id="rv-required" hidden>*</span></label>
                    <textarea class="textarea" id="rv-feedback" name="feedback" rows="4" maxlength="2000" data-count="rv-feedback-count" placeholder="Không bắt buộc khi duyệt"></textarea>
                    <div class="field-foot"><p class="hint">Cả nhóm nhận được thông báo kèm nhận xét.</p><span class="counter" id="rv-feedback-count"></span></div>
                </div>
            </form>`,
            actions: [
                { label: "Huỷ", variant: "secondary" },
                { label: "Duyệt", onClick: () => form.requestSubmit() },
            ],
        });
        const form = document.getElementById("review-form");
        const submitBtn = document.querySelector(".modal-footer .btn:last-child");
        const feedback = form.elements.feedback;
        const eligibleField = document.getElementById("rv-eligible-field");
        const eligibleInput = document.getElementById("rv-eligible");
        ui.bindCounters(form);

        form.addEventListener("click", (e) => {
            const btn = e.target.closest("[data-att]");
            if (btn) download(report.attachments.find((a) => a.id === Number(btn.dataset.att)));
        });
        form.addEventListener("change", (e) => {
            if (e.target.name !== "decision") return;
            const revise = e.target.value === "REVISION_REQUESTED";
            document.getElementById("rv-required").hidden = !revise;
            if (eligibleField) eligibleField.hidden = revise;
            if (revise && eligibleInput && !alreadyEligible) eligibleInput.checked = false;
            feedback.placeholder = revise ? "Nhóm cần sửa hoặc bổ sung gì" : "Không bắt buộc khi duyệt";
            submitBtn.textContent = revise ? "Yêu cầu sửa" : "Duyệt";
            GPM.setFieldError(feedback, "");
        });

        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            GPM.clearErrors(form);
            const decision = form.elements.decision.value;
            const text = feedback.value.trim();
            if (decision === "REVISION_REQUESTED" && !text) {
                GPM.setFieldError(feedback, "Nhập nhận xét để nhóm biết cần sửa gì");
                feedback.focus();
                return;
            }
            const markEligible = isFinal && decision === "APPROVED"
                && Boolean(eligibleInput && !eligibleInput.disabled && eligibleInput.checked);
            GPM.busy(submitBtn, true);
            try {
                await GPM.data.reports.review(report.id, { decision, feedback: text || null, mark_eligible: markEligible });
                close();
                GPM.toast(
                    decision === "APPROVED"
                        ? (markEligible ? "Đã duyệt báo cáo và xác nhận đồ án đủ điều kiện bảo vệ" : "Đã duyệt báo cáo")
                        : "Đã gửi yêu cầu sửa cho nhóm",
                );
                loadDetail({ keepScroll: true });
            } catch (err) {
                GPM.busy(submitBtn, false);
                GPM.formError(form, err.message);
            }
        });
    }

    async function changeEligibility(btn) {
        const project = data.project;
        const eligible = btn.dataset.eligibility === "confirm";
        const ok = await GPM.confirm({
            title: eligible ? "Xác nhận đủ điều kiện bảo vệ?" : "Thu hồi xác nhận đủ điều kiện bảo vệ?",
            message: eligible
                ? `Giáo vụ có thể xếp đồ án “${project.topic_title}” vào hội đồng. Sau khi xếp, bạn không thể thu hồi xác nhận.`
                : `Đồ án “${project.topic_title}” sẽ trở về trạng thái đang thực hiện. Báo cáo cuối kỳ vẫn được duyệt và bạn có thể xác nhận lại sau.`,
            confirmLabel: eligible ? "Xác nhận" : "Thu hồi",
            danger: !eligible,
        });
        if (!ok || currentId !== project.id) return;
        btn.disabled = true;
        try {
            await GPM.data.reports.setEligibility(project.id, eligible);
            GPM.toast(eligible ? "Đã xác nhận đủ điều kiện bảo vệ" : "Đã thu hồi xác nhận");
        } catch (err) {
            GPM.toast(err.message, "danger", 6000);
        } finally {
            if (currentId === project.id) await loadDetail({ keepScroll: true });
        }
    }

    async function download(att) {
        if (!att) return;
        try {
            await GPM.data.reports.download(att);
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
        if (e.target.id !== "f-state") return;
        filter = e.target.value;
        document.getElementById("board").innerHTML = boardHtml(groups());
    });

    content.addEventListener("click", (e) => {
        const btn = e.target.closest("button");
        if (!btn) return;
        if (btn.id === "clear-filter") {
            filter = "";
            render();
        } else if (btn.dataset.submit) {
            openSubmitForm(groups().find((g) => g.key === btn.dataset.submit));
        } else if (btn.dataset.eligibility) {
            changeEligibility(btn);
        } else if (btn.dataset.review) {
            openReviewForm(data.reports.find((r) => r.id === Number(btn.dataset.review)));
        } else if (btn.dataset.att) {
            const att = data.reports.flatMap((r) => r.attachments).find((a) => a.id === Number(btn.dataset.att));
            download(att);
        }
    });

    loadOverview();
})();
