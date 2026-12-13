"""Test case bổ sung Sprint 4 (TC-S4-46 → 58). Chạy trên DB vừa reset."""
import json, sys, shutil, datetime, traceback, re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import run_s4 as H
from run_s4 import (login, go, shot, toast, mbtn, errors, menu, close_modals, no_toast, pick, ms_section,
                    main_text, D, TODAY, SV, PDF, FILES, sync_playwright)
from api import call, login as api_login

HERE = Path(__file__).parent
R = {}
DOCX = FILES / "bao_cao_tuan11.docx"
shutil.copy(HERE.resolve().parents[2] / "backend" / "uploads" / "demo" / "bao_cao_tuan8_v2.docx", DOCX)
TOK = {}
def tok(w):
    if w not in TOK: TOK[w] = api_login(w)
    return TOK[w]
def det(d): return d.get("detail") if isinstance(d, dict) else d


def rec(tc, ok, actual, shots):
    R[tc] = {"status": "Đạt" if ok else "Không đạt", "actual": actual, "shots": shots}
    print(f"[{R[tc]['status']}] {tc}: {actual}", flush=True)
    json.dump(R, open(HERE / "results_b.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def run(tc, fn):
    try: fn()
    except Exception as e:
        traceback.print_exc(); rec(tc, False, f"Lỗi khi chạy: {e}"[:300], [])


def bell(pg):
    go(pg, "dashboard.html"); pg.click(".notif-button"); pg.wait_for_timeout(600)
    return pg.locator(".notif-panel").inner_text()


def week_of(pg, day):
    go(pg, "meetings.html")
    mon = TODAY - datetime.timedelta(days=TODAY.weekday())
    for _ in range((day - mon).days // 7):
        pg.click("#next-week"); pg.wait_for_timeout(500)


def slot_btn(pg, day, hm):
    return pg.locator(f"section.day[aria-label*='{day.strftime('%d/%m/%Y')}'] button.slot",
                      has_text=re.compile(rf"^\s*{hm}\s*–")).first


def tasks_of(pid, who):
    s, d = call(f"/api/projects/{pid}/tasks", tok(who)); return d


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        DUC, TRANG, MANH = "duc.nm224012" + SV, "trang.tt224157" + SV, "manh.nd224810" + SV

        # ---------- Task ----------
        s, d = call("/api/projects/1/tasks", tok("thanh.nt"), "POST",
                    {"title": "Viết chương 2: Cơ sở lý thuyết", "priority": "MEDIUM", "milestone_id": 3,
                     "deadline": f"{D(6).isoformat()}T23:00:00", "assignee_id": 9})
        trang_task = d["id"] if isinstance(d, dict) else None

        pg = login(b, DUC)
        def tc46():
            go(pg, "progress.html")
            row = pg.locator("li.task-row", has_text="Viết chương 2")
            no_select = row.locator("select").count() == 0
            s, d = call(f"/api/tasks/{trang_task}/status", tok(DUC), "PATCH", {"status": "IN_PROGRESS"})
            ok = row.count() == 1 and no_select and s == 403
            rec("TC-S4-46", ok, f"Task giao Trần Thu Trang: Đức không có ô đổi trạng thái; API đổi trạng thái: {s} \"{det(d)}\"",
                [shot(pg, "TC-S4-46", "li.task-row:has-text('Viết chương 2')")])
        run("TC-S4-46", tc46)

        def tc47():
            sel = lambda: pg.locator("li.task-row", has_text="Viết chương 4").locator("select[data-status]")
            sel().select_option("IN_PROGRESS"); t1 = toast(pg); pg.wait_for_timeout(800); no_toast(pg)
            sel().select_option("TODO"); t2 = toast(pg); pg.wait_for_timeout(800)
            v = sel().input_value()
            ok = v == "TODO" and "Chưa làm" in t2
            rec("TC-S4-47", ok, f"\"{t1}\" rồi lùi lại: \"{t2}\"; task về Chưa làm", [shot(pg, "TC-S4-47", "li.task-row:has-text('Viết chương 4')")])
        run("TC-S4-47", tc47)
        pg.context.close()

        pg = login(b, "thanh.nt")
        def tc48():
            go(pg, "progress.html")
            pg.locator("li.task-row", has_text="Chuẩn bị slide bảo vệ").locator("[data-edit-task]").click(); pg.wait_for_timeout(400)
            pg.fill("#tk-title", "Chuẩn bị slide bảo vệ (tối đa 15 slide)")
            pg.select_option("#tk-priority", "HIGH")
            pg.fill("#tk-deadline", f"{D(8).isoformat()}T21:00")
            pg.locator(".modal-footer button").last.click(); t = toast(pg); pg.wait_for_timeout(800)
            row = pg.locator("li.task-row", has_text="Chuẩn bị slide bảo vệ (tối đa 15 slide)")
            txt = row.inner_text() if row.count() else ""
            ok = row.count() == 1 and "Ưu tiên cao" in txt and D(8).strftime("%d/%m/%Y") in txt
            rec("TC-S4-48", ok, f"Sửa task: \"{t}\"; đổi tiêu đề, ưu tiên cao, hạn {D(8).strftime('%d/%m/%Y')} 21:00", [shot(pg, "TC-S4-48", "li.task-row:has-text('Chuẩn bị slide bảo vệ')")])
        run("TC-S4-48", tc48)

        def tc49():
            no_toast(pg)
            pg.locator("li.task-row", has_text="Viết chương 2").locator("[data-delete-task]").click(); pg.wait_for_timeout(300)
            s1 = shot(pg, "TC-S4-49", ".modal")
            mbtn(pg, "Xoá task"); t = toast(pg); pg.wait_for_timeout(800)
            ok = "Đã xoá task" in t and pg.locator("li.task-row", has_text="Viết chương 2").count() == 0
            rec("TC-S4-49", ok, f"Hỏi xác nhận; \"{t}\"; task biến khỏi danh sách", [s1])
        run("TC-S4-49", tc49)
        pg.context.close()

        # ---------- Thông báo ----------
        pg = login(b, DUC)
        def tc50():
            go(pg, "reports.html")
            ms_section(pg, "Báo cáo tháng 12").locator("button[data-submit]").click(); pg.wait_for_timeout(400)
            pg.fill("#rp-title", "Báo cáo tháng 12")
            pg.fill("#rp-link", "https://github.com/example-team/thesis-system/pull/20"); pg.click("#rp-link-add")
            pg.locator(".modal-footer button").last.click(); toast(pg, 10000)
            week_of(pg, D(2)); slot_btn(pg, D(2), "14:00").click(); pg.wait_for_timeout(300)
            mbtn(pg, "Đặt slot này"); toast(pg)
            g = login(b, "thanh.nt"); panel = bell(g); s1 = shot(g, "TC-S4-50")
            m = login(b, TRANG); pm = bell(m); s2 = shot(m, "TC-S4-50b"); m.context.close(); g.context.close()
            ok = "nộp báo cáo" in panel.lower() and "đặt lịch" in panel.lower() and "đặt lịch" in pm.lower()
            rec("TC-S4-50", ok, "SV nộp báo cáo, đặt lịch → GVHD có thông báo nộp báo cáo và đặt lịch; bạn cùng nhóm có thông báo nhóm đã đặt lịch", [s1, s2])
        run("TC-S4-50", tc50)
        pg.context.close()

        pg = login(b, "thanh.nt")
        def tc51():
            go(pg, "reports.html")
            ms_section(pg, "Báo cáo tháng 12").locator("button[data-review]").click(); pg.wait_for_timeout(400)
            pg.check("input[name=decision][value=REVISION_REQUESTED]")
            pg.fill("#rv-feedback", "Bổ sung ảnh chụp màn hình chức năng phân công")
            pg.locator(".modal-footer button").last.click(); toast(pg)
            week_of(pg, D(2)); slot_btn(pg, D(2), "14:00").click(); pg.wait_for_timeout(300)
            mbtn(pg, "Huỷ lịch"); pg.wait_for_timeout(300); mbtn(pg, "Huỷ lịch"); toast(pg)
            outs = []
            for who, nm in ((DUC, "TC-S4-51"), (TRANG, "TC-S4-51b")):
                m = login(b, who); t = bell(m); outs.append((t, shot(m, nm))); m.context.close()
            ok = all(("chỉnh sửa" in t.lower() or "yêu cầu sửa" in t.lower() or "duyệt" in t.lower() or "xem xét" in t.lower()) and ("huỷ" in t.lower() or "hủy" in t.lower()) for t, _ in outs)
            rec("TC-S4-51", ok, "GV yêu cầu sửa báo cáo, huỷ lịch đã đặt → cả Đức và Trang có thông báo báo cáo được xem xét và lịch họp bị huỷ", [x[1] for x in outs])
        run("TC-S4-51", tc51)

        # ---------- Lịch họp ----------
        def tc52():
            go(pg, "meetings.html"); no_toast(pg)
            pg.click("#open-slots"); pg.wait_for_timeout(400)
            pg.fill("#sl-date", D(5).isoformat()); pg.fill("#sl-start", "14:00"); pg.fill("#sl-end", "15:00")
            pg.check("input[name=mode][value=OFFLINE]"); pg.wait_for_timeout(200)
            pick(pg, "#sl-room", "D9-301"); pg.wait_for_timeout(300)
            s1 = shot(pg, "TC-S4-52a", ".modal")
            mbtn(pg, "Mở khung giờ"); t = toast(pg); pg.wait_for_timeout(800)
            week_of(pg, D(5)); a = slot_btn(pg, D(5), "14:00").inner_text(); c = slot_btn(pg, D(5), "14:30").inner_text()
            ok = "D9-301" in a and "D9-301" in c
            rec("TC-S4-52", ok, f"Trực tiếp, phòng D9-301, 14:00–15:00: \"{t}\"; 2 slot ghi D9-301", [s1, shot(pg, "TC-S4-52b")])
        run("TC-S4-52", tc52)

        def tc53():
            go(pg, "meetings.html"); no_toast(pg)
            pg.click("#open-slots"); pg.wait_for_timeout(400)
            mn = pg.get_attribute("#sl-date", "min")
            # Giờ đã qua trong hôm nay
            _h = datetime.datetime.now().hour
            _st, _en = ("07:00", "08:00") if _h >= 9 else ("00:00", "00:30")
            pg.fill("#sl-date", TODAY.isoformat()); pg.fill("#sl-start", _st); pg.fill("#sl-end", _en)
            pg.fill("#sl-link", "https://meet.google.com/thanh-s4-test"); pg.wait_for_timeout(300)
            prev = " ".join(pg.locator("#sl-preview").inner_text().split())
            s1 = shot(pg, "TC-S4-53", ".modal"); close_modals(pg)
            y = D(-1).isoformat()
            s, d = call("/api/meeting-slots", tok("thanh.nt"), "POST",
                        {"date": y, "start_time": "09:00", "end_time": "10:00", "mode": "ONLINE", "meeting_link": "https://meet.google.com/x"})
            made = len(d.get("created", [])) if isinstance(d, dict) else -1
            ok = mn == TODAY.isoformat() and "đã qua" in prev and (s >= 400 or made == 0)
            rec("TC-S4-53", ok, f"Ô ngày không cho chọn trước {TODAY.strftime('%d/%m')}; giờ đã qua hôm nay ghi \"đã qua\" ({prev[:80]}); API mở slot hôm qua: {s}, tạo {made} slot", [s1])
        run("TC-S4-53", tc53)
        pg.context.close()

        def tc54():
            # Nhóm 2 đã đặt slot của thầy Vui; GV sửa slot qua API → SV nhận thông báo
            s, d = call("/api/meeting-slots", tok("vui.lb"))
            sl = d if isinstance(d, list) else d.get("slots", [])
            bk = next(x for x in sl if x["status"] == "BOOKED" and x["start_at"] > datetime.datetime.now().isoformat())
            s2, d2 = call(f"/api/meeting-slots/{bk['id']}", tok("vui.lb"), "PUT",
                          {"start_at": bk["start_at"], "end_at": bk["end_at"], "mode": "ONLINE",
                           "meeting_link": "https://meet.google.com/vui-doi-link", "agenda": "Rà kết quả huấn luyện (đổi link)"})
            m = login(b, MANH); t = bell(m); s1 = shot(m, "TC-S4-54"); m.context.close()
            ok = s2 == 200 and ("lịch họp" in t.lower() and ("cập nhật" in t.lower() or "thay đổi" in t.lower()))
            rec("TC-S4-54", ok, f"GV sửa link slot đã đặt (API PUT, giao diện chưa có nút sửa): {s2}; SV nhóm 2 có thông báo lịch họp được cập nhật", [s1])
        run("TC-S4-54", tc54)

        # ---------- Báo cáo ----------
        pg = login(b, MANH)
        def tc55():
            go(pg, "reports.html")
            ms_section(pg, "Tuần 11").locator("button[data-submit]").click(); pg.wait_for_timeout(400)
            pg.fill("#rp-title", "Báo cáo tuần 11: huấn luyện mô hình")
            pg.set_input_files("#rp-files", [str(DOCX), str(PDF)]); pg.wait_for_timeout(400)
            pg.fill("#rp-link", "https://github.com/example-ce/iot-ids-pipeline/tree/rf"); pg.click("#rp-link-add"); pg.wait_for_timeout(300)
            n_before = pg.locator("#rp-file-list li, #rp-file-list .att, #rp-file-list > *").count()
            pg.locator("#rp-file-list button[aria-label*='bao_cao_thang12.pdf']").click(); pg.wait_for_timeout(300)
            s1 = shot(pg, "TC-S4-55a", ".modal")
            pg.locator(".modal-footer button").last.click(); t = toast(pg, 10000); pg.wait_for_timeout(1000)
            sec = ms_section(pg, "Tuần 11").inner_text()
            ok = "bao_cao_tuan11.docx" in sec and "bao_cao_thang12.pdf" not in sec and "iot-ids-pipeline" in sec
            rec("TC-S4-55", ok, f"Chọn DOCX + PDF + link, bỏ file PDF trước khi nộp: \"{t}\"; báo cáo có DOCX và link", [s1, shot(pg, "TC-S4-55b", "section.ms:has-text('Tuần 11')")])
        run("TC-S4-55", tc55)
        pg.context.close()

        # ---------- R14, đủ điều kiện bảo vệ, báo cáo cuối kỳ ----------
        def tc56():
            s1, d1 = call("/api/projects/3/milestones", tok("thanh.nt"), "POST",
                          {"title": "Mốc thêm vào đồ án đã bảo vệ", "milestone_type": "CUSTOM", "due_date": D(5).isoformat()})
            s2, d2 = call("/api/projects/3/tasks", tok("thanh.nt"), "POST",
                          {"title": "Task thêm vào đồ án đã bảo vệ", "priority": "LOW", "deadline": f"{D(5).isoformat()}T10:00:00"})
            ok = s1 >= 400 and s2 >= 400
            rec("TC-S4-56", ok, f"Đồ án kỳ cũ đã bảo vệ (DEFENDED): thêm mốc {s1} \"{det(d1)}\"; thêm task {s2} \"{det(d2)}\"", [])
        run("TC-S4-56", tc56)

        def tc57():
            s, d = call("/api/projects/2/status", tok("vui.lb"), "PATCH", {"status": "ELIGIBLE_FOR_DEFENSE"})
            s2, d2 = call("/api/projects/2/status", tok("thanh.nt"), "PATCH", {"status": "ELIGIBLE_FOR_DEFENSE"})
            ok = s >= 400 and s2 == 403
            rec("TC-S4-57", ok, f"Nhóm 2 chưa có báo cáo cuối kỳ được duyệt: GVHD chuyển Đủ điều kiện bảo vệ → {s} \"{det(d)}\"; GV không hướng dẫn → {s2}", [])
        run("TC-S4-57", tc57)

        def tc58():
            # Giáo vụ dời mốc để mở thời gian nộp báo cáo cuối kỳ từ hôm nay
            s, sem = call("/api/semesters/2", tok("ha.nguyen"))
            per = sem["periods"][0]
            ms = []
            for m in per["milestones"]:
                st, en = m["start_at"], m["end_at"]
                if m["type"] == "TOPIC_REGISTRATION": en = f"{D(-1).isoformat()}T23:59:00"
                if m["type"] == "REPORT_SUBMISSION": st, en = f"{TODAY.isoformat()}T00:00:00", f"{D(3).isoformat()}T23:59:00"
                if m["type"] == "TOPIC_REGISTRATION" and st > en: st = f"{D(-3).isoformat()}T00:00:00"
                ms.append({"type": m["type"], "name": m["name"], "start_at": st, "end_at": en})
            su, du = call(f"/api/periods/{per['id']}", tok("ha.nguyen"), "PUT", {"name": per["name"], "description": per.get("description"), "milestones": ms})
            pg = login(b, MANH); go(pg, "reports.html")
            ms_section(pg, "Báo cáo cuối kỳ").locator("button[data-submit]").click(); pg.wait_for_timeout(400)
            pg.fill("#rp-title", "Báo cáo tổng kết đồ án IoT IDS")
            pg.set_input_files("#rp-files", str(PDF))
            pg.locator(".modal-footer button").last.click(); t = toast(pg, 10000); pg.wait_for_timeout(800)
            s1 = shot(pg, "TC-S4-58a", "section.ms:has-text('Báo cáo cuối kỳ')"); pg.context.close()
            g = login(b, "vui.lb"); go(g, "reports.html")
            ms_section(g, "Báo cáo cuối kỳ").locator("button[data-review]").click(); g.wait_for_timeout(400)
            g.fill("#rv-feedback", "Đạt yêu cầu"); g.locator(".modal-footer button").last.click(); toast(g); g.wait_for_timeout(500)
            s3, d3 = call("/api/projects/2/status", tok("vui.lb"), "PATCH", {"status": "ELIGIBLE_FOR_DEFENSE"})
            go(g, "progress.html"); s2 = shot(g, "TC-S4-58b", ".project-summary"); g.context.close()
            ok = su == 200 and "Đã nộp" in t and s3 == 200 and (d3.get("project", d3).get("status") if isinstance(d3, dict) else "") in ("ELIGIBLE_FOR_DEFENSE", None)
            rec("TC-S4-58", ok, f"Mở thời gian nộp cuối kỳ (PUT đợt: {su}); SV nộp: \"{t}\"; GV duyệt rồi chuyển Đủ điều kiện bảo vệ: {s3}", [s1, s2])
        run("TC-S4-58", tc58)
        b.close()


if __name__ == "__main__":
    main()
    print("\nTONG:", sum(v["status"] == "Đạt" for v in R.values()), "/", len(R))
