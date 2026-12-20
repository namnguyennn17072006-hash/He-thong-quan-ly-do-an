"""
Unit test Sprint 5 (theo docs/sprint5_backlog.md):
- S5.1 Giáo vụ lập hội đồng: 3–5 thành viên, 1 chủ tịch, 1 thư ký (R3); đồ án đủ điều kiện, tối đa 10 (R4);
  phản biện khác GVHD (R5); GVHD không ngồi hội đồng (R6); tự xếp lượt 40 phút, bỏ giờ nghỉ trưa (R7);
  trùng phòng / giảng viên / phản biện (R8); Chủ nhiệm khoa chốt, mở lại (CNBM chỉ xem); giáo vụ hủy (R9–R11)
- S5.2 Lịch bảo vệ: sinh viên chỉ thấy khi đã chốt (R12); giảng viên thấy vai trò của mình (R13)
- S5.3 Chấm điểm: đúng người chấm (R15, R16), điểm 0–10 (R14), điểm bảo vệ = trung bình thành viên (R17),
  điểm đồ án = trung bình 3 đầu điểm (R18), chủ tịch chốt điểm, Chủ nhiệm khoa mở khóa (R19)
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

try:
    from test_api import SCHEMA_SQL, ASGIClient
except ImportError:
    from tests.test_api import SCHEMA_SQL, ASGIClient

FMT = "%Y-%m-%d %H:%M:%S"

HEAD = "head@demo.edu.vn"     # id 2: GV + CNBM bộ môn 1
GV3 = "gv3@demo.edu.vn"       # id 3: GVHD đồ án 1 và 4
GV4 = "gv4@demo.edu.vn"       # id 4: GVHD đồ án 2
GV5 = "gv5@demo.edu.vn"       # id 5: GVHD đồ án 3
GV7 = "gv7@demo.edu.vn"       # id 7: giảng viên bộ môn 2
STAFF = "staff@demo.edu.vn"   # id 6: giáo vụ
DEAN = "dean@demo.edu.vn"     # id 15: Chủ nhiệm khoa KHMT (chủ đề 1 Blockchain: đồ án 1, 2)
DEAN2 = "dean2@demo.edu.vn"   # id 16: Chủ nhiệm khoa KTMT (chủ đề 2 AIoT: đồ án 3, 4)
SV10, SV11, SV12, SV13, SV14 = (f"sv{i}@sis.demo.edu.vn" for i in (10, 11, 12, 13, 14))


class Sprint5Tests(unittest.TestCase):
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
        self.tokens: dict[str, str] = {}
        self.day = date.today() + timedelta(days=21)   # ngày họp hội đồng, nằm trong mốc bảo vệ
        self._seed()

    def tearDown(self):
        app.dependency_overrides.clear()
        self.engine.dispose()

    def _seed(self):
        pw = self.pw
        today = date.today()
        win_start = datetime.combine(today + timedelta(days=20), datetime.min.time())
        win_end = datetime.combine(today + timedelta(days=24), datetime.max.time().replace(microsecond=0))
        with self.SessionLocal() as db:
            for stmt in [
                "INSERT INTO roles (id, code, name) VALUES (1,'STUDENT','SV'),(2,'LECTURER','GV'),(3,'HEAD_OF_DEPT','CNBM'),(4,'ACADEMIC_STAFF','GVu'),(5,'ADMIN','Admin'),(6,'HEAD_OF_FACULTY','CNK')",
                "INSERT INTO departments (id, code, name) VALUES (1,'CS','Bộ môn An ninh mạng'),(2,'CE','Bộ môn Hệ thống nhúng')",
                "INSERT INTO users (id, email, password_hash, full_name, must_change_password) VALUES "
                f"(2,'{HEAD}','{pw}','Chủ nhiệm',0),(3,'{GV3}','{pw}','Giảng viên Ba',0),(4,'{GV4}','{pw}','Giảng viên Bốn',0),"
                f"(5,'{GV5}','{pw}','Giảng viên Năm',0),(6,'{STAFF}','{pw}','Giáo vụ',0),(7,'{GV7}','{pw}','Giảng viên Bảy',0),"
                f"(8,'gv8@demo.edu.vn','{pw}','Giảng viên Tám',0),(9,'gv9@demo.edu.vn','{pw}','Giảng viên Chín',0),"
                f"(10,'{SV10}','{pw}','Sinh viên Mười',0),(11,'{SV11}','{pw}','Sinh viên Mười Một',0),"
                f"(12,'{SV12}','{pw}','Sinh viên Mười Hai',0),(13,'{SV13}','{pw}','Sinh viên Mười Ba',0),"
                f"(14,'{SV14}','{pw}','Sinh viên Mười Bốn',0),(15,'{DEAN}','{pw}','Chủ nhiệm khoa KHMT',0),(16,'{DEAN2}','{pw}','Chủ nhiệm khoa KTMT',0)",
                "INSERT INTO user_roles (user_id, role_id) VALUES (2,2),(2,3),(3,2),(4,2),(5,2),(6,4),(7,2),(8,2),(9,2),(10,1),(11,1),(12,1),(13,1),(14,1),(15,6),(16,6)",
                "INSERT INTO lecturer_profiles (user_id, lecturer_code, department_id) VALUES "
                "(2,'GV02',1),(3,'GV03',1),(4,'GV04',1),(5,'GV05',2),(7,'GV07',2),(8,'GV08',2),(9,'GV09',2)",
                "INSERT INTO student_profiles (user_id, student_code, department_id) VALUES "
                "(10,'20224010',1),(11,'20224011',1),(12,'20224012',1),(13,'20224013',2),(14,'20224014',2)",
                f"INSERT INTO semesters (id, code, name, start_date, end_date, is_current) VALUES "
                f"(1,'20261','Học kỳ 2026.1','{today - timedelta(days=90)}','{today + timedelta(days=90)}',1)",
                "INSERT INTO thesis_periods (id, semester_id, name) VALUES (1,1,'Đợt ĐATN HK 2026.1')",
                f"INSERT INTO period_milestones (period_id, type, name, start_at, end_at) VALUES "
                f"(1,'DEFENSE','Bảo vệ trước hội đồng','{win_start.strftime(FMT)}','{win_end.strftime(FMT)}')",
                "INSERT INTO rooms (id, code, name) VALUES (1,'D6-101','Phòng D6-101'),(2,'D9-301','Phòng D9-301')",
                "INSERT INTO faculties (id, code, name, head_id) VALUES (1,'KHMT','Khoa Khoa học Máy tính',15),(2,'KTMT','Khoa Kỹ thuật Máy tính',16)",
                "INSERT INTO topic_themes (id, code, name, faculty_id) VALUES (1,'BC','Blockchain',1),(2,'IOT','AIoT',2)",
                "INSERT INTO topics (id, period_id, department_id, lecturer_id, theme_id, title, description, max_students, status) VALUES "
                "(1,1,1,3,1,'Đề tài Một','Mô tả đề tài một đủ dài',2,'CLOSED'),(2,1,1,4,1,'Đề tài Hai','Mô tả đề tài hai đủ dài',1,'CLOSED'),"
                "(3,1,2,5,2,'Đề tài Ba','Mô tả đề tài ba đủ dài',1,'CLOSED'),(4,1,1,3,2,'Đề tài Bốn','Mô tả đề tài bốn đủ dài',1,'CLOSED')",
                "INSERT INTO thesis_projects (id, topic_id, period_id, advisor_id, status) VALUES "
                "(1,1,1,3,'ELIGIBLE_FOR_DEFENSE'),(2,2,1,4,'ELIGIBLE_FOR_DEFENSE'),(3,3,1,5,'ELIGIBLE_FOR_DEFENSE'),(4,4,1,3,'IN_PROGRESS')",
                "INSERT INTO thesis_project_members (project_id, student_id, period_id) VALUES (1,10,1),(1,11,1),(2,12,1),(3,13,1),(4,14,1)",
                "INSERT INTO grade_rubrics (period_id, grader_role, name, weight) VALUES "
                "(1,'ADVISOR','HD',1),(1,'REVIEWER','PB',1),(1,'COUNCIL','HĐ',1)",
            ]:
                db.execute(text(stmt))
            db.commit()

    # ---------- Gọi API ----------
    def call(self, who: str, method: str, path: str, body=None):
        if who not in self.tokens:
            code, data, _ = self.client.request("POST", "/api/auth/login", json_body={"email": who, "password": "Password@123"})
            self.assertEqual(code, 200, data)
            self.tokens[who] = data["access_token"]
        code, data, _ = self.client.request(method, path, json_body=body, headers={"Authorization": f"Bearer {self.tokens[who]}"})
        return code, data

    def council_body(self, **over):
        """Hội đồng hợp lệ: đồ án 1 (GVHD 3, phản biện 4) và đồ án 2 (GVHD 4, phản biện 5). GVHD 3, 4 không ngồi hội đồng."""
        body = {
            "code": "hd01", "name": "Hội đồng An ninh mạng 01", "room_id": 1, "date": self.day.isoformat(),
            "start_time": "11:00", "end_time": "15:00", "slot_minutes": 40,
            "members": [{"lecturer_id": 2, "role": "CHAIR"}, {"lecturer_id": 5, "role": "SECRETARY"},
                        {"lecturer_id": 7, "role": "MEMBER"}],
            "sessions": [{"project_id": 1, "reviewer_id": 4}, {"project_id": 2, "reviewer_id": 5}],
        }
        body.update(over)
        return body

    def create(self, **over) -> dict:
        code, data = self.call(STAFF, "POST", "/api/councils", self.council_body(**over))
        self.assertEqual(code, 201, data)
        return data

    def notes(self, user_id: int) -> list[str]:
        with self.SessionLocal() as db:
            return list(db.execute(text("SELECT type FROM notifications WHERE user_id = :u ORDER BY id"), {"u": user_id}).scalars())

    def grade(self, who, project_id, student_id, role, score, submit=True):
        return self.call(who, "PUT", "/api/grading", {"project_id": project_id, "student_id": student_id, "role": role,
                                                      "score": score, "comment": "Nhận xét", "submit": submit})

    # =================================================================
    # S5.1 — Lập hội đồng
    # =================================================================
    def test_council_rules_and_schedule(self):
        bad = lambda body, msg, code=400: self.assertIn(msg, self._err(body, code))  # noqa: E731
        # R3
        bad(self.council_body(members=[{"lecturer_id": 2, "role": "CHAIR"}, {"lecturer_id": 7, "role": "SECRETARY"}]), "từ 3 đến 5")
        bad(self.council_body(members=[{"lecturer_id": 2, "role": "CHAIR"}, {"lecturer_id": 5, "role": "CHAIR"},
                                       {"lecturer_id": 7, "role": "MEMBER"}]), "đúng 1 Chủ tịch")
        # R6: GVHD đồ án 1 (id 3) không ngồi hội đồng có đồ án 1
        bad(self.council_body(members=[{"lecturer_id": 2, "role": "CHAIR"}, {"lecturer_id": 3, "role": "SECRETARY"},
                                       {"lecturer_id": 7, "role": "MEMBER"}]), "không được ngồi hội đồng")
        # R5
        bad(self.council_body(sessions=[{"project_id": 1, "reviewer_id": 3}]), "không được trùng GV hướng dẫn")
        # R4: đồ án chưa đủ điều kiện
        bad(self.council_body(sessions=[{"project_id": 4, "reviewer_id": 4}]), "chưa được GVHD xác nhận")
        # R2: ngoài mốc bảo vệ
        bad(self.council_body(date=(date.today() + timedelta(days=40)).isoformat()), "mốc bảo vệ")
        # R7: 2 lượt 40 phút từ 11:00, lượt 2 dời qua nghỉ trưa -> 13:30–14:10, quá giờ kết thúc 13:50
        bad(self.council_body(end_time="13:50"), "Không đủ thời gian")
        # R4: tối đa 10 đồ án
        bad(self.council_body(sessions=[{"project_id": i, "reviewer_id": 7} for i in range(1, 12)]), "tối đa 10", 422)
        # Giảng viên thường không tạo được (R1)
        code, _ = self.call(GV7, "POST", "/api/councils", self.council_body())
        self.assertEqual(code, 403)

        c = self.create()
        self.assertEqual(c["status"], "DRAFT")
        self.assertEqual(c["code"], "HD01")
        times = [(s["order_no"], s["start_at"][11:16], s["end_at"][11:16]) for s in c["sessions"]]
        # Lượt 2 rơi vào 11:40–12:20 (chồng giờ nghỉ trưa) -> dời sang 13:30
        self.assertEqual(times, [(1, "11:00", "11:40"), (2, "13:30", "14:10")])
        self.assertEqual([m["role"] for m in c["members"]], ["CHAIR", "SECRETARY", "MEMBER"])
        # R2: mã trùng trong đợt
        code, data = self.call(STAFF, "POST", "/api/councils", self.council_body(name="Hội đồng khác", room_id=2,
                                                                                 sessions=[]))
        self.assertEqual(code, 409, data)

    def _err(self, body, expected_code):
        code, data = self.call(STAFF, "POST", "/api/councils", body)
        self.assertEqual(code, expected_code, data)
        return data["detail"] if isinstance(data["detail"], str) else str(data["detail"])

    def test_schedule_conflicts(self):
        self.create()   # HĐ01: phòng 1, 11:00–15:00, thành viên 2, 5, 7; phản biện 4 (11:00–11:40), 5 (13:30–14:10)
        other = {"code": "HD02", "name": "Hội đồng 02", "start_time": "13:00", "end_time": "16:00"}
        # R8: trùng phòng
        code, data = self.call(STAFF, "POST", "/api/councils", self.council_body(**other, sessions=[]))
        self.assertEqual(code, 409, data)
        self.assertIn("Phòng D6-101", data["detail"])
        # R8: thành viên 2 đã ngồi HĐ01 cùng giờ
        code, data = self.call(STAFF, "POST", "/api/councils", self.council_body(**other, room_id=2, sessions=[],
            members=[{"lecturer_id": 2, "role": "CHAIR"}, {"lecturer_id": 3, "role": "SECRETARY"}, {"lecturer_id": 4, "role": "MEMBER"}]))
        self.assertEqual(code, 409, data)
        self.assertIn("HD01", data["detail"])
        # R4: đồ án 1 đã có lịch ở HĐ01
        members_b = [{"lecturer_id": 3, "role": "CHAIR"}, {"lecturer_id": 4, "role": "SECRETARY"}, {"lecturer_id": 2, "role": "MEMBER"}]
        code, data = self.call(STAFF, "POST", "/api/councils", self.council_body(
            code="HD02", name="Hội đồng 02", room_id=2, date=(self.day + timedelta(days=1)).isoformat(),
            members=[{"lecturer_id": 2, "role": "CHAIR"}, {"lecturer_id": 7, "role": "SECRETARY"}, {"lecturer_id": 5, "role": "MEMBER"}],
            sessions=[{"project_id": 1, "reviewer_id": 4}]))
        self.assertEqual(code, 409, data)
        self.assertIn("đã được xếp ở hội đồng HD01", data["detail"])
        # R8: phản biện 7 của đồ án 3 đang là thành viên HĐ01 cùng giờ (13:00–13:40); thành viên 3, 8, 9 rảnh
        members_free = [{"lecturer_id": 3, "role": "CHAIR"}, {"lecturer_id": 8, "role": "SECRETARY"}, {"lecturer_id": 9, "role": "MEMBER"}]
        code, data = self.call(STAFF, "POST", "/api/councils", self.council_body(
            code="HD02", name="Hội đồng 02", room_id=2, start_time="13:00", end_time="16:00", members=members_free,
            sessions=[{"project_id": 3, "reviewer_id": 7}]))
        self.assertEqual(code, 409, data)
        self.assertIn("GV phản biện Giảng viên Bảy", data["detail"])
        # R8: phản biện 4 đã phản biện đồ án 1 ở HĐ01 lúc 11:00–11:40
        code, data = self.call(STAFF, "POST", "/api/councils", self.council_body(
            code="HD02", name="Hội đồng 02", room_id=2, start_time="11:00", end_time="12:00", members=members_free,
            sessions=[{"project_id": 3, "reviewer_id": 4}]))
        self.assertEqual(code, 409, data)
        self.assertIn("11:00–11:40", data["detail"])
        # Hợp lệ: ngày khác
        code, data = self.call(STAFF, "POST", "/api/councils", self.council_body(
            code="HD02", name="Hội đồng 02", room_id=1, date=(self.day + timedelta(days=1)).isoformat(), members=members_b,
            sessions=[{"project_id": 3, "reviewer_id": 7}]))
        self.assertEqual(code, 201, data)

    def test_approve_reopen_cancel_and_visibility(self):
        c = self.create()
        cid = c["id"]
        path = "/api/projects/1/status"
        revoke = {"status": "IN_PROGRESS"}
        self.assertFalse(self.call(GV3, "GET", "/api/projects/1")[1]["can_revoke_eligibility"])
        self.assertEqual(self.call(GV3, "PATCH", path, revoke)[0], 409)
        # Sinh viên chưa thấy hội đồng nháp (R12); không xem được danh sách hội đồng
        code, data = self.call(SV10, "GET", "/api/defense/me")
        self.assertEqual((code, data["item"]), (200, None))
        self.assertEqual(self.call(SV10, "GET", "/api/councils")[0], 403)
        # Giáo vụ, CNBM không chốt được; Chủ nhiệm khoa chốt (R1, R9)
        self.assertEqual(self.call(STAFF, "POST", f"/api/councils/{cid}/approve")[0], 403)
        self.assertEqual(self.call(HEAD, "POST", f"/api/councils/{cid}/approve")[0], 403)
        code, data = self.call(DEAN, "POST", f"/api/councils/{cid}/approve")
        self.assertEqual(code, 200, data)
        self.assertEqual(data["status"], "APPROVED")
        self.assertFalse(data["can_edit"])
        self.assertEqual(self.call(GV3, "PATCH", path, revoke)[0], 409)
        # R11: thông báo sinh viên, GVHD, phản biện, thành viên
        for uid in (10, 11, 12, 3, 4, 5, 2, 7):
            self.assertIn("DEFENSE_SCHEDULED", self.notes(uid))
        self.assertNotIn("DEFENSE_SCHEDULED", self.notes(13))
        # Đã chốt thì khóa sửa (R10)
        code, data = self.call(STAFF, "PUT", f"/api/councils/{cid}", self.council_body())
        self.assertEqual(code, 409, data)
        # R12: sinh viên thấy lịch của mình
        code, data = self.call(SV10, "GET", "/api/defense/me")
        self.assertEqual(code, 200, data)
        item = data["item"]
        self.assertEqual(item["council"]["code"], "HD01")
        self.assertEqual(item["reviewer"]["full_name"], "Giảng viên Bốn")
        self.assertEqual(item["advisor"]["full_name"], "Giảng viên Ba")
        self.assertEqual([m["role"] for m in item["members"]], ["CHAIR", "SECRETARY", "MEMBER"])
        self.assertIsNone(item["result"])
        # R13: GV 4 là phản biện đồ án 1 và GVHD đồ án 2; GV 5 là thư ký + phản biện đồ án 2
        code, data = self.call(GV4, "GET", "/api/defense/me")
        roles = {s["project"]["id"]: s["my_roles"] for s in data["items"][0]["sessions"]}
        self.assertEqual(roles, {1: ["REVIEWER"], 2: ["ADVISOR"]})
        code, data = self.call(GV5, "GET", "/api/defense/me")
        roles = {s["project"]["id"]: s["my_roles"] for s in data["items"][0]["sessions"]}
        self.assertEqual(roles, {1: ["COUNCIL"], 2: ["REVIEWER"]})   # R16: phản biện không chấm điểm bảo vệ
        # Giảng viên không liên quan không xem được chi tiết hội đồng
        code, _ = self.call(GV3, "GET", f"/api/councils/{cid}")
        self.assertEqual(code, 200)   # GV3 là GVHD đồ án 1
        # Chủ nhiệm khoa mở lại -> Nháp, giáo vụ sửa được; chốt lại; giáo vụ hủy -> đồ án trở lại chưa có lịch
        code, data = self.call(DEAN, "POST", f"/api/councils/{cid}/reopen")
        self.assertEqual((code, data["status"]), (200, "DRAFT"))
        code, data = self.call(STAFF, "PUT", f"/api/councils/{cid}", self.council_body(sessions=[{"project_id": 1, "reviewer_id": 4}]))
        self.assertEqual((code, data["project_count"]), (200, 1))
        code, data = self.call(STAFF, "POST", f"/api/councils/{cid}/cancel")
        self.assertEqual((code, data["status"]), (200, "CANCELLED"))
        code, data = self.call(STAFF, "GET", "/api/councils/options")
        self.assertEqual({p["id"] for p in data["projects"]}, {1, 2, 3})
        # Hội đồng đã hủy không chốt được
        self.assertEqual(self.call(DEAN, "POST", f"/api/councils/{cid}/approve")[0], 409)
        self.assertTrue(self.call(GV3, "GET", "/api/projects/1")[1]["can_revoke_eligibility"])
        self.assertEqual(self.call(GV3, "PATCH", path, revoke)[0], 200)
        for uid in (10, 11):
            self.assertIn("PROJECT_ELIGIBILITY_REVOKED", self.notes(uid))

    def test_faculty_head_scope_and_head_of_dept_only_views(self):
        members = [{"lecturer_id": 2, "role": "CHAIR"}, {"lecturer_id": 8, "role": "SECRETARY"}, {"lecturer_id": 9, "role": "MEMBER"}]
        # R4b: khoa gắn với chủ đề -> không lẫn đồ án hai khoa (đồ án 1: Blockchain/KHMT, đồ án 3: AIoT/KTMT)
        code, data = self.call(STAFF, "POST", "/api/councils", self.council_body(
            members=members, sessions=[{"project_id": 1, "reviewer_id": 4}, {"project_id": 3, "reviewer_id": 7}]))
        self.assertEqual(code, 400, data)
        self.assertIn("một khoa", data["detail"])
        # Hội đồng KTMT (đồ án 3): chỉ Chủ nhiệm khoa KTMT nhận thông báo chờ chốt
        cid = self.create(members=members, sessions=[{"project_id": 3, "reviewer_id": 7}])["id"]
        self.assertEqual(self.notes(16), ["COUNCIL_PENDING"])
        self.assertEqual(self.notes(15), [])
        self.assertNotIn("COUNCIL_PENDING", self.notes(2))
        # CNBM xem được, không có nút, gọi API chốt -> 403
        code, data = self.call(HEAD, "GET", "/api/councils")
        self.assertEqual(code, 200, data)
        self.assertFalse(data["can_create"])
        head_view = next(c for c in data["councils"] if c["id"] == cid)
        self.assertEqual(head_view["faculty"]["code"], "KTMT")
        self.assertFalse(head_view["can_approve"] or head_view["can_edit"] or head_view["can_cancel"])
        self.assertEqual(self.call(HEAD, "POST", f"/api/councils/{cid}/approve")[0], 403)
        # Chủ nhiệm khoa KHMT: hội đồng khoa khác -> không có nút, gọi API -> 403
        code, data = self.call(DEAN, "GET", "/api/councils")
        self.assertEqual(data["headed_faculties"], [1])
        self.assertFalse(next(c for c in data["councils"] if c["id"] == cid)["can_approve"])
        code, data = self.call(DEAN, "POST", f"/api/councils/{cid}/approve")
        self.assertEqual(code, 403, data)
        self.assertIn("khoa bạn phụ trách", data["detail"])
        # Chủ nhiệm khoa KTMT: có nút chốt, không có nút sửa / hủy của giáo vụ
        code, dean_view = self.call(DEAN2, "GET", f"/api/councils/{cid}")
        self.assertTrue(dean_view["can_approve"])
        self.assertFalse(dean_view["can_edit"] or dean_view["can_cancel"])
        self.assertEqual(self.call(DEAN2, "PUT", f"/api/councils/{cid}", self.council_body())[0], 403)
        # Giáo vụ sửa -> báo lại Chủ nhiệm khoa KTMT
        code, data = self.call(STAFF, "PUT", f"/api/councils/{cid}", self.council_body(
            members=members, sessions=[{"project_id": 3, "reviewer_id": 4}]))
        self.assertEqual(code, 200, data)
        self.assertEqual(self.notes(16), ["COUNCIL_PENDING", "COUNCIL_PENDING"])
        code, data = self.call(DEAN2, "POST", f"/api/councils/{cid}/approve")
        self.assertEqual((code, data["status"]), (200, "APPROVED"))
        # Mở lại: CNBM, Chủ nhiệm khoa khác -> 403; Chủ nhiệm khoa KTMT được
        self.assertEqual(self.call(HEAD, "POST", f"/api/councils/{cid}/reopen")[0], 403)
        self.assertEqual(self.call(DEAN, "POST", f"/api/councils/{cid}/reopen")[0], 403)
        code, data = self.call(DEAN2, "POST", f"/api/councils/{cid}/reopen")
        self.assertEqual((code, data["status"]), (200, "DRAFT"))

    # =================================================================
    # S5.3 — Chấm điểm và chốt điểm
    # =================================================================
    def test_equal_roles_with_nonuniform_rubric_weights(self):
        cid = self.create()["id"]
        self.assertEqual(self.call(DEAN, "POST", f"/api/councils/{cid}/approve")[0], 200)
        with self.SessionLocal() as db:
            db.execute(text("UPDATE grade_rubrics SET weight=3 WHERE grader_role='COUNCIL'"))
            db.commit()

        def scores():
            code, data = self.call(HEAD, "GET", f"/api/councils/{cid}/scores")
            self.assertEqual(code, 200, data)
            return next(r for r in data["rows"] if r["student_id"] == 10)

        for who, role, score in [(GV3, "ADVISOR", 7), (GV4, "REVIEWER", 7),
                                 (HEAD, "COUNCIL", 7.44), (GV5, "COUNCIL", 7.45)]:
            self.assertEqual(self.grade(who, 1, 10, role, score)[0], 200)
        self.assertEqual(self.grade(GV7, 1, 10, "COUNCIL", 7.45, submit=False)[0], 200)
        draft = scores()
        self.assertFalse(draft["complete"])
        self.assertIsNone(draft["council_score"])
        self.assertIsNone(draft["final_score"])
        self.assertEqual(self.grade(GV7, 1, 10, "COUNCIL", 7.45)[0], 200)
        row = scores()
        self.assertEqual((row["council_score"], row["final_score"]), (7.45, 7.2))

    def test_grading_finalize_and_unlock(self):
        cid = self.create()["id"]
        # Chưa chốt lịch thì chưa chấm được
        self.assertEqual(self.grade(GV3, 1, 10, "ADVISOR", 8.5)[0], 403)
        self.assertEqual(self.call(DEAN, "POST", f"/api/councils/{cid}/approve")[0], 200)

        # R15: đúng người chấm; R16: phản biện không chấm điểm bảo vệ đồ án mình phản biện
        self.assertEqual(self.grade(GV3, 1, 10, "COUNCIL", 8)[0], 403)
        self.assertEqual(self.grade(GV5, 2, 12, "COUNCIL", 8)[0], 403)
        self.assertEqual(self.grade(GV7, 1, 10, "ADVISOR", 8)[0], 403)
        # R14: điểm 0–10
        self.assertEqual(self.grade(GV3, 1, 10, "ADVISOR", 11)[0], 422)

        # Lưu nháp: chưa tính vào điểm
        code, data = self.grade(GV3, 1, 10, "ADVISOR", 8.0, submit=False)
        self.assertEqual((code, data["status"]), (200, "DRAFT"))
        for who, pid, sid, role, score in [
            (GV3, 1, 10, "ADVISOR", 8.5), (GV3, 1, 11, "ADVISOR", 7.0),
            (GV4, 1, 10, "REVIEWER", 7.0), (GV4, 1, 11, "REVIEWER", 7.0),
            (GV4, 2, 12, "ADVISOR", 9.0), (GV5, 2, 12, "REVIEWER", 8.0),
            (HEAD, 1, 10, "COUNCIL", 8.0), (GV5, 1, 10, "COUNCIL", 8.5), (GV7, 1, 10, "COUNCIL", 9.0),
            (HEAD, 1, 11, "COUNCIL", 7.44), (GV5, 1, 11, "COUNCIL", 7.45),
            (HEAD, 2, 12, "COUNCIL", 9.0),
        ]:
            code, data = self.grade(who, pid, sid, role, score)
            self.assertEqual((code, data["status"]), (200, "SUBMITTED"), (who, pid, sid, role, data))

        # Sinh viên chưa thấy điểm khi chưa chốt
        self.assertIsNone(self.call(SV10, "GET", "/api/defense/me")[1]["item"]["result"])
        # Còn thiếu: GV7 chấm bảo vệ SV11, SV12 -> chưa chốt được; chỉ chủ tịch được chốt
        code, data = self.call(HEAD, "POST", f"/api/councils/{cid}/finalize")
        self.assertEqual(code, 400, data)
        self.assertIn("chưa đủ 3 đầu điểm", data["detail"])
        code, data = self.call(HEAD, "GET", f"/api/councils/{cid}/scores")
        row11 = next(r for r in data["rows"] if r["student_id"] == 11)
        self.assertEqual((row11["council_submitted"], row11["council_expected"]), (2, 3))
        row12 = next(r for r in data["rows"] if r["student_id"] == 12)
        self.assertEqual(row12["council_expected"], 2)   # GV5 là phản biện nên không tính
        self.assertFalse(data["council"]["can_finalize"])   # BUG-S5-03: còn thiếu điểm -> không hiện nút Chốt điểm
        self.assertEqual(self.grade(GV7, 1, 11, "COUNCIL", 7.45)[0], 200)
        self.assertEqual(self.grade(GV7, 2, 12, "COUNCIL", 8.0)[0], 200)
        self.assertEqual(self.call(GV7, "POST", f"/api/councils/{cid}/finalize")[0], 403)
        self.assertTrue(self.call(HEAD, "GET", f"/api/councils/{cid}/scores")[1]["council"]["can_finalize"])   # đủ điểm -> hiện nút

        code, data = self.call(HEAD, "POST", f"/api/councils/{cid}/finalize")
        self.assertEqual(code, 200, data)
        self.assertEqual(data["council"]["status"], "COMPLETED")
        finals = {r["student_id"]: r["final_score"] for r in data["rows"]}
        # SV11: 7.4466... → 7.45, (7 + 7 + 7.45) / 3 = 7.15 → 7.2.
        self.assertEqual(finals, {10: 8.0, 11: 7.2, 12: 8.5})
        published = self.call(SV11, "GET", "/api/defense/me")[1]["item"]["result"]
        self.assertEqual((published["council_score"], published["final_score"]), (7.45, 7.2))
        with self.SessionLocal() as db:
            self.assertEqual(set(db.execute(text("SELECT status FROM thesis_projects WHERE id IN (1, 2)")).scalars()), {"DEFENDED"})
            self.assertEqual(set(db.execute(text("SELECT status FROM grades")).scalars()), {"APPROVED"})
        self.assertIn("GRADE_PUBLISHED", self.notes(10))

        def grade_notes():
            status, notes = self.call(SV10, "GET", "/api/announcements")
            self.assertEqual(status, 200, notes)
            return [n for n in notes if n["ref_id"] == cid and n["type"].startswith("GRADE_")]

        publication, = grade_notes()
        self.assertIn("Lịch bảo vệ", publication["body"])
        self.assertNotIn("8.0", publication["body"])
        # Mô phỏng thông báo đã lưu trước FIX-04 và một hội đồng khác.
        with self.SessionLocal() as db:
            db.execute(text("UPDATE notifications SET body='Điểm đồ án của bạn: 8.0 (hội đồng cũ).' WHERE id=:id"),
                       {"id": publication["id"]})
            db.execute(text("INSERT INTO notifications (user_id,type,title,body,ref_type,ref_id) "
                            "VALUES (10,'GRADE_PUBLISHED','Khác','Giữ nguyên','DEFENSE_COUNCIL',999)"))
            db.commit()
        self.assertNotIn("8.0", grade_notes()[0]["body"])
        status, read = self.call(SV10, "POST", f"/api/announcements/{publication['id']}/read")
        self.assertEqual(status, 200, read)
        self.assertNotIn("8.0", read["body"])
        # Archive the semester temporarily to check published group means and student privacy.
        with self.SessionLocal() as db:
            original_end = db.execute(text("SELECT end_date FROM semesters WHERE id=1")).scalar_one()
            db.execute(text("UPDATE semesters SET is_current=0, end_date=:end WHERE id=1"),
                       {"end": date.today() - timedelta(days=2)})
            db.commit()

        self.assertEqual(self.call(DEAN2, "POST", f"/api/councils/{cid}/unlock")[0], 403)
        assert_archived_writes_blocked(self, [
            (DEAN, "POST", f"/api/councils/{cid}/unlock", None),
            (HEAD, "POST", f"/api/councils/{cid}/finalize", None),
            (STAFF, "POST", f"/api/councils/{cid}/cancel", None),
            (GV3, "PUT", "/api/grading", {"project_id": 1, "student_id": 10, "role": "ADVISOR", "score": 9}),
        ], ["grades", "defense_councils", "thesis_projects", "notifications"])

        # Even a legacy council pointing to a different, open period must not
        # change the archived projects attached to its defense sessions.
        with self.SessionLocal() as db:
            db.execute(text("INSERT INTO semesters (id,code,name,start_date,end_date,is_current) "
                            "VALUES (2,'20991','Kỳ mới','2099-01-01','2099-06-01',0)"))
            db.execute(text("INSERT INTO thesis_periods (id,semester_id,name) VALUES (2,2,'Đợt mới')"))
            db.execute(text("UPDATE defense_councils SET period_id=2 WHERE id=:id"), {"id": cid})
            db.commit()
        assert_archived_writes_blocked(self, [
            (DEAN, "POST", f"/api/councils/{cid}/unlock", None),
        ], ["grades", "defense_councils", "thesis_projects", "notifications"])
        with self.SessionLocal() as db:
            db.execute(text("UPDATE defense_councils SET period_id=1 WHERE id=:id"), {"id": cid})
            db.commit()

        def archive_scores(who):
            code, archive = self.call(who, "GET", "/api/semesters/1/archive")
            self.assertEqual(code, 200, archive)
            return {p["id"]: p["final_score"] for p in archive["projects"]}

        scores = archive_scores(GV3)
        self.assertEqual((scores[1], scores[2]), (7.6, 8.5))
        self.assertIsNone(archive_scores(SV10)[1])
        with self.SessionLocal() as db:
            db.execute(text("UPDATE grades SET status='SUBMITTED' WHERE student_id=11 AND grader_role='REVIEWER'"))
            db.commit()
        self.assertIsNone(archive_scores(GV3)[1])
        with self.SessionLocal() as db:
            db.execute(text("UPDATE grades SET status='APPROVED' WHERE student_id=11 AND grader_role='REVIEWER'"))
            db.execute(text("UPDATE semesters SET is_current=1, end_date=:end WHERE id=1"), {"end": original_end})
            db.commit()
        # R19: sinh viên thấy điểm; điểm đã chốt thì khóa
        result = self.call(SV10, "GET", "/api/defense/me")[1]["item"]["result"]
        self.assertEqual((result["final_score"], result["council_score"]), (8.0, 8.5))
        self.assertEqual(self.grade(GV3, 1, 10, "ADVISOR", 9)[0], 409)
        self.assertEqual(self.call(STAFF, "POST", f"/api/councils/{cid}/cancel")[0], 409)

        self.assertEqual(self.call(DEAN2, "POST", f"/api/councils/{cid}/unlock")[0], 403)   # Chủ nhiệm khoa khác khoa
        # CNBM không mở khóa được (R1); Chủ nhiệm khoa mở khóa -> sửa được, đồ án trở lại đủ điều kiện, chủ tịch nhận thông báo
        self.assertEqual(self.call(HEAD, "POST", f"/api/councils/{cid}/unlock")[0], 403)
        code, data = self.call(DEAN, "POST", f"/api/councils/{cid}/unlock")
        self.assertEqual((code, data["council"]["status"]), (200, "APPROVED"))
        self.assertIn("GRADE_UNLOCKED", self.notes(2))
        for uid in (10, 11, 12):
            self.assertEqual(self.notes(uid).count("GRADE_UNLOCKED"), 1)
        with self.SessionLocal() as db:
            history = db.execute(text("SELECT user_id, body, is_read FROM notifications "
                                      "WHERE type='GRADE_PUBLISHED' AND ref_id=:id"), {"id": cid}).all()
            self.assertEqual({uid: flag for uid, body, flag in history if "thu hồi" in body},
                             {10: 1, 11: 0, 12: 0})
            self.assertEqual(db.execute(text("SELECT body FROM notifications WHERE ref_id=999")).scalar_one(),
                             "Giữ nguyên")
        self.assertIsNone(self.call(SV10, "GET", "/api/defense/me")[1]["item"]["result"])
        self.assertEqual(self.grade(GV3, 1, 10, "ADVISOR", 9.0)[0], 200)
        self.assertIsNone(self.call(SV10, "GET", "/api/defense/me")[1]["item"]["result"])
        # Đã có điểm thì không mở lại / hủy hội đồng
        self.assertEqual(self.call(DEAN, "POST", f"/api/councils/{cid}/reopen")[0], 409)
        for cycle in (1, 2):
            self.assertEqual(self.call(HEAD, "POST", f"/api/councils/{cid}/finalize")[0], 200)
            result = self.call(SV10, "GET", "/api/defense/me")[1]["item"]["result"]
            self.assertEqual(result["final_score"], 8.2)
            notes = grade_notes()
            self.assertEqual(sum("thu hồi" in n["body"] for n in notes), cycle)
            self.assertEqual(sum("Lịch bảo vệ" in n["body"] for n in notes), 1)
            self.assertFalse(any("8.2" in n["body"] or "8.0" in n["body"] for n in notes))
            if cycle == 1:
                self.assertEqual(self.call(DEAN, "POST", f"/api/councils/{cid}/unlock")[0], 200)

    # =================================================================
    # Form hội đồng: chủ đề, lịch bận, gợi ý thành viên / phản biện
    # =================================================================
    def test_options_and_suggest(self):
        code, data = self.call(STAFF, "GET", "/api/councils/options")
        self.assertEqual(code, 200, data)
        self.assertEqual({p["id"]: p["theme_name"] for p in data["projects"]}, {1: "Blockchain", 2: "Blockchain", 3: "AIoT"})
        self.assertEqual([t["name"] for t in data["themes"]], ["AIoT", "Blockchain"])
        self.assertTrue(next(lec for lec in data["lecturers"] if lec["id"] == 2)["is_head"])
        self.assertEqual(data["busy"], [])

        body = {"date": self.day.isoformat(), "start_time": "08:00", "end_time": "11:40", "slot_minutes": 40,
                "member_count": 3, "project_ids": [1, 2]}
        code, data = self.call(STAFF, "POST", "/api/councils/suggest", body)
        self.assertEqual(code, 200, data)
        members = {m["lecturer_id"]: m["role"] for m in data["members"]}
        self.assertEqual(len(members), 3)
        self.assertFalse({3, 4} & set(members))            # R6: GVHD đồ án 1, 2 không ngồi hội đồng
        self.assertEqual(members.get(2), "CHAIR")          # CNBM được ưu tiên làm Chủ tịch
        self.assertEqual(sorted(members.values()), ["CHAIR", "MEMBER", "SECRETARY"])
        for s, advisor in zip(data["sessions"], (3, 4)):
            self.assertNotIn(s["reviewer_id"], (None, advisor))   # R5
        self.assertEqual([s["start_at"][11:16] for s in data["sessions"]], ["08:00", "08:40"])
        # Gợi ý dùng được ngay để lưu
        code, saved = self.call(STAFF, "POST", "/api/councils", self.council_body(
            start_time="08:00", end_time="11:40", members=[{"lecturer_id": k, "role": v} for k, v in members.items()],
            sessions=[{"project_id": s["project_id"], "reviewer_id": s["reviewer_id"]} for s in data["sessions"]]))
        self.assertEqual(code, 201, saved)

        # Lịch bận (R8): thành viên HĐ01 bận 08:00–11:40; phản biện bận đúng lượt của mình
        code, opts = self.call(STAFF, "GET", "/api/councils/options")
        self.assertEqual({(b["lecturer_id"], b["kind"]) for b in opts["busy"]},
                         {(k, "MEMBER") for k in members} | {(s["reviewer_id"], "REVIEWER") for s in data["sessions"]})
        self.assertEqual(sorted(p["id"] for p in opts["projects"]), [3])
        free = next(x for x in (8, 9, 7) if x not in members)
        busy_member = next(iter(members))
        code, data2 = self.call(STAFF, "POST", "/api/councils/suggest", dict(
            body, start_time="09:00", end_time="10:00", project_ids=[3],
            keep_members=[{"lecturer_id": free, "role": "CHAIR"}, {"lecturer_id": busy_member, "role": "SECRETARY"}]))
        self.assertEqual(code, 200, data2)
        members2 = {m["lecturer_id"]: m["role"] for m in data2["members"]}
        self.assertEqual(members2.get(free), "CHAIR")       # giữ người giáo vụ đã chọn khi còn hợp lệ
        self.assertNotIn(busy_member, members2)             # bỏ người đã chọn nhưng đang bận
        self.assertFalse(set(members) & set(members2))      # thành viên HĐ01 đang bận
        self.assertNotIn(5, members2)                       # GVHD đồ án 3
        busy_reviewers = {s["reviewer_id"] for s in data["sessions"] if s["start_at"][11:16] < "10:00"}
        self.assertNotIn(data2["sessions"][0]["reviewer_id"], busy_reviewers | {5} | set(members))
        # Không đủ người rảnh -> cảnh báo; đồ án đã có lịch -> 400
        code, data3 = self.call(STAFF, "POST", "/api/councils/suggest", dict(body, member_count=5, project_ids=[3]))
        self.assertEqual(code, 200, data3)
        self.assertTrue(data3["warnings"])
        self.assertEqual(self.call(STAFF, "POST", "/api/councils/suggest", dict(body, project_ids=[1]))[0], 400)
        self.assertEqual(self.call(GV3, "POST", "/api/councils/suggest", body)[0], 403)

    def test_topic_theme_in_sprint3(self):
        """Chủ đề đề tài: danh mục, GV chọn khi đề xuất (S3.1), hiện ở danh sách đề tài."""
        code, data = self.call(SV10, "GET", "/api/topics/themes")
        self.assertEqual((code, [t["code"] for t in data]), (200, ["IOT", "BC"]))
        with self.SessionLocal() as db:
            db.execute(text("INSERT INTO period_milestones (period_id, type, name, start_at, end_at) VALUES "
                            "(1,'TOPIC_PROPOSAL','Đề xuất',:s,:e)"),
                       {"s": datetime.now() - timedelta(days=1), "e": datetime.now() + timedelta(days=1)})
            db.commit()
        body = {"title": "Đề tài có chủ đề", "description": "Mô tả đề tài đủ hai mươi ký tự", "max_students": 1, "theme_id": 2}
        code, topic = self.call(GV7, "POST", "/api/topics", body)
        self.assertEqual((code, topic["theme_id"], topic["theme_name"]), (201, 2, "AIoT"), topic)
        code, data = self.call(GV7, "POST", "/api/topics", dict(body, theme_id=99))
        self.assertEqual(code, 400, data)

    def test_grading_list_for_lecturer(self):
        cid = self.create()["id"]
        self.call(DEAN, "POST", f"/api/councils/{cid}/approve")
        code, data = self.call(GV4, "GET", "/api/grading")
        self.assertEqual(code, 200, data)
        got = sorted((x["project"]["id"], x["student"]["id"], x["role"]) for x in data["items"])
        self.assertEqual(got, [(1, 10, "REVIEWER"), (1, 11, "REVIEWER"), (2, 12, "ADVISOR")])
        code, data = self.call(HEAD, "GET", "/api/grading")
        self.assertEqual(data["chair_council_ids"], [cid])
        self.assertEqual(sorted({x["role"] for x in data["items"]}), ["COUNCIL"])
        self.assertEqual(len(data["items"]), 3)   # 3 sinh viên
        # Sinh viên không vào được trang chấm điểm
        self.assertEqual(self.call(SV10, "GET", "/api/grading")[0], 403)


if __name__ == "__main__":
    unittest.main()
