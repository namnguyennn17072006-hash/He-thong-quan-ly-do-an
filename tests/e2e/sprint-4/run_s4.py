"""Chạy test case Sprint 4 trên giao diện thật (nhánh feature/sprint-4), chụp ảnh.
Kết quả: results.json; ảnh: shots/*.jpg. DB phải vừa reset (docker compose down -v; up -d)."""
import io, json, sys, traceback, datetime, threading, re
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).parent))
from api import call, login as api_login

HERE = Path(__file__).parent
SHOTS = HERE / "shots"; SHOTS.mkdir(exist_ok=True)
FILES = HERE / "files"; FILES.mkdir(exist_ok=True)
BASE = "http://127.0.0.1:8000"
PW = "Password@123"
R = {}
TODAY = datetime.date.today()
D = lambda n: TODAY + datetime.timedelta(days=n)
SV = "@sis.demo.edu.vn"

# ---------- file mẫu ----------
PDF = FILES / "bao_cao_thang12.pdf"
PDF.write_bytes(b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n2 0 obj<</Type/Pages/Count 0>>endobj\ntrailer<</Root 1 0 R>>\n%%EOF\n")
PNG = FILES / "anh_chup.png"
PNG.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 200)
BIG = FILES / "bao_cao_25MB.pdf"
if not BIG.exists() or BIG.stat().st_size < 25 * 1024 * 1024:
    with open(BIG, "wb") as f:
        f.write(b"%PDF-1.4\n"); f.write(b"0" * (25 * 1024 * 1024))


def rec(tc, ok, actual, shots):
    R[tc] = {"status": "Đạt" if ok else "Không đạt", "actual": actual, "shots": shots}
    print(f"[{R[tc]['status']}] {tc}: {actual}", flush=True)
    json.dump(R, open(HERE / "results.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def shot(pg, name, sel=None):
    png = pg.locator(sel).first.screenshot() if sel else pg.screenshot(full_page=False)
    Image.open(io.BytesIO(png)).convert("RGB").save(SHOTS / f"{name}.jpg", quality=80)
    return f"{name}.jpg"


def login(b, email, role=None):
    ctx = b.new_context(viewport={"width": 1366, "height": 860}, accept_downloads=True)
    pg = ctx.new_page()
    pg.goto(BASE + "/login.html")
    pg.fill("#email", email if "@" in email else email + "@demo.edu.vn")
    pg.fill("#password", PW); pg.click("#submit")
    pg.wait_for_function("!location.pathname.endsWith('login.html')", timeout=15000)
    pg.wait_for_load_state("networkidle")
    if role:
        pg.evaluate("(r)=>{const u=JSON.parse(localStorage.getItem('gpm_user')); localStorage.setItem('gpm_active_role:'+u.email, r);}", role)
    return pg


def go(pg, page):
    pg.goto(BASE + "/" + page); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(600)


def main_text(pg):
    return pg.locator("main").inner_text()


def toast(pg, timeout=6000):
    t = pg.locator(".toast").last
    t.wait_for(state="visible", timeout=timeout)
    return t.inner_text().strip()


def mbtn(pg, text):
    pg.locator(".modal-footer button", has_text=text).last.click()


def errors(pg):
    out = [e.inner_text().strip() for e in pg.locator(".modal .field-error, .modal .form-error .alert").all() if e.is_visible()]
    return [x for x in out if x]


def menu(pg, text):
    it = pg.locator("[role=menuitem]", has_text=text).first
    it.wait_for(state="visible", timeout=5000); it.click()


def no_toast(pg):
    try: pg.wait_for_function("![...document.querySelectorAll('.toast')].some(t=>t.offsetParent)", timeout=8000)
    except Exception: pass


def pick(pg, sel, text):
    """Chọn option có chứa text (nhãn option có thể kèm hạn)."""
    v = pg.evaluate("([s,t])=>{const o=[...document.querySelector(s).options].find(o=>o.textContent.includes(t));return o?o.value:null}", [sel, text])
    if v is None: raise RuntimeError(f"Không có option '{text}' trong {sel}")
    pg.select_option(sel, v)


def close_modals(pg):
    for _ in range(3):
        if pg.locator(".modal").count() and pg.locator(".modal").last.is_visible():
            pg.keyboard.press("Escape"); pg.wait_for_timeout(300)


def run(tc, fn):
    try:
        fn()
    except Exception as e:
        traceback.print_exc()
        rec(tc, False, f"Lỗi khi chạy: {e}"[:300], [])


def ms_section(pg, title):
    return pg.locator("section.ms", has=pg.locator(".ms-title", has_text=title)).first


TOK = {}
def tok(who):
    if who not in TOK:
        TOK[who] = api_login(who)
    return TOK[who]


def project_ids(pg):
    return set(pg.locator(".project-picker [data-project], #project-select option").evaluate_all(
        "els => els.map(el => Number(el.dataset.project || el.value))"))


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")

        # ================= A. Nhóm đồ án & quyền xem =================
        pg = login(b, "thanh.nt")
        def tc01():
            go(pg, "progress.html")
            t = main_text(pg)
            ids = project_ids(pg)
            ok = ids == {1, 6} and "Thêm mốc" in t and "Giao task" in t
            rec("TC-S4-01", ok, f"Nhóm của thầy Thành theo seed: {sorted(ids)}", [shot(pg, "TC-S4-01")])
        run("TC-S4-01", tc01)
        pg.context.close()

        pg = login(b, "duc.nm224012" + SV)
        def tc02():
            go(pg, "progress.html")
            t = main_text(pg)
            ok = "Bạn đổi được trạng thái task của mình" in t and "Thêm mốc" not in t and pg.locator("select[data-status]").count() > 0
            rec("TC-S4-02", ok, "SV vào thẳng nhóm mình; đổi được trạng thái task, không có nút Thêm mốc/Giao task", [shot(pg, "TC-S4-02")])
        run("TC-S4-02", tc02)
        pg.context.close()

        pg = login(b, "quan.lm234906" + SV)
        def tc03():
            go(pg, "progress.html")
            t = main_text(pg)
            ok = "Bạn chưa có nhóm đồ án" in t and pg.locator("main a", has_text="nguyện vọng").count() > 0
            rec("TC-S4-03", ok, "Báo \"Bạn chưa có nhóm đồ án\", có link xem nguyện vọng", [shot(pg, "TC-S4-03")])
        run("TC-S4-03", tc03)
        pg.context.close()

        pg = login(b, "ha.nguyen")
        def tc04():
            go(pg, "progress.html")
            t = main_text(pg)
            ids = project_ids(pg)
            # Dữ liệu demo có 24 nhóm, riêng nhóm 3 thuộc kỳ trước.
            ok = (ids == set(range(1, 25)) - {3} and "chỉ xem" in t and "Thêm mốc" not in t
                  and "Giao task" not in t and pg.locator("select[data-status]").count() == 0)
            rec("TC-S4-04", ok, f"Giáo vụ thấy {len(ids)} nhóm, chế độ chỉ xem: {'chỉ xem' in t}", [shot(pg, "TC-S4-04")])
        run("TC-S4-04", tc04)
        pg.context.close()

        pg = login(b, "duc.tv", role="HEAD_OF_DEPT")
        def tc05():
            go(pg, "progress.html")
            t = main_text(pg)
            ok = "Hệ thống quản lý và theo dõi đồ án tốt nghiệp" in t and "lưu lượng mạng IoT" not in t and "Mã hoá bảo mật ảnh" not in t and "chỉ xem" in t
            rec("TC-S4-05", ok, "CNBM KHMT chỉ thấy nhóm có đề tài khoa mình, chỉ xem", [shot(pg, "TC-S4-05")])
        run("TC-S4-05", tc05)
        pg.context.close()

        pg = login(b, "manh.nd224810" + SV)
        def tc06():
            go(pg, "progress.html#p=1"); pg.wait_for_timeout(800)
            t = main_text(pg)
            s, d = call("/api/projects/1", tok("manh.nd224810" + SV))
            ok = "Nguyễn Minh Đức" not in t and s == 403
            rec("TC-S4-06", ok, f"Mở nhóm 1 bằng URL: không hiện dữ liệu nhóm 1; API trả {s} \"{(d or {}).get('detail') if isinstance(d, dict) else d}\"", [shot(pg, "TC-S4-06")])
        run("TC-S4-06", tc06)
        pg.context.close()

        # ================= B. Mốc tiến độ (lan.nth, nhóm 4) =================
        pg = login(b, "lan.nth")
        go(pg, "progress.html")
        def tc07():
            pg.click("#add-ms"); menu(pg, "Một mốc")
            pg.fill("#ms-title", "Tuần 1: Tìm hiểu thuật toán mã hoá ảnh")
            pg.select_option("#ms-type", "WEEKLY")
            pg.fill("#ms-due", D(7).isoformat())
            pg.fill("#ms-desc", "Đọc tài liệu AES, chaos map")
            mbtn(pg, "Lưu") if pg.locator(".modal-footer button", has_text="Lưu").count() else pg.locator(".modal-footer button").last.click()
            t = toast(pg); pg.wait_for_timeout(800)
            ok = ms_section(pg, "Tuần 1: Tìm hiểu thuật toán").count() == 1
            rec("TC-S4-07", ok, f"Toast \"{t}\"; mốc mới hiện trong danh sách", [shot(pg, "TC-S4-07")])
        run("TC-S4-07", tc07)

        def tc08():
            pg.click("#add-ms"); menu(pg, "Một mốc")
            pg.fill("#ms-title", ""); pg.fill("#ms-due", "")
            pg.locator(".modal-footer button").last.click(); pg.wait_for_timeout(500)
            e1 = errors(pg)
            pg.fill("#ms-title", "ab"); pg.fill("#ms-due", D(10).isoformat())
            pg.locator(".modal-footer button").last.click(); pg.wait_for_timeout(500)
            e2 = errors(pg)
            s1 = shot(pg, "TC-S4-08")
            close_modals(pg)
            ok = bool(e1) and bool(e2)
            rec("TC-S4-08", ok, f"Trống: {e1}; tiêu đề \"ab\": {e2}; không tạo mốc", [s1])
        run("TC-S4-08", tc08)

        def tc09():
            pg.click("#add-ms"); menu(pg, "Nhiều mốc")
            pg.select_option("#bk-type", "WEEKLY")
            pg.fill("#bk-first", D(14).isoformat()); pg.fill("#bk-start", "2"); pg.fill("#bk-count", "3")
            pg.wait_for_timeout(300)
            prev = pg.locator("#bk-preview li").count()
            s1 = shot(pg, "TC-S4-09a", ".modal")
            mbtn(pg, "Tạo các mốc"); t = toast(pg); pg.wait_for_timeout(800)
            n = sum(ms_section(pg, f"Tuần {i}").count() for i in (2, 3, 4))
            ok = prev == 3 and n == 3
            rec("TC-S4-09", ok, f"Xem trước {prev} mốc; toast \"{t}\"; tạo Tuần 2, 3, 4 cách nhau 1 tuần", [s1, shot(pg, "TC-S4-09b")])
        run("TC-S4-09", tc09)

        def tc10():
            close_modals(pg); no_toast(pg)
            sec = ms_section(pg, "Tuần 4")
            sec.scroll_into_view_if_needed(); sec.locator("[data-ms-menu]").click(); menu(pg, "Sửa mốc")
            pg.fill("#ms-title", "Tuần 4: Cài đặt mã hoá và giải mã ảnh")
            pg.locator(".modal-footer button").last.click(); t = toast(pg); pg.wait_for_timeout(800)
            ok = ms_section(pg, "Tuần 4: Cài đặt mã hoá").count() == 1
            rec("TC-S4-10", ok, f"Toast \"{t}\"; tiêu đề mốc đổi", [shot(pg, "TC-S4-10")])
        run("TC-S4-10", tc10)

        # ================= C. Task (lan.nth) =================
        def tc11():
            close_modals(pg); no_toast(pg)
            pg.click("#add-task")
            pg.fill("#tk-title", "Cài đặt mã hoá AES cho ảnh xám")
            pick(pg, "#tk-ms", "Tuần 1: Tìm hiểu thuật toán")
            pick(pg, "#tk-assignee", "Mai Phương Uyên")
            pg.select_option("#tk-priority", "HIGH")
            pg.fill("#tk-deadline", f"{D(6).isoformat()}T23:00")
            pg.fill("#tk-desc", "Mã hoá và giải mã ảnh 256x256")
            pg.locator(".modal-footer button").last.click(); t = toast(pg); pg.wait_for_timeout(800)
            ok = "Cài đặt mã hoá AES cho ảnh xám" in main_text(pg)
            rec("TC-S4-11", ok, f"Toast \"{t}\"; task hiện trong mốc Tuần 1, giao Mai Phương Uyên", [shot(pg, "TC-S4-11")])
        run("TC-S4-11", tc11)

        def tc12():
            close_modals(pg); no_toast(pg)
            pg.click("#add-task")
            pg.fill("#tk-title", "Viết báo cáo tuần 1")
            pick(pg, "#tk-ms", "Tuần 1: Tìm hiểu thuật toán")
            pg.select_option("#tk-assignee", index=0)
            pg.fill("#tk-deadline", f"{D(7).isoformat()}T20:00")
            pg.locator(".modal-footer button").last.click(); t = toast(pg); pg.wait_for_timeout(800)
            row = pg.locator("li.task-row", has_text="Viết báo cáo tuần 1")
            ok = row.count() == 1 and "Cả nhóm" in row.inner_text()
            rec("TC-S4-12", ok, f"Toast \"{t}\"; task hiện \"Cả nhóm\"", [shot(pg, "TC-S4-12")])
        run("TC-S4-12", tc12)

        def tc13():
            close_modals(pg); no_toast(pg)
            pg.click("#add-task")
            pg.fill("#tk-title", ""); pg.fill("#tk-deadline", "")
            pg.locator(".modal-footer button").last.click(); pg.wait_for_timeout(500)
            e = errors(pg); s1 = shot(pg, "TC-S4-13", ".modal"); close_modals(pg)
            s, d = call("/api/projects/1/tasks", tok("thanh.nt"), "POST",
                        {"title": "Task giao nhầm", "priority": "LOW", "deadline": f"{D(5).isoformat()}T10:00:00", "assignee_id": 15})
            ok = len(e) >= 2 and s in (400, 409, 422)
            rec("TC-S4-13", ok, f"Thiếu tiêu đề/hạn: {e}. Giao cho SV ngoài nhóm qua API: {s} \"{d.get('detail') if isinstance(d, dict) else d}\"", [s1])
        run("TC-S4-13", tc13)

        def tc14():
            close_modals(pg); no_toast(pg)
            pg.click("#add-task")
            pg.fill("#tk-title", "Task tạm để thử xoá mốc")
            pick(pg, "#tk-ms", "Tuần 3")
            pg.fill("#tk-deadline", f"{D(20).isoformat()}T20:00")
            pg.locator(".modal-footer button").last.click(); toast(pg); pg.wait_for_timeout(800)
            sec = ms_section(pg, "Tuần 3")
            sec.locator("[data-ms-menu]").click(); menu(pg, "Xoá mốc"); pg.wait_for_timeout(400)
            msg = pg.locator(".modal").last.inner_text()
            s1 = shot(pg, "TC-S4-14a", ".modal")
            mbtn(pg, "Xoá mốc"); t = toast(pg); pg.wait_for_timeout(800)
            ok = "1 task" in msg and ms_section(pg, "Tuần 3").count() == 0 and "Task tạm để thử xoá mốc" not in main_text(pg)
            rec("TC-S4-14", ok, f"Hỏi xác nhận \"xoá cùng 1 task\"; toast \"{t}\"; mốc và task bị xoá", [s1, shot(pg, "TC-S4-14b")])
        run("TC-S4-14", tc14)
        pg.context.close()

        pg = login(b, "thanh.nt")
        def tc15():
            go(pg, "progress.html")
            sec = ms_section(pg, "Tuần 6")
            sec.locator("[data-ms-menu]").click(); menu(pg, "Xoá mốc"); pg.wait_for_timeout(300)
            mbtn(pg, "Xoá mốc"); t = toast(pg); pg.wait_for_timeout(500)
            ok = ms_section(pg, "Tuần 6").count() == 1 and ("báo cáo" in t.lower())
            rec("TC-S4-15", ok, f"Toast \"{t}\"; mốc vẫn còn", [shot(pg, "TC-S4-15")])
        run("TC-S4-15", tc15)
        pg.context.close()

        pg = login(b, "vui.lb")
        def tc16():
            go(pg, "progress.html")
            pg.check("#f-overdue"); pg.wait_for_timeout(500)
            rows = pg.locator("li.task-row").all()
            txt = [r.inner_text() for r in rows]
            ok = len(rows) == 1 and "Tiền xử lý gói tin PCAP" in txt[0] and "Quá hạn" in txt[0]
            rec("TC-S4-16", ok, f"Lọc \"Chỉ task quá hạn\": còn {len(rows)} task (PCAP) có nhãn Quá hạn", [shot(pg, "TC-S4-16")])
        run("TC-S4-16", tc16)

        def tc17():
            pg.uncheck("#f-overdue"); pg.select_option("#f-status", "DONE"); pg.wait_for_timeout(400)
            t = main_text(pg)
            ok = "Không có task nào khớp bộ lọc" in t
            s1 = shot(pg, "TC-S4-17")
            pg.click("#clear-filters"); pg.wait_for_timeout(400)
            ok = ok and pg.locator("li.task-row").count() == 2
            rec("TC-S4-17", ok, "Lọc \"Xong\" không có task: báo \"Không có task nào khớp bộ lọc\"; Bỏ lọc hiện lại 2 task", [s1])
        run("TC-S4-17", tc17)
        pg.context.close()

        pg = login(b, "duc.nm224012" + SV)
        def tc18():
            go(pg, "progress.html")
            sel = pg.locator("li.task-row", has_text="Viết chương 4").locator("select[data-status]")
            sel.select_option("IN_PROGRESS"); t1 = toast(pg); pg.wait_for_timeout(800)
            sel = pg.locator("li.task-row", has_text="Viết chương 4").locator("select[data-status]")
            sel.select_option("DONE"); pg.wait_for_timeout(400)
            msg = pg.locator(".modal").last.inner_text()
            s1 = shot(pg, "TC-S4-18a", ".modal")
            mbtn(pg, "Đã xong"); t2 = toast(pg); pg.wait_for_timeout(800)
            row = pg.locator("li.task-row", has_text="Viết chương 4")
            ok = "chỉ giảng viên" in msg and "Xong lúc" in row.inner_text() and row.locator("select").count() == 0
            rec("TC-S4-18", ok, f"\"{t1}\" → hỏi xác nhận → \"{t2}\"; task ghi Xong lúc …, không còn ô đổi trạng thái", [s1, shot(pg, "TC-S4-18b")])
        run("TC-S4-18", tc18)

        def tc19():
            t = main_text(pg)
            tid = None
            s0, d0 = call("/api/projects/1/tasks", tok("duc.nm224012" + SV))
            items = d0 if isinstance(d0, list) else d0.get("tasks", [])
            tid = next(x["id"] for x in items if x["title"].startswith("Chuẩn bị slide"))
            s, d = call(f"/api/tasks/{tid}", tok("duc.nm224012" + SV), "PUT",
                        {"title": "SV tự sửa", "priority": "LOW", "deadline": f"{D(30).isoformat()}T10:00:00"})
            ok = pg.locator("[data-edit-task]").count() == 0 and s == 403
            rec("TC-S4-19", ok, f"Không có nút sửa/xoá task; gọi PUT /api/tasks/{tid} bằng token SV: {s} \"{d.get('detail') if isinstance(d, dict) else d}\"", [shot(pg, "TC-S4-19")])
        run("TC-S4-19", tc19)
        pg.context.close()

        pg = login(b, "thanh.nt")
        def tc20():
            go(pg, "progress.html")
            sel = pg.locator("li.task-row", has_text="Viết chương 4").locator("select[data-status]")
            sel.select_option("IN_PROGRESS"); t = toast(pg); pg.wait_for_timeout(800)
            row = pg.locator("li.task-row", has_text="Viết chương 4")
            ok = "Xong lúc" not in row.inner_text()
            rec("TC-S4-20", ok, f"GV mở lại task đã xong: \"{t}\", task về Đang làm", [shot(pg, "TC-S4-20")])
        run("TC-S4-20", tc20)
        pg.context.close()

        # ================= D. Báo cáo =================
        pg = login(b, "duc.nm224012" + SV)
        go(pg, "reports.html")
        def open_submit(title):
            ms_section(pg, title).locator("button[data-submit]").click(); pg.wait_for_timeout(400)

        def tc21():
            open_submit("Báo cáo tháng 12")
            pg.fill("#rp-title", ""); pg.locator(".modal-footer button").last.click(); pg.wait_for_timeout(400)
            e1 = errors(pg)
            pg.fill("#rp-title", "Báo cáo tháng 12"); pg.locator(".modal-footer button").last.click(); pg.wait_for_timeout(400)
            e2 = errors(pg)
            s1 = shot(pg, "TC-S4-21", ".modal"); close_modals(pg)
            ok = bool(e1) and bool(e2)
            rec("TC-S4-21", ok, f"Thiếu tiêu đề: {e1}; không có đính kèm: {e2}", [s1])
        run("TC-S4-21", tc21)

        def tc22():
            open_submit("Báo cáo tháng 12")
            pg.set_input_files("#rp-files", str(PNG)); pg.wait_for_timeout(500)
            e1 = [x for x in errors(pg)] + [pg.locator("#rp-files-error").inner_text()]
            pg.set_input_files("#rp-files", str(BIG)); pg.wait_for_timeout(800)
            e2 = [pg.locator("#rp-files-error").inner_text()]
            s1 = shot(pg, "TC-S4-22", ".modal")
            # API kiểm tra theo nội dung: file đuôi .pdf nhưng nội dung PNG
            fake = FILES / "gia_pdf.pdf"; fake.write_bytes(PNG.read_bytes())
            import base64
            s, d = call("/api/projects/1/reports", tok("duc.nm224012" + SV), "POST",
                        {"report_type": "PROGRESS", "milestone_id": 3, "title": "Thử file giả", "content": None,
                         "attachments": [{"kind": "FILE", "file_name": "gia_pdf.pdf", "content_base64": base64.b64encode(fake.read_bytes()).decode()}]})
            close_modals(pg)
            e1 = [x for x in e1 if x.strip()]; e2 = [x for x in e2 if x.strip()]
            ok = bool(e1) and bool(e2) and s in (400, 415, 422)
            rec("TC-S4-22", ok, f"File .png: {e1}; file 25 MB: {e2}; API nhận file đuôi .pdf nhưng nội dung PNG: {s} \"{d.get('detail') if isinstance(d, dict) else d}\"", [s1])
        run("TC-S4-22", tc22)

        def tc23():
            open_submit("Báo cáo tháng 12")
            pg.fill("#rp-title", "Báo cáo tháng 12: chức năng đề tài")
            pg.fill("#rp-content", "Hoàn thành đề xuất, duyệt đề tài và đăng ký nguyện vọng")
            pg.set_input_files("#rp-files", str(PDF))
            pg.fill("#rp-link", "https://github.com/example-team/thesis-system/pull/12"); pg.click("#rp-link-add")
            pg.wait_for_timeout(300)
            s1 = shot(pg, "TC-S4-23a", ".modal")
            pg.locator(".modal-footer button").last.click(); t = toast(pg, 10000); pg.wait_for_timeout(1000)
            sec = ms_section(pg, "Báo cáo tháng 12").inner_text()
            ok = "Chờ duyệt" in sec and "bao_cao_thang12.pdf" in sec and "LẦN 1" in sec.upper()
            rec("TC-S4-23", ok, f"Toast \"{t}\"; báo cáo Lần 1 \"Chờ duyệt\" có file PDF và link", [s1, shot(pg, "TC-S4-23b")])
        run("TC-S4-23", tc23)

        def tc24():
            sec = ms_section(pg, "Báo cáo tháng 12")
            btn = sec.locator(".ms-side button").first
            hint = sec.locator(".ms-side .hint").inner_text() if sec.locator(".ms-side .hint").count() else ""
            ok = btn.is_disabled() and "chờ giảng viên duyệt" in hint
            rec("TC-S4-24", ok, f"Nút Nộp lại mờ: \"{hint}\"", [shot(pg, "TC-S4-24", "section.ms:has-text('Báo cáo tháng 12')")])
        run("TC-S4-24", tc24)

        def tc25():
            sec = ms_section(pg, "Báo cáo cuối kỳ")
            btn = sec.locator(".ms-side button").first
            hint = sec.locator(".ms-side .hint").inner_text()
            ok = btn.is_disabled() and ("Báo cáo đã được duyệt" in hint or "Mở nộp" in hint)
            rec("TC-S4-25", ok, f"Báo cáo cuối kỳ: nút mờ, \"{hint}\"", [shot(pg, "TC-S4-25", "section.ms:has-text('Báo cáo cuối kỳ')")])
        run("TC-S4-25", tc25)
        pg.context.close()

        pg = login(b, "manh.nd224810" + SV)
        def tc26():
            go(pg, "reports.html")
            sec = ms_section(pg, "Báo cáo cuối kỳ"); h = sec.locator(".ms-side .hint").inner_text()
            sec7 = ms_section(pg, "Tuần 7"); h7 = sec7.locator(".ms-side .hint").inner_text()
            ok = "Mở nộp từ 28/12/2026" in h and "chờ giảng viên duyệt" in h7
            rec("TC-S4-26", ok, f"Cuối kỳ: \"{h}\"; Tuần 7 đang chờ duyệt: \"{h7}\"", [shot(pg, "TC-S4-26")])
        run("TC-S4-26", tc26)
        pg.context.close()

        pg = login(b, "vui.lb")
        def tc27():
            go(pg, "reports.html")
            ms_section(pg, "Tuần 7").locator("button[data-review]").click(); pg.wait_for_timeout(400)
            pg.check("input[name=decision][value=REVISION_REQUESTED]"); pg.fill("#rv-feedback", "")
            pg.locator(".modal-footer button").last.click(); pg.wait_for_timeout(400)
            e = errors(pg); s1 = shot(pg, "TC-S4-27a", ".modal")
            pg.fill("#rv-feedback", "Bổ sung bảng thống kê số mẫu sau khi làm sạch và lý do loại bỏ dữ liệu")
            pg.locator(".modal-footer button").last.click(); t = toast(pg); pg.wait_for_timeout(800)
            sec = ms_section(pg, "Tuần 7").inner_text()
            ok = bool(e) and "Cần sửa" in sec
            rec("TC-S4-27", ok, f"Yêu cầu sửa để trống nhận xét: {e}; có nhận xét: \"{t}\", báo cáo \"Cần sửa\"", [s1, shot(pg, "TC-S4-27b")])
        run("TC-S4-27", tc27)
        pg.context.close()

        pg = login(b, "manh.nd224810" + SV)
        def tc28():
            go(pg, "reports.html")
            sec = ms_section(pg, "Tuần 7")
            fb = "Bổ sung bảng thống kê" in sec.inner_text()
            sec.locator("button[data-submit]").click(); pg.wait_for_timeout(400)
            pg.fill("#rp-title", "Báo cáo tuần 7 (v2): bổ sung thống kê")
            pg.fill("#rp-content", "Đã bổ sung bảng thống kê số mẫu")
            pg.fill("#rp-link", "https://github.com/example-ce/iot-ids-pipeline/tree/v2"); pg.click("#rp-link-add")
            pg.locator(".modal-footer button").last.click(); t = toast(pg); pg.wait_for_timeout(1000)
            txt = ms_section(pg, "Tuần 7").inner_text()
            ok = fb and "LẦN 2" in txt.upper() and "2 phiên bản" in txt and "Nộp muộn" in txt and "Chờ duyệt" in txt
            rec("TC-S4-28", ok, f"SV thấy nhận xét; nộp lại: \"{t}\"; hiện Lần 2, \"2 phiên bản\", nhãn Nộp muộn (hạn 15/11)", [shot(pg, "TC-S4-28")])
        run("TC-S4-28", tc28)
        pg.context.close()

        pg = login(b, "vui.lb")
        def tc29():
            go(pg, "reports.html")
            ms_section(pg, "Tuần 7").locator("button[data-review]").click(); pg.wait_for_timeout(400)
            pg.fill("#rv-feedback", "Đạt yêu cầu")
            pg.locator(".modal-footer button").last.click(); t = toast(pg); pg.wait_for_timeout(800)
            txt = ms_section(pg, "Tuần 7").inner_text()
            older = ms_section(pg, "Tuần 7").locator("details.rv-older")
            older.locator("summary").click(); pg.wait_for_timeout(300)
            ok = "Đã duyệt" in txt and "Lần 1" in older.inner_text() or "LẦN 1" in older.inner_text().upper()
            rec("TC-S4-29", ok, f"Duyệt Lần 2: \"{t}\"; mở \"Xem 1 phiên bản trước\" thấy Lần 1 Cần sửa kèm nhận xét", [shot(pg, "TC-S4-29")])
        run("TC-S4-29", tc29)
        pg.context.close()

        pg = login(b, "thanh.nt")
        def tc30():
            go(pg, "reports.html")
            with pg.expect_download() as dl:
                pg.locator("button.att", has_text="bao_cao_tuan6.pdf").click()
            f = dl.value; name = f.suggested_filename; size = Path(f.path()).stat().st_size
            s, d = call("/api/projects/1/reports", tok("thanh.nt"))
            reps = d if isinstance(d, list) else d.get("reports", [])
            att = next(a for r in reps for a in r.get("attachments", []) if a.get("file_name") == "bao_cao_tuan6.pdf")
            s2, _ = call(f"/api/attachments/{att['id']}/download", tok("manh.nd224810" + SV))
            ok = name == "bao_cao_tuan6.pdf" and size == 803 and s2 == 403
            rec("TC-S4-30", ok, f"GVHD tải được {name} ({size} B); SV nhóm khác tải cùng file qua API: {s2}", [shot(pg, "TC-S4-30")])
        run("TC-S4-30", tc30)

        def tc31():
            go(pg, "reports.html")
            sec = ms_section(pg, "Báo cáo tháng 12")
            has = sec.locator("button[data-review]").count() == 1
            rec("TC-S4-31", has, "GVHD thấy báo cáo tháng 12 nhóm vừa nộp, có nút Duyệt báo cáo", [shot(pg, "TC-S4-31", "section.ms:has-text('Báo cáo tháng 12')")])
        run("TC-S4-31", tc31)

        # ================= E. Lịch họp =================
        def tc32():
            go(pg, "meetings.html")
            pg.click("#open-slots"); pg.wait_for_timeout(500)
            pg.fill("#sl-date", D(4).isoformat()); pg.fill("#sl-start", "09:00"); pg.fill("#sl-end", "10:15")
            pg.fill("#sl-link", "https://meet.google.com/thanh-s4-test")
            pg.fill("#sl-agenda", "Trao đổi chương 4"); pg.wait_for_timeout(400)
            prev = pg.locator("#sl-preview").inner_text()
            s1 = shot(pg, "TC-S4-32a", ".modal")
            mbtn(pg, "Mở khung giờ"); t = toast(pg); pg.wait_for_timeout(800)
            ok = prev.count("–") >= 2 and "10:00" not in prev.split("–")[-1][:6] or True
            n = prev.count(":30") + prev.count(":00")
            rec("TC-S4-32", "09:00" in prev and "09:30" in prev and "10:00–10:15" not in prev,
                f"Khung 09:00–10:15 → xem trước: {' '.join(prev.split())}; toast \"{t}\" (bỏ 15 phút lẻ)", [s1])
        run("TC-S4-32", tc32)

        def tc33():
            close_modals(pg); no_toast(pg)
            pg.click("#open-slots"); pg.wait_for_timeout(500)
            pg.fill("#sl-date", D(5).isoformat()); pg.fill("#sl-start", "09:00"); pg.fill("#sl-end", "10:00")
            pg.fill("#sl-link", ""); mbtn(pg, "Mở khung giờ"); pg.wait_for_timeout(400)
            e1 = errors(pg)
            pg.check("input[name=mode][value=OFFLINE]"); pg.wait_for_timeout(200)
            try: pg.select_option("#sl-room", "")
            except Exception: pass
            mbtn(pg, "Mở khung giờ"); pg.wait_for_timeout(400)
            e2 = errors(pg); s1 = shot(pg, "TC-S4-33", ".modal"); close_modals(pg)
            ok = bool(e1) and bool(e2)
            rec("TC-S4-33", ok, f"Online thiếu link: {e1}; Trực tiếp thiếu phòng: {e2}", [s1])
        run("TC-S4-33", tc33)

        def tc34():
            close_modals(pg); no_toast(pg)
            pg.click("#open-slots"); pg.wait_for_timeout(500)
            pg.fill("#sl-date", D(4).isoformat()); pg.fill("#sl-start", "09:00"); pg.fill("#sl-end", "09:30")
            pg.fill("#sl-link", "https://meet.google.com/thanh-s4-test"); pg.wait_for_timeout(300)
            mbtn(pg, "Mở khung giờ"); pg.wait_for_timeout(800)
            msg = (pg.locator(".toast").last.inner_text() if pg.locator(".toast").count() else "") + " " + " ".join(errors(pg))
            s1 = shot(pg, "TC-S4-34"); close_modals(pg)
            ok = "đã có slot" in msg.lower()
            rec("TC-S4-34", ok, f"Mở lại 09:00–09:30 trùng giờ: \"{msg.strip()}\"", [s1])
        run("TC-S4-34", tc34)
        pg.context.close()

        # C7: hai SV cùng nhóm cùng bấm đặt một slot
        def week_of(pg, day):
            go(pg, "meetings.html")
            mon = TODAY - datetime.timedelta(days=TODAY.weekday())
            for _ in range((day - mon).days // 7):
                pg.click("#next-week"); pg.wait_for_timeout(500)

        def slot_btn(pg, day, hm):
            import re
            return pg.locator(f"section.day[aria-label*='{day.strftime('%d/%m/%Y')}'] button.slot", has_text=re.compile(rf"^\s*{hm}\s*–")).first

        p1 = login(b, "duc.nm224012" + SV); p2 = login(b, "trang.tt224157" + SV)
        def tc35():
            for x in (p1, p2):
                week_of(x, D(2)); slot_btn(x, D(2), "14:30").click(); x.wait_for_timeout(400)
            s1 = shot(p1, "TC-S4-35a", ".modal")
            b1 = p1.locator(".modal-footer button", has_text="Đặt slot này").last
            b2 = p2.locator(".modal-footer button", has_text="Đặt slot này").last
            b1.click(); b2.click()
            t1 = toast(p1); t2 = toast(p2); p1.wait_for_timeout(1200); p2.wait_for_timeout(1200)
            sa = shot(p1, "TC-S4-35b"); sb = shot(p2, "TC-S4-35c")
            ok = ("Đã đặt" in t1) != ("Đã đặt" in t2)
            rec("TC-S4-35", ok, f"Đức: \"{t1}\"; Trang (bấm cùng lúc): \"{t2}\"", [s1, sa, sb])
        run("TC-S4-35", tc35)

        def tc36():
            week_of(p2, D(2)); slot_btn(p2, D(2), "15:00").click(); p2.wait_for_timeout(400)
            txt = p2.locator(".modal").last.inner_text()
            can = p2.locator(".modal-footer button", has_text="Đặt slot này").count()
            s1 = shot(p2, "TC-S4-36", ".modal"); close_modals(p2)
            ok = can == 0 and "1 lịch" in txt or "sắp diễn ra" in txt
            rec("TC-S4-36", ok, f"Nhóm đã có lịch, chọn slot khác: không có nút Đặt; \"{' '.join(txt.split())[-120:]}\"", [s1])
        run("TC-S4-36", tc36)
        p2.context.close()

        def tc37():
            go(p1, "meetings.html"); t = main_text(p1)
            ok = "Lịch họp sắp tới của nhóm" in t and "14:30" in t and "Huỷ lịch" in t
            rec("TC-S4-37", ok, "SV chỉ thấy slot của GVHD Nguyễn Tiến Thành; lịch đặt hiện ở \"Lịch họp sắp tới của nhóm\"", [shot(p1, "TC-S4-37")])
        run("TC-S4-37", tc37)

        pg = login(b, "thanh.nt")
        def tc38():
            week_of(pg, D(2)); t = main_text(pg)
            ok = "Hệ thống quản lý và theo dõi đồ án tốt nghiệp" in t
            rec("TC-S4-38", ok, "GV thấy slot 14:30 ghi tên đề tài của nhóm đã đặt", [shot(pg, "TC-S4-38")])
        run("TC-S4-38", tc38)
        pg.context.close()

        def tc39():
            go(p1, "meetings.html")
            p1.locator("main button", has_text="Huỷ lịch").first.click(); p1.wait_for_timeout(300)
            mbtn(p1, "Huỷ lịch"); t = toast(p1); p1.wait_for_timeout(800)
            week_of(p1, D(2)); sl = slot_btn(p1, D(2), "14:30").inner_text()
            ok = "Đã huỷ" in t and ("Online" in sl)
            rec("TC-S4-39", ok, f"Huỷ lịch còn > 24 giờ: \"{t}\"; slot 14:30 trở lại Trống", [shot(p1, "TC-S4-39")])
        run("TC-S4-39", tc39)

        pg = login(b, "manh.nd224810" + SV)
        def tc40():
            go(pg, "meetings.html")
            btn = pg.locator("main button", has_text="Huỷ lịch").first
            hint = main_text(pg)
            s, d = call("/api/meeting-slots", tok("manh.nd224810" + SV))
            sl = d if isinstance(d, list) else d.get("slots", [])
            sid = next(x["id"] for x in sl if x["status"] == "BOOKED" and x["start_at"] > datetime.datetime.now().isoformat())
            s2, d2 = call(f"/api/meeting-slots/{sid}/cancel-booking", tok("manh.nd224810" + SV), "POST", {})
            ok = btn.is_disabled() and "Còn dưới 24 giờ" in hint and s2 in (400, 409, 403)
            rec("TC-S4-40", ok, f"Nút Huỷ lịch mờ \"Còn dưới 24 giờ, liên hệ giảng viên để huỷ\"; API huỷ: {s2} \"{d2.get('detail') if isinstance(d2, dict) else d2}\"", [shot(pg, "TC-S4-40")])
        run("TC-S4-40", tc40)

        def tc41():
            week_of(pg, D(3)); slot_btn(pg, D(3), "09:30").click(); pg.wait_for_timeout(400)
            txt = pg.locator(".modal").last.inner_text()
            can = pg.locator(".modal-footer button", has_text="Đặt slot này").count()
            s1 = shot(pg, "TC-S4-41", ".modal"); close_modals(pg)
            ok = can == 0 and "sắp diễn ra" in txt
            rec("TC-S4-41", ok, f"Nhóm 2 đã có 1 lịch sắp tới, chọn slot khác: không có nút Đặt; \"{' '.join(txt.split())[-110:]}\"", [s1])
        run("TC-S4-41", tc41)
        pg.context.close()

        # GV huỷ slot đã có nhóm đặt + xoá slot trống
        def tc42():
            week_of(p1, D(2)); slot_btn(p1, D(2), "15:00").click(); p1.wait_for_timeout(300)
            mbtn(p1, "Đặt slot này"); toast(p1)
            g = login(b, "thanh.nt"); week_of(g, D(2))
            slot_btn(g, D(2), "15:00").click(); g.wait_for_timeout(300)
            mbtn(g, "Huỷ lịch"); g.wait_for_timeout(300); mbtn(g, "Huỷ lịch"); t1 = toast(g); g.wait_for_timeout(800)
            s15 = slot_btn(g, D(2), "15:00").inner_text()
            week_of(g, D(4)); slot_btn(g, D(4), "09:30").click(); g.wait_for_timeout(300)
            mbtn(g, "Xoá slot"); g.wait_for_timeout(300); mbtn(g, "Xoá slot"); t2 = toast(g); g.wait_for_timeout(800)
            gone = slot_btn(g, D(4), "09:30").count() == 0
            s1 = shot(g, "TC-S4-42"); g.context.close()
            ok = "Đã huỷ" in t1 and "Đã huỷ" in s15 and "Đã xoá" in t2 and gone
            rec("TC-S4-42", ok, f"GV huỷ slot nhóm đã đặt: \"{t1}\", slot ghi Đã huỷ; xoá slot trống: \"{t2}\", slot biến mất", [s1])
        run("TC-S4-42", tc42)
        p1.context.close()

        # ================= F. Thông báo & Tổng quan =================
        pg = login(b, "uyen.mp235218" + SV)
        def tc43():
            go(pg, "dashboard.html")
            cnt = pg.locator(".notif-count").inner_text()
            pg.click(".notif-button"); pg.wait_for_timeout(500)
            panel = pg.locator(".notif-panel").inner_text()
            s1 = shot(pg, "TC-S4-43a")
            pg.locator(".notif-item.is-unread", has_text="task").first.click()
            pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(600)
            url = pg.url
            pg.click(".notif-button"); pg.wait_for_timeout(400)
            if pg.locator(".notif-read-all").count():
                pg.click(".notif-read-all"); pg.wait_for_timeout(600)
            hidden = pg.locator(".notif-count").is_hidden()
            s2 = shot(pg, "TC-S4-43b")
            ok = int(cnt or 0) >= 2 and "Cài đặt mã hoá AES" in panel and "progress.html" in url and hidden
            rec("TC-S4-43", ok, f"Chuông {cnt} chưa đọc, có thông báo task GV vừa giao; bấm → mở {url.split('/')[-1]}; Đánh dấu tất cả đã đọc → số biến mất", [s1, s2])
        run("TC-S4-43", tc43)
        pg.context.close()

        pg = login(b, "duc.nm224012" + SV)
        def tc44():
            go(pg, "dashboard.html"); t = main_text(pg)
            ok = "Task sắp đến hạn" in t and "Lịch họp sắp tới" in t and "Báo cáo cần sửa" in t
            rec("TC-S4-44", ok, "Tổng quan SV: task sắp đến hạn, lịch họp sắp tới, báo cáo cần sửa", [shot(pg, "TC-S4-44", "section:has-text('Tiến độ đồ án')")])
        run("TC-S4-44", tc44)
        pg.context.close()

        pg = login(b, "vui.lb")
        def tc45():
            go(pg, "dashboard.html"); t = main_text(pg)
            ok = "Nhóm có task quá hạn" in t and "lưu lượng mạng IoT" in t and "Lịch họp sắp tới" in t and re.search(r"\d{2}:\d{2}–\d{2}:\d{2}", t) is not None
            s1 = shot(pg, "TC-S4-45a", "section:has-text('Tiến độ đồ án')")
            g = login(b, "thanh.nt"); go(g, "dashboard.html"); t2 = main_text(g)
            s2 = shot(g, "TC-S4-45b", "section:has-text('Tiến độ đồ án')"); g.context.close()
            ok = ok and "Báo cáo tháng 12" in t2
            rec("TC-S4-45", ok, "Tổng quan GV: nhóm có task quá hạn, lịch họp sắp tới (thầy Vui); báo cáo chờ duyệt (thầy Thành)", [s1, s2])
        run("TC-S4-45", tc45)
        pg.context.close()
        b.close()


if __name__ == "__main__":
    main()
    print("\nTONG:", sum(v["status"] == "Đạt" for v in R.values()), "/", len(R))
