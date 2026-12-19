/* Trang đăng nhập (S2.1) */
(function () {
    const { esc, icon } = GPM;
    GPM.renderIcons();

    const account = GPM.currentUser();
    if (account) {
        location.replace(account.must_change_password ? "profile.html#password" : "dashboard.html");
        return;
    }

    const form = document.getElementById("login-form");
    const email = document.getElementById("email");
    const password = document.getElementById("password");
    const submit = document.getElementById("submit");
    const errorBox = document.getElementById("login-error");
    const toggle = document.getElementById("toggle-password");

    /* ---- Hiện / ẩn mật khẩu ---- */
    toggle.addEventListener("click", () => {
        const show = password.type === "password";
        password.type = show ? "text" : "password";
        toggle.setAttribute("aria-pressed", String(show));
        toggle.setAttribute("aria-label", show ? "Ẩn mật khẩu" : "Hiện mật khẩu");
        toggle.innerHTML = icon(show ? "eyeOff" : "eye");
    });

    function setFieldError(input, message) {
        const box = document.getElementById(`${input.id}-error`);
        input.setAttribute("aria-invalid", message ? "true" : "false");
        if (message) input.setAttribute("aria-describedby", box.id);
        else input.removeAttribute("aria-describedby");
        box.textContent = message || "";
        box.hidden = !message;
    }

    function showAlert(type, iconName, html) {
        errorBox.innerHTML = `<div class="alert alert-${type}" role="alert">${icon(iconName)}<p>${html}</p></div>`;
    }

    function validate() {
        let ok = true;
        const value = email.value.trim();
        if (!value) {
            setFieldError(email, "Nhập email");
            ok = false;
        } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value)) {
            setFieldError(email, "Email chưa đúng định dạng");
            ok = false;
        } else {
            setFieldError(email, "");
        }
        if (!password.value) {
            setFieldError(password, "Nhập mật khẩu");
            ok = false;
        } else {
            setFieldError(password, "");
        }
        return ok;
    }

    [email, password].forEach((input) =>
        input.addEventListener("input", () => {
            if (input.getAttribute("aria-invalid") === "true") validate();
        })
    );

    form.addEventListener("submit", async (event) => {
        event.preventDefault();
        errorBox.innerHTML = "";
        if (!validate()) {
            form.querySelector('[aria-invalid="true"]').focus();
            return;
        }

        submit.classList.add("is-loading");
        submit.disabled = true;
        try {
            const data = await GPM.api("/api/auth/login", {
                method: "POST",
                body: { email: email.value.trim().toLowerCase(), password: password.value },
            });
            GPM.saveSession(data.access_token, data.user);
            // US1.2: tài khoản còn dùng mật khẩu mặc định thì vào thẳng phần đổi mật khẩu
            location.href = data.user.must_change_password ? "profile.html#password" : "dashboard.html";
        } catch (err) {
            if (err.status === 423) {
                showAlert("warning", "clock", `<strong>Tài khoản đang bị khoá tạm thời.</strong> ${esc(err.message)}`);
            } else if (err.status === 403) {
                showAlert("danger", "lock", `<strong>Tài khoản đã bị vô hiệu hoá.</strong> Liên hệ Giáo vụ khoa hoặc quản trị hệ thống.`);
            } else if (err.status === 401) {
                showAlert("danger", "alert", "Email hoặc mật khẩu không đúng. Sai 3 lần liên tiếp tài khoản sẽ bị khoá 15 phút.");
                password.value = "";
                password.focus();
            } else {
                showAlert("danger", "alert", esc(err.message));
            }
        } finally {
            submit.classList.remove("is-loading");
            submit.disabled = false;
        }
    });
})();
