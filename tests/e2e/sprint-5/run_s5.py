"""Chạy test case Sprint 5 (hội đồng bảo vệ, lịch bảo vệ, chấm điểm, chủ đề đề tài) trên giao diện thật.
Kết quả: results.json; ảnh: shots/*.jpg. DB phải vừa reset (docker compose down -v; docker compose up -d --build)."""
import sys, datetime, re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from h5 import *

TODAY = datetime.date.today()
GV = "ha.nguyen"            # Giáo vụ
KTMT_HEAD, KHMT_HEAD = "vinh.lt", "phuong.nh"
CHAU, HANG = "chau.lm224265", "hang.pt224297"


def opts():
    s, d = call("/api/councils/options", tok(GV))
    return d


O = None
def lec(name):
    return next(l["id"] for l in O["lecturers"] if l["full_name"] == name)


def prj(part):
    return next(p for p in O["projects"] if part.lower() in p["topic_title"].lower())


def room(code):
    return next(r["id"] for r in O["rooms"] if r["code"] == code)


def body(code="TEST01", date="2027-01-08", start="08:00", end="11:40", room_code="B1-204", members=None, sessions=None, name=None):
    return {"code": code, "name": name or f"Hội đồng {code}", "room_id": room(room_code), "date": date, "start_time": start,
            "end_time": end, "slot_minutes": 40, "members": members, "sessions": sessions}


def M(chair, sec, *mem):
    out = [{"lecturer_id": lec(chair), "role": "CHAIR"}, {"lecturer_id": lec(sec), "role": "SECRETARY"}]
    out += [{"lecturer_id": lec(m), "role": "MEMBER"} for m in mem]
    return out


def S(*pairs):
    return [{"project_id": prj(p)["id"], "reviewer_id": lec(r)} for p, r in pairs]


def create_api(b_, who=GV):
    return call("/api/councils", tok(who), "POST", b_)


def notes(who):
    s, d = call("/api/announcements?limit=100", tok(who))
    items = d if isinstance(d, list) else d.get("items", [])
    return [f"{n.get('title', '')} | {n.get('body', '')}" for n in items]


def open_form(pg):
    no_toast(pg)
    pg.click("#create-btn"); pg.locator("#council-form").wait_for(timeout=10000); pg.wait_for_timeout(500)


def set_time(pg, sel, value):
    pg.fill(sel, value); pg.dispatch_event(sel, "change"); pg.wait_for_timeout(300)


def theme_filter(pg, text):
    v = pg.evaluate("(t)=>{const o=[...document.querySelector('[data-filter=theme]').options].find(o=>o.textContent.includes(t));return o?o.value:null}", text)
    pg.select_option("[data-filter=theme]", v); pg.wait_for_timeout(300)


def tick(pg, title_part):
    pg.locator(".project-pick-item", has_text=title_part).locator("input[data-pick]").click(); pg.wait_for_timeout(500)


def toast_has(pg, text, timeout=12000):
    pg.wait_for_function("(t)=>[...document.querySelectorAll('.toast')].some(x=>x.offsetParent&&x.innerText.includes(t))", arg=text, timeout=timeout)
    return [x for x in pg.locator('.toast').all_inner_texts() if text in x][-1].strip()


def suggest(pg):
    no_toast(pg)
    pg.click("[data-suggest]"); t = toast(pg); pg.wait_for_timeout(500)
    return t


def form_err(pg):
    pg.wait_for_timeout(800)
    return " | ".join(errors(pg))


def main():
    global O
    O = opts()
    with sync_playwright() as b_:
        b = b_.chromium.launch(channel="msedge")

        # ================= A. Xem hội đồng & quyền =================
        pg = login(b, GV)
        def tc01():
            go(pg, "councils.html"); t = main_text(pg)
            ok = all(x in t for x in ["ATKGS01", "AIOT01", "14", "đồ án đủ điều kiện chưa có lịch", "Tạo hội đồng"]) \
                and council_card(pg, "AIOT01").locator("[data-act^=edit]").count() == 1
            rec("TC-S5-01", ok, "Giáo vụ thấy ATKGS01 (Đã chốt lịch), AIOT01 (Nháp, có Sửa/Hủy), \"14 đồ án đủ điều kiện chưa có lịch\", nút Tạo hội đồng",
                [shot(pg, "TC-S5-01", full=True)])
        run("TC-S5-01", tc01)
        pg.context.close()

        pg = login(b, "duc.tv")   # vai trò mặc định CNBM
        def tc02():
            go(pg, "councils.html"); t = main_text(pg)
            btns = pg.locator("article.council-card [data-act]").all_inner_texts()
            s, d = call(f"/api/councils/{council_id('AIOT01')}/approve", tok("duc.tv"), "POST")
            ok = "Chỉ xem" in t and "Tạo hội đồng" not in t and not any(x in " ".join(btns) for x in ["Sửa", "Hủy", "Chốt lịch", "Mở lại"]) and s == 403
            rec("TC-S5-02", ok, f"CNBM: \"Chỉ xem\", không có nút Tạo/Sửa/Hủy/Chốt lịch (nút có: {btns}); API chốt AIOT01: {s} \"{det(d)}\"", [shot(pg, "TC-S5-02")])
        run("TC-S5-02", tc02)
        pg.context.close()

        pg = login(b, KTMT_HEAD)
        def tc03():
            go(pg, "councils.html"); t = main_text(pg)
            c = council_card(pg, "AIOT01")
            ok = c.locator("[data-act^=approve]").count() == 1 and c.locator("[data-act^=edit]").count() == 0 and "Tạo hội đồng" not in t and "KTMT" in c.inner_text()
            rec("TC-S5-03", ok, "Chủ nhiệm khoa KTMT mở tab Nháp: AIOT01 (nhãn KTMT) có nút Chốt lịch, không có Sửa/Hủy/Tạo", [shot(pg, "TC-S5-03", "article.council-card")])
        run("TC-S5-03", tc03)
        pg.context.close()

        pg = login(b, KHMT_HEAD)
        def tc04():
            go(pg, "councils.html")
            c = council_card(pg, "AIOT01")
            s, d = call(f"/api/councils/{council_id('AIOT01')}/approve", tok(KHMT_HEAD), "POST")
            ok = c.locator("[data-act]").count() == 0 and s == 403 and "khoa" in det(d)
            rec("TC-S5-04", ok, f"Chủ nhiệm khoa KHMT mở AIOT01 (KTMT): không có nút nào; API chốt: {s} \"{det(d)}\"", [shot(pg, "TC-S5-04", "article.council-card")])
        run("TC-S5-04", tc04)
        pg.context.close()

        pg = login(b, CHAU)
        def tc05():
            go(pg, "councils.html"); t1 = main_text(pg); s1 = shot(pg, "TC-S5-05")
            go(pg, "grading.html"); t2 = main_text(pg)
            ok = "Bạn không có quyền xem trang này" in t1 and "Bạn không có quyền xem trang này" in t2
            rec("TC-S5-05", ok, "SV mở thẳng /councils.html và /grading.html: \"Bạn không có quyền xem trang này\"", [s1])
        run("TC-S5-05", tc05)
        pg.context.close()

        pg = login(b, "lan.nth")
        def tc06():
            go(pg, "dashboard.html")
            nav = pg.locator("nav, aside").first.inner_text()
            s, d = create_api(body("GVTAO01", members=M("Nguyễn Đình Thuận", "Ngô Thành Trung", "Nguyễn Kiêm Hiếu"),
                                   sessions=S(("kí số dựa trên cơ sở PKI", "Hoàng Văn Hiệp"))), "lan.nth")
            ok = "Hội đồng bảo vệ" not in nav and "Chấm điểm" in nav and "Lịch bảo vệ" in nav and s == 403
            rec("TC-S5-06", ok, f"GV: menu có Lịch bảo vệ, Chấm điểm, không có Hội đồng bảo vệ; API tạo hội đồng: {s} \"{det(d)}\"", [shot(pg, "TC-S5-06", "nav")])
        run("TC-S5-06", tc06)
        pg.context.close()

        pg = login(b, HANG)
        def tc07():
            go(pg, "defense.html"); t = main_text(pg)
            s, d = call("/api/defense/me", tok(HANG))
            ok = "Chưa có lịch bảo vệ chính thức" in t and (d.get("item") is None)
            rec("TC-S5-07", ok, "SV nhóm thuộc AIOT01 (Nháp): \"Chưa có lịch bảo vệ chính thức\"; API /defense/me không trả lịch", [shot(pg, "TC-S5-07")])
        run("TC-S5-07", tc07)
        pg.context.close()

        pg = login(b, "admin")
        def tc08():
            go(pg, "councils.html"); t = main_text(pg)
            ok = "ATKGS01" in t and "Tạo hội đồng" not in t and pg.locator("article.council-card [data-act]:not([data-act^=scores])").count() == 0
            rec("TC-S5-08", ok, "Admin xem được danh sách hội đồng, không có nút Tạo/Sửa/Hủy/Chốt", [shot(pg, "TC-S5-08")])
        run("TC-S5-08", tc08)
        pg.context.close()

        # ================= B. Giáo vụ lập hội đồng: các trường hợp bị chặn (API) =================
        def blocked(tc, label, b_, must):
            s, d = create_api(b_)
            msg = det(d)
            ok = 400 <= s < 500 and all(m.lower() in msg.lower() for m in must)
            rec(tc, ok, f"{label}: {s} \"{msg}\"", [])
            return s, msg

        base_m = lambda: M("Nguyễn Đình Thuận", "Ngô Thành Trung", "Nguyễn Kiêm Hiếu")
        run("TC-S5-18", lambda: blocked("TC-S5-18", "Hội đồng chỉ 2 thành viên (C1)",
            body("C1TEST", members=M("Nguyễn Đình Thuận", "Ngô Thành Trung"), sessions=S(("kí số dựa trên cơ sở PKI", "Hoàng Văn Hiệp"))), ["3", "5"]))
        run("TC-S5-19", lambda: blocked("TC-S5-19", "Ngày 06/01/2027 08:00–09:00, phòng D6-101 trùng ATKGS01 (C2)",
            body("C2TEST", date="2027-01-06", start="08:00", end="09:00", room_code="D6-101", members=base_m(),
                 sessions=S(("kí số dựa trên cơ sở PKI", "Hoàng Văn Hiệp"))), ["D6-101", "ATKGS01"]))
        run("TC-S5-20", lambda: blocked("TC-S5-20", "2 đồ án, 11:00–13:50, lượt 40 phút (C3)",
            body("C3TEST", start="11:00", end="13:50", members=M("Ngô Thành Trung", "Nguyễn Thị Thu Trang", "Nguyễn Kiêm Hiếu"),
                 sessions=S(("kí số dựa trên cơ sở PKI", "Hoàng Văn Hiệp"), ("chống giả mạo tín hiệu", "Nguyễn Đình Thuận"))), ["thời gian"]))
        run("TC-S5-21", lambda: blocked("TC-S5-21", "Ngày 12/01/2027, ngoài mốc bảo vệ 05–09/01 (C4)",
            body("C4TEST", date="2027-01-12", members=base_m(), sessions=S(("kí số dựa trên cơ sở PKI", "Hoàng Văn Hiệp"))), ["mốc bảo vệ"]))
        run("TC-S5-22", lambda: blocked("TC-S5-22", "GV phản biện trùng GVHD (Trần Vĩnh Đức phản biện đồ án mình hướng dẫn, R5)",
            body("R5TEST", members=base_m(), sessions=S(("kí số dựa trên cơ sở PKI", "Trần Vĩnh Đức"))), ["phản biện"]))
        run("TC-S5-23", lambda: blocked("TC-S5-23", "GVHD (Trần Vĩnh Đức) ngồi hội đồng có đồ án mình hướng dẫn (R6, C5)",
            body("R6TEST", members=M("Trần Vĩnh Đức", "Ngô Thành Trung", "Nguyễn Kiêm Hiếu"), sessions=S(("kí số dựa trên cơ sở PKI", "Hoàng Văn Hiệp"))), ["Trần Vĩnh Đức"]))

        def tc24():
            bc = [p for p in O["projects"] if p.get("theme_id") and "Blockchain" in (p.get("theme_name") or "")]
            dl = [p for p in O["projects"] if "Dữ liệu lớn" in (p.get("theme_name") or "")]
            sess = [{"project_id": p["id"], "reviewer_id": lec("Nguyễn Kiêm Hiếu" if p["advisor_name"] != "Nguyễn Kiêm Hiếu" else "Nguyễn Thị Thu Trang")} for p in (bc + dl)[:11]]
            blocked("TC-S5-24", f"Xếp {len(sess)} đồ án (KHMT) vào một hội đồng 08:00–17:00 (R4, tối đa 10)",
                    body("R4TEST", end="17:00", members=M("Nguyễn Đình Thuận", "Ngô Thành Trung", "Hoàng Văn Hiệp"), sessions=sess), ["10"])
        run("TC-S5-24", tc24)
        run("TC-S5-25", lambda: blocked("TC-S5-25", "Mã ATKGS01 đã có trong đợt (R2)",
            body("ATKGS01", members=base_m(), sessions=S(("kí số dựa trên cơ sở PKI", "Hoàng Văn Hiệp"))), ["ATKGS01"]))

        def tc26():
            b_ = body("R4BTEST", members=base_m(), sessions=[{"project_id": 1, "reviewer_id": lec("Hoàng Văn Hiệp")}])
            blocked("TC-S5-26", "Xếp đồ án đã có lịch ở ATKGS01 (đồ án Quản lý đồ án, R4)", b_, [])
        run("TC-S5-26", tc26)
        run("TC-S5-27", lambda: blocked("TC-S5-27", "Ngày 06/01 08:00–09:00 có Trần Nguyên Ngọc (đang ngồi ATKGS01 cùng giờ) làm Chủ tịch (R8)",
            body("R8TEST", date="2027-01-06", start="08:00", end="09:00", members=M("Trần Nguyên Ngọc", "Ngô Thành Trung", "Nguyễn Kiêm Hiếu"),
                 sessions=S(("kí số dựa trên cơ sở PKI", "Hoàng Văn Hiệp"))), ["Trần Nguyên Ngọc"]))

        # ================= C. Giáo vụ lập hội đồng trên giao diện (KB-S5-01) =================
        pg = login(b, GV)
        go(pg, "councils.html")
        def tc09():
            open_form(pg)
            mn, mx = pg.get_attribute("#cf-date", "min"), pg.get_attribute("#cf-date", "max")
            ok = mn == "2027-01-05" and mx == "2027-01-09" and "Trong mốc bảo vệ 05/01 – 09/01/2027" in modal_text(pg)
            rec("TC-S5-09", ok, f"Form Tạo hội đồng mở; ô ngày chỉ cho chọn {mn} → {mx} (mốc bảo vệ)", [shot(pg, "TC-S5-09", ".modal")])
        run("TC-S5-09", tc09)

        def tc10():
            set_time(pg, "#cf-date", "2027-01-08"); set_time(pg, "#cf-end", "17:00")
            theme_filter(pg, "Blockchain")
            pg.click("[data-pick-all]"); pg.wait_for_timeout(600)
            code, name = pg.input_value("#cf-code"), pg.input_value("#cf-name")
            sess = " ".join(pg.locator("#cf-sessions .session-row").all_inner_texts())
            n = pg.locator("#cf-sessions .session-row").count()
            ok = n == 8 and code.endswith("01") and "Blockchain" in name and "08:00–08:40" in sess and "11:20–12:00" in sess and "13:30–14:10" in sess and "14:10–14:50" in sess
            rec("TC-S5-10", ok, f"Lọc chủ đề Blockchain, Chọn tất cả: {n} đồ án; mã \"{code}\", tên \"{name}\"; giờ 08:00–08:40 … 11:20–12:00, lượt 7 dời qua nghỉ trưa thành 13:30–14:10, lượt 8 14:10–14:50",
                [shot(pg, "TC-S5-10", "#cf-sessions")])
        run("TC-S5-10", tc10)

        def tc11():
            pg.locator(".lpick[data-picker='m:0'] .lpick-input").click(); pg.wait_for_timeout(400)
            dis = pg.locator(".lpick[data-picker='m:0'] .lpick-item.is-disabled").all_inner_texts()
            allit = pg.locator(".lpick[data-picker='m:0'] .lpick-item").count()
            gvhd = [x for x in dis if "GVHD đồ án trong hội đồng" in x]
            names = [x.split("\n")[0] for x in gvhd]
            want = ["Trần Vĩnh Đức", "Trịnh Thành Trung", "Trần Thế Hùng", "Nguyễn Hồng Phương", "Cao Tuấn Dũng", "Nguyễn Thị Thu Trang"]
            ok = allit == 16 and all(any(w in n for n in names) for w in want)
            s1 = shot(pg, "TC-S5-11", ".lpick[data-picker='m:0']")
            rec("TC-S5-11", ok, f"Ô thành viên: {allit} giảng viên kèm bộ môn, số việc, Rảnh/Bận; {len(gvhd)} người mờ \"GVHD đồ án trong hội đồng\": {', '.join(n.replace(' CNBM','') for n in names)}", [s1])
        run("TC-S5-11", tc11)

        def tc12():
            box = pg.locator(".lpick[data-picker='m:0']")
            box.locator(".lpick-input").fill("ngoc"); pg.wait_for_timeout(400)
            items = box.locator(".lpick-item").all_inner_texts()
            s1 = shot(pg, "TC-S5-12", ".lpick[data-picker='m:0']")
            box.locator(".lpick-item:not(.is-disabled)").first.dispatch_event("mousedown"); pg.wait_for_timeout(400)
            val = pg.input_value(".lpick[data-picker='m:0'] .lpick-input")
            st = pg.locator(".lpick[data-picker='m:0'] .lpick-status").inner_text()
            ok = len(items) == 1 and "Trần Nguyên Ngọc" in items[0] and val == "Trần Nguyên Ngọc" and "Rảnh 08:00–17:00" in st
            rec("TC-S5-12", ok, f"Gõ \"ngoc\": còn {len(items)} người ({items[0].splitlines()[0] if items else ''}); chọn làm Chủ tịch, ô ghi \"{st}\"", [s1])
        run("TC-S5-12", tc12)

        def tc13():
            t = suggest(pg)
            vals = [pg.input_value(f".lpick[data-picker='m:{i}'] .lpick-input") for i in range(pg.locator(".lpick[data-picker^='m:']").count())]
            rows = pg.locator("#cf-sessions .session-row").all()
            bad = []
            for r in rows:
                adv = re.search(r"GVHD (.+)$", r.locator(".cell-sub").first.inner_text().strip())
                rv = r.locator(".lpick-input").input_value()
                if not rv or (adv and adv.group(1).strip() == rv):
                    bad.append(rv)
            ok = vals[0] == "Trần Nguyên Ngọc" and all(vals) and len(rows) == 8 and not bad
            rec("TC-S5-13", ok, f"Gợi ý: \"{t}\"; thành viên {vals}; 8 GV phản biện đủ, không ai phản biện đồ án mình hướng dẫn; giữ Chủ tịch Ngọc",
                [(pg.locator("#cf-members").scroll_into_view_if_needed(), shot(pg, "TC-S5-13"))[1]])
        run("TC-S5-13", tc13)

        def tc14():
            no_toast(pg); mbtn(pg, "Lưu nháp"); t = toast_has(pg, "Đã tạo hội đồng"); pg.wait_for_timeout(1000)
            tt = main_text(pg)
            ok = "Đã tạo hội đồng" in t and "(Nháp)" in t and "6" in tt and council_card(pg, "BLOCKCHAIN").count() == 1
            rec("TC-S5-14", ok, f"Lưu nháp: \"{t}\"; hội đồng hiện ở tab Nháp; dòng đồ án chưa có lịch còn 6", [shot(pg, "TC-S5-14")])
        run("TC-S5-14", tc14)

        def tc15():
            nk, nv = notes(KHMT_HEAD), notes(KTMT_HEAD)
            code = next(c["code"] for c in call("/api/councils", tok(GV))[1]["councils"] if c["code"].startswith("BLOCKCHAIN"))
            hit = [n for n in nk if code in n]
            ok = bool(hit) and not any(code in n for n in nv)
            rec("TC-S5-15", ok, f"Chủ nhiệm khoa KHMT nhận thông báo: \"{hit[0] if hit else ''}\"; Chủ nhiệm khoa KTMT không nhận (R11)", [])
        run("TC-S5-15", tc15)

        def tc29():
            no_toast(pg)
            council_card(pg, "BLOCKCHAIN").locator("[data-act^=edit]").click(); pg.locator("#council-form").wait_for(); pg.wait_for_timeout(500)
            v = pg.evaluate("()=>[...document.querySelector('#cf-room').options].find(o=>o.textContent.startsWith('D9-301')).value")
            pg.select_option("#cf-room", v)
            mbtn(pg, "Lưu thay đổi"); t = toast(pg, 12000); pg.wait_for_timeout(800)
            ok = "Đã lưu hội đồng" in t and "D9-301" in council_card(pg, "BLOCKCHAIN").inner_text()
            rec("TC-S5-29", ok, f"Giáo vụ sửa hội đồng Nháp, đổi phòng sang D9-301: \"{t}\"", [shot(pg, "TC-S5-29", "article.council-card:has-text('BLOCKCHAIN')")])
        run("TC-S5-29", tc29)

        def tc16():
            open_form(pg); set_time(pg, "#cf-date", "2027-01-06")
            pg.locator(".lpick[data-picker='m:0'] .lpick-input").click(); pg.wait_for_timeout(400)
            items = pg.locator(".lpick[data-picker='m:0'] .lpick-item").all()
            st = {}
            for it in items:
                tx = it.inner_text()
                for nm in ["Trần Nguyên Ngọc", "Trịnh Thành Trung", "Nguyễn Thị Hoàng Lan"]:
                    if tx.startswith(nm):
                        st[nm] = ("is-disabled" in (it.get_attribute("class") or ""), tx.splitlines()[-1])
            s1 = shot(pg, "TC-S5-16", ".lpick[data-picker='m:0']")
            ok = len(st) == 3 and all(d and "Bận 08:00–11:40 · ATKGS01" in x for d, x in st.values())
            rec("TC-S5-16", ok, "Ngày 06/01/2027: " + "; ".join(f"{k}: {v[1]}{' (không chọn được)' if v[0] else ''}" for k, v in st.items()), [s1])
        run("TC-S5-16", tc16)

        def tc17():
            pg.locator(".modal-header, .modal h2").first.click(); pg.wait_for_timeout(300)
            tick(pg, "kí số dựa trên cơ sở PKI")
            mbtn(pg, "Lưu nháp"); e1 = form_err(pg)
            pg.fill("#cf-code", "THIEU01"); pg.fill("#cf-name", "Hội đồng thiếu người")
            mbtn(pg, "Lưu nháp"); e2 = form_err(pg)
            s1 = shot_err(pg, "TC-S5-17")
            ok = "Nhập mã hội đồng" in e1 and "Chọn đủ giảng viên" in e2
            rec("TC-S5-17", ok, f"Lưu khi trống mã: \"{e1}\"; có mã nhưng chưa chọn giảng viên: \"{e2}\"", [s1])
            close_modals(pg)
        run("TC-S5-17", tc17)

        def tc28():
            close_modals(pg); open_form(pg); set_time(pg, "#cf-date", "2027-01-08")
            tick(pg, "kí số dựa trên cơ sở PKI"); tick(pg, "Dữ liệu lớn") if False else None
            theme_filter(pg, "Dữ liệu lớn"); pg.locator(".project-pick-item input[data-pick]").first.click(); pg.wait_for_timeout(400)
            pg.fill("#cf-code", "LAN01"); pg.fill("#cf-name", "Hội đồng lẫn khoa")
            suggest(pg); mbtn(pg, "Lưu nháp"); e = form_err(pg)
            s1 = shot_err(pg, "TC-S5-28")
            ok = "một khoa" in e
            rec("TC-S5-28", ok, f"Chọn 1 đồ án An toàn không gian số (KTMT) + 1 đồ án Dữ liệu lớn (KHMT), Lưu: \"{e}\" (C10)", [s1])
            close_modals(pg)
        run("TC-S5-28", tc28)

        def tc30():
            c = council_card(pg, "ATKGS01")
            s, d = call(f"/api/councils/{council_id('ATKGS01')}", tok(GV))
            b2 = {"code": "ATKGS01", "name": d["name"], "room_id": d["room_id"], "date": "2027-01-06", "start_time": "08:00", "end_time": "11:40", "slot_minutes": 40,
                  "members": [{"lecturer_id": m["lecturer_id"], "role": m["role"]} for m in d["members"]],
                  "sessions": [{"project_id": x["project_id"], "reviewer_id": x["reviewer_id"]} for x in d["sessions"]]}
            s2, d2 = call(f"/api/councils/{d['id']}", tok(GV), "PUT", b2)
            ok = c.locator("[data-act^=edit]").count() == 0 and 400 <= s2 < 500
            rec("TC-S5-30", ok, f"ATKGS01 đã chốt lịch: không có nút Sửa; API sửa: {s2} \"{det(d2)}\"", [])
        run("TC-S5-30", tc30)
        pg.context.close()

        def tc46():
            s, d = call(f"/api/councils/{council_id('AIOT01')}", tok(GV))
            ss = d["sessions"][0]
            s2, d2 = call("/api/grading", tok("vui.lb"), "PUT", {"project_id": ss["project_id"], "student_id": ss["students"][0]["student_id"], "role": "ADVISOR",
                                                              "score": 8, "comment": "", "submit": True})
            ok = d["status"] == "DRAFT" and 400 <= s2 < 500
            rec("TC-S5-46", ok, f"GVHD Lê Bá Vui chấm điểm hướng dẫn cho {ss['students'][0]['full_name']} khi AIOT01 đang Nháp: {s2} \"{det(d2)}\" (R15)", [])
        run("TC-S5-46", tc46)

        # ================= D. Chủ nhiệm khoa chốt lịch (KB-S5-02) =================
        pg = login(b, KTMT_HEAD)
        def tc31():
            go(pg, "dashboard.html"); t = main_text(pg)
            nv = notes(KTMT_HEAD)
            ok = "Hội đồng chờ bạn chốt lịch" in t and "AIOT01" in t and any("chờ chốt lịch" in n for n in nv)
            rec("TC-S5-31", ok, "Tổng quan Chủ nhiệm khoa KTMT: khối \"Hội đồng chờ bạn chốt lịch\" có AIOT01; có thông báo \"Có hội đồng chờ chốt lịch\"",
                [shot(pg, "TC-S5-31", "section:has-text('Hội đồng chờ bạn chốt lịch')")])
        run("TC-S5-31", tc31)

        def tc32():
            go(pg, "councils.html")
            council_card(pg, "AIOT01").locator("[data-act^=approve]").click(); pg.wait_for_timeout(400)
            mbtn(pg, "Chốt lịch"); t = toast(pg); pg.wait_for_timeout(1000)
            council_tab(pg, "APPROVED")
            c = council_card(pg, "AIOT01")
            ok = "Đã chốt lịch hội đồng AIOT01" in t and c.locator("[data-act^=approve]").count() == 0 and "Lã Thế Vinh" in c.inner_text()
            rec("TC-S5-32", ok, f"Bấm Chốt lịch AIOT01 → xác nhận: \"{t}\"; hội đồng sang Đã chốt lịch, ghi Chốt bởi Lã Thế Vinh", [shot(pg, "TC-S5-32", "article.council-card:has-text('AIOT01')")])
        run("TC-S5-32", tc32)
        pg.context.close()

        pg = login(b, HANG)
        def tc33():
            go(pg, "defense.html"); t = main_text(pg)
            nt = notes(HANG)
            ok = all(x in t for x in ["AIOT01", "08:00–08:40", "D9-301", "Nguyễn Thị Hoàng Lan", "Trần Vĩnh Đức"]) and any("Lịch bảo vệ chính thức" in n for n in nt)
            rec("TC-S5-33", ok, "SV Phạm Thu Hằng: Lịch bảo vệ AIOT01, 07/01/2027 08:00–08:40, D9-301, GV phản biện Nguyễn Thị Hoàng Lan, danh sách thành viên; có thông báo \"Lịch bảo vệ chính thức\"",
                [shot(pg, "TC-S5-33", full=True)])
        run("TC-S5-33", tc33)
        pg.context.close()

        pg = login(b, "duc.tv", "LECTURER")
        def tc34():
            go(pg, "defense.html"); t = main_text(pg)
            ok = "ATKGS01" in t and "AIOT01" in t and "Hướng dẫn" in t and "Phản biện" in t and "Chủ tịch" in t
            rec("TC-S5-34", ok, "Thầy Trần Vĩnh Đức (vai trò Giảng viên): thấy ATKGS01 (Hướng dẫn, Phản biện) và AIOT01 (Chủ tịch)", [shot(pg, "TC-S5-34", full=True)])
        run("TC-S5-34", tc34)
        pg.context.close()

        # ---- Chủ nhiệm khoa KHMT chốt rồi mở lại BLOCKCHAIN01; giáo vụ hủy ----
        pg = login(b, KTMT_HEAD)
        def tc61():
            go(pg, "councils.html"); council_tab(pg, "DRAFT")
            c = council_card(pg, "BLOCKCHAIN")
            n = c.locator("[data-act]").count()
            s, d = call(f"/api/councils/{council_id('BLOCKCHAIN01')}/approve", tok(KTMT_HEAD), "POST")
            ok = n == 0 and s == 403
            rec("TC-S5-61", ok, f"Chủ nhiệm khoa KTMT mở BLOCKCHAIN01 (KHMT): {n} nút thao tác; API chốt: {s} \"{det(d)}\"", [shot(pg, "TC-S5-61", "article.council-card:has-text('BLOCKCHAIN')")])
        run("TC-S5-61", tc61)
        pg.context.close()

        pg = login(b, KHMT_HEAD)
        def tc35():
            go(pg, "councils.html")
            c = council_card(pg, "BLOCKCHAIN")
            c.locator("[data-act^=approve]").click(); pg.wait_for_timeout(400); mbtn(pg, "Chốt lịch"); t1 = toast(pg); pg.wait_for_timeout(800)
            no_toast(pg); council_tab(pg, "APPROVED")
            council_card(pg, "BLOCKCHAIN").locator("[data-act^=reopen]").click(); pg.wait_for_timeout(400); mbtn(pg, "Mở lại"); t2 = toast(pg); pg.wait_for_timeout(800)
            council_tab(pg, "DRAFT")
            s1 = shot(pg, "TC-S5-35", "article.council-card:has-text('BLOCKCHAIN')")
            ok = "Đã chốt lịch" in t1 and "Đã mở lại" in t2 and council_card(pg, "BLOCKCHAIN").count() == 1
            rec("TC-S5-35", ok, f"Chủ nhiệm khoa KHMT: Chốt lịch \"{t1}\", rồi Mở lại \"{t2}\" → hội đồng về Nháp (chưa có phiếu điểm)", [s1])
        run("TC-S5-35", tc35)
        pg.context.close()


        pg = login(b, GV)
        def tc36():
            go(pg, "councils.html"); council_tab(pg, "DRAFT")
            council_card(pg, "BLOCKCHAIN").locator("[data-act^=cancel]").click(); pg.wait_for_timeout(400); mbtn(pg, "Hủy hội đồng"); t = toast(pg); pg.wait_for_timeout(1000)
            council_tab(pg, "CANCELLED"); tt = main_text(pg)
            s1 = shot(pg, "TC-S5-36")
            ok = "Đã hủy hội đồng" in t and "BLOCKCHAIN" in tt and "14" in pg.locator("#props").inner_text()
            rec("TC-S5-36", ok, f"Giáo vụ hủy hội đồng Nháp: \"{t}\"; sang tab Đã hủy; số đồ án chưa có lịch trở lại 14", [s1])
        run("TC-S5-36", tc36)
        pg.context.close()

        def tc54():
            # Hội đồng KTMT: thầy Hiệp là thành viên và phản biện đồ án PKI; thầy Thuận phản biện đồ án GNSS
            b_ = body("DINHVI01", date="2027-01-09", members=M("Nguyễn Đình Thuận", "Hoàng Văn Hiệp", "Ngô Thành Trung"),
                      sessions=S(("kí số dựa trên cơ sở PKI", "Hoàng Văn Hiệp"), ("chống giả mạo tín hiệu", "Nguyễn Đình Thuận")))
            s, d = create_api(b_)
            cid = d["id"] if s == 201 else None
            s2, _ = call(f"/api/councils/{cid}/approve", tok(KTMT_HEAD), "POST")
            g = login(b, "hiep.hv"); go(g, "grading.html")
            g.click("#tab-COUNCIL"); g.wait_for_timeout(400); tc_ = g.locator("#panel").inner_text(); s1 = shot(g, "TC-S5-54", "#panel")
            g.click("#tab-REVIEWER"); g.wait_for_timeout(400); tr_ = g.locator("#panel").inner_text(); g.context.close()
            kiet = prj("kí số dựa trên cơ sở PKI")
            s3, d3 = call("/api/grading", tok("hiep.hv"), "PUT", {"project_id": kiet["id"], "student_id": kiet["students"][0]["id"] if "id" in kiet["students"][0] else kiet["students"][0]["student_id"],
                                                                "role": "COUNCIL", "score": 8, "comment": "", "submit": True})
            ok = s == 201 and s2 == 200 and "Vũ Hoàng Phúc" in tc_ and "Ngô Tuấn Kiệt" not in tc_ and "Ngô Tuấn Kiệt" in tr_ and 400 <= s3 < 500
            rec("TC-S5-54", ok, f"Tạo DINHVI01 ({s}) và chốt ({s2}); thầy Hiệp (thành viên, phản biện đồ án PKI): tab Điểm bảo vệ chỉ có Vũ Hoàng Phúc, không có Ngô Tuấn Kiệt; tab Điểm phản biện có Ngô Tuấn Kiệt; API chấm điểm bảo vệ cho Kiệt: {s3} \"{det(d3)}\" (R16)", [s1])
        run("TC-S5-54", tc54)

        def tc37():
            cid = council_id("ATKGS01")
            s, d = call(f"/api/councils/{cid}/cancel", tok(GV), "POST")
            ok = 400 <= s < 500 and "chấm điểm" in det(d).lower()
            rec("TC-S5-37", ok, f"Giáo vụ hủy ATKGS01 (đã có phiếu điểm): {s} \"{det(d)}\" (R10, Q18)", [])
        run("TC-S5-37", tc37)

        def tc38():
            cid = council_id("AIOT01")
            r = [call(f"/api/councils/{cid}/{a}", tok("duc.tv"), "POST")[0] for a in ("reopen", "unlock")]
            r2 = call(f"/api/councils/{cid}/reopen", tok(KHMT_HEAD), "POST")
            ok = all(x == 403 for x in r) and r2[0] == 403
            rec("TC-S5-38", ok, f"CNBM Trần Vĩnh Đức gọi API mở lại / mở khóa điểm AIOT01: {r}; Chủ nhiệm khoa KHMT mở lại AIOT01 (KTMT): {r2[0]} \"{det(r2[1])}\" (BUG-S5-02 đã sửa)", [])
        run("TC-S5-38", tc38)

        # ================= E. Chấm điểm (KB-S5-03) =================
        pg = login(b, "ngoc.tn", "LECTURER")
        def tc42():
            go(pg, "grading.html")
            pg.locator("[data-scores]").first.click(); pg.locator(".modal").wait_for(); pg.wait_for_timeout(600)
            t = modal_text(pg)
            ok = "Còn 1 sinh viên chưa đủ 3 đầu điểm" in t and pg.locator(".modal-footer button", has_text="Chốt điểm").count() == 0
            rec("TC-S5-42", ok, "Chủ tịch Trần Nguyên Ngọc mở Bảng điểm ATKGS01: \"Còn 1 sinh viên chưa đủ 3 đầu điểm\", không có nút Chốt điểm", [shot(pg, "TC-S5-42", ".modal")])
            close_modals(pg)
        run("TC-S5-42", tc42)
        def tc43():
            s, d = call(f"/api/councils/{council_id('ATKGS01')}/finalize", tok("ngoc.tn"), "POST")
            s2, d2 = call(f"/api/councils/{council_id('ATKGS01')}/finalize", tok("lan.nth"), "POST")
            ok = 400 <= s < 500 and s2 == 403
            rec("TC-S5-43", ok, f"Chủ tịch gọi chốt điểm khi còn thiếu: {s} \"{det(d)}\"; Ủy viên Lan gọi chốt điểm: {s2} \"{det(d2)}\" (R19)", [])
        run("TC-S5-43", tc43)
        pg.context.close()

        pg = login(b, "lan.nth")
        def row_btn(p, student):
            return p.locator("#panel tr", has_text=student).locator("button[data-grade]")
        def tc39():
            go(pg, "grading.html"); first = pg.locator("[role=tab][aria-selected=true]").inner_text().split("\n")[0]
            pg.click("#tab-COUNCIL"); pg.wait_for_timeout(400)
            ok = "1/5" in pg.locator("#tab-COUNCIL").inner_text() and "Chưa chấm" in pg.locator("#panel tr", has_text="Lê Minh Châu").inner_text()
            rec("TC-S5-39", ok, f"Cô Lan mở Chấm điểm (tab mở sẵn: {first}); tab Điểm bảo vệ 1/5 chưa gửi; Lê Minh Châu \"Chưa chấm\", có nút Chấm", [shot(pg, "TC-S5-39")])
        run("TC-S5-39", tc39)
        def tc40():
            row_btn(pg, "Lê Minh Châu").click(); pg.locator("#grade-form").wait_for(); pg.fill("#g-score", "11")
            mbtn(pg, "Gửi điểm"); e = form_err(pg)
            s1 = shot(pg, "TC-S5-40", ".modal")
            cid = council_id("ATKGS01")
            sc = call(f"/api/councils/{cid}/scores", tok("ngoc.tn"))[1]
            row = next(r for r in sc["rows"] if r["student_name"] == "Lê Minh Châu")
            s2, d2 = call("/api/grading", tok("lan.nth"), "PUT", {"project_id": row["project_id"], "student_id": row["student_id"], "role": "COUNCIL", "score": 11, "comment": "", "submit": True})
            ok = "Nhập điểm từ 0 đến 10" in e and s2 == 422
            rec("TC-S5-40", ok, f"Nhập điểm 11, Gửi điểm: \"{e}\"; gọi API với điểm 11: {s2} (C8)", [s1])
        run("TC-S5-40", tc40)
        def tc41():
            pg.fill("#g-score", "7.6"); pg.fill("#g-comment", "Trình bày rõ, demo ổn")
            mbtn(pg, "Lưu nháp"); t1 = toast(pg); pg.wait_for_timeout(800)
            sc = call(f"/api/councils/{council_id('ATKGS01')}/scores", tok("ngoc.tn"))[1]
            missing_draft = sc["missing"]
            no_toast(pg)
            row_btn(pg, "Lê Minh Châu").click(); pg.locator("#grade-form").wait_for(); pg.wait_for_timeout(300)
            mbtn(pg, "Gửi điểm"); t2 = toast(pg); pg.wait_for_timeout(800)
            st = pg.locator("#panel tr", has_text="Lê Minh Châu").inner_text()
            ok = "Đã lưu nháp" in t1 and missing_draft == 1 and "Đã gửi điểm cho Lê Minh Châu" in t2 and "Đã gửi" in st
            rec("TC-S5-41", ok, f"Lưu nháp 7.6: \"{t1}\" (bảng điểm vẫn thiếu {missing_draft} SV vì nháp không tính); bấm Chấm → Gửi điểm: \"{t2}\"",
                [shot(pg, "TC-S5-41", "#panel")])
        run("TC-S5-41", tc41)
        pg.context.close()

        pg = login(b, "duc.tv", "LECTURER")
        def tc44():
            go(pg, "grading.html")
            pg.click("#tab-REVIEWER"); pg.wait_for_timeout(400); sel = "true"
            before = pg.locator("#panel tr", has_text="Lê Minh Châu").inner_text()
            pg.locator("#panel tr", has_text="Lê Minh Châu").locator("button[data-grade]").click(); pg.locator("#grade-form").wait_for()
            mbtn(pg, "Gửi điểm"); t = toast(pg); pg.wait_for_timeout(800)
            after = pg.locator("#panel tr", has_text="Lê Minh Châu").inner_text()
            ok = sel == "true" and "Nháp" in before and "Đã gửi" in after
            rec("TC-S5-44", ok, f"Thầy Trần Vĩnh Đức, tab Điểm phản biện: phiếu Lê Minh Châu đang Nháp → Chấm → Gửi điểm: \"{t}\"; trạng thái Đã gửi", [shot(pg, "TC-S5-44", "#panel")])
        run("TC-S5-44", tc44)
        def tc45():
            sc = call(f"/api/councils/{council_id('ATKGS01')}/scores", tok("ngoc.tn"))[1]
            row = next(r for r in sc["rows"] if r["student_name"] == "Lê Minh Châu")
            s, d = call("/api/grading", tok("duc.tv"), "PUT", {"project_id": row["project_id"], "student_id": row["student_id"], "role": "ADVISOR", "score": 8, "comment": "", "submit": True})
            s2, d2 = call("/api/grading", tok("lan.nth"), "PUT", {"project_id": row["project_id"], "student_id": row["student_id"], "role": "REVIEWER", "score": 8, "comment": "", "submit": True})
            ok = 400 <= s < 500 and 400 <= s2 < 500
            rec("TC-S5-45", ok, f"Thầy Đức (không phải GVHD) chấm điểm hướng dẫn cho Châu: {s} \"{det(d)}\"; cô Lan (không phải phản biện) chấm điểm phản biện: {s2} \"{det(d2)}\" (R15)", [])
        run("TC-S5-45", tc45)
        pg.context.close()

        pg = login(b, "ngoc.tn", "LECTURER")
        def tc57():
            go(pg, "dashboard.html"); t = main_text(pg)
            ok = "Chủ tịch hội đồng" in t and "ATKGS01" in t
            rec("TC-S5-57", ok, "Tổng quan thầy Ngọc (Giảng viên) có mục Chủ tịch hội đồng: ATKGS01 chờ chốt điểm", [shot(pg, "TC-S5-57", "section:has-text('Bảo vệ đồ án')")])
        run("TC-S5-57", tc57)
        def tc47():
            go(pg, "grading.html")
            pg.locator("[data-scores]").first.click(); pg.locator(".modal").wait_for(); pg.wait_for_timeout(600)
            mbtn(pg, "Chốt điểm"); pg.wait_for_timeout(400)
            pg.locator(".modal").last.locator(".modal-footer button", has_text="Chốt điểm").click()
            t = toast(pg); pg.wait_for_timeout(1000)
            mt = modal_text(pg)
            sc = call(f"/api/councils/{council_id('ATKGS01')}/scores", tok("ngoc.tn"))[1]
            calc_ok = all(r["final_score"] is not None and abs(r["final_score"] - round((r["advisor"]["score"] + r["reviewer"]["score"] + r["council_score"]) / 3 + 1e-9, 1)) < 0.051 for r in sc["rows"])
            finals = {r["student_name"]: r["final_score"] for r in sc["rows"]}
            ok = "Đã chốt điểm hội đồng ATKGS01" in t and "Điểm đã chốt" in mt and calc_ok and len(finals) == 5
            rec("TC-S5-47", ok, f"Chủ tịch bấm Chốt điểm → xác nhận: \"{t}\"; điểm đồ án 5 SV: {finals}; đúng công thức (HD + PB + BV)/3 làm tròn 1 chữ số",
                [shot(pg, "TC-S5-47", ".modal")])
            close_modals(pg)
        run("TC-S5-47", tc47)
        pg.context.close()

        pg = login(b, CHAU)
        def tc48():
            go(pg, "defense.html"); t = main_text(pg)
            nt = notes(CHAU)
            ok = "Điểm đồ án tốt nghiệp" in t and "Điểm hướng dẫn" in t and "Điểm phản biện" in t and "Điểm bảo vệ" in t and any("điểm đồ án" in n.lower() for n in nt)
            m = re.search(r"Điểm đồ án tốt nghiệp\s*([\d.]+)", t)
            rec("TC-S5-48", ok, f"SV Lê Minh Châu: hiện 3 đầu điểm và Điểm đồ án tốt nghiệp {m.group(1) if m else '?'}; có thông báo \"Đã có điểm đồ án tốt nghiệp\"",
                [shot(pg, "TC-S5-48", full=True)])
        run("TC-S5-48", tc48)
        def tc58():
            go(pg, "dashboard.html"); t = main_text(pg)
            ok = "Bảo vệ đồ án" in t and "ATKGS01" in t and re.search(r"Điểm đồ án", t) is not None
            rec("TC-S5-58", ok, "Tổng quan SV Lê Minh Châu: khối Bảo vệ đồ án có lịch, hội đồng ATKGS01 và Điểm đồ án sau khi chốt", [shot(pg, "TC-S5-58", "section:has-text('Bảo vệ đồ án')")])
        run("TC-S5-58", tc58)
        pg.context.close()

        pg = login(b, "lan.nth")
        def tc49():
            go(pg, "grading.html"); pg.click("#tab-COUNCIL"); pg.wait_for_timeout(400)
            t = pg.locator("#panel").inner_text()
            sc = call(f"/api/councils/{council_id('ATKGS01')}/scores", tok("ngoc.tn"))[1]
            row = next(r for r in sc["rows"] if r["student_name"] == "Lê Minh Châu")
            s, d = call("/api/grading", tok("lan.nth"), "PUT", {"project_id": row["project_id"], "student_id": row["student_id"], "role": "COUNCIL", "score": 9, "comment": "", "submit": True})
            ok = "Đã chốt" in t and pg.locator("#panel button[data-grade]").count() == 0 and 400 <= s < 500
            rec("TC-S5-49", ok, f"Sau khi chốt điểm: phiếu của cô Lan ghi \"Đã chốt\", không còn nút Sửa; gọi API sửa điểm: {s} \"{det(d)}\"", [shot(pg, "TC-S5-49", "#panel")])
        run("TC-S5-49", tc49)
        pg.context.close()

        pg = login(b, "trung.tt")
        def tc62():
            go(pg, "grading.html"); pg.click("#tab-COUNCIL"); pg.wait_for_timeout(400)
            rows = pg.locator("#panel tbody tr").all_inner_texts()
            ok = len(rows) == 5 and all("Đã chốt" in r for r in rows) and pg.locator("#panel button[data-grade]").count() == 0
            rec("TC-S5-62", ok, f"Thư ký Trịnh Thành Trung mở Chấm điểm sau khi ATKGS01 chốt điểm: {len(rows)} phiếu điểm bảo vệ đều \"Đã chốt\", không có nút Sửa (C7)", [shot(pg, "TC-S5-62", "#panel")])
        run("TC-S5-62", tc62)
        pg.context.close()

        def tc50():
            s, d = call(f"/api/councils/{council_id('ATKGS01')}", tok(GV))
            st = d["status"]
            s2, p = call("/api/projects/1", tok("thanh.nt"))
            ps = p.get("status") if isinstance(p, dict) else None
            ok = st == "COMPLETED" and ps == "DEFENDED"
            rec("TC-S5-50", ok, f"Sau khi chốt điểm: hội đồng ATKGS01 = {st} (Đã chốt điểm), đồ án Quản lý đồ án = {ps} (Đã bảo vệ) (R19)", [])
        run("TC-S5-50", tc50)

        pg = login(b, KTMT_HEAD)
        def tc51():
            go(pg, "councils.html"); council_tab(pg, "COMPLETED")
            c = council_card(pg, "ATKGS01")
            c.locator("[data-act^=scores]").click(); pg.locator(".modal").wait_for(); pg.wait_for_timeout(600)
            has_btn = pg.locator(".modal-footer button", has_text="Mở khóa điểm").count()
            s1 = shot(pg, "TC-S5-51", ".modal"); close_modals(pg)
            s, d = call(f"/api/councils/{council_id('ATKGS01')}/unlock", tok(KTMT_HEAD), "POST")
            ok = has_btn == 1 and s == 200
            rec("TC-S5-51", ok, f"Chủ nhiệm khoa KTMT mở Bảng điểm ATKGS01: nút Mở khóa điểm {'có' if has_btn else 'KHÔNG có'}; API mở khóa: {s} \"{det(d) if s != 200 else 'OK'}\" (KB-S5-04 bước 1)", [s1])
        run("TC-S5-51", tc51)
        pg.context.close()

        # ================= F. Chủ đề đề tài, Tổng quan, lỗi phân quyền đã sửa =================
        pg = login(b, "duc.nm224012")
        def tc52():
            s, th = call("/api/topics/themes", tok("duc.nm224012"))
            go(pg, "topics.html")
            pg.click("[data-add]"); pg.wait_for_timeout(300)
            pg.locator("[role=menu] >> text=Blockchain và ứng dụng").first.click(); pg.wait_for_timeout(700)
            cards = pg.locator("main article").all_inner_texts()
            tags = [c for c in cards if "Blockchain" in c]
            ok = s == 200 and len(th) == 10 and cards and len(tags) == len(cards)
            rec("TC-S5-52", ok, f"API danh mục chủ đề: {len(th)} chủ đề; SV lọc Danh sách đề tài theo chủ đề Blockchain: {len(cards)} đề tài, {len(tags)} gắn nhãn Blockchain", [shot(pg, "TC-S5-52")])
        run("TC-S5-52", tc52)
        pg.context.close()

        pg = login(b, GV)
        def tc55():
            go(pg, "dashboard.html"); t = main_text(pg)
            ok = "Bảo vệ đồ án" in t and "đồ án đủ điều kiện chưa có lịch" in t and "Hội đồng nháp" in t
            rec("TC-S5-55", ok, "Tổng quan Giáo vụ: khối Bảo vệ đồ án có số đồ án chưa có lịch, hội đồng nháp, hội đồng đang chấm", [shot(pg, "TC-S5-55", "section:has-text('Bảo vệ đồ án')")])
        run("TC-S5-55", tc55)
        pg.context.close()

        pg = login(b, "lan.nth")
        def tc56():
            go(pg, "dashboard.html"); t = main_text(pg)
            ok = "Bảo vệ đồ án" in t and "Lịch bảo vệ sắp tới" in t and ("Phiếu điểm chưa gửi" in t)
            rec("TC-S5-56", ok, "Tổng quan cô Lan: khối Bảo vệ đồ án có Phiếu điểm chưa gửi, Lịch bảo vệ sắp tới (AIOT01 – phản biện)", [shot(pg, "TC-S5-56", "section:has-text('Bảo vệ đồ án')")])
        run("TC-S5-56", tc56)
        pg.context.close()

        def tc59():
            s, cur = call("/api/semesters/current", tok("lan.nth"))
            sid = cur["id"] if isinstance(cur, dict) and "id" in cur else cur.get("semester", {}).get("id")
            s1, d1 = call(f"/api/semesters/{sid}/topics?include_unapproved=true", tok("lan.nth"))
            items = d1 if isinstance(d1, list) else d1.get("items", d1.get("topics", []))
            leak = [t for t in items if t["status"] != "APPROVED" and t.get("lecturer_name") != "Nguyễn Thị Hoàng Lan" and t.get("lecturer_id") != lec("Nguyễn Thị Hoàng Lan")]
            s2, d2 = call(f"/api/semesters/{sid}/topics?include_unapproved=true", tok(GV))
            items2 = d2 if isinstance(d2, list) else d2.get("items", d2.get("topics", []))
            n_un = len([t for t in items2 if t["status"] != "APPROVED"])
            ok = s1 == 200 and not leak and n_un > 0
            rec("TC-S5-59", ok, f"GV Lan xem đề tài học kỳ kèm chưa duyệt: {len(items)} đề tài, {len(leak)} đề tài chưa duyệt của người khác; Giáo vụ thấy {n_un} đề tài chưa duyệt (BUG-S2-04 đã sửa)", [])
        run("TC-S5-59", tc59)

        def tc60():
            s, d = call(f"/api/meeting-slots?lecturer_id={lec('Nguyễn Tiến Thành')}", tok("ngoc.tn"))
            s2, d2 = call(f"/api/meeting-slots?lecturer_id={lec('Nguyễn Thị Hoàng Lan')}", tok("ngoc.tn"))
            ok = s == 403 and s2 == 200
            rec("TC-S5-60", ok, f"CNBM Hệ thống nhúng (thầy Ngọc) xem lịch họp thầy Thành (bộ môn An ninh mạng): {s} \"{det(d)}\"; xem lịch cô Lan (cùng bộ môn): {s2} (BUG-S4-03 đã sửa)", [])
        run("TC-S5-60", tc60)

        # ---- Chủ đề bắt buộc khi đề xuất (mở mốc đề xuất từ hôm nay) ----
        def tc53():
            s, sem = call("/api/semesters/current", tok(GV))
            sid = sem["id"]
            s, sem = call(f"/api/semesters/{sid}", tok(GV))
            per = sem["periods"][0]
            ms = []
            for m in per["milestones"]:
                st, en = m["start_at"], m["end_at"]
                if m["type"] == "TOPIC_PROPOSAL": st, en = f"{(TODAY - datetime.timedelta(days=1)).isoformat()}T00:00:00", f"{TODAY.isoformat()}T23:59:00"
                if m["type"] == "TOPIC_REGISTRATION": st = f"{(TODAY + datetime.timedelta(days=1)).isoformat()}T00:00:00"
                ms.append({"type": m["type"], "name": m["name"], "start_at": st, "end_at": en})
            su, du = call(f"/api/periods/{per['id']}", tok(GV), "PUT", {"name": per["name"], "description": per.get("description"), "milestones": ms})
            g = login(b, "lan.nth"); go(g, "my-topics.html")
            g.click("#create-btn"); g.locator("#f-title").wait_for(); g.wait_for_timeout(300)
            g.fill("#f-title", "Phát hiện xâm nhập mạng bằng học sâu")
            g.fill("#f-desc", "Xây dựng mô hình học sâu phát hiện tấn công mạng từ dữ liệu luồng NetFlow thực tế.")
            g.locator(".modal-footer button").last.click(); e = form_err(g)
            s1 = shot(g, "TC-S5-53", ".modal"); g.context.close()
            s2, d2 = call("/api/topics", tok("lan.nth"), "POST", {"title": "Đề tài thử không có chủ đề qua API", "description": "Mô tả đủ dài để qua kiểm tra độ dài tối thiểu của hệ thống.", "max_students": 2})
            ok = su == 200 and "Chọn chủ đề của đề tài" in e
            rec("TC-S5-53", ok, f"Mở mốc đề xuất (PUT đợt: {su}); GV đề xuất đề tài bỏ trống Chủ đề: \"{e}\" (C9). Ghi nhận thêm: gọi thẳng API không có chủ đề: {s2}"
                + (" — máy chủ vẫn nhận" if s2 == 201 else f" \"{det(d2)}\""), [s1])
        run("TC-S5-53", tc53)

        b.close()


if __name__ == "__main__":
    main()
    ok = sum(1 for v in R.values() if v["status"] == "Đạt")
    print(f"\nTONG: {ok} / {len(R)}")
