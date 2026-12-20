/* S2.2 — Nhập danh sách tài khoản từ Excel / CSV */
(function () {
    const me = GPM.mountShell({ active: "import", title: "Nhập danh sách" });
    if (!me) return;
    const { esc, icon } = GPM;

    const MAX_BYTES = 5 * 1024 * 1024;
    const MAX_ROWS = 2000;
    const PAGE_SIZE = 20;
    const EMAIL_RE = /^[^\s@]+@[^\s@]+\.edu(\.[a-z]{2})?$/i;
    const CODE_RE = /^[A-Za-z0-9._-]{1,20}$/;
    // Thư viện đọc file Excel, chỉ tải khi người dùng chọn file .xlsx / .xls
    const SHEETJS_URL = "https://cdn.sheetjs.com/xlsx-0.20.3/package/dist/xlsx.full.min.js";

    /* Tên cột chấp nhận (đã bỏ dấu, viết thường) -> khoá chuẩn */
    const HEADER_ALIASES = {
        email: ["email", "e_mail", "thu_dien_tu"],
        full_name: ["ho_ten", "ho_va_ten", "full_name", "ten", "hoten"],
        roles: ["vai_tro", "vaitro", "role", "roles"],
        department_code: ["ma_bo_mon", "mabomon", "department_code"],
        user_code: ["ma_so", "maso", "mssv", "ma_sv", "ma_gv", "user_code", "ma"],
        phone: ["so_dien_thoai", "sdt", "dien_thoai", "phone"],
    };

    /* Cách ghi vai trò chấp nhận -> mã vai trò. Chỉ cho nhập SV hoặc GV qua file. */
    const ROLE_ALIASES = {
        STUDENT: ["sinh vien", "sv", "student"],
        LECTURER: ["giang vien", "gv", "lecturer"],
        HEAD_OF_DEPT: ["chu nhiem bo mon", "cnbm", "truong bo mon", "head_of_dept", "head_of_department"],
        HEAD_OF_FACULTY: ["chu nhiem khoa", "truong khoa", "cnk", "head_of_faculty"],
        ACADEMIC_STAFF: ["giao vu", "giao vu khoa", "academic_staff"],
        ADMIN: ["quan tri", "quan tri he thong", "admin", "system_admin"],
    };

    const els = {
        pick: document.getElementById("pick"),
        review: document.getElementById("review"),
        result: document.getElementById("result"),
        file: document.getElementById("file"),
        dropzone: document.getElementById("dropzone"),
        pickError: document.getElementById("pick-error"),
        fileName: document.getElementById("file-name"),
        summary: document.getElementById("summary"),
        rows: document.getElementById("rows"),
        importBtn: document.getElementById("import-btn"),
    };

    let rows = [];      // [{line, email, full_name, user_code, phone, roles, rolesText, errors[]}]
    let filter = "all";
    let page = 1;

    function setStep(n) {
        [1, 2, 3].forEach((i) => {
            const step = document.getElementById(`step-${i}`);
            step.classList.toggle("is-done", i < n);
            step.classList.toggle("is-current", i === n);
            if (i === n) step.setAttribute("aria-current", "step");
            else step.removeAttribute("aria-current");
        });
        els.pick.hidden = n !== 1;
        els.review.hidden = n !== 2;
        els.result.hidden = n !== 3;
    }

    function showPickError(message) {
        els.pickError.innerHTML = message ? `<div class="alert alert-danger" role="alert">${icon("alert")}<p>${esc(message)}</p></div>` : "";
    }

    /* ---------- Đọc file ---------- */
    function parseCsv(text) {
        const firstLine = text.split(/\r?\n/, 1)[0];
        const delimiter = (firstLine.match(/;/g) || []).length > (firstLine.match(/,/g) || []).length ? ";" : ",";
        const out = [];
        let row = [];
        let cell = "";
        let quoted = false;
        for (let i = 0; i < text.length; i += 1) {
            const ch = text[i];
            if (quoted) {
                if (ch === '"' && text[i + 1] === '"') { cell += '"'; i += 1; }
                else if (ch === '"') quoted = false;
                else cell += ch;
            } else if (ch === '"') quoted = true;
            else if (ch === delimiter) { row.push(cell); cell = ""; }
            else if (ch === "\n" || ch === "\r") {
                if (ch === "\r" && text[i + 1] === "\n") i += 1;
                row.push(cell); out.push(row); row = []; cell = "";
            } else cell += ch;
        }
        if (cell || row.length) { row.push(cell); out.push(row); }
        return out;
    }

    function loadSheetJs() {
        if (window.XLSX) return Promise.resolve(window.XLSX);
        return new Promise((resolve, reject) => {
            const script = document.createElement("script");
            script.src = SHEETJS_URL;
            script.onload = () => resolve(window.XLSX);
            script.onerror = () => reject(new Error("Không tải được thư viện đọc Excel. Kiểm tra mạng, hoặc lưu file dưới dạng CSV UTF-8 rồi thử lại."));
            document.head.appendChild(script);
        });
    }

    async function readTable(file) {
        const ext = file.name.split(".").pop().toLowerCase();
        if (ext === "csv") {
            const text = (await file.text()).replace(/^﻿/, "");
            return parseCsv(text);
        }
        if (ext === "xlsx" || ext === "xls") {
            const XLSX = await loadSheetJs();
            const book = XLSX.read(await file.arrayBuffer(), { type: "array" });
            const sheet = book.Sheets[book.SheetNames[0]];
            return XLSX.utils.sheet_to_json(sheet, { header: 1, raw: false, defval: "" });
        }
        throw new Error("Chỉ nhận file .xlsx, .xls hoặc .csv");
    }

    /* ---------- Kiểm tra dữ liệu ---------- */
    const headerKey = (h) => GPM.normalize(h).trim().replace(/[\s-]+/g, "_");

    function mapHeaders(headerRow) {
        const map = {};
        headerRow.forEach((h, index) => {
            const key = headerKey(h);
            Object.entries(HEADER_ALIASES).forEach(([field, aliases]) => {
                if (aliases.includes(key) && !(field in map)) map[field] = index;
            });
        });
        return map;
    }

    function parseRoles(text) {
        const roles = [];
        const unknown = [];
        String(text || "").split(/[;,/]/).map((p) => GPM.normalize(p).trim()).filter(Boolean).forEach((part) => {
            const code = Object.keys(ROLE_ALIASES).find((c) => ROLE_ALIASES[c].includes(part));
            if (code) { if (!roles.includes(code)) roles.push(code); }
            else unknown.push(part);
        });
        return { roles, unknown };
    }

    function validate(table, existing, units) {
        const map = mapHeaders(table[0] || []);
        const missing = ["email", "full_name", "roles", "user_code", "department_code"].filter((f) => !(f in map));
        if (missing.length) {
            const names = { email: "email", full_name: "ho_ten", roles: "vai_tro", user_code: "ma_so", department_code: "ma_bo_mon" };
            throw new Error(`File thiếu cột: ${missing.map((m) => names[m]).join(", ")}. Tải file mẫu để xem đúng định dạng.`);
        }

        const existingEmails = new Set(existing.map((u) => u.email.toLowerCase()));
        const existingCodes = new Set(existing.filter((u) => u.user_code).map((u) => String(u.user_code).toUpperCase()));
        const seenEmails = new Map();
        const departments = new Set(units.departments.map(d => d.code.toUpperCase()));
        const seenCodes = new Map();
        const cell = (r, f) => (f in map ? String(r[map[f]] ?? "").trim() : "");

        const out = [];
        table.slice(1).forEach((r, index) => {
            if (!r.some((c) => String(c).trim())) return; // bỏ dòng trống
            const line = index + 2;
            const row = {
                line,
                email: cell(r, "email").toLowerCase(),
                full_name: cell(r, "full_name").replace(/\s+/g, " "),
                department_code: cell(r, "department_code").toUpperCase(),
                user_code: cell(r, "user_code"),
                phone: cell(r, "phone"),
                rolesText: cell(r, "roles"),
                errors: [],
            };
            const { roles, unknown } = parseRoles(row.rolesText);
            row.roles = roles;

            if (!row.email) row.errors.push("Thiếu email");
            else if (!EMAIL_RE.test(row.email)) row.errors.push("Email không phải email trường cấp (.edu / .edu.vn)");
            else if (existingEmails.has(row.email)) row.errors.push("Email đã có tài khoản");
            else if (seenEmails.has(row.email)) row.errors.push(`Trùng email với dòng ${seenEmails.get(row.email)}`);

            if (!row.full_name) row.errors.push("Thiếu họ tên");

            if (!departments.has(row.department_code)) row.errors.push("Mã bộ môn thiếu hoặc không tồn tại");
            if (!row.user_code) row.errors.push("Thiếu mã số");
            if (row.user_code) {
                if (!CODE_RE.test(row.user_code)) row.errors.push("Mã số chỉ gồm chữ, số, dấu chấm, gạch (tối đa 20 ký tự)");
                else if (existingCodes.has(row.user_code.toUpperCase())) row.errors.push("Mã số đã có tài khoản");
                else if (seenCodes.has(row.user_code.toUpperCase())) row.errors.push(`Trùng mã số với dòng ${seenCodes.get(row.user_code.toUpperCase())}`);
            }

            if (unknown.length) row.errors.push(`Vai trò không hợp lệ: ${unknown.join(", ")}`);
            else if (!roles.length) row.errors.push("Thiếu vai trò");
            else if (roles.length !== 1 || !["LECTURER", "STUDENT"].includes(roles[0])) row.errors.push("Chỉ nhập sinh viên hoặc giảng viên");

            if (row.email && !seenEmails.has(row.email)) seenEmails.set(row.email, line);
            if (row.user_code && !seenCodes.has(row.user_code.toUpperCase())) seenCodes.set(row.user_code.toUpperCase(), line);
            out.push(row);
        });

        if (!out.length) throw new Error("File không có dòng dữ liệu nào ngoài dòng tên cột.");
        if (out.length > MAX_ROWS) throw new Error(`File có ${out.length} dòng, vượt quá ${MAX_ROWS}. Chia nhỏ file rồi nhập lần lượt.`);
        return out;
    }

    async function handleFile(file) {
        showPickError("");
        if (!file) return;
        if (file.size > MAX_BYTES) { showPickError("File lớn hơn 5 MB."); return; }
        els.dropzone.classList.add("is-dragover");
        try {
            const [table, existing, units] = await Promise.all([readTable(file), GPM.data.users.list(), GPM.data.users.units()]);
            rows = validate(table, existing, units);
            els.fileName.textContent = file.name;
            filter = "all";
            page = 1;
            renderReview();
            setStep(2);
        } catch (err) {
            showPickError(err.message);
        } finally {
            els.dropzone.classList.remove("is-dragover");
            els.file.value = "";
        }
    }

    /* ---------- Bước 2: xem trước ---------- */
    function renderReview() {
        const errorCount = rows.filter((r) => r.errors.length).length;
        const okCount = rows.length - errorCount;
        els.summary.innerHTML = `
            <div><p class="text-sm muted">Tổng số dòng</p><p class="summary-value">${rows.length}</p></div>
            <div><p class="text-sm muted">Hợp lệ</p><p class="summary-value summary-ok">${okCount}</p></div>
            <div><p class="text-sm muted">Có lỗi</p><p class="summary-value${errorCount ? " summary-error" : ""}">${errorCount}</p></div>`;
        document.getElementById("count-all").textContent = rows.length;
        document.getElementById("count-error").textContent = errorCount;
        document.getElementById("count-ok").textContent = okCount;
        document.querySelectorAll(".tab").forEach((t) => t.setAttribute("aria-selected", String(t.dataset.filter === filter)));

        els.importBtn.disabled = okCount === 0;
        els.importBtn.textContent = okCount
            ? `Nhập ${okCount} tài khoản hợp lệ${errorCount ? `, bỏ qua ${errorCount} dòng lỗi` : ""}`
            : "Không có dòng hợp lệ để nhập";

        const visible = rows.filter((r) => filter === "all" || (filter === "error" ? r.errors.length : !r.errors.length));
        if (!visible.length) {
            els.rows.innerHTML = `<div class="empty">${icon("check")}<h3>Không có dòng nào</h3></div>`;
            return;
        }
        const pages = Math.max(1, Math.ceil(visible.length / PAGE_SIZE));
        page = Math.min(page, pages);
        const slice = visible.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE);
        els.rows.innerHTML = `
            <div class="table-wrap"><table class="table table-stack">
                <thead><tr>
                    <th scope="col">Họ tên</th><th scope="col" class="col-num">Dòng</th><th scope="col">Mã số</th><th scope="col">Bộ môn</th>
                    <th scope="col">Vai trò</th><th scope="col">Kiểm tra</th>
                </tr></thead>
                <tbody>${slice.map((r) => `<tr>
                    <td><div class="cell-main">${esc(r.full_name || "—")}</div><div class="cell-sub">${esc(r.email || "—")}</div></td>
                    <td data-label="Dòng" class="col-num">${r.line}</td>
                    <td data-label="Mã số" class="num">${esc(r.user_code || "—")}</td><td data-label="Bộ môn">${esc(r.department_code || "—")}</td>
                    <td data-label="Vai trò"><div class="tags">${r.roles.length
                        ? r.roles.map((c) => `<span class="tag">${esc(GPM.ROLE_LABELS[c])}</span>`).join("")
                        : `<span class="muted">${esc(r.rolesText || "—")}</span>`}</div></td>
                    <td data-label="Kiểm tra">${r.errors.length
                        ? `<span class="field-error">${r.errors.map(esc).join("<br>")}</span>`
                        : '<span class="badge badge-success">Hợp lệ</span>'}</td>
                </tr>`).join("")}</tbody>
            </table></div>
            ${pages > 1 ? GPM.renderPagination({ total: visible.length, page, size: PAGE_SIZE }) : ""}`;
    }

    /* ---------- Bước 3: nhập ---------- */
    async function runImport() {
        const valid = rows.filter((r) => !r.errors.length)
            .map(({ line, email, full_name, user_code, department_code, phone, roles }) => ({ line, email, full_name, department_code, user_code: user_code || null, phone: phone || null, roles }));
        GPM.busy(els.importBtn, true);
        try {
            const res = await GPM.data.users.importRows(valid);
            const skipped = rows.filter((r) => r.errors.length).map((r) => ({ line: r.line, message: r.errors.join("; ") }));
            renderResult(res, skipped);
            setStep(3);
        } catch (err) {
            GPM.toast(err.message, "danger");
        } finally {
            GPM.busy(els.importBtn, false);
        }
    }

    function renderResult(res, skipped) {
        const created = res.created || [];
        const serverErrors = (res.errors || []).map((e) => ({ line: e.line, message: e.message }));
        const allErrors = [...skipped, ...serverErrors].sort((a, b) => a.line - b.line);
        const tone = res.success ? (allErrors.length ? "warning" : "success") : "danger";
        const headline = res.success
            ? `Đã tạo ${res.success} tài khoản${allErrors.length ? `, ${allErrors.length} dòng không nhập được` : ""}.`
            : "Không tạo được tài khoản nào.";
        const previewCreated = created.slice(0, 20);

        els.result.innerHTML = `
            <div class="alert alert-${tone}" role="status">${icon(tone === "success" ? "check" : "alert")}
                <p><strong>${esc(headline)}</strong> Mật khẩu ban đầu chỉ hiển thị một lần sau khi nhập; người dùng phải đổi ở lần đăng nhập đầu.</p></div>
            ${created.length ? `<section class="card">
                <div class="card-header">
                    <div>
                        <h2>Mật khẩu ban đầu</h2>
                        <p class="text-sm muted">Lưu lại để gửi cho người dùng; rời khỏi trang sẽ không xem lại được.</p>
                    </div>
                    <button type="button" class="btn btn-sm btn-secondary" id="created-csv">Tải danh sách mật khẩu</button>
                </div>
                <div class="table-wrap"><table class="table table-stack">
                    <thead><tr>
                        <th scope="col">Họ tên</th>
                        <th scope="col">Mã số</th>
                        <th scope="col">Mật khẩu ban đầu</th>
                    </tr></thead>
                    <tbody>${previewCreated.map((u) => `<tr>
                        <td><div class="cell-main">${esc(u.full_name)}</div><div class="cell-sub">${esc(u.email)}</div></td>
                        <td data-label="Mã số" class="num">${esc(u.user_code || "—")}</td>
                        <td data-label="Mật khẩu ban đầu"><code class="mono">${esc(u.initial_password)}</code></td>
                    </tr>`).join("")}</tbody>
                </table></div>
                ${created.length > previewCreated.length ? `<div class="card-footer"><p class="text-sm muted">Đang hiện ${previewCreated.length} / ${created.length} tài khoản đầu. Tải file CSV để xem đầy đủ.</p></div>` : ""}
            </section>` : ""}
            ${allErrors.length ? `<section class="card">
                <div class="card-header"><h2>Dòng không nhập được</h2>
                    <button type="button" class="btn btn-sm btn-secondary" id="error-csv">Tải danh sách lỗi</button></div>
                <div class="table-wrap"><table class="table">
                    <thead><tr><th scope="col" class="col-num" style="width: 80px">Dòng</th><th scope="col">Lý do</th></tr></thead>
                    <tbody>${allErrors.map((e) => `<tr><td class="col-num">${e.line}</td><td>${esc(e.message)}</td></tr>`).join("")}</tbody>
                </table></div></section>` : ""}
            <div class="form-actions">
                <button type="button" class="btn btn-secondary" id="again-btn">Nhập file khác</button>
                <a class="btn" href="${GPM.pageHref("users")}">Xem danh sách tài khoản</a>
            </div>`;

        document.getElementById("again-btn").addEventListener("click", reset);
        const createdCsvBtn = document.getElementById("created-csv");
        if (createdCsvBtn) {
            createdCsvBtn.addEventListener("click", () => downloadCsv(
                "tai_khoan_da_tao.csv",
                [["dong", "email", "ho_ten", "ma_so", "mat_khau_ban_dau"], ...created.map((u) => [u.line, u.email, u.full_name, u.user_code || "", u.initial_password])],
            ));
        }
        const csvBtn = document.getElementById("error-csv");
        if (csvBtn) csvBtn.addEventListener("click", () => downloadCsv("loi_nhap_danh_sach.csv", [["dong", "ly_do"], ...allErrors.map((e) => [e.line, e.message])]));
        els.result.querySelector(".alert").focus?.();
    }

    function reset() {
        rows = [];
        showPickError("");
        setStep(1);
    }

    /* ---------- File mẫu / tải CSV ---------- */
    function downloadCsv(filename, data) {
        const csv = data.map((r) => r.map((c) => {
            const s = String(c ?? "");
            return /[",;\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
        }).join(",")).join("\r\n");
        // BOM để Excel mở đúng tiếng Việt
        const blob = new Blob(["﻿" + csv], { type: "text/csv;charset=utf-8" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        a.remove();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
    }

    document.getElementById("template-btn").addEventListener("click", () => downloadCsv("mau_nhap_tai_khoan.csv", [
        ["email", "ho_ten", "vai_tro", "ma_so", "ma_bo_mon", "so_dien_thoai"],
        ["duc.nm226001@sis.hust.edu.vn", "Nguyễn Minh Đức", "Sinh viên", "20226001", "CS", ""],
        ["binh.lt@hust.edu.vn", "Lê Thị Bình", "Giảng viên", "GV002", "CE", "0912345678"],
    ]));

    /* ---------- Sự kiện ---------- */
    els.file.addEventListener("change", () => handleFile(els.file.files[0]));
    ["dragenter", "dragover"].forEach((type) => els.dropzone.addEventListener(type, (e) => { e.preventDefault(); els.dropzone.classList.add("is-dragover"); }));
    ["dragleave", "drop"].forEach((type) => els.dropzone.addEventListener(type, (e) => { e.preventDefault(); els.dropzone.classList.remove("is-dragover"); }));
    els.dropzone.addEventListener("drop", (e) => handleFile(e.dataTransfer.files[0]));

    document.querySelector(".tabs").addEventListener("click", (e) => {
        const tab = e.target.closest(".tab");
        if (!tab) return;
        filter = tab.dataset.filter;
        page = 1;
        renderReview();
    });
    els.rows.addEventListener("click", (e) => {
        const btn = e.target.closest("[data-page]");
        if (btn) { page = Number(btn.dataset.page); renderReview(); }
    });
    document.getElementById("change-file").addEventListener("click", reset);
    document.getElementById("cancel-btn").addEventListener("click", reset);
    els.importBtn.addEventListener("click", runImport);
})();
