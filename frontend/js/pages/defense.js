/* S5.2 — Lịch bảo vệ: sinh viên xem lượt của mình (+ điểm khi đã chốt); giảng viên xem các hội đồng liên quan */
(function () {
    const me = GPM.mountShell({ active: "defense", title: "Lịch bảo vệ" });
    if (!me) return;
    const { esc, icon } = GPM;
    const ui = GPM.topicUI;
    const dui = GPM.defenseUI;
    const content = document.getElementById("content");
    const statusBox = document.getElementById("status");

    async function load() {
        statusBox.innerHTML = ui.loading(3);
        let data;
        try {
            data = await GPM.data.defense.mine();
        } catch (err) {
            statusBox.innerHTML = ui.errorBox(err);
            return;
        }
        statusBox.innerHTML = "";
        const win = data.period.defense;
        document.getElementById("subtitle").textContent = `${data.period.name}${win ? ` · Mốc bảo vệ ${GPM.fmtRange(win.start_at, win.end_at)}` : ""}. Chỉ hiện lịch đã được Chủ nhiệm bộ môn chốt.`;
        content.innerHTML = data.role === "STUDENT" ? studentView(data.item) : lecturerView(data.items);
    }

    function scoreBox(label, value, sub) {
        return `<div class="stat"><p class="stat-label">${label}</p><p class="stat-value num">${value === null || value === undefined ? "—" : Number(value).toFixed(label === "Điểm đồ án" ? 1 : 2).replace(/(\.\d)0$/, "$1")}</p>${sub ? `<p class="stat-note">${sub}</p>` : ""}</div>`;
    }

    function studentView(item) {
        if (!item) {
            return `<section class="empty">${icon("calendar")}<h3>Chưa có lịch bảo vệ chính thức</h3>
                <p>Lịch hiện ở đây khi giáo vụ xếp đồ án của bạn vào hội đồng và Chủ nhiệm bộ môn chốt. Bạn sẽ nhận thông báo.</p></section>`;
        }
        const c = item.council;
        const result = item.result
            ? `<section class="card"><div class="card-body stack">
                <h2 class="section-title">Kết quả bảo vệ</h2>
                <div class="grid grid-3 score-grid">
                    ${scoreBox("Điểm hướng dẫn", item.result.advisor_score, esc(item.advisor.full_name))}
                    ${scoreBox("Điểm phản biện", item.result.reviewer_score, esc(item.reviewer.full_name))}
                    ${scoreBox("Điểm bảo vệ", item.result.council_score, "Trung bình thành viên hội đồng")}
                </div>
                <div class="final-box"><span>Điểm đồ án tốt nghiệp</span><strong class="num">${item.result.final_score.toFixed(1)}</strong></div>
                <p class="hint">Điểm đồ án = trung bình cộng điểm hướng dẫn, phản biện và bảo vệ.</p>
                ${item.result.advisor_comment ? `<p class="text-sm"><span class="muted">Nhận xét của GVHD:</span> ${esc(item.result.advisor_comment)}</p>` : ""}
                ${item.result.reviewer_comment ? `<p class="text-sm"><span class="muted">Nhận xét phản biện:</span> ${esc(item.result.reviewer_comment)}</p>` : ""}
            </div></section>`
            : `<div class="callout callout-info">${icon("info")}<div class="callout-body"><p>Điểm hiện ở đây sau khi Chủ tịch hội đồng chốt điểm.</p></div></div>`;
        return `<section class="card defense-card"><div class="card-body stack">
                <div class="topic-card-title"><h2 class="topic-title">${esc(item.project.topic_title)}</h2>${GPM.badge(GPM.COUNCIL_STATUS, c.status)}</div>
                <div class="defense-when">
                    <div><p class="stat-label">Thời gian</p><p class="defense-big num">${dui.hm(item.session.start_at)}–${dui.hm(item.session.end_at)}</p><p class="text-sm">${GPM.fmtDate(item.session.start_at)} · lượt ${item.session.order_no}</p></div>
                    <div><p class="stat-label">Phòng</p><p class="defense-big">${esc(c.room_code)}</p><p class="text-sm">${esc(c.room_name || "")}</p></div>
                    <div><p class="stat-label">Hội đồng</p><p class="defense-big mono">${esc(c.code)}</p><p class="text-sm">${esc(c.name)}</p></div>
                </div>
                <dl class="defense-dl">
                    <dt>Sinh viên</dt><dd>${item.project.students.map((s) => esc(s.full_name)).join(", ")}</dd>
                    <dt>GV hướng dẫn</dt><dd>${esc(item.advisor.full_name)}</dd>
                    <dt>GV phản biện</dt><dd>${esc(item.reviewer.full_name)}</dd>
                    <dt>Thành viên hội đồng</dt><dd><ul class="plain-list">${item.members.map((m) => `<li>${esc(m.full_name)} <span class="muted text-sm">· ${esc(m.role_label)}</span></li>`).join("")}</ul></dd>
                </dl>
            </div></section>${result}`;
    }

    function lecturerView(items) {
        if (!items.length) {
            return `<section class="empty">${icon("calendar")}<h3>Bạn chưa có lịch bảo vệ nào</h3>
                <p>Lịch hiện ở đây khi bạn là thành viên hội đồng, GV phản biện hoặc GVHD của một đồ án trong hội đồng đã chốt.</p></section>`;
        }
        const anyGrading = items.some((i) => i.sessions.some((s) => s.my_roles.length) && i.council.status === "APPROVED");
        return (anyGrading ? `<div class="callout callout-info">${icon("listChecks")}<div class="callout-body">
                <p>Chấm điểm hướng dẫn, phản biện và bảo vệ ở trang <a href="${GPM.pageHref("grading")}">Chấm điểm</a>.</p></div></div>` : "")
            + items.map((i) => {
                const c = i.council;
                return `<article class="topic-card council-card">
                    <div class="topic-card-head"><div class="topic-card-title">
                        <h2 class="topic-title"><span class="mono">${esc(c.code)}</span> · ${esc(c.name)}</h2>
                        ${GPM.badge(GPM.COUNCIL_STATUS, c.status)}
                        ${i.my_member_role ? `<span class="badge badge-plain">Bạn: ${esc(GPM.COUNCIL_ROLE[i.my_member_role])}</span>` : ""}
                    </div></div>
                    <div class="props">
                        <span class="prop">${icon("calendar")}<span class="num">${dui.when(c.start_at, c.end_at)}</span></span>
                        <span class="prop"><span class="prop-label">Phòng</span> ${esc(c.room_code)}</span>
                    </div>
                    <div class="props">${dui.memberLine(i.members)}</div>
                    <div class="table-wrap"><table class="table table-stack sessions-table">
                        <thead><tr><th scope="col">#</th><th scope="col">Giờ</th><th scope="col">Đề tài · sinh viên</th><th scope="col">GVHD / phản biện</th><th scope="col">Vai trò của bạn</th></tr></thead>
                        <tbody>${i.sessions.map((s) => `<tr>
                            <td class="num">${s.order_no}</td>
                            <td data-label="Giờ" class="num">${dui.hm(s.start_at)}–${dui.hm(s.end_at)}</td>
                            <td><div class="cell-main">${esc(s.project.topic_title)}</div><div class="cell-sub">${s.project.students.map((x) => esc(x.full_name)).join(", ")}</div></td>
                            <td data-label="GVHD / PB">${esc(s.advisor.full_name)}<div class="cell-sub">PB: ${esc(s.reviewer.full_name)}</div></td>
                            <td data-label="Vai trò">${s.my_roles.map((r) => GPM.badge(GPM.GRADE_ROLE, r)).join(" ") || '<span class="muted text-sm">—</span>'}</td>
                        </tr>`).join("")}</tbody></table></div>
                </article>`;
            }).join("");
    }

    load();
})();
