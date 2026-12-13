"""
Integration test chạy trên MySQL 8.4 THẬT (stack Docker), bổ sung cho unit test SQLite trong tests/.

Kiểm chứng những thứ SQLite không có:
  1. Trigger trong 01-schema.sql (lớp chặn cuối): đề tài đủ người / chưa duyệt, trùng lịch hội đồng,
     phản biện = GVHD, barem khác đợt; ràng buộc CHECK / UNIQUE của MySQL.
  2. Khóa dòng SELECT ... FOR UPDATE khi hai người thao tác CÙNG LÚC: nhận sinh viên vào đề tài 1 chỗ (Sprint 3),
     lưu hai hội đồng trùng phòng / trùng giảng viên (Sprint 5).
  3. Câu SQL chạy được trên MySQL (từ khóa, hàm khác SQLite): gọi các API chính của mọi vai trò.
  4. Một luồng Sprint 5 trên MySQL: gợi ý -> tạo -> chốt -> mở lại hội đồng.

Chạy (cần stack đang chạy với dữ liệu mẫu):
    docker compose up -d --build
    docker compose exec backend python -m unittest discover -s integration_tests -v

Mỗi test tự tạo dữ liệu riêng và tự dọn (hoặc chạy trong giao dịch rồi ROLLBACK), không làm hỏng dữ liệu demo.
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import json
import threading
import unittest
import urllib.error
import urllib.request

from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from app.db.session import engine

BASE = "http://localhost:8000/api"
PASSWORD = "Password@123"


# ---------------------------------------------------------------------
# Gọi API thật qua HTTP
# ---------------------------------------------------------------------
_tokens: dict[str, str] = {}
_token_lock = threading.Lock()


def call(email: str | None, method: str, path: str, body=None) -> tuple[int, dict | list | None]:
    headers = {"Content-Type": "application/json"}
    if email:
        with _token_lock:
            if email not in _tokens:
                code, data = call(None, "POST", "/auth/login", {"email": email, "password": PASSWORD})
                assert code == 200, (email, data)
                _tokens[email] = data["access_token"]
        headers["Authorization"] = f"Bearer {_tokens[email]}"
    req = urllib.request.Request(BASE + path, method=method, headers=headers,
                                 data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read()
            return resp.status, json.loads(raw) if raw else None
    except urllib.error.HTTPError as err:
        raw = err.read()
        return err.code, json.loads(raw) if raw else None


def at_once(*jobs):
    """Chạy các lời gọi API ĐỒNG THỜI (mỗi lời gọi một luồng) -> danh sách (status, data)."""
    barrier = threading.Barrier(len(jobs))

    def run(job):
        barrier.wait()
        return call(*job)

    with ThreadPoolExecutor(len(jobs)) as pool:
        return list(pool.map(run, jobs))


def sql(stmt: str, params: dict | None = None):
    with engine.begin() as conn:
        return conn.execute(text(stmt), params or {})


def scalar(stmt: str, params: dict | None = None):
    with engine.connect() as conn:
        return conn.execute(text(stmt), params or {}).scalar()


class MySQLTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if engine.dialect.name != "mysql":
            raise unittest.SkipTest("Integration test chỉ chạy với MySQL (stack Docker)")
        try:
            code, _ = call(None, "POST", "/auth/login", {"email": "admin@demo.edu.vn", "password": PASSWORD})
        except OSError as err:
            raise unittest.SkipTest(f"Backend chưa chạy ở {BASE}: {err}")
        if code != 200:
            raise unittest.SkipTest("Không đăng nhập được tài khoản demo — chạy docker compose down -v && up -d để có dữ liệu mẫu")

    def setUp(self):
        # Thông báo do test sinh ra sẽ bị xóa khi dọn
        self.max_notification = scalar("SELECT COALESCE(MAX(id), 0) FROM notifications")

    def tearDown(self):
        sql("DELETE FROM notifications WHERE id > :m", {"m": self.max_notification})

    def assertBlocked(self, stmt: str, params: dict, message: str, setup: list[tuple[str, dict]] = ()):
        """Câu lệnh phải bị MySQL chặn (trigger / ràng buộc). Chạy trong giao dịch rồi ROLLBACK."""
        with engine.connect() as conn:
            trans = conn.begin()
            try:
                for s, p in setup:
                    conn.execute(text(s), p)
                with self.assertRaises(DBAPIError) as ctx:
                    conn.execute(text(stmt), params)
                self.assertIn(message, str(ctx.exception.orig))
            finally:
                trans.rollback()


# =====================================================================
# 1. Trigger & ràng buộc của MySQL (chạy trong giao dịch, ROLLBACK)
# =====================================================================
class TriggerTests(MySQLTestCase):
    def test_registration_triggers(self):
        # Đề tài 2 (tối đa 2 SV) đã nhận đủ Đức + Trang
        self.assertBlocked(
            "INSERT INTO topic_registrations (topic_id, student_id, preference_rank, status) VALUES (2, 27, 1, 'PENDING')",
            {}, "Đề tài đã đủ số lượng sinh viên")
        # Đề tài 4 đang chờ duyệt
        self.assertBlocked(
            "INSERT INTO topic_registrations (topic_id, student_id, preference_rank, status) VALUES (4, 27, 1, 'PENDING')",
            {}, "chưa được duyệt")

    def test_council_triggers(self):
        new_council = ("INSERT INTO defense_councils (id, period_id, code, name, room_id, start_at, end_at, status, created_by) "
                       "VALUES (900, 2, 'ITEST900', 'Hội đồng test', 3, '2027-01-06 08:00:00', '2027-01-06 09:00:00', 'DRAFT', 7)",
                       {})
        # ngoc.tn (12) đang là Chủ tịch ATKGS01 cùng giờ
        self.assertBlocked("INSERT INTO council_members (council_id, lecturer_id, role) VALUES (900, 12, 'CHAIR')",
                           {}, "Giảng viên bị trùng lịch với hội đồng khác", setup=[new_council])
        # oanh.nt (5) đang phản biện lượt 08:00–08:40 ở ATKGS01
        self.assertBlocked(
            "INSERT INTO defense_sessions (council_id, project_id, reviewer_id, order_no, start_at, end_at) "
            "VALUES (900, 12, 5, 1, '2027-01-06 08:00:00', '2027-01-06 08:40:00')",
            {}, "GV phản biện bị trùng lịch với lượt bảo vệ khác", setup=[new_council])
        # Phản biện trùng GVHD: đồ án 11 do duc.tv (2) hướng dẫn
        self.assertBlocked(
            "INSERT INTO defense_sessions (council_id, project_id, reviewer_id, order_no, start_at, end_at) "
            "VALUES (2, 11, 2, 99, '2027-01-07 10:00:00', '2027-01-07 10:40:00')",
            {}, "GV phản biện không được trùng GV hướng dẫn")
        # Mỗi hội đồng đúng 1 Chủ tịch (UNIQUE trên cột sinh tự động)
        self.assertBlocked("INSERT INTO council_members (council_id, lecturer_id, role) VALUES (2, 44, 'CHAIR')",
                           {}, "Duplicate")

    def test_grade_constraints(self):
        # Barem của đợt khác
        self.assertBlocked(
            "INSERT INTO grades (project_id, student_id, rubric_id, grader_role, grader_id, total_score, status) "
            "VALUES (1, 8, 950, 'ADVISOR', 3, 8, 'DRAFT')",
            {}, "Barem không thuộc đợt đồ án này",
            setup=[("INSERT INTO grade_rubrics (id, period_id, grader_role, name, weight) VALUES (950, 1, 'ADVISOR', 'Barem cũ', 1)", {})])
        # Điểm ngoài 0–10 (CHECK)
        self.assertBlocked(
            "INSERT INTO grades (project_id, student_id, rubric_id, grader_role, grader_id, total_score, status) "
            "VALUES (1, 9, 1, 'ADVISOR', 4, 11, 'DRAFT')",
            {}, "chk_grades_score")


# =====================================================================
# 2. Khóa dòng FOR UPDATE khi thao tác đồng thời
# =====================================================================
class ConcurrencyTests(MySQLTestCase):
    def test_two_accepts_on_one_slot_topic(self):
        """Sprint 3: thầy Ngọc bấm Nhận hai sinh viên cùng lúc vào đề tài 1 chỗ -> chỉ một người được nhận."""
        topic = 990
        sql("""INSERT INTO topics (id, period_id, department_id, lecturer_id, theme_id, title, description, max_students, status)
               VALUES (:t, 2, 2, 12, 7, 'Đề tài test đồng thời', 'Đề tài tạm cho integration test', 1, 'APPROVED')""", {"t": topic})
        try:
            sql("""INSERT INTO topic_registrations (topic_id, student_id, preference_rank, status)
                   VALUES (:t, 27, 1, 'PENDING'), (:t, 17, 1, 'PENDING')""", {"t": topic})
            reg_ids = [r[0] for r in sql("SELECT id FROM topic_registrations WHERE topic_id = :t ORDER BY id", {"t": topic})]
            results = at_once(*[("ngoc.tn@demo.edu.vn", "POST", f"/registrations/{rid}/decision",
                                 {"decision": "APPROVED", "note": None}) for rid in reg_ids])
            codes = sorted(code for code, _ in results)
            self.assertEqual(codes.count(200), 1, results)
            self.assertTrue(all(c in (400, 409) for c in codes if c != 200), results)
            self.assertEqual(scalar("SELECT COUNT(*) FROM topic_registrations WHERE topic_id = :t AND status = 'APPROVED'", {"t": topic}), 1)
            self.assertEqual(scalar("""SELECT COUNT(*) FROM thesis_project_members m JOIN thesis_projects p ON p.id = m.project_id
                                       WHERE p.topic_id = :t""", {"t": topic}), 1)
        finally:
            sql("""DELETE m FROM thesis_project_members m JOIN thesis_projects p ON p.id = m.project_id WHERE p.topic_id = :t""", {"t": topic})
            sql("DELETE FROM thesis_projects WHERE topic_id = :t", {"t": topic})
            sql("DELETE FROM topic_registrations WHERE topic_id = :t", {"t": topic})
            sql("DELETE FROM topic_reviews WHERE topic_id = :t", {"t": topic})
            sql("DELETE FROM topics WHERE id = :t", {"t": topic})

    def _council(self, code: str, room: int, members: list[int]) -> dict:
        roles = ["CHAIR", "SECRETARY", "MEMBER"]
        return {"code": code, "name": f"Hội đồng test {code}", "room_id": room, "date": "2027-01-09",
                "start_time": "08:00", "end_time": "11:40", "slot_minutes": 40,
                "members": [{"lecturer_id": lid, "role": roles[i]} for i, lid in enumerate(members)], "sessions": []}

    def _delete_councils(self, codes: list[str]):
        ids = [scalar("SELECT id FROM defense_councils WHERE period_id = 2 AND code = :c", {"c": c}) for c in codes]
        for cid in filter(None, ids):
            sql("DELETE FROM defense_sessions WHERE council_id = :id", {"id": cid})
            sql("DELETE FROM council_members WHERE council_id = :id", {"id": cid})
            sql("DELETE FROM defense_councils WHERE id = :id", {"id": cid})

    def test_two_councils_same_room_at_once(self):
        """Sprint 5 (R8): hai giáo vụ cùng lưu hai hội đồng trùng phòng trùng giờ -> chỉ một hội đồng được lưu."""
        stamp = datetime.now().strftime("%H%M%S")
        a, b = f"RA{stamp}", f"RB{stamp}"
        try:
            results = at_once(("ha.nguyen@demo.edu.vn", "POST", "/councils", self._council(a, 3, [44, 45, 46])),
                              ("ha.nguyen@demo.edu.vn", "POST", "/councils", self._council(b, 3, [47, 13, 6])))
            codes = sorted(code for code, _ in results)
            self.assertEqual(codes, [201, 409], results)
            loser = next(data for code, data in results if code == 409)
            self.assertIn("Phòng B1-204", loser["detail"])
        finally:
            self._delete_councils([a, b])

    def test_two_heads_approve_at_once(self):
        """Sprint 5 (R9): hai CNBM cùng bấm Chốt lịch một hội đồng -> một người chốt, người kia nhận 409."""
        code = f"AP{datetime.now().strftime('%H%M%S')}"
        council = dict(self._council(code, 1, [44, 45, 46]), sessions=[{"project_id": 21, "reviewer_id": 13}])
        try:
            status, data = call("ha.nguyen@demo.edu.vn", "POST", "/councils", council)
            self.assertEqual(status, 201, data)
            results = at_once(("duc.tv@demo.edu.vn", "POST", f"/councils/{data['id']}/approve"),
                              ("dung.ct@demo.edu.vn", "POST", f"/councils/{data['id']}/approve"))
            self.assertEqual(sorted(c for c, _ in results), [200, 409], results)
            # Thông báo "Lịch bảo vệ chính thức" chỉ gửi một lần cho sinh viên của đồ án
            self.assertEqual(scalar("""SELECT COUNT(*) FROM notifications WHERE id > :m AND user_id = 55
                                       AND type = 'DEFENSE_SCHEDULED'""", {"m": self.max_notification}), 1)
        finally:
            self._delete_councils([code])

    def test_two_councils_share_lecturer_at_once(self):
        """Sprint 5 (R8): hai hội đồng khác phòng, cùng giờ, chung một giảng viên, lưu cùng lúc -> chỉ một được lưu."""
        stamp = datetime.now().strftime("%H%M%S")
        a, b = f"LA{stamp}", f"LB{stamp}"
        try:
            results = at_once(("ha.nguyen@demo.edu.vn", "POST", "/councils", self._council(a, 1, [44, 45, 46])),
                              ("ha.nguyen@demo.edu.vn", "POST", "/councils", self._council(b, 2, [47, 13, 44])))
            codes = sorted(code for code, _ in results)
            self.assertEqual(codes, [201, 409], results)
        finally:
            self._delete_councils([a, b])


# =====================================================================
# 3. Câu SQL chạy được trên MySQL: các API chính của mọi vai trò
# =====================================================================
class EndpointSmokeTests(MySQLTestCase):
    def test_main_endpoints_per_role(self):
        cases = {
            "quan.lm234906@sis.demo.edu.vn": ["/topics", "/topics/themes", "/registrations/me", "/defense/me?as_role=STUDENT"],
            "duc.nm224012@sis.demo.edu.vn": ["/projects", "/progress/summary", "/defense/me?as_role=STUDENT"],
            "thanh.nt@demo.edu.vn": ["/topics/mine", "/registrations/incoming", "/projects", "/grading", "/defense/me?as_role=LECTURER"],
            "duc.tv@demo.edu.vn": ["/topics/review", "/assignments", "/councils", "/councils/1", "/councils/1/scores"],
            "ha.nguyen@demo.edu.vn": ["/councils", "/councils/options", "/semesters", "/assignments", "/announcements"],
            "admin@demo.edu.vn": ["/users", "/councils"],
        }
        for email, paths in cases.items():
            for path in paths:
                with self.subTest(email=email, path=path):
                    code, data = call(email, "GET", path)
                    self.assertEqual(code, 200, data)


# =====================================================================
# 4. Luồng Sprint 5 trên MySQL: gợi ý -> tạo -> chốt -> mở lại
# =====================================================================
class DefenseFlowTests(MySQLTestCase):
    def test_suggest_create_approve_reopen(self):
        code_name = f"DLL{datetime.now().strftime('%H%M%S')}"
        body = {"date": "2027-01-08", "start_time": "13:30", "end_time": "16:00", "slot_minutes": 40,
                "member_count": 3, "project_ids": [22, 23, 24]}
        status, sug = call("ha.nguyen@demo.edu.vn", "POST", "/councils/suggest", body)
        self.assertEqual(status, 200, sug)
        self.assertFalse(sug["warnings"], sug)
        advisors = {42, 41, 40}
        self.assertFalse(advisors & {m["lecturer_id"] for m in sug["members"]})          # R6
        council = {"code": code_name, "name": "Hội đồng Dữ liệu lớn (test)", "room_id": 2, "date": "2027-01-08",
                   "start_time": "13:30", "end_time": "16:00", "slot_minutes": 40,
                   "members": [{"lecturer_id": m["lecturer_id"], "role": m["role"]} for m in sug["members"]],
                   "sessions": [{"project_id": s["project_id"], "reviewer_id": s["reviewer_id"]} for s in sug["sessions"]]}
        cid = None
        try:
            status, data = call("ha.nguyen@demo.edu.vn", "POST", "/councils", council)
            self.assertEqual(status, 201, data)
            cid = data["id"]
            self.assertEqual([str(s["start_at"])[11:16] for s in data["sessions"]], ["13:30", "14:10", "14:50"])
            status, data = call("dung.ct@demo.edu.vn", "POST", f"/councils/{cid}/approve")
            self.assertEqual((status, data["status"]), (200, "APPROVED"), data)
            status, data = call("hieu.km224889@sis.demo.edu.vn", "GET", "/defense/me")
            self.assertEqual(data["item"]["council"]["code"], code_name)
            status, data = call("dung.ct@demo.edu.vn", "POST", f"/councils/{cid}/reopen")
            self.assertEqual((status, data["status"]), (200, "DRAFT"), data)
        finally:
            if cid:
                sql("DELETE FROM defense_sessions WHERE council_id = :id", {"id": cid})
                sql("DELETE FROM council_members WHERE council_id = :id", {"id": cid})
                sql("DELETE FROM defense_councils WHERE id = :id", {"id": cid})


if __name__ == "__main__":
    unittest.main()
