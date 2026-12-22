"""
Unit test Sprint 3: đề tài (S3.1), đăng ký nguyện vọng 1-2-3 (S3.2), giảng viên xét duyệt (S3.3).
Dùng lại schema SQLite và ASGIClient của test_api.py; dữ liệu riêng, mốc thời gian tính theo giờ hiện tại.
"""
import sqlite3
import unittest
from datetime import date, datetime, timedelta

from tests.archive_checks import assert_archived_writes_blocked
from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import hash_password
from app.db.session import get_db
from app.main import app
try:  # `unittest discover -s tests` nạp file theo tên module trần
    from test_api import SCHEMA_SQL, ASGIClient
except ImportError:  # chạy dạng `python -m unittest tests.test_sprint3`
    from tests.test_api import SCHEMA_SQL, ASGIClient

FMT = "%Y-%m-%d %H:%M:%S"

# Tài khoản dùng trong test
HEAD_CS = "head.cs@demo.edu.vn"   # id 2: GV + CNBM bộ môn 1
GV_CS = "gv.cs@demo.edu.vn"       # id 3: GV khoa 1
GV_CE = "gv.ce@demo.edu.vn"       # id 4: GV khoa 2
HEAD_CE = "head.ce@demo.edu.vn"   # id 5: GV + CNBM bộ môn 2
SV_A, SV_B, SV_C = "a@sis.demo.edu.vn", "b@sis.demo.edu.vn", "c@sis.demo.edu.vn"   # id 10, 11, 12
STAFF = "staff@demo.edu.vn"       # id 6: giáo vụ


class Sprint3Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sqlite3.register_adapter(datetime, lambda dt: dt.strftime(FMT))
        sqlite3.register_adapter(date, lambda d: d.isoformat())
        cls.pw = hash_password("Password@123")

    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False}, poolclass=StaticPool)

        @event.listens_for(self.engine, "connect")
        def _fk(dbapi_connection, _record):
            cur = dbapi_connection.cursor()
            cur.execute("PRAGMA foreign_keys=ON")
            cur.close()

        raw = self.engine.raw_connection()
        try:
            raw.executescript(SCHEMA_SQL)
            raw.commit()
        finally:
            raw.close()
        self.SessionLocal = sessionmaker(bind=self.engine, autoflush=False, expire_on_commit=False)

        def override_get_db():
            with self.SessionLocal() as session:
                yield session

        app.dependency_overrides[get_db] = override_get_db
        self.client = ASGIClient()
        self._seed()
        self.tokens: dict[str, str] = {}

    def tearDown(self):
        app.dependency_overrides.clear()
        self.engine.dispose()

    # ---------- Dữ liệu ----------
    def _seed(self):
        pw = self.pw
        today = date.today()
        with self.SessionLocal() as db:
            for stmt in [
                "INSERT INTO roles (id, code, name) VALUES (1,'STUDENT','SV'),(2,'LECTURER','GV'),(3,'HEAD_OF_DEPT','CNBM'),(4,'ACADEMIC_STAFF','GVu'),(5,'ADMIN','Admin')",
                "INSERT INTO departments (id, code, name) VALUES (1,'CS','Khoa KHMT'),(2,'CE','Khoa KTMT')",
                "INSERT INTO users (id, email, password_hash, full_name, must_change_password) VALUES "
                f"(2,'{HEAD_CS}','{pw}','Trưởng CS',0),(3,'{GV_CS}','{pw}','Giảng viên CS',0),"
                f"(4,'{GV_CE}','{pw}','Giảng viên CE',0),(5,'{HEAD_CE}','{pw}','Trưởng CE',0),(6,'{STAFF}','{pw}','Giáo vụ',0),"
                f"(10,'{SV_A}','{pw}','Sinh viên A',0),(11,'{SV_B}','{pw}','Sinh viên B',0),(12,'{SV_C}','{pw}','Sinh viên C',0)",
                "INSERT INTO user_roles (user_id, role_id) VALUES (2,2),(2,3),(3,2),(4,2),(5,2),(5,3),(6,4),(10,1),(11,1),(12,1)",
                "INSERT INTO lecturer_profiles (user_id, lecturer_code, expertise, department_id) VALUES "
                "(2,'GV01','Đồ thị',1),(3,'GV02','Thị giác máy tính',1),(4,'GV03','IoT',2),(5,'GV04','Viễn thám',2)",
                "INSERT INTO student_profiles (user_id, student_code, department_id) VALUES (10,'20224001',1),(11,'20224002',1),(12,'20234003',2)",
                f"INSERT INTO semesters (id, code, name, start_date, end_date, is_current) VALUES "
                f"(1,'20261','Học kỳ 2026.1','{today - timedelta(days=90)}','{today + timedelta(days=90)}',1)",
                "INSERT INTO thesis_periods (id, semester_id, name) VALUES (1,1,'Đợt ĐATN HK 2026.1')",
                "INSERT INTO period_milestones (period_id, type, name, start_at, end_at) VALUES "
                "(1,'TOPIC_PROPOSAL','GV đề xuất đề tài','2000-01-01 00:00:00','2000-01-02 00:00:00'),"
                "(1,'TOPIC_REGISTRATION','Sinh viên đăng ký đề tài','2000-01-03 00:00:00','2000-01-04 00:00:00')",
                "INSERT INTO faculties (id, code, name) VALUES (1,'KHMT','Khoa học máy tính')",
                "INSERT INTO topic_themes (id, code, name, faculty_id, is_active) VALUES "
                "(1,'AI','AI',1,1),(2,'OFF','Inactive',1,0),(3,'NONE','Unassigned',NULL,1)",
                "INSERT INTO topics (id, period_id, department_id, lecturer_id, title, description, max_students, status) VALUES "
                "(1,1,1,3,'Đề tài một chỗ','Mô tả đề tài một chỗ cho sinh viên',1,'APPROVED'),"
                "(2,1,1,3,'Đề tài hai chỗ','Mô tả đề tài hai chỗ cho sinh viên',2,'APPROVED'),"
                "(3,1,2,4,'Đề tài khoa CE','Mô tả đề tài thuộc khoa kỹ thuật',1,'APPROVED'),"
                "(4,1,1,3,'Đề tài chờ duyệt','Mô tả đề tài đang chờ bộ môn duyệt',2,'PENDING_APPROVAL')",
            ]:
                db.execute(text(stmt))
            db.commit()

    def _windows(self, proposal: str, registration: str):
        """Đặt mốc: 'open' | 'closed' | 'upcoming' (ghi thẳng DB, bỏ qua kiểm tra thứ tự của Sprint 2)."""
        now = datetime.now()
        spans = {
            "open": (now - timedelta(days=1), now + timedelta(days=1)),
            "closed": (now - timedelta(days=3), now - timedelta(days=2)),
            "upcoming": (now + timedelta(days=2), now + timedelta(days=3)),
        }
        with self.SessionLocal() as db:
            for type_, state in (("TOPIC_PROPOSAL", proposal), ("TOPIC_REGISTRATION", registration)):
                start, end = spans[state]
                db.execute(
                    text("UPDATE period_milestones SET start_at = :s, end_at = :e WHERE type = :t"),
                    {"s": start.strftime(FMT), "e": end.strftime(FMT), "t": type_},
                )
            db.commit()

    # ---------- Gọi API ----------
    def call(self, who: str, method: str, path: str, body=None):
        if who not in self.tokens:
            code, data, _ = self.client.request("POST", "/api/auth/login", json_body={"email": who, "password": "Password@123"})
            self.assertEqual(code, 200, data)
            self.tokens[who] = data["access_token"]
        code, data, _ = self.client.request(method, path, json_body=body, headers={"Authorization": f"Bearer {self.tokens[who]}"})
        return code, data

    def regs_of(self, email: str) -> dict[int, dict]:
        code, data = self.call(email, "GET", "/api/registrations/me")
        self.assertEqual(code, 200, data)
        return {r["topic_id"]: r for r in data["registrations"]}

    def reg_id(self, student_email: str, topic_id: int) -> int:
        return self.regs_of(student_email)[topic_id]["id"]

    def notifications(self, user_id: int) -> list[str]:
        with self.SessionLocal() as db:
            return list(db.execute(text("SELECT type FROM notifications WHERE user_id = :u ORDER BY id"), {"u": user_id}).scalars())

    def test_archive_protects_period_topics_and_registrations(self):
        self._windows("closed", "open")
        self.assertEqual(self.call(SV_A, "PUT", "/api/registrations/me", {"preferences": [{"topic_id": 1}]})[0], 200)
        reg = f"/api/registrations/{self.reg_id(SV_A, 1)}"
        with self.SessionLocal() as db:
            db.execute(text("UPDATE semesters SET is_current=0, end_date='2001-01-01', start_date='2000-01-01'"))
            db.commit()

        semester = {"code": "20261", "name": "Kích hoạt lại", "start_date": "2000-01-01",
                    "end_date": "2001-01-01", "is_current": True}
        self.assertEqual(self.call(HEAD_CE, "POST", "/api/topics/4/review", {"decision": "APPROVED"})[0], 403)
        assert_archived_writes_blocked(self, [
            (STAFF, "PUT", "/api/semesters/1", semester),
            (STAFF, "POST", "/api/semesters/1/periods", {"name": "Đợt mới"}),
            (STAFF, "PUT", "/api/periods/1", {"name": "Đổi tên"}),
            (GV_CS, "DELETE", "/api/topics/4", None),
            (HEAD_CS, "POST", "/api/topics/4/review", {"decision": "APPROVED"}),
            (SV_A, "POST", reg + "/cancel", None),
            (GV_CS, "POST", reg + "/decision", {"decision": "APPROVED"}),
            (GV_CS, "POST", reg + "/decision", {"decision": "REJECTED", "note": "Không phù hợp"}),
        ], ["semesters", "thesis_periods", "period_milestones", "topics", "topic_reviews",
            "topic_registrations", "thesis_projects", "notifications"])

        # Học kỳ tương lai chưa kích hoạt vẫn được chuẩn bị đợt.
        code, future = self.call(STAFF, "POST", "/api/semesters", {
            "code": "20991", "name": "Kỳ mới", "start_date": "2099-01-01", "end_date": "2099-06-01",
        })
        self.assertEqual(code, 201, future)
        self.assertEqual(self.call(STAFF, "POST", f"/api/semesters/{future['id']}/periods", {"name": "Đợt mới"})[0], 201)

    # =================================================================
    # S3.1 — Đề xuất & duyệt đề tài
    # =================================================================
    def test_theme_required_on_create_and_edit(self):
        self._windows("open", "upcoming")
        status, themes = self.call(GV_CS, "GET", "/api/topics/themes")
        self.assertEqual(status, 200)
        self.assertEqual([(t["id"], t["faculty_code"]) for t in themes], [(1, "KHMT")])
        body = {"title": "Đề tài kiểm thử", "description": "Kiểm tra dữ liệu chủ đề khi lưu đề tài"}
        for method, path in [("POST", "/api/topics"), ("PUT", "/api/topics/4")]:
            self.assertEqual(self.call(GV_CS, method, path, body)[0], 422)
            for theme, expected in [(None, 422), (0, 422), (-1, 422), (True, 422), (99, 400), (2, 400), (3, 400)]:
                with self.subTest(method=method, theme=theme):
                    self.assertEqual(self.call(GV_CS, method, path, dict(body, theme_id=theme))[0], expected)
        with self.SessionLocal() as db:
            self.assertEqual(db.execute(text("SELECT COUNT(*) FROM topics")).scalar_one(), 4)
            self.assertIsNone(db.execute(text("SELECT theme_id FROM topics WHERE id=4")).scalar_one())

    def test_invalid_theme_blocks_only_approval(self):
        self._windows("open", "upcoming")
        path = "/api/topics/4/review"
        for theme in (None, 2, 3):
            with self.SessionLocal() as db:
                db.execute(text("UPDATE topics SET theme_id=:theme WHERE id=4"), {"theme": theme})
                db.commit()
            status, error = self.call(HEAD_CS, "POST", path, {"decision": "APPROVED"})
            self.assertEqual(status, 400, error)
            self.assertIn("cập nhật chủ đề", error["detail"])
        with self.SessionLocal() as db:
            self.assertEqual(db.execute(text("SELECT COUNT(*) FROM topic_reviews")).scalar_one(), 0)
            self.assertEqual(db.execute(text("SELECT status FROM topics WHERE id=4")).scalar_one(), "PENDING_APPROVAL")
        self.assertNotIn("TOPIC_REVIEWED", self.notifications(3))
        self.assertEqual(self.call(HEAD_CS, "POST", path, {"decision": "REJECTED", "note": "Thiếu khoa"})[0], 200)

    def test_topic_proposal_review_and_resubmit(self):
        self._windows("open", "upcoming")
        new_topic = {"theme_id": 1, "title": "Nhận dạng cử chỉ", "description": "Nhận dạng ngôn ngữ cử chỉ hỗ trợ người khiếm thính",
                     "required_skills": "Python, PyTorch", "max_students": 2}

        # Chỉ giảng viên được đề xuất; dữ liệu sai trả 422 với thông báo tiếng Việt
        code, _ = self.call(SV_A, "POST", "/api/topics", new_topic)
        self.assertEqual(code, 403)
        code, data = self.call(GV_CS, "POST", "/api/topics", {**new_topic, "title": "Ngắn"})
        self.assertEqual(code, 422)
        self.assertIn("ít nhất 5 ký tự", str(data))
        code, data = self.call(GV_CS, "POST", "/api/topics", {**new_topic, "max_students": 9})
        self.assertEqual(code, 422)

        code, topic = self.call(GV_CS, "POST", "/api/topics", new_topic)
        self.assertEqual(code, 201, topic)
        self.assertEqual(topic["status"], "PENDING_APPROVAL")
        self.assertEqual(topic["department_id"], 1)
        self.assertEqual(topic["lecturer"]["expertise"], "Thị giác máy tính")
        self.assertIn("TOPIC_SUBMITTED", self.notifications(2))   # CNBM bộ môn 1 được báo
        self.assertNotIn("TOPIC_SUBMITTED", self.notifications(5))

        # CNBM bộ môn khác không duyệt được; từ chối / yêu cầu sửa phải có lý do
        code, _ = self.call(HEAD_CE, "POST", f"/api/topics/{topic['id']}/review", {"decision": "APPROVED"})
        self.assertEqual(code, 403)
        code, _ = self.call(GV_CS, "POST", f"/api/topics/{topic['id']}/review", {"decision": "APPROVED"})
        self.assertEqual(code, 403)
        code, _ = self.call(HEAD_CS, "POST", f"/api/topics/{topic['id']}/review", {"decision": "REVISION_REQUESTED", "note": "  "})
        self.assertEqual(code, 422)

        code, reviewed = self.call(HEAD_CS, "POST", f"/api/topics/{topic['id']}/review",
                                   {"decision": "REVISION_REQUESTED", "note": "Làm rõ tập dữ liệu"})
        self.assertEqual(code, 200, reviewed)
        self.assertEqual(reviewed["status"], "REVISION_REQUESTED")
        self.assertEqual(reviewed["reviews"][0]["note"], "Làm rõ tập dữ liệu")
        self.assertIn("TOPIC_REVIEWED", self.notifications(3))
        code, _ = self.call(HEAD_CS, "POST", f"/api/topics/{topic['id']}/review", {"decision": "APPROVED"})
        self.assertEqual(code, 409)   # không còn chờ duyệt

        code, mine = self.call(GV_CS, "GET", "/api/topics/mine")
        self.assertEqual(code, 200)
        self.assertEqual({t["title"] for t in mine["topics"]},
                         {"Đề tài một chỗ", "Đề tài hai chỗ", "Đề tài chờ duyệt", "Nhận dạng cử chỉ"})
        mine_new = next(t for t in mine["topics"] if t["id"] == topic["id"])
        self.assertEqual(mine_new["reviews"][0]["decision"], "REVISION_REQUESTED")

        # Hết mốc đề xuất: không tạo mới / sửa đề tài chờ duyệt, nhưng vẫn sửa được đề tài bị yêu cầu sửa
        self._windows("closed", "open")
        code, data = self.call(GV_CS, "POST", "/api/topics", new_topic)
        self.assertEqual(code, 400)
        self.assertIn("Ngoài thời gian đề xuất", data["detail"])
        code, _ = self.call(GV_CS, "PUT", "/api/topics/4", {**new_topic, "title": "Đề tài chờ duyệt (sửa)"})
        self.assertEqual(code, 400)
        code, resubmitted = self.call(GV_CS, "PUT", f"/api/topics/{topic['id']}", {**new_topic, "description": "Bổ sung tập dữ liệu VSL và cách đánh giá"})
        self.assertEqual(code, 200, resubmitted)
        self.assertEqual(resubmitted["status"], "PENDING_APPROVAL")

        # Giảng viên khác không sửa được; CNBM duyệt -> hiện trên danh sách cho sinh viên
        code, _ = self.call(GV_CE, "PUT", f"/api/topics/{topic['id']}", new_topic)
        self.assertEqual(code, 403)
        code, approved = self.call(HEAD_CS, "POST", f"/api/topics/{topic['id']}/review", {"decision": "APPROVED"})
        self.assertEqual(code, 200)
        self.assertEqual(len(approved["reviews"]), 2)
        code, catalog = self.call(SV_A, "GET", "/api/topics")
        self.assertEqual(code, 200)
        self.assertIn(topic["id"], [t["id"] for t in catalog["topics"]])
        self.assertNotIn(4, [t["id"] for t in catalog["topics"]])   # đề tài chưa duyệt không hiện
        self.assertEqual(catalog["period"]["registration"]["state"], "open")

        # Xoá: đề tài đã duyệt không xoá được; đề tài chờ duyệt chưa có đăng ký thì xoá được
        code, _ = self.call(GV_CS, "DELETE", f"/api/topics/{topic['id']}")
        self.assertEqual(code, 400)
        code, _ = self.call(GV_CS, "DELETE", "/api/topics/4")
        self.assertEqual(code, 204)

        # CNBM chỉ thấy đề tài bộ môn mình, kèm thống kê chỗ trong đề tài của bộ môn + sinh viên toàn trường chưa có đề tài
        code, review = self.call(HEAD_CS, "GET", "/api/topics/review")
        self.assertEqual(code, 200)
        self.assertTrue(all(t["department_id"] == 1 for t in review["topics"]))
        self.assertEqual({k: review["stats"][0][k] for k in ("seats_total", "seats_taken", "students_unassigned")},
                         {"seats_total": 5, "seats_taken": 0, "students_unassigned": 3})
        code, _ = self.call(GV_CS, "GET", "/api/topics/review")
        self.assertEqual(code, 403)

    # =================================================================
    # S3.2 — Sinh viên đăng ký nguyện vọng
    # =================================================================
    def test_pending_preference_in_archived_period(self):
        self._windows("closed", "open")
        with self.SessionLocal() as db:
            db.execute(text("INSERT INTO semesters (id,code,name,start_date,end_date,is_current) "
                            "VALUES (2,'20001','Archived','2000-01-01','2000-06-01',0)"))
            db.execute(text("INSERT INTO thesis_periods (id,semester_id,name) VALUES (2,2,'Old')"))
            db.execute(text("INSERT INTO topics (id,period_id,department_id,lecturer_id,title,description,max_students,status) "
                            "VALUES (5,2,1,3,'Old topic','Old description',1,'APPROVED')"))
            old = db.execute(text("INSERT INTO topic_registrations (topic_id,student_id,preference_rank) "
                                  "VALUES (5,10,1)")).lastrowid
            db.commit()
        code, data = self.call(SV_A, "PUT", "/api/registrations/me", {"preferences": [{"topic_id": 1}]})
        self.assertEqual(code, 200, data)
        self.assertEqual(list(self.regs_of(SV_A)), [1])
        _, incoming = self.call(GV_CS, "GET", "/api/registrations/incoming")
        current = next(t for t in incoming["topics"] if t["id"] == 1)["registrations"][0]
        self.assertEqual(current["other_pending"], 0)
        self.assertEqual(self.call(SV_A, "POST", f"/api/registrations/{old}/cancel")[0], 409)
        self.assertEqual(self.call(GV_CS, "POST", f"/api/registrations/{current['id']}/decision",
                                   {"decision": "APPROVED"})[0], 200)
        with self.SessionLocal() as db:
            self.assertEqual(db.execute(text("SELECT status FROM topic_registrations WHERE id=:id"),
                                        {"id": old}).scalar_one(), "PENDING")

    def test_student_preferences_rules(self):
        self._windows("closed", "closed")
        code, data = self.call(SV_A, "PUT", "/api/registrations/me", {"preferences": [{"topic_id": 1}]})
        self.assertEqual(code, 400)
        self.assertIn("Ngoài thời gian đăng ký", data["detail"])
        code, state = self.call(SV_A, "GET", "/api/registrations/me")
        self.assertFalse(state["can_edit"])

        self._windows("closed", "open")
        too_many = [{"topic_id": i} for i in (1, 2, 3, 1)]
        code, _ = self.call(SV_A, "PUT", "/api/registrations/me", {"preferences": too_many})
        self.assertEqual(code, 422)
        code, _ = self.call(SV_A, "PUT", "/api/registrations/me", {"preferences": [{"topic_id": 1}, {"topic_id": 1}]})
        self.assertEqual(code, 422)
        code, _ = self.call(SV_A, "PUT", "/api/registrations/me", {"preferences": []})
        self.assertEqual(code, 422)
        code, _ = self.call(SV_A, "PUT", "/api/registrations/me", {"preferences": [{"topic_id": 1, "message": "x" * 251}]})
        self.assertEqual(code, 422)
        code, data = self.call(SV_A, "PUT", "/api/registrations/me", {"preferences": [{"topic_id": 4}]})
        self.assertEqual(code, 400)   # đề tài chưa duyệt
        code, _ = self.call(GV_CS, "PUT", "/api/registrations/me", {"preferences": [{"topic_id": 1}]})
        self.assertEqual(code, 403)

        # Lưu 3 nguyện vọng (khác khoa vẫn chọn được), rồi đổi thứ tự và bỏ bớt
        code, state = self.call(SV_A, "PUT", "/api/registrations/me", {"preferences": [
            {"topic_id": 1, "message": "Em có nền tảng OpenCV"}, {"topic_id": 2}, {"topic_id": 3}]})
        self.assertEqual(code, 200, state)
        self.assertEqual([(r["topic_id"], r["preference_rank"]) for r in state["registrations"]], [(1, 1), (2, 2), (3, 3)])
        self.assertEqual(state["registrations"][0]["message"], "Em có nền tảng OpenCV")

        code, state = self.call(SV_A, "PUT", "/api/registrations/me", {"preferences": [{"topic_id": 2}, {"topic_id": 1}]})
        self.assertEqual(code, 200)
        self.assertEqual([(r["topic_id"], r["preference_rank"]) for r in state["registrations"]], [(2, 1), (1, 2)])

        code, catalog = self.call(SV_A, "GET", "/api/topics")
        by_id = {t["id"]: t for t in catalog["topics"]}
        self.assertEqual(by_id[2]["my_registration"]["preference_rank"], 1)
        self.assertIsNone(by_id[3]["my_registration"])
        self.assertEqual(by_id[1]["pending_count"], 1)

        # Huỷ một nguyện vọng; huỷ lại / huỷ của người khác bị chặn
        reg1 = self.reg_id(SV_A, 1)
        code, state = self.call(SV_A, "POST", f"/api/registrations/{reg1}/cancel")
        self.assertEqual(code, 200)
        self.assertEqual(self.regs_of(SV_A)[1]["status"], "CANCELLED")
        code, _ = self.call(SV_A, "POST", f"/api/registrations/{reg1}/cancel")
        self.assertEqual(code, 400)
        code, _ = self.call(SV_B, "POST", f"/api/registrations/{self.reg_id(SV_A, 2)}/cancel")
        self.assertEqual(code, 404)

        # Đăng ký lại đề tài đã huỷ được (khoá trùng chỉ áp dụng cho nguyện vọng đang chờ)
        code, state = self.call(SV_A, "PUT", "/api/registrations/me", {"preferences": [{"topic_id": 2}, {"topic_id": 1}]})
        self.assertEqual(code, 200, state)
        pending = [r for r in state["registrations"] if r["status"] == "PENDING"]
        self.assertEqual([(r["topic_id"], r["preference_rank"]) for r in pending], [(2, 1), (1, 2)])

    # =================================================================
    # S3.3 — Giảng viên xét duyệt
    # =================================================================
    def test_lecturer_decisions_auto_cancel_and_full(self):
        self._windows("closed", "open")
        self.call(SV_A, "PUT", "/api/registrations/me", {"preferences": [{"topic_id": 1}, {"topic_id": 2}]})
        self.call(SV_B, "PUT", "/api/registrations/me", {"preferences": [{"topic_id": 1}, {"topic_id": 3}]})
        self.call(SV_C, "PUT", "/api/registrations/me", {"preferences": [{"topic_id": 2}, {"topic_id": 1}]})

        code, incoming = self.call(GV_CS, "GET", "/api/registrations/incoming")
        self.assertEqual(code, 200)
        t1 = next(t for t in incoming["topics"] if t["id"] == 1)
        # NV1 xếp trước NV2; ai đăng ký trước xếp trước
        self.assertEqual([(r["student_code"], r["preference_rank"]) for r in t1["registrations"]],
                         [("20224001", 1), ("20224002", 1), ("20234003", 2)])
        self.assertEqual(t1["registrations"][0]["other_pending"], 1)

        reg_a1, reg_b1, reg_c2 = self.reg_id(SV_A, 1), self.reg_id(SV_B, 1), self.reg_id(SV_C, 2)
        code, _ = self.call(GV_CE, "POST", f"/api/registrations/{reg_a1}/decision", {"decision": "APPROVED"})
        self.assertEqual(code, 404)   # không phải đề tài của mình
        code, _ = self.call(GV_CS, "POST", f"/api/registrations/{reg_b1}/decision", {"decision": "REJECTED"})
        self.assertEqual(code, 422)   # từ chối phải có lý do
        code, _ = self.call(SV_A, "POST", f"/api/registrations/{reg_a1}/decision", {"decision": "APPROVED"})
        self.assertEqual(code, 403)

        # Nhận A vào đề tài 1 chỗ: NV2 của A tự huỷ; đề tài đủ người -> B và C bị từ chối tự động
        code, incoming = self.call(GV_CS, "POST", f"/api/registrations/{reg_a1}/decision", {"decision": "APPROVED"})
        self.assertEqual(code, 200, incoming)
        t1 = next(t for t in incoming["topics"] if t["id"] == 1)
        self.assertTrue(t1["is_full"])
        regs_a = self.regs_of(SV_A)
        self.assertEqual(regs_a[1]["status"], "APPROVED")
        self.assertEqual(regs_a[2]["status"], "CANCELLED")
        self.assertIn("đã được nhận", regs_a[2]["decision_note"])
        self.assertEqual(self.regs_of(SV_B)[1]["status"], "REJECTED")
        self.assertEqual(self.regs_of(SV_B)[1]["decision_note"], "Đề tài đã đủ số lượng sinh viên")
        self.assertEqual(self.regs_of(SV_B)[3]["status"], "PENDING")   # nguyện vọng khác của B giữ nguyên
        self.assertEqual(self.regs_of(SV_C)[1]["status"], "REJECTED")
        self.assertIn("REGISTRATION_APPROVED", self.notifications(10))
        self.assertIn("REGISTRATION_REJECTED", self.notifications(11))

        with self.SessionLocal() as db:
            project = db.execute(text("SELECT id, advisor_id FROM thesis_projects WHERE topic_id = 1")).mappings().first()
            members = db.execute(text("SELECT student_id FROM thesis_project_members WHERE project_id = :p"), {"p": project["id"]}).scalars().all()
        self.assertEqual(project["advisor_id"], 3)
        self.assertEqual(list(members), [10])

        # Không xử lý lại được; A không đăng ký thêm được; B không chọn lại đề tài đã đủ
        code, _ = self.call(GV_CS, "POST", f"/api/registrations/{reg_a1}/decision", {"decision": "APPROVED"})
        self.assertEqual(code, 409)
        code, state = self.call(SV_A, "GET", "/api/registrations/me")
        self.assertFalse(state["can_edit"])
        self.assertEqual(state["accepted"]["topic_id"], 1)
        self.assertEqual(state["accepted"]["advisor_name"], "Giảng viên CS")
        code, _ = self.call(SV_A, "PUT", "/api/registrations/me", {"preferences": [{"topic_id": 2}]})
        self.assertEqual(code, 400)
        code, data = self.call(SV_B, "PUT", "/api/registrations/me", {"preferences": [{"topic_id": 1}]})
        self.assertEqual(code, 400)

        # Từ chối có lý do; sinh viên không chọn lại được đề tài đã bị từ chối
        code, _ = self.call(GV_CS, "POST", f"/api/registrations/{reg_c2}/decision", {"decision": "REJECTED", "note": "Cần kinh nghiệm C++"})
        self.assertEqual(code, 200)
        self.assertEqual(self.regs_of(SV_C)[2]["decision_note"], "Cần kinh nghiệm C++")
        code, data = self.call(SV_C, "PUT", "/api/registrations/me", {"preferences": [{"topic_id": 2}]})
        self.assertEqual(code, 400)
        self.assertIn("đã từ chối", data["detail"])

        # Đề tài 2 chỗ: nhận 1 người chưa đủ, các nguyện vọng khác vẫn chờ
        code, _ = self.call(SV_C, "PUT", "/api/registrations/me", {"preferences": [{"topic_id": 3}]})
        self.assertEqual(code, 200)
        reg_b3 = self.reg_id(SV_B, 3)
        code, incoming = self.call(GV_CE, "POST", f"/api/registrations/{reg_b3}/decision", {"decision": "APPROVED"})
        self.assertEqual(code, 200)
        self.assertEqual(self.regs_of(SV_C)[3]["status"], "REJECTED")   # đề tài 3 chỉ 1 chỗ

    def test_higher_preference_reviewed_first(self):
        """Phương án B: NV2 chỉ nhận được khi NV1 có kết quả, hoặc khi đã hết mốc đăng ký."""
        self._windows("closed", "open")
        # A: NV1 = đề tài 3 (GV CE), NV2 = đề tài 2 (GV CS). B: NV1 = đề tài 3, NV2 = đề tài 2.
        self.call(SV_A, "PUT", "/api/registrations/me", {"preferences": [{"topic_id": 3}, {"topic_id": 2}]})
        self.call(SV_B, "PUT", "/api/registrations/me", {"preferences": [{"topic_id": 1}, {"topic_id": 2}]})

        code, incoming = self.call(GV_CS, "GET", "/api/registrations/incoming")
        t2 = next(t for t in incoming["topics"] if t["id"] == 2)
        self.assertEqual({r["student_code"]: r["waiting_for_rank"] for r in t2["registrations"]},
                         {"20224001": 1, "20224002": 1})

        # GV CS chưa nhận được NV2 của A (NV1 ở GV CE còn chờ); từ chối thì vẫn được
        reg_a2 = self.reg_id(SV_A, 2)
        code, data = self.call(GV_CS, "POST", f"/api/registrations/{reg_a2}/decision", {"decision": "APPROVED"})
        self.assertEqual(code, 409)
        self.assertIn("còn NV1 đang chờ", data["detail"])

        # GV CE từ chối NV1 của A -> NV2 mở khoá, GV CS nhận được
        code, _ = self.call(GV_CE, "POST", f"/api/registrations/{self.reg_id(SV_A, 3)}/decision",
                            {"decision": "REJECTED", "note": "Cần kinh nghiệm phần cứng"})
        self.assertEqual(code, 200)
        code, incoming = self.call(GV_CS, "GET", "/api/registrations/incoming")
        t2 = next(t for t in incoming["topics"] if t["id"] == 2)
        a_row = next(r for r in t2["registrations"] if r["student_code"] == "20224001")
        self.assertIsNone(a_row["waiting_for_rank"])
        self.assertEqual(t2["registrations"][0]["student_code"], "20224001")   # nhận được ngay -> lên đầu
        code, _ = self.call(GV_CS, "POST", f"/api/registrations/{reg_a2}/decision", {"decision": "APPROVED"})
        self.assertEqual(code, 200)

        # Sinh viên tự huỷ NV1 cũng mở khoá NV2
        code, _ = self.call(SV_B, "POST", f"/api/registrations/{self.reg_id(SV_B, 1)}/cancel")
        self.assertEqual(code, 200)
        code, incoming = self.call(GV_CS, "GET", "/api/registrations/incoming")
        t2 = next(t for t in incoming["topics"] if t["id"] == 2)
        self.assertIsNone(next(r for r in t2["registrations"] if r["student_code"] == "20224002")["waiting_for_rank"])

        # Hết mốc đăng ký: bỏ quy tắc, NV2 nhận được dù NV1 còn chờ; NV1 tự huỷ
        self.call(SV_C, "PUT", "/api/registrations/me", {"preferences": [{"topic_id": 1}, {"topic_id": 2}]})
        reg_c2 = self.reg_id(SV_C, 2)
        code, _ = self.call(GV_CS, "POST", f"/api/registrations/{reg_c2}/decision", {"decision": "APPROVED"})
        self.assertEqual(code, 409)
        self._windows("closed", "closed")
        code, incoming = self.call(GV_CS, "GET", "/api/registrations/incoming")
        t2 = next(t for t in incoming["topics"] if t["id"] == 2)
        self.assertIsNone(next(r for r in t2["registrations"] if r["student_code"] == "20234003")["waiting_for_rank"])
        code, _ = self.call(GV_CS, "POST", f"/api/registrations/{reg_c2}/decision", {"decision": "APPROVED"})
        self.assertEqual(code, 200)
        self.assertEqual(self.regs_of(SV_C)[1]["status"], "CANCELLED")

    def test_head_assigns_students_without_topic(self):
        """
        PB-09 (hướng A): hết mốc đăng ký, CNBM xếp sinh viên TOÀN TRƯỜNG chưa có đề tài vào đề tài còn chỗ
        CỦA BỘ MÔN MÌNH; giáo vụ chỉ xem; hai CNBM chọn trùng thì người sau nhận 409 nói rõ ai đã phân công.
        """
        self._windows("closed", "open")
        self.call(SV_B, "PUT", "/api/registrations/me", {"preferences": [{"topic_id": 1}]})

        code, _ = self.call(GV_CS, "GET", "/api/assignments")
        self.assertEqual(code, 403)   # giảng viên thường không có trang này
        code, ov = self.call(HEAD_CS, "GET", "/api/assignments")
        self.assertEqual(code, 200)
        self.assertEqual(ov["scope"], "HEAD")
        self.assertEqual(ov["students_total"], 3)
        # Sinh viên toàn trường (cả sinh viên "khoa" CE), không lọc theo khoa của sinh viên
        self.assertEqual({s["student_code"]: s["registration_state"] for s in ov["students"]},
                         {"20224001": "NONE", "20224002": "PENDING", "20234003": "NONE"})
        self.assertEqual({t["id"] for t in ov["topics"]}, {1, 2})   # chỉ đề tài đã duyệt, còn chỗ, của bộ môn CS
        self.assertFalse(ov["can_assign"])
        self.assertIn("sau khi hết mốc đăng ký", ov["blocked_reason"])
        code, _ = self.call(HEAD_CS, "POST", "/api/assignments", {"student_id": 10, "topic_id": 1})
        self.assertEqual(code, 400)   # đợt đăng ký còn mở

        # Giáo vụ: cùng danh sách sinh viên, đề tài còn chỗ toàn trường, chỉ xem
        code, ov_staff = self.call(STAFF, "GET", "/api/assignments")
        self.assertEqual(code, 200)
        self.assertEqual(ov_staff["scope"], "STAFF")
        self.assertEqual(len(ov_staff["students"]), 3)
        self.assertEqual({t["id"] for t in ov_staff["topics"]}, {1, 2, 3})
        self.assertFalse(ov_staff["can_assign"])
        code, _ = self.call(STAFF, "POST", "/api/assignments", {"student_id": 10, "topic_id": 1})
        self.assertEqual(code, 403)

        self._windows("closed", "closed")
        code, ov_ce = self.call(HEAD_CE, "GET", "/api/assignments")
        self.assertEqual(len(ov_ce["students"]), 3)
        self.assertEqual({t["id"] for t in ov_ce["topics"]}, {3})
        code, _ = self.call(HEAD_CS, "POST", "/api/assignments", {"student_id": 10, "topic_id": 3})
        self.assertEqual(code, 403)   # đề tài khoa khác
        code, _ = self.call(HEAD_CS, "POST", "/api/assignments", {"student_id": 10, "topic_id": 4})
        self.assertEqual(code, 400)   # đề tài chưa duyệt

        # CNBM CS phân công A vào đề tài 1 chỗ: NV đang chờ của B vào đề tài này tự bị từ chối
        code, ov = self.call(HEAD_CS, "POST", "/api/assignments", {"student_id": 10, "topic_id": 1, "note": "Đã trao đổi với giảng viên"})
        self.assertEqual(code, 200, ov)
        self.assertEqual([s["student_code"] for s in ov["students"]], ["20224002", "20234003"])
        self.assertEqual(next(s for s in ov["students"] if s["student_code"] == "20224002")["registration_state"], "NO_RESULT")
        self.assertNotIn(1, [t["id"] for t in ov["topics"]])
        self.assertEqual(self.regs_of(SV_B)[1]["decision_note"], "Đề tài đã đủ số lượng sinh viên")
        code, state = self.call(SV_A, "GET", "/api/registrations/me")
        self.assertEqual(state["accepted"]["topic_id"], 1)
        self.assertEqual(state["registrations"][0]["decision_note"], "Chủ nhiệm bộ môn phân công: Đã trao đổi với giảng viên")
        self.assertIn("TOPIC_ASSIGNED", self.notifications(10))
        self.assertIn("TOPIC_ASSIGNED", self.notifications(3))   # giảng viên hướng dẫn được báo
        code, incoming = self.call(GV_CS, "GET", "/api/registrations/incoming")
        self.assertEqual(next(t for t in incoming["topics"] if t["id"] == 1)["approved_count"], 1)

        # CNBM CE chọn trùng A (danh sách cũ): 409 nói rõ đề tài + người phân công
        code, data = self.call(HEAD_CE, "POST", "/api/assignments", {"student_id": 10, "topic_id": 3})
        self.assertEqual(code, 409)
        self.assertIn("đã được phân công vào đề tài \"Đề tài một chỗ\" bởi Trưởng CS", data["detail"])
        code, _ = self.call(HEAD_CS, "POST", "/api/assignments", {"student_id": 11, "topic_id": 1})
        self.assertEqual(code, 409)   # đề tài đã đủ

        # CNBM CE xếp được sinh viên "khoa" CS (B) vào đề tài của bộ môn CE — không phân công theo khoa sinh viên
        code, ov_ce = self.call(HEAD_CE, "POST", "/api/assignments", {"student_id": 11, "topic_id": 3})
        self.assertEqual(code, 200)
        self.assertEqual([s["student_code"] for s in ov_ce["students"]], ["20234003"])
        with self.SessionLocal() as db:
            advisor = db.execute(text("SELECT advisor_id FROM thesis_projects WHERE topic_id = 3")).scalar()
        self.assertEqual(advisor, 4)   # GVHD là giảng viên của đề tài, không phải CNBM

        # Thống kê của CNBM: chỗ trong đề tài của bộ môn + sinh viên toàn trường chưa có đề tài
        code, review = self.call(HEAD_CS, "GET", "/api/topics/review")
        self.assertEqual({k: review["stats"][0][k] for k in ("seats_total", "seats_taken", "students_unassigned")},
                         {"seats_total": 3, "seats_taken": 1, "students_unassigned": 1})

    def test_requires_current_period(self):
        with self.SessionLocal() as db:
            db.execute(text("UPDATE semesters SET is_current = 0"))
            db.commit()
        code, data = self.call(SV_A, "GET", "/api/topics")
        self.assertEqual(code, 404)
        self.assertIn("chưa có đợt đồ án", data["detail"])


if __name__ == "__main__":
    unittest.main()
