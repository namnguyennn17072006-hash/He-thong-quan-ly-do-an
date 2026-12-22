"""Chạy test case Sprint 2 trên giao diện thật, chụp ảnh bằng chứng.
Kết quả ghi ra results.json (mỗi TC: actual, status, shots)."""
import json, os, subprocess, sys, time, urllib.request, urllib.error, datetime
from pathlib import Path
from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parents[3]  # thư mục gốc repo
SCR = Path(__file__).parent
SHOTS = SCR / "shots"  # ảnh PNG; chạy to_jpg.py để chuyển sang docs/test/anh-chup
BASE = "http://127.0.0.1:8000"
PW = "Password@123"
SHOTS.mkdir(parents=True, exist_ok=True)
RESULTS = {}
ONLY = set(sys.argv[1:])
ENV = {**os.environ, "PATH": os.environ["PATH"] + os.pathsep + r"C:\Program Files\Docker\Docker\resources\bin"}


def reset_db():
    subprocess.run(["docker", "compose", "down", "-v"], cwd=REPO, env=ENV, capture_output=True, check=True)
    subprocess.run(["docker", "compose", "up", "-d"], cwd=REPO, env=ENV, capture_output=True, check=True)
    for _ in range(60):
        try:
            urllib.request.urlopen(BASE + "/health", timeout=3)
            # đợi seed nạp xong: đăng nhập admin được
            if api("POST", "/api/auth/login", {"email": "admin@demo.edu.vn", "password": PW})[0] == 200:
                return
        except Exception:
            pass
        time.sleep(3)
    raise RuntimeError("Hệ thống không lên")


def api(method, path, body=None, token=None):
    req = urllib.request.Request(BASE + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json", **({"Authorization": "Bearer " + token} if token else {})})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"null")


def token(email, pw=PW):
    return api("POST", "/api/auth/login", {"email": email, "password": pw})[1]["access_token"]


def record(tc, ok, actual, shots):
    RESULTS[tc] = {"status": "Đạt" if ok else "Không đạt", "actual": actual, "shots": shots,
                   "time": datetime.datetime.now().strftime("%d/%m/%Y %H:%M")}
    print(f"[{RESULTS[tc]['status']}] {tc}: {actual}", flush=True)


class Run:
    def __init__(self, pw):
        self.browser = pw.chromium.launch(channel="msedge", headless=True)

    def page(self):
        ctx = self.browser.new_context(viewport={"width": 1366, "height": 860}, accept_downloads=True, locale="vi-VN")
        return ctx.new_page()

    def shot(self, page, name):
        page.wait_for_timeout(400)
        page.screenshot(path=str(SHOTS / f"{name}.png"), full_page=True, mask=[page.locator("#result code")])
        return f"{name}.png"

    def login(self, page, email, pw=PW, wait=True):
        page.goto(BASE + "/login.html")
        page.fill("#email", email)
        page.fill("#password", pw)
        page.click("#submit")
        if wait:
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(600)

    def logout(self, page):
        page.click(".user-button")
        page.click("[data-logout]")
        page.wait_for_load_state("networkidle")

    def text(self, page, sel):
        loc = page.locator(sel)
        return loc.first.inner_text().strip() if loc.count() else ""

    def evidence(self, name, title, calls):
        """Ảnh bằng chứng cho các bước gọi API (Swagger)."""
        page = self.page()
        rows = "".join(
            f"<tr><td><b>{c['step']}</b></td><td><code>{c['req']}</code></td><td>{c['who']}</td>"
            f"<td class='s{str(c['status'])[0]}'>{c['status']}</td><td><pre>{json.dumps(c['body'], ensure_ascii=False, indent=1)[:900]}</pre></td></tr>"
            for c in calls)
        page.set_content(f"""<html><head><meta charset='utf-8'><style>
            body{{font-family:Segoe UI,Arial;margin:24px;color:#1b1f24}} h2{{margin:0 0 4px}} p{{color:#555;margin:0 0 16px}}
            table{{border-collapse:collapse;width:100%}} td,th{{border:1px solid #ccd;padding:8px;vertical-align:top;font-size:14px;text-align:left}}
            th{{background:#eef1f6}} pre{{margin:0;white-space:pre-wrap;font-size:12px}} .s2{{color:#11823b;font-weight:700}}
            .s4{{color:#c4271b;font-weight:700}} code{{font-size:13px}}</style></head><body>
            <h2>{title}</h2><p>Gọi API thật tại {BASE} · {datetime.datetime.now():%d/%m/%Y %H:%M}</p>
            <table><tr><th>Bước</th><th>Yêu cầu</th><th>Tài khoản</th><th>Mã</th><th>Phản hồi</th></tr>{rows}</table></body></html>""")
        shot = self.shot(page, name)
        page.context.close()
        return shot


def want(tc):
    return not ONLY or tc in ONLY


def main():
    reset_db()
    with sync_playwright() as p:
        r = Run(p)
        if want("TC-S2-42"):
            safe("TC-S2-42", lambda: archive_scores(r))
            reset_db()
        tests(r)
        reset_db()
        scenarios(r)
        r.browser.close()
    old = json.loads((SCR / "results.json").read_text(encoding="utf-8")) if ONLY and (SCR / "results.json").exists() else {}
    (SCR / "results.json").write_text(json.dumps({**old, **RESULTS}, ensure_ascii=False, indent=1), encoding="utf-8")
    reset_db()


def safe(tc, fn):
    if not want(tc):
        return
    try:
        fn()
    except Exception as e:  # lỗi của script, không phải của hệ thống
        record(tc, False, f"LỖI SCRIPT: {type(e).__name__}: {str(e)[:200]}", [])


def archive_scores(r):
    # Seed kỳ cũ chưa có điểm. Chốt hội đồng có đủ phiếu rồi giả lập hết kỳ trên DB test.
    for who, role, score in [("duc.tv", "REVIEWER", 7), ("lan.nth", "COUNCIL", 8)]:
        status, data = api("PUT", "/api/grading", dict(project_id=7, student_id=32, role=role,
                           score=score, comment="TC-S2-42", submit=True), token(who + "@demo.edu.vn"))
        assert status == 200, (status, data)
    status, data = api("POST", "/api/councils/1/finalize", token=token("ngoc.tn@demo.edu.vn"))
    assert status == 200, (status, data)
    subprocess.run(["docker", "compose", "exec", "-T", "mysql", "sh", "-c",
                    'MYSQL_PWD="$MYSQL_PASSWORD" mysql -u "$MYSQL_USER" "$MYSQL_DATABASE"'],
                   input=b"UPDATE semesters SET is_current=0, end_date=CURDATE()-INTERVAL 1 DAY WHERE id=2;",
                   cwd=REPO, env=ENV, check=True)
    path = "/api/semesters/2/archive"
    g = api("GET", path, token=token("thanh.nt@demo.edu.vn"))
    s = api("GET", path, token=token("duc.nm224012@sis.demo.edu.vn"))
    assert g[0] == s[0] == 200, (g[0], s[0])
    grades = {p["topic"]: p["final_score"] for p in g[1]["projects"]}
    hidden = {p["topic"]: p["final_score"] for p in s[1]["projects"]}
    ok = any(v is not None for v in grades.values()) and grades.keys() == hidden.keys() and all(v is None for v in hidden.values())
    shot = r.evidence("TC-S2-42", "TC-S2-42 GET " + path, [
        {"step": i, "req": "GET " + path, "who": role, "status": resp[0], "body": resp[1]["projects"]}
        for i, (role, resp) in enumerate([("Giảng viên", g), ("Sinh viên", s)], 1)])
    record("TC-S2-42", ok, f"GV có {sum(v is not None for v in grades.values())} nhóm đã chốt, SV có {sum(v is not None for v in hidden.values())} nhóm hiện điểm", [shot])


def tests(r: Run):
    # ---------- Đăng nhập ----------
    def tc07():
        pg = r.page(); r.login(pg, "kien.hv225172@sis.demo.edu.vn")
        msg = r.text(pg, "#login-error")
        record("TC-S2-07", "khoá tạm thời" in msg.lower() and "login.html" in pg.url, f"Ở lại trang đăng nhập, báo: \"{msg}\"", [r.shot(pg, "TC-S2-07")])
        pg.context.close()
    safe("TC-S2-07", tc07)

    def tc01():
        pg = r.page(); r.login(pg, "duc.nm224012@sis.demo.edu.vn")
        nav = r.text(pg, "nav, .sidebar, #sidebar")
        bad = [x for x in ["Tài khoản", "Nhập danh sách", "Học kỳ & đợt đồ án"] if x in nav]
        record("TC-S2-01", "dashboard.html" in pg.url and not bad,
               f"Vào {pg.url.split('/')[-1]}; menu: {' / '.join(l for l in nav.splitlines() if l.strip())[:150]}" + (f"; CÓ mục không được phép: {bad}" if bad else ""),
               [r.shot(pg, "TC-S2-01")])
        pg.context.close()
    safe("TC-S2-01", tc01)

    def tc02():
        pg = r.page(); r.login(pg, "admin@demo.edu.vn")
        nav = r.text(pg, "nav, .sidebar, #sidebar")
        miss = [x for x in ["Tài khoản", "Nhập danh sách", "Học kỳ & đợt đồ án"] if x not in nav]
        record("TC-S2-02", "dashboard.html" in pg.url and not miss,
               "Vào Tổng quan; menu có Tài khoản, Nhập danh sách, Học kỳ & đợt đồ án" if not miss else f"Thiếu mục menu: {miss}",
               [r.shot(pg, "TC-S2-02")])
        pg.context.close()
    safe("TC-S2-02", tc02)

    def tc03():
        pg = r.page(); r.login(pg, "duc.nm224012@sis.demo.edu.vn", "SaiMatKhau1")
        msg = r.text(pg, "#login-error"); pwv = pg.input_value("#password")
        record("TC-S2-03", "không đúng" in msg and pwv == "" and "login.html" in pg.url,
               f"Báo: \"{msg}\"; ô mật khẩu {'đã xoá trắng' if pwv == '' else 'vẫn còn giá trị'}", [r.shot(pg, "TC-S2-03")])
        pg.context.close()
    safe("TC-S2-03", tc03)

    def tc04():
        pg = r.page(); r.login(pg, "khongton@demo.edu.vn")
        msg = r.text(pg, "#login-error")
        record("TC-S2-04", "Email hoặc mật khẩu không đúng" in msg, f"Báo: \"{msg}\" (giống TC-S2-03)", [r.shot(pg, "TC-S2-04")])
        pg.context.close()
    safe("TC-S2-04", tc04)

    def tc05():
        pg = r.page(); pg.goto(BASE + "/login.html")
        reqs = []
        pg.on("request", lambda q: reqs.append(q.url) if "/api/auth/login" in q.url else None)
        pg.click("#submit"); pg.wait_for_timeout(300)
        e1, p1 = r.text(pg, "#email-error"), r.text(pg, "#password-error")
        s1 = r.shot(pg, "TC-S2-05a")
        pg.fill("#email", "abc"); pg.fill("#password", "x"); pg.click("#submit"); pg.wait_for_timeout(300)
        e2 = r.text(pg, "#email-error")
        s2 = r.shot(pg, "TC-S2-05b")
        record("TC-S2-05", e1 == "Nhập email" and p1 == "Nhập mật khẩu" and "định dạng" in e2 and not reqs,
               f"Bước 1: \"{e1}\" / \"{p1}\"; Bước 2: \"{e2}\"; số yêu cầu gửi lên máy chủ: {len(reqs)}", [s1, s2])
        pg.context.close()
    safe("TC-S2-05", tc05)

    def tc09():
        pg = r.page(); r.login(pg, "thao.dp225036@sis.demo.edu.vn")
        record("TC-S2-09", "profile.html#password" in pg.url, f"Sau đăng nhập được chuyển tới {pg.url.split('/')[-1]}", [r.shot(pg, "TC-S2-09")])
        pg.context.close()
    safe("TC-S2-09", tc09)

    def tc10():
        pg = r.page(); r.login(pg, "duc.nm224012@sis.demo.edu.vn"); r.logout(pg)
        u1 = pg.url; s1 = r.shot(pg, "TC-S2-10a")
        pg.goto(BASE + "/dashboard.html"); pg.wait_for_load_state("networkidle")
        u2 = pg.url; s2 = r.shot(pg, "TC-S2-10b")
        record("TC-S2-10", "login.html" in u1 and "login.html" in u2,
               f"Sau đăng xuất ở {u1.split('/')[-1]}; mở thẳng dashboard.html bị chuyển về {u2.split('/')[-1]}", [s1, s2])
        pg.context.close()
    safe("TC-S2-10", tc10)

    def tc11():
        pg = r.page(); r.login(pg, "duc.nm224012@sis.demo.edu.vn")
        pg.evaluate("localStorage.setItem('gpm_token','abc')")
        pg.reload(); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(800)
        record("TC-S2-11", "login.html" in pg.url, f"Sửa gpm_token = abc rồi tải lại: đang ở {pg.url.split('/')[-1]}", [r.shot(pg, "TC-S2-11")])
        pg.context.close()
    safe("TC-S2-11", tc11)

    # ---------- Phân quyền ----------
    def tc12():
        pg = r.page(); r.login(pg, "duc.nm224012@sis.demo.edu.vn")
        pg.goto(BASE + "/users.html"); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(500)
        m1 = r.text(pg, "main"); s1 = r.shot(pg, "TC-S2-12a")
        pg.goto(BASE + "/semesters.html"); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(500)
        m2 = r.text(pg, "main"); s2 = r.shot(pg, "TC-S2-12b")
        ok = all("Trang dành cho" in m and "@" not in m for m in (m1, m2))
        record("TC-S2-12", ok, f"users.html: \"{m1[:120]}\" | semesters.html: \"{m2[:120]}\"".replace("\n", " "), [s1, s2])
        pg.context.close()
    safe("TC-S2-12", tc12)

    def tc13():
        sv, ad = token("duc.nm224012@sis.demo.edu.vn"), token("admin@demo.edu.vn")
        c1, c2, c3 = api("GET", "/api/users"), api("GET", "/api/users", token=sv), api("GET", "/api/users", token=ad)
        shot = r.evidence("TC-S2-13", "TC-S2-13 Phân quyền API GET /api/users", [
            {"step": 1, "req": "GET /api/users", "who": "(không token)", "status": c1[0], "body": c1[1]},
            {"step": 2, "req": "GET /api/users", "who": "duc.nm224012", "status": c2[0], "body": c2[1]},
            {"step": 3, "req": "GET /api/users", "who": "admin", "status": c3[0], "body": f"{len(c3[1])} tài khoản, vd: {c3[1][0]['email']}"}])
        record("TC-S2-13", (c1[0], c2[0], c3[0]) == (401, 403, 200),
               f"Không token: {c1[0]}; duc.nm224012: {c2[0]} \"{c2[1]['detail']}\"; admin: {c3[0]} ({len(c3[1])} tài khoản)", [shot])
    safe("TC-S2-13", tc13)

    def tc14():
        pg = r.page(); r.login(pg, "duc.tv@demo.edu.vn")
        nav1 = r.text(pg, "nav, .sidebar, #sidebar"); s1 = r.shot(pg, "TC-S2-14a")
        pg.click(".role-switch"); pg.wait_for_timeout(300)
        s2 = r.shot(pg, "TC-S2-14b")
        items = pg.locator(".menu-item")
        other = [items.nth(i) for i in range(items.count()) if "Chủ nhiệm" in items.nth(i).inner_text() or "Giảng viên" in items.nth(i).inner_text()]
        cur = r.text(pg, ".user-role")
        target = [i for i in other if cur not in i.inner_text()]
        target[0].click(); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(600)
        cur2 = r.text(pg, ".user-role"); nav2 = r.text(pg, "nav, .sidebar, #sidebar")
        s3 = r.shot(pg, "TC-S2-14c")
        record("TC-S2-14", cur != cur2, f"Vai trò đổi từ \"{cur}\" sang \"{cur2}\"; menu {'thay đổi' if nav1 != nav2 else 'KHÔNG thay đổi (Sprint 2 chưa có trang riêng cho hai vai trò này)'}", [s1, s2, s3])
        pg.context.close()
    safe("TC-S2-14", tc14)

    # ---------- Hồ sơ / mật khẩu ----------
    def tc15():
        pg = r.page(); r.login(pg, "duc.nm224012@sis.demo.edu.vn")
        pg.goto(BASE + "/profile.html"); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(500)
        info = r.text(pg, "#info")
        record("TC-S2-15", "Nguyễn Minh Đức" in info and "duc.nm224012@sis.demo.edu.vn" in info and "Sinh viên" in info,
               "Hồ sơ hiện: " + " / ".join(l for l in info.splitlines() if l.strip())[:200], [r.shot(pg, "TC-S2-15")])
        pg.context.close()
    safe("TC-S2-15", tc15)

    def change_pw(pg, cur, new, confirm=None):
        pg.fill("#current-password", cur); pg.fill("#new-password", new); pg.fill("#confirm-password", new if confirm is None else confirm)
        pg.click("#password-submit"); pg.wait_for_timeout(900)

    def tc16():
        pg = r.page(); r.login(pg, "trang.tt224157@sis.demo.edu.vn")
        pg.goto(BASE + "/profile.html#password"); pg.wait_for_load_state("networkidle")
        change_pw(pg, PW, "MatKhauMoi1")
        toast = r.text(pg, ".toast"); s1 = r.shot(pg, "TC-S2-16a")
        r.logout(pg)
        r.login(pg, "trang.tt224157@sis.demo.edu.vn", PW); old = r.text(pg, "#login-error"); s2 = r.shot(pg, "TC-S2-16b")
        r.login(pg, "trang.tt224157@sis.demo.edu.vn", "MatKhauMoi1"); s3 = r.shot(pg, "TC-S2-16c")
        record("TC-S2-16", "Đã đổi mật khẩu" in toast and "không đúng" in old and "dashboard.html" in pg.url,
               f"Thông báo \"{toast}\"; mật khẩu cũ: \"{old}\"; mật khẩu mới: vào {pg.url.split('/')[-1]}", [s1, s2, s3])
        pg.context.close()
    safe("TC-S2-16", tc16)

    def tc17():
        pg = r.page(); r.login(pg, "duc.nm224012@sis.demo.edu.vn")
        pg.goto(BASE + "/profile.html#password"); pg.wait_for_load_state("networkidle")
        change_pw(pg, "SaiCu1234", "MatKhauMoi1")
        msg = r.text(pg, "#password-form .alert, #password-form .field-error:visible, .toast")
        record("TC-S2-17", "hiện tại không đúng" in msg, f"Báo: \"{msg}\"", [r.shot(pg, "TC-S2-17")])
        pg.context.close()
    safe("TC-S2-17", tc17)

    def tc18():
        pg = r.page(); r.login(pg, "duc.nm224012@sis.demo.edu.vn")
        pg.goto(BASE + "/profile.html#password"); pg.wait_for_load_state("networkidle")
        out, shots, ok = [], [], True
        for i, (new, conf, exp) in enumerate([("abcdefgh", None, "chưa đạt"), ("abc12", None, "chưa đạt"),
                                               (PW, None, "chưa đạt"), ("MatKhauMoi1", "MatKhauMoi2", "Không khớp")]):
            pg.fill("#current-password", ""); change_pw(pg, PW, new, conf)
            errs = " | ".join(t.strip() for t in pg.locator("#password-form .field-error").all_inner_texts() if t.strip())
            okrules = [li.inner_text().strip() for li in pg.locator("#password-rules li.is-ok").all()]
            out.append(f"B{i+1}: \"{errs}\" (yêu cầu đạt: {okrules or 'không'})")
            ok &= exp in errs
            shots.append(r.shot(pg, f"TC-S2-18{'abcd'[i]}"))
        still = api("POST", "/api/auth/login", {"email": "duc.nm224012@sis.demo.edu.vn", "password": PW})[0] == 200
        record("TC-S2-18", ok and still, "; ".join(out) + f"; mật khẩu cũ vẫn dùng được: {still}", shots)
        pg.context.close()
    safe("TC-S2-18", tc18)

    def tc06():
        pg = r.page(); msgs, shots = [], []
        for i in range(3):
            r.login(pg, "nam.lh224388@sis.demo.edu.vn", "Sai12345"); msgs.append(r.text(pg, "#login-error")); shots.append(r.shot(pg, f"TC-S2-06{'abc'[i]}"))
        r.login(pg, "nam.lh224388@sis.demo.edu.vn", PW); msgs.append(r.text(pg, "#login-error")); shots.append(r.shot(pg, "TC-S2-06d"))
        ok = "không đúng" in msgs[0] and "không đúng" in msgs[1] and "khoá" in msgs[2].lower() and "khoá" in msgs[3].lower() and "login.html" in pg.url
        record("TC-S2-06", ok, " → ".join(f"Lần {i+1}: \"{m}\"" for i, m in enumerate(msgs)), shots)
        pg.context.close()
    safe("TC-S2-06", tc06)

    # ---------- Tài khoản ----------
    def admin_users():
        pg = r.page(); r.login(pg, "admin@demo.edu.vn")
        pg.goto(BASE + "/users.html"); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(500)
        return pg

    def search(pg, q):
        pg.fill("#q", q); pg.wait_for_timeout(400)

    def row_menu(pg, email, item):
        search(pg, email)
        pg.locator(f"tr:has-text('{email}') button.row-actions").click(); pg.wait_for_timeout(250)
        pg.locator(".menu-item", has_text=item).first.click(); pg.wait_for_timeout(400)

    def modal_submit(pg):
        pg.locator(".modal-footer .btn").last.click(); pg.wait_for_timeout(900)

    def fill_user(pg, name, email, code="", pw=None, roles=("STUDENT",)):
        pg.click("#create-btn"); pg.wait_for_timeout(300)
        pg.fill("#f-name", name); pg.fill("#f-email", email); pg.fill("#f-code", code)
        for rl in roles:
            pg.check(f"input[name=roles][value={rl}]")
        pg.select_option("#f-dept", "1")
        if pw is not None:
            pg.fill("#f-password", pw)

    def modal_msgs(pg):
        a = r.text(pg, ".modal .alert")
        f = " | ".join(t.strip() for t in pg.locator(".modal .field-error").all_inner_texts() if t.strip())
        return " | ".join(x for x in (a, f) if x)

    def tc19():
        pg = admin_users()
        fill_user(pg, "Kiểm Thử Một", "kiemthu01@sis.demo.edu.vn", "20229901", "Test12345")
        s1 = r.shot(pg, "TC-S2-19a"); modal_submit(pg)
        toast = r.text(pg, ".toast"); search(pg, "kiemthu01")
        row = r.text(pg, "tbody"); s2 = r.shot(pg, "TC-S2-19b")
        record("TC-S2-19", "kiemthu01@sis.demo.edu.vn" in row and "Hoạt động" in row,
               f"Thông báo \"{toast}\"; dòng mới: {row.replace(chr(10), ' / ')[:150]}", [s1, s2])
        pg.context.close()
    safe("TC-S2-19", tc19)

    def tc20():
        pg = admin_users(); fill_user(pg, "Trùng Email", "duc.nm224012@sis.demo.edu.vn", "20229998", pw="Test12345"); modal_submit(pg)
        msg = modal_msgs(pg)
        record("TC-S2-20", "Email đã được dùng" in msg, f"Báo: \"{msg}\"; form vẫn mở, không tạo thêm", [r.shot(pg, "TC-S2-20")])
        pg.context.close()
    safe("TC-S2-20", tc20)

    def tc21():
        pg = admin_users(); fill_user(pg, "Trùng Mã", "kiemthu02@sis.demo.edu.vn", "20224012", "Test12345"); modal_submit(pg)
        msg = modal_msgs(pg)
        record("TC-S2-21", "Mã số đã được dùng" in msg, f"Báo: \"{msg}\"", [r.shot(pg, "TC-S2-21")])
        pg.context.close()
    safe("TC-S2-21", tc21)

    def tc22():
        pg = admin_users()
        pg.click("#create-btn"); pg.wait_for_timeout(300)
        pg.fill("#f-name", ""); pg.fill("#f-email", "kiemthu@gmail.com"); pg.fill("#f-password", "12345678")
        modal_submit(pg); msg = modal_msgs(pg)
        ok = all(x in msg for x in ["Nhập họ và tên", ".edu", "Chọn ít nhất một vai trò", "chữ và số"])
        record("TC-S2-22", ok, f"Báo cùng lúc: \"{msg}\"", [r.shot(pg, "TC-S2-22")])
        pg.context.close()
    safe("TC-S2-22", tc22)

    def tc23():
        pg = admin_users(); row_menu(pg, "kiemthu01@sis.demo.edu.vn", "Sửa thông tin")
        pg.fill("#f-name", "Kiểm Thử Đã Sửa"); pg.check("#f-reset"); pg.fill("#f-password", "DatLai2026")
        s1 = r.shot(pg, "TC-S2-23a"); modal_submit(pg)
        search(pg, "kiemthu01"); row = r.text(pg, "tbody"); s2 = r.shot(pg, "TC-S2-23b")
        p2 = r.page(); r.login(p2, "kiemthu01@sis.demo.edu.vn", "DatLai2026"); s3 = r.shot(p2, "TC-S2-23c")
        record("TC-S2-23", "Kiểm Thử Đã Sửa" in row and "profile.html#password" in p2.url,
               f"Danh sách hiện \"{row.splitlines()[0] if row else ''}\"; đăng nhập mật khẩu mới vào {p2.url.split('/')[-1]}", [s1, s2, s3])
        pg.context.close(); p2.context.close()
    safe("TC-S2-23", tc23)

    def tc24_08():
        pg = admin_users(); row_menu(pg, "huy.pg224521@sis.demo.edu.vn", "Vô hiệu hoá")
        s1 = r.shot(pg, "TC-S2-24a"); modal_submit(pg)
        search(pg, "huy.pg224521@"); st1 = r.text(pg, "tbody .badge"); s2 = r.shot(pg, "TC-S2-24b")
        p2 = r.page(); r.login(p2, "huy.pg224521@sis.demo.edu.vn"); m08 = r.text(p2, "#login-error"); s08 = r.shot(p2, "TC-S2-08")
        record("TC-S2-08", "vô hiệu hoá" in m08.lower() and "login.html" in p2.url, f"Báo: \"{m08}\"", [s08])
        row_menu(pg, "huy.pg224521@sis.demo.edu.vn", "Kích hoạt lại"); modal_submit(pg)
        search(pg, "huy.pg224521@"); st2 = r.text(pg, "tbody .badge"); s3 = r.shot(pg, "TC-S2-24c")
        r.login(p2, "huy.pg224521@sis.demo.edu.vn"); s4 = r.shot(p2, "TC-S2-24d")
        record("TC-S2-24", st1 == "Vô hiệu hoá" and st2 == "Hoạt động" and "dashboard.html" in p2.url,
               f"Sau vô hiệu hoá nhãn \"{st1}\"; sau kích hoạt lại nhãn \"{st2}\"; huy.pg224521 đăng nhập lại vào {p2.url.split('/')[-1]}", [s1, s2, s3, s4])
        pg.context.close(); p2.context.close()
    if want("TC-S2-24") or want("TC-S2-08"):
        try:
            tc24_08()
        except Exception as e:
            record("TC-S2-24", False, f"LỖI SCRIPT: {e}"[:200], [])

    def tc25():
        pg = admin_users(); search(pg, "nam.lh224388@"); st1 = r.text(pg, "tbody .badge"); s1 = r.shot(pg, "TC-S2-25a")
        row_menu(pg, "nam.lh224388@sis.demo.edu.vn", "Mở khoá"); search(pg, "nam.lh224388@"); st2 = r.text(pg, "tbody .badge"); s2 = r.shot(pg, "TC-S2-25b")
        p2 = r.page(); r.login(p2, "nam.lh224388@sis.demo.edu.vn"); s3 = r.shot(p2, "TC-S2-25c")
        record("TC-S2-25", st1 == "Khoá tạm thời" and st2 == "Hoạt động" and "dashboard.html" in p2.url,
               f"Trước: \"{st1}\"; sau Mở khoá: \"{st2}\"; nam.lh224388 đăng nhập vào {p2.url.split('/')[-1]}", [s1, s2, s3])
        pg.context.close(); p2.context.close()
    safe("TC-S2-25", tc25)

    def tc26():
        pg = admin_users(); search(pg, "admin@demo")
        pg.locator("tr:has-text('admin@demo.edu.vn') button.row-actions").click(); pg.wait_for_timeout(250)
        items = [t.strip() for t in pg.locator(".menu-item").all_inner_texts()]
        s1 = r.shot(pg, "TC-S2-26a")
        c = api("PUT", "/api/users/1", {"is_active": False}, token("admin@demo.edu.vn"))
        s2 = r.evidence("TC-S2-26b", "TC-S2-26 Admin tự vô hiệu hoá qua API", [
            {"step": 2, "req": "PUT /api/users/1 {\"is_active\": false}", "who": "admin", "status": c[0], "body": c[1]}])
        record("TC-S2-26", "Vô hiệu hoá" not in " ".join(items) and c[0] == 400,
               f"Menu dòng của admin chỉ có: {items}; API trả {c[0]} \"{c[1]['detail']}\"", [s1, s2])
        pg.context.close()
    safe("TC-S2-26", tc26)

    def tc27():
        pg = admin_users(); search(pg, "duc.nm")
        emails = [l for l in r.text(pg, "tbody").splitlines() if "@" in l]; s1 = r.shot(pg, "TC-S2-27a")
        search(pg, "")
        pg.click("[data-add]"); pg.wait_for_timeout(250)
        pg.locator(".menu-item", has_text="Giảng viên").first.click(); pg.wait_for_timeout(400)
        roles_rows = pg.locator("tbody tr").all_inner_texts(); s2 = r.shot(pg, "TC-S2-27b")
        ok1 = emails and all("duc.nm" in e for e in emails)
        ok2 = roles_rows and all("Giảng viên" in t for t in roles_rows)
        record("TC-S2-27", bool(ok1 and ok2), f"Tìm 'duc.nm': {len(emails)} dòng, đều chứa duc.nm = {bool(ok1)}; lọc Giảng viên: {len(roles_rows)} dòng, đều có vai trò Giảng viên = {bool(ok2)}", [s1, s2])
        pg.context.close()
    safe("TC-S2-27", tc27)

    # ---------- Nhập danh sách ----------
    files = SCR / "files"; files.mkdir(exist_ok=True)
    head = "email,ho_ten,vai_tro,ma_so,ma_bo_mon,so_dien_thoai\n"
    (files / "nhap_hop_le.csv").write_text(head + "nhap01@sis.demo.edu.vn,Nhập Một,Sinh viên,20229911,CS,\n"
                                           "nhap02@sis.demo.edu.vn,Nhập Hai,Sinh viên,20229912,CS,\nnhap03@sis.demo.edu.vn,Nhập Ba,Sinh viên,20229913,CS,\n", encoding="utf-8-sig")
    (files / "nhap_co_loi.csv").write_text(head + "nhap05@sis.demo.edu.vn,Hợp Lệ Năm,Sinh viên,20229915,CS,\n"
                                           "duc.nm224012@sis.demo.edu.vn,Email Đã Có,Sinh viên,,CS,\nx@gmail.com,Email Gmail,Sinh viên,,CS,\n"
                                           "trung01@sis.demo.edu.vn,Trùng Một,Sinh viên,20229916,CS,\ntrung01@sis.demo.edu.vn,Trùng Hai,Sinh viên,,CS,\n"
                                           "thieuvaitro@sis.demo.edu.vn,Thiếu Vai Trò,,,CS,\nadmin2@demo.edu.vn,Vai Trò Admin,Quản trị,,CS,\n", encoding="utf-8-sig")
    (files / "thieu_cot.csv").write_text("email,ho_ten,ma_so\nabc@sis.demo.edu.vn,Thiếu Cột,1\n", encoding="utf-8-sig")
    (files / "sai_dinh_dang.txt").write_text("day la file text", encoding="utf-8")
    import openpyxl
    wb = openpyxl.Workbook(); ws = wb.active
    ws.append(["email", "ho_ten", "vai_tro", "ma_so", "ma_bo_mon", "so_dien_thoai"]); ws.append(["nhap04@sis.demo.edu.vn", "Nhập Bốn", "Sinh viên", "20229914", "CE", ""])
    wb.save(files / "nhap_excel.xlsx")

    def import_page():
        pg = r.page(); r.login(pg, "admin@demo.edu.vn")
        pg.goto(BASE + "/users-import.html"); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(400)
        return pg

    def pick(pg, name):
        pg.set_input_files("#file", str(files / name)); pg.wait_for_timeout(1500)

    imported = {}

    def tc28():
        pg = import_page(); pick(pg, "nhap_hop_le.csv")
        summ = r.text(pg, "#summary").replace("\n", " "); s1 = r.shot(pg, "TC-S2-28a")
        pg.click("#import-btn"); pg.wait_for_timeout(1500)
        imported["nhap01"] = pg.locator("#result tr", has_text="nhap01@").locator("code").inner_text()
        res = r.text(pg, "#result .alert"); s2 = r.shot(pg, "TC-S2-28b")
        n = len(api("GET", "/api/users?q=nhap0", token=token("admin@demo.edu.vn"))[1])
        record("TC-S2-28", "Đã tạo 3 tài khoản" in res and n == 3, f"Xem trước: {summ}; kết quả: \"{res}\"; trang Tài khoản có {n} tài khoản nhap0x", [s1, s2])
        pg.context.close()
    if want("TC-S2-32") and not want("TC-S2-28"):
        tc28()
    else:
        safe("TC-S2-28", tc28)

    def tc29():
        pg = import_page(); pick(pg, "nhap_co_loi.csv")
        rows = pg.locator("#rows tbody tr").all_inner_texts(); s1 = r.shot(pg, "TC-S2-29a")
        pg.click("#import-btn"); pg.wait_for_timeout(1500)
        res = r.text(pg, "#result .alert"); errs = pg.locator("#result tbody tr:has(td.col-num)").all_inner_texts(); s2 = r.shot(pg, "TC-S2-29b")
        with pg.expect_download() as d:
            pg.click("#error-csv")
        dl = d.value; path = SHOTS / "TC-S2-29-loi_nhap_danh_sach.csv"; dl.save_as(path)
        content = path.read_text(encoding="utf-8-sig")
        lines = sorted(int(e.split()[0]) for e in errs)
        ok = lines == [3, 4, 6, 7, 8] and "Đã tạo 2 tài khoản" in res and content.count("\n") >= 5
        record("TC-S2-29", ok, f"Kết quả \"{res}\"; dòng lỗi: " + " ; ".join(e.replace("\t", " ").replace("\n", " ") for e in errs) + f"; file lỗi tải về có {content.count(chr(10))} dòng",
               [s1, s2, path.name])
        pg.context.close()
    safe("TC-S2-29", tc29)

    def tc30():
        pg = import_page(); pick(pg, "sai_dinh_dang.txt")
        m1 = r.text(pg, "#pick-error"); s1 = r.shot(pg, "TC-S2-30a")
        pg.reload(); pg.wait_for_load_state("networkidle"); pick(pg, "thieu_cot.csv")
        m2 = r.text(pg, "#pick-error"); s2 = r.shot(pg, "TC-S2-30b")
        record("TC-S2-30", "Chỉ nhận file" in m1 and "thiếu cột" in m2.lower() and "vai_tro" in m2,
               f"File .txt: \"{m1}\"; thiếu cột: \"{m2}\"", [s1, s2])
        pg.context.close()
    safe("TC-S2-30", tc30)

    def tc31():
        pg = import_page(); pick(pg, "nhap_excel.xlsx")
        pg.wait_for_selector("#review:not([hidden])", timeout=20000); pg.wait_for_timeout(500)
        summ = r.text(pg, "#summary").replace("\n", " ") or r.text(pg, "#pick-error"); s1 = r.shot(pg, "TC-S2-31a")
        pg.click("#import-btn"); pg.wait_for_timeout(1500)
        res = r.text(pg, "#result .alert"); s2 = r.shot(pg, "TC-S2-31b")
        record("TC-S2-31", "Đã tạo 1 tài khoản" in res, f"Xem trước: {summ}; kết quả: \"{res}\"", [s1, s2])
        pg.context.close()
    safe("TC-S2-31", tc31)

    def tc32():
        p2 = r.page()
        r.login(p2, "nhap01@sis.demo.edu.vn", imported["nhap01"])
        record("TC-S2-32", "profile.html#password" in p2.url,
               f"Đăng nhập bằng mật khẩu sinh khi nhập, chuyển tới {p2.url.split('/')[-1]}",
               ["TC-S2-28b.png", r.shot(p2, "TC-S2-32")])
        p2.context.close()
    safe("TC-S2-32", tc32)

    # ---------- Học kỳ ----------
    def sem_page():
        pg = r.page(); r.login(pg, "ha.nguyen@demo.edu.vn")
        pg.goto(BASE + "/semesters.html"); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(500)
        return pg

    def sem_form(pg, code, name, start, end, current=False):
        pg.fill("#s-code", code); pg.fill("#s-name", name); pg.fill("#s-start", start); pg.fill("#s-end", end)
        if current:
            pg.check("input[name=is_current]")

    def sem_block(pg, code):
        return pg.locator("section.sem-block", has=pg.locator(".prop .num", has_text=code))

    def tc33():
        pg = sem_page(); pg.click("#create-btn"); pg.wait_for_timeout(300)
        sem_form(pg, "20262", "Học kỳ 2026.2", "2027-02-01", "2027-06-15"); s1 = r.shot(pg, "TC-S2-33a"); modal_submit(pg)
        toast = r.text(pg, ".toast"); lst = r.text(pg, "#list"); s2 = r.shot(pg, "TC-S2-33b")
        cur = [s["code"] for s in api("GET", "/api/semesters", token=token("ha.nguyen@demo.edu.vn"))[1] if s["is_current"]]
        record("TC-S2-33", "Học kỳ 2026.2" in lst and cur == ["20261"], f"Thông báo \"{toast}\"; học kỳ hiện tại vẫn là {cur}", [s1, s2])
        pg.context.close()
    safe("TC-S2-33", tc33)

    def tc34():
        pg = sem_page(); pg.click("#create-btn"); pg.wait_for_timeout(300)
        sem_form(pg, "20261", "Trùng mã", "2027-02-01", "2027-06-15"); modal_submit(pg)
        m1 = modal_msgs(pg); s1 = r.shot(pg, "TC-S2-34a")
        pg.fill("#s-code", "20263"); pg.fill("#s-start", "2027-06-15"); pg.fill("#s-end", "2027-02-01"); modal_submit(pg)
        m2 = modal_msgs(pg); s2 = r.shot(pg, "TC-S2-34b")
        record("TC-S2-34", "Đã có học kỳ mã 20261" in m1 and "sau ngày bắt đầu" in m2, f"Mã trùng: \"{m1}\"; ngày ngược: \"{m2}\"", [s1, s2])
        pg.context.close()
    safe("TC-S2-34", tc34)

    def tc35():
        pg = sem_page(); sem_block(pg, "20262").locator("[data-edit]").click(); pg.wait_for_timeout(300)
        pg.check("input[name=is_current]"); modal_submit(pg); pg.wait_for_timeout(400)
        badges = {s: r.text(sem_block(pg, s), ".badge") for s in ("20261", "20262")}; s1 = r.shot(pg, "TC-S2-35")
        cur = [s["code"] for s in api("GET", "/api/semesters", token=token("ha.nguyen@demo.edu.vn"))[1] if s["is_current"]]
        record("TC-S2-35", cur == ["20262"] and badges["20262"] == "Hiện tại" and badges["20261"] != "Hiện tại",
               f"Nhãn: 20262 = \"{badges['20262']}\", 20261 = \"{badges['20261']}\"; API: học kỳ hiện tại = {cur}", [s1])
        pg.context.close()
    safe("TC-S2-35", tc35)

    MS = {"TOPIC_PROPOSAL": ("2027-02-01T00:00", "2027-02-14T23:59"), "TOPIC_REGISTRATION": ("2027-02-15T00:00", "2027-02-28T23:59"),
          "REPORT_SUBMISSION": ("2027-06-01T00:00", "2027-06-07T23:59"), "DEFENSE": ("2027-06-08T00:00", "2027-06-14T23:59")}

    def period_form(pg, name, ms):
        sem_block(pg, "20262").locator("[data-add-period]").click(); pg.wait_for_timeout(300)
        pg.fill("#p-name", name)
        for t, (a, b) in ms.items():
            pg.fill(f"#m-{t}-start", a); pg.fill(f"#m-{t}-end", b)

    def tc36():
        pg = sem_page(); period_form(pg, "Đợt đồ án tốt nghiệp HK 2026.2", MS); s1 = r.shot(pg, "TC-S2-36a"); modal_submit(pg)
        toast = r.text(pg, ".toast"); blk = r.text(sem_block(pg, "20262"), ".sem-periods"); s2 = r.shot(pg, "TC-S2-36b")
        sem = [s for s in api("GET", "/api/semesters", token=token("ha.nguyen@demo.edu.vn"))[1] if s["code"] == "20262"][0]
        n = len(sem["periods"][0]["milestones"]) if sem["periods"] else 0
        record("TC-S2-36", n == 4, f"Thông báo \"{toast}\"; đợt mới có {n} mốc: " + ", ".join(f"{m['type']} {m['start_at'][:10]}→{m['end_at'][:10]}" for m in (sem['periods'][0]['milestones'] if n else [])), [s1, s2])
        pg.context.close()
    safe("TC-S2-36", tc36)

    def tc37():
        pg = sem_page(); ms = dict(MS); ms.pop("TOPIC_REGISTRATION")
        period_form(pg, "Đợt thiếu mốc", ms); modal_submit(pg)
        msg = modal_msgs(pg); s1 = r.shot(pg, "TC-S2-37")
        record("TC-S2-37", "Chọn thời gian bắt đầu và kết thúc" in msg and pg.locator(".modal").count() > 0, f"Báo: \"{msg}\"; form chưa đóng, không lưu", [s1])
        pg.context.close()
    safe("TC-S2-37", tc37)

    def tc38():
        pg = sem_page(); ms = dict(MS); ms["TOPIC_REGISTRATION"] = ("2027-02-10T00:00", "2027-02-28T23:59")
        period_form(pg, "Đợt chồng mốc", ms); modal_submit(pg); m1 = modal_msgs(pg); s1 = r.shot(pg, "TC-S2-38a")
        pg.fill("#m-TOPIC_REGISTRATION-start", "2027-02-15T00:00"); pg.fill("#m-DEFENSE-end", "2027-06-08T00:00"); pg.fill("#m-DEFENSE-start", "2027-06-10T00:00")
        modal_submit(pg); m2 = modal_msgs(pg); s2 = r.shot(pg, "TC-S2-38b")
        record("TC-S2-38", "Đăng ký chỉ bắt đầu sau khi hết hạn đề xuất" in m1 and "sau thời gian bắt đầu" in m2,
               f"Chồng mốc: \"{m1}\"; kết thúc trước bắt đầu: \"{m2}\"", [s1, s2])
        pg.context.close()
    safe("TC-S2-38", tc38)

    def tc39():
        pg = sem_page(); ms = dict(MS); ms["DEFENSE"] = ("2027-06-16T00:00", "2027-06-20T23:59")
        period_form(pg, "Đợt ngoài học kỳ", ms); modal_submit(pg); m1 = modal_msgs(pg); s1 = r.shot(pg, "TC-S2-39a")
        pg.keyboard.press("Escape"); pg.wait_for_timeout(300)
        sem_block(pg, "20262").locator("[data-edit]").click(); pg.wait_for_timeout(300)
        pg.fill("#s-end", "2027-06-01"); modal_submit(pg); m2 = modal_msgs(pg); s2 = r.shot(pg, "TC-S2-39b")
        record("TC-S2-39", "ngoài khoảng" in m1 and "ngoài khoảng ngày mới" in m2, f"Mốc ngoài học kỳ: \"{m1}\"; thu hẹp học kỳ: \"{m2}\"", [s1, s2])
        pg.context.close()
    safe("TC-S2-39", tc39)

    def tc40():
        pg = r.page(); r.login(pg, "thanh.nt@demo.edu.vn"); nav = r.text(pg, "nav, .sidebar, #sidebar"); s1 = r.shot(pg, "TC-S2-40a")
        c = api("POST", "/api/semesters", {"code": "20264", "name": "x", "start_date": "2027-02-01", "end_date": "2027-06-15"}, token("thanh.nt@demo.edu.vn"))
        s2 = r.evidence("TC-S2-40b", "TC-S2-40 Giảng viên tạo học kỳ qua API", [
            {"step": 2, "req": "POST /api/semesters", "who": "thanh.nt (Giảng viên)", "status": c[0], "body": c[1]}])
        record("TC-S2-40", "Học kỳ & đợt đồ án" not in nav and c[0] == 403, f"Menu không có \"Học kỳ & đợt đồ án\": {'Học kỳ & đợt đồ án' not in nav}; API trả {c[0]} \"{c[1]['detail']}\"", [s1, s2])
        pg.context.close()
    safe("TC-S2-40", tc40)

    # ---------- Học kỳ cũ, thông báo ----------
    def tc41():
        pg = r.page(); r.login(pg, "thanh.nt@demo.edu.vn")
        pg.goto(BASE + "/archive.html"); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(800)
        opts = pg.locator("#semester option").all_inner_texts()
        content = r.text(pg, "#content"); s1 = r.shot(pg, "TC-S2-41")
        record("TC-S2-41", "Hệ thống gợi ý môn học cho sinh viên" in content and not any("2026.2" in o or "2026.1" in o for o in opts),
               f"Danh sách học kỳ cũ: {opts}; nội dung có đề tài \"Hệ thống gợi ý môn học cho sinh viên\": {'Hệ thống gợi ý môn học cho sinh viên' in content}", [s1])
        pg.context.close()
    safe("TC-S2-41", tc41)

    def tc43():
        pg = r.page(); r.login(pg, "duc.nm224012@sis.demo.edu.vn"); pg.wait_for_timeout(800)
        news = r.text(pg, "#news"); n = len(api("GET", "/api/announcements", token=token("duc.nm224012@sis.demo.edu.vn"))[1])
        s1 = r.shot(pg, "TC-S2-43")
        record("TC-S2-43", n > 0 and "Chưa có thông báo" not in news, f"Khối Thông báo: \"{news.replace(chr(10), ' / ')[:200]}\"; API trả {n} thông báo của duc.nm224012", [s1])
        pg.context.close()
    safe("TC-S2-43", tc43)


def scenarios(r: Run):
    def kb01():
        pg = r.page(); r.login(pg, "admin@demo.edu.vn"); pg.goto(BASE + "/users.html"); pg.wait_for_load_state("networkidle")
        pg.click("#create-btn"); pg.wait_for_timeout(300)
        pg.fill("#f-name", "Kịch Bản Một"); pg.fill("#f-email", "kb01@sis.demo.edu.vn"); pg.check("input[name=roles][value=STUDENT]"); pg.fill("#f-code", "20229981"); pg.select_option("#f-dept", "1"); pg.fill("#f-password", "KichBan01")
        pg.locator(".modal-footer .btn").last.click(); pg.wait_for_timeout(900); s1 = r.shot(pg, "KB-S2-01a")
        p2 = r.page(); r.login(p2, "kb01@sis.demo.edu.vn", "KichBan01"); u1 = p2.url; s2 = r.shot(p2, "KB-S2-01b")
        p2.fill("#current-password", "KichBan01"); p2.fill("#new-password", "KichBan02"); p2.fill("#confirm-password", "KichBan02")
        p2.click("#password-submit"); p2.wait_for_url("**/dashboard.html"); t = p2.url.split("/")[-1]; s3 = r.shot(p2, "KB-S2-01c")
        p2.click(".user-button"); p2.click("[data-logout]"); p2.wait_for_load_state("networkidle")
        r.login(p2, "kb01@sis.demo.edu.vn", "KichBan01"); m = r.text(p2, "#login-error")
        r.login(p2, "kb01@sis.demo.edu.vn", "KichBan02"); u2 = p2.url; s4 = r.shot(p2, "KB-S2-01d")
        record("KB-S2-01", "profile.html#password" in u1 and t == "dashboard.html" and "không đúng" in m and "dashboard.html" in u2,
               f"Lần đầu vào {u1.split('/')[-1]}; đổi mật khẩu: \"{t}\"; mật khẩu cũ: \"{m}\"; mật khẩu mới vào {u2.split('/')[-1]}", [s1, s2, s3, s4])
        pg.context.close(); p2.context.close()
    safe("KB-S2-01", kb01)

    def kb02():
        pg = r.page()
        for _ in range(3):
            r.login(pg, "nam.lh224388@sis.demo.edu.vn", "Sai12345")
        r.login(pg, "nam.lh224388@sis.demo.edu.vn"); m = r.text(pg, "#login-error"); s1 = r.shot(pg, "KB-S2-02a")
        ad = r.page(); r.login(ad, "admin@demo.edu.vn"); ad.goto(BASE + "/users.html"); ad.wait_for_load_state("networkidle")
        ad.fill("#q", "nam.lh224388@"); ad.wait_for_timeout(400); b1 = r.text(ad, "tbody .badge")
        ad.locator("tr:has-text('nam.lh224388@') button.row-actions").click(); ad.locator(".menu-item", has_text="Mở khoá").click(); ad.wait_for_timeout(700)
        s2 = r.shot(ad, "KB-S2-02b")
        r.login(pg, "nam.lh224388@sis.demo.edu.vn"); s3 = r.shot(pg, "KB-S2-02c")
        record("KB-S2-02", "khoá" in m.lower() and b1 == "Khoá tạm thời" and "dashboard.html" in pg.url,
               f"Sau 3 lần sai, mật khẩu đúng vẫn bị chặn: \"{m}\"; Admin thấy nhãn \"{b1}\" và mở khoá; nam.lh224388 đăng nhập vào {pg.url.split('/')[-1]}", [s1, s2, s3])
        pg.context.close(); ad.context.close()
    safe("KB-S2-02", kb02)

    def kb03():
        sv = r.page(); r.login(sv, "huy.pg224521@sis.demo.edu.vn")
        ad = r.page(); r.login(ad, "admin@demo.edu.vn"); ad.goto(BASE + "/users.html"); ad.wait_for_load_state("networkidle")
        ad.fill("#q", "huy.pg224521@"); ad.wait_for_timeout(400)
        ad.locator("tr:has-text('huy.pg224521@') button.row-actions").click(); ad.locator(".menu-item", has_text="Vô hiệu hoá").click(); ad.wait_for_timeout(300)
        ad.locator(".modal-footer .btn").last.click(); ad.wait_for_timeout(800); s1 = r.shot(ad, "KB-S2-03a")
        sv.reload(); sv.wait_for_load_state("networkidle"); sv.wait_for_timeout(1000); u1 = sv.url; s2 = r.shot(sv, "KB-S2-03b")
        r.login(sv, "huy.pg224521@sis.demo.edu.vn"); m = r.text(sv, "#login-error"); s3 = r.shot(sv, "KB-S2-03c")
        ad.fill("#q", "huy.pg224521@"); ad.wait_for_timeout(300)
        ad.locator("tr:has-text('huy.pg224521@') button.row-actions").click(); ad.locator(".menu-item", has_text="Kích hoạt lại").click(); ad.wait_for_timeout(300)
        ad.locator(".modal-footer .btn").last.click(); ad.wait_for_timeout(800)
        r.login(sv, "huy.pg224521@sis.demo.edu.vn"); s4 = r.shot(sv, "KB-S2-03d")
        record("KB-S2-03", "login.html" in u1 and "vô hiệu hoá" in m.lower() and "dashboard.html" in sv.url,
               f"Phiên cũ của huy.pg224521 sau khi bị vô hiệu hoá, tải lại trang: {u1.split('/')[-1]}; đăng nhập lại: \"{m}\"; sau kích hoạt lại vào {sv.url.split('/')[-1]}", [s1, s2, s3, s4])
        sv.context.close(); ad.context.close()
    safe("KB-S2-03", kb03)

    def kb04():
        gv = r.page(); r.login(gv, "ha.nguyen@demo.edu.vn"); gv.goto(BASE + "/semesters.html"); gv.wait_for_load_state("networkidle")
        gv.click("#create-btn"); gv.wait_for_timeout(300)
        gv.fill("#s-code", "20262"); gv.fill("#s-name", "Học kỳ 2026.2"); gv.fill("#s-start", "2027-02-01"); gv.fill("#s-end", "2027-06-15"); gv.check("input[name=is_current]")
        gv.locator(".modal-footer .btn").last.click(); gv.wait_for_timeout(900)
        blk = gv.locator("section.sem-block", has=gv.locator(".prop .num", has_text="20262"))
        blk.locator("[data-add-period]").click(); gv.wait_for_timeout(300)
        for t, (a, b) in {"TOPIC_PROPOSAL": ("2027-02-01T00:00", "2027-02-14T23:59"), "TOPIC_REGISTRATION": ("2027-02-15T00:00", "2027-02-28T23:59"),
                          "REPORT_SUBMISSION": ("2027-06-01T00:00", "2027-06-07T23:59"), "DEFENSE": ("2027-06-08T00:00", "2027-06-14T23:59")}.items():
            gv.fill(f"#m-{t}-start", a); gv.fill(f"#m-{t}-end", b)
        gv.locator(".modal-footer .btn").last.click(); gv.wait_for_timeout(900); s1 = r.shot(gv, "KB-S2-04a")
        sv = r.page(); r.login(sv, "duc.nm224012@sis.demo.edu.vn"); sv.wait_for_timeout(800)
        dash = r.text(sv, "main"); s2 = r.shot(sv, "KB-S2-04b")
        gl = r.page(); r.login(gl, "thanh.nt@demo.edu.vn"); gl.goto(BASE + "/archive.html"); gl.wait_for_load_state("networkidle"); gl.wait_for_timeout(600)
        opts = gl.locator("#semester option").all_inner_texts(); s3 = r.shot(gl, "KB-S2-04c")
        cur = [s["code"] for s in api("GET", "/api/semesters", token=token("ha.nguyen@demo.edu.vn"))[1] if s["is_current"]]
        shows = "2026.2" in dash
        record("KB-S2-04", cur == ["20262"] and shows and not any("2026.2" in o for o in opts),
               f"Học kỳ hiện tại = {cur}; Tổng quan của duc.nm224012 {'có' if shows else 'KHÔNG'} hiển thị Học kỳ 2026.2; học kỳ cũ: {opts}", [s1, s2, s3])
        gv.context.close(); sv.context.close(); gl.context.close()
    safe("KB-S2-04", kb04)

    def kb05():
        files = SCR / "files"
        (files / "kb05.csv").write_text("email,ho_ten,vai_tro,ma_so,ma_bo_mon,so_dien_thoai\nkb51@sis.demo.edu.vn,KB Năm Một,Sinh viên,20229951,CS,\n"
                                        "kb52@sis.demo.edu.vn,KB Năm Hai,Sinh viên,20229952,CS,\nkb53@demo.edu.vn,KB Năm Ba,Giảng viên,GV951,CS,\n"
                                        "duc.nm224012@sis.demo.edu.vn,Đã có,Sinh viên,,CS,\nkb55@gmail.com,Sai email,Sinh viên,,CS,\n", encoding="utf-8-sig")
        pg = r.page(); r.login(pg, "admin@demo.edu.vn"); pg.goto(BASE + "/users-import.html"); pg.wait_for_load_state("networkidle")
        pg.set_input_files("#file", str(files / "kb05.csv")); pg.wait_for_timeout(1500); pg.click("#import-btn"); pg.wait_for_timeout(1500)
        res = r.text(pg, "#result .alert"); errs = pg.locator("#result tbody tr:has(td.col-num)").all_inner_texts(); s1 = r.shot(pg, "KB-S2-05a")
        initial = pg.locator("#result tr", has_text="kb51@").locator("code").inner_text()
        pg.goto(BASE + "/users.html"); pg.wait_for_load_state("networkidle"); pg.fill("#q", "kb5"); pg.wait_for_timeout(400)
        n = len([l for l in r.text(pg, "tbody").splitlines() if "@" in l]); s2 = r.shot(pg, "KB-S2-05b")
        p2 = r.page(); r.login(p2, "kb51@sis.demo.edu.vn", initial)
        s3 = r.shot(p2, "KB-S2-05c")
        lines = sorted(int(e.split()[0]) for e in errs)
        record("KB-S2-05", n == 3 and lines == [5, 6] and "profile.html#password" in p2.url,
               f"{res} Dòng lỗi {lines}, {n} tài khoản, đăng nhập tới {p2.url.split('/')[-1]}", [s1, s2, s3])
        pg.context.close(); p2.context.close()
    safe("KB-S2-05", kb05)


if __name__ == "__main__":
    main()
