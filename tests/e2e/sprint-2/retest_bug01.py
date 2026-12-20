"""Test lại BUG-S2-01: nhập tài khoản rồi tải file tai_khoan_da_tao.csv, đăng nhập bằng mật khẩu ban đầu.
Chạy trên DB vừa reset. Ảnh lưu ở shots/."""
from playwright.sync_api import sync_playwright
from PIL import Image
import io, csv
from pathlib import Path
RETEST_CSV = 'email,ho_ten,vai_tro,ma_so,ma_bo_mon,so_dien_thoai\nretest11@sis.demo.edu.vn,Kiểm Thử Một,Sinh viên,20229711,CS,\nretest12@sis.demo.edu.vn,Kiểm Thử Hai,Sinh viên,20229712,CE,\nretest.gv1@demo.edu.vn,Giảng Viên Thử,Giảng viên,GV972,CS,\n'
HERE = Path(__file__).parent
SHOTS = HERE / "shots"; SHOTS.mkdir(exist_ok=True)
CSV = HERE / "files" / "retest.csv"; CSV.parent.mkdir(exist_ok=True)
CSV.write_text(RETEST_CSV, encoding="utf-8-sig")
def save(png, name): Image.open(io.BytesIO(png)).convert("RGB").save(SHOTS / name, quality=85)
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", headless=True)
    ctx = b.new_context(viewport={"width": 1366, "height": 900}, device_scale_factor=1.5, accept_downloads=True)
    pg = ctx.new_page()
    pg.goto("http://127.0.0.1:8000/login.html"); pg.fill("#email", "admin@demo.edu.vn"); pg.fill("#password", "Password@123"); pg.click("#submit"); pg.wait_for_url("**/dashboard.html")
    pg.goto("http://127.0.0.1:8000/users-import.html"); pg.wait_for_load_state("networkidle")
    pg.set_input_files("#file", str(CSV)); pg.wait_for_selector("#review:not([hidden])")
    pg.click("#import-btn"); pg.wait_for_selector("#result .alert"); pg.wait_for_timeout(800)
    print("ALERT:", pg.inner_text("#result .alert"))
    rows = [r.split("\t") for r in pg.locator("#result table tbody tr").all_inner_texts()]
    print("ROWS:", rows)
    top = pg.locator("h1").bounding_box(); res = pg.locator("#result").bounding_box()
    save(pg.screenshot(clip={"x": top["x"]-24, "y": top["y"]-24, "width": 1310-top["x"]+36, "height": res["y"]+res["height"]-top["y"]+48}), "RT-S2-32a.jpg")
    with pg.expect_download() as d: pg.click("#created-csv")
    path = d.value.path(); txt = open(path, encoding="utf-8-sig").read(); print("CSV:", d.value.suggested_filename, "\n" + txt)
    creds = {r["email"]: r["mat_khau_ban_dau"] for r in csv.DictReader(io.StringIO(txt))}
    # login with imported account
    p2 = b.new_context(viewport={"width": 1366, "height": 860}).new_page()
    p2.goto("http://127.0.0.1:8000/login.html"); p2.fill("#email", "retest11@sis.demo.edu.vn"); p2.fill("#password", creds["retest11@sis.demo.edu.vn"]); p2.click("#submit")
    p2.wait_for_url("**/profile.html*", timeout=15000); p2.wait_for_timeout(800)
    print("LOGIN URL:", p2.url)
    save(p2.screenshot(), "RT-S2-32b.jpg")
    b.close()
