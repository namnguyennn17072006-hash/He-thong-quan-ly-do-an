"""
Integration test chạy trên MySQL 8.4 THẬT (stack Docker), bổ sung cho unit test SQLite trong tests/.

Kiểm chứng những thứ SQLite không có:
  1. Trigger trong 01-schema.sql (lớp chặn cuối): đề tài đủ người / chưa duyệt, trùng lịch hội đồng,
     phản biện = GVHD, barem khác đợt; ràng buộc CHECK / UNIQUE của MySQL.
  2. Thao tác CÙNG LÚC (khóa dòng, câu lệnh nguyên tử):
     S2 nhiều lần sai mật khẩu, 2 lượt nhập cùng email; S3 2 lượt nhận vào đề tài 1 chỗ, 2 CNBM phân công cùng SV;
     S4 2 nhóm cùng đặt 1 slot, 1 nhóm đặt 2 slot, 2 lượt nộp báo cáo; S5 2 hội đồng trùng phòng / chung GV, Chủ nhiệm khoa bấm chốt 2 lần cùng lúc.
     Đồng thời kiểm khóa tài khoản sau 3 lần sai, nhập danh sách trùng email, nộp + tải tệp PDF thật.
  3. Câu SQL chạy được trên MySQL (từ khóa, hàm khác SQLite): gọi các API chính của mọi vai trò.
     Phân quyền theo vai trò: đề tài chưa duyệt (S2), lịch họp của CNBM (S4), chỉ Chủ nhiệm khoa của khoa hội đồng chốt, không lẫn đồ án 2 khoa (S5).
  4. Một luồng Sprint 5 trên MySQL: gợi ý -> tạo -> chốt -> mở lại hội đồng.

Chạy (cần stack đang chạy với dữ liệu mẫu):
    docker compose up -d --build
    docker compose exec backend python -m unittest discover -s integration_tests -v

Mỗi test tự tạo dữ liệu riêng và tự dọn (hoặc chạy trong giao dịch rồi ROLLBACK), không làm hỏng dữ liệu demo.
"""
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from datetime import datetime
import json
import threading
import unittest
import urllib.error
import urllib.request
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session

from app.api.routes.defense import council_score_rows
from app.core.semester_guard import require_writable_semester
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


def faculty_head_email(project_id: int) -> str:
    """Email Chủ nhiệm khoa của đồ án: khoa = khoa của chủ đề đề tài (Sprint 5)."""
    return scalar("""
        SELECT u.email FROM thesis_projects p JOIN topics t ON t.id = p.topic_id
        JOIN topic_themes th ON th.id = t.theme_id JOIN faculties f ON f.id = th.faculty_id
        JOIN users u ON u.id = f.head_id WHERE p.id = :p
    """, {"p": project_id})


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
    def test_pending_rank_is_unique_only_within_period(self):
        # All writes, including the extra topics, roll back with the session.
        with Session(engine) as db:
            def topic(period):
                return db.execute(text("""
                    INSERT INTO topics (period_id, department_id, lecturer_id, theme_id, title, description, status)
                    VALUES (:period, 2, 12, 7, 'FIX-16', 'Test registration scope', 'APPROVED')
                """), {"period": period}).lastrowid

            def register(tid):
                return db.execute(text("""
                    INSERT INTO topic_registrations (topic_id, student_id, preference_rank)
                    VALUES (:tid, 27, 1)
                """), {"tid": tid}).lastrowid

            old = register(topic(1))
            current = register(topic(2))
            rows = db.execute(text("""
                SELECT period_id, status FROM topic_registrations WHERE id IN (:old, :current)
                ORDER BY period_id
            """), {"old": old, "current": current}).all()
            self.assertEqual(rows, [(1, "PENDING"), (2, "PENDING")])
            with self.assertRaises(DBAPIError) as err:
                register(topic(2))
            self.assertIn("uq_reg_student_pending_rank", str(err.exception))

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

    def test_council_one_faculty(self):
        """R4b (BUG-S5-04): mọi hội đồng trong database (kể cả dữ liệu mẫu) thuộc đúng một khoa; trigger chặn xếp lẫn khoa."""
        with engine.connect() as conn:
            rows = conn.execute(text("""
                SELECT c.code, COUNT(DISTINCT th.faculty_id) AS faculties, SUM(th.faculty_id IS NULL) AS no_faculty
                FROM defense_councils c JOIN defense_sessions s ON s.council_id = c.id
                JOIN thesis_projects p ON p.id = s.project_id JOIN topics t ON t.id = p.topic_id
                LEFT JOIN topic_themes th ON th.id = t.theme_id
                GROUP BY c.id, c.code
            """)).mappings().all()
        self.assertTrue(rows)
        for r in rows:
            with self.subTest(council=r["code"]):
                self.assertEqual((r["faculties"], r["no_faculty"]), (1, 0))
        # AIOT01 (id 2, KTMT) + đồ án 22 (chủ đề Dữ liệu lớn, KHMT) -> trigger chặn
        self.assertBlocked(
            "INSERT INTO defense_sessions (council_id, project_id, reviewer_id, order_no, start_at, end_at) "
            "VALUES (2, 22, 44, 99, '2027-01-07 10:00:00', '2027-01-07 10:40:00')",
            {}, "Một hội đồng chỉ gồm đồ án của một khoa")
        # Hội đồng mẫu ATKGS01 xác định được khoa KTMT -> Chủ nhiệm khoa KTMT có quyền thao tác
        code, data = call("vinh.lt@demo.edu.vn", "GET", "/councils/1")
        self.assertEqual(code, 200, data)
        self.assertEqual(data["faculty"]["code"], "KTMT")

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

    def test_faculty_head_double_approve_at_once(self):
        """Sprint 5 (R9): Chủ nhiệm khoa bấm Chốt lịch hai lần cùng lúc (2 tab / bấm đúp) -> một lượt chốt, lượt kia 409.
        Mỗi khoa chỉ một Chủ nhiệm khoa nên không có "hai người cùng chốt"; khóa dòng vẫn phải chặn lượt thứ hai."""
        code = f"AP{datetime.now().strftime('%H%M%S')}"
        council = dict(self._council(code, 1, [44, 45, 46]), sessions=[{"project_id": 21, "reviewer_id": 13}])
        head = faculty_head_email(21)   # đồ án 21: chủ đề Định vị -> KTMT -> vinh.lt
        try:
            status, data = call("ha.nguyen@demo.edu.vn", "POST", "/councils", council)
            self.assertEqual(status, 201, data)
            results = at_once((head, "POST", f"/councils/{data['id']}/approve"),
                              (head, "POST", f"/councils/{data['id']}/approve"))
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
# 2b. Sprint 2 — đăng nhập, nhập danh sách
# =====================================================================
class Sprint2Tests(MySQLTestCase):
    STUDENT = "anh.vn224693@sis.demo.edu.vn"   # sinh viên không dùng trong kịch bản demo nào khác

    def _reset_lock(self):
        sql("UPDATE users SET failed_login_count = 0, locked_until = NULL WHERE email = :e", {"e": self.STUDENT})

    def test_lock_after_three_wrong_passwords(self):
        """PB-01: sai mật khẩu lần thứ 3 -> khóa 15 phút (423), kể cả nhập đúng sau đó."""
        self._reset_lock()
        try:
            codes = [call(None, "POST", "/auth/login", {"email": self.STUDENT, "password": "Sai@12345"})[0] for _ in range(3)]
            self.assertEqual(codes, [401, 401, 423])
            self.assertEqual(call(None, "POST", "/auth/login", {"email": self.STUDENT, "password": PASSWORD})[0], 423)
        finally:
            self._reset_lock()

    def test_wrong_passwords_at_once_still_lock(self):
        """Gửi 6 lần sai mật khẩu CÙNG LÚC (dò mật khẩu song song) -> tài khoản vẫn phải bị khóa."""
        self._reset_lock()
        try:
            at_once(*[(None, "POST", "/auth/login", {"email": self.STUDENT, "password": f"Sai@{i}2345"}) for i in range(6)])
            count = scalar("SELECT failed_login_count FROM users WHERE email = :e", {"e": self.STUDENT})
            locked = scalar("SELECT locked_until IS NOT NULL FROM users WHERE email = :e", {"e": self.STUDENT})
            self.assertGreaterEqual(count, 3, "Số lần sai bị ghi đè khi gửi đồng thời")
            self.assertTrue(locked)
            self.assertEqual(call(None, "POST", "/auth/login", {"email": self.STUDENT, "password": PASSWORD})[0], 423)
        finally:
            self._reset_lock()

    def _delete_users(self, emails: list[str]):
        for e in emails:
            uid = scalar("SELECT id FROM users WHERE email = :e", {"e": e})
            if uid:
                sql("DELETE FROM user_roles WHERE user_id = :u", {"u": uid})
                sql("DELETE FROM student_profiles WHERE user_id = :u", {"u": uid})
                sql("DELETE FROM lecturer_profiles WHERE user_id = :u", {"u": uid})
                sql("DELETE FROM users WHERE id = :u", {"u": uid})

    def test_import_duplicates(self):
        """PB-02: nhập danh sách — email trùng trong file và trùng tài khoản đã có bị báo lỗi, dòng hợp lệ vẫn nhập."""
        stamp = datetime.now().strftime("%H%M%S%f")[:10]
        new = f"itest.{stamp}@sis.demo.edu.vn"
        max_batch = scalar("SELECT COALESCE(MAX(id), 0) FROM user_import_batches")
        rows = [
            {"line": 2, "email": new, "full_name": "Sinh viên Test", "user_code": f"T{stamp}", "roles": ["STUDENT"], "department_code": "CS"},
            {"line": 3, "email": new, "full_name": "Sinh viên Test Trùng", "user_code": f"U{stamp}", "roles": ["STUDENT"], "department_code": "CS"},
            {"line": 4, "email": "quan.lm234906@sis.demo.edu.vn", "full_name": "Đã có", "user_code": f"V{stamp}", "roles": ["STUDENT"], "department_code": "CS"},
        ]
        try:
            code, data = call("admin@demo.edu.vn", "POST", "/users/import", {"file_name": "itest.xlsx", "rows": rows})
            self.assertEqual(code, 200, data)
            self.assertEqual((data["success"], [e["code"] for e in data["errors"]]), (1, ["DUPLICATE_EMAIL", "DUPLICATE_EMAIL"]))
            self.assertEqual(scalar("SELECT COUNT(*) FROM users WHERE email = :e", {"e": new}), 1)
        finally:
            self._delete_users([new])
            sql("DELETE e FROM user_import_errors e JOIN user_import_batches b ON b.id = e.batch_id WHERE b.id > :m", {"m": max_batch})
            sql("DELETE FROM user_import_batches WHERE id > :m", {"m": max_batch})

    def test_concurrent_department_heads(self):
        code = "IT" + datetime.now().strftime("%H%M%S%f")
        dept = sql("INSERT INTO departments (code, name) VALUES (:code, :code)", {"code": code}).lastrowid
        people = [dict(full_name="Test", email=f"{code}{i}@demo.edu.vn", password="Password@123",
                       roles=["HEAD_OF_DEPT"], department_id=dept, user_code=f"{code}{i}") for i in range(2)]
        try:
            replies = at_once(*[("admin@demo.edu.vn", "POST", "/users", p) for p in people])
            self.assertEqual(sorted(r[0] for r in replies), [201, 409], replies)
            self.assertEqual(scalar("SELECT COUNT(*) FROM lecturer_profiles WHERE department_id=:id", {"id": dept}), 1)
        finally:
            self._delete_users([p["email"] for p in people])
            sql("DELETE FROM departments WHERE id=:id", {"id": dept})

    def test_import_same_email_at_once(self):
        """Hai quản trị nhập CÙNG LÚC hai file có chung một email mới -> chỉ tạo 1 tài khoản, file kia báo trùng (không lỗi 500)."""
        stamp = datetime.now().strftime("%H%M%S%f")[:10]
        new = f"itest.c{stamp}@sis.demo.edu.vn"
        max_batch = scalar("SELECT COALESCE(MAX(id), 0) FROM user_import_batches")
        body = lambda code: {"file_name": "itest.xlsx", "rows": [  # noqa: E731
            {"line": 2, "email": new, "full_name": "Sinh viên Đồng thời", "user_code": code, "roles": ["STUDENT"], "department_code": "CS"}]}
        try:
            results = at_once(("admin@demo.edu.vn", "POST", "/users/import", body(f"A{stamp}")),
                              ("admin@demo.edu.vn", "POST", "/users/import", body(f"B{stamp}")))
            self.assertEqual([c for c, _ in results], [200, 200], results)
            self.assertEqual(sorted(d["success"] for _, d in results), [0, 1], results)
            self.assertEqual(scalar("SELECT COUNT(*) FROM users WHERE email = :e", {"e": new}), 1)
        finally:
            self._delete_users([new])
            sql("DELETE e FROM user_import_errors e JOIN user_import_batches b ON b.id = e.batch_id WHERE b.id > :m", {"m": max_batch})
            sql("DELETE FROM user_import_batches WHERE id > :m", {"m": max_batch})


# =====================================================================
# 2c. Sprint 3 — phân công sau hạn đăng ký
# =====================================================================
class TopicThemeTests(MySQLTestCase):
    def test_theme_deactivated_before_review(self):
        stamp = datetime.now().strftime("%H%M%S%f")
        theme = sql("INSERT INTO topic_themes (code,name,faculty_id) VALUES (:code,:code,1)",
                    {"code": "T" + stamp}).lastrowid
        topic = None
        try:
            topic = sql("""INSERT INTO topics
                (period_id, department_id, lecturer_id, theme_id, title, description, max_students, status)
                VALUES (2,1,3,:theme,:title,'Kiểm thử duyệt khi chủ đề ngừng hoạt động',1,'PENDING_APPROVAL')""",
                        {"theme": theme, "title": "Test " + stamp}).lastrowid
            sql("UPDATE topic_themes SET is_active=0 WHERE id=:id", {"id": theme})
            path = f"/topics/{topic}/review"
            head = "duc.tv@demo.edu.vn"
            self.assertEqual(call(head, "POST", path, {"decision": "APPROVED"})[0], 400)
            self.assertEqual(scalar("SELECT COUNT(*) FROM topic_reviews WHERE topic_id=:id", {"id": topic}), 0)
            status, data = call(head, "POST", path, {"decision": "REVISION_REQUESTED", "note": "Chọn lại chủ đề"})
            self.assertEqual(status, 200, data)
        finally:
            if topic:
                sql("DELETE FROM topic_reviews WHERE topic_id=:id", {"id": topic})
                sql("DELETE FROM topics WHERE id=:id", {"id": topic})
            sql("DELETE FROM topic_themes WHERE id=:id", {"id": theme})


class Sprint3AssignTests(MySQLTestCase):
    def test_two_heads_assign_same_student_at_once(self):
        """PB-09: hai CNBM cùng lúc phân công một sinh viên vào đề tài bộ môn mình -> chỉ một người được."""
        reg = dict(sql("""SELECT start_at, end_at FROM period_milestones
                          WHERE period_id = 2 AND type = 'TOPIC_REGISTRATION'""").mappings().first())
        student = scalar("SELECT id FROM users WHERE email = 'quan.lm234906@sis.demo.edu.vn'")   # chưa có đề tài
        try:
            # Đóng mốc đăng ký (dời về quá khứ, vẫn sau mốc đề xuất)
            sql("""UPDATE period_milestones SET start_at = '2026-12-06 00:00:00', end_at = '2026-12-06 00:30:00'
                   WHERE period_id = 2 AND type = 'TOPIC_REGISTRATION'""")
            results = at_once(
                ("ngoc.tn@demo.edu.vn", "POST", "/assignments", {"student_id": student, "topic_id": 19, "note": None}),
                ("duc.tv@demo.edu.vn", "POST", "/assignments", {"student_id": student, "topic_id": 12, "note": None}))
            self.assertEqual(sorted(c for c, _ in results), [200, 409], results)
            self.assertEqual(scalar("SELECT COUNT(*) FROM thesis_project_members WHERE student_id = :s AND period_id = 2",
                                    {"s": student}), 1)
        finally:
            sql("""DELETE m FROM thesis_project_members m JOIN thesis_projects p ON p.id = m.project_id
                   WHERE p.topic_id IN (12, 19)""")
            sql("DELETE FROM thesis_projects WHERE topic_id IN (12, 19)")
            sql("DELETE FROM topic_registrations WHERE student_id = :s AND topic_id IN (12, 19)", {"s": student})
            sql("""UPDATE period_milestones SET start_at = :s, end_at = :e
                   WHERE period_id = 2 AND type = 'TOPIC_REGISTRATION'""", {"s": reg["start_at"], "e": reg["end_at"]})


# =====================================================================
# 2d. Sprint 4 — lịch họp, báo cáo, tệp đính kèm
# =====================================================================
class Sprint4Tests(MySQLTestCase):
    def _free_slots(self, n: int) -> list[int]:
        """Slot còn trống trong tương lai của thanh.nt (GVHD đồ án 1 và 6)."""
        rows = sql("""SELECT id FROM meeting_slots WHERE lecturer_id = 3 AND status = 'AVAILABLE' AND start_at > NOW()
                      ORDER BY start_at LIMIT :n""", {"n": n}).scalars().all()
        self.assertEqual(len(rows), n, "Dữ liệu mẫu cần ít nhất 2 slot trống của thanh.nt")
        return list(rows)

    def _free(self, ids: list[int]):
        for sid in ids:
            sql("""UPDATE meeting_slots SET status = 'AVAILABLE', project_id = NULL, booked_by = NULL, booked_at = NULL
                   WHERE id = :id""", {"id": sid})

    def test_two_groups_book_same_slot_at_once(self):
        """S4.3: hai nhóm (đồ án 1 và 6, cùng GVHD) đặt CÙNG một slot cùng lúc -> chỉ một nhóm được."""
        slot = self._free_slots(1)[0]
        try:
            results = at_once(("duc.nm224012@sis.demo.edu.vn", "POST", f"/meeting-slots/{slot}/book", {}),
                              ("viet.tq224233@sis.demo.edu.vn", "POST", f"/meeting-slots/{slot}/book", {}))
            self.assertEqual(sorted(c for c, _ in results), [200, 409], results)
        finally:
            self._free([slot])

    def test_same_group_books_two_slots_at_once(self):
        """S4.3 (Q14/R12): hai bạn CÙNG nhóm đặt hai slot khác nhau cùng lúc -> nhóm chỉ giữ tối đa 1 lịch sắp diễn ra."""
        slots = self._free_slots(2)
        try:
            results = at_once(("duc.nm224012@sis.demo.edu.vn", "POST", f"/meeting-slots/{slots[0]}/book", {}),
                              ("trang.tt224157@sis.demo.edu.vn", "POST", f"/meeting-slots/{slots[1]}/book", {}))
            self.assertEqual(sorted(c for c, _ in results), [200, 409], results)
            self.assertEqual(scalar("""SELECT COUNT(*) FROM meeting_slots WHERE project_id = 1 AND status = 'BOOKED'
                                       AND end_at > NOW()"""), 1)
        finally:
            self._free(slots)

    def test_report_submit_at_once_and_file_roundtrip(self):
        """S4.2: hai thành viên nộp báo cáo cùng mốc CÙNG LÚC -> chỉ 1 bản (không trùng số phiên bản);
        tệp PDF nộp lên tải về đúng từng byte trên ổ lưu trữ thật."""
        import base64
        pdf = b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n" + datetime.now().isoformat().encode()
        body = {"report_type": "PROGRESS", "milestone_id": 3, "title": "Báo cáo test đồng thời", "content": None,
                "attachments": [{"kind": "FILE", "file_name": "itest.pdf", "mime_type": "application/pdf",
                                 "content_base64": base64.b64encode(pdf).decode()}]}
        try:
            results = at_once(("duc.nm224012@sis.demo.edu.vn", "POST", "/projects/1/reports", body),
                              ("trang.tt224157@sis.demo.edu.vn", "POST", "/projects/1/reports", body))
            self.assertEqual(sorted(c for c, _ in results), [201, 409], results)
            self.assertEqual(scalar("SELECT COUNT(*) FROM progress_reports WHERE project_id = 1 AND milestone_id = 3"), 1)
            att = next(d for c, d in results if c == 201)["attachments"][0]
            req = urllib.request.Request(f"{BASE}/attachments/{att['id']}/download",
                                         headers={"Authorization": f"Bearer {_tokens['duc.nm224012@sis.demo.edu.vn']}"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                self.assertEqual(resp.read(), pdf)
        finally:
            from pathlib import Path
            from app.api.routes.projects import _upload_root
            for (path,) in sql("""SELECT a.storage_path FROM report_attachments a JOIN progress_reports r ON r.id = a.report_id
                                  WHERE r.project_id = 1 AND r.milestone_id = 3 AND a.kind = 'FILE'""").all():
                (Path(_upload_root()) / path).unlink(missing_ok=True)
            sql("DELETE FROM progress_reports WHERE project_id = 1 AND milestone_id = 3")


# =====================================================================
# 3. Câu SQL chạy được trên MySQL: các API chính của mọi vai trò
# =====================================================================
class EndpointSmokeTests(MySQLTestCase):
    def test_archive_after_transaction_snapshot(self):
        # A transaction started before archival must recheck the committed semester state.
        staff = "ha.nguyen@demo.edu.vn"
        body = {"code": uuid4().hex[:10], "name": "Test archive",
                "start_date": "2099-01-01", "end_date": "2099-06-01"}
        status, semester = call(staff, "POST", "/semesters", body)
        self.assertEqual(status, 201, semester)
        sid = semester["id"]
        try:
            with Session(engine) as db:
                db.execute(text("SELECT end_date FROM semesters WHERE id=:sid"), {"sid": sid}).one()
                body.update(start_date="2000-01-01", end_date="2000-06-01")
                status, archived = call(staff, "PUT", f"/semesters/{sid}", body)
                self.assertEqual(status, 200, archived)
                self.assertTrue(archived["is_archived"])
                with self.assertRaises(HTTPException) as exc:
                    require_writable_semester(db, semester_id=sid)
                self.assertEqual(exc.exception.status_code, 409)
            status, error = call(staff, "PUT", f"/semesters/{sid}", body)
            self.assertEqual(status, 409, error)
            self.assertIn("Học kỳ đã được lưu trữ", error["detail"])
        finally:
            sql("DELETE FROM semesters WHERE id=:sid", {"sid": sid})

    def test_main_endpoints_per_role(self):
        cases = {
            "quan.lm234906@sis.demo.edu.vn": ["/topics", "/topics/themes", "/registrations/me", "/defense/me?as_role=STUDENT"],
            "duc.nm224012@sis.demo.edu.vn": ["/projects", "/progress/summary", "/defense/me?as_role=STUDENT"],
            "thanh.nt@demo.edu.vn": ["/topics/mine", "/registrations/incoming", "/projects", "/grading", "/defense/me?as_role=LECTURER"],
            "duc.tv@demo.edu.vn": ["/topics/review", "/assignments", "/councils", "/councils/1", "/councils/1/scores"],
            "vinh.lt@demo.edu.vn": ["/councils", "/councils/1", "/councils/1/scores", "/announcements"],    # Chủ nhiệm khoa KTMT
            "phuong.nh@demo.edu.vn": ["/councils", "/councils/2"],                                           # Chủ nhiệm khoa KHMT
            "ha.nguyen@demo.edu.vn": ["/councils", "/councils/options", "/semesters", "/assignments", "/announcements"],
            "admin@demo.edu.vn": ["/users", "/councils"],
        }
        for email, paths in cases.items():
            for path in paths:
                with self.subTest(email=email, path=path):
                    code, data = call(email, "GET", path)
                    self.assertEqual(code, 200, data)

    def test_role_scope_on_mysql(self):
        """Phân quyền theo vai trò trên MySQL (commit 2c5a02b, 7d416d7):
        S2 giảng viên chỉ thấy đề tài CHƯA DUYỆT của mình; S4 CNBM không xem lịch họp GV bộ môn khác;
        S5 chỉ Chủ nhiệm khoa CỦA KHOA HỘI ĐỒNG chốt / mở lại / mở khóa điểm; Chủ nhiệm khoa khác, CNBM, giáo vụ -> 403;
        một hội đồng không lẫn đồ án 2 khoa (R4b). Không đổi dữ liệu."""
        semester = scalar("SELECT semester_id FROM thesis_periods WHERE id = 2")
        code, topics = call("thanh.nt@demo.edu.vn", "GET", f"/semesters/{semester}/topics?include_unapproved=true")
        self.assertEqual(code, 200, topics)
        others = [t["title"] for t in topics if t["status"] != "APPROVED" and t["lecturer_name"] != "Nguyễn Tiến Thành"]
        self.assertEqual(others, [])
        code, staff_topics = call("ha.nguyen@demo.edu.vn", "GET", f"/semesters/{semester}/topics?include_unapproved=true")
        self.assertGreater(len(staff_topics), len(topics))                     # giáo vụ thấy cả đề tài chờ duyệt của người khác
        # duc.tv: CNBM bộ môn 1. thanh.nt (id 3) cùng bộ môn; ngoc.tn (id 12) bộ môn 2
        self.assertEqual(call("duc.tv@demo.edu.vn", "GET", "/meeting-slots?lecturer_id=3")[0], 200)
        self.assertEqual(call("duc.tv@demo.edu.vn", "GET", "/meeting-slots?lecturer_id=12")[0], 403)
        # ATKGS01 (id 1) đã chốt lịch, AIOT01 (id 2) nháp
        self.assertEqual(call("duc.tv@demo.edu.vn", "POST", "/councils/2/approve")[0], 403)
        self.assertEqual(call("ha.nguyen@demo.edu.vn", "POST", "/councils/2/approve")[0], 403)
        self.assertEqual(call("duc.tv@demo.edu.vn", "POST", "/councils/1/reopen")[0], 403)
        self.assertEqual(call("duc.tv@demo.edu.vn", "POST", "/councils/1/unlock")[0], 403)
        # AIOT01 thuộc KTMT (chủ đề AIoT): vinh.lt (KTMT) có nút chốt; phuong.nh (KHMT) không, gọi API -> 403
        code, detail = call("vinh.lt@demo.edu.vn", "GET", "/councils/2")
        self.assertEqual((detail["faculty"]["code"], detail["can_approve"]), ("KTMT", True))
        code, detail = call("phuong.nh@demo.edu.vn", "GET", "/councils/2")
        self.assertFalse(detail["can_approve"])
        self.assertEqual(call("phuong.nh@demo.edu.vn", "POST", "/councils/2/approve")[0], 403)
        # R4b: đồ án 21 (Định vị, KTMT) + 22 (Dữ liệu lớn, KHMT) trong một hội đồng -> 400, không tạo gì
        mixed = {"code": f"MIX{datetime.now().strftime('%H%M%S')}", "name": "Hội đồng lẫn khoa (test)", "room_id": 3,
                 "date": "2027-01-09", "start_time": "08:00", "end_time": "11:40", "slot_minutes": 40,
                 "members": [{"lecturer_id": 44, "role": "CHAIR"}, {"lecturer_id": 45, "role": "SECRETARY"}, {"lecturer_id": 46, "role": "MEMBER"}],
                 "sessions": [{"project_id": 21, "reviewer_id": 13}, {"project_id": 22, "reviewer_id": 13}]}
        code, data = call("ha.nguyen@demo.edu.vn", "POST", "/councils", mixed)
        self.assertEqual(code, 400, data)
        self.assertIn("một khoa", data["detail"])
        code, detail = call("duc.tv@demo.edu.vn", "GET", "/councils/2")
        self.assertFalse(detail["can_approve"])


# =====================================================================
# 4. Luồng Sprint 5 trên MySQL: gợi ý -> tạo -> chốt -> mở lại
# =====================================================================
class DefenseFlowTests(MySQLTestCase):
    def test_decimal_scores_from_mysql(self):
        # Session.close rolls back these changes to the demo sheets.
        with Session(engine) as db:
            db.execute(text("""
                UPDATE grades SET total_score = CASE
                    WHEN grader_role <> 'COUNCIL' THEN 7.00
                    WHEN grader_id = 12 THEN 7.44 ELSE 7.45 END
                WHERE project_id = 5 AND student_id = 30
            """))
            row = next(r for r in council_score_rows(db, [1]) if r["student_id"] == 30)
            self.assertIsInstance(row["advisor"]["score"], Decimal)
            self.assertEqual(row["council_score"], Decimal("7.45"))
            self.assertEqual(row["final_score"], Decimal("7.2"))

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
            # Dữ liệu lớn thuộc KHMT: giáo vụ lập xong -> Chủ nhiệm khoa KHMT (phuong.nh, id 41) nhận thông báo chờ chốt
            self.assertEqual(scalar("""SELECT COUNT(*) FROM notifications WHERE id > :m AND user_id = 41
                                       AND type = 'COUNCIL_PENDING' AND ref_id = :c""", {"m": self.max_notification, "c": cid}), 1)
            # CNBM bộ môn của đồ án và Chủ nhiệm khoa KTMT không chốt được; Chủ nhiệm khoa KHMT chốt
            self.assertEqual(call("dung.ct@demo.edu.vn", "POST", f"/councils/{cid}/approve")[0], 403)
            self.assertEqual(call("vinh.lt@demo.edu.vn", "POST", f"/councils/{cid}/approve")[0], 403)
            status, data = call("phuong.nh@demo.edu.vn", "POST", f"/councils/{cid}/approve")
            self.assertEqual((status, data["status"]), (200, "APPROVED"), data)
            status, data = call("hieu.km224889@sis.demo.edu.vn", "GET", "/defense/me")
            self.assertEqual(data["item"]["council"]["code"], code_name)
            status, data = call("phuong.nh@demo.edu.vn", "POST", f"/councils/{cid}/reopen")
            self.assertEqual((status, data["status"]), (200, "DRAFT"), data)
        finally:
            if cid:
                sql("DELETE FROM defense_sessions WHERE council_id = :id", {"id": cid})
                sql("DELETE FROM council_members WHERE council_id = :id", {"id": cid})
                sql("DELETE FROM defense_councils WHERE id = :id", {"id": cid})


if __name__ == "__main__":
    unittest.main()
