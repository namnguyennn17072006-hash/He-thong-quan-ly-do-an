"""
Unit test Sprint 4 (theo sprint4_backlog.md & review):
- Đồ án, mốc tiến độ (kể cả tạo hàng loạt 1-20 & xóa kèm task R5), task, trạng thái quá hạn, chặn SV mở lại DONE (US3.1)
- Báo cáo tiến độ/cuối kỳ: bắt buộc ≥ 1 đính kèm (R7), kiểm tra nội dung thực PDF/DOCX, chỉ nộp lại khi REVISION_REQUESTED (Q11/R8),
  FINAL chỉ nộp trong mốc REPORT_SUBMISSION (Q15/R11), trạng thái nộp muộn (is_late), multipart + download cả prefix `uploads/` (US3.2)
- Phòng họp & lịch họp 1-1: chia slot 30 phút (Q7/R10), tối đa 1 lịch sắp diễn ra (Q14/R12), ẩn thông tin nhóm khác (R1),
  hủy trước ≥ 24 giờ trả 409 (Q3/R13), tái sử dụng dòng CANCELLED (Q13) (US3.3)
- Thông báo (đánh dấu đã đọc / đọc hết + project_id) & GET /api/progress/summary (S4.4)
"""
import asyncio
import base64
from datetime import date, datetime, timedelta
import io
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from urllib.parse import urlencode
import zipfile

from tests.archive_checks import assert_archived_writes_blocked
from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import settings
from app.core.security import hash_password
from app.db.session import get_db
from app.main import app

try:
    from test_api import ASGIClient, SCHEMA_SQL
except ImportError:
    from tests.test_api import ASGIClient, SCHEMA_SQL


FMT = "%Y-%m-%d %H:%M:%S"

ADMIN = "admin@demo.edu.vn"       # id 1
HEAD_CS = "head.cs@demo.edu.vn"   # id 2: LECTURER + HEAD_OF_DEPT khoa CS
GV_CS = "gv.cs@demo.edu.vn"       # id 3: LECTURER khoa CS
GV_CE = "gv.ce@demo.edu.vn"       # id 4: LECTURER khoa CE
STAFF = "staff@demo.edu.vn"       # id 6: ACADEMIC_STAFF
SV_A = "a@sis.demo.edu.vn"        # id 10: project 1 (nhóm cùng SV_B, GVHD = GV_CS)
SV_B = "b@sis.demo.edu.vn"        # id 11: project 1 (nhóm cùng SV_A, GVHD = GV_CS)
SV_C = "c@sis.demo.edu.vn"        # id 12: project 2 (GVHD = GV_CE)
SV_D = "d@sis.demo.edu.vn"        # id 13: project 3 (GVHD = GV_CS, nhóm khác)
SV_E = "e@sis.demo.edu.vn"        # id 14: chưa có đồ án


def make_valid_docx_bytes(text_content: str = "Demo DOCX") -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", "<Types></Types>")
        zf.writestr("word/document.xml", f"<w:document><w:body><w:p>{text_content}</w:p></w:body></w:document>")
    return buf.getvalue()


class RawASGIClient(ASGIClient):
    """Mở rộng ASGIClient để gửi multipart/binary thô và nhận dữ liệu nhị phân khi tải tệp."""

    def raw_request(
        self,
        method: str,
        path: str,
        *,
        body: bytes = b"",
        headers: dict[str, str] | None = None,
        query: dict[str, str] | None = None,
    ) -> tuple[int, dict | list | bytes | None, dict[str, str]]:
        return asyncio.run(self._raw_call(method, path, body=body, headers=headers, query=query))

    async def _raw_call(
        self,
        method: str,
        path: str,
        *,
        body: bytes = b"",
        headers: dict[str, str] | None = None,
        query: dict[str, str] | None = None,
    ):
        req_headers = [(b"host", b"testserver")]
        for key, value in (headers or {}).items():
            req_headers.append((key.lower().encode("latin-1"), value.encode("latin-1")))
        query_bytes = urlencode(query).encode("latin-1") if query else b""
        scope = {
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": method.upper(),
            "scheme": "http",
            "path": path,
            "raw_path": path.encode("latin-1"),
            "query_string": query_bytes,
            "headers": req_headers,
            "client": ("127.0.0.1", 12345),
            "server": ("testserver", 80),
        }
        sent = False
        done = asyncio.Event()
        status_code = 500
        resp_headers: dict[str, str] = {}
        chunks: list[bytes] = []

        async def receive():
            nonlocal sent
            if not sent:
                sent = True
                return {"type": "http.request", "body": body, "more_body": False}
            await done.wait()
            return {"type": "http.disconnect"}

        async def send(message):
            nonlocal status_code, resp_headers
            if message["type"] == "http.response.start":
                status_code = message["status"]
                resp_headers = {k.decode("latin-1"): v.decode("latin-1") for k, v in message.get("headers", [])}
            elif message["type"] == "http.response.body":
                chunks.append(message.get("body", b""))
                if not message.get("more_body", False):
                    done.set()

        await app(scope, receive, send)
        raw = b"".join(chunks)
        if not raw:
            return status_code, None, resp_headers
        if "application/json" in resp_headers.get("content-type", ""):
            return status_code, json.loads(raw.decode("utf-8")), resp_headers
        return status_code, raw, resp_headers


class Sprint4Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sqlite3.register_adapter(datetime, lambda dt: dt.strftime(FMT))
        sqlite3.register_adapter(date, lambda d: d.isoformat())
        cls.pw = hash_password("Password@123")

    def setUp(self):
        self._tmp_dir = tempfile.TemporaryDirectory()
        self._old_upload_dir = settings.upload_dir
        self._old_cancel_hours = settings.meeting_cancel_min_hours
        settings.upload_dir = self._tmp_dir.name
        settings.meeting_cancel_min_hours = 24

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
        self.client = RawASGIClient()
        self.tokens: dict[str, str] = {}
        self._seed()

    def tearDown(self):
        app.dependency_overrides.clear()
        self.engine.dispose()
        settings.upload_dir = self._old_upload_dir
        settings.meeting_cancel_min_hours = self._old_cancel_hours
        self._tmp_dir.cleanup()

    def _seed(self):
        pw = self.pw
        today = date.today()
        now = datetime.now()
        with self.SessionLocal() as db:
            for stmt in [
                "INSERT INTO roles (id, code, name) VALUES (1,'STUDENT','SV'),(2,'LECTURER','GV'),(3,'HEAD_OF_DEPT','CNBM'),(4,'ACADEMIC_STAFF','GVu'),(5,'ADMIN','Admin')",
                "INSERT INTO departments (id, code, name) VALUES (1,'CS','Khoa KHMT'),(2,'CE','Khoa KTMT')",
                "INSERT INTO users (id, email, password_hash, full_name, must_change_password) VALUES "
                f"(1,'{ADMIN}','{pw}','Quản trị',0),"
                f"(2,'{HEAD_CS}','{pw}','Trưởng CS',0),"
                f"(3,'{GV_CS}','{pw}','Giảng viên CS',0),"
                f"(4,'{GV_CE}','{pw}','Giảng viên CE',0),"
                f"(6,'{STAFF}','{pw}','Giáo vụ',0),"
                f"(10,'{SV_A}','{pw}','Sinh viên A',0),"
                f"(11,'{SV_B}','{pw}','Sinh viên B',0),"
                f"(12,'{SV_C}','{pw}','Sinh viên C',0),"
                f"(13,'{SV_D}','{pw}','Sinh viên D',0),"
                f"(14,'{SV_E}','{pw}','Sinh viên E',0)",
                "INSERT INTO user_roles (user_id, role_id) VALUES "
                "(1,5),(2,2),(2,3),(3,2),(4,2),(6,4),(10,1),(11,1),(12,1),(13,1),(14,1)",
                "INSERT INTO lecturer_profiles (user_id, lecturer_code, academic_title, department_id) VALUES "
                "(2,'GV02','PGS.TS',1),(3,'GV03','TS',1),(4,'GV04','TS',2)",
                "INSERT INTO student_profiles (user_id, student_code, class_name, cohort, department_id) VALUES "
                "(10,'20224001','IT-01','K67',1),"
                "(11,'20224002','IT-01','K67',1),"
                "(12,'20224003','CE-01','K67',2),"
                "(13,'20224004','IT-02','K67',1),"
                "(14,'20224005','IT-02','K67',1)",
                f"INSERT INTO semesters (id, code, name, start_date, end_date, is_current) VALUES (1,'2025-2','HK2 2025-2026','{today - timedelta(days=30)}','{today + timedelta(days=120)}',1)",
                "INSERT INTO thesis_periods (id, semester_id, name, description) VALUES (1,1,'Đợt 1 HK2','Đợt chính')",
                # Mốc REPORT_SUBMISSION ban đầu ở tương lai (chưa mở) để test R11
                f"INSERT INTO period_milestones (id, period_id, type, name, start_at, end_at) VALUES "
                f"(1,1,'REPORT_SUBMISSION','Nộp báo cáo cuối kỳ','{(now + timedelta(days=10)).strftime(FMT)}','{(now + timedelta(days=15)).strftime(FMT)}')",
                "INSERT INTO topics (id, period_id, department_id, lecturer_id, title, description, required_skills, max_students, status) VALUES "
                "(1,1,1,3,'Hệ thống gợi ý đề tài AI','Mô tả đề tài AI cho nhóm A-B','Python, FastAPI',2,'APPROVED'),"
                "(2,1,2,4,'Thiết kế mạch nhúng IoT','Mô tả đề tài IoT cho C','C, ESP32',1,'APPROVED'),"
                "(3,1,1,3,'Phân tích dữ liệu lớn','Mô tả đề tài BigData cho D','Spark, SQL',1,'APPROVED')",
                "INSERT INTO thesis_projects (id, topic_id, period_id, advisor_id, status) VALUES "
                "(1,1,1,3,'IN_PROGRESS'),(2,2,1,4,'IN_PROGRESS'),(3,3,1,3,'IN_PROGRESS')",
                "INSERT INTO thesis_project_members (project_id, student_id, period_id) VALUES "
                "(1,10,1),(1,11,1),(2,12,1),(3,13,1)",
                "INSERT INTO rooms (id, code, building, name, capacity, is_active) VALUES "
                "(1,'B1-301','Nhà B1','Phòng họp 301',12,1),"
                "(2,'B1-302','Nhà B1','Phòng họp 302',20,1),"
                "(3,'OLD-101','Nhà Cũ','Phòng bảo trì',10,0)",
            ]:
                db.execute(text(stmt))
            db.commit()

    def login(self, email: str) -> dict[str, str]:
        if email not in self.tokens:
            code, data, _ = self.client.request("POST", "/api/auth/login", json_body={"email": email, "password": "Password@123"})
            self.assertEqual(code, 200, data)
            self.tokens[email] = data["access_token"]
        return {"Authorization": f"Bearer {self.tokens[email]}"}

    def call(self, email: str, method: str, path: str, body=None, query=None):
        return self.client.request(method, path, json_body=body, headers=self.login(email), query=query)[:2]

    def notifications(self, user_id: int) -> list[str]:
        with self.SessionLocal() as db:
            return list(db.execute(text("SELECT type FROM notifications WHERE user_id = :u ORDER BY id"), {"u": user_id}).scalars())

    def test_archive_protects_progress_reports_and_meetings(self):
        start = datetime.now() + timedelta(days=3)
        slot_body = {"start_at": start.strftime(FMT), "end_at": (start + timedelta(minutes=30)).strftime(FMT),
                     "mode": "ONLINE", "meeting_link": "https://example.org/meet"}
        _, slot = self.call(GV_CS, "POST", "/api/meeting-slots", slot_body)
        meeting = f"/api/meeting-slots/{slot['id']}"
        self.assertEqual(self.call(SV_A, "POST", meeting + "/book", {})[0], 200)
        milestone = {"title": "Mốc tiến độ", "milestone_type": "WEEKLY", "due_date": start.date().isoformat()}
        _, ms = self.call(GV_CS, "POST", "/api/projects/1/milestones", milestone)
        _, task = self.call(GV_CS, "POST", "/api/projects/1/tasks",
                            {"title": "Chuẩn bị", "deadline": start.strftime(FMT), "assignee_id": 10})
        link = {"kind": "LINK", "url": "https://example.org/report"}
        body = {"milestone_id": ms["id"], "title": "Báo cáo", "attachments": [link]}
        _, report = self.call(SV_A, "POST", "/api/projects/1/reports", body)
        path = f"/api/reports/{report['id']}"
        with self.SessionLocal() as db:
            db.execute(text("UPDATE semesters SET is_current=0, end_date='2001-01-01', start_date='2000-01-01'"))
            db.commit()
        tables = ["tasks", "project_milestones", "progress_reports", "report_attachments",
                  "meeting_slots", "notifications", "thesis_projects"]
        assert_archived_writes_blocked(self, [
            (GV_CS, "POST", "/api/projects/1/milestones", milestone),
            (SV_A, "PATCH", f"/api/tasks/{task['id']}/status", {"status": "DONE"}),
            (SV_A, "POST", "/api/projects/1/reports", body),
            (SV_A, "POST", path + "/attachments", link),
            (GV_CS, "POST", path + "/review", {"decision": "APPROVED"}),
            (SV_A, "POST", meeting + "/cancel", None),
            (GV_CS, "DELETE", meeting, None),
            (GV_CS, "PUT", meeting, slot_body),
        ], tables)
        with self.SessionLocal() as db:
            db.execute(text("UPDATE meeting_slots SET status='CANCELLED'"))
            db.commit()
        assert_archived_writes_blocked(self, [(GV_CS, "POST", "/api/meeting-slots", slot_body)], tables)

    # -----------------------------------------------------------------
    # 1. Phân quyền, GET /api/projects/me & final_window (US3.1)
    # -----------------------------------------------------------------
    def test_project_visibility_rbac_and_me(self):
        code, res = self.call(SV_A, "GET", "/api/projects")
        self.assertEqual(code, 200, res)
        self.assertEqual([p["id"] for p in res["projects"]], [1])
        self.assertEqual(res["projects"][0]["pending_report_count"], 0)
        self.assertFalse(res["final_window"]["is_open"])

        code, me_a = self.call(SV_A, "GET", "/api/projects/me")
        self.assertEqual(code, 200, me_a)
        self.assertEqual(me_a["id"], 1)
        self.assertFalse(me_a["final_window"]["is_open"])

        # SV chưa có đề tài -> GET /api/projects/me trả 404
        self.assertEqual(self.call(SV_E, "GET", "/api/projects/me")[0], 404)

        code, res_gv = self.call(GV_CS, "GET", "/api/projects")
        self.assertEqual(code, 200)
        self.assertEqual([p["id"] for p in res_gv["projects"]], [1, 3])

        code, res_head = self.call(HEAD_CS, "GET", "/api/projects")
        self.assertEqual(code, 200)
        self.assertEqual([p["id"] for p in res_head["projects"]], [1, 3])
        code, res_mine = self.call(HEAD_CS, "GET", "/api/projects", query={"scope": "mine"})
        self.assertEqual(code, 200)
        self.assertEqual(res_mine["projects"], [])

        code, res_staff = self.call(STAFF, "GET", "/api/projects")
        self.assertEqual(code, 200)
        self.assertEqual([p["id"] for p in res_staff["projects"]], [1, 2, 3])

        # R1: chặn SV/GV ngoài đồ án
        self.assertEqual(self.call(SV_C, "GET", "/api/projects/1")[0], 403)
        self.assertEqual(self.call(GV_CE, "GET", "/api/projects/1")[0], 403)

    # -----------------------------------------------------------------
    # 2. Mốc (hàng loạt R3, xóa kèm task R5), Công việc & Q2/R6 (US3.1)
    # -----------------------------------------------------------------
    def test_milestones_bulk_tasks_reopen_guard_and_cascade_delete(self):
        due = (date.today() + timedelta(days=7)).isoformat()
        self.assertEqual(self.call(SV_A, "POST", "/api/projects/1/milestones", {"title": "Tuần 1", "due_date": due})[0], 403)

        # R3: tạo hàng loạt 1-20 mốc
        self.assertEqual(
            self.call(GV_CS, "POST", "/api/projects/1/milestones/bulk", {"milestone_type": "WEEKLY", "start_date": due, "count": 21})[0],
            422,
        )
        code, bulk_ms = self.call(
            GV_CS,
            "POST",
            "/api/projects/1/milestones/bulk",
            {"milestone_type": "WEEKLY", "start_date": due, "count": 3},
        )
        self.assertEqual(code, 201, bulk_ms)
        self.assertEqual([m["title"] for m in bulk_ms], ["Tuần 1", "Tuần 2", "Tuần 3"])

        # Tạo task quá hạn giao riêng cho SV_A + task nhóm chưa giao
        future_dl = (datetime.now() + timedelta(days=3)).strftime(FMT)
        past_dl = (datetime.now() - timedelta(hours=3)).strftime(FMT)
        self.assertEqual(
            self.call(GV_CS, "POST", "/api/projects/1/tasks", {"title": "Sai SV", "deadline": future_dl, "assignee_id": 12})[0],
            400,
        )

        code, t1 = self.call(
            GV_CS,
            "POST",
            "/api/projects/1/tasks",
            {"title": "Tài liệu đặc tả", "milestone_id": bulk_ms[0]["id"], "priority": "HIGH", "deadline": past_dl, "assignee_id": 10},
        )
        self.assertEqual(code, 201, t1)
        self.assertTrue(t1["is_overdue"])

        # C1: SV không được sửa hạn/tiêu đề task qua PUT
        self.assertEqual(self.call(SV_A, "PUT", f"/api/tasks/{t1['id']}", {"title": "Sửa lén", "deadline": future_dl})[0], 403)

        # SV_A đổi t1 sang DONE (lưu completed_at, hết quá hạn)
        code, t1_done = self.call(SV_A, "PATCH", f"/api/tasks/{t1['id']}/status", {"status": "DONE"})
        self.assertEqual(code, 200)
        self.assertFalse(t1_done["is_overdue"])
        self.assertIsNotNone(t1_done["completed_at"])

        # Q2 / R6: SV KHÔNG được mở lại task đã DONE (403); GV mở lại được (xóa completed_at)
        self.assertEqual(self.call(SV_A, "PATCH", f"/api/tasks/{t1['id']}/status", {"status": "IN_PROGRESS"})[0], 403)
        code, t1_reopened = self.call(GV_CS, "PATCH", f"/api/tasks/{t1['id']}/status", {"status": "IN_PROGRESS"})
        self.assertEqual(code, 200)
        self.assertIsNone(t1_reopened["completed_at"])

        # R5: xóa mốc chỉ có task -> xóa kèm task (204); nếu đã có báo cáo -> chặn (409)
        self.assertEqual(self.call(GV_CS, "DELETE", f"/api/milestones/{bulk_ms[0]['id']}")[0], 204)
        code, remaining_tasks = self.call(GV_CS, "GET", "/api/projects/1/tasks")
        self.assertEqual(code, 200)
        self.assertEqual(remaining_tasks, [])

    # -----------------------------------------------------------------
    # 3. Báo cáo, kiểm tra nội dung file, Q11, R7, Q15/R11, is_late (US3.2)
    # -----------------------------------------------------------------
    def test_reports_content_inspection_resubmit_and_final_window(self):
        # Tạo 1 mốc quá hạn (due_date hôm qua) để kiểm tra nhãn is_late
        past_due = (date.today() - timedelta(days=1)).isoformat()
        _, ms_late = self.call(
            GV_CS,
            "POST",
            "/api/projects/1/milestones",
            {"title": "Mốc nộp muộn", "milestone_type": "WEEKLY", "due_date": past_due},
        )

        # R7: thiếu đính kèm dù có content -> bị chặn 422
        self.assertEqual(
            self.call(
                SV_A,
                "POST",
                "/api/projects/1/reports",
                {"milestone_id": ms_late["id"], "title": "Chỉ có chữ", "content": "Nội dung dài"},
            )[0],
            422,
        )

        # S4.2-1: kiểm tra nội dung thực của tệp (PNG/text đội lốt .pdf hoặc .docx -> bị chặn 422)
        self.assertEqual(
            self.call(
                SV_A,
                "POST",
                "/api/projects/1/reports",
                {
                    "milestone_id": ms_late["id"],
                    "title": "Ảnh đội lốt PDF",
                    "attachments": [
                        {
                            "kind": "FILE",
                            "file_name": "fake.pdf",
                            "content_base64": base64.b64encode(b"\x89PNG\r\n\x1a\nfake-image").decode(),
                        }
                    ],
                },
            )[0],
            422,
        )
        self.assertEqual(
            self.call(
                SV_A,
                "POST",
                "/api/projects/1/reports",
                {
                    "milestone_id": ms_late["id"],
                    "title": "Text đội lốt DOCX",
                    "attachments": [
                        {
                            "kind": "FILE",
                            "file_name": "fake.docx",
                            "content_base64": base64.b64encode(b"plain text not zip").decode(),
                        }
                    ],
                },
            )[0],
            422,
        )

        # Nộp v1 bằng multipart/form-data (file PDF hợp lệ + links) -> is_late = True
        pdf_bytes = b"%PDF-1.4\n%Valid demo PDF\n%%EOF"
        docx_bytes = make_valid_docx_bytes("Phu luc")
        boundary = "----Sprint4MultiPart"
        mp_submit = (
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"milestone_id\"\r\n\r\n{ms_late['id']}\r\n"
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"title\"\r\n\r\nBáo cáo tuần 1 (multipart)\r\n"
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"content\"\r\n\r\nĐã nộp kèm PDF và link\r\n"
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"links\"\r\n\r\nhttps://github.com/demo/repo\r\n"
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"files\"; filename=\"bao-cao.pdf\"\r\n"
            f"Content-Type: application/pdf\r\n\r\n"
        ).encode("utf-8") + pdf_bytes + f"\r\n--{boundary}--\r\n".encode("utf-8")

        code, rep_v1, _ = self.client.raw_request(
            "POST",
            "/api/projects/1/reports",
            body=mp_submit,
            headers={**self.login(SV_A), "Content-Type": f"multipart/form-data; boundary={boundary}"},
        )
        self.assertEqual(code, 201, rep_v1)
        self.assertEqual(rep_v1["version_no"], 1)
        self.assertTrue(rep_v1["is_late"])
        self.assertEqual(len(rep_v1["attachments"]), 2)

        # GET /api/projects hiển thị pending_report_count = 1; GET /api/reports/{id} trả chi tiết
        code, proj_list = self.call(GV_CS, "GET", "/api/projects")
        self.assertEqual(code, 200)
        p1 = next(p for p in proj_list["projects"] if p["id"] == 1)
        self.assertEqual(p1["pending_report_count"], 1)
        code, single_rep = self.call(GV_CS, "GET", f"/api/reports/{rep_v1['id']}")
        self.assertEqual(code, 200)
        self.assertEqual(single_rep["id"], rep_v1["id"])

        # R5: mốc đã có báo cáo -> không xóa được (409)
        self.assertEqual(self.call(GV_CS, "DELETE", f"/api/milestones/{ms_late['id']}")[0], 409)

        # Q11 / R8: đang SUBMITTED -> KHÔNG nộp lại được (409)
        self.assertEqual(
            self.call(
                SV_B,
                "POST",
                "/api/projects/1/reports",
                {
                    "milestone_id": ms_late["id"],
                    "title": "Nộp chồng v2",
                    "attachments": [{"kind": "LINK", "url": "https://github.com/demo/v2"}],
                },
            )[0],
            409,
        )

        # Upload thêm tệp DOCX hợp lệ & thử tải qua cả /api/attachments/{id} và /api/attachments/{id}/download
        code, up_att, _ = self.client.raw_request(
            "POST",
            f"/api/reports/{rep_v1['id']}/attachments/upload",
            body=docx_bytes,
            headers={**self.login(SV_A), "Content-Type": "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "X-File-Name": "phu-luc.docx"},
        )
        self.assertEqual(code, 201, up_att)
        code, dl_raw, _ = self.client.raw_request("GET", f"/api/attachments/{up_att['id']}", headers=self.login(GV_CS))
        self.assertEqual(code, 200)
        self.assertEqual(dl_raw, docx_bytes)
        self.assertEqual(self.client.raw_request("GET", f"/api/attachments/{up_att['id']}", headers=self.login(SV_C))[0], 403)

        # GV yêu cầu sửa -> nộp lại v2 -> GV duyệt -> không nộp thêm v3 được (409)
        code, _ = self.call(
            GV_CS,
            "POST",
            f"/api/reports/{rep_v1['id']}/review",
            {"decision": "REVISION_REQUESTED", "feedback": "Bổ sung sơ đồ"},
        )
        self.assertEqual(code, 200)
        code, rep_v2 = self.call(
            SV_B,
            "POST",
            "/api/projects/1/reports",
            {
                "milestone_id": ms_late["id"],
                "title": "Báo cáo tuần 1 v2",
                "attachments": [{"kind": "LINK", "url": "https://github.com/demo/v2"}],
            },
        )
        self.assertEqual(code, 201, rep_v2)
        self.assertEqual(rep_v2["version_no"], 2)

        self.assertEqual(self.call(GV_CS, "POST", f"/api/reports/{rep_v2['id']}/review", {"decision": "APPROVED"})[0], 200)
        self.assertEqual(
            self.call(
                SV_A,
                "POST",
                "/api/projects/1/reports",
                {
                    "milestone_id": ms_late["id"],
                    "title": "Nộp lại khi đã duyệt",
                    "attachments": [{"kind": "LINK", "url": "https://github.com/demo/v3"}],
                },
            )[0],
            409,
        )

        # Q15 / R11: Báo cáo FINAL ngoài mốc REPORT_SUBMISSION bị chặn (400)
        self.assertEqual(
            self.call(
                SV_A,
                "POST",
                "/api/projects/1/reports",
                {
                    "report_type": "FINAL",
                    "title": "Báo cáo cuối kỳ ngoài hạn",
                    "attachments": [{"kind": "FILE", "file_name": "final.pdf", "content_base64": base64.b64encode(pdf_bytes).decode()}],
                },
            )[0],
            400,
        )

        # Mở mốc REPORT_SUBMISSION -> nộp FINAL thành công & final_window.is_open = True
        with self.SessionLocal() as db:
            now = datetime.now()
            db.execute(
                text("UPDATE period_milestones SET start_at = :s, end_at = :e WHERE id = 1"),
                {"s": (now - timedelta(days=1)).strftime(FMT), "e": (now + timedelta(days=3)).strftime(FMT)},
            )
            db.commit()
        code, fw = self.call(SV_A, "GET", "/api/projects/1/final-window")
        self.assertEqual(code, 200)
        self.assertTrue(fw["is_open"])

        code, final_rep = self.call(
            SV_A,
            "POST",
            "/api/projects/1/reports",
            {
                "report_type": "FINAL",
                "title": "Báo cáo cuối kỳ chính thức",
                "attachments": [{"kind": "FILE", "file_name": "final.pdf", "content_base64": base64.b64encode(pdf_bytes).decode()}],
            },
        )
        self.assertEqual(code, 201, final_rep)
        self.assertFalse(final_rep["is_late"])

        # Kiểm tra tải tệp mẫu seed có tiền tố `uploads/demo/...` vẫn tải được an toàn
        demo_file = Path(self._tmp_dir.name) / "demo" / "sample.pdf"
        demo_file.parent.mkdir(parents=True, exist_ok=True)
        demo_file.write_bytes(pdf_bytes)
        with self.SessionLocal() as db:
            db.execute(
                text("INSERT INTO report_attachments (report_id, kind, file_name, storage_path, mime_type, file_size_bytes) VALUES (:r, 'FILE', 'sample.pdf', 'uploads/demo/sample.pdf', 'application/pdf', :sz)"),
                {"r": final_rep["id"], "sz": len(pdf_bytes)},
            )
            sample_att_id = db.execute(text("SELECT MAX(id) FROM report_attachments")).scalar()
            db.commit()
        code, dl_seed, _ = self.client.raw_request("GET", f"/api/attachments/{sample_att_id}/download", headers=self.login(SV_A))
        self.assertEqual(code, 200)
        self.assertEqual(dl_seed, pdf_bytes)

    # -----------------------------------------------------------------
    # 4. Lịch họp: chia 30p (Q7), R1 ẩn nhóm khác, Q14 1 lịch, Q3 24h, Q13 tái sử dụng CANCELLED
    # -----------------------------------------------------------------
    def test_meeting_slots_window_privacy_limit_and_24h_cancel(self):
        target_day = (date.today() + timedelta(days=3)).isoformat()
        # Q7 / R10: 09:00 -> 10:45 chia thành 3 slot 30p (bỏ phần dư 15p)
        code, win1 = self.call(
            GV_CS,
            "POST",
            "/api/meeting-slots",
            {
                "date": target_day,
                "start_time": "09:00",
                "end_time": "10:45",
                "mode": "ONLINE",
                "meeting_link": "https://meet.google.com/cs-win-1",
                "agenda": "Review tuần",
            },
        )
        self.assertEqual(code, 201, win1)
        self.assertEqual(len(win1["created"]), 3)
        self.assertEqual(win1["skipped"], [])

        # C10: mở khung trùng giờ 09:30 -> 11:00 -> bỏ qua 09:30, 10:00 và tạo thêm 10:30
        code, win2 = self.call(
            GV_CS,
            "POST",
            "/api/meeting-slots",
            {
                "date": target_day,
                "start_time": "09:30",
                "end_time": "11:00",
                "mode": "OFFLINE",
                "room_id": 1,
            },
        )
        self.assertEqual(code, 201, win2)
        self.assertEqual(len(win2["created"]), 1)
        self.assertEqual(len(win2["skipped"]), 2)
        self.assertIn("Đã có slot lúc", win2["skipped"][0]["reason"])

        slot0 = win1["created"][0]
        slot1 = win1["created"][1]

        # SV_A đặt slot0 -> thông báo cho cả GV_CS (3) và SV_B (11)
        code, booked0 = self.call(SV_A, "POST", f"/api/meeting-slots/{slot0['id']}/book", {})
        self.assertEqual(code, 200, booked0)
        self.assertIn("MEETING_BOOKED", self.notifications(3))
        self.assertIn("MEETING_BOOKED", self.notifications(11))

        # Q14 / R12 / C11: nhóm SV_A/SV_B đã có 1 lịch sắp diễn ra -> đặt thêm slot1 bị chặn 409
        self.assertEqual(self.call(SV_B, "POST", f"/api/meeting-slots/{slot1['id']}/book", {})[0], 409)

        # R1: SV_D (nhóm khác cùng GV_CS) xem lịch -> ẩn TOÀN BỘ thông tin đặt lịch của nhóm SV_A
        code, svd_slots = self.call(SV_D, "GET", "/api/meeting-slots")
        self.assertEqual(code, 200)
        hidden_view = next(s for s in svd_slots if s["id"] == slot0["id"])
        self.assertEqual(hidden_view["status"], "BOOKED")
        for secret_field in ("project_id", "topic_title", "booked_by", "booked_by_name", "booked_at", "agenda", "meeting_link"):
            self.assertIsNone(hidden_view[secret_field], secret_field)

        # Q3 / R13 / C8: tạo slot sát giờ (+5h) -> SV đặt được nhưng hủy lại (< 24h) bị trả 409
        soon_start = datetime.now() + timedelta(hours=5)
        soon_end = soon_start + timedelta(minutes=30)
        code, soon_slot = self.call(
            GV_CS,
            "POST",
            "/api/meeting-slots",
            {
                "start_at": soon_start.strftime(FMT),
                "end_at": soon_end.strftime(FMT),
                "mode": "ONLINE",
                "meeting_link": "https://meet.google.com/soon",
            },
        )
        self.assertEqual(code, 201, soon_slot)
        self.assertEqual(self.call(SV_D, "POST", f"/api/meeting-slots/{soon_slot['id']}/book", {})[0], 200)
        self.assertEqual(self.call(SV_D, "POST", f"/api/meeting-slots/{soon_slot['id']}/cancel-booking")[0], 409)
        self.assertEqual(self.call(SV_D, "POST", f"/api/meeting-slots/{soon_slot['id']}/cancel")[0], 409)

        # SV_A hủy slot0 (còn ≥ 24h) -> thành công; slot0 quay về AVAILABLE
        code, freed0 = self.call(SV_A, "POST", f"/api/meeting-slots/{slot0['id']}/cancel")
        self.assertEqual(code, 200, freed0)
        self.assertEqual(freed0["status"], "AVAILABLE")
        self.assertIn("MEETING_CANCELLED", self.notifications(3))

        # Q13: GV hủy slot đã đặt (`soon_slot`) -> CANCELLED + thông báo; tạo lại cùng start_at -> tái sử dụng dòng cũ!
        code, gv_cancelled = self.call(GV_CS, "DELETE", f"/api/meeting-slots/{soon_slot['id']}")
        self.assertEqual(code, 200)
        self.assertEqual(gv_cancelled["status"], "CANCELLED")
        self.assertIn("MEETING_CANCELLED", self.notifications(13))

        code, revived = self.call(
            GV_CS,
            "POST",
            "/api/meeting-slots",
            {
                "start_at": soon_start.strftime(FMT),
                "end_at": soon_end.strftime(FMT),
                "mode": "ONLINE",
                "meeting_link": "https://meet.google.com/revived",
            },
        )
        self.assertEqual(code, 201, revived)
        self.assertEqual(revived["id"], soon_slot["id"])
        self.assertEqual(revived["status"], "AVAILABLE")

        # Q13: GV hủy/xóa slot trống (`slot1`) -> xóa hẳn khỏi DB
        self.assertEqual(self.call(GV_CS, "DELETE", f"/api/meeting-slots/{slot1['id']}")[0], 204)
        code, after_del = self.call(GV_CS, "GET", "/api/meeting-slots", query={"include_cancelled": "true"})
        self.assertNotIn(slot1["id"], [s["id"] for s in after_del])

    # -----------------------------------------------------------------
    # 5. Thông báo (#9, #10) & Khối trọng tâm trang Tổng quan (#13 / S4.4)
    # -----------------------------------------------------------------
    def test_announcements_read_and_progress_summary(self):
        due = (date.today() + timedelta(days=5)).isoformat()
        _, ms = self.call(
            GV_CS,
            "POST",
            "/api/projects/1/milestones",
            {"title": "Mốc S4.4", "milestone_type": "WEEKLY", "due_date": due},
        )
        past_dl = (datetime.now() - timedelta(hours=2)).strftime(FMT)
        soon_dl = (datetime.now() + timedelta(days=2)).strftime(FMT)
        self.call(GV_CS, "POST", "/api/projects/1/tasks", {"title": "Task quá hạn", "milestone_id": ms["id"], "deadline": past_dl, "assignee_id": 10})
        self.call(GV_CS, "POST", "/api/projects/1/tasks", {"title": "Task sắp hạn", "milestone_id": ms["id"], "deadline": soon_dl})

        # SV nộp báo cáo và GV yêu cầu sửa -> hiện trong pending rồi chuyển sang revision_reports
        code, rep = self.call(
            SV_A,
            "POST",
            "/api/projects/1/reports",
            {"milestone_id": ms["id"], "title": "Báo cáo S4.4", "attachments": [{"kind": "LINK", "url": "https://github.com/s44"}]},
        )
        self.assertEqual(code, 201)

        # Kiểm tra summary GV trước khi duyệt: có 1 báo cáo chờ duyệt và 1 nhóm quá hạn
        code, gv_sum = self.call(GV_CS, "GET", "/api/progress/summary")
        self.assertEqual(code, 200, gv_sum)
        self.assertEqual(gv_sum["role_view"], "LECTURER")
        self.assertEqual(gv_sum["stats"]["pending_report_count"], 1)
        self.assertEqual(gv_sum["stats"]["overdue_project_count"], 1)

        self.call(GV_CS, "POST", f"/api/reports/{rep['id']}/review", {"decision": "REVISION_REQUESTED", "feedback": "Cần chỉnh sửa"})

        # Mở slot & đặt lịch để summary có upcoming_meetings
        t_meet = datetime.now() + timedelta(days=2)
        _, slot = self.call(
            GV_CS,
            "POST",
            "/api/meeting-slots",
            {"start_at": t_meet.strftime(FMT), "end_at": (t_meet + timedelta(minutes=30)).strftime(FMT), "mode": "ONLINE", "meeting_link": "https://meet.google.com/s44"},
        )
        self.call(SV_A, "POST", f"/api/meeting-slots/{slot['id']}/book", {})

        # Summary của SV_A: đủ 4 khối trọng tâm (overdue, due_soon, revision_reports, upcoming_meetings)
        code, sv_sum = self.call(SV_A, "GET", "/api/progress/summary")
        self.assertEqual(code, 200, sv_sum)
        self.assertEqual(sv_sum["role_view"], "STUDENT")
        self.assertTrue(sv_sum["has_project"])
        self.assertEqual(len(sv_sum["overdue_tasks"]), 1)
        self.assertEqual(len(sv_sum["due_soon_tasks"]), 1)
        self.assertEqual(len(sv_sum["revision_reports"]), 1)
        self.assertEqual(len(sv_sum["upcoming_meetings"]), 1)

        # SV chưa có đề tài
        code, sve_sum = self.call(SV_E, "GET", "/api/progress/summary")
        self.assertEqual(code, 200)
        self.assertFalse(sve_sum["has_project"])

        # Thông báo của SV_A: có is_read, type, ref_type, ref_id, project_id + read + read-all
        code, notifs = self.call(SV_A, "GET", "/api/announcements")
        self.assertEqual(code, 200, notifs)
        self.assertTrue(len(notifs) >= 3)
        task_notif = next(n for n in notifs if n["ref_type"] == "TASK")
        self.assertFalse(task_notif["is_read"])
        self.assertEqual(task_notif["project_id"], 1)

        # Người khác đánh dấu thông báo của SV_A -> 404
        self.assertEqual(self.call(SV_C, "POST", f"/api/announcements/{task_notif['id']}/read")[0], 404)

        code, read_one = self.call(SV_A, "POST", f"/api/announcements/{task_notif['id']}/read")
        self.assertEqual(code, 200)
        self.assertTrue(read_one["is_read"])

        code, read_all = self.call(SV_A, "POST", "/api/announcements/read-all")
        self.assertEqual(code, 200)
        self.assertGreaterEqual(read_all["updated"], 2)
        code, unread_left = self.call(SV_A, "GET", "/api/announcements", query={"unread_only": "true"})
        self.assertEqual(code, 200)
        self.assertEqual(unread_left, [])

    def test_head_sees_only_meetings_of_own_department(self):
        day = (date.today() + timedelta(days=3)).isoformat()
        for gv, link in ((GV_CS, "https://meet.google.com/cs"), (GV_CE, "https://meet.google.com/ce")):
            code, res = self.call(gv, "POST", "/api/meeting-slots", {
                "date": day, "start_time": "09:00", "end_time": "09:30", "mode": "ONLINE", "meeting_link": link,
            })
            self.assertEqual(code, 201, res)

        # Không truyền lecturer_id: CNBM bộ môn CS chỉ thấy lịch của giảng viên bộ môn CS
        code, slots = self.call(HEAD_CS, "GET", "/api/meeting-slots")
        self.assertEqual(code, 200, slots)
        self.assertEqual({s["lecturer_id"] for s in slots}, {3})
        # Giảng viên cùng bộ môn: xem được; giảng viên bộ môn khác: 403
        self.assertEqual(self.call(HEAD_CS, "GET", "/api/meeting-slots", query={"lecturer_id": "3"})[0], 200)
        self.assertEqual(self.call(HEAD_CS, "GET", "/api/meeting-slots", query={"lecturer_id": "4"})[0], 403)
        # Giáo vụ xem được mọi giảng viên
        code, staff_slots = self.call(STAFF, "GET", "/api/meeting-slots", query={"lecturer_id": "4"})
        self.assertEqual(code, 200)
        self.assertEqual(len(staff_slots), 1)

    # -----------------------------------------------------------------
    # 6. Duyệt báo cáo cuối kỳ + xác nhận đủ điều kiện bảo vệ -> sang Hội đồng (Sprint 5)
    # -----------------------------------------------------------------
    def test_final_report_mark_eligible_and_council_options(self):
        path = "/api/projects/3/status"
        confirm = {"status": "ELIGIBLE_FOR_DEFENSE"}
        revoke = {"status": "IN_PROGRESS"}
        self.assertEqual(self.call(GV_CS, "PATCH", path, confirm)[0], 400)
        # Tạo mốc + báo cáo PROGRESS: không cho mark_eligible (400)
        code, ms = self.call(
            GV_CS,
            "POST",
            "/api/projects/1/milestones",
            {"title": "Mốc tiến độ", "due_date": (date.today() + timedelta(days=5)).isoformat()},
        )
        self.assertEqual(code, 201, ms)
        code, prog_rep = self.call(
            SV_A,
            "POST",
            "/api/projects/1/reports",
            {
                "milestone_id": ms["id"],
                "title": "Báo cáo tiến độ",
                "attachments": [{"kind": "LINK", "url": "https://github.com/demo/progress"}],
            },
        )
        self.assertEqual(code, 201, prog_rep)
        self.assertEqual(
            self.call(GV_CS, "POST", f"/api/reports/{prog_rep['id']}/review", {"decision": "APPROVED", "mark_eligible": True})[0],
            400,
        )

        # Mở mốc REPORT_SUBMISSION -> nhóm 1 và nhóm 3 nộp báo cáo FINAL
        with self.SessionLocal() as db:
            now = datetime.now()
            db.execute(
                text("UPDATE period_milestones SET start_at = :s, end_at = :e WHERE id = 1"),
                {"s": (now - timedelta(days=1)).strftime(FMT), "e": (now + timedelta(days=3)).strftime(FMT)},
            )
            db.commit()

        code, final1 = self.call(
            SV_A,
            "POST",
            "/api/projects/1/reports",
            {
                "report_type": "FINAL",
                "title": "Báo cáo cuối kỳ nhóm 1",
                "attachments": [{"kind": "LINK", "url": "https://github.com/demo/final-1"}],
            },
        )
        self.assertEqual(code, 201, final1)
        code, final3 = self.call(
            SV_D,
            "POST",
            "/api/projects/3/reports",
            {
                "report_type": "FINAL",
                "title": "Báo cáo cuối kỳ nhóm 3",
                "attachments": [{"kind": "LINK", "url": "https://github.com/demo/final-3"}],
            },
        )
        self.assertEqual(code, 201, final3)

        # Ban đầu chưa có đồ án nào ở trạng thái đủ điều kiện bảo vệ
        code, opts_before = self.call(STAFF, "GET", "/api/councils/options")
        self.assertEqual(code, 200, opts_before)
        self.assertEqual(opts_before["projects"], [])

        # Yêu cầu sửa mà gửi mark_eligible=True -> 422 (ReportReviewRequest)
        self.assertEqual(
            self.call(
                GV_CS,
                "POST",
                f"/api/reports/{final1['id']}/review",
                {"decision": "REVISION_REQUESTED", "feedback": "Cần chỉnh sửa", "mark_eligible": True},
            )[0],
            422,
        )

        # Duyệt FINAL nhóm 3 KHÔNG tick mark_eligible -> vẫn IN_PROGRESS, chưa sang hội đồng
        code, rev3 = self.call(
            GV_CS,
            "POST",
            f"/api/reports/{final3['id']}/review",
            {"decision": "APPROVED", "mark_eligible": False},
        )
        self.assertEqual(code, 200, rev3)
        self.assertEqual(self.call(GV_CS, "GET", "/api/projects/3")[1]["status"], "IN_PROGRESS")

        # Duyệt FINAL nhóm 1 CÓ tick mark_eligible -> sang ELIGIBLE_FOR_DEFENSE & hiện ở trang Hội đồng
        code, rev1 = self.call(
            GV_CS,
            "POST",
            f"/api/reports/{final1['id']}/review",
            {"decision": "APPROVED", "feedback": "Đủ điều kiện bảo vệ", "mark_eligible": True},
        )
        self.assertEqual(code, 200, rev1)
        self.assertEqual(rev1["status"], "APPROVED")

        code, proj1 = self.call(GV_CS, "GET", "/api/projects/1")
        self.assertEqual(code, 200)
        self.assertEqual(proj1["status"], "ELIGIBLE_FOR_DEFENSE")

        code, councils_summary = self.call(STAFF, "GET", "/api/councils")
        self.assertEqual(code, 200, councils_summary)
        self.assertEqual(councils_summary["unscheduled_projects"], 1)

        code, opts_after = self.call(STAFF, "GET", "/api/councils/options")
        self.assertEqual(code, 200, opts_after)
        self.assertEqual([p["id"] for p in opts_after["projects"]], [1])

        for other in (SV_D, STAFF, GV_CE):
            self.assertEqual(self.call(other, "PATCH", path, confirm)[0], 403)
        code, detail = self.call(GV_CS, "PATCH", path, confirm)
        self.assertEqual(code, 200, detail)
        self.assertTrue(detail["can_revoke_eligibility"])
        self.assertEqual(self.call(STAFF, "GET", "/api/councils")[1]["unscheduled_projects"], 2)
        self.assertEqual(self.call(GV_CE, "PATCH", path, revoke)[0], 403)
        code, detail = self.call(GV_CS, "PATCH", path, revoke)
        self.assertEqual(code, 200, detail)
        self.assertEqual(detail["status"], "IN_PROGRESS")
        self.assertFalse(detail["can_revoke_eligibility"])
        self.assertEqual(self.call(GV_CS, "GET", f"/api/reports/{final3['id']}")[1]["status"], "APPROVED")
        self.assertEqual(self.call(STAFF, "GET", "/api/councils")[1]["unscheduled_projects"], 1)
        self.assertEqual(self.call(GV_CS, "PATCH", path, confirm)[0], 200)


if __name__ == "__main__":
    unittest.main()
