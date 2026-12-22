"""Run on a disposable demo stack at 18307. Creates and archives one semester."""
from random import randint

from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:18307"


def run():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=True)
        page = browser.new_context().new_page()
        page.set_default_timeout(8000)
        page.goto(BASE + "/login.html")
        page.fill("#email", "ha.nguyen@demo.edu.vn")
        page.fill("#password", "Password@123")
        page.click("#submit")
        page.wait_for_url("**/dashboard.html")
        page.goto(BASE + "/semesters.html")
        page.locator("#list .sem-block").first.wait_for()

        code = str(randint(30000, 99999))
        page.click("#create-btn")
        page.fill("#s-code", code)
        page.fill("#s-name", "FIX-07 " + code)
        page.fill("#s-start", "2000-01-01")
        page.fill("#s-end", "2000-06-01")
        page.locator(".modal-footer .btn").last.click()
        expect(page.get_by_role("button", name="Tạo và lưu trữ")).to_be_visible()
        page.keyboard.press("Escape")
        expect(page.locator("#s-code")).to_have_value(code)
        expect(page.locator("#s-end")).to_be_focused()
        page.fill("#s-start", "2099-01-01")
        page.fill("#s-end", "2099-06-01")
        page.locator(".modal-footer .btn").last.click()
        block = page.locator(".sem-block").filter(has_text="FIX-07 " + code)
        expect(block.locator("[data-add-period]")).to_be_visible()
        block.locator("[data-edit]").click()

        # A second tab archives the semester while the first form is still open.
        other = page.context.new_page()
        other.goto(BASE + "/semesters.html")
        archived = other.locator(".sem-block").filter(has_text="FIX-07 " + code)
        archived.locator("[data-edit]").click()
        other.fill("#s-start", "2000-01-01")
        other.fill("#s-end", "2000-06-01")
        other.locator(".modal-footer .btn").last.click()
        other.get_by_role("button", name="Xác nhận lưu trữ").click()
        expect(archived.get_by_text("Chỉ đọc")).to_be_visible()
        expect(archived.locator("[data-edit], [data-add-period]")).to_have_count(0)
        with page.expect_response(lambda r: r.request.method == "PUT" and "/api/semesters/" in r.url) as response:
            page.locator(".modal-footer .btn").last.click()
        assert response.value.status == 409
        expect(page.locator("#sem-form")).to_contain_text("Học kỳ đã được lưu trữ")
        page.reload()
        expect(block.get_by_text("Chỉ đọc")).to_be_visible()
        expect(page.locator(".sem-block:has-text('Chỉ đọc') [data-edit-period]")).to_have_count(0)

        # Giáo vụ vẫn có thể chủ động tạo học kỳ lịch sử sau khi xác nhận.
        past_code = str(int(code) - 1)
        page.click("#create-btn")
        page.fill("#s-code", past_code)
        page.fill("#s-name", "Lịch sử " + past_code)
        page.fill("#s-start", "1999-01-01")
        page.fill("#s-end", "1999-06-01")
        page.locator(".modal-footer .btn").last.click()
        page.get_by_role("button", name="Tạo và lưu trữ").click()
        past = page.locator(".sem-block").filter(has_text="Lịch sử " + past_code)
        expect(past.get_by_text("Chỉ đọc")).to_be_visible()
        expect(past.locator("[data-edit], [data-add-period]")).to_have_count(0)
        browser.close()
        print("PASS FIX-07: read-only archive, stale form rejected with 409")


if __name__ == "__main__":
    run()
