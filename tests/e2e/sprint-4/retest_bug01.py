"""Test lại BUG-S4-01: số ngày còn lại của task phải giống nhau giữa Tổng quan và Mốc & task."""
import io, re, sys, json, datetime
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from run_s4 import login, go, SHOTS, SV, BASE
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

out = {}


def norm(s):
    s = s.strip().lower()
    if s in ("hôm nay",): return 0
    if s == "ngày mai": return 1
    m = re.search(r"còn (\d+) ngày", s)
    return int(m.group(1)) if m else s


with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    pg = login(b, "duc.nm224012" + SV)

    # 1) So sánh từng task giữa 2 trang
    go(pg, "progress.html")
    prog = {}
    for row in pg.locator("li.task-row").all():
        t = row.inner_text()
        m = re.search(r"(còn \d+ ngày|hôm nay|ngày mai)", t)
        title = row.locator(".task-title").inner_text().strip()
        if m: prog[title] = norm(m.group(1))
    a = pg.locator("li.task-row", has_text="Chuẩn bị slide bảo vệ").screenshot()

    go(pg, "dashboard.html")
    block = pg.locator(".card, section, article", has_text="Task sắp đến hạn").filter(has_text="Chuẩn bị slide").last
    dash = {}
    for li in block.locator("li").all():
        title = li.locator(".focus-title").inner_text().strip() if li.locator(".focus-title").count() else ""
        badge = li.locator(".badge").inner_text().strip() if li.locator(".badge").count() else ""
        if title and badge and badge != "Quá hạn": dash[title] = norm(badge)
    c = block.screenshot()
    pairs = [(k, prog.get(k), v) for k, v in dash.items()]
    out["compare"] = pairs
    out["compare_ok"] = bool(pairs) and all(pv == dv for _, pv, dv in pairs)

    # 2) GPM.daysUntil ở nhiều giờ trong ngày (giả lập đồng hồ)
    cases = []
    for now in ["2026-12-12T00:05:00", "2026-12-12T12:00:00", "2026-12-12T16:30:00", "2026-12-12T23:55:00"]:
        ctx = b.new_context(); q = ctx.new_page()
        q.clock.set_fixed_time(datetime.datetime.fromisoformat(now))
        q.goto(BASE + "/login.html")
        r = q.evaluate("""() => ({
            d17_2359: GPM.daysUntil('2026-12-17T23:59:00'),
            d17_0000: GPM.daysUntil('2026-12-17T00:00:00'),
            d13_0800: GPM.daysUntil('2026-12-13T08:00:00'),
            d12_2359: GPM.daysUntil('2026-12-12T23:59:00'),
            d11_2359: GPM.daysUntil('2026-12-11T23:59:00'),
            date17: GPM.daysUntil('2026-12-17'),
            old17: Math.ceil((GPM.toDate('2026-12-17T23:59:00') - new Date()) / 86400000),
        })""")
        cases.append({"now": now, **r}); ctx.close()
    out["clock"] = cases
    out["clock_ok"] = all(c["d17_2359"] == 5 and c["d17_0000"] == 5 and c["d13_0800"] == 1 and c["d12_2359"] == 0
                          and c["d11_2359"] == -1 and c["date17"] == 5 for c in cases)
    b.close()

A = Image.open(io.BytesIO(a)).convert("RGB"); C = Image.open(io.BytesIO(c)).convert("RGB")
try:
    f = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 20)
except OSError:
    f = ImageFont.load_default()
W = max(A.width, C.width) + 20; H = A.height + C.height + 110
im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
d.text((10, 8), "Sau khi sửa – Trang Mốc & task (test ngày 13/12)", fill=(0, 120, 0), font=f); im.paste(A, (10, 40))
y = 40 + A.height + 15; d.text((10, y), "Sau khi sửa – Trang Tổng quan, cùng task", fill=(0, 120, 0), font=f); im.paste(C, (10, y + 32))
im.save(SHOTS / "BUG-S4-01-retest.jpg", quality=85)
json.dump(out, open(Path(__file__).parent / "retest_bug01.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
