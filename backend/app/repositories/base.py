from typing import Any

from sqlalchemy import bindparam, text
from sqlalchemy.orm import Session


class BaseRepository:
    """Lớp cơ sở cho tầng Repository, đóng gói thao tác truy vấn SQLAlchemy Session."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def lock_clause(self) -> str:
        """Trả về ` FOR UPDATE` khi chạy MySQL (SQLite trong unit test không hỗ trợ)."""
        return " FOR UPDATE" if self.db.get_bind().dialect.name == "mysql" else ""

    def _prepare(self, sql: str, params: dict[str, Any] | None = None):
        stmt = text(sql)
        if params:
            expanding_keys = [k for k, v in params.items() if isinstance(v, (list, tuple))]
            if expanding_keys:
                stmt = stmt.bindparams(*(bindparam(k, expanding=True) for k in expanding_keys))
        return stmt

    def fetch_one(self, sql: str, params: dict[str, Any] | None = None) -> dict[str, Any] | None:
        row = self.db.execute(self._prepare(sql, params), params or {}).mappings().first()
        return dict(row) if row is not None else None

    def fetch_all(self, sql: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        rows = self.db.execute(self._prepare(sql, params), params or {}).mappings().all()
        return [dict(r) for r in rows]

    def fetch_scalar(self, sql: str, params: dict[str, Any] | None = None) -> Any:
        return self.db.execute(self._prepare(sql, params), params or {}).scalar()

    def fetch_scalars(self, sql: str, params: dict[str, Any] | None = None) -> list[Any]:
        return list(self.db.execute(self._prepare(sql, params), params or {}).scalars().all())

    def execute(self, sql: str, params: dict[str, Any] | None = None):
        return self.db.execute(self._prepare(sql, params), params or {})
