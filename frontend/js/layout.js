/*
  Khung app: sidebar (menu theo vai trò) + thanh trên (đường dẫn, chọn vai trò, menu người dùng).
  Trong trang:
    <body>
      <main class="app-main"><div class="page"> ...nội dung... </div></main>
      <script src="js/icons.js"></script> <script src="js/ui.js"></script>
      <script src="js/session.js"></script> <script src="js/layout.js"></script>
      <script> const user = GPM.mountShell({ active: "dashboard", title: "Tổng quan" }); </script>

  Người có nhiều vai trò (vd giảng viên kiêm chủ nhiệm bộ môn) làm việc với MỘT vai trò tại
  một thời điểm, chọn ở nút vai trò trên thanh trên. mountShell trả về người dùng với
  roles = [vai trò đang dùng] và allRoles = mọi vai trò, nên menu, quyền xem trang và nội dung
  trang Tổng quan đều theo vai trò đang chọn.
*/
(function () {
    const GPM = (window.GPM = window.GPM || {});

    /*
      Danh sách trang. roles: null = mọi vai trò.
      ready: false -> link tạm trỏ tới soon.html ("Đang phát triển") và hiện nhãn "Sắp có" ở menu.
      Làm xong trang nào thì đổi ready thành true.
    */
    const PAGES = {
        dashboard: { label: "Tổng quan", href: "dashboard.html", icon: "dashboard", roles: null, ready: true },
        // Sprint 3 — đề tài & đăng ký
        topics: { label: "Danh sách đề tài", href: "topics.html", icon: "book", roles: null, ready: true, task: "S3.2" },
        registration: { label: "Đăng ký nguyện vọng", href: "registration.html", icon: "listChecks", roles: ["STUDENT"], ready: true, task: "S3.2" },
        myTopics: { label: "Đề tài của tôi", href: "my-topics.html", icon: "pencil", roles: ["LECTURER"], ready: true, task: "S3.1" },
        reviewRegistrations: { label: "Duyệt đăng ký", href: "review-registrations.html", icon: "users", roles: ["LECTURER"], ready: true, task: "S3.3" },
        topicReview: { label: "Duyệt đề tài", href: "topic-review.html", icon: "check", roles: ["HEAD_OF_DEPT"], ready: true, task: "S3.1" },
        // CNBM phân công; Giáo vụ chỉ xem danh sách sinh viên chưa có đề tài
        assign: { label: "Phân công đề tài", href: "assign.html", icon: "flag", roles: ["HEAD_OF_DEPT", "ACADEMIC_STAFF"], ready: true, task: "S3.3" },
        // Sprint 4 — tiến độ đồ án. GVHD quản lý; sinh viên cập nhật; CNBM, giáo vụ chỉ xem
        progress: { label: "Mốc & task", href: "progress.html", icon: "target", roles: ["STUDENT", "LECTURER", "HEAD_OF_DEPT", "ACADEMIC_STAFF"], ready: true, task: "S4.1" },
        reports: { label: "Báo cáo tiến độ", href: "reports.html", icon: "fileText", roles: ["STUDENT", "LECTURER", "HEAD_OF_DEPT", "ACADEMIC_STAFF"], ready: true, task: "S4.2" },
        meetings: { label: "Lịch họp", href: "meetings.html", icon: "calendarClock", roles: ["STUDENT", "LECTURER"], ready: true, task: "S4.3" },
        // Sprint 5 — hội đồng bảo vệ. Giáo vụ lập, Chủ nhiệm khoa chốt, CNBM xem; SV/GV xem lịch; GV chấm điểm, chủ tịch chốt điểm
        councils: { label: "Hội đồng bảo vệ", href: "councils.html", icon: "users", roles: ["ACADEMIC_STAFF", "HEAD_OF_FACULTY", "HEAD_OF_DEPT", "ADMIN"], ready: true, task: "S5.1" },
        defense: { label: "Lịch bảo vệ", href: "defense.html", icon: "calendar", roles: ["STUDENT", "LECTURER"], ready: true, task: "S5.2" },
        grading: { label: "Chấm điểm", href: "grading.html", icon: "listChecks", roles: ["LECTURER"], ready: true, task: "S5.3" },
        // Sprint 2
        semesters: { label: "Học kỳ & đợt đồ án", href: "semesters.html", icon: "calendar", roles: ["ACADEMIC_STAFF", "ADMIN"], ready: true, task: "S2.3" },
        archive: { label: "Học kỳ cũ", href: "archive.html", icon: "archive", roles: null, ready: true, task: "S2.4" },
        users: { label: "Tài khoản", href: "users.html", icon: "users", roles: ["ADMIN"], ready: true, task: "S2.2" },
        import: { label: "Nhập danh sách", href: "users-import.html", icon: "upload", roles: ["ADMIN"], ready: true, task: "S2.2" },
        profile: { label: "Hồ sơ cá nhân", href: "profile.html", icon: "user", roles: null, ready: true, task: "S2.1" },
    };

    /* Thứ tự và nhóm trong sidebar */
    const NAV = [
        { section: null, items: ["dashboard"] },
        { section: "Đề tài", items: ["topics", "registration", "myTopics", "reviewRegistrations", "topicReview", "assign"] },
        { section: "Tiến độ", items: ["progress", "reports", "meetings"] },
        { section: "Bảo vệ", items: ["councils", "defense", "grading"] },
        { section: "Đào tạo", items: ["semesters", "archive"] },
        { section: "Quản trị", items: ["users", "import"] },
    ];

    GPM.PAGES = PAGES;

    /** Đường dẫn tới một trang theo id (tự trỏ sang soon.html nếu trang chưa làm). */
    GPM.pageHref = function (id, hash) {
        const page = PAGES[id];
        if (!page) return "dashboard.html";
        let href = page.ready ? page.href : `soon.html?page=${id}`;
        const role = GPM.previewRole();
        if (role) href += `${href.includes("?") ? "&" : "?"}preview=${role}`;
        return hash ? `${href}#${hash}` : href;
    };

    GPM.canSee = function (user, id) {
        const page = PAGES[id];
        return !!page && (!page.roles || GPM.hasRole(user, ...page.roles));
    };

    /* ---------- Vai trò đang dùng (lưu trên trình duyệt, theo từng tài khoản) ---------- */
    const roleKey = (user) => `gpm_active_role:${user.email}`;

    GPM.activeRole = function (user) {
        let saved = null;
        try { saved = localStorage.getItem(roleKey(user)); } catch { /* bỏ qua */ }
        return user.roles.includes(saved) ? saved : GPM.primaryRole(user);
    };

    GPM.setActiveRole = function (user, role) {
        try { localStorage.setItem(roleKey(user), role); } catch { /* bỏ qua */ }
    };

    /* Trang mở gần đây (chỉ lưu trên trình duyệt này, để hiện ở trang Tổng quan) */
    const RECENT_KEY = "gpm_recent";
    GPM.recentPages = function () {
        try { return JSON.parse(localStorage.getItem(RECENT_KEY) || "[]").filter((r) => PAGES[r.id]); } catch { return []; }
    };
    function rememberVisit(id) {
        if (!PAGES[id] || id === "dashboard" || !PAGES[id].ready) return;
        try {
            const list = GPM.recentPages().filter((r) => r.id !== id);
            list.unshift({ id, at: new Date().toISOString() });
            localStorage.setItem(RECENT_KEY, JSON.stringify(list.slice(0, 6)));
        } catch { /* trình duyệt chặn lưu trữ */ }
    }

    function initials(name) {
        const parts = String(name || "?").trim().split(/\s+/);
        const last = parts[parts.length - 1] || "";
        const first = parts.length > 1 ? parts[0] : "";
        return ((first[0] || "") + (last[0] || "")).toUpperCase() || "?";
    }

    function renderNav(user, active) {
        const esc = GPM.esc;
        return NAV.map((group) => {
            const ids = group.items.filter((id) => GPM.canSee(user, id));
            if (!ids.length) return "";
            const heading = group.section ? `<p class="nav-section">${esc(group.section)}</p>` : "";
            const links = ids.map((id) => {
                const page = PAGES[id];
                const current = id === active ? ' aria-current="page"' : "";
                const soon = page.ready ? "" : '<span class="nav-soon">Sắp có</span>';
                return `<li><a class="nav-item${page.ready ? "" : " is-soon"}" href="${GPM.pageHref(id)}"${current}>${GPM.icon(page.icon)}<span class="nav-label">${esc(page.label)}</span>${soon}</a></li>`;
            }).join("");
            return `<div class="nav-group">${heading}<ul>${links}</ul></div>`;
        }).join("");
    }

    /* Breadcrumb "Nhóm / Trang". Trang không thuộc nhóm nào (Tổng quan) thì để trống vì h1 đã nói rõ. */
    function renderBreadcrumb(active) {
        const esc = GPM.esc;
        const group = NAV.find((g) => g.items.includes(active));
        if (!group || !group.section || !PAGES[active]) return "";
        return `<nav aria-label="Đường dẫn"><ol class="breadcrumb">
            <li>${esc(group.section)}</li>
            <li aria-current="page">${esc(PAGES[active].label)}</li>
        </ol></nav>`;
    }

    /* ---------- Chuông thông báo (S4.4-1) ---------- */
    /** Trang liên quan tới một thông báo (null = không có trang để mở) */
    function notificationHref(n, role) {
        const p = n.project_id ? `p=${n.project_id}` : "";
        switch (n.ref_type) {
            case "PROJECT":
                if (n.type === "PROJECT_ELIGIBLE" || n.type === "PROJECT_ELIGIBILITY_REVOKED") {
                    return GPM.pageHref("reports", p);
                }
                return null;
            case "TASK": return GPM.pageHref("progress", p);
            case "PROGRESS_REPORT": return GPM.pageHref("reports", p);
            case "MEETING_SLOT": return GPM.pageHref("meetings");
            case "TOPIC": return GPM.pageHref(role === "HEAD_OF_DEPT" ? "topicReview" : role === "LECTURER" ? "myTopics" : "topics");
            case "TOPIC_REGISTRATION": return GPM.pageHref(role === "LECTURER" ? "reviewRegistrations" : "registration");
            case "DEFENSE_COUNCIL":
            case "DEFENSE_SESSION":
                if (role === "STUDENT") return GPM.pageHref("defense");
                if (role === "LECTURER") return GPM.pageHref(n.type && n.type.startsWith("GRADE") ? "grading" : "defense");
                return GPM.pageHref("councils");
            default: return null;
        }
    }

    /** "vừa xong", "5 phút trước", "3 giờ trước", "2 ngày trước", quá 1 tuần thì hiện ngày */
    function timeAgo(value) {
        const d = GPM.toDate(value);
        const min = Math.floor((Date.now() - d) / 60000);
        if (min < 1) return "vừa xong";
        if (min < 60) return `${min} phút trước`;
        if (min < 24 * 60) return `${Math.floor(min / 60)} giờ trước`;
        if (min < 7 * 24 * 60) return `${Math.floor(min / 1440)} ngày trước`;
        return GPM.fmtDate(d);
    }

    function initNotifications(box, role) {
        // Trang không nạp data.js (soon.html) thì không có chuông
        if (!box || !GPM.data || !GPM.data.notifications) return;
        const esc = GPM.esc;
        const button = box.querySelector(".notif-button");
        const count = box.querySelector(".notif-count");
        const panel = box.querySelector(".notif-panel");
        let items = [];

        function setCount() {
            const unread = items.filter((n) => !n.is_read).length;
            count.hidden = !unread;
            count.textContent = unread > 9 ? "9+" : String(unread);
            button.setAttribute("aria-label", unread ? `Thông báo, ${unread} chưa đọc` : "Thông báo");
        }

        function renderPanel(error) {
            const unread = items.some((n) => !n.is_read);
            const body = error
                ? `<p class="notif-empty">${esc(error.message)}</p>`
                : items.length
                    ? `<ul class="notif-list">${items.map((n) => {
                        const href = notificationHref(n, role);
                        return `<li><a class="notif-item${n.is_read ? "" : " is-unread"}" href="${href || "#"}" data-notif="${n.id}">
                            <span class="notif-dot" aria-hidden="true"></span>
                            <span class="notif-text">
                                <span class="notif-title">${esc(n.title)}${n.is_read ? "" : '<span class="sr-only"> (chưa đọc)</span>'}</span>
                                ${n.body ? `<span class="notif-body">${esc(n.body)}</span>` : ""}
                                <span class="notif-meta">${esc(n.source || "Hệ thống")} · <time datetime="${esc(n.created_at)}">${esc(timeAgo(n.created_at))}</time></span>
                            </span>
                        </a></li>`;
                    }).join("")}</ul>`
                    : `<p class="notif-empty">${GPM.icon("bell")}Chưa có thông báo nào.</p>`;
            panel.innerHTML = `<div class="notif-head">
                    <h2 class="notif-heading">Thông báo</h2>
                    ${unread ? '<button type="button" class="link-btn notif-read-all">Đánh dấu tất cả đã đọc</button>' : ""}
                </div>${body}`;
        }

        async function load() {
            try {
                items = await GPM.data.notifications.list();
                box.hidden = false;
                setCount();
                return null;
            } catch (err) {
                // Backend chưa có API thông báo: ẩn chuông, không làm phiền
                if (err.missing) { box.hidden = true; return null; }
                box.hidden = false;
                return err;
            }
        }

        function setOpen(open) {
            panel.hidden = !open;
            button.setAttribute("aria-expanded", String(open));
        }

        button.addEventListener("click", async () => {
            if (!panel.hidden) { setOpen(false); return; }
            renderPanel();
            setOpen(true);
            // Mở lại thì tải mới để thấy thông báo vừa đến
            const err = await load();
            if (!panel.hidden) renderPanel(err);
        });

        panel.addEventListener("click", async (event) => {
            if (event.target.closest(".notif-read-all")) {
                try {
                    await GPM.data.notifications.readAll();
                    items.forEach((n) => { n.is_read = true; });
                    setCount();
                    renderPanel();
                } catch (err) { GPM.toast(err.message, "danger", 6000); }
                return;
            }
            const link = event.target.closest("[data-notif]");
            if (!link) return;
            event.preventDefault();
            const n = items.find((x) => x.id === Number(link.dataset.notif));
            if (n && !n.is_read) {
                try { await GPM.data.notifications.read(n.id); n.is_read = true; } catch { /* vẫn mở trang */ }
            }
            const href = n && notificationHref(n, role);
            if (href) {
                // Cùng trang, chỉ khác #p= -> trình duyệt không tải lại, nên tự tải lại
                const target = new URL(href, location.href);
                const samePage = target.pathname === location.pathname && target.search === location.search;
                location.href = href;
                if (samePage) location.reload();
            } else {
                setCount();
                renderPanel();
            }
        });

        document.addEventListener("click", (event) => {
            if (!panel.hidden && !event.target.closest(".notif")) setOpen(false);
        });
        document.addEventListener("keydown", (event) => {
            if (event.key === "Escape" && !panel.hidden) { setOpen(false); button.focus(); }
        });

        load();
    }

    /**
     * Dựng khung app. Trả về người dùng hiện tại với roles = [vai trò đang dùng]
     * (hoặc null nếu đang chuyển về login / không có quyền xem trang).
     * @param {{active: string, title: string}} options
     */
    GPM.mountShell = function ({ active, title }) {
        const account = GPM.requireUser();
        if (!account) return null;
        if (account.must_change_password && active !== "profile") {
            location.replace("profile.html#password");
            return null;
        }
        const esc = GPM.esc;
        const role = GPM.activeRole(account);
        const user = { ...account, roles: [role], allRoles: account.roles };
        const multiRole = account.roles.length > 1;

        document.body.classList.add("app-body");
        document.title = `${title} · Quản lý Đồ án`;

        if (account.must_change_password) {
            document.body.classList.add("password-required");
            const logout = document.createElement("button");
            logout.type = "button";
            logout.className = "btn btn-secondary";
            logout.textContent = "Đăng xuất";
            logout.addEventListener("click", GPM.logout);
            document.querySelector(".page-header").append(logout);
            GPM.renderIcons();
            return user;
        }

        const skip = document.createElement("a");
        skip.className = "skip-link";
        skip.href = "#main";
        skip.textContent = "Bỏ qua menu";

        const sidebar = document.createElement("aside");
        sidebar.className = "sidebar";
        sidebar.id = "sidebar";
        sidebar.setAttribute("aria-label", "Menu chính");
        sidebar.innerHTML = `
            <a class="brand" href="${GPM.pageHref("dashboard")}">
                <img src="assets/image/logo-bk.webp" alt="" width="24" height="36">
                <span class="brand-text">
                    <span class="brand-name">Quản lý Đồ án</span>
                    <span class="brand-sub">Đại học Bách khoa Hà Nội</span>
                </span>
            </a>
            <nav class="nav">${renderNav(user, active)}</nav>`;

        // Người nhiều vai trò: nút chọn vai trò; một vai trò: chỉ hiện tên vai trò
        const roleControl = multiRole
            ? `<button type="button" class="role-switch" aria-haspopup="menu" aria-expanded="false">
                   <span class="role-switch-label">Vai trò</span> ${esc(GPM.ROLE_LABELS[role])} ${GPM.icon("chevronDown", "icon-sm")}
               </button>`
            : "";

        const topbar = document.createElement("header");
        topbar.className = "topbar";
        topbar.innerHTML = `
            <button type="button" class="btn btn-ghost btn-icon nav-toggle" aria-label="Mở menu" aria-controls="sidebar" aria-expanded="false">${GPM.icon("menu")}</button>
            <div class="topbar-title">${renderBreadcrumb(active)}</div>
            ${account.preview ? '<span class="badge badge-info preview-badge">Xem thử</span>' : ""}
            ${roleControl}
            <div class="notif" hidden>
                <button type="button" class="btn btn-ghost btn-icon notif-button" aria-label="Thông báo" aria-expanded="false" aria-controls="notif-panel">
                    ${GPM.icon("bell")}<span class="notif-count" hidden></span>
                </button>
                <div class="notif-panel" id="notif-panel" role="region" aria-label="Thông báo" hidden></div>
            </div>
            <div class="user-menu">
                <button type="button" class="user-button" aria-expanded="false" aria-controls="user-dropdown">
                    <span class="avatar" aria-hidden="true">${esc(initials(account.full_name))}</span>
                    <span class="user-meta">
                        <span class="user-name">${esc(account.full_name)}</span>
                        <span class="user-role">${esc(GPM.ROLE_LABELS[role] || role)}</span>
                    </span>
                    ${GPM.icon("chevronDown", "icon-sm")}
                </button>
                <div class="dropdown" id="user-dropdown" hidden>
                    <div class="dropdown-head">
                        <p class="user-name">${esc(account.full_name)}</p>
                        <p class="muted text-sm">${esc(account.email)}</p>
                    </div>
                    <ul>
                        <li><a class="dropdown-item" href="${GPM.pageHref("profile")}">${GPM.icon("user")}Hồ sơ cá nhân</a></li>
                        <li><a class="dropdown-item" href="${GPM.pageHref("profile", "password")}">${GPM.icon("lock")}Đổi mật khẩu</a></li>
                        <li><button type="button" class="dropdown-item" data-logout>${GPM.icon("logout")}Đăng xuất</button></li>
                    </ul>
                </div>
            </div>`;

        const overlay = document.createElement("div");
        overlay.className = "sidebar-overlay";
        overlay.hidden = true;

        const main = document.querySelector(".app-main");
        if (main) main.id = "main";
        document.body.prepend(skip, sidebar, overlay, topbar);

        /* ---- Menu trên điện thoại ---- */
        const toggle = topbar.querySelector(".nav-toggle");
        function setNav(open) {
            sidebar.classList.toggle("is-open", open);
            overlay.hidden = !open;
            toggle.setAttribute("aria-expanded", String(open));
        }
        toggle.addEventListener("click", () => setNav(!sidebar.classList.contains("is-open")));
        overlay.addEventListener("click", () => setNav(false));

        /* ---- Chọn vai trò ---- */
        const switcher = topbar.querySelector(".role-switch");
        if (switcher) {
            switcher.addEventListener("click", () => GPM.openMenu(switcher, [
                { heading: "Làm việc với vai trò" },
                ...account.roles.map((r) => ({
                    label: GPM.ROLE_LABELS[r] || r,
                    checked: r === role,
                    onSelect: () => {
                        if (r === role) return;
                        GPM.setActiveRole(account, r);
                        // Trang hiện tại không dành cho vai trò mới -> về Tổng quan
                        const next = { ...account, roles: [r] };
                        if (PAGES[active] && !GPM.canSee(next, active)) location.href = GPM.pageHref("dashboard");
                        else location.reload();
                    },
                })),
            ], { align: "right" }));
        }

        /* ---- Menu người dùng ---- */
        const userButton = topbar.querySelector(".user-button");
        const dropdown = topbar.querySelector(".dropdown");
        function setDropdown(open) {
            dropdown.hidden = !open;
            userButton.setAttribute("aria-expanded", String(open));
            if (open) dropdown.querySelector(".dropdown-item").focus();
        }
        userButton.addEventListener("click", () => setDropdown(dropdown.hidden));
        document.addEventListener("click", (event) => {
            if (!event.target.closest(".user-menu")) setDropdown(false);
        });
        document.addEventListener("keydown", (event) => {
            if (event.key !== "Escape") return;
            if (!dropdown.hidden) { setDropdown(false); userButton.focus(); }
            if (sidebar.classList.contains("is-open")) { setNav(false); toggle.focus(); }
        });
        topbar.querySelector("[data-logout]").addEventListener("click", () => GPM.logout());

        initNotifications(topbar.querySelector(".notif"), role);

        GPM.renderIcons();

        /* Vai trò không được xem trang này -> báo không có quyền (backend vẫn phải chặn API) */
        if (PAGES[active] && !GPM.canSee(user, active) && main) {
            const otherRole = account.roles.find((r) => GPM.canSee({ ...account, roles: [r] }, active));
            main.innerHTML = `<div class="page"><section class="empty">
                ${GPM.icon("lock")}
                <h3>Bạn không có quyền xem trang này</h3>
                <p>Trang dành cho: ${esc(PAGES[active].roles.map((r) => GPM.ROLE_LABELS[r]).join(", "))}.${otherRole ? ` Đổi sang vai trò ${esc(GPM.ROLE_LABELS[otherRole])} để xem.` : ""}</p>
                <a class="btn btn-sm btn-secondary" href="${GPM.pageHref("dashboard")}">Về trang tổng quan</a>
            </section></div>`;
            return null;
        }
        rememberVisit(active);
        return user;
    };
})();
