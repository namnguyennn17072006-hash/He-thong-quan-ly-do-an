from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
import logging
from threading import Lock

from sqlalchemy.orm import Session

from app.repositories.notification_repository import NotificationRepository

logger = logging.getLogger("app.domain_events")


@dataclass(frozen=True)
class DomainEvent:
    """Sự kiện nghiệp vụ phát sinh từ các thao tác đề tài, đồ án, báo cáo, lịch họp."""

    event_type: str
    recipient_ids: tuple[int, ...]
    title: str
    body: str
    ref_type: str
    ref_id: int
    occurred_at: datetime = field(default_factory=lambda: datetime.now().replace(microsecond=0))


class DomainEventObserver(ABC):
    """Giao diện Observer lắng nghe các `DomainEvent` từ `DomainEventBus`."""

    def supports(self, event: DomainEvent) -> bool:
        return True

    @abstractmethod
    def handle(self, event: DomainEvent, db: Session) -> None:
        """Xử lý sự kiện trong cùng ngữ cảnh giao dịch `db` (đảm bảo rollback nguyên tử)."""


class DatabaseNotificationObserver(DomainEventObserver):
    """Observer ghi thông báo nội bộ vào bảng `notifications` thông qua `NotificationRepository`."""

    def handle(self, event: DomainEvent, db: Session) -> None:
        repo = NotificationRepository(db)
        for recipient_id in event.recipient_ids:
            repo.create(
                user_id=recipient_id,
                type_=event.event_type,
                title=event.title,
                body=event.body,
                ref_type=event.ref_type,
                ref_id=event.ref_id,
            )


class AuditLogObserver(DomainEventObserver):
    """Observer ghi nhật ký sự kiện nghiệp vụ phục vụ theo dõi vận hành và mở rộng kiểm toán."""

    def handle(self, event: DomainEvent, db: Session) -> None:
        logger.info(
            "domain_event type=%s ref=%s:%s recipients=%d",
            event.event_type,
            event.ref_type,
            event.ref_id,
            len(event.recipient_ids),
        )


class DomainEventBus:
    """
    Subject (Observer Pattern) kiêm Singleton quản lý danh sách Observer và điều phối sự kiện.
    Cho phép gắn thêm kênh mới (ví dụ Email SMTP Observer) mà không sửa code các route nghiệp vụ.
    """

    _instance: "DomainEventBus | None" = None
    _lock: Lock = Lock()

    def __init__(self) -> None:
        self._observers: list[DomainEventObserver] = []

    @classmethod
    def get_instance(cls) -> "DomainEventBus":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    bus = cls()
                    bus.subscribe(DatabaseNotificationObserver())
                    bus.subscribe(AuditLogObserver())
                    cls._instance = bus
        return cls._instance

    @property
    def observers(self) -> tuple[DomainEventObserver, ...]:
        return tuple(self._observers)

    def subscribe(self, observer: DomainEventObserver) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def unsubscribe(self, observer: DomainEventObserver) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def publish(self, event: DomainEvent, db: Session) -> None:
        for observer in tuple(self._observers):
            if observer.supports(event):
                observer.handle(event, db)


event_bus = DomainEventBus.get_instance()
