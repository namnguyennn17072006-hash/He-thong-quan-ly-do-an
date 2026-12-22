"""Run only against a fresh disposable demo stack on 18005. Changes accounts and council 2."""
from pathlib import Path
import subprocess
from uuid import uuid4

from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:18005"
SHOTS = Path(__file__).parent / "shots"
PASSWORD = "Password@123"


def window(kind):
    # The two milestones must be open in succession, regardless of the date of the test.
    sql = f"""UPDATE period_milestones SET start_at=NOW()-INTERVAL 2 DAY, end_at=NOW()+INTERVAL 2 DAY
              WHERE period_id=2 AND type='{kind}'"""
    subprocess.run(["docker", "exec", "-i", "fix05_mysql", "sh", "-c",
                    'MYSQL_PWD="$MYSQL_PASSWORD" mysql -u "$MYSQL_USER" "$MYSQL_DATABASE"'],
                   input=sql.encode(), check=True)


def run(pw):
    browser = pw.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 990})
    page.set_default_timeout(8000)
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.on("response", lambda r: errors.append((r.status, r.url)) if r.status >= 400 and "/api/" in r.url else None)

    def api(token, path, body=None, method=None, status=200):
        res = page.request.fetch(BASE + "/api/" + path, method=method or ("GET" if body is None else "POST"),
                                 headers={"Authorization": "Bearer " + token} if token else {}, data=body)
        assert res.status == status, (path, res.status, res.text()[:250])
        return res.json()

    def login(email, password=PASSWORD, change=False):
        token = api("", "auth/login", dict(email=email, password=password))["access_token"]
        if change:
            api(token, "auth/change-password", dict(current_password=password, new_password="ChangedPass@123"))
        return token

    def shot(name):
        page.screenshot(path=SHOTS / f"fix05-{name}.png", full_page=True, animations="disabled")

    admin = login("admin@demo.edu.vn")
    people = {u["id"]: u for u in api(admin, "users")}
    units = api(admin, "users/units")
    former = [login(people[units[key][index]["head_id"]]["email"])
              for key, index in (("departments", 0), ("faculties", 1))]
    tag = uuid4().hex[:8]
    page.goto(BASE + "/login.html")
    page.fill("#email", "admin@demo.edu.vn")
    page.fill("#password", PASSWORD)
    page.click("#submit")
    page.wait_for_url("**/dashboard.html")
    page.goto(BASE + "/users.html", wait_until="networkidle")
    page.click("#create-btn")
    page.fill("#f-name", "Nguyễn Minh An")
    email = f"head{tag}@demo.edu.vn"
    page.fill("#f-email", email)
    page.check('[value="HEAD_OF_DEPT"]')
    page.check('[value="HEAD_OF_FACULTY"]')
    lecturer = page.locator('[name=roles][value=LECTURER]')
    assert lecturer.is_checked() and lecturer.is_disabled()
    submit = page.locator(".modal-footer button").last
    submit.click()
    assert "Nhập mã số" in page.locator("#user-form").inner_text()
    page.fill("#f-code", "GV" + tag)
    page.select_option("#f-dept", "1")
    page.check('[name=faculty][value="2"]')
    page.fill("#f-password", PASSWORD)
    submit.click()
    shot("01-transfer")
    page.locator(".modal").last.locator(".modal-footer button").first.click()
    assert api(admin, "users/units") == units
    assert not any(u["email"] == email for u in api(admin, "users"))
    submit.click()
    with page.expect_response(lambda r: r.url.endswith("/api/users") and r.request.method == "POST") as response:
        page.get_by_text("Xác nhận chuyển giao", exact=True).click()
    assert response.value.status == 201, response.value.text()
    head = response.value.json()
    assert head["faculty_ids"] == [2] and head["department_id"] == 1
    page.wait_for_load_state("networkidle")
    page.fill("#q", email)
    role_cell = page.locator("tbody tr", has_text=email).locator('td[data-label="Vai trò"]')
    expect(role_cell).to_contain_text(units["departments"][0]["name"])
    expect(role_cell).to_contain_text(units["faculties"][1]["name"])
    page.click(f'[data-edit="{head["id"]}"]')
    assert page.input_value("#f-dept") == "1" and page.is_checked('[name=faculty][value="2"]')
    shot("02-profile")
    current = login(email, change=True)
    api(former[0], "topics/review", status=403)
    api(former[1], "councils/2/approve", {}, status=403)
    api(current, "topics/review")
    api(current, "councils/2/approve", {})
    print("PASS transfer, cancellation, profile, old sessions denied and new head approved council", flush=True)

    page.goto(BASE + "/users-import.html", wait_until="networkidle")
    csv = f"""email,ho_ten,vai_tro,ma_so,ma_bo_mon
sv{tag}@demo.edu.vn,Student,STUDENT,S{tag},CE
gv{tag}@demo.edu.vn,Lecturer,LECTURER,T{tag},CS
bad{tag}@demo.edu.vn,Bad,STUDENT,B{tag},ZZZ
role{tag}@demo.edu.vn,Head,HEAD_OF_DEPT,H{tag},CE"""
    page.set_input_files("#file", dict(name="test.csv", mimeType="text/csv", buffer=csv.encode()))
    page.wait_for_selector("#review")
    assert page.inner_text("#count-ok") == "2" and page.inner_text("#count-error") == "2"
    shot("03-import")
    with page.expect_response("**/api/users/import") as response:
        page.click("#import-btn")
    created = response.value.json()["created"]
    assert len(created) == 2
    student, teacher = [login(u["email"], u["initial_password"], True) for u in created]
    accounts = {u["email"]: u for u in api(admin, "users")}
    assert [accounts[u["email"]]["department_id"] for u in created] == [2, 1]
    window("TOPIC_PROPOSAL")
    topic = api(teacher, "topics", dict(title="Demo topic " + tag, theme_id=1,
                description="Kiểm thử đề tài của giảng viên mới"), status=201)
    assert topic["department_id"] == 1
    api(current, f"topics/{topic['id']}/review", {"decision": "APPROVED"})
    window("TOPIC_REGISTRATION")
    api(student, "registrations/me", {"preferences": [{"topic_id": topic["id"]}]}, "PUT")
    assert not errors, errors
    print("PASS import, password changes, proposal, approval and registration", flush=True)
    browser.close()


if __name__ == "__main__":
    SHOTS.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        run(pw)
