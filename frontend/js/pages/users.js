/* S2.2 — Quản lý tài khoản */
(function () {
    const me = GPM.mountShell({ active: "users", title: "Tài khoản" });
    if (!me) return;
    const { esc, icon } = GPM;

    const PAGE_SIZE = 10;
    const ROLE_CODES = ["STUDENT", "LECTURER", "HEAD_OF_DEPT", "HEAD_OF_FACULTY", "ACADEMIC_STAFF", "ADMIN"];
    const EMAIL_RE = /^[^\s@]+@[^\s@]+\.edu(\.[a-z]{2})?$/i;

    const listBox = document.getElementById("list");
    const qInput = document.getElementById("q");
    const propsBox = document.getElementById("props");

    let users = [];
    let units = { departments: [], faculties: [] };
    let page = 1;
    const filterState = {};

    document.getElementById("import-link").href = GPM.pageHref("import");

    /* ---------- Trạng thái tài khoản ---------- */
    function statusOf(user) {
        if (!user.is_active) return "disabled";
        if (user.locked_until && GPM.toDate(user.locked_until) > new Date()) return "locked";
        return "active";
    }

    const STATUS_LABEL = { active: "Hoạt động", locked: "Khoá tạm thời", disabled: "Vô hiệu hoá" };
    const STATUS_BADGE = {
        active: '<span class="badge badge-success">Hoạt động</span>',
        locked: '<span class="badge badge-warning">Khoá tạm thời</span>',
        disabled: '<span class="badge badge-danger">Vô hiệu hoá</span>',
    };

    /* ---------- Bộ lọc dạng chip ---------- */
    const filters = GPM.mountFilters(document.getElementById("filters"), {
        filters: [
            { key: "role", label: "Vai trò", options: ROLE_CODES.map((c) => ({ value: c, label: GPM.ROLE_LABELS[c] })) },
            { key: "status", label: "Trạng thái", options: Object.entries(STATUS_LABEL).map(([value, label]) => ({ value, label })) },
        ],
        state: filterState,
        onChange: () => { page = 1; render(); },
    });

    /* ---------- Danh sách ---------- */
    function filtered() {
        const q = GPM.normalize(qInput.value.trim());
        return users.filter((u) => {
            if (filterState.role && !u.roles.includes(filterState.role)) return false;
            if (filterState.status && statusOf(u) !== filterState.status) return false;
            if (!q) return true;
            return [u.full_name, u.email, u.user_code].some((v) => GPM.normalize(v).includes(q));
        });
    }

    /* Dòng thuộc tính dưới tiêu đề: tổng số theo nhóm */
    function renderProps() {
        const count = (role) => users.filter((u) => u.roles.includes(role)).length;
        const issues = users.filter((u) => statusOf(u) !== "active").length;
        propsBox.innerHTML = `
            <span class="prop">${icon("users")}<span class="num">${users.length}</span> tài khoản</span>
            <span class="prop"><span class="prop-label">Sinh viên</span> <span class="num">${count("STUDENT")}</span></span>
            <span class="prop"><span class="prop-label">Giảng viên</span> <span class="num">${count("LECTURER")}</span></span>
            ${issues ? `<span class="prop"><span class="prop-label">Cần xử lý</span> <span class="num">${issues}</span></span>` : ""}`;
    }

    const addRow = `<button type="button" class="table-add" data-create>${icon("plus", "icon-sm")}Thêm tài khoản</button>`;

    function renderLoading() {
        listBox.innerHTML = `<div class="card-body stack" aria-busy="true" aria-label="Đang tải">
            ${'<span class="skeleton"></span>'.repeat(5)}
        </div>`;
    }

    function render() {
        renderProps();
        const rows = filtered();
        const pages = Math.max(1, Math.ceil(rows.length / PAGE_SIZE));
        page = Math.min(page, pages);

        if (!users.length) {
            listBox.innerHTML = `<div class="empty">${icon("users")}
                <h3>Chưa có tài khoản nào</h3>
                <p>Thêm từng tài khoản hoặc nhập danh sách từ file Excel.</p></div>${addRow}`;
            return;
        }
        if (!rows.length) {
            listBox.innerHTML = `<div class="empty">${icon("search")}
                <h3>Không có tài khoản phù hợp</h3>
                <p>Thử từ khoá khác hoặc bỏ bớt bộ lọc.</p>
                <button type="button" class="btn btn-sm btn-secondary" data-clear>Xoá bộ lọc</button></div>`;
            return;
        }

        const slice = rows.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE);
        listBox.innerHTML = `
            <div class="table-wrap">
                <table class="table table-stack">
                    <thead><tr>
                        <th scope="col">Họ tên</th>
                        <th scope="col">Mã số</th>
                        <th scope="col">Vai trò</th>
                        <th scope="col">Trạng thái</th>
                        <th scope="col" class="col-actions"><span class="sr-only">Thao tác</span></th>
                    </tr></thead>
                    <tbody>${slice.map(rowHtml).join("")}</tbody>
                </table>
            </div>
            ${addRow}
            ${rows.length > PAGE_SIZE ? GPM.renderPagination({ total: rows.length, page, size: PAGE_SIZE }) : ""}`;
    }

    function rowHtml(u) {
        const status = statusOf(u);
        const isMe = u.id === me.id;
        const department = units.departments.find(d => d.id === u.department_id);
        const faculties = units.faculties.filter(f => u.faculty_ids?.includes(f.id));
        return `<tr>
            <td>
                <button type="button" class="cell-link" data-edit="${u.id}">${esc(u.full_name)}${isMe ? ' <span class="muted text-sm">(bạn)</span>' : ""}</button>
                <div class="cell-sub">${esc(u.email)}</div>
            </td>
            <td data-label="Mã số" class="num">${esc(u.user_code || "—")}</td>
            <td data-label="Vai trò">
                <div>
                    <div class="tags">${u.roles.map((r) => `<span class="tag">${esc(GPM.ROLE_LABELS[r] || r)}</span>`).join("")}</div>
                    ${department ? `<div class="cell-sub">${esc(department.name)}</div>` : ""}
                    ${faculties.length ? `<div class="cell-sub">Phụ trách: ${esc(faculties.map(f => f.name).join(", "))}</div>` : ""}
                </div>
            </td>
            <td data-label="Trạng thái">${STATUS_BADGE[status]}</td>
            <td class="col-actions">
                <button type="button" class="btn btn-ghost btn-icon btn-sm row-actions" data-menu="${u.id}"
                    aria-haspopup="menu" aria-expanded="false" aria-label="Thao tác với ${esc(u.full_name)}">${icon("more")}</button>
            </td>
        </tr>`;
    }

    /* Menu "⋯" của một dòng */
    function openRowMenu(user, anchor) {
        const status = statusOf(user);
        const isMe = user.id === me.id;
        const items = [{ label: "Sửa thông tin", icon: "pencil", onSelect: () => openForm(user) }];
        if (status === "locked") items.push({ label: "Mở khoá", icon: "unlock", onSelect: () => unlock(user) });
        if (!isMe) {
            items.push("sep");
            items.push(user.is_active
                ? { label: "Vô hiệu hoá", icon: "ban", danger: true, onSelect: () => toggleActive(user) }
                : { label: "Kích hoạt lại", icon: "check", onSelect: () => toggleActive(user) });
        }
        GPM.openMenu(anchor, items, { align: "right" });
    }

    async function load() {
        renderLoading();
        try {
            [users, units] = await Promise.all([GPM.data.users.list(), GPM.data.users.units()]);
            render();
        } catch (err) {
            listBox.innerHTML = `<div class="card-body"><div class="alert alert-danger" role="alert">${icon("alert")}<p>${esc(err.message)}</p></div>
                <button type="button" class="btn btn-sm btn-secondary" style="margin-top: 12px" data-retry>Thử lại</button></div>`;
        }
    }

    /* Tìm kiếm có độ trễ nhỏ để không vẽ lại liên tục khi đang gõ */
    let searchTimer;
    qInput.addEventListener("input", () => {
        clearTimeout(searchTimer);
        searchTimer = setTimeout(() => { page = 1; render(); }, 150);
    });
    listBox.addEventListener("click", async (event) => {
        const target = event.target.closest("button");
        if (!target) return;
        if (target.dataset.page) { page = Number(target.dataset.page); render(); listBox.scrollIntoView({ block: "nearest" }); return; }
        if ("clear" in target.dataset) { qInput.value = ""; filters.clear(); page = 1; render(); return; }
        if ("retry" in target.dataset) { load(); return; }
        if ("create" in target.dataset) { openForm(null); return; }

        const id = Number(target.dataset.edit || target.dataset.menu);
        const user = users.find((u) => u.id === id);
        if (!user) return;
        if (target.dataset.edit) openForm(user);
        if (target.dataset.menu) openRowMenu(user, target);
    });

    async function unlock(user) {
        try {
            Object.assign(user, await GPM.data.users.unlock(user.id));
            GPM.toast(`Đã mở khoá ${user.full_name}`);
            render();
        } catch (err) {
            GPM.toast(err.message, "danger");
        }
    }

    async function toggleActive(user) {
        const disabling = user.is_active;
        const ok = await GPM.confirm(disabling
            ? { title: "Vô hiệu hoá tài khoản?", message: `${user.full_name} sẽ không đăng nhập được cho tới khi được kích hoạt lại. Dữ liệu của tài khoản vẫn được giữ.`, confirmLabel: "Vô hiệu hoá", danger: true }
            : { title: "Kích hoạt tài khoản?", message: `${user.full_name} sẽ đăng nhập lại được.`, confirmLabel: "Kích hoạt" });
        if (!ok) return;
        try {
            Object.assign(user, await GPM.data.users.update(user.id, { is_active: !disabling }));
            GPM.toast(disabling ? "Đã vô hiệu hoá tài khoản" : "Đã kích hoạt tài khoản");
            render();
        } catch (err) {
            GPM.toast(err.message, "danger");
        }
    }

    /* ---------- Form thêm / sửa ---------- */
    function randomPassword() {
        // 10 ký tự, luôn có chữ và số; bỏ các ký tự dễ nhầm (0/O, 1/l/I)
        const letters = "abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ";
        const digits = "23456789";
        const all = letters + digits;
        const bytes = new Uint32Array(10);
        crypto.getRandomValues(bytes);
        const chars = Array.from(bytes, (b) => all[b % all.length]);
        chars[0] = letters[bytes[0] % letters.length];
        chars[9] = digits[bytes[9] % digits.length];
        return chars.join("");
    }

    function openForm(user) {
        const editing = !!user;
        const isMe = editing && user.id === me.id;
        const v = (key) => esc(editing ? user[key] || "" : "");
        const roleChoices = ROLE_CODES.map((code) => {
            const checked = editing && user.roles.includes(code) ? " checked" : "";
            const locked = isMe && code === "ADMIN" ? " disabled" : "";
            return `<label class="choice"><input type="checkbox" name="roles" value="${code}"${checked}${locked}>${esc(GPM.ROLE_LABELS[code])}</label>`;
        }).join("");

        const passwordBlock = editing
            ? `<label class="checkbox"><input type="checkbox" id="f-reset">Đặt lại mật khẩu</label>
               <div class="field" id="reset-field" hidden>
                   <label class="label" for="f-password">Mật khẩu mới</label>
                   <div class="row" style="flex-wrap: nowrap">
                       <input class="input mono" id="f-password" name="password" autocomplete="off">
                       <button type="button" class="btn btn-secondary" data-generate>Tạo</button>
                   </div>
                   <p class="hint">Gửi mật khẩu này cho người dùng. Họ sẽ phải đổi ở lần đăng nhập tiếp theo.</p>
               </div>`
            : `<div class="field">
                   <label class="label" for="f-password">Mật khẩu ban đầu <span class="required" aria-hidden="true">*</span></label>
                   <div class="row" style="flex-wrap: nowrap">
                       <input class="input mono" id="f-password" name="password" value="${randomPassword()}" autocomplete="off" required>
                       <button type="button" class="btn btn-secondary" data-generate>Tạo lại</button>
                   </div>
                   <p class="hint">Ít nhất 8 ký tự, có cả chữ và số. Người dùng phải đổi ở lần đăng nhập đầu.</p>
               </div>`;

        const close = GPM.openModal({
            title: editing ? "Sửa tài khoản" : "Thêm tài khoản",
            size: "lg",
            body: `<form class="form-stack" id="user-form" novalidate>
                <div class="form-grid">
                    <div class="field">
                        <label class="label" for="f-name">Họ và tên <span class="required" aria-hidden="true">*</span></label>
                        <input class="input" id="f-name" name="full_name" value="${v("full_name")}" maxlength="150" required>
                    </div>
                    <div class="field">
                        <label class="label" for="f-email">Email trường cấp <span class="required" aria-hidden="true">*</span></label>
                        <input class="input" id="f-email" name="email" type="email" value="${v("email")}" placeholder="ten@hust.edu.vn" required>
                    </div>
                    <div class="field">
                        <label class="label" for="f-code">Mã số</label>
                        <input class="input" id="f-code" name="user_code" value="${v("user_code")}" maxlength="20">
                        <p class="hint">MSSV, mã giảng viên hoặc mã nhân viên</p>
                    </div>
                    <div class="field">
                        <label class="label" for="f-phone">Số điện thoại</label>
                        <input class="input" id="f-phone" name="phone" type="tel" value="${v("phone")}" maxlength="20">
                    </div>
                </div>
                <fieldset class="field">
                    <legend class="label">Vai trò <span class="required" aria-hidden="true">*</span></legend>
                    <div class="choice-group" id="f-roles" tabindex="-1">${roleChoices}</div>
                    <p class="hint">Có thể chọn nhiều vai trò, ví dụ giảng viên kiêm chủ nhiệm bộ môn.${isMe ? " Bạn không thể tự bỏ vai trò Quản trị của mình." : ""}</p>
                </fieldset>
                <div class="field" id="department-field" hidden>
                    <label class="label" for="f-dept">Bộ môn <span class="required">*</span></label>
                    <select class="input" id="f-dept" name="department_id">
                        <option value="">Chọn bộ môn</option>
                        ${units.departments.map(d => `<option value="${d.id}"${d.id === user?.department_id ? " selected" : ""}>${esc(d.code)} · ${esc(d.name)}</option>`).join("")}
                    </select>
                </div>
                <fieldset class="field" id="faculty-field" hidden tabindex="-1">
                    <legend class="label">Khoa phụ trách <span class="required">*</span></legend>
                    <div class="choice-group">${units.faculties.map(f => `<label class="choice">
                        <input type="checkbox" name="faculty" value="${f.id}"${user?.faculty_ids?.includes(f.id) ? " checked" : ""}>${esc(f.name)}
                    </label>`).join("")}</div>
                </fieldset>
                ${passwordBlock}
            </form>`,
            actions: [
                { label: "Huỷ", variant: "secondary" },
                { label: editing ? "Lưu thay đổi" : "Tạo tài khoản", onClick: () => form.requestSubmit() },
            ],
        });

        const form = document.getElementById("user-form");
        const role = code => form.querySelector(`[name="roles"][value="${code}"]`);
        const facultyField = form.querySelector("#faculty-field");
        function refreshRoles() {
            const lecturer = role("LECTURER");
            lecturer.disabled = role("HEAD_OF_DEPT").checked || role("HEAD_OF_FACULTY").checked;
            if (lecturer.disabled) lecturer.checked = true;
            const profile = lecturer.checked || role("STUDENT").checked;
            form.querySelector("#department-field").hidden = !profile;
            facultyField.hidden = !role("HEAD_OF_FACULTY").checked;
            form.user_code.required = form.department_id.required = profile;
            form.querySelector('label[for="f-code"]').textContent = profile ? "Mã số *" : "Mã số";
        }
        form.querySelector("#f-roles").addEventListener("change", refreshRoles);
        refreshRoles();
        const submitBtn = document.querySelector(".modal-footer .btn:last-child");
        const passwordInput = form.querySelector("#f-password");
        const resetToggle = form.querySelector("#f-reset");

        form.querySelector("[data-generate]").addEventListener("click", () => { passwordInput.value = randomPassword(); });
        if (resetToggle) {
            resetToggle.addEventListener("change", () => {
                form.querySelector("#reset-field").hidden = !resetToggle.checked;
                if (resetToggle.checked && !passwordInput.value) passwordInput.value = randomPassword();
            });
        }

        form.addEventListener("submit", async (event) => {
            event.preventDefault();
            GPM.clearErrors(form);
            const name = form.full_name.value.trim();
            const email = form.email.value.trim().toLowerCase();
            const roles = [...form.querySelectorAll('input[name="roles"]:checked')].map((el) => el.value);
            if (isMe && !roles.includes("ADMIN")) roles.push("ADMIN");
            const wantsPassword = !editing || (resetToggle && resetToggle.checked);
            const password = passwordInput.value.trim();

            let firstInvalid = null;
            const invalid = (input, message) => { GPM.setFieldError(input, message); firstInvalid = firstInvalid || input; };
            if (!name) invalid(form.full_name, "Nhập họ và tên");
            if (!email) invalid(form.email, "Nhập email");
            else if (!EMAIL_RE.test(email)) invalid(form.email, "Phải là email trường cấp, đuôi .edu hoặc .edu.vn");
            const code = form.user_code.value.trim();
            if (code && !/^[A-Za-z0-9._-]{1,20}$/.test(code)) invalid(form.user_code, "Chỉ gồm chữ, số, dấu chấm, gạch");
            const rolesBox = form.querySelector("#f-roles");
            if (!roles.length) invalid(rolesBox, "Chọn ít nhất một vai trò");
            else GPM.setFieldError(rolesBox, "");
            if (wantsPassword && (password.length < 8 || !/[a-z]/i.test(password) || !/\d/.test(password))) {
                invalid(passwordInput, "Ít nhất 8 ký tự, có cả chữ và số");
            }
            const department_id = form.department_id.required ? Number(form.department_id.value) || null : null;
            const faculty_ids = facultyField.hidden ? [] :
                [...form.querySelectorAll("[name=faculty]:checked")].map(el => Number(el.value));
            if (form.user_code.required && !code) invalid(form.user_code, "Nhập mã số");
            if (form.department_id.required && !department_id) invalid(form.department_id, "Chọn bộ môn");
            if (!facultyField.hidden && !faculty_ids.length) invalid(facultyField, "Chọn khoa phụ trách");
            if (roles.includes("LECTURER") && roles.includes("STUDENT"))
                invalid(rolesBox, "Chỉ chọn một loại hồ sơ sinh viên hoặc giảng viên");
            if (firstInvalid) { firstInvalid.focus(); return; }

            const confirmed_heads = {};
            const transfers = [];
            function checkHead(kind, unit) {
                if (!unit.head_id || unit.head_id === user?.id) return;
                const old = users.find(u => u.id === unit.head_id);
                confirmed_heads[`${kind}:${unit.id}`] = unit.head_id;
                transfers.push(`${unit.name} (${old?.full_name || "#" + unit.head_id} → ${name})`);
            }
            if (roles.includes("HEAD_OF_DEPT"))
                units.departments.filter(d => d.id === department_id).forEach(d => checkHead("departments", d));
            units.faculties.filter(f => faculty_ids.includes(f.id)).forEach(f => checkHead("faculties", f));

            const body = {
                full_name: name,
                email,
                user_code: form.user_code.value.trim() || null,
                phone: form.phone.value.trim() || null,
                roles, department_id, faculty_ids, confirmed_heads,
            };
            if (!editing) { body.password = password; body.must_change_password = true; }
            if (editing && wantsPassword) { body.new_password = password; body.must_change_password = true; }

            if (transfers.length && !await GPM.confirm({
                title: "Xác nhận chuyển giao chức vụ",
                message: transfers.join(". ") + ". Người cũ mất quyền quản lý đơn vị được chuyển giao và vẫn giữ vai trò Giảng viên.",
                confirmLabel: "Xác nhận chuyển giao", danger: true,
            })) return;
            GPM.busy(submitBtn, true);
            try {
                if (editing) {
                    await GPM.data.users.update(user.id, body);
                    GPM.toast("Đã lưu thay đổi");
                } else {
                    await GPM.data.users.create(body);
                    GPM.toast(`Đã tạo tài khoản cho ${name}`);
                }
                close();
                await load();
            } catch (err) {
                GPM.busy(submitBtn, false);
                GPM.formError(form, err.message);
            }
        });
    }

    document.getElementById("create-btn").addEventListener("click", () => openForm(null));
    load();
})();
