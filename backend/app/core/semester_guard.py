"""Kiểm tra học kỳ của bản ghi trong cùng giao dịch với thao tác ghi."""

from datetime import date

from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.semester import semester_is_archived


def require_writable_semester(
    db: Session, *, semester_id: int | None = None, period_id: int | None = None,
    project_id: int | None = None, editing_semester: bool = False,
) -> None:
    if sum(key is not None for key in (semester_id, period_id, project_id)) != 1:
        raise ValueError("Cần xác định đúng một học kỳ, đợt hoặc đồ án")

    sql = "SELECT s.is_current, s.end_date FROM semesters s"
    if semester_id is not None:
        sql += " WHERE s.id = :id"
        key = semester_id
    else:
        sql += " JOIN thesis_periods p ON p.semester_id = s.id"
        if period_id is not None:
            sql += " WHERE p.id = :id"
            key = period_id
        else:
            sql += " JOIN thesis_projects pr ON pr.period_id = p.id WHERE pr.id = :id"
            key = project_id

    # MySQL locking read sees the latest committed state even under REPEATABLE READ.
    # Shared locks allow concurrent writes to different records in the same semester.
    if db.get_bind().dialect.name == "mysql":
        sql += " FOR UPDATE OF s" if editing_semester else " FOR SHARE OF s"
    row = db.execute(text(sql), {"id": key}).first()
    if row is None:
        raise HTTPException(404, "Không tìm thấy học kỳ")
    end = row.end_date
    if isinstance(end, str):  # SQLite
        end = date.fromisoformat(end)
    if semester_is_archived(row.is_current, end):
        raise HTTPException(409, "Học kỳ đã được lưu trữ. Không thể thay đổi dữ liệu của học kỳ này.")
