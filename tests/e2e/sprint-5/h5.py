"""Hàm dùng chung cho kiểm thử giao diện Sprint 5."""
import io, json, re, sys, traceback, urllib.request, urllib.error
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
SHOTS = HERE / "shots"; SHOTS.mkdir(exist_ok=True)
BASE = "http://127.0.0.1:8000"
PW = "Password@123"
SV = "@sis.demo.edu.vn"
R = {}
RESULT_FILE = HERE / "results.json"


def email(who):
    if "@" in who:
        return who
    return who + (SV if re.search(r"\d", who) else "@demo.edu.vn")


# ---------- API ----------
def call(path, token=None, method="GET", body=None):
    req = urllib.request.Request(BASE + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json", **({"Authorization": "Bearer " + token} if token else {})})
    try:
        with urllib.request.urlopen(req) as r:
            raw = r.read()
            return r.status, (json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, raw.decode(errors="replace")


TOK = {}
def tok(who):
    if who not in TOK:
        s, d = call("/api/auth/login", method="POST", body={"email": email(who), "password": PW})
        TOK[who] = d["access_token"]
    return TOK[who]


def det(d):
    if isinstance(d, dict):
        x = d.get("detail", d)
        if isinstance(x, list) and x and isinstance(x[0], dict):
            return x[0].get("msg", str(x))
        return x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)[:200]
    return str(d)[:200]


# ---------- Kết quả ----------
def rec(tc, ok, actual, shots):
    R[tc] = {"status": "Đạt" if ok else "Không đạt", "actual": actual, "shots": [s for s in shots if s]}
    print(f"[{R[tc]['status']}] {tc}: {actual}", flush=True)
    json.dump(R, open(RESULT_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def run(tc, fn):
    try:
        fn()
    except Exception as e:
        traceback.print_exc()
        rec(tc, False, f"Lỗi khi chạy: {e}"[:300], [])


# ---------- Trình duyệt ----------
def shot(pg, name, sel=None, full=False):
    try:
        png = pg.locator(sel).last.screenshot() if sel else pg.screenshot(full_page=full)
    except Exception:
        png = pg.screenshot(full_page=full)
    Image.open(io.BytesIO(png)).convert("RGB").save(SHOTS / f"{name}.jpg", quality=80)
    return f"{name}.jpg"


def login(b, who, role=None):
    ctx = b.new_context(viewport={"width": 1366, "height": 900}, accept_downloads=True)
    pg = ctx.new_page()
    pg.goto(BASE + "/login.html")
    pg.fill("#email", email(who)); pg.fill("#password", PW); pg.click("#submit")
    pg.wait_for_function("!location.pathname.endsWith('login.html')", timeout=15000)
    pg.wait_for_load_state("networkidle")
    if role:
        pg.evaluate("(r)=>{const u=JSON.parse(localStorage.getItem('gpm_user')); localStorage.setItem('gpm_active_role:'+u.email, r);}", role)
    return pg


def go(pg, page):
    pg.goto(BASE + "/" + page); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(700)


def main_text(pg):
    return pg.locator("main").inner_text()


def toast(pg, timeout=8000):
    t = pg.locator(".toast").last
    t.wait_for(state="visible", timeout=timeout)
    return t.inner_text().strip()


def no_toast(pg):
    try: pg.wait_for_function("![...document.querySelectorAll('.toast')].some(t=>t.offsetParent)", timeout=9000)
    except Exception: pass


def mbtn(pg, text):
    pg.locator(".modal-footer button", has_text=text).last.click()


def modal_text(pg):
    return pg.locator(".modal").last.inner_text()


def errors(pg):
    out = [e.inner_text().strip() for e in pg.locator(".modal .field-error, .modal .form-error, .modal .alert").all() if e.is_visible()]
    return list(dict.fromkeys(x for x in out if x))


def shot_err(pg, name):
    """Cuộn tới thông báo lỗi trong hộp thoại rồi chụp khung nhìn."""
    loc = pg.locator(".modal .form-error:visible, .modal .field-error:visible")
    if loc.count():
        loc.first.scroll_into_view_if_needed(); pg.wait_for_timeout(200)
    return shot(pg, name)


def close_modals(pg):
    for _ in range(4):
        if pg.locator(".modal").count() and pg.locator(".modal").last.is_visible():
            pg.keyboard.press("Escape"); pg.wait_for_timeout(300)


def bell(pg):
    pg.locator("button[aria-label*='hông báo']").first.click(); pg.wait_for_timeout(700)
    return pg.locator("[role=menu], .notif-panel, .dropdown").last.inner_text()


def council_card(pg, code):
    return pg.locator("article.council-card", has=pg.locator(".topic-title", has_text=code)).first


def council_tab(pg, key):
    pg.click(f"#tab-{key}"); pg.wait_for_timeout(300)


def council_id(code, who="ha.nguyen"):
    s, d = call("/api/councils", tok(who))
    for c in d["councils"]:
        if c["code"] == code:
            return c["id"]
    return None


def lpick_choose(pg, key, typed):
    """Ô chọn giảng viên: key 'm:0' (thành viên) hoặc 'r:0' (phản biện)."""
    box = pg.locator(f".lpick[data-picker='{key}']")
    inp = box.locator(".lpick-input")
    inp.click(); inp.fill(typed); pg.wait_for_timeout(300)
    item = box.locator(".lpick-item:not(.is-disabled)").first
    item.dispatch_event("mousedown"); pg.wait_for_timeout(300)
