"""FIX-04. Chỉ chạy trên stack demo tạm ở cổng 18004, có thay đổi điểm ATKGS01."""
import re

import h5


def api(who, path, method="GET", body=None):
    status, data = h5.call("/api/" + path, h5.tok(who), method, body)
    assert status == 200, (path, status, data)
    return data


def grade(who, role, score):
    api(who, "grading", "PUT", dict(project_id=7, student_id=32, role=role,
                                    score=score, comment="FIX-04", submit=True))


def verify(page, step, published):
    item = api("chau.lm224265", "defense/me")["item"]
    result = item["result"]
    assert (result is not None) == published
    notes = [n for n in api("chau.lm224265", "announcements") if n["type"].startswith("GRADE_")]
    assert notes and not any(re.search(r"\d+[.,]\d+", n["title"] + n["body"]) for n in notes)
    assert sum("Lịch bảo vệ" in n["body"] for n in notes) == int(published)
    h5.go(page, "defense.html")
    score = page.locator(".final-box .num")
    if published:
        assert score.inner_text() == f"{result['final_score']:.1f}"
    else:
        assert not score.count() and not page.locator(".score-grid").count()
        assert "Điểm hiện ở đây" in h5.main_text(page)
    page.screenshot(path=h5.SHOTS / f"fix04-{step}.png", full_page=True)
    h5.go(page, "dashboard.html")
    if not published:
        assert not page.locator(".pf-grid .focus-title", has_text="Điểm đồ án").count()
    page.locator(".notif-button").click()
    bell = page.locator("#notif-panel .notif-list").inner_text()
    if not published:
        assert "đang được điều chỉnh" in bell and "hết hiệu lực" in bell, bell
    else:
        assert "Đã có điểm đồ án tốt nghiệp" in bell, bell
    page.screenshot(path=h5.SHOTS / f"fix04-{step}-bell.png")
    print(step, "PASS", result["final_score"] if result else "hidden", flush=True)
    return result


def main():
    h5.BASE = "http://127.0.0.1:18004"
    errors = []
    with h5.sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=True)
        page = h5.login(browser, "chau.lm224265")
        page.on("response", lambda r: errors.append((r.status, r.url))
                if r.status >= 400 and "/api/" in r.url else None)
        if api("ngoc.tn", "councils/1/scores")["council"]["status"] == "COMPLETED":
            api("vinh.lt", "councils/1/unlock", "POST")
        grade("duc.tv", "REVIEWER", 7)
        grade("lan.nth", "COUNCIL", 8)
        api("ngoc.tn", "councils/1/finalize", "POST")
        first = verify(page, "01-published", True)
        api("vinh.lt", "councils/1/unlock", "POST")
        verify(page, "02-unlocked", False)
        grade("duc.tv", "REVIEWER", 10)
        verify(page, "03-edited", False)
        api("ngoc.tn", "councils/1/finalize", "POST")
        last = verify(page, "04-republished", True)
        assert first["final_score"] != last["final_score"]
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    main()
