"""Chỉ chạy trên stack demo tạm fix06_mysql + backend cổng 18006. Thay đổi mốc và dữ liệu mẫu."""
import subprocess
from pathlib import Path
from uuid import uuid4

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:18006"
SHOTS = Path(__file__).parent / "shots"


def sql(query):
    subprocess.run(["docker", "exec", "-i", "fix06_mysql", "sh", "-c",
                    'MYSQL_PWD="$MYSQL_PASSWORD" mysql -u "$MYSQL_USER" "$MYSQL_DATABASE"'],
                   input=query.encode(), check=True)


def main(pw):
    browser = pw.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    page.set_default_timeout(8000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("response", lambda r: errors.append((r.status, r.url)) if r.status >= 400 and "/api/" in r.url else None)

    def post(path, data, token="", expected=200, method="POST"):
        res = page.request.fetch(BASE + "/api/" + path, method=method, data=data,
                                 headers={"Authorization": "Bearer " + token} if token else {})
        assert res.status == expected, (path, res.status, res.text()[:250])
        return res.json()

    def login(email):
        return post("auth/login", {"email": email, "password": "Password@123"})["access_token"]

    def shot(name):
        page.screenshot(path=SHOTS / f"fix06-{name}.png", animations="disabled", full_page=True)

    sql("""UPDATE period_milestones SET start_at=NOW()-INTERVAL 2 DAY, end_at=NOW()+INTERVAL 2 DAY
           WHERE period_id=2 AND type='TOPIC_PROPOSAL';
           UPDATE topic_themes SET is_active=1 WHERE id=1;
           INSERT INTO topic_themes (code,name) VALUES ('NOFAC','Unassigned')
           ON DUPLICATE KEY UPDATE faculty_id=NULL;""")
    head = login("duc.tv@demo.edu.vn")
    teacher = login("thanh.nt@demo.edu.vn")
    page.goto(BASE + "/login.html")
    page.fill("#email", "thanh.nt@demo.edu.vn")
    page.fill("#password", "Password@123")
    page.click("#submit")
    page.wait_for_url("**/dashboard.html")
    page.goto(BASE + "/my-topics.html", wait_until="networkidle")
    page.click("#create-btn")
    title = "Kiểm thử chủ đề " + uuid4().hex[:8]
    description = "Đề tài kiểm tra điều kiện phê duyệt và chủ đề"
    page.fill("#f-title", title)
    page.fill("#f-desc", description)
    assert "Unassigned" not in page.inner_text("#f-theme")
    submit = page.locator(".modal-footer button").last
    submit.click()
    assert "Chọn chủ đề của đề tài" in page.inner_text("#topic-form")
    shot("01-required")
    post("topics", dict(title=title, description=description), teacher, 422)
    page.select_option("#f-theme", "1")
    with page.expect_response(lambda r: r.request.method == "POST" and r.url.endswith("/api/topics")) as response:
        submit.click()
    assert response.value.status == 201, response.value.text()
    tid = response.value.json()["id"]
    path = f"topics/{tid}/review"
    sql("UPDATE topic_themes SET is_active=0 WHERE id=1")
    msg = post(path, {"decision": "APPROVED"}, head, 400)
    assert "cập nhật chủ đề" in msg["detail"]
    post(path, {"decision": "REVISION_REQUESTED", "note": "Cần chọn lại chủ đề"}, head)
    print("PASS required theme, filtered list, creation, approval blocked and revision requested")
    page.reload(wait_until="networkidle")
    page.click(f'[data-edit="{tid}"]')
    assert page.locator('#f-theme option[value="1"]').count() == 0
    assert page.input_value("#f-theme") == ""
    shot("02-revision")
    page.select_option("#f-theme", "3")
    with page.expect_response(lambda r: r.request.method == "PUT" and r.url.endswith(f"/topics/{tid}")) as response:
        submit.click()
    assert response.value.status == 200 and response.value.json()["theme_id"] == 3
    assert post(path, {"decision": "APPROVED"}, head)["status"] == "APPROVED"
    sql("""UPDATE topic_themes SET is_active=1 WHERE id=1;
           UPDATE period_milestones SET start_at=NOW()-INTERVAL 1 DAY, end_at=NOW()+INTERVAL 1 DAY
           WHERE period_id=2 AND type='TOPIC_REGISTRATION';""")
    student = login("quan.lm234906@sis.demo.edu.vn")
    result = post("registrations/me", {"preferences": [{"topic_id": tid}]}, student, method="PUT")
    assert any(r["topic_id"] == tid for r in result["registrations"])
    page.reload(wait_until="networkidle")
    shot("03-approved")
    assert not errors, errors
    print("PASS valid resubmission, approval and student registration")
    browser.close()


if __name__ == "__main__":
    SHOTS.mkdir(exist_ok=True)
    with sync_playwright() as playwright:
        main(playwright)
