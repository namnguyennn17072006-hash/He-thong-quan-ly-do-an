/*
  Phiên đăng nhập + vai trò + gọi API.
  Hợp đồng API đang theo nhánh demo-fastapi-html:
    POST /api/auth/login {email, password} -> {access_token, user: {id, full_name, email, roles[]}}
  Xem thử giao diện không cần backend: thêm ?preview=ADMIN (hoặc STUDENT, LECTURER,
  HEAD_OF_DEPT, HEAD_OF_FACULTY, ACADEMIC_STAFF) vào URL của trang trong app. Chỉ có tác dụng trên localhost.
*/
(function () {
    const GPM = (window.GPM = window.GPM || {});
    const TOKEN_KEY = "gpm_token";
    const USER_KEY = "gpm_user";

    /* Hai bộ mã vai trò đang tồn tại (schema main / nhánh demo) — quy về một */
    const ROLE_ALIASES = {
        HEAD_OF_DEPARTMENT: "HEAD_OF_DEPT",
        SYSTEM_ADMIN: "ADMIN",
    };

    GPM.ROLE_LABELS = {
        STUDENT: "Sinh viên",
        LECTURER: "Giảng viên",
        HEAD_OF_DEPT: "Chủ nhiệm bộ môn",
        HEAD_OF_FACULTY: "Chủ nhiệm khoa",
        ACADEMIC_STAFF: "Giáo vụ khoa",
        ADMIN: "Quản trị hệ thống",
    };

    /* Thứ tự ưu tiên khi hiển thị vai trò chính của người có nhiều vai trò */
    const ROLE_ORDER = ["ADMIN", "ACADEMIC_STAFF", "HEAD_OF_FACULTY", "HEAD_OF_DEPT", "LECTURER", "STUDENT"];

    const PREVIEW_USERS = {
        STUDENT: { id: 0, full_name: "Nguyễn Minh Đức", email: "sv01@sis.hust.edu.vn", roles: ["STUDENT"] },
        LECTURER: { id: 0, full_name: "Lê Thị Bình", email: "binh.le@hust.edu.vn", roles: ["LECTURER"] },
        HEAD_OF_DEPT: { id: 0, full_name: "Trần Văn An", email: "an.tran@hust.edu.vn", roles: ["LECTURER", "HEAD_OF_DEPT"] },
        HEAD_OF_FACULTY: { id: 0, full_name: "Lã Thế Vinh", email: "vinh.lt@hust.edu.vn", roles: ["LECTURER", "HEAD_OF_FACULTY"] },
        ACADEMIC_STAFF: { id: 0, full_name: "Nguyễn Thu Hà", email: "ha.nguyen@hust.edu.vn", roles: ["ACADEMIC_STAFF"] },
        ADMIN: { id: 0, full_name: "Quản trị hệ thống", email: "admin@hust.edu.vn", roles: ["ADMIN"] },
    };

    function normalizeRoles(roles) {
        return [...new Set((roles || []).map((r) => ROLE_ALIASES[r] || r))];
    }

    function readStorage(key) {
        try { return localStorage.getItem(key); } catch { return null; }
    }

    function writeStorage(key, value) {
        try {
            if (value === null) localStorage.removeItem(key);
            else localStorage.setItem(key, value);
        } catch { /* trình duyệt chặn lưu trữ */ }
    }

    /* Chế độ xem thử chỉ bật khi chạy trên máy (localhost), không bật trên máy chủ thật */
    const LOCAL_HOSTS = ["localhost", "127.0.0.1", "[::1]"];
    function isLocalHost() {
        const host = location.hostname;
        return LOCAL_HOSTS.includes(host) || host.endsWith(".localhost");
    }

    GPM.previewRole = function () {
        if (!isLocalHost()) return null;
        const role = new URLSearchParams(location.search).get("preview");
        return role && PREVIEW_USERS[role] ? role : null;
    };

    /** Người dùng hiện tại, hoặc null nếu chưa đăng nhập. */
    GPM.currentUser = function () {
        const preview = GPM.previewRole();
        if (preview) return { ...PREVIEW_USERS[preview], preview: true };
        try {
            const user = JSON.parse(readStorage(USER_KEY) || "null");
            if (!user || !readStorage(TOKEN_KEY)) return null;
            return { ...user, roles: normalizeRoles(user.roles) };
        } catch {
            return null;
        }
    };

    GPM.hasRole = function (user, ...roles) {
        return !!user && user.roles.some((r) => roles.includes(r));
    };

    GPM.primaryRole = function (user) {
        return ROLE_ORDER.find((r) => user.roles.includes(r)) || user.roles[0];
    };

    GPM.saveSession = function (token, user) {
        writeStorage(TOKEN_KEY, token);
        writeStorage(USER_KEY, JSON.stringify({ ...user, roles: normalizeRoles(user.roles) }));
    };

    /** Cập nhật thông tin người dùng đã lưu (vd sau khi đổi mật khẩu, sửa số điện thoại). */
    GPM.updateSessionUser = function (patch) {
        if (GPM.previewRole()) return;
        try {
            const user = JSON.parse(readStorage(USER_KEY) || "null");
            if (user) writeStorage(USER_KEY, JSON.stringify({ ...user, ...patch }));
        } catch { /* bỏ qua */ }
    };

    GPM.logout = function () {
        writeStorage(TOKEN_KEY, null);
        writeStorage(USER_KEY, null);
        location.href = "login.html";
    };

    /** Trang trong app gọi hàm này đầu tiên: chưa đăng nhập thì chuyển về login. */
    GPM.requireUser = function () {
        const user = GPM.currentUser();
        if (!user) {
            location.replace("login.html");
            return null;
        }
        return user;
    };

    // An admin may reset the password while this session is open.
    function checkPasswordRequired(response, token) {
        if (response.status !== 403 || response.headers.get("X-Password-Change-Required") !== "true") return;
        if (token && token === readStorage(TOKEN_KEY)) {
            GPM.updateSessionUser({ must_change_password: true });
            location.replace("profile.html#password");
        }
    }

    /* ---------- API ---------- */
    GPM.ApiError = class extends Error {
        constructor(status, message) {
            super(message);
            this.status = status;
        }
    };

    /*
      Backend đặt API dưới /api (FastAPI, nhánh feature/backend; /api/v1 chỉ còn là bí danh cũ
      cho auth và semesters). Trong code frontend viết "/api/users"...; GPM.api đổi tiền tố
      "/api/" thành GPM.API_BASE. Backend đổi tiền tố thì chỉ sửa dòng này.
    */
    GPM.API_BASE = "/api";
    const toApiUrl = (path) => path.replace(/^\/api\//, `${GPM.API_BASE}/`);

    /* FastAPI trả {"detail": "Not Found"} khi đường dẫn chưa có: coi là backend chưa làm chức năng này */
    const isMissingRoute = (data, status) =>
        (status === 404 && data && data.detail === "Not Found") || status === 405 || status === 501;

    /* Ưu tiên thông báo backend gửi về; không có thì dùng câu dễ hiểu theo mã lỗi */
    function errorMessage(data, status) {
        const detail = data && data.detail;
        if (isMissingRoute(data, status)) {
            return "Backend chưa có chức năng này. Muốn xem trước giao diện, thêm ?preview=ADMIN (hoặc vai trò khác) vào cuối địa chỉ trang.";
        }
        if (typeof detail === "string") return detail;
        if (Array.isArray(detail)) return detail.map((e) => (e.msg || "").replace(/^Value error, /, "")).join("; ");
        if (status === 403) return "Bạn không có quyền thực hiện thao tác này.";
        if (status === 404 || status === 405 || status === 501 || status === 502 || status === 503 || status === 504) {
            return `Máy chủ chưa sẵn sàng (mã ${status}). Thử lại sau hoặc báo cho nhóm backend.`;
        }
        if (status >= 500) return `Máy chủ gặp lỗi (mã ${status}). Thử lại sau.`;
        return `Yêu cầu không thành công (mã ${status}).`;
    }

    /** GPM.api("/api/users", { method: "POST", body: {...}, query: {q: "an"} }) -> gọi GPM.API_BASE + "/users" */
    GPM.api = async function (path, { method = "GET", body, query } = {}) {
        let url = toApiUrl(path);
        if (query) {
            const params = new URLSearchParams();
            Object.entries(query).forEach(([k, v]) => {
                if (v !== undefined && v !== null && v !== "") params.append(k, v);
            });
            if (params.toString()) url += `?${params}`;
        }

        // FormData (upload file): để trình duyệt tự đặt Content-Type multipart kèm boundary
        const isForm = typeof FormData !== "undefined" && body instanceof FormData;
        const headers = { Accept: "application/json" };
        if (body !== undefined && !isForm) headers["Content-Type"] = "application/json";
        const token = readStorage(TOKEN_KEY);
        if (token) headers.Authorization = `Bearer ${token}`;

        let response;
        try {
            response = await fetch(url, { method, headers, body: body === undefined ? undefined : (isForm ? body : JSON.stringify(body)) });
        } catch {
            throw new GPM.ApiError(0, "Không kết nối được máy chủ. Kiểm tra backend đã chạy chưa.");
        }

        if (response.status === 401 && !path.startsWith("/api/auth/login")) {
            GPM.logout();
            throw new GPM.ApiError(401, "Phiên đăng nhập đã hết hạn");
        }
        if (response.status === 204) return null;
        checkPasswordRequired(response, token);

        const data = await response.json().catch(() => null);
        if (!response.ok) {
            const error = new GPM.ApiError(response.status, errorMessage(data, response.status));
            error.missing = isMissingRoute(data, response.status);   // trang có thể hiện nhẹ nhàng hơn
            throw error;
        }
        return data;
    };

    /** Trình duyệt lưu một Blob thành file */
    GPM.saveBlob = function (blob, fileName) {
        const href = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = href;
        a.download = fileName || "tai-lieu";
        document.body.appendChild(a);
        a.click();
        a.remove();
        setTimeout(() => URL.revokeObjectURL(href), 1000);
    };

    /**
      Tải file cần đăng nhập (link <a href> thường không gửi kèm token):
      GPM.download("/api/attachments/5/download", "bao_cao.pdf")
    */
    GPM.download = async function (path, fileName) {
        const headers = {};
        const token = readStorage(TOKEN_KEY);
        if (token) headers.Authorization = `Bearer ${token}`;
        let response;
        try {
            response = await fetch(toApiUrl(path), { headers });
        } catch {
            throw new GPM.ApiError(0, "Không kết nối được máy chủ. Kiểm tra backend đã chạy chưa.");
        }
        if (response.status === 401) {
            GPM.logout();
            throw new GPM.ApiError(401, "Phiên đăng nhập đã hết hạn");
        }
        if (!response.ok) {
            checkPasswordRequired(response, token);
            const data = await response.json().catch(() => null);
            throw new GPM.ApiError(response.status, errorMessage(data, response.status));
        }
        GPM.saveBlob(await response.blob(), fileName);
    };
})();
