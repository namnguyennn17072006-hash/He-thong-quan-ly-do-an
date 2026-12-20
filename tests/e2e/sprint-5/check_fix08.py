"""Run only on a fresh disposable demo stack on port 18008. Changes council 1."""
from playwright.sync_api import expect

import h5


def run():
    h5.BASE = "http://127.0.0.1:18008"
    code, data = h5.call("/api/grading", h5.tok("duc.tv"), "PUT", {
        "project_id": 7, "student_id": 32, "role": "REVIEWER", "score": 6.5, "submit": True,
    })
    assert code == 200, data
    with h5.sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=True)
        member = h5.login(browser, "lan.nth")
        h5.go(member, "grading.html")
        member.click("#tab-COUNCIL")
        member.locator("#panel tr", has_text="Lê Minh Châu").locator("[data-grade]").click()
        member.fill("#g-score", "7.845")
        h5.mbtn(member, "Gửi điểm")
        expect(member.locator("#grade-form")).to_contain_text("tối đa 2 chữ số thập phân")
        member.fill("#g-score", "7.84")
        h5.mbtn(member, "Gửi điểm")
        expect(member.locator("#grade-form")).to_have_count(0)

        # (7.5 + 7 + 7.84) / 3 → 7.45, then (7.5 + 6.5 + 7.45) / 3 → 7.2.
        chair = h5.login(browser, "ngoc.tn", "LECTURER")
        h5.go(chair, "grading.html")
        chair.locator("[data-scores]").first.click()
        row = chair.locator(".scores-table tr", has_text="Lê Minh Châu")
        expect(row.locator('[data-label="Bảo vệ"] .num')).to_have_text("7.45")
        expect(row.locator(".final-score")).to_have_text("7.2")
        student = h5.login(browser, "chau.lm224265")
        h5.go(student, "defense.html")
        expect(student.locator(".final-box")).to_have_count(0)
        h5.mbtn(chair, "Chốt điểm")
        with chair.expect_response("**/councils/1/finalize") as published:
            chair.locator(".modal").last.locator(".modal-footer button", has_text="Chốt điểm").click()
        assert published.value.status == 200
        expect(row.locator(".final-score")).to_have_text("7.2")
        student.reload()
        expect(student.locator(".final-box .num")).to_have_text("7.2")
        assert h5.call("/api/councils/1/unlock", h5.tok("vinh.lt"), "POST")[0] == 200
        h5.go(student, "defense.html")
        expect(student.locator(".final-box")).to_have_count(0)
        browser.close()
        print("PASS FIX-08: precision, 7.45 -> 7.2, publication and unlock")


if __name__ == "__main__":
    run()
