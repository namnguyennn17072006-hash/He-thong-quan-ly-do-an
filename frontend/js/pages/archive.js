/* S2.4 — Xem học kỳ cũ (chỉ đọc) */
(function () {
    const me = GPM.mountShell({ active: "archive", title: "Học kỳ cũ" });
    if (!me) return;
    const { esc, icon } = GPM;

    const select = document.getElementById("semester");
    const content = document.getElementById("content");
    const currentLink = document.getElementById("current-link");
    // Điểm của sinh viên khác không hiện cho tài khoản sinh viên
    const canSeeScores = (me.allRoles || me.roles).some((role) => role !== "STUDENT");
    const groupScore = new Intl.NumberFormat("vi-VN", { minimumFractionDigits: 1, maximumFractionDigits: 2 });

    let semesters = [];
    let data = { topics: [], projects: [] };
    let tab = "topics";
    let query = "";

    async function init() {
        content.innerHTML = `<section class="stack" aria-busy="true" aria-label="Đang tải">${'<span class="skeleton"></span>'.repeat(4)}</section>`;
        try {
            semesters = (await GPM.data.semesters.list())
                .sort((a, b) => GPM.toDate(b.start_date) - GPM.toDate(a.start_date));
        } catch (err) {
            content.innerHTML = `<div class="alert alert-danger" role="alert">${icon("alert")}<p>${esc(err.message)}</p></div>`;
            return;
        }

        const current = semesters.find((s) => s.is_current);
        if (current) {
            currentLink.hidden = false;
            currentLink.href = GPM.pageHref("topics");
            currentLink.innerHTML = `${icon("book")}
                <span class="shortcut-current-text">
                    <span class="shortcut-current-title">Đề tài của ${esc(current.name)}</span>
                    <span class="shortcut-current-sub">Học kỳ đang diễn ra — xem danh sách đề tài đang mở đăng ký</span>
                </span>${icon("chevronRight", "icon-sm")}`;
        }

        const past = semesters.filter((s) => s.is_archived);
        if (!past.length) {
            select.disabled = true;
            select.innerHTML = "<option>Chưa có học kỳ cũ</option>";
            content.innerHTML = `<section class="empty">${icon("archive")}
                <h3>Chưa có học kỳ nào đã kết thúc</h3>
                <p>Học kỳ sẽ xuất hiện ở đây sau ngày kết thúc.</p></section>`;
            return;
        }

        select.innerHTML = past.map((s) => `<option value="${s.id}">${esc(s.name)} (${esc(s.code)})</option>`).join("");
        // Cho phép mở thẳng một học kỳ: archive.html?semester=2
        const wanted = Number(new URLSearchParams(location.search).get("semester"));
        if (past.some((s) => s.id === wanted)) select.value = String(wanted);
        select.addEventListener("change", () => loadSemester(Number(select.value)));
        loadSemester(Number(select.value));
    }

    async function loadSemester(id) {
        content.innerHTML = `<section class="stack" aria-busy="true" aria-label="Đang tải">${'<span class="skeleton"></span>'.repeat(4)}</section>`;
        try {
            data = await GPM.data.semesters.archive(id);
        } catch (err) {
            content.innerHTML = `<div class="alert alert-danger" role="alert">${icon("alert")}<p>${esc(err.message)}</p></div>`;
            return;
        }
        query = "";
        render(semesters.find((s) => s.id === id));
    }

    function render(semester) {
        const periods = semester.periods.length
            ? semester.periods.map((p) => `<div class="period">
                    <div class="period-head"><div>
                        <p class="period-name">${esc(p.name)}</p>
                        ${p.description ? `<p class="period-desc">${esc(p.description)}</p>` : ""}
                    </div></div>
                    ${GPM.renderTimeline(p.milestones)}
                </div>`).join("")
            : '<p class="text-sm muted">Học kỳ này không có đợt đồ án.</p>';

        content.innerHTML = `
            <section class="sem-block" aria-labelledby="sem-title">
                <div class="sem-head">
                    <div class="semester-title"><h2 id="sem-title">${esc(semester.name)}</h2><span class="badge">Đã kết thúc</span></div>
                </div>
                <div class="props">
                    <span class="prop"><span class="prop-label">Mã</span> <span class="num">${esc(semester.code)}</span></span>
                    <span class="prop">${icon("calendar")}<span class="num">${GPM.fmtDate(semester.start_date)} – ${GPM.fmtDate(semester.end_date)}</span></span>
                    <span class="prop"><span class="prop-label">Đề tài</span> <span class="num">${data.topics.length}</span></span>
                    <span class="prop"><span class="prop-label">Đồ án</span> <span class="num">${data.projects.length}</span></span>
                </div>
                <div class="sem-periods">${periods}</div>
            </section>
            <section class="card">
                <div class="tabs" role="tablist" aria-label="Dữ liệu học kỳ">
                    <button type="button" class="tab" role="tab" id="tab-topics" aria-controls="panel" data-tab="topics">Đề tài <span class="tab-count">${data.topics.length}</span></button>
                    <button type="button" class="tab" role="tab" id="tab-projects" aria-controls="panel" data-tab="projects">Đồ án <span class="tab-count">${data.projects.length}</span></button>
                </div>
                <div class="tab-panel" id="panel" role="tabpanel">
                    <div class="toolbar">
                        <div class="input-icon">${icon("search")}
                            <input class="input" id="archive-q" type="search" placeholder="Tìm theo tên đề tài, giảng viên, sinh viên" aria-label="Tìm trong học kỳ">
                        </div>
                    </div>
                    <div id="panel-body"></div>
                </div>
            </section>`;

        const qInput = document.getElementById("archive-q");
        qInput.addEventListener("input", () => { query = qInput.value; renderPanel(); });
        content.querySelector(".tabs").addEventListener("click", (e) => {
            const t = e.target.closest(".tab");
            if (t) { tab = t.dataset.tab; renderPanel(); }
        });
        // Phím mũi tên trái/phải chuyển tab
        content.querySelector(".tabs").addEventListener("keydown", (e) => {
            if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
            tab = tab === "topics" ? "projects" : "topics";
            renderPanel();
            document.getElementById(`tab-${tab}`).focus();
        });
        renderPanel();
    }

    function renderPanel() {
        content.querySelectorAll(".tab").forEach((t) => {
            const on = t.dataset.tab === tab;
            t.setAttribute("aria-selected", String(on));
            t.tabIndex = on ? 0 : -1;
        });
        document.getElementById("panel").setAttribute("aria-labelledby", `tab-${tab}`);
        const body = document.getElementById("panel-body");
        const q = GPM.normalize(query.trim());
        const match = (...fields) => !q || fields.some((f) => GPM.normalize(f).includes(q));

        if (tab === "topics") {
            const list = data.topics.filter((t) => match(t.title, t.lecturer));
            body.innerHTML = list.length ? `<div class="table-wrap"><table class="table table-stack">
                <thead><tr><th scope="col">Đề tài</th><th scope="col">Giảng viên</th><th scope="col" class="col-num">Sinh viên</th><th scope="col">Trạng thái</th></tr></thead>
                <tbody>${list.map((t) => `<tr>
                    <td><div class="cell-main">${esc(t.title)}</div></td>
                    <td data-label="Giảng viên">${esc(t.lecturer)}</td>
                    <td data-label="Sinh viên" class="col-num">${t.registered} / ${t.max_students}</td>
                    <td data-label="Trạng thái">${GPM.badge(GPM.TOPIC_STATUS, t.status)}</td>
                </tr>`).join("")}</tbody></table></div>`
                : emptyHtml(data.topics.length ? "Không có đề tài phù hợp" : "Học kỳ này không có đề tài nào");
        } else {
            const list = data.projects.filter((p) => match(p.topic, p.advisor, ...p.students));
            body.innerHTML = list.length ? `<div class="table-wrap"><table class="table table-stack">
                <thead><tr><th scope="col">Đồ án</th><th scope="col">Sinh viên thực hiện</th><th scope="col">GV hướng dẫn</th><th scope="col">Trạng thái</th>
                    ${canSeeScores ? '<th scope="col" class="col-num">Điểm TB nhóm</th>' : ""}</tr></thead>
                <tbody>${list.map((p) => `<tr>
                    <td><div class="cell-main">${esc(p.topic)}</div></td>
                    <td data-label="Sinh viên">${p.students.map(esc).join("<br>")}</td>
                    <td data-label="GV hướng dẫn">${esc(p.advisor)}</td>
                    <td data-label="Trạng thái">${GPM.badge(GPM.PROJECT_STATUS, p.status)}</td>
                    ${canSeeScores ? `<td data-label="Điểm TB nhóm" class="col-num">${p.final_score == null ? "—" : groupScore.format(p.final_score)}</td>` : ""}
                </tr>`).join("")}</tbody></table></div>`
                : emptyHtml(data.projects.length ? "Không có đồ án phù hợp" : "Học kỳ này không có đồ án nào");
        }
    }

    function emptyHtml(title) {
        return `<div class="empty">${icon("inbox")}<h3>${esc(title)}</h3></div>`;
    }

    init();
})();
