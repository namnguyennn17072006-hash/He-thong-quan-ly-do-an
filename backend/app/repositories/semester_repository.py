from datetime import date, datetime

from app.repositories.base import BaseRepository


def _as_date(value: date | str) -> date:
    return date.fromisoformat(value) if isinstance(value, str) else value


def _as_datetime(value: datetime | str) -> datetime:
    return datetime.fromisoformat(value) if isinstance(value, str) else value


class SemesterRepository(BaseRepository):
    """Repository truy xuất học kỳ, đợt đồ án và các mốc thời gian."""

    def get_periods_by_semester_ids(self, semester_ids: list[int]) -> dict[int, list[dict]]:
        if not semester_ids:
            return {}
        rows = self.fetch_all(
            """
                SELECT p.id AS period_id, p.semester_id, p.name AS period_name, p.description,
                       m.id AS milestone_id, m.type AS milestone_type, m.name AS milestone_name,
                       m.start_at, m.end_at
                FROM thesis_periods p
                LEFT JOIN period_milestones m ON m.period_id = p.id
                WHERE p.semester_id IN :semester_ids
                ORDER BY p.id, m.start_at
            """,
            {"semester_ids": semester_ids},
        )
        by_semester: dict[int, dict[int, dict]] = {}
        for row in rows:
            sem_periods = by_semester.setdefault(row["semester_id"], {})
            period = sem_periods.setdefault(
                row["period_id"],
                {
                    "id": row["period_id"],
                    "name": row["period_name"],
                    "description": row["description"],
                    "milestones": [],
                },
            )
            if row["milestone_id"] is not None:
                period["milestones"].append(
                    {
                        "id": row["milestone_id"],
                        "type": row["milestone_type"],
                        "name": row["milestone_name"],
                        "start_at": _as_datetime(row["start_at"]),
                        "end_at": _as_datetime(row["end_at"]),
                    }
                )
        return {sid: list(periods.values()) for sid, periods in by_semester.items()}

    def list_semesters(
        self,
        semester_id: int | None = None,
        current_only: bool = False,
    ) -> list[dict]:
        query = "SELECT id, code, name, start_date, end_date, is_current FROM semesters"
        conditions = []
        params: dict = {}
        if semester_id is not None:
            conditions.append("id = :semester_id")
            params["semester_id"] = semester_id
        if current_only:
            conditions.append("is_current = 1")
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        query += " ORDER BY start_date DESC, id DESC"

        semesters = self.fetch_all(query, params)
        periods_map = self.get_periods_by_semester_ids([s["id"] for s in semesters])
        for sem in semesters:
            sem["start_date"] = _as_date(sem["start_date"])
            sem["end_date"] = _as_date(sem["end_date"])
            sem["is_current"] = bool(sem["is_current"])
            sem["periods"] = periods_map.get(sem["id"], [])
        return semesters

    def get_current_period(self) -> dict | None:
        return self.fetch_one(
            """
                SELECT tp.id, tp.name, tp.semester_id, s.name AS semester_name
                FROM thesis_periods tp
                JOIN semesters s ON s.id = tp.semester_id
                WHERE s.is_current = 1
                ORDER BY tp.id ASC
                LIMIT 1
            """
        )

    def get_period_by_id(self, period_id: int) -> dict | None:
        return self.fetch_one(
            """
                SELECT tp.id, tp.name, tp.semester_id, s.name AS semester_name
                FROM thesis_periods tp
                JOIN semesters s ON s.id = tp.semester_id
                WHERE tp.id = :pid
            """,
            {"pid": period_id},
        )

    def get_period_milestones(self, period_id: int) -> list[dict]:
        return self.fetch_all(
            "SELECT type, name, start_at, end_at FROM period_milestones WHERE period_id = :id",
            {"id": period_id},
        )

    def get_milestone_by_type(self, period_id: int, milestone_type: str) -> dict | None:
        return self.fetch_one(
            """
                SELECT name, start_at, end_at
                FROM period_milestones
                WHERE period_id = :pid AND type = :mtype
                ORDER BY id ASC
                LIMIT 1
            """,
            {"pid": period_id, "mtype": milestone_type},
        )
