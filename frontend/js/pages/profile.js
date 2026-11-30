/* S2.1 — Hồ sơ cá nhân & đổi mật khẩu (US1.2: bắt đổi mật khẩu do nhà trường cấp) */
(function () {
    const me = GPM.mountShell({ active: "profile", title: "Hồ sơ cá nhân" });
    if (!me) return;
    const { esc, icon } = GPM;

    const PHONE_RE = /^\+?[0-9][0-9 .-]{7,18}$/;
    const infoBox = document.getElementById("info");
    const mustChangeBox = document.getElementById("must-change");
    const passwordCard = document.getElementById("password");
    const form = document.getElementById("password-form");
    const current = document.getElementById("current-password");
    const next = document.getElementById("new-password");
    const confirm = document.getElementById("confirm-password");
    const submitBtn = document.getElementById("password-submit");
    const rules = document.getElementById("password-rules");

    let profile = null;
    let editingPhone = false;

    document.getElementById("pw-username").value = me.email;

    /* ---------- Nhắc đổi mật khẩu mặc định ---------- */
    function renderMustChange(show) {
        mustChangeBox.innerHTML = show
            ? `<div class="alert alert-warning profile-alert" role="status">${icon("lock")}
                   <p><strong>Bạn đang dùng mật khẩu do nhà trường cấp.</strong> Đổi sang mật khẩu của riêng bạn để bảo vệ tài khoản.</p>
               </div>`
            : "";
    }

    /* ---------- Thông tin tài khoản ---------- */
    function row(label, value, extra = "") {
        return `<div class="profile-row"><dt>${esc(label)}</dt><dd>${value}${extra}</dd></div>`;
    }

    function renderInfo(notice) {
        const p = profile;
        const roles = (me.allRoles || p.roles || [])
            .map((r) => `<span class="tag">${esc(GPM.ROLE_LABELS[r] || r)}</span>`).join("");

        const phone = editingPhone
            ? `<form class="phone-form" id="phone-form" novalidate>
                   <div class="field">
                       <label class="sr-only" for="phone-input">Số điện thoại</label>
                       <input class="input" id="phone-input" type="tel" value="${esc(p.phone || "")}" maxlength="20" autocomplete="tel" placeholder="0912 345 678">
                   </div>
                   <div class="row">
                       <button type="button" class="btn btn-sm btn-secondary" data-cancel-phone>Huỷ</button>
                       <button type="submit" class="btn btn-sm" id="phone-submit">Lưu</button>
                   </div>
               </form>`
            : `<span class="profile-value">${p.phone ? esc(p.phone) : '<span class="muted">Chưa có</span>'}</span>
               <button type="button" class="btn btn-ghost btn-sm" data-edit-phone>${icon("pencil", "icon-sm")}Sửa</button>`;

        infoBox.removeAttribute("aria-busy");
        infoBox.innerHTML = `
            ${notice ? `<div class="alert alert-warning" role="status">${icon("info")}<p>${esc(notice)}</p></div>` : ""}
            <dl class="profile-list">
                ${row("Họ và tên", esc(p.full_name))}
                ${row("Email", esc(p.email))}
                ${p.user_code ? row("Mã số", `<span class="num">${esc(p.user_code)}</span>`) : ""}
                ${row("Vai trò", `<div class="tags">${roles}</div>`)}
                <div class="profile-row"><dt>Số điện thoại</dt><dd class="profile-phone">${phone}</dd></div>
            </dl>
            <p class="hint">Họ tên, email, mã số và vai trò do Giáo vụ khoa hoặc quản trị hệ thống quản lý. Cần sửa thì liên hệ họ.</p>`;

        if (editingPhone) {
            const input = document.getElementById("phone-input");
            input.focus();
            input.select();
            document.getElementById("phone-form").addEventListener("submit", savePhone);
        }
    }

    infoBox.addEventListener("click", (event) => {
        if (event.target.closest("[data-edit-phone]")) { editingPhone = true; renderInfo(); }
        if (event.target.closest("[data-cancel-phone]")) {
            editingPhone = false;
            renderInfo();
            infoBox.querySelector("[data-edit-phone]").focus();
        }
    });
    infoBox.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && editingPhone) {
            editingPhone = false;
            renderInfo();
            infoBox.querySelector("[data-edit-phone]").focus();
        }
    });

    async function savePhone(event) {
        event.preventDefault();
        const phoneForm = event.currentTarget;
        const input = document.getElementById("phone-input");
        const value = input.value.trim();
        GPM.clearErrors(phoneForm);
        if (value && !PHONE_RE.test(value)) {
            GPM.setFieldError(input, "Số điện thoại chỉ gồm chữ số, có thể có dấu cách, chấm, gạch");
            input.focus();
            return;
        }
        if (value === (profile.phone || "")) { editingPhone = false; renderInfo(); return; }

        const button = document.getElementById("phone-submit");
        GPM.busy(button, true);
        try {
            const updated = await GPM.data.profile.update({ phone: value || null });
            profile = { ...profile, ...updated };
            GPM.updateSessionUser({ phone: profile.phone });
            editingPhone = false;
            renderInfo();
            GPM.toast("Đã lưu số điện thoại");
        } catch (err) {
            GPM.busy(button, false);
            GPM.formError(phoneForm, err.message);
        }
    }

    async function loadProfile() {
        try {
            profile = await GPM.data.profile.get();
            renderInfo();
        } catch (err) {
            // Không tải được thì vẫn hiện thông tin đã lưu lúc đăng nhập
            profile = { ...me, roles: me.allRoles };
            renderInfo(`Chưa tải được thông tin mới nhất: ${err.message}`);
        }
        renderMustChange(!!(profile.must_change_password ?? me.must_change_password));
        // Phần thông tin vừa đổi chiều cao -> cuộn lại cho đúng
        if (location.hash === "#password") focusPassword();
    }

    /* ---------- Đổi mật khẩu ---------- */
    form.querySelectorAll("[data-reveal]").forEach((button) => {
        button.addEventListener("click", () => {
            const input = document.getElementById(button.dataset.reveal);
            const show = input.type === "password";
            input.type = show ? "text" : "password";
            button.setAttribute("aria-pressed", String(show));
            button.setAttribute("aria-label", show ? "Ẩn mật khẩu" : "Hiện mật khẩu");
            button.innerHTML = icon(show ? "eyeOff" : "eye");
        });
    });

    function checkRules() {
        const value = next.value;
        const result = {
            length: value.length >= 8,
            mix: /[a-z]/i.test(value) && /\d/.test(value),
            different: !!value && value !== current.value,
        };
        rules.querySelectorAll("[data-rule]").forEach((li) => {
            const ok = result[li.dataset.rule];
            li.classList.toggle("is-ok", ok);
            li.innerHTML = `${icon(ok ? "tick" : "circle", "icon-sm")}${esc(li.textContent)}`;
        });
        return result.length && result.mix && result.different;
    }

    [current, next].forEach((input) => input.addEventListener("input", checkRules));
    [current, next, confirm].forEach((input) => input.addEventListener("input", () => {
        if (input.getAttribute("aria-invalid") === "true") GPM.setFieldError(input, "");
    }));

    form.addEventListener("submit", async (event) => {
        event.preventDefault();
        GPM.clearErrors(form);

        let firstInvalid = null;
        const invalid = (input, message) => { GPM.setFieldError(input, message); firstInvalid = firstInvalid || input; };
        if (!current.value) invalid(current, "Nhập mật khẩu hiện tại");
        if (!next.value) invalid(next, "Nhập mật khẩu mới");
        else if (!checkRules()) invalid(next, "Mật khẩu mới chưa đạt các yêu cầu bên dưới");
        if (!confirm.value) invalid(confirm, "Nhập lại mật khẩu mới");
        else if (next.value && confirm.value !== next.value) invalid(confirm, "Không khớp với mật khẩu mới");
        if (firstInvalid) { firstInvalid.focus(); return; }

        GPM.busy(submitBtn, true);
        try {
            await GPM.data.profile.changePassword({ current_password: current.value, new_password: next.value });
            form.reset();
            checkRules();
            if (profile) profile.must_change_password = false;
            GPM.updateSessionUser({ must_change_password: false });
            renderMustChange(false);
            GPM.toast("Đã đổi mật khẩu");
        } catch (err) {
            // Backend trả 400 khi mật khẩu hiện tại sai (không dùng 401 vì 401 sẽ đăng xuất)
            if (err.status === 400 && /hiện tại/i.test(err.message)) {
                GPM.setFieldError(current, err.message);
                current.value = "";
                current.focus();
            } else {
                GPM.formError(form, err.message);
            }
        } finally {
            GPM.busy(submitBtn, false);
        }
    });

    /* Mở từ menu "Đổi mật khẩu" (profile.html#password) hoặc khi bị bắt đổi mật khẩu */
    function focusPassword() {
        passwordCard.scrollIntoView({ block: "start" });
        current.focus({ preventScroll: true });
    }
    if (location.hash === "#password") focusPassword();
    window.addEventListener("hashchange", () => { if (location.hash === "#password") focusPassword(); });

    checkRules();
    loadProfile();
})();
