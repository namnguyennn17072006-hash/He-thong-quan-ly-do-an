import asyncio
from datetime import date, datetime, timedelta
import json
import sqlite3
import unittest
from urllib.parse import urlencode

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import hash_password
from app.db.session import get_db
from app.main import app
from app.schemas.semester import LOCAL_TZ


SCHEMA_SQL = """
CREATE TABLE roles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    description TEXT
);
CREATE TABLE departments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL
);
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    staff_code TEXT UNIQUE,
    full_name TEXT NOT NULL,
    phone TEXT,
    status TEXT NOT NULL DEFAULT 'ACTIVE',
    failed_login_count INTEGER NOT NULL DEFAULT 0,
    locked_until DATETIME,
    must_change_password INTEGER NOT NULL DEFAULT 1,
    last_login_at DATETIME,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE user_roles (
    user_id INTEGER NOT NULL,
    role_id INTEGER NOT NULL,
    PRIMARY KEY (user_id, role_id),
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
    FOREIGN KEY (role_id) REFERENCES roles (id)
);
CREATE TABLE student_profiles (
    user_id INTEGER PRIMARY KEY,
    student_code TEXT NOT NULL UNIQUE,
    class_name TEXT,
    cohort TEXT,
    department_id INTEGER NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
    FOREIGN KEY (department_id) REFERENCES departments (id)
);
CREATE TABLE lecturer_profiles (
    user_id INTEGER PRIMARY KEY,
    lecturer_code TEXT NOT NULL UNIQUE,
    academic_title TEXT,
    expertise TEXT,
    department_id INTEGER NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
    FOREIGN KEY (department_id) REFERENCES departments (id)
);
CREATE TABLE user_import_batches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    imported_by INTEGER NOT NULL,
    file_name TEXT NOT NULL,
    total_rows INTEGER NOT NULL DEFAULT 0,
    success_rows INTEGER NOT NULL DEFAULT 0,
    error_rows INTEGER NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (imported_by) REFERENCES users (id)
);
CREATE TABLE user_import_errors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    batch_id INTEGER NOT NULL,
    line_no INTEGER NOT NULL,
    error_code TEXT NOT NULL,
    error_message TEXT NOT NULL,
    raw_data TEXT,
    FOREIGN KEY (batch_id) REFERENCES user_import_batches (id) ON DELETE CASCADE
);
CREATE TABLE semesters (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    is_current INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE thesis_periods (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    semester_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    description TEXT,
    UNIQUE (semester_id, name),
    FOREIGN KEY (semester_id) REFERENCES semesters (id)
);
CREATE TABLE period_milestones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    period_id INTEGER NOT NULL,
    type TEXT NOT NULL,
    name TEXT NOT NULL,
    start_at DATETIME NOT NULL,
    end_at DATETIME NOT NULL,
    FOREIGN KEY (period_id) REFERENCES thesis_periods (id) ON DELETE CASCADE
);
CREATE TABLE faculties (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    head_id INTEGER NULL,
    FOREIGN KEY (head_id) REFERENCES users (id)
);
CREATE TABLE topic_themes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    faculty_id INTEGER NULL,
    is_active INTEGER NOT NULL DEFAULT 1,
    sort_order INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE topics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    period_id INTEGER NOT NULL,
    department_id INTEGER NOT NULL,
    lecturer_id INTEGER NOT NULL,
    theme_id INTEGER,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    required_skills TEXT,
    max_students INTEGER NOT NULL DEFAULT 1,
    status TEXT NOT NULL DEFAULT 'PENDING_APPROVAL',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (period_id) REFERENCES thesis_periods (id),
    FOREIGN KEY (department_id) REFERENCES departments (id),
    FOREIGN KEY (lecturer_id) REFERENCES lecturer_profiles (user_id),
    FOREIGN KEY (theme_id) REFERENCES topic_themes (id)
);
CREATE TABLE topic_reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic_id INTEGER NOT NULL,
    reviewer_id INTEGER NOT NULL,
    decision TEXT NOT NULL,
    note TEXT,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (topic_id) REFERENCES topics (id) ON DELETE CASCADE,
    FOREIGN KEY (reviewer_id) REFERENCES users (id)
);
CREATE TABLE topic_registrations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic_id INTEGER NOT NULL,
    student_id INTEGER NOT NULL,
    preference_rank INTEGER NOT NULL,
    message TEXT,
    status TEXT NOT NULL DEFAULT 'PENDING',
    decided_by INTEGER,
    decision_note TEXT,
    decided_at DATETIME,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (topic_id) REFERENCES topics (id),
    FOREIGN KEY (student_id) REFERENCES student_profiles (user_id),
    FOREIGN KEY (decided_by) REFERENCES users (id)
);
CREATE TABLE thesis_projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic_id INTEGER NOT NULL UNIQUE,
    period_id INTEGER NOT NULL,
    advisor_id INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'IN_PROGRESS',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (id, period_id),
    UNIQUE (id, advisor_id),
    FOREIGN KEY (topic_id) REFERENCES topics (id),
    FOREIGN KEY (period_id) REFERENCES thesis_periods (id),
    FOREIGN KEY (advisor_id) REFERENCES lecturer_profiles (user_id)
);
CREATE TABLE thesis_project_members (
    project_id INTEGER NOT NULL,
    student_id INTEGER NOT NULL,
    period_id INTEGER NOT NULL,
    joined_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (project_id, student_id),
    UNIQUE (student_id, period_id),
    FOREIGN KEY (project_id) REFERENCES thesis_projects (id) ON DELETE CASCADE,
    FOREIGN KEY (student_id) REFERENCES student_profiles (user_id)
);
CREATE TABLE project_milestones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    milestone_type TEXT NOT NULL DEFAULT 'CUSTOM',
    due_date DATE NOT NULL,
    sort_order INTEGER NOT NULL DEFAULT 0,
    created_by INTEGER NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (id, project_id),
    FOREIGN KEY (project_id) REFERENCES thesis_projects (id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES users (id)
);
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    milestone_id INTEGER,
    title TEXT NOT NULL,
    description TEXT,
    priority TEXT NOT NULL DEFAULT 'MEDIUM',
    deadline DATETIME NOT NULL,
    status TEXT NOT NULL DEFAULT 'TODO',
    assignee_id INTEGER,
    created_by INTEGER NOT NULL,
    completed_at DATETIME,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES thesis_projects (id) ON DELETE CASCADE,
    FOREIGN KEY (milestone_id, project_id) REFERENCES project_milestones (id, project_id) ON DELETE CASCADE,
    FOREIGN KEY (project_id, assignee_id) REFERENCES thesis_project_members (project_id, student_id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES users (id)
);
CREATE TABLE progress_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    milestone_id INTEGER,
    report_type TEXT NOT NULL DEFAULT 'PROGRESS',
    version_no INTEGER NOT NULL DEFAULT 1,
    submitted_by INTEGER NOT NULL,
    title TEXT NOT NULL,
    content TEXT,
    status TEXT NOT NULL DEFAULT 'SUBMITTED',
    feedback TEXT,
    reviewed_by INTEGER,
    reviewed_at DATETIME,
    submitted_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    milestone_key INTEGER GENERATED ALWAYS AS (IFNULL(milestone_id, 0)) STORED,
    UNIQUE (project_id, report_type, milestone_key, version_no),
    CHECK (report_type = 'FINAL' OR milestone_id IS NOT NULL),
    CHECK (status = 'SUBMITTED' OR reviewed_by IS NOT NULL),
    FOREIGN KEY (project_id) REFERENCES thesis_projects (id) ON DELETE CASCADE,
    FOREIGN KEY (milestone_id, project_id) REFERENCES project_milestones (id, project_id),
    FOREIGN KEY (project_id, submitted_by) REFERENCES thesis_project_members (project_id, student_id),
    FOREIGN KEY (reviewed_by) REFERENCES users (id)
);
CREATE TABLE report_attachments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_id INTEGER NOT NULL,
    kind TEXT NOT NULL,
    file_name TEXT,
    storage_path TEXT,
    mime_type TEXT,
    file_size_bytes INTEGER,
    url TEXT,
    FOREIGN KEY (report_id) REFERENCES progress_reports (id) ON DELETE CASCADE
);
CREATE TABLE rooms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    building TEXT,
    name TEXT NOT NULL,
    capacity INTEGER NOT NULL DEFAULT 30,
    layout_image_url TEXT,
    is_active INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE meeting_slots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lecturer_id INTEGER NOT NULL,
    start_at DATETIME NOT NULL,
    end_at DATETIME NOT NULL,
    mode TEXT NOT NULL DEFAULT 'ONLINE',
    meeting_link TEXT,
    room_id INTEGER,
    agenda TEXT,
    status TEXT NOT NULL DEFAULT 'AVAILABLE',
    project_id INTEGER,
    booked_by INTEGER,
    booked_at DATETIME,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (lecturer_id, start_at),
    CHECK (end_at > start_at),
    CHECK (mode <> 'OFFLINE' OR room_id IS NOT NULL),
    CHECK (status <> 'BOOKED' OR (project_id IS NOT NULL AND booked_by IS NOT NULL AND booked_at IS NOT NULL)),
    FOREIGN KEY (lecturer_id) REFERENCES lecturer_profiles (user_id),
    FOREIGN KEY (room_id) REFERENCES rooms (id),
    FOREIGN KEY (project_id, lecturer_id) REFERENCES thesis_projects (id, advisor_id),
    FOREIGN KEY (project_id, booked_by) REFERENCES thesis_project_members (project_id, student_id)
);
CREATE TABLE defense_councils (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    period_id INTEGER NOT NULL,
    code TEXT NOT NULL,
    name TEXT NOT NULL,
    room_id INTEGER NOT NULL,
    start_at DATETIME NOT NULL,
    end_at DATETIME NOT NULL,
    status TEXT NOT NULL DEFAULT 'DRAFT',
    created_by INTEGER NOT NULL,
    approved_by INTEGER,
    approved_at DATETIME,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (period_id, code),
    CHECK (end_at > start_at),
    CHECK (status <> 'APPROVED' OR (approved_by IS NOT NULL AND approved_at IS NOT NULL)),
    FOREIGN KEY (period_id) REFERENCES thesis_periods (id),
    FOREIGN KEY (room_id) REFERENCES rooms (id),
    FOREIGN KEY (created_by) REFERENCES users (id),
    FOREIGN KEY (approved_by) REFERENCES users (id)
);
CREATE TABLE council_members (
    council_id INTEGER NOT NULL,
    lecturer_id INTEGER NOT NULL,
    role TEXT NOT NULL,
    PRIMARY KEY (council_id, lecturer_id),
    FOREIGN KEY (council_id) REFERENCES defense_councils (id) ON DELETE CASCADE,
    FOREIGN KEY (lecturer_id) REFERENCES lecturer_profiles (user_id)
);
CREATE UNIQUE INDEX uq_council_one_chair_one_secretary ON council_members (council_id, role) WHERE role <> 'MEMBER';
CREATE TABLE defense_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    council_id INTEGER NOT NULL,
    project_id INTEGER NOT NULL UNIQUE,
    reviewer_id INTEGER NOT NULL,
    order_no INTEGER NOT NULL,
    start_at DATETIME NOT NULL,
    end_at DATETIME NOT NULL,
    UNIQUE (council_id, order_no),
    CHECK (end_at > start_at),
    FOREIGN KEY (council_id) REFERENCES defense_councils (id) ON DELETE CASCADE,
    FOREIGN KEY (project_id) REFERENCES thesis_projects (id),
    FOREIGN KEY (reviewer_id) REFERENCES lecturer_profiles (user_id)
);
CREATE TABLE grade_rubrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    period_id INTEGER NOT NULL,
    grader_role TEXT NOT NULL,
    name TEXT NOT NULL,
    weight REAL NOT NULL DEFAULT 1.0,
    is_active INTEGER NOT NULL DEFAULT 1,
    UNIQUE (period_id, grader_role),
    FOREIGN KEY (period_id) REFERENCES thesis_periods (id)
);
CREATE TABLE grades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    student_id INTEGER NOT NULL,
    rubric_id INTEGER NOT NULL,
    grader_role TEXT NOT NULL,
    grader_id INTEGER NOT NULL,
    total_score REAL NOT NULL,
    comment TEXT,
    status TEXT NOT NULL DEFAULT 'DRAFT',
    submitted_at DATETIME,
    approved_by INTEGER,
    approved_at DATETIME,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (project_id, student_id, grader_role, grader_id),
    CHECK (total_score BETWEEN 0 AND 10),
    FOREIGN KEY (project_id) REFERENCES thesis_projects (id),
    FOREIGN KEY (rubric_id) REFERENCES grade_rubrics (id)
);
CREATE TABLE notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    type TEXT NOT NULL,
    title TEXT NOT NULL,
    body TEXT,
    ref_type TEXT,
    ref_id INTEGER,
    is_read INTEGER NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
);
"""


class ASGIClient:
    """Minimal dependency-free ASGI client for testing FastAPI endpoints."""

    def request(
        self,
        method: str,
        path: str,
        *,
        json_body: dict | list | None = None,
        headers: dict[str, str] | None = None,
        query: dict[str, str] | None = None,
    ) -> tuple[int, dict | list | str | None, dict[str, str]]:
        return asyncio.run(self._call(method, path, json_body=json_body, headers=headers, query=query))

    async def _call(
        self,
        method: str,
        path: str,
        *,
        json_body: dict | list | None = None,
        headers: dict[str, str] | None = None,
        query: dict[str, str] | None = None,
    ):
        body_bytes = b""
        req_headers = [(b"host", b"testserver")]
        if json_body is not None:
            body_bytes = json.dumps(json_body).encode("utf-8")
            req_headers.append((b"content-type", b"application/json"))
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
                return {"type": "http.request", "body": body_bytes, "more_body": False}
            await done.wait()
            return {"type": "http.disconnect"}

        async def send(message):
            nonlocal status_code, resp_headers
            if message["type"] == "http.response.start":
                status_code = message["status"]
                resp_headers = {
                    k.decode("latin-1"): v.decode("latin-1")
                    for k, v in message.get("headers", [])
                }
            elif message["type"] == "http.response.body":
                chunks.append(message.get("body", b""))
                if not message.get("more_body", False):
                    done.set()

        await app(scope, receive, send)
        raw = b"".join(chunks)
        if not raw:
            return status_code, None, resp_headers
        content_type = resp_headers.get("content-type", "")
        if "application/json" in content_type:
            return status_code, json.loads(raw.decode("utf-8")), resp_headers
        return status_code, raw.decode("utf-8", errors="replace"), resp_headers


class BackendSprint2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sqlite3.register_adapter(datetime, lambda dt: dt.strftime("%Y-%m-%d %H:%M:%S"))
        sqlite3.register_adapter(date, lambda d: d.isoformat())
        cls.demo_hash = hash_password("Password@123")

    def setUp(self):
        self.engine = create_engine(
            "sqlite:///:memory:",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )

        @event.listens_for(self.engine, "connect")
        def _fk_pragma(dbapi_connection, _connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

        raw_conn = self.engine.raw_connection()
        try:
            raw_conn.executescript(SCHEMA_SQL)
            raw_conn.commit()
        finally:
            raw_conn.close()

        self.SessionLocal = sessionmaker(bind=self.engine, autoflush=False, expire_on_commit=False)

        def override_get_db():
            with self.SessionLocal() as session:
                yield session

        app.dependency_overrides[get_db] = override_get_db
        self.client = ASGIClient()
        self._seed_demo()

    def tearDown(self):
        app.dependency_overrides.clear()
        self.engine.dispose()

    def _seed_demo(self):
        future_lock = (datetime.now() + timedelta(minutes=15)).strftime("%Y-%m-%d %H:%M:%S")
        with self.SessionLocal() as db:
            for stmt in [
                "INSERT INTO roles (id, code, name) VALUES (1,'STUDENT','SV'),(2,'LECTURER','GV'),(3,'HEAD_OF_DEPT','CNBM'),(4,'ACADEMIC_STAFF','GVu'),(5,'ADMIN','Admin'),(6,'HEAD_OF_FACULTY','CNK')",
                "INSERT INTO departments (id, code, name) VALUES (1,'CS','Khoa KHMT'),(2,'CE','Khoa KTMT')",
                f"INSERT INTO users (id, email, password_hash, full_name, phone, status, failed_login_count, locked_until, must_change_password) VALUES "
                f"(1,'admin@demo.edu.vn','{self.demo_hash}','Quản trị hệ thống',NULL,'ACTIVE',0,NULL,0),"
                f"(2,'an.tran@demo.edu.vn','{self.demo_hash}','Trần Văn An','0900000002','ACTIVE',0,NULL,0),"
                f"(3,'binh.le@demo.edu.vn','{self.demo_hash}','Lê Thị Bình','0900000003','ACTIVE',0,NULL,0),"
                f"(4,'staff@demo.edu.vn','{self.demo_hash}','Nguyễn Thu Hà','0900000004','ACTIVE',0,NULL,0),"
                f"(5,'sv01@sis.demo.edu.vn','{self.demo_hash}','Nguyễn Minh Đức','0911000001','ACTIVE',0,NULL,0),"
                f"(6,'sv02@sis.demo.edu.vn','{self.demo_hash}','Trần Thu Trang',NULL,'ACTIVE',0,NULL,1),"
                f"(7,'sv03@sis.demo.edu.vn','{self.demo_hash}','Hoàng Văn Kiên',NULL,'ACTIVE',3,'{future_lock}',0),"
                f"(8,'disabled@demo.edu.vn','{self.demo_hash}','Tài khoản khóa',NULL,'DISABLED',0,NULL,0),"
                f"(9,'sv04@sis.demo.edu.vn','{self.demo_hash}','Vũ Ngọc Anh',NULL,'ACTIVE',0,NULL,0)",
                "INSERT INTO user_roles (user_id, role_id) VALUES (1,5),(2,2),(2,3),(3,2),(4,4),(5,1),(6,1),(7,1),(8,1),(9,1)",
                "INSERT INTO lecturer_profiles (user_id, lecturer_code, department_id) VALUES (2,'GV001',1),(3,'GV002',1)",
                "INSERT INTO student_profiles (user_id, student_code, department_id) VALUES (5,'20226001',1),(6,'20226002',1),(7,'20226003',1),(8,'20226004',1),(9,'20226005',1)",
                "INSERT INTO semesters (id, code, name, start_date, end_date, is_current) VALUES "
                "(1,'20252','Học kỳ 2025.2','2026-02-02','2026-06-14',0),"
                "(2,'20261','Học kỳ 2026.1','2026-08-24','2027-01-10',1)",
                "INSERT INTO thesis_periods (id, semester_id, name, description) VALUES "
                "(1,1,'Đợt ĐATN HK 2025.2','Đã kết thúc'),"
                "(2,2,'Đợt ĐATN HK 2026.1','Đợt hiện tại')",
                "INSERT INTO period_milestones (period_id, type, name, start_at, end_at) VALUES "
                "(2,'TOPIC_PROPOSAL','GV đề xuất đề tài','2026-09-07 00:00:00','2026-09-20 23:59:59'),"
                "(2,'TOPIC_REGISTRATION','Sinh viên đăng ký đề tài','2026-09-21 00:00:00','2026-10-04 23:59:59')",
                "INSERT INTO topics (id, period_id, department_id, lecturer_id, title, description, max_students, status) VALUES "
                "(1,1,1,3,'Hệ thống gợi ý môn học','Kỳ cũ',2,'CLOSED'),"
                "(2,2,1,3,'Hệ thống quản lý đồ án','Kỳ mới',2,'APPROVED'),"
                "(3,2,1,2,'Chatbot tư vấn tuyển sinh','Chờ duyệt',2,'PENDING_APPROVAL')",
                "INSERT INTO topic_registrations (topic_id, student_id, preference_rank, status) VALUES "
                "(2,5,1,'APPROVED'),(2,6,1,'PENDING')",
                "INSERT INTO thesis_projects (id, topic_id, period_id, advisor_id, status) VALUES "
                "(1,1,1,3,'DEFENDED')",
                "INSERT INTO thesis_project_members (project_id, student_id, period_id) VALUES (1,9,1)",
                "INSERT INTO grade_rubrics (id, period_id, grader_role, name, weight) VALUES "
                "(1,1,'ADVISOR','GVHD',1.0),(2,1,'REVIEWER','PB',1.0),(3,1,'COUNCIL','HD',2.0)",
                "INSERT INTO grades (project_id, student_id, rubric_id, grader_role, grader_id, total_score, status) VALUES "
                "(1,9,1,'ADVISOR',3,8.5,'APPROVED'),(1,9,2,'REVIEWER',2,7.0,'APPROVED'),(1,9,3,'COUNCIL',2,8.2,'SUBMITTED'),(1,9,3,'COUNCIL',3,8.0,'SUBMITTED')",
                "INSERT INTO notifications (user_id, type, title, body, ref_type, ref_id, is_read) VALUES "
                "(5,'DEFENSE_SCHEDULED','Lịch bảo vệ chính thức','Phòng D6-101 lúc 08:00','DEFENSE_SESSION',1,0)",
            ]:
                db.execute(text(stmt))
            db.commit()

    def _login(self, email: str, password: str = "Password@123") -> str:
        status_code, data, _ = self.client.request("POST", "/api/auth/login", json_body={"email": email, "password": password})
        self.assertEqual(status_code, 200, data)
        return data["access_token"]

    def _auth_header(self, token: str) -> dict[str, str]:
        return {"Authorization": f"Bearer {token}"}

    def test_health_and_frontend_static(self):
        code, data, _ = self.client.request("GET", "/health")
        self.assertEqual(code, 200)
        self.assertEqual(data, {"status": "ok"})

        code, html, _ = self.client.request("GET", "/login.html")
        self.assertEqual(code, 200)
        self.assertIn("login-form", html)

    def test_required_password_change_and_admin_reset(self):
        admin = self._auth_header(self._login("admin@demo.edu.vn"))
        email = "first.login@demo.edu.vn"
        account = {"full_name": "Test User", "email": email, "roles": ["ADMIN"], "password": "TempPass123"}
        code, created, _ = self.client.request("POST", "/api/users", headers=admin, json_body=account)
        self.assertEqual(code, 201, created)
        headers = self._auth_header(self._login(email, account["password"]))
        for path in ("/api/semesters", "/api/v1/semesters", "/api/users", "/api/auth/admin-check"):
            with self.subTest(path=path):
                self.assertEqual(self.client.request("GET", path, headers=headers)[0], 403)
        for path in ("/api/auth/me", "/api/v1/auth/me"):
            self.assertTrue(self.client.request("GET", path, headers=headers)[1]["must_change_password"])
        body = {"current_password": "wrong", "new_password": "ChangedPass123"}
        self.assertEqual(self.client.request("POST", "/api/auth/change-password", headers=headers, json_body=body)[0], 400)
        self.assertEqual(self.client.request("GET", "/api/users", headers=headers)[0], 403)
        body["current_password"] = account["password"]
        self.assertEqual(self.client.request("POST", "/api/v1/auth/change-password", headers=headers, json_body=body)[0], 200)
        self.assertEqual(self.client.request("GET", "/api/users", headers=headers)[0], 200)

        path = f"/api/users/{created['id']}"
        reset = {"new_password": "NewTemp123", "must_change_password": None}
        self.assertEqual(self.client.request("PUT", path, headers=admin, json_body=reset)[0], 200)
        self.assertEqual(self.client.request("PUT", path, headers=admin, json_body={"must_change_password": False})[0], 422)
        self.assertEqual(self.client.request("GET", "/api/users", headers=headers)[0], 403)
        fresh = self._auth_header(self._login(email, reset["new_password"]))
        self.assertEqual(self.client.request("GET", "/api/announcements", headers=fresh)[0], 403)

    def test_auth_login_lock_disabled_and_change_password(self):
        # Multi-role login works on both /api and /api/v1 compat alias
        code, data, _ = self.client.request("POST", "/api/auth/login", json_body={"email": "an.tran@demo.edu.vn", "password": "Password@123"})
        self.assertEqual(code, 200)
        self.assertEqual(data["user"]["roles"], ["HEAD_OF_DEPT", "LECTURER"])

        v1_code, _, _ = self.client.request("POST", "/api/v1/auth/login", json_body={"email": "an.tran@demo.edu.vn", "password": "Password@123"})
        self.assertEqual(v1_code, 200)

        # Disabled user: wrong password -> 401, right password -> 403
        code, _, _ = self.client.request("POST", "/api/auth/login", json_body={"email": "disabled@demo.edu.vn", "password": "wrong"})
        self.assertEqual(code, 401)
        code, _, _ = self.client.request("POST", "/api/auth/login", json_body={"email": "disabled@demo.edu.vn", "password": "Password@123"})
        self.assertEqual(code, 403)

        # 3 failed attempts -> 423 lock
        for expected in (401, 401, 423):
            code, _, _ = self.client.request("POST", "/api/auth/login", json_body={"email": "sv01@sis.demo.edu.vn", "password": "bad"})
            self.assertEqual(code, expected)
        code, _, _ = self.client.request("POST", "/api/auth/login", json_body={"email": "sv01@sis.demo.edu.vn", "password": "Password@123"})
        self.assertEqual(code, 423)

        # Change password clears must_change_password
        sv02_token = self._login("sv02@sis.demo.edu.vn")
        code, _, _ = self.client.request(
            "POST",
            "/api/auth/change-password",
            headers=self._auth_header(sv02_token),
            json_body={"current_password": "Password@123", "new_password": "NewPassword123"},
        )
        self.assertEqual(code, 200)
        code, login_data, _ = self.client.request(
            "POST",
            "/api/auth/login",
            json_body={"email": "sv02@sis.demo.edu.vn", "password": "NewPassword123"},
        )
        self.assertEqual(code, 200)
        self.assertFalse(login_data["user"]["must_change_password"])

        # RBAC check
        code, _, _ = self.client.request("GET", "/api/auth/admin-check", headers=self._auth_header(sv02_token))
        self.assertEqual(code, 403)
        admin_token = self._login("admin@demo.edu.vn")
        code, _, _ = self.client.request("GET", "/api/auth/admin-check", headers=self._auth_header(admin_token))
        self.assertEqual(code, 200)

        # Change-password rejections (wrong current, same password, >72 UTF-8 bytes)
        code, _, _ = self.client.request(
            "POST", "/api/auth/change-password", headers=self._auth_header(sv02_token),
            json_body={"current_password": "wrong", "new_password": "AnotherPassword1"},
        )
        self.assertEqual(code, 400)
        code, _, _ = self.client.request(
            "POST", "/api/auth/change-password", headers=self._auth_header(sv02_token),
            json_body={"current_password": "NewPassword123", "new_password": "NewPassword123"},
        )
        self.assertEqual(code, 400)
        code, _, _ = self.client.request(
            "POST", "/api/auth/change-password", headers=self._auth_header(sv02_token),
            json_body={"current_password": "NewPassword123", "new_password": "á" * 40 + "1a"},
        )
        self.assertEqual(code, 422)

        # Unauthenticated / invalid bearer token rejected
        code, _, _ = self.client.request("GET", "/api/auth/me")
        self.assertEqual(code, 401)
        code, _, _ = self.client.request("GET", "/api/auth/me", headers={"Authorization": "Bearer bad-token"})
        self.assertEqual(code, 401)

    def test_unit_assignments(self):
        headers = self._auth_header(self._login("admin@demo.edu.vn"))

        def request(path, body=None, expected=200, method="PUT"):
            status, data, _ = self.client.request(method, "/api/users" + path, headers=headers, json_body=body)
            self.assertEqual(status, expected, data)
            return data

        with self.SessionLocal() as db:
            db.execute(text("INSERT INTO faculties (id,code,name) VALUES (1,'A','A'),(2,'B','B')"))
            db.commit()
        request("/4", {"user_code": "STAFF01"})
        self.assertEqual(request("/4", {"phone": "0900000000"})["user_code"], "STAFF01")
        request("/3", {"roles": ["HEAD_OF_FACULTY"]}, 400)
        request("/3", {"department_id": 999}, 400)
        request("/3", {"department_id": None}, 400)
        request("/3", {"user_code": "STAFF01"}, 409)
        request("/2", {"is_active": False}, 409)
        request("/2", {"department_id": 2}, 409)
        request("/2", {"roles": ["HEAD_OF_DEPT", "HEAD_OF_FACULTY"], "faculty_ids": [1, 2]})
        appointment = {"roles": ["HEAD_OF_FACULTY", "HEAD_OF_DEPT"], "faculty_ids": [1]}
        request("/3", appointment, 409)
        appointment["confirmed_heads"] = {"departments:1": 2, "faculties:1": 99}
        request("/3", appointment, 409)
        appointment["confirmed_heads"]["faculties:1"] = 2
        new = request("/3", appointment)
        self.assertEqual(set(new["roles"]), {"LECTURER", "HEAD_OF_FACULTY", "HEAD_OF_DEPT"})
        request("/3", appointment, 409)
        old = request("/2", {"phone": "0123456789"})
        self.assertEqual(old["faculty_ids"], [2])
        self.assertEqual(set(old["roles"]), {"LECTURER", "HEAD_OF_FACULTY"})
        request("/3", {"faculty_ids": [1, 2], "confirmed_heads": {"faculties:2": 2}})
        self.assertEqual(request("/2", {"department_id": 2})["roles"], ["LECTURER"])
        units = request("/units", method="GET")
        self.assertEqual([f["head_id"] for f in units["faculties"]], [3, 3])
        self.assertEqual(units["departments"][0]["head_id"], 3)
        request("/3", {"is_active": False}, 409)
        request("/3", {"roles": ["LECTURER"], "faculty_ids": []}, 409)
        user = dict(full_name="New", email="new@demo.edu.vn", roles=["STUDENT"], password="Initial123")
        request("", user, 400, "POST")
        request("", dict(user, user_code="SV001"), 400, "POST")
        rows = [dict(line=i, full_name="Test", email=f"test{i}@demo.edu.vn", user_code=f"S{i}",
                     roles=[role], department_code=dept)
                for i, (role, dept) in enumerate([("HEAD_OF_DEPT", "CS"), ("STUDENT", "BAD"),
                                                 ("LECTURER", ""), ("STUDENT", "ce")], 2)]
        result = request("/import", {"rows": rows}, method="POST")
        self.assertEqual([e["line"] for e in result["errors"]], [2, 3, 4])
        self.assertEqual(result["success"], 1)

    def test_users_crud_unlock_and_import(self):
        sv_token = self._login("sv01@sis.demo.edu.vn")
        code, _, _ = self.client.request("GET", "/api/users", headers=self._auth_header(sv_token))
        self.assertEqual(code, 403)

        admin_token = self._login("admin@demo.edu.vn")
        headers = self._auth_header(admin_token)

        # List users
        code, users, _ = self.client.request("GET", "/api/users", headers=headers)
        self.assertEqual(code, 200)
        self.assertEqual(len(users), 9)
        an = next(u for u in users if u["email"] == "an.tran@demo.edu.vn")
        self.assertEqual(an["user_code"], "GV001")
        self.assertIn("created_at", an)

        # Create user
        code, created, _ = self.client.request("POST", "/api/users", headers=headers, json_body={
            "full_name": "Sinh Viên Mới",
            "email": "newsv@sis.hust.edu.vn",
            "user_code": "20226999", "department_id": 1,
            "phone": "0912345678",
            "roles": ["STUDENT"],
            "password": "InitPass123",
            "must_change_password": True,
        })
        self.assertEqual(code, 201, created)
        self.assertEqual(created["user_code"], "20226999")
        self.assertTrue(created["is_active"])

        # Duplicate email / code -> 409
        code, _, _ = self.client.request("POST", "/api/users", headers=headers, json_body={
            "full_name": "Trùng",
            "email": "newsv@sis.hust.edu.vn",
            "user_code": "20226888",
            "roles": ["STUDENT"],
            "password": "InitPass123",
        })
        self.assertEqual(code, 409)
        code, _, _ = self.client.request("POST", "/api/users", headers=headers, json_body={
            "full_name": "Trùng mã",
            "email": "other@sis.hust.edu.vn",
            "user_code": "20226999", "department_id": 1,
            "roles": ["STUDENT"],
            "password": "InitPass123",
        })
        self.assertEqual(code, 409)

        # Update user (disable, then re-enable + reset password)
        code, updated, _ = self.client.request("PUT", f"/api/users/{created['id']}", headers=headers, json_body={"is_active": False})
        self.assertEqual(code, 200)
        self.assertFalse(updated["is_active"])

        code, updated, _ = self.client.request("PUT", f"/api/users/{created['id']}", headers=headers, json_body={
            "is_active": True,
            "new_password": "ResetPass123",
            "must_change_password": True,
        })
        self.assertEqual(code, 200)
        self.assertTrue(updated["is_active"])
        self._login("newsv@sis.hust.edu.vn", "ResetPass123")

        # Filter users by role and query (including whitespace role query)
        code, filtered, _ = self.client.request("GET", "/api/users", headers=headers, query={"role": "LECTURER", "q": "An"})
        self.assertEqual(code, 200)
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0]["email"], "an.tran@demo.edu.vn")

        code, all_users, _ = self.client.request("GET", "/api/users", headers=headers, query={"role": "   "})
        self.assertEqual(code, 200)
        self.assertEqual(len(all_users), 10)

        # Validation edge cases on user creation (>72 byte UTF-8 password, non-edu email, 404 update)
        code, _, _ = self.client.request("POST", "/api/users", headers=headers, json_body={
            "full_name": "UTF8 PW", "email": "utf8@hust.edu.vn", "roles": ["STUDENT"], "password": "á" * 40 + "1a",
        })
        self.assertEqual(code, 422)
        code, _, _ = self.client.request("POST", "/api/users", headers=headers, json_body={
            "full_name": "Non Edu", "email": "user@gmail.com", "roles": ["STUDENT"], "password": "InitPass123",
        })
        self.assertEqual(code, 422)
        code, _, _ = self.client.request("PUT", "/api/users/99999", headers=headers, json_body={"full_name": "Missing"})
        self.assertEqual(code, 404)

        # Removing user_code on student who already has projects/registrations returns 409 cleanly
        code, _, _ = self.client.request("PUT", "/api/users/9", headers=headers, json_body={"user_code": None})
        self.assertEqual(code, 409)

        # Role switch STUDENT -> LECTURER updates profile tables
        code, switched, _ = self.client.request("PUT", f"/api/users/{created['id']}", headers=headers, json_body={
            "roles": ["LECTURER"],
            "user_code": "GV999",
            "department_id": 2,
        })
        self.assertEqual(code, 200, switched)
        self.assertEqual(switched["user_code"], "GV999")
        with self.SessionLocal() as db:
            sp_count = db.execute(text("SELECT COUNT(*) FROM student_profiles WHERE user_id = :id"), {"id": created["id"]}).scalar()
            lp_row = db.execute(text("SELECT lecturer_code, department_id FROM lecturer_profiles WHERE user_id = :id"), {"id": created["id"]}).mappings().first()
            self.assertEqual(sp_count, 0)
            self.assertEqual(dict(lp_row), {"lecturer_code": "GV999", "department_id": 2})

        # Admin cannot disable self or remove own ADMIN role
        code, _, _ = self.client.request("PUT", "/api/users/1", headers=headers, json_body={"is_active": False})
        self.assertEqual(code, 400)
        code, _, _ = self.client.request("PUT", "/api/users/1", headers=headers, json_body={"roles": ["LECTURER"]})
        self.assertEqual(code, 400)

        # Unlock sv03
        code, unlocked, _ = self.client.request("POST", "/api/users/7/unlock", headers=headers)
        self.assertEqual(code, 200)
        self.assertIsNone(unlocked["locked_until"])
        self._login("sv03@sis.demo.edu.vn")

        # Bulk import (including intra-batch duplicates and >255 char email)
        long_email = ("a" * 250) + "@hust.edu.vn"
        code, imp, _ = self.client.request("POST", "/api/users/import", headers=headers, json_body={
            "rows": [
                {"line": 2, "email": "imp1@sis.hust.edu.vn", "full_name": "SV Import 1", "user_code": "20227001", "department_code": "CS", "phone": None, "roles": ["STUDENT"]},
                {"line": 3, "email": "imp2@hust.edu.vn", "full_name": "GV Import", "user_code": "GV777", "phone": "0988777666", "roles": ["LECTURER"], "department_code": "CE"},
                {"line": 4, "email": "sv01@sis.demo.edu.vn", "full_name": "Dup Email", "user_code": "20227002", "phone": None, "roles": ["STUDENT"]},
                {"line": 5, "email": "imp3@sis.hust.edu.vn", "full_name": "Dup Code", "user_code": "20226001", "phone": None, "roles": ["STUDENT"]},
                {"line": 6, "email": "bad@gmail.com", "full_name": "Bad Email", "user_code": None, "phone": None, "roles": ["STUDENT"]},
                {"line": 7, "email": "adm@hust.edu.vn", "full_name": "No Admin Import", "user_code": None, "phone": None, "roles": ["ADMIN"]},
                {"line": 8, "email": "imp1@sis.hust.edu.vn", "full_name": "Intra-batch Dup Email", "user_code": "20227099", "phone": None, "roles": ["STUDENT"]},
                {"line": 9, "email": "imp4@sis.hust.edu.vn", "full_name": "Intra-batch Dup Code", "user_code": "20227001", "phone": None, "roles": ["STUDENT"]},
                {"line": 10, "email": long_email, "full_name": "Long Email", "user_code": None, "phone": None, "roles": ["STUDENT"]},
            ],
        })
        self.assertEqual(code, 200, imp)
        self.assertEqual(imp["total"], 9)
        self.assertEqual(imp["success"], 2)
        self.assertEqual(len(imp["created"]), 2)
        self.assertEqual([c["email"] for c in imp["created"]], ["imp1@sis.hust.edu.vn", "imp2@hust.edu.vn"])
        self.assertEqual(len(imp["errors"]), 7)
        self.assertEqual(
            [e["code"] for e in imp["errors"]],
            ["DUPLICATE_EMAIL", "DUPLICATE_CODE", "INVALID_FORMAT", "OTHER", "DUPLICATE_EMAIL", "DUPLICATE_CODE", "INVALID_FORMAT"],
        )

        # Imported accounts can log in immediately using the returned one-time initial_password
        for created_acc in imp["created"]:
            login_code, login_data, _ = self.client.request(
                "POST",
                "/api/auth/login",
                json_body={"email": created_acc["email"], "password": created_acc["initial_password"]},
            )
            self.assertEqual(login_code, 200, login_data)
            self.assertTrue(login_data["user"]["must_change_password"])
            imported = self._auth_header(login_data["access_token"])
            self.assertEqual(self.client.request("GET", "/api/semesters", headers=imported)[0], 403)

        with self.SessionLocal() as db:
            batch = db.execute(text("SELECT total_rows, success_rows, error_rows FROM user_import_batches")).mappings().first()
            err_count = db.execute(text("SELECT COUNT(*) FROM user_import_errors")).scalar()
            imp_user = db.execute(text("SELECT must_change_password FROM users WHERE email = 'imp1@sis.hust.edu.vn'")).scalar()
            self.assertEqual(dict(batch), {"total_rows": 9, "success_rows": 2, "error_rows": 7})
            self.assertEqual(err_count, 7)
            self.assertEqual(imp_user, 1)

    def test_archive_boundary_and_all_topic_statuses(self):
        headers = self._auth_header(self._login("sv01@sis.demo.edu.vn"))
        today = datetime.now(LOCAL_TZ).date()
        path = "/api/semesters/2/archive"
        self.assertEqual(self.client.request("GET", "/api/semesters/999/archive", headers=headers)[0], 404)
        for current, offset in [(1, -1), (0, 0), (0, 1), (0, -1)]:
            with self.subTest(current=current, offset=offset):
                with self.SessionLocal() as db:
                    db.execute(text("UPDATE semesters SET start_date=:start, end_date=:end, is_current=:cur WHERE id=2"),
                               {"start": today - timedelta(days=100), "end": today + timedelta(days=offset), "cur": current})
                    db.commit()
                semester = self.client.request("GET", "/api/semesters/2", headers=headers)[1]
                archived = not current and offset < 0
                self.assertEqual(semester["is_archived"], archived)
                for url in (path, "/api/v1/semesters/2/archive"):
                    code, data, _ = self.client.request("GET", url, headers=headers)
                    self.assertEqual(code, 200 if archived else 400, data)
                    if archived:
                        self.assertEqual({t["status"] for t in data["topics"]}, {"APPROVED", "PENDING_APPROVAL"})

    def test_semesters_periods_topics_and_archive(self):
        sv_token = self._login("sv01@sis.demo.edu.vn")
        staff_token = self._login("staff@demo.edu.vn")
        lecturer_token = self._login("binh.le@demo.edu.vn")

        # Semesters list includes nested periods & milestones
        code, sems, _ = self.client.request("GET", "/api/semesters", headers=self._auth_header(sv_token))
        self.assertEqual(code, 200)
        self.assertEqual(len(sems), 2)
        current_sem = next(s for s in sems if s["is_current"])
        self.assertEqual(len(current_sem["periods"]), 1)
        self.assertEqual(len(current_sem["periods"][0]["milestones"]), 2)

        # Student cannot create semester
        code, _, _ = self.client.request("POST", "/api/semesters", headers=self._auth_header(sv_token), json_body={
            "code": "20262", "name": "Học kỳ 2026.2", "start_date": "2027-02-01", "end_date": "2027-06-15", "is_current": False,
        })
        self.assertEqual(code, 403)

        # Staff creates new current semester -> unsets old is_current
        code, created_sem, _ = self.client.request("POST", "/api/semesters", headers=self._auth_header(staff_token), json_body={
            "code": "20262", "name": "Học kỳ 2026.2", "start_date": "2027-02-01", "end_date": "2027-06-15", "is_current": True,
        })
        self.assertEqual(code, 201, created_sem)
        self.assertTrue(created_sem["is_current"])
        code, old_sem, _ = self.client.request("GET", "/api/semesters/2", headers=self._auth_header(staff_token))
        self.assertFalse(old_sem["is_current"])

        # Create period with milestones missing 'name' (as frontend sends)
        code, period, _ = self.client.request(
            "POST",
            f"/api/semesters/{created_sem['id']}/periods",
            headers=self._auth_header(staff_token),
            json_body={
                "name": "Đợt ĐATN HK 2026.2",
                "description": "Đợt chính",
                "milestones": [
                    {"type": "TOPIC_PROPOSAL", "start_at": "2027-02-05T00:00", "end_at": "2027-02-15T23:59"},
                    {"type": "TOPIC_REGISTRATION", "start_at": "2027-02-16T00:00", "end_at": "2027-02-28T23:59"},
                ],
            },
        )
        self.assertEqual(code, 201, period)
        self.assertEqual(period["milestones"][0]["name"], "GV đề xuất đề tài")

        # Update period via /api/periods/{id}
        code, updated_period, _ = self.client.request(
            "PUT",
            f"/api/periods/{period['id']}",
            headers=self._auth_header(staff_token),
            json_body={
                "name": "Đợt ĐATN HK 2026.2 (Cập nhật)",
                "description": None,
                "milestones": [
                    {"type": "TOPIC_PROPOSAL", "start_at": "2027-02-05T00:00", "end_at": "2027-02-15T23:59"},
                    {"type": "TOPIC_REGISTRATION", "start_at": "2027-02-16T00:00", "end_at": "2027-02-28T23:59"},
                    {"type": "REPORT_SUBMISSION", "start_at": "2027-05-20T00:00", "end_at": "2027-05-30T23:59"},
                ],
            },
        )
        self.assertEqual(code, 200, updated_period)
        self.assertEqual(len(updated_period["milestones"]), 3)

        # Invalid milestone ordering rejected (adjacent and skipped pairs)
        code, _, _ = self.client.request(
            "PUT",
            f"/api/periods/{period['id']}",
            headers=self._auth_header(staff_token),
            json_body={
                "name": "Sai thứ tự",
                "description": None,
                "milestones": [
                    {"type": "TOPIC_PROPOSAL", "start_at": "2027-02-05T00:00", "end_at": "2027-02-20T23:59"},
                    {"type": "TOPIC_REGISTRATION", "start_at": "2027-02-18T00:00", "end_at": "2027-02-28T23:59"},
                ],
            },
        )
        self.assertEqual(code, 422)
        code, _, _ = self.client.request(
            "PUT",
            f"/api/periods/{period['id']}",
            headers=self._auth_header(staff_token),
            json_body={
                "name": "Sai thứ tự nhảy cóc",
                "description": None,
                "milestones": [
                    {"type": "TOPIC_PROPOSAL", "start_at": "2027-05-01T00:00", "end_at": "2027-05-10T23:59"},
                    {"type": "DEFENSE", "start_at": "2027-02-18T00:00", "end_at": "2027-02-28T23:59"},
                ],
            },
        )
        self.assertEqual(code, 422)
        code, _, _ = self.client.request(
            "PUT",
            f"/api/periods/{period['id']}",
            headers=self._auth_header(staff_token),
            json_body={
                "name": "Ngoài học kỳ",
                "description": None,
                "milestones": [
                    {"type": "TOPIC_PROPOSAL", "start_at": "2027-01-01T00:00", "end_at": "2027-02-10T23:59"},
                ],
            },
        )
        self.assertEqual(code, 400)

        # Out-of-bounds semester shrink blocked
        code, _, _ = self.client.request("PUT", f"/api/semesters/{created_sem['id']}", headers=self._auth_header(staff_token), json_body={
            "code": "20262", "name": "Học kỳ 2026.2", "start_date": "2027-02-01", "end_date": "2027-05-01", "is_current": True,
        })
        self.assertEqual(code, 400)

        # Current semester, periods, and projects endpoints
        code, cur, _ = self.client.request("GET", "/api/semesters/current", headers=self._auth_header(sv_token))
        self.assertEqual(code, 200)
        self.assertEqual(cur["code"], "20262")
        code, cur_periods, _ = self.client.request("GET", f"/api/semesters/{created_sem['id']}/periods", headers=self._auth_header(sv_token))
        self.assertEqual(code, 200)
        self.assertEqual(len(cur_periods), 1)
        code, old_projects, _ = self.client.request("GET", "/api/semesters/1/projects", headers=self._auth_header(sv_token))
        self.assertEqual(code, 200)
        self.assertEqual(old_projects[0]["students"], ["Vũ Ngọc Anh"])

        # Topics include_unapproved RBAC
        code, topics_sv, _ = self.client.request("GET", "/api/semesters/2/topics", headers=self._auth_header(sv_token))
        self.assertEqual(code, 200)
        self.assertEqual(len(topics_sv), 1)
        code, _, _ = self.client.request(
            "GET", "/api/semesters/2/topics", headers=self._auth_header(sv_token), query={"include_unapproved": "true"}
        )
        self.assertEqual(code, 403)
        # Giảng viên chỉ thấy đề tài chưa duyệt của chính mình (topic 3 chờ duyệt là của thầy An)
        code, topics_lec, _ = self.client.request(
            "GET", "/api/semesters/2/topics", headers=self._auth_header(lecturer_token), query={"include_unapproved": "true"}
        )
        self.assertEqual(code, 200)
        self.assertEqual([t["id"] for t in topics_lec], [2])
        # CNBM thấy đề tài chưa duyệt của bộ môn mình; giáo vụ thấy tất cả
        for token in (self._login("an.tran@demo.edu.vn"), staff_token):
            code, topics_all, _ = self.client.request(
                "GET", "/api/semesters/2/topics", headers=self._auth_header(token), query={"include_unapproved": "true"}
            )
            self.assertEqual(code, 200)
            self.assertEqual(len(topics_all), 2)

        # Mixed APPROVED/SUBMITTED grades without a completed council are not official.
        code, arch_sv, _ = self.client.request("GET", "/api/semesters/1/archive", headers=self._auth_header(sv_token))
        self.assertEqual(code, 200, arch_sv)
        self.assertEqual(arch_sv["topics"][0]["registered"], 1)
        self.assertEqual(arch_sv["projects"][0]["students"], ["Vũ Ngọc Anh"])
        self.assertIsNone(arch_sv["projects"][0]["final_score"])

        code, arch_lec, _ = self.client.request("GET", "/api/semesters/1/archive", headers=self._auth_header(lecturer_token))
        self.assertEqual(code, 200)
        self.assertIsNone(arch_lec["projects"][0]["final_score"])

    def test_announcements(self):
        sv_token = self._login("sv01@sis.demo.edu.vn")
        code, items, _ = self.client.request("GET", "/api/announcements", headers=self._auth_header(sv_token))
        self.assertEqual(code, 200)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["source"], "Hội đồng bảo vệ")
        self.assertFalse(items[0]["pinned"])

        admin_token = self._login("admin@demo.edu.vn")
        code, empty_items, _ = self.client.request("GET", "/api/announcements", headers=self._auth_header(admin_token))
        self.assertEqual(code, 200)
        self.assertEqual(empty_items, [])


if __name__ == "__main__":
    unittest.main()
