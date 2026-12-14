from datetime import date
import io
import unittest
import zipfile

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.core.events import (
    AuditLogObserver,
    DatabaseNotificationObserver,
    DomainEvent,
    DomainEventBus,
    DomainEventObserver,
    event_bus,
)
from app.core.strategies.attachment_validation import (
    AttachmentValidationContext,
    AttachmentValidatorStrategy,
    DocxValidationStrategy,
    PdfValidationStrategy,
    attachment_validator,
)
from app.core.strategies.milestone_schedule import (
    MonthlyMilestoneStrategy,
    WeeklyMilestoneStrategy,
    get_milestone_schedule_strategy,
)
from app.core.strategies.progress_summary import (
    LecturerProgressSummaryStrategy,
    ManagerProgressSummaryStrategy,
    StudentProgressSummaryStrategy,
    resolve_progress_summary_strategy,
)
from app.db.session import SessionLocal, engine
from app.repositories import (
    NotificationRepository,
    ProjectRepository,
    SemesterRepository,
    TopicRepository,
    UserRepository,
)


def _make_valid_docx_bytes() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", "<Types/>")
        zf.writestr("word/document.xml", "<w:document/>")
    return buf.getvalue()


class DesignPatternsTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
        self.Session = sessionmaker(bind=self.engine, autoflush=False, expire_on_commit=False)
        with self.engine.begin() as conn:
            raw_conn = conn.connection.driver_connection
            raw_conn.executescript(
                """
                CREATE TABLE users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email VARCHAR(255) NOT NULL UNIQUE,
                    password_hash VARCHAR(255) NOT NULL,
                    full_name VARCHAR(150) NOT NULL,
                    phone VARCHAR(30),
                    status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
                    failed_login_count INTEGER NOT NULL DEFAULT 0,
                    locked_until DATETIME,
                    last_login_at DATETIME,
                    must_change_password INTEGER NOT NULL DEFAULT 0,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE roles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    code VARCHAR(50) NOT NULL UNIQUE
                );
                CREATE TABLE user_roles (
                    user_id INTEGER NOT NULL,
                    role_id INTEGER NOT NULL
                );
                CREATE TABLE student_profiles (
                    user_id INTEGER PRIMARY KEY,
                    student_code VARCHAR(32),
                    class_name VARCHAR(64)
                );
                CREATE TABLE lecturer_profiles (
                    user_id INTEGER PRIMARY KEY,
                    lecturer_code VARCHAR(32),
                    department_id INTEGER
                );
                CREATE TABLE notifications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    type VARCHAR(50) NOT NULL,
                    title VARCHAR(200) NOT NULL,
                    body TEXT,
                    ref_type VARCHAR(50),
                    ref_id INTEGER,
                    is_read INTEGER NOT NULL DEFAULT 0,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                );
                INSERT INTO users (id, email, password_hash, full_name, status)
                VALUES (1, 'sv@demo.edu.vn', 'hash', 'Nguyen Van A', 'ACTIVE');
                INSERT INTO roles (id, code) VALUES (1, 'STUDENT');
                INSERT INTO user_roles (user_id, role_id) VALUES (1, 1);
                """
            )

    def tearDown(self):
        self.engine.dispose()

    def test_singleton_pattern_instances(self):
        self.assertIs(DomainEventBus.get_instance(), event_bus)
        self.assertIs(AttachmentValidationContext.get_instance(), attachment_validator)
        self.assertIsNotNone(settings)
        self.assertIsNotNone(engine)
        self.assertIsNotNone(SessionLocal)

        observer_types = {type(obs) for obs in event_bus.observers}
        self.assertIn(DatabaseNotificationObserver, observer_types)
        self.assertIn(AuditLogObserver, observer_types)

    def test_strategy_attachment_validation_and_extensibility(self):
        self.assertIsInstance(attachment_validator.get_strategy(".pdf"), PdfValidationStrategy)
        self.assertIsInstance(attachment_validator.get_strategy(".docx"), DocxValidationStrategy)

        name, mime = attachment_validator.validate("bao-cao.pdf", "application/pdf", b"%PDF-1.7\nhello")
        self.assertEqual((name, mime), ("bao-cao.pdf", "application/pdf"))

        name, mime = attachment_validator.validate("bao-cao.docx", None, _make_valid_docx_bytes())
        self.assertEqual(name, "bao-cao.docx")
        self.assertEqual(mime, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")

        with self.assertRaises(ValueError):
            attachment_validator.validate("fake.pdf", "application/pdf", b"not-a-pdf")

        # Kiểm chứng Open/Closed: đăng ký thêm strategy mới trên context độc lập
        class TxtStrategy(AttachmentValidatorStrategy):
            @property
            def extension(self) -> str:
                return ".txt"

            @property
            def expected_mime(self) -> str:
                return "text/plain"

            def validate_content(self, data: bytes) -> None:
                data.decode("utf-8")

        custom_ctx = AttachmentValidationContext([PdfValidationStrategy(), TxtStrategy()])
        self.assertEqual(custom_ctx.validate("note.txt", "text/plain", b"hello"), ("note.txt", "text/plain"))

    def test_strategy_milestone_schedule_and_progress_summary(self):
        weekly = get_milestone_schedule_strategy("WEEKLY")
        monthly = get_milestone_schedule_strategy("MONTHLY")
        self.assertIsInstance(weekly, WeeklyMilestoneStrategy)
        self.assertIsInstance(monthly, MonthlyMilestoneStrategy)

        self.assertEqual(weekly.compute_due_date(date(2026, 1, 1), 2), date(2026, 1, 15))
        # Ngày 31/01 + 1 tháng phải kẹp đúng ngày 28/02/2026
        self.assertEqual(monthly.compute_due_date(date(2026, 1, 31), 1), date(2026, 2, 28))

        self.assertIsInstance(resolve_progress_summary_strategy({"STUDENT"}), StudentProgressSummaryStrategy)
        self.assertIsInstance(
            resolve_progress_summary_strategy({"LECTURER", "HEAD_OF_DEPT"}),
            LecturerProgressSummaryStrategy,
        )
        self.assertIsInstance(resolve_progress_summary_strategy({"ADMIN"}), ManagerProgressSummaryStrategy)

    def test_observer_pattern_atomic_notification_and_custom_subscriber(self):
        received: list[DomainEvent] = []

        class RecordingObserver(DomainEventObserver):
            def handle(self, event: DomainEvent, db) -> None:
                received.append(event)

        recorder = RecordingObserver()
        event_bus.subscribe(recorder)
        try:
            with self.Session() as db:
                ev = DomainEvent(
                    event_type="TASK_ASSIGNED",
                    recipient_ids=(1,),
                    title="Công việc mới",
                    body="Hoàn thiện tài liệu Design Patterns",
                    ref_type="TASK",
                    ref_id=99,
                )
                event_bus.publish(ev, db)
                db.commit()

                notifs = NotificationRepository(db).list_for_user(1)
                self.assertEqual(len(notifs), 1)
                self.assertEqual(notifs[0]["type"], "TASK_ASSIGNED")
                self.assertEqual(len(received), 1)

                # Kiểm chứng rollback nguyên tử khi giao dịch hủy
                event_bus.publish(
                    DomainEvent(
                        event_type="ROLLBACK_TEST",
                        recipient_ids=(1,),
                        title="Rollback",
                        body="Must not persist",
                        ref_type="TASK",
                        ref_id=100,
                    ),
                    db,
                )
                db.rollback()
                self.assertEqual(len(NotificationRepository(db).list_for_user(1)), 1)
        finally:
            event_bus.unsubscribe(recorder)

    def test_repository_layer_encapsulation(self):
        with self.Session() as db:
            user_repo = UserRepository(db)
            self.assertEqual(user_repo.lock_clause(), "")
            u = user_repo.get_auth_user_by_email("SV@DEMO.EDU.VN")
            self.assertIsNotNone(u)
            self.assertEqual(user_repo.get_role_codes(1), ["STUDENT"])
            self.assertEqual(user_repo.get_role_map(), {"STUDENT": 1})

            notif_repo = NotificationRepository(db)
            notif_repo.create(
                user_id=1,
                type_="SYSTEM",
                title="Chào mừng",
                body="Kiểm thử Repository",
                ref_type="PROJECT",
                ref_id=7,
            )
            db.commit()
            items = notif_repo.list_for_user(1, unread_only=True)
            self.assertEqual(len(items), 1)
            self.assertEqual(notif_repo.resolve_project_ids(items), {("PROJECT", 7): 7})
            self.assertEqual(notif_repo.mark_all_read(1), 1)
            db.commit()
            self.assertEqual(len(notif_repo.list_for_user(1, unread_only=True)), 0)

            # Kiểm tra khởi tạo các Repository miền khác
            self.assertIsNotNone(SemesterRepository(db))
            self.assertIsNotNone(TopicRepository(db))
            self.assertIsNotNone(ProjectRepository(db))


if __name__ == "__main__":
    unittest.main()
