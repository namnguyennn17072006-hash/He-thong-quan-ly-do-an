"""
Unit test Sprint 4:
- Theo dõi tiến độ đề tài: đồ án, mốc tiến độ, công việc & trạng thái quá hạn (US3.1)
- Nộp báo cáo tiến độ/cuối kỳ, đính kèm PDF/DOCX/Link, duyệt & xác nhận đủ điều kiện bảo vệ (US3.2)
- Phòng họp & lịch họp hướng dẫn 1-1 ONLINE/OFFLINE (US3.3)
"""
import asyncio
import base64
from datetime import date, datetime, timedelta
import json
import sqlite3
import tempfile
import unittest
from urllib.parse import urlencode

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
        settings.upload_dir = self._tmp_dir.name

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
        self._tmp_dir.cleanup()

    def _seed(self):
        pw = self.pw
        today = date.today()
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
                f"(13,'{SV_D}','{pw}','Sinh viên D',0)",
                "INSERT INTO user_roles (user_id, role_id) VALUES "
                "(1,5),(2,2),(2,3),(3,2),(4,2),(6,4),(10,1),(11,1),(12,1),(13,1)",
                "INSERT INTO lecturer_profiles (user_id, lecturer_code, academic_title, department_id) VALUES "
                "(2,'GV02','PGS.TS',1),(3,'GV03','TS',1),(4,'GV04','TS',2)",
                "INSERT INTO student_profiles (user_id, student_code, class_name, cohort, department_id) VALUES "
                "(10,'20224001','IT-01','K67',1),"
                "(11,'20224002','IT-01','K67',1),"
                "(12,'20224003','CE-01','K67',2),"
                "(13,'20224004','IT-02','K67',1)",
                f"INSERT INTO semesters (id, code, name, start_date, end_date, is_current) VALUES (1,'2025-2','HK2 2025-2026','{today - timedelta(days=30)}','{today + timedelta(days=120)}',1)",
                "INSERT INTO thesis_periods (id, semester_id, name, description) VALUES (1,1,'Đợt 1 HK2','Đợt chính')",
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

    # -----------------------------------------------------------------
    # 1. Phân quyền xem danh sách và chi tiết đồ án (US3.1)
    # -----------------------------------------------------------------
    def test_project_visibility_rbac(self):
        code, res = self.call(SV_A, "GET", "/api/projects")
        self.assertEqual(code, 200, res)
        self.assertEqual([p["id"] for p in res["projects"]], [1])
        self.assertEqual(len(res["projects"][0]["members"]), 2)

        code, res_c = self.call(SV_C, "GET", "/api/projects")
        self.assertEqual(code, 200)
        self.assertEqual([p["id"] for p in res_c["projects"]], [2])

        code, res_gv = self.call(GV_CS, "GET", "/api/projects")
        self.assertEqual(code, 200)
        self.assertEqual([p["id"] for p in res_gv["projects"]], [1, 3])

        # Trưởng bộ môn CS thấy các đồ án thuộc khoa CS (project 1 và 3), scope=mine thì rỗng
        code, res_head = self.call(HEAD_CS, "GET", "/api/projects")
        self.assertEqual(code, 200)
        self.assertEqual([p["id"] for p in res_head["projects"]], [1, 3])
        code, res_mine = self.call(HEAD_CS, "GET", "/api/projects", query={"scope": "mine"})
        self.assertEqual(code, 200)
        self.assertEqual(res_mine["projects"], [])

        code, res_staff = self.call(STAFF, "GET", "/api/projects")
        self.assertEqual(code, 200)
        self.assertEqual([p["id"] for p in res_staff["projects"]], [1, 2, 3])

        # Chặn SV/GV ngoài đồ án xem chi tiết
        self.assertEqual(self.call(SV_C, "GET", "/api/projects/1")[0], 403)
        self.assertEqual(self.call(GV_CE, "GET", "/api/projects/1")[0], 403)
        code, detail = self.call(SV_B, "GET", "/api/projects/1")
        self.assertEqual(code, 200, detail)
        self.assertEqual(detail["advisor_name"], "Giảng viên CS")

    # -----------------------------------------------------------------
    # 2. Mốc tiến độ, Công việc & Trạng thái quá hạn (US3.1)
    # -----------------------------------------------------------------
    def test_milestones_tasks_and_overdue_logic(self):
        due = (date.today() + timedelta(days=7)).isoformat()
        # Chỉ GVHD của đồ án mới tạo được mốc tiến độ
        self.assertEqual(self.call(SV_A, "POST", "/api/projects/1/milestones", {"title": "Tuần 1", "due_date": due})[0], 403)
        self.assertEqual(self.call(GV_CE, "POST", "/api/projects/1/milestones", {"title": "Tuần 1", "due_date": due})[0], 403)

        code, ms1 = self.call(
            GV_CS,
            "POST",
            "/api/projects/1/milestones",
            {"title": "Mốc 1: Khảo sát & Thiết kế", "milestone_type": "WEEKLY", "due_date": due},
        )
        self.assertEqual(code, 201, ms1)
        self.assertEqual(ms1["sort_order"], 1)
        self.assertIn("MILESTONE_CREATED", self.notifications(10))
        self.assertIn("MILESTONE_CREATED", self.notifications(11))

        code, ms_other = self.call(
            GV_CE,
            "POST",
            "/api/projects/2/milestones",
            {"title": "Mốc 1 của CE", "milestone_type": "WEEKLY", "due_date": due},
        )
        self.assertEqual(code, 201)

        # Giao việc cho SV ngoài nhóm hoặc gắn mốc đồ án khác -> 400
        future_dl = (datetime.now() + timedelta(days=3)).strftime(FMT)
        past_dl = (datetime.now() - timedelta(hours=3)).strftime(FMT)
        self.assertEqual(
            self.call(
                GV_CS,
                "POST",
                "/api/projects/1/tasks",
                {"title": "Việc sai SV", "deadline": future_dl, "assignee_id": 12},
            )[0],
            400,
        )
        self.assertEqual(
            self.call(
                GV_CS,
                "POST",
                "/api/projects/1/tasks",
                {"title": "Việc sai mốc", "deadline": future_dl, "milestone_id": ms_other["id"]},
            )[0],
            400,
        )

        # Tạo task quá hạn giao riêng cho SV_A + task nhóm chưa giao cá nhân
        code, t1 = self.call(
            GV_CS,
            "POST",
            "/api/projects/1/tasks",
            {
                "title": "Hoàn thành tài liệu đặc tả",
                "milestone_id": ms1["id"],
                "priority": "HIGH",
                "deadline": past_dl,
                "assignee_id": 10,
            },
        )
        self.assertEqual(code, 201, t1)
        self.assertTrue(t1["is_overdue"])
        self.assertEqual(t1["status"], "TODO")
        self.assertIn("TASK_ASSIGNED", self.notifications(10))

        code, t2 = self.call(
            GV_CS,
            "POST",
            "/api/projects/1/tasks",
            {"title": "Dựng repo & môi trường", "milestone_id": ms1["id"], "priority": "MEDIUM", "deadline": future_dl},
        )
        self.assertEqual(code, 201)
        self.assertFalse(t2["is_overdue"])

        # SV_B không được đổi trạng thái việc giao riêng cho SV_A -> 403, nhưng đổi được việc chung của nhóm
        self.assertEqual(self.call(SV_B, "PATCH", f"/api/tasks/{t1['id']}/status", {"status": "IN_PROGRESS"})[0], 403)
        code, t2_prog = self.call(SV_B, "PATCH", f"/api/tasks/{t2['id']}/status", {"status": "IN_PROGRESS"})
        self.assertEqual(code, 200)
        self.assertEqual(t2_prog["status"], "IN_PROGRESS")

        # SV_A cập nhật t1 -> DONE: hết quá hạn và có completed_at
        code, t1_done = self.call(SV_A, "PATCH", f"/api/tasks/{t1['id']}/status", {"status": "DONE"})
        self.assertEqual(code, 200)
        self.assertFalse(t1_done["is_overdue"])
        self.assertIsNotNone(t1_done["completed_at"])
        self.assertIn("TASK_UPDATED", self.notifications(3))

        # Không thể xóa mốc đang có công việc gắn kèm -> 409; xóa công việc trước rồi xóa mốc -> 204
        self.assertEqual(self.call(GV_CS, "DELETE", f"/api/milestones/{ms1['id']}")[0], 409)
        self.assertEqual(self.call(GV_CS, "DELETE", f"/api/tasks/{t1['id']}")[0], 204)
        self.assertEqual(self.call(GV_CS, "DELETE", f"/api/tasks/{t2['id']}")[0], 204)
        self.assertEqual(self.call(GV_CS, "DELETE", f"/api/milestones/{ms1['id']}")[0], 204)

    # -----------------------------------------------------------------
    # 3. Báo cáo tiến độ/cuối kỳ, Đính kèm PDF/DOCX/Link & Duyệt (US3.2)
    # -----------------------------------------------------------------
    def test_reports_attachments_versioning_and_eligibility(self):
        due = (date.today() + timedelta(days=10)).isoformat()
        _, ms1 = self.call(
            GV_CS,
            "POST",
            "/api/projects/1/milestones",
            {"title": "Mốc 1: Phân tích hệ thống", "milestone_type": "MONTHLY", "due_date": due},
        )

        # Kiểm tra validation tạo báo cáo
        self.assertEqual(
            self.call(SV_A, "POST", "/api/projects/1/reports", {"title": "Thiếu mốc", "content": "ABC"})[0],
            422,
        )
        self.assertEqual(
            self.call(
                SV_A,
                "POST",
                "/api/projects/1/reports",
                {"report_type": "FINAL", "milestone_id": ms1["id"], "title": "FINAL thừa mốc", "content": "ABC"},
            )[0],
            422,
        )
        self.assertEqual(
            self.call(
                SV_A,
                "POST",
                "/api/projects/1/reports",
                {
                    "milestone_id": ms1["id"],
                    "title": "Tệp sai định dạng",
                    "attachments": [
                        {
                            "kind": "FILE",
                            "file_name": "virus.exe",
                            "content_base64": base64.b64encode(b"bad").decode(),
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
                    "milestone_id": ms1["id"],
                    "title": "Link sai giao thức",
                    "attachments": [{"kind": "LINK", "url": "ftp://example.com/file"}],
                },
            )[0],
            422,
        )

        # Nộp báo cáo tiến độ v1 kèm PDF (base64) + LINK
        pdf_bytes = b"%PDF-1.4\n%Demo thesis progress report v1\n%%EOF"
        code, rep_v1 = self.call(
            SV_A,
            "POST",
            "/api/projects/1/reports",
            {
                "milestone_id": ms1["id"],
                "report_type": "PROGRESS",
                "title": "Báo cáo phân tích v1",
                "content": "Đã hoàn thành sơ đồ Use Case và thiết kế CSDL.",
                "attachments": [
                    {
                        "kind": "FILE",
                        "file_name": "bao-cao-v1.pdf",
                        "content_base64": base64.b64encode(pdf_bytes).decode(),
                    },
                    {"kind": "LINK", "url": "https://github.com/demo/thesis/pull/1"},
                ],
            },
        )
        self.assertEqual(code, 201, rep_v1)
        self.assertEqual(rep_v1["version_no"], 1)
        self.assertEqual(rep_v1["status"], "SUBMITTED")
        self.assertEqual(len(rep_v1["attachments"]), 2)
        self.assertIn("REPORT_SUBMITTED", self.notifications(3))

        # Test multipart/form-data upload (>20MB bị chặn 413, hợp lệ .docx lưu 201)
        boundary = "----TestBoundary7e12"
        oversize_body = b"x" * (20 * 1024 * 1024 + 10)
        code, _, _ = self.client.raw_request(
            "POST",
            f"/api/reports/{rep_v1['id']}/attachments/upload",
            body=oversize_body,
            headers={**self.login(SV_A), "Content-Type": "application/pdf", "X-File-Name": "huge.pdf"},
        )
        self.assertEqual(code, 413)

        docx_bytes = b"PK\x03\x04Demo docx attachment payload"
        mp_body = (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="file"; filename="phu-luc.docx"\r\n'
            f"Content-Type: application/vnd.openxmlformats-officedocument.wordprocessingml.document\r\n\r\n"
        ).encode("utf-8") + docx_bytes + f"\r\n--{boundary}--\r\n".encode("utf-8")

        code, mp_att, _ = self.client.raw_request(
            "POST",
            f"/api/reports/{rep_v1['id']}/attachments/upload",
            body=mp_body,
            headers={**self.login(SV_B), "Content-Type": f"multipart/form-data; boundary={boundary}"},
        )
        self.assertEqual(code, 201, mp_att)
        self.assertEqual(mp_att["file_name"], "phu-luc.docx")
        self.assertEqual(mp_att["file_size_bytes"], len(docx_bytes))

        # Tải xuống tệp: GVHD và thành viên tải được, SV ngoài nhóm -> 403, link -> 400
        pdf_att_id = rep_v1["attachments"][0]["id"]
        link_att_id = rep_v1["attachments"][1]["id"]
        self.assertEqual(self.client.raw_request("GET", f"/api/attachments/{pdf_att_id}/download", headers=self.login(SV_C))[0], 403)
        self.assertEqual(self.client.raw_request("GET", f"/api/attachments/{link_att_id}/download", headers=self.login(GV_CS))[0], 400)
        code, dl_bytes, dl_hdrs = self.client.raw_request(
            "GET",
            f"/api/attachments/{mp_att['id']}/download",
            headers=self.login(GV_CS),
        )
        self.assertEqual(code, 200)
        self.assertEqual(dl_bytes, docx_bytes)
        self.assertIn("phu-luc.docx", dl_hdrs.get("content-disposition", ""))

        # GV yêu cầu chỉnh sửa: thiếu feedback -> 422; đủ feedback -> 200
        self.assertEqual(
            self.call(GV_CS, "POST", f"/api/reports/{rep_v1['id']}/review", {"decision": "REVISION_REQUESTED"})[0],
            422,
        )
        code, rev1 = self.call(
            GV_CS,
            "POST",
            f"/api/reports/{rep_v1['id']}/review",
            {"decision": "REVISION_REQUESTED", "feedback": "Cần bổ sung sơ đồ tuần tự"},
        )
        self.assertEqual(code, 200, rev1)
        self.assertEqual(rev1["status"], "REVISION_REQUESTED")
        self.assertIn("REPORT_REVIEWED", self.notifications(10))
        self.assertIn("REPORT_REVIEWED", self.notifications(11))

        # Đã nhận xét rồi thì không thể bổ sung hoặc xóa tệp -> 400
        self.assertEqual(
            self.call(
                SV_A,
                "POST",
                f"/api/reports/{rep_v1['id']}/attachments",
                {"kind": "LINK", "url": "https://example.com"},
            )[0],
            400,
        )
        self.assertEqual(self.call(SV_A, "DELETE", f"/api/attachments/{mp_att['id']}")[0], 400)

        # Nộp lại v2 cho cùng mốc tiến độ -> version_no tự tăng lên 2
        code, rep_v2 = self.call(
            SV_B,
            "POST",
            "/api/projects/1/reports",
            {
                "milestone_id": ms1["id"],
                "report_type": "PROGRESS",
                "title": "Báo cáo phân tích v2",
                "content": "Đã bổ sung sơ đồ tuần tự theo góp ý.",
            },
        )
        self.assertEqual(code, 201, rep_v2)
        self.assertEqual(rep_v2["version_no"], 2)

        # Chưa có báo cáo FINAL được duyệt -> chưa thể đánh dấu đủ điều kiện bảo vệ (400)
        self.assertEqual(self.call(GV_CS, "PATCH", "/api/projects/1/status", {"status": "ELIGIBLE_FOR_DEFENSE"})[0], 400)

        # Nộp báo cáo FINAL, GVHD duyệt kèm mark_eligible=true -> dự án sang ELIGIBLE_FOR_DEFENSE
        code, final_rep = self.call(
            SV_A,
            "POST",
            "/api/projects/1/reports",
            {
                "report_type": "FINAL",
                "title": "Quyển báo cáo đồ án tốt nghiệp",
                "attachments": [
                    {
                        "kind": "FILE",
                        "file_name": "khoa-luan-final.pdf",
                        "content_base64": base64.b64encode(pdf_bytes).decode(),
                    }
                ],
            },
        )
        self.assertEqual(code, 201, final_rep)
        self.assertIsNone(final_rep["milestone_id"])

        code, final_rev = self.call(
            GV_CS,
            "POST",
            f"/api/reports/{final_rep['id']}/review",
            {"decision": "APPROVED", "feedback": "Đạt yêu cầu bảo vệ", "mark_eligible": True},
        )
        self.assertEqual(code, 200, final_rev)
        code, proj_detail = self.call(SV_A, "GET", "/api/projects/1")
        self.assertEqual(code, 200)
        self.assertEqual(proj_detail["status"], "ELIGIBLE_FOR_DEFENSE")
        self.assertTrue(proj_detail["summary"]["has_approved_final"])

    # -----------------------------------------------------------------
    # 4. Phòng họp & Lịch họp 1-1 (US3.3)
    # -----------------------------------------------------------------
    def test_rooms_and_meeting_slots(self):
        # Phòng họp active vs inactive
        code, rooms = self.call(SV_A, "GET", "/api/rooms")
        self.assertEqual(code, 200)
        self.assertEqual([r["code"] for r in rooms], ["B1-301", "B1-302"])
        self.assertEqual(self.call(SV_A, "GET", "/api/rooms", query={"include_inactive": "true"})[0], 403)
        code, all_rooms = self.call(STAFF, "GET", "/api/rooms", query={"include_inactive": "true"})
        self.assertEqual(code, 200)
        self.assertEqual(len(all_rooms), 3)

        t1_start = datetime.now() + timedelta(days=1, hours=2)
        t1_end = t1_start + timedelta(hours=1)
        t2_start = datetime.now() + timedelta(days=2, hours=2)
        t2_end = t2_start + timedelta(hours=1)
        past_start = datetime.now() - timedelta(hours=2)
        past_end = datetime.now() - timedelta(hours=1)

        # Kiểm tra ràng buộc ONLINE/OFFLINE/giờ hợp lệ
        self.assertEqual(
            self.call(GV_CS, "POST", "/api/meeting-slots", {"start_at": t1_start.strftime(FMT), "end_at": t1_end.strftime(FMT), "mode": "ONLINE"})[0],
            422,
        )
        self.assertEqual(
            self.call(GV_CS, "POST", "/api/meeting-slots", {"start_at": t1_start.strftime(FMT), "end_at": t1_end.strftime(FMT), "mode": "OFFLINE", "room_id": 3})[0],
            400,
        )
        self.assertEqual(
            self.call(GV_CS, "POST", "/api/meeting-slots", {"start_at": t1_end.strftime(FMT), "end_at": t1_start.strftime(FMT), "mode": "ONLINE", "meeting_link": "https://meet.google.com/abc"})[0],
            422,
        )

        # Tạo slot ONLINE, slot OFFLINE và slot quá khứ
        code, slot_online = self.call(
            GV_CS,
            "POST",
            "/api/meeting-slots",
            {
                "start_at": t1_start.strftime(FMT),
                "end_at": t1_end.strftime(FMT),
                "mode": "ONLINE",
                "meeting_link": "https://meet.google.com/demo-cs-01",
                "agenda": "Review tuần 1",
            },
        )
        self.assertEqual(code, 201, slot_online)

        code, slot_offline = self.call(
            GV_CS,
            "POST",
            "/api/meeting-slots",
            {
                "start_at": t2_start.strftime(FMT),
                "end_at": t2_end.strftime(FMT),
                "mode": "OFFLINE",
                "room_id": 1,
                "agenda": "Kiểm tra demo",
            },
        )
        self.assertEqual(code, 201, slot_offline)

        code, slot_past = self.call(
            GV_CS,
            "POST",
            "/api/meeting-slots",
            {
                "start_at": past_start.strftime(FMT),
                "end_at": past_end.strftime(FMT),
                "mode": "ONLINE",
                "meeting_link": "https://meet.google.com/past",
            },
        )
        self.assertEqual(code, 201)

        # Trùng khung giờ giảng viên -> 409; GV khác trùng phòng B1-301 cùng giờ -> 409
        self.assertEqual(
            self.call(
                GV_CS,
                "POST",
                "/api/meeting-slots",
                {
                    "start_at": (t1_start + timedelta(minutes=30)).strftime(FMT),
                    "end_at": (t1_end + timedelta(minutes=30)).strftime(FMT),
                    "mode": "ONLINE",
                    "meeting_link": "https://meet.google.com/dup",
                },
            )[0],
            409,
        )
        self.assertEqual(
            self.call(
                GV_CE,
                "POST",
                "/api/meeting-slots",
                {
                    "start_at": t2_start.strftime(FMT),
                    "end_at": t2_end.strftime(FMT),
                    "mode": "OFFLINE",
                    "room_id": 1,
                },
            )[0],
            409,
        )

        # SV chỉ xem được lịch của GVHD mình, không đặt được slot của GV khác hoặc slot đã qua
        self.assertEqual(self.call(SV_A, "GET", "/api/meeting-slots", query={"lecturer_id": "4"})[0], 403)
        self.assertEqual(self.call(SV_C, "POST", f"/api/meeting-slots/{slot_online['id']}/book", {})[0], 403)
        self.assertEqual(self.call(SV_A, "POST", f"/api/meeting-slots/{slot_past['id']}/book", {})[0], 400)

        # SV_A đặt slot ONLINE -> BOOKED, thông báo GV_CS; SV_D (nhóm khác cùng GV_CS) đặt trùng -> 409
        code, booked = self.call(SV_A, "POST", f"/api/meeting-slots/{slot_online['id']}/book", {})
        self.assertEqual(code, 200, booked)
        self.assertEqual(booked["status"], "BOOKED")
        self.assertEqual(booked["project_id"], 1)
        self.assertIn("MEETING_BOOKED", self.notifications(3))
        self.assertEqual(self.call(SV_D, "POST", f"/api/meeting-slots/{slot_online['id']}/book", {})[0], 409)

        # SV_D xem danh sách lịch của GV_CS: thông tin riêng tư của nhóm SV_A bị ẩn
        code, svd_slots = self.call(SV_D, "GET", "/api/meeting-slots")
        self.assertEqual(code, 200)
        slot_view = next(s for s in svd_slots if s["id"] == slot_online["id"])
        self.assertEqual(slot_view["status"], "BOOKED")
        self.assertIsNone(slot_view["topic_title"])
        self.assertIsNone(slot_view["booked_by_name"])
        self.assertIsNone(slot_view["meeting_link"])

        # SV_A hủy đặt -> mở lại AVAILABLE; SV_D đặt thành công; GV cập nhật rồi hủy lịch -> thông báo cho SV_D
        code, freed = self.call(SV_A, "POST", f"/api/meeting-slots/{slot_online['id']}/cancel-booking")
        self.assertEqual(code, 200, freed)
        self.assertEqual(freed["status"], "AVAILABLE")
        self.assertIn("MEETING_BOOKING_CANCELLED", self.notifications(3))

        code, booked_d = self.call(SV_D, "POST", f"/api/meeting-slots/{slot_online['id']}/book", {})
        self.assertEqual(code, 200, booked_d)
        self.assertEqual(booked_d["project_id"], 3)

        # Không được DELETE slot đang BOOKED (409); GV cập nhật + hủy lịch sẽ báo SV_D
        self.assertEqual(self.call(GV_CS, "DELETE", f"/api/meeting-slots/{slot_online['id']}")[0], 409)
        code, updated = self.call(
            GV_CS,
            "PUT",
            f"/api/meeting-slots/{slot_online['id']}",
            {
                "start_at": t1_start.strftime(FMT),
                "end_at": t1_end.strftime(FMT),
                "mode": "ONLINE",
                "meeting_link": "https://meet.google.com/updated",
                "agenda": "Review v2",
            },
        )
        self.assertEqual(code, 200)
        self.assertIn("MEETING_UPDATED", self.notifications(13))

        code, cancelled = self.call(GV_CS, "POST", f"/api/meeting-slots/{slot_online['id']}/cancel")
        self.assertEqual(code, 200)
        self.assertEqual(cancelled["status"], "CANCELLED")
        self.assertIn("MEETING_CANCELLED", self.notifications(13))

        # Xóa slot chưa đặt -> 204
        self.assertEqual(self.call(GV_CS, "DELETE", f"/api/meeting-slots/{slot_offline['id']}")[0], 204)


if __name__ == "__main__":
    unittest.main()
