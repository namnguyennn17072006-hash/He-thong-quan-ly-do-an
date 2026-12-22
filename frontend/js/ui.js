/*
  Tiện ích giao diện dùng chung: escape HTML, toast, hộp thoại.
  GPM.esc(text) · GPM.toast("Đã lưu", "success") · GPM.openModal({...}) · GPM.confirm({...})
*/
(function () {
    const GPM = (window.GPM = window.GPM || {});

    /** Luôn escape dữ liệu từ API trước khi chèn vào innerHTML. */
    GPM.esc = function (value) {
        return String(value ?? "")
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#39;");
    };

    /* ---------- Toast ---------- */
    function toastRegion() {
        let region = document.querySelector(".toast-region");
        if (!region) {
            region = document.createElement("div");
            region.className = "toast-region";
            region.setAttribute("role", "status");
            region.setAttribute("aria-live", "polite");
            document.body.appendChild(region);
        }
        return region;
    }

    GPM.toast = function (message, type = "success", duration = 3500) {
        const iconName = type === "danger" ? "alert" : type === "info" ? "info" : "check";
        const el = document.createElement("div");
        el.className = `toast toast-${type}`;
        el.innerHTML = `${GPM.icon(iconName)}<span>${GPM.esc(message)}</span>`;
        toastRegion().appendChild(el);
        setTimeout(() => el.remove(), duration);
    };

    /* ---------- Hộp thoại ---------- */
    /**
     * GPM.openModal({ title, body (HTML), actions: [{label, variant, onClick(close, btn)}], onClose })
     * Trả về hàm close(). Esc / bấm nền / nút X đều đóng; focus quay lại phần tử trước đó.
     */
    GPM.openModal = function ({ title, body, actions = [], onClose, size }) {
        const previousFocus = document.activeElement;
        const backdrop = document.createElement("div");
        backdrop.className = "modal-backdrop";
        const titleId = `modal-title-${Date.now()}`;
        backdrop.innerHTML = `
            <div class="modal${size === "lg" ? " modal-lg" : ""}" role="dialog" aria-modal="true" aria-labelledby="${titleId}">
                <div class="modal-header">
                    <h2 id="${titleId}">${GPM.esc(title)}</h2>
                    <button type="button" class="btn btn-ghost btn-icon" data-close aria-label="Đóng">${GPM.icon("x")}</button>
                </div>
                <div class="modal-body">${body || ""}</div>
                ${actions.length ? '<div class="modal-footer"></div>' : ""}
            </div>`;

        const footer = backdrop.querySelector(".modal-footer");
        actions.forEach((action) => {
            const btn = document.createElement("button");
            btn.type = "button";
            btn.className = `btn ${action.variant ? `btn-${action.variant}` : ""}`.trim();
            btn.textContent = action.label;
            btn.addEventListener("click", () => (action.onClick ? action.onClick(close, btn) : close()));
            footer.appendChild(btn);
        });

        function onKey(event) {
            if (event.key !== "Escape" && event.key !== "Tab") return;
            // Khi có hộp xác nhận trên biểu mẫu, chỉ hộp trên cùng xử lý phím.
            const dialogs = document.querySelectorAll(".modal-backdrop");
            if (dialogs[dialogs.length - 1] !== backdrop) return;
            if (event.key === "Escape") close();
            if (event.key === "Tab") trapFocus(event);
        }

        function trapFocus(event) {
            const focusable = backdrop.querySelectorAll("button, [href], input, select, textarea, [tabindex]:not([tabindex='-1'])");
            if (!focusable.length) return;
            const first = focusable[0];
            const last = focusable[focusable.length - 1];
            if (event.shiftKey && document.activeElement === first) {
                event.preventDefault();
                last.focus();
            } else if (!event.shiftKey && document.activeElement === last) {
                event.preventDefault();
                first.focus();
            }
        }

        let closed = false;
        function close() {
            if (closed) return;
            closed = true;
            document.removeEventListener("keydown", onKey);
            backdrop.remove();
            if (previousFocus && previousFocus.focus) previousFocus.focus();
            if (onClose) onClose();
        }

        backdrop.addEventListener("click", (event) => {
            if (event.target === backdrop || event.target.closest("[data-close]")) close();
        });
        document.addEventListener("keydown", onKey);
        document.body.appendChild(backdrop);

        const firstInput = backdrop.querySelector(".modal-body input, .modal-body select, .modal-body textarea");
        (firstInput || backdrop.querySelector(".modal-footer .btn:last-child") || backdrop.querySelector("[data-close]")).focus();
        return close;
    };

    /** Hộp thoại xác nhận. Trả về Promise<boolean>. */
    GPM.confirm = function ({ title, message, confirmLabel = "Xác nhận", danger = false }) {
        return new Promise((resolve) => {
            let result = false;
            GPM.openModal({
                title,
                body: `<p>${GPM.esc(message)}</p>`,
                actions: [
                    { label: "Huỷ", variant: "secondary" },
                    { label: confirmLabel, variant: danger ? "danger" : "", onClick: (close) => { result = true; close(); } },
                ],
                // Esc / nút X / bấm nền đều coi như huỷ
                onClose: () => resolve(result),
            });
        });
    };

    /* ---------- Ngày giờ ---------- */
    function toDate(value) {
        if (!value) return null;
        // "2026-09-07" là ngày theo giờ địa phương, không phải UTC
        const d = /^\d{4}-\d{2}-\d{2}$/.test(value) ? new Date(`${value}T00:00:00`) : new Date(value);
        return Number.isNaN(d.getTime()) ? null : d;
    }
    GPM.toDate = toDate;

    /** Số ngày lịch từ hôm nay tới ngày của value (0 = hôm nay, âm = đã qua). Mọi trang dùng chung để "còn N ngày" khớp nhau. */
    GPM.daysUntil = function (value) {
        const d = toDate(value);
        if (!d) return null;
        const day = new Date(d.getFullYear(), d.getMonth(), d.getDate());
        const today = new Date();
        today.setHours(0, 0, 0, 0);
        return Math.round((day - today) / 86400000);
    };

    const pad = (n) => String(n).padStart(2, "0");

    /** 07/09/2026 */
    GPM.fmtDate = function (value) {
        const d = toDate(value);
        return d ? `${pad(d.getDate())}/${pad(d.getMonth() + 1)}/${d.getFullYear()}` : "—";
    };

    /** 07/09/2026 14:30 */
    GPM.fmtDateTime = function (value) {
        const d = toDate(value);
        return d ? `${GPM.fmtDate(d)} ${pad(d.getHours())}:${pad(d.getMinutes())}` : "—";
    };

    /** "07/09 – 20/09/2026", gọn năm khi trùng */
    GPM.fmtRange = function (start, end) {
        const a = toDate(start);
        const b = toDate(end);
        if (!a || !b) return "—";
        const left = a.getFullYear() === b.getFullYear() ? `${pad(a.getDate())}/${pad(a.getMonth() + 1)}` : GPM.fmtDate(a);
        return `${left} – ${GPM.fmtDate(b)}`;
    };

    /* ---------- Dòng thời gian mốc ---------- */
    /**
     * milestones: [{type, name?, start_at, end_at}] -> HTML <ol class="timeline">
     * Tự đánh dấu mốc đã qua / đang mở / sắp tới theo thời điểm hiện tại.
     */
    GPM.renderTimeline = function (milestones, now = new Date()) {
        if (!milestones || !milestones.length) {
            return '<p class="muted text-sm">Chưa đặt mốc thời gian nào.</p>';
        }
        const sorted = [...milestones].sort((a, b) => toDate(a.start_at) - toDate(b.start_at));
        const nextIndex = sorted.findIndex((m) => toDate(m.start_at) > now);
        const items = sorted.map((m, index) => {
            const start = toDate(m.start_at);
            const end = toDate(m.end_at);
            let cls = "milestone";
            let badge = "";
            if (end < now) cls += " is-done";
            else if (start <= now) { cls += " is-current"; badge = '<span class="badge badge-success">Đang mở</span>'; }
            else if (index === nextIndex) badge = '<span class="badge">Sắp tới</span>';
            const name = m.name || GPM.MILESTONE_TYPES[m.type] || m.type;
            return `<li class="${cls}">
                <p class="milestone-name">${GPM.esc(name)}</p>
                <p class="milestone-date">${GPM.fmtRange(m.start_at, m.end_at)}</p>${badge}
            </li>`;
        });
        return `<ol class="timeline">${items.join("")}</ol>`;
    };

    /* ---------- Form ---------- */
    /** Hiện/xoá lỗi dưới một ô nhập. Ô cần có <p class="field-error" id="{id}-error" hidden> */
    GPM.setFieldError = function (input, message) {
        let box = document.getElementById(`${input.id}-error`);
        if (!box) {
            box = document.createElement("p");
            box.className = "field-error";
            box.id = `${input.id}-error`;
            (input.closest(".field") || input.parentElement).appendChild(box);
        }
        input.setAttribute("aria-invalid", message ? "true" : "false");
        if (message) input.setAttribute("aria-describedby", box.id);
        else input.removeAttribute("aria-describedby");
        box.textContent = message || "";
        box.hidden = !message;
    };

    /** Xoá mọi lỗi trong form */
    GPM.clearErrors = function (form) {
        form.querySelectorAll('[aria-invalid="true"]').forEach((el) => GPM.setFieldError(el, ""));
        const box = form.querySelector(".form-error");
        if (box) box.innerHTML = "";
    };

    /** Lỗi chung của form (thường là lỗi từ máy chủ) */
    GPM.formError = function (form, message) {
        let box = form.querySelector(".form-error");
        if (!box) {
            box = document.createElement("div");
            box.className = "form-error";
            box.setAttribute("aria-live", "assertive");
            form.prepend(box);
        }
        box.innerHTML = message ? `<div class="alert alert-danger" role="alert">${GPM.icon("alert")}<p>${GPM.esc(message)}</p></div>` : "";
    };

    /** Đặt trạng thái đang xử lý cho nút */
    GPM.busy = function (button, on) {
        if (!button) return;
        button.classList.toggle("is-loading", on);
        button.disabled = on;
    };

    /* ---------- Phân trang ---------- */
    /**
     * Trả về HTML thanh phân trang. Nút có data-page="n".
     * total: tổng số dòng, page: trang hiện tại (từ 1), size: số dòng mỗi trang.
     */
    GPM.renderPagination = function ({ total, page, size }) {
        const pages = Math.max(1, Math.ceil(total / size));
        const from = total ? (page - 1) * size + 1 : 0;
        const to = Math.min(total, page * size);
        const buttons = [];
        for (let p = 1; p <= pages; p += 1) {
            if (pages > 7 && p > 2 && p < pages - 1 && Math.abs(p - page) > 1) {
                if (buttons[buttons.length - 1] !== "…") buttons.push("…");
                continue;
            }
            buttons.push(p);
        }
        const pageButtons = buttons.map((p) => (p === "…"
            ? '<span class="pagination-gap" aria-hidden="true">…</span>'
            : `<button type="button" class="pagination-page" data-page="${p}"${p === page ? ' aria-current="page"' : ""}>${p}</button>`)).join("");
        return `<div class="pagination">
            <p class="text-sm muted num">${from}–${to} / ${total}</p>
            <nav aria-label="Phân trang" class="pagination-pages">
                <button type="button" class="btn btn-ghost btn-sm" data-page="${page - 1}" ${page <= 1 ? "disabled" : ""}>Trước</button>
                ${pageButtons}
                <button type="button" class="btn btn-ghost btn-sm" data-page="${page + 1}" ${page >= pages ? "disabled" : ""}>Sau</button>
            </nav>
        </div>`;
    };

    /** Bỏ dấu tiếng Việt để tìm kiếm "duc" ra "Đức" */
    GPM.normalize = function (text) {
        return String(text || "")
            .normalize("NFD")
            .replace(/[̀-ͯ]/g, "")
            .replace(/đ/g, "d")
            .replace(/Đ/g, "D")
            .toLowerCase();
    };

    /* ---------- Menu bật lên (popover) ---------- */
    let closeOpenMenu = null;

    /**
     * Mở menu cạnh một nút.
     * items: [{label, icon?, danger?, checked?, onSelect}] | {heading: "Nhóm"} | "sep"
     * Phím ↑ ↓ di chuyển, Enter chọn, Esc đóng; bấm ra ngoài cũng đóng. Trả về hàm close().
     */
    GPM.openMenu = function (anchor, items, { align = "left" } = {}) {
        if (closeOpenMenu) closeOpenMenu();
        const menu = document.createElement("div");
        menu.className = "menu";
        menu.setAttribute("role", "menu");
        menu.innerHTML = items.map((item, i) => {
            if (item === "sep") return '<div class="menu-sep" role="separator"></div>';
            if (item.heading) return `<p class="menu-heading">${GPM.esc(item.heading)}</p>`;
            return `<button type="button" role="menuitem" class="menu-item${item.danger ? " is-danger" : ""}" data-index="${i}">
                ${item.icon ? GPM.icon(item.icon) : ""}<span>${GPM.esc(item.label)}</span>
                ${item.checked ? GPM.icon("tick", "icon-sm menu-check") : ""}
            </button>`;
        }).join("");
        document.body.appendChild(menu);

        // Đặt vị trí dưới nút, không tràn ra ngoài màn hình
        const r = anchor.getBoundingClientRect();
        const w = menu.offsetWidth;
        const h = menu.offsetHeight;
        let left = align === "right" ? r.right - w : r.left;
        left = Math.max(8, Math.min(left, window.innerWidth - w - 8));
        let top = r.bottom + 4;
        if (top + h > window.innerHeight - 8) top = Math.max(8, r.top - h - 4);
        menu.style.left = `${left}px`;
        menu.style.top = `${top}px`;
        anchor.setAttribute("aria-expanded", "true");

        const buttons = [...menu.querySelectorAll(".menu-item")];
        function close(returnFocus = true) {
            menu.remove();
            anchor.setAttribute("aria-expanded", "false");
            document.removeEventListener("mousedown", onOutside, true);
            document.removeEventListener("keydown", onKey, true);
            window.removeEventListener("scroll", onScroll, true);
            closeOpenMenu = null;
            if (returnFocus) anchor.focus();
        }
        function onOutside(e) { if (!menu.contains(e.target) && !anchor.contains(e.target)) close(false); }
        function onScroll(e) { if (!menu.contains(e.target)) close(false); }
        function onKey(e) {
            const idx = buttons.indexOf(document.activeElement);
            if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); close(); }
            else if (e.key === "ArrowDown") { e.preventDefault(); buttons[(idx + 1) % buttons.length].focus(); }
            else if (e.key === "ArrowUp") { e.preventDefault(); buttons[(idx - 1 + buttons.length) % buttons.length].focus(); }
            else if (e.key === "Tab") close(false);
        }
        menu.addEventListener("click", (e) => {
            const btn = e.target.closest(".menu-item");
            if (!btn) return;
            const item = items[Number(btn.dataset.index)];
            close();
            item.onSelect();
        });
        document.addEventListener("mousedown", onOutside, true);
        document.addEventListener("keydown", onKey, true);
        window.addEventListener("scroll", onScroll, true);
        if (buttons[0]) buttons[0].focus();
        closeOpenMenu = close;
        return close;
    };

    /* ---------- Bộ lọc dạng chip (kiểu Notion) ---------- */
    /**
     * GPM.mountFilters(container, { filters: [{key, label, options: [{value, label}]}], state, onChange })
     * Bộ lọc đang bật hiện thành chip "Vai trò: Sinh viên ×"; nút "Bộ lọc" để thêm / đổi.
     */
    GPM.mountFilters = function (container, { filters, state, onChange }) {
        function optionLabel(f, value) {
            const opt = f.options.find((o) => o.value === value);
            return opt ? opt.label : value;
        }

        function render() {
            const chips = filters.filter((f) => state[f.key]).map((f) => `
                <span class="chip">
                    <button type="button" class="chip-main" data-edit="${f.key}" aria-haspopup="menu" aria-expanded="false">
                        <span class="chip-label">${GPM.esc(f.label)}:</span> ${GPM.esc(optionLabel(f, state[f.key]))}
                    </button>
                    <button type="button" class="chip-remove" data-remove="${f.key}" aria-label="Bỏ lọc ${GPM.esc(f.label)}">${GPM.icon("x", "icon-sm")}</button>
                </span>`).join("");
            const any = filters.some((f) => state[f.key]);
            container.innerHTML = `${chips}
                <button type="button" class="chip-add" data-add aria-haspopup="menu" aria-expanded="false">${GPM.icon("filter", "icon-sm")}Bộ lọc</button>
                ${any ? '<button type="button" class="chip-clear" data-clear>Xoá lọc</button>' : ""}`;
        }

        function menuFor(anchor, onlyKey) {
            const items = [];
            filters.filter((f) => !onlyKey || f.key === onlyKey).forEach((f) => {
                items.push({ heading: f.label });
                f.options.forEach((o) => items.push({
                    label: o.label,
                    checked: state[f.key] === o.value,
                    onSelect: () => { state[f.key] = o.value; render(); onChange(state); },
                }));
            });
            GPM.openMenu(anchor, items);
        }

        container.addEventListener("click", (e) => {
            const btn = e.target.closest("button");
            if (!btn) return;
            if (btn.dataset.remove) { delete state[btn.dataset.remove]; render(); onChange(state); container.querySelector("[data-add]").focus(); }
            else if (btn.dataset.edit) menuFor(btn, btn.dataset.edit);
            else if ("add" in btn.dataset) menuFor(btn, null);
            else if ("clear" in btn.dataset) { filters.forEach((f) => delete state[f.key]); render(); onChange(state); container.querySelector("[data-add]").focus(); }
        });
        render();
        return {
            clear() { filters.forEach((f) => delete state[f.key]); render(); },
        };
    };
})();
