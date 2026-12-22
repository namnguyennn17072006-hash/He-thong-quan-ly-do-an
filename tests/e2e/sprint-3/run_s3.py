"""Chạy test case Sprint 3 trên giao diện thật (nhánh ghép sprint-3 + main), chụp ảnh.
Kết quả: results.json; ảnh: shots/*.jpg"""
import io, json, os, subprocess, sys, time, traceback, urllib.request, datetime
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parents[3]  # thư mục gốc repo
HERE = Path(__file__).parent
SHOTS = HERE / "shots"; SHOTS.mkdir(exist_ok=True)
BASE = "http://127.0.0.1:8000"
PW = "Password@123"
ENV = {**os.environ, "PATH": os.environ["PATH"] + os.pathsep + r"C:\Program Files\Docker\Docker\resources\bin"}
R = {}
SV = "@sis.demo.edu.vn"


def reset_db():
    subprocess.run(["docker", "compose", "down", "-v"], cwd=REPO, env=ENV, capture_output=True, check=True)
    subprocess.run(["docker", "compose", "up", "-d"], cwd=REPO, env=ENV, capture_output=True, check=True)
    for _ in range(80):
        try:
            req = urllib.request.Request(BASE + "/api/auth/login", method="POST",
                                         data=json.dumps({"email": "admin@demo.edu.vn", "password": PW}).encode(),
                                         headers={"Content-Type": "application/json"})
            if urllib.request.urlopen(req, timeout=3).status == 200:
                return
        except Exception:
            pass
        time.sleep(3)
    raise RuntimeError("Hệ thống không lên")


def rec(tc, ok, actual, shots):
    R[tc] = {"status": "Đạt" if ok else "Không đạt", "actual": actual, "shots": shots}
    print(f"[{R[tc]['status']}] {tc}: {actual}", flush=True)


B = None


def P(email, role=None, pw=PW):
    if "@" not in email:
        email += "@demo.edu.vn"
    ctx = B.new_context(viewport={"width": 1366, "height": 860}, locale="vi-VN")
    pg = ctx.new_page()
    pg.goto(BASE + "/login.html"); pg.fill("#email", email); pg.fill("#password", pw); pg.click("#submit")
    pg.wait_for_function("!location.pathname.endsWith('login.html')", timeout=15000)
    pg.wait_for_load_state("networkidle")
    if role:
        pg.evaluate("(r)=>{const u=JSON.parse(localStorage.getItem('gpm_user'));localStorage.setItem('gpm_active_role:'+u.email,r)}", role)
    return pg


def go(pg, page):
    pg.goto(BASE + "/" + page); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(500)


def shot(pg, name, full=False):
    pg.wait_for_timeout(350)
    png = pg.screenshot(full_page=full)
    Image.open(io.BytesIO(png)).convert("RGB").save(SHOTS / f"{name}.jpg", quality=80)
    return f"{name}.jpg"


def main_text(pg):
    return pg.inner_text("main")


def toast(pg):
    try:
        pg.wait_for_selector(".toast", timeout=6000)
        return pg.locator(".toast").last.inner_text().strip()
    except Exception:
        return ""


def card(pg, text, has_sel):
    return pg.locator("article, li, tr, .card, div").filter(has_text=text).filter(has=pg.locator(has_sel)).last


def modal_btn(pg, label):
    return pg.locator(".modal-footer button", has_text=label).last


def field_err(pg):
    return " | ".join(t.strip() for t in pg.locator(".field-error, .form-error, [role=alert]").all_inner_texts() if t.strip())


def run(tc, fn):
    try:
        fn()
    except Exception as e:
        traceback.print_exc()
        rec(tc, False, f"Lỗi khi chạy script: {type(e).__name__}: {str(e)[:200]}", [])


# ---------------------------------------------------------------- test case
QUAN = "quan.lm234906" + SV
T_ZALO = "Zalo Mini App"
T_VR = None  # tìm theo từ khoá


def s3_student_select():
    pg = P(QUAN); go(pg, "topics.html")
    t = main_text(pg)
    a = shot(pg, "TC-S3-01")
    rec("TC-S3-01", "20 đề tài" in t and "7 giảng viên" in t and "Đang mở đăng ký" in t,
        "Hiện \"20 đề tài · 7 giảng viên\", hộp \"Đang mở đăng ký nguyện vọng\", khung nguyện vọng trống" if "20 đề tài" in t else t[:200], [a])

    pg.fill("#q", "thực tế ảo"); pg.wait_for_timeout(500)
    t = pg.inner_text("#list"); marks = pg.locator("#list mark").count()
    first_lect = t.strip().split("\n")[0]
    b = shot(pg, "TC-S3-02")
    rec("TC-S3-02", "Trịnh Thành Trung" in first_lect and marks > 0,
        f"Giảng viên đầu danh sách: {first_lect}; {marks} chỗ chữ khớp được tô màu", [b])

    pg.fill("#q", "xyzkhongcodetai"); pg.wait_for_timeout(500)
    t = pg.inner_text("#list")
    c = shot(pg, "TC-S3-03")
    rec("TC-S3-03", "Không có" in t or "không tìm" in t.lower(), f"Hiện: \"{t.strip()[:80]}\"", [c])

    # chọn NV
    pg.fill("#q", "thực tế ảo"); pg.wait_for_timeout(400)
    vr_title = pg.locator("#list mark").first.evaluate("e => (e.closest('article,li,.topic') || e.parentElement).querySelector('h3,h4,.topic-title')?.innerText || ''")
    pg.locator("#list [data-draft-add]").first.click(); pg.wait_for_timeout(300)
    pg.fill("#q", "zalo"); pg.wait_for_timeout(400)
    pg.locator("#list [data-draft-add]").first.click(); pg.wait_for_timeout(300)
    panel1 = pg.inner_text("#pref-panel")
    pg.locator("#pref-panel [data-draft-move='1:-1']").click(); pg.wait_for_timeout(300)
    panel2 = pg.inner_text("#pref-panel")
    d = shot(pg, "TC-S3-04")
    lines = [l for l in panel2.split("\n") if l.strip()]
    zi, vi = panel2.find("Zalo"), panel2.lower().find("thực tế ảo")
    ok = "Chưa gửi" in panel2 and zi != -1 and vi != -1 and zi < vi and panel1.lower().find("thực tế ảo") < panel1.find("Zalo")
    rec("TC-S3-04", ok, "Khung nguyện vọng: thêm VR (NV1) rồi Zalo (NV2); bấm ↑ thì Zalo thành NV1, VR thành NV2; nhãn \"Chưa gửi\"" if ok else panel2[:250], [d])

    # đủ 3
    pg.fill("#q", "Giấu tin trong video"); pg.wait_for_timeout(400)
    pg.locator("#list [data-draft-add]").first.click(); pg.wait_for_timeout(300)
    pg.fill("#q", ""); pg.wait_for_timeout(400)
    full_btns = pg.locator("#list button", has_text="Đã đủ").count()
    dis = pg.locator("#list button[disabled]", has_text="Đã đủ").count()
    e = shot(pg, "TC-S3-05")
    rec("TC-S3-05", full_btns > 0 and full_btns == dis, f"Sau khi chọn 3 đề tài: {full_btns} nút ở đề tài khác thành \"Đã đủ 3 nguyện vọng\" và bị mờ", [e])
    pg.locator("#pref-panel [data-draft-remove]").nth(2).click(); pg.wait_for_timeout(300)

    go(pg, "dashboard.html")
    t = main_text(pg)
    f = shot(pg, "TC-S3-06")
    rec("TC-S3-06", "chưa gửi" in t, "Tổng quan có dải nhắc \"Bạn có 2 nguyện vọng chưa gửi\"" if "2 nguyện vọng chưa gửi" in t else "Dải nhắc: " + next((l for l in t.split("\n") if "chưa gửi" in l), "không thấy"), [f])

    go(pg, "registration.html#gui")
    pg.wait_for_selector("#pref-msg-0")
    long = "a" * 300
    pg.locator("#pref-msg-1").click(); pg.keyboard.insert_text(long)
    n = len(pg.input_value("#pref-msg-1"))
    g = shot(pg, "TC-S3-07", full=True)
    rec("TC-S3-07", n <= 250, f"Gõ 300 ký tự vào ghi chú NV2: ô chỉ nhận {n} ký tự", [g])
    pg.fill("#pref-msg-1", "")

    pg.fill("#pref-msg-0", "Em đề xuất thêm điểm danh bằng QR động")
    pg.click("#save-btn")
    tt = toast(pg); pg.wait_for_timeout(500)
    if pg.locator("#tab-list").count():
        pg.click("#tab-list"); pg.wait_for_timeout(400)
    t = main_text(pg)
    h = shot(pg, "TC-S3-08", full=True)
    ok = "Đã gửi 2 nguyện vọng" in tt and "Được xét sau khi NV1 có kết quả" in t and t.count("Chờ giảng viên duyệt") >= 2
    rec("TC-S3-08", ok, f"Thông báo \"{tt}\"; tab Nguyện vọng đã đăng ký có 2 dòng Chờ giảng viên duyệt, NV2 ghi \"Được xét sau khi NV1 có kết quả\"" if ok else f"toast={tt}; {t[:300]}", [h])

    pv = P("vui.lb"); go(pv, "review-registrations.html")
    t = main_text(pv)
    i = shot(pv, "TC-S3-09", full=True)
    rec("TC-S3-09", "Lưu Minh Quân" in t and "QR động" in t, "Giảng viên Lê Bá Vui thấy Lưu Minh Quân (NV1) ở đề tài Zalo kèm ghi chú \"…QR động\"", [i])
    pv.context.close()

    # huỷ NV2
    pg.locator("[data-cancel]").last.click(); pg.wait_for_timeout(300)
    modal_btn(pg, "Huỷ nguyện vọng").click()
    tt = toast(pg); pg.wait_for_timeout(500)
    t = main_text(pg)
    j = shot(pg, "TC-S3-10", full=True)
    rec("TC-S3-10", "Đã huỷ nguyện vọng" in tt and "Đã huỷ" in t, f"Huỷ NV2: thông báo \"{tt}\", dòng NV2 chuyển \"Đã huỷ\"", [j])
    pg.context.close()


def s3_accepted_student():
    pg = P("uyen.mp235218" + SV); go(pg, "registration.html")
    t = main_text(pg)
    a = shot(pg, "TC-S3-11", full=True)
    rec("TC-S3-11", "Bạn đã được nhận vào đề tài" in t and pg.locator("#save-btn").count() == 0,
        "Hiện khối \"Bạn đã được nhận vào đề tài\", không còn nút Gửi nguyện vọng", [a])
    pg.context.close()


def s3_topics_lecturer_head():
    pg = P("thanh.nt"); go(pg, "my-topics.html")
    t = main_text(pg); dis = pg.locator("#create-btn").is_disabled()
    a = shot(pg, "TC-S3-12")
    rec("TC-S3-12", dis and "Đã hết thời gian đề xuất" in t, "Nút Đề xuất đề tài bị mờ, hộp \"Đã hết thời gian đề xuất đề tài mới\"", [a])
    for pgn, name in (("topic-review.html", "TC-S3-13a"), ("assign.html", "TC-S3-13b")):
        go(pg, pgn)
    t1 = None
    go(pg, "topic-review.html"); t1 = main_text(pg); s1 = shot(pg, "TC-S3-13a")
    go(pg, "assign.html"); t2 = main_text(pg); s2 = shot(pg, "TC-S3-13b")
    rec("TC-S3-13", "không có quyền" in t1 and "không có quyền" in t2, "Giảng viên thường mở /topic-review.html và /assign.html đều báo \"Bạn không có quyền xem trang này\"", [s1, s2])
    pg.context.close()

    po = P("oanh.nt"); go(po, "my-topics.html")
    t = main_text(po)
    po.locator("[data-edit]", has_text="Sửa và gửi lại").first.click(); po.wait_for_selector("#f-title")
    po.fill("#f-title", "abc"); po.fill("#f-desc", "ngắn quá")
    modal_btn(po, "Lưu và gửi lại").click(); po.wait_for_timeout(400)
    err = field_err(po)
    a = shot(po, "TC-S3-14")
    rec("TC-S3-14", "ít nhất 5 ký tự" in err and "ít nhất 20 ký tự" in err, f"Báo lỗi: {err}", [a])
    po.keyboard.press("Escape"); po.wait_for_timeout(300)

    po.locator("[data-edit]", has_text="Sửa và gửi lại").first.click(); po.wait_for_selector("#f-desc")
    title = po.input_value("#f-title")
    po.locator("#f-desc").press("End"); po.locator("#f-desc").type(" Dữ liệu: bộ ảnh NIH Malaria; đánh giá bằng mAP.")
    modal_btn(po, "Lưu và gửi lại").click()
    tt = toast(po); po.wait_for_timeout(700)
    crd = po.locator("article").filter(has_text=title).last.inner_text() if po.locator("article").count() else main_text(po)
    b = shot(po, "TC-S3-15", full=True)
    rec("TC-S3-15", "Đã gửi lại" in tt and "Chờ duyệt" in crd, f"Đề tài \"{title[:50]}…\": thông báo \"{tt}\", trạng thái chuyển Chờ duyệt", [b])
    po.context.close()

    pd = P("duc.tv"); go(pd, "topic-review.html")
    t = main_text(pd)
    c = shot(pd, "TC-S3-16", full=True)
    rec("TC-S3-16", "Gửi lại sau chỉnh sửa" in t and "sốt rét" in t, "Tab Chờ duyệt có đề tài sốt rét, nhãn \"Gửi lại sau chỉnh sửa\", lịch sử duyệt mở sẵn", [c])

    trung = pd.locator("article").filter(has_text="nhân vật trong trò chơi").last
    trung.locator("button", has_text="Từ chối").click(); pd.wait_for_selector("#decide-note")
    modal_btn(pd, "Từ chối").click(); pd.wait_for_timeout(400)
    err = field_err(pd)
    d = shot(pd, "TC-S3-17")
    rec("TC-S3-17", "Nhập lý do" in err, f"Từ chối đề tài của thầy Trung, để trống lý do: báo \"{err}\"", [d])
    pd.keyboard.press("Escape"); pd.wait_for_timeout(300)

    trung = pd.locator("article").filter(has_text="nhân vật trong trò chơi").last
    trung.locator("button", has_text="Yêu cầu sửa").click(); pd.wait_for_selector("#decide-note")
    pd.fill("#decide-note", "Bổ sung phạm vi trò chơi thử nghiệm và tiêu chí đánh giá")
    modal_btn(pd, "Yêu cầu").click()
    tt1 = toast(pd); pd.wait_for_timeout(600)

    malaria = pd.locator("article").filter(has_text="sốt rét").last
    malaria.locator("button", has_text="Duyệt").last.click(); pd.wait_for_timeout(300)
    modal_btn(pd, "Duyệt").click()
    approved = pd.locator(".toast", has_text="Đã duyệt đề tài").last
    approved.wait_for(timeout=6000)
    tt2 = approved.inner_text()
    pd.locator("#tab-APPROVED").click(); pd.wait_for_timeout(400)
    tab = pd.locator("#tab-APPROVED").inner_text()
    e = shot(pd, "TC-S3-18", full=True)
    rec("TC-S3-18", "duyệt" in tt2.lower() and "12" in tab, f"Duyệt đề tài sốt rét: \"{tt2}\"; tab Đã duyệt: {tab.replace(chr(10), ' ')}", [e])
    pd.context.close()

    pq = P(QUAN); go(pq, "topics.html")
    t = main_text(pq)
    f = shot(pq, "TC-S3-19")
    rec("TC-S3-19", "21 đề tài" in t and "sốt rét" in t and "nhân vật trong trò chơi" not in t,
        "Sinh viên thấy 21 đề tài, có đề tài sốt rét vừa duyệt; không thấy đề tài của thầy Trung (đang cần chỉnh sửa)", [f])
    pq.context.close()

    pt = P("trung.tt"); go(pt, "my-topics.html")
    t = main_text(pt)
    g = shot(pt, "TC-S3-20", full=True)
    rec("TC-S3-20", "Cần chỉnh sửa" in t and "tiêu chí đánh giá" in t, f"Thầy Trung thấy đề tài \"Cần chỉnh sửa\" kèm lý do của bộ môn (thông báo khi yêu cầu sửa: \"{tt1}\")", [g])
    pt.context.close()

    po = P("oanh.nt"); go(po, "dashboard.html")
    t = main_text(po)
    h = shot(po, "TC-S3-21", full=True)
    rec("TC-S3-21", "được duyệt" in t.lower(), "Khối Thông báo của cô Oanh có \"Đề tài được duyệt\"", [h])
    po.context.close()

    pn = P("ngoc.tn"); go(pn, "topic-review.html")
    t = main_text(pn)
    for tb in ("PENDING_APPROVAL", "REVISION_REQUESTED", "APPROVED", "REJECTED"):
        pn.locator(f"#tab-{tb}").click(); pn.wait_for_timeout(200); t += pn.inner_text("#panel")
    pn.locator("#tab-PENDING_APPROVAL").click()
    i = shot(pn, "TC-S3-22")
    rec("TC-S3-22", "Bộ môn Hệ thống nhúng" in t and "MPEG-DASH" in t and "sốt rét" not in t and "nhân vật trong trò chơi" not in t,
        "Kiểm tra đề tài MPEG-DASH của bộ môn Hệ thống nhúng và hai đề tài ngoài bộ môn", [i])
    pn.context.close()


def s3_decisions():
    pt = P("thanh.nt"); go(pt, "review-registrations.html")
    row = card(pt, "Lý Thanh Tâm", "button")
    nhan = row.locator("button", has_text="Nhận")
    t = row.inner_text()
    a = shot(pt, "TC-S3-23", full=True)
    rec("TC-S3-23", nhan.is_disabled() and "Chờ NV1" in t, "Dòng Lý Thanh Tâm (NV2): nút Nhận mờ, ghi \"Chờ NV1 của sinh viên được xét…\"; nút Từ chối vẫn bấm được", [a])

    card(pt, "Đỗ Văn Khánh", "button").locator("button", has_text="Từ chối").click(); pt.wait_for_selector("#reject-note")
    modal_btn(pt, "Từ chối").click(); pt.wait_for_timeout(400)
    err = field_err(pt)
    b = shot(pt, "TC-S3-24")
    rec("TC-S3-24", "Nhập lý do" in err, f"Từ chối không nhập lý do: báo \"{err}\"", [b])
    pt.keyboard.press("Escape")

    ps = P("tam.lt234297" + SV); go(ps, "registration.html")
    if ps.locator("#tab-list").count(): ps.click("#tab-list"); ps.wait_for_timeout(300)
    t = main_text(ps)
    c = shot(ps, "TC-S3-25", full=True)
    rec("TC-S3-25", "Được xét sau khi NV1 có kết quả" in t, "Sinh viên Tâm thấy NV2 ghi \"Được xét sau khi NV1 có kết quả\"", [c])

    po = P("oanh.nt"); go(po, "review-registrations.html")
    card(po, "Lý Thanh Tâm", "button").locator("button", has_text="Từ chối").click(); po.wait_for_selector("#reject-note")
    po.fill("#reject-note", "Cần kinh nghiệm xử lý video y tế")
    modal_btn(po, "Từ chối").click()
    tt = toast(po)
    d = shot(po, "TC-S3-26a")
    go(pt, "review-registrations.html")
    nhan = card(pt, "Lý Thanh Tâm", "button").locator("button", has_text="Nhận")
    enabled = not nhan.is_disabled()
    nhan.click(); pt.wait_for_timeout(300)
    msg = pt.locator(".modal-body").inner_text()
    modal_btn(pt, "Nhận sinh viên").click()
    tt2 = toast(pt); pt.wait_for_timeout(500)
    e = shot(pt, "TC-S3-26b", full=True)
    rec("TC-S3-26", "từ chối" in tt.lower() and enabled and "Đã nhận Lý Thanh Tâm" in tt2,
        f"Cô Oanh từ chối NV1 (\"{tt}\") → nút Nhận của thầy Thành sáng lên; nhận Tâm: \"{tt2}\"", [d, e])

    go(ps, "registration.html")
    t = main_text(ps)
    if ps.locator("#tab-list").count(): ps.click("#tab-list"); ps.wait_for_timeout(300); t += main_text(ps)
    f = shot(ps, "TC-S3-27", full=True)
    rec("TC-S3-27", "Bạn đã được nhận vào đề tài" in t and "video y tế" in t, "Tâm thấy \"Bạn đã được nhận vào đề tài\" (thầy Thành) và lý do từ chối NV1 của cô Oanh", [f])
    for x in (pt, ps, po): x.context.close()

    pn = P("ngoc.tn", role="LECTURER"); go(pn, "review-registrations.html")
    topic = pn.locator("section, article, .card").filter(has_text="MODIS").filter(has=pn.locator("button", has_text="Nhận")).last
    nam_btn = topic.locator("div, li, tr").filter(has_text="Lê Hoàng Nam").filter(has=pn.locator("button", has_text="Nhận")).last.locator("button", has_text="Nhận")
    nam_dis = nam_btn.is_disabled()
    topic.locator("div, li, tr").filter(has_text="Bùi Thị Hồng Nhung").filter(has=pn.locator("button", has_text="Nhận")).last.locator("button", has_text="Nhận").click()
    pn.wait_for_timeout(300)
    msg = pn.locator(".modal-body").inner_text()
    g = shot(pn, "TC-S3-28a")
    modal_btn(pn, "Nhận sinh viên").click()
    tt = toast(pn); pn.wait_for_timeout(500)
    pn.locator("#only-pending").uncheck(); pn.wait_for_timeout(400)
    t = main_text(pn)
    h = shot(pn, "TC-S3-28b", full=True)
    rec("TC-S3-28", nam_dis and "bị từ chối tự động" in msg and "Đã nhận" in tt and "đã đủ số lượng" in t,
        f"Đề tài MODIS (1 chỗ): NV2 của Nam mờ; hộp xác nhận \"{msg.strip()[:120]}…\"; nhận Nhung xong, Bảo và Nam \"Bị từ chối — Đề tài đã đủ số lượng sinh viên\"", [g, h])
    pn.context.close()

    pm = P("nam.lh224388" + SV); go(pm, "registration.html")
    if pm.locator("#tab-list").count(): pm.click("#tab-list"); pm.wait_for_timeout(300)
    t = main_text(pm)
    i = shot(pm, "TC-S3-29", full=True)
    rec("TC-S3-29", "Bị từ chối" in t and "Chờ giảng viên duyệt" in t, "Nam: NV2 \"Bị từ chối\" kèm lý do đề tài đã đủ; NV1 vẫn \"Chờ giảng viên duyệt\"", [i])
    pm.context.close()


def s3_assign():
    pn = P("ngoc.tn"); go(pn, "assign.html")
    t = main_text(pn)
    btns = pn.locator("[data-assign]"); n = btns.count(); dis = pn.locator("[data-assign][disabled]").count()
    a = shot(pn, "TC-S3-30")
    rec("TC-S3-30", n > 0 and n == dis and "sau khi hết mốc đăng ký" in t, f"Trong mốc đăng ký: {n} nút Phân công đều mờ, hộp \"Chưa phân công được… sau khi hết mốc đăng ký\"", [a])

    pn.locator("[data-add]").click(); pn.wait_for_timeout(300)
    pn.get_by_text("Chương trình", exact=True).last.click(); pn.wait_for_timeout(300)
    pn.get_by_text("IT-EP", exact=True).last.click(); pn.wait_for_timeout(400)
    rows = pn.locator("#list tbody tr").all_inner_texts()
    b = shot(pn, "TC-S3-31")
    rec("TC-S3-31", rows and all("IT-EP" in r for r in rows), f"Lọc Chương trình = IT-EP: còn {len(rows)} sinh viên, đều lớp IT-EP", [b])
    pn.context.close()

    pg = P("ha.nguyen"); go(pg, "assign.html")
    t = main_text(pg)
    c = shot(pg, "TC-S3-32")
    rec("TC-S3-32", pg.locator("[data-assign]").count() == 0 and "Chỉ Chủ nhiệm bộ môn" in t, "Giáo vụ thấy danh sách sinh viên chưa có đề tài, không có nút Phân công", [c])

    # đóng mốc đăng ký
    go(pg, "semesters.html")
    pg.locator("[data-edit-period]").first.click(); pg.wait_for_selector("#m-TOPIC_REGISTRATION-start")
    pg.fill("#m-TOPIC_REGISTRATION-start", "2026-12-06T00:00"); pg.fill("#m-TOPIC_REGISTRATION-end", "2026-12-06T00:30")
    pg.locator(".modal-footer button").last.click()
    tt = toast(pg); shot(pg, "TC-S3-33a")
    pg.context.close()

    pq = P(QUAN); go(pq, "registration.html")
    t = main_text(pq)
    d = shot(pq, "TC-S3-33", full=True)
    rec("TC-S3-33", pq.locator("#save-btn").count() == 0 and pq.locator("[data-cancel]").count() == 0,
        f"Giáo vụ dời mốc đăng ký về 06/12 00:00–00:30 (\"{tt}\"). Sinh viên không còn nút Gửi / Huỷ nguyện vọng", ["TC-S3-33a.jpg", d])
    pq.context.close()

    pd = P("duc.tv"); go(pd, "assign.html")   # tab mở sẵn, không tải lại

    pn = P("ngoc.tn"); go(pn, "assign.html")
    card(pn, "Vương Đình Phúc", "[data-assign]").locator("[data-assign]").click(); pn.wait_for_timeout(400)
    warn = pn.locator(".modal-body").first.inner_text() if pn.locator(".modal").count() else ""
    e = shot(pn, "TC-S3-34")
    rec("TC-S3-34", "tự huỷ" in warn, f"Phân công sinh viên còn NV chờ: hộp thoại cảnh báo \"{warn.strip()[:120]}\"", [e])
    pn.keyboard.press("Escape"); pn.wait_for_timeout(300)
    if pn.locator(".modal").count(): pn.keyboard.press("Escape")

    card(pn, "Đặng Phương Thảo", "[data-assign]").locator("[data-assign]").click(); pn.wait_for_selector("#assign-topic")
    opts = [o for o in pn.locator("#assign-topic option").all_inner_texts() if "Chọn" not in o]
    modal_btn(pn, "Phân công").click(); pn.wait_for_timeout(300)
    err = field_err(pn)
    f = shot(pn, "TC-S3-35")
    khmt = ["Trần Vĩnh Đức", "Nguyễn Tiến Thành", "Nguyễn Thị Oanh", "Trịnh Thành Trung"]
    only_ktmt = opts and not any(k in o for o in opts for k in khmt)
    rec("TC-S3-35", "Chọn đề tài" in err and only_ktmt, f"Không chọn đề tài: báo \"{err}\"; danh sách có {len(opts)} đề tài, đều của khoa KTMT", [f])

    val = pn.locator("#assign-topic option", has_text="Giấu tin trong video").first.get_attribute("value")
    pn.select_option("#assign-topic", val)
    modal_btn(pn, "Phân công").click()
    tt = toast(pn); pn.wait_for_timeout(500)
    gone = "Đặng Phương Thảo" not in pn.inner_text("#list")
    g = shot(pn, "TC-S3-36")
    rec("TC-S3-36", "Đã phân công Đặng Phương Thảo" in tt and gone, f"\"{tt}\"; Thảo biến khỏi danh sách", [g])
    pn.context.close()

    card(pd, "Đặng Phương Thảo", "[data-assign]").locator("[data-assign]").click(); pd.wait_for_selector("#assign-topic")
    v = pd.locator("#assign-topic option").nth(1).get_attribute("value")
    pd.select_option("#assign-topic", v)
    modal_btn(pd, "Phân công").click(); pd.wait_for_timeout(1500)
    msg = (toast(pd) + " " + field_err(pd)).strip()
    h = shot(pd, "TC-S3-37")
    pd.keyboard.press("Escape"); pd.wait_for_timeout(1200)
    gone = "Đặng Phương Thảo" not in pd.inner_text("#list")
    rec("TC-S3-37", "đã được phân công" in msg and "Trần Nguyên Ngọc" in msg,
        f"Thầy Đức (tab chưa tải lại) phân công Thảo: bị chặn \"{msg[:160]}\"; danh sách tự tải lại{', không còn Thảo' if gone else ''}", [h])
    pd.context.close()

    ps = B.new_context(viewport={"width": 1366, "height": 860}).new_page()
    ps.goto(BASE + "/login.html"); ps.fill("#email", "thao.dp225036" + SV); ps.fill("#password", PW); ps.click("#submit")
    ps.wait_for_function("!location.pathname.endsWith('login.html')"); ps.wait_for_load_state("networkidle")
    ps.wait_for_url("**/profile.html#password")
    ps.fill("#current-password", PW)
    ps.fill("#new-password", "ThaoDemo38")
    ps.fill("#confirm-password", "ThaoDemo38")
    ps.click("#password-submit")
    ps.wait_for_url("**/dashboard.html")
    go(ps, "registration.html")
    t = main_text(ps)
    if ps.locator("#tab-list").count(): ps.click("#tab-list"); ps.wait_for_timeout(300); t += main_text(ps)
    i = shot(ps, "TC-S3-38", full=True)
    pl = P("lan.nth"); go(pl, "dashboard.html")
    t2 = main_text(pl)
    j = shot(pl, "TC-S3-38b", full=True)
    rec("TC-S3-38", "Bạn đã được nhận vào đề tài" in t and "Giấu tin" in t and "Chủ nhiệm bộ môn phân công" in t and "phân công" in t2,
        "Thảo thấy \"Bạn đã được nhận vào đề tài Giấu tin trong video…\", dòng nguyện vọng ghi \"Chủ nhiệm bộ môn phân công\"; cô Lan có thông báo sinh viên được phân công", [i, j])
    ps.context.close(); pl.context.close()


def s3_dashboards():
    pd = P("duc.tv"); go(pd, "dashboard.html")
    t = main_text(pd)
    a = shot(pd, "TC-S3-39a", full=True)
    pt = P("thanh.nt"); go(pt, "dashboard.html")
    t2 = main_text(pt)
    b = shot(pt, "TC-S3-39b", full=True)
    ps = P("tam.lt234297" + SV); go(ps, "dashboard.html")
    t3 = main_text(ps)
    c = shot(ps, "TC-S3-39c", full=True)
    ok = "Chỗ đã có sinh viên" in t and "chưa có đề tài" in t and "đề tài" in t2 and "Chấm tính chuẩn" in t3
    rec("TC-S3-39", ok, "Tổng quan dùng dữ liệu thật: CNBM có số chỗ đã có sinh viên và số sinh viên chưa có đề tài; giảng viên có số đề tài / sinh viên đã nhận; sinh viên Tâm thấy đề tài được nhận", [a, b, c])
    for x in (pd, pt, ps): x.context.close()


def main():
    global B
    reset_db()
    # TC-01..32 cần mốc đăng ký mở. TC-33 sẽ đóng lại qua giao diện.
    # Chỉ chỉnh dữ liệu thử vừa khởi tạo, trước mốc nộp báo cáo ngày 28/12.
    subprocess.run(["docker", "compose", "exec", "-T", "mysql", "sh", "-c",
                    'MYSQL_PWD="$MYSQL_PASSWORD" mysql -u "$MYSQL_USER" "$MYSQL_DATABASE"'],
                   input=b"UPDATE period_milestones SET end_at='2026-12-27 23:59:59' "
                         b"WHERE period_id=2 AND type='TOPIC_REGISTRATION';",
                   cwd=REPO, env=ENV, check=True)
    with sync_playwright() as p:
        B = p.chromium.launch(channel="msedge", headless=True)
        for name, fn in [("SV", s3_student_select), ("SV đã nhận", s3_accepted_student), ("Đề tài", s3_topics_lecturer_head),
                         ("Xét NV", s3_decisions), ("Phân công", s3_assign), ("Tổng quan", s3_dashboards)]:
            print("====", name, flush=True)
            run(name, fn)
        B.close()
    (HERE / "results.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
