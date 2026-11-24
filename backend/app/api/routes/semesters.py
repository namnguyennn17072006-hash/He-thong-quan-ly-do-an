from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.semester import PeriodOut, ProjectOut, SemesterOut, TopicOut

router = APIRouter(prefix="/semesters", tags=["Học kỳ"])


@router.get("", response_model=list[SemesterOut])
def list_semesters(current_only: bool = Query(False), db: Session = Depends(get_db)):
    query = """
        SELECT id, code, name, start_date, end_date, is_current
        FROM semesters
    """
    if current_only:
        query += " WHERE is_current = 1"
    query += " ORDER BY start_date DESC"
    return db.execute(text(query)).mappings().all()


@router.get("/current", response_model=SemesterOut)
def get_current_semester(db: Session = Depends(get_db)):
    row = db.execute(text("""
        SELECT id, code, name, start_date, end_date, is_current
        FROM semesters WHERE is_current = 1 LIMIT 1
    """)).mappings().first()
    if row is None:
        raise HTTPException(status_code=404, detail="Chưa cấu hình học kỳ hiện tại")
    return row


@router.get("/{semester_id}", response_model=SemesterOut)
def get_semester(semester_id: int, db: Session = Depends(get_db)):
    row = db.execute(text("""
        SELECT id, code, name, start_date, end_date, is_current
        FROM semesters WHERE id = :id
    """), {"id": semester_id}).mappings().first()
    if row is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy học kỳ")
    return row


@router.get("/{semester_id}/periods", response_model=list[PeriodOut])
def list_periods(semester_id: int, db: Session = Depends(get_db)):
    ensure_semester_exists(semester_id, db)
    rows = db.execute(text("""
        SELECT p.id AS period_id, p.name AS period_name, p.description,
               m.id AS milestone_id, m.type AS milestone_type, m.name AS milestone_name,
               m.start_at, m.end_at
        FROM thesis_periods p
        LEFT JOIN period_milestones m ON m.period_id = p.id
        WHERE p.semester_id = :semester_id
        ORDER BY p.id, m.start_at
    """), {"semester_id": semester_id}).mappings().all()
    periods: dict[int, dict] = {}
    for row in rows:
        period = periods.setdefault(row["period_id"], {
            "id": row["period_id"], "name": row["period_name"],
            "description": row["description"], "milestones": [],
        })
        if row["milestone_id"] is not None:
            period["milestones"].append({
                "id": row["milestone_id"], "type": row["milestone_type"],
                "name": row["milestone_name"], "start_at": row["start_at"],
                "end_at": row["end_at"],
            })
    return list(periods.values())


@router.get("/{semester_id}/topics", response_model=list[TopicOut])
def list_topics(semester_id: int, db: Session = Depends(get_db)):
    ensure_semester_exists(semester_id, db)
    return db.execute(text("""
        SELECT t.id, t.period_id, t.title, t.description, t.required_skills,
               t.max_students, t.status, u.full_name AS lecturer_name
        FROM topics t
        JOIN thesis_periods p ON p.id = t.period_id
        JOIN users u ON u.id = t.lecturer_id
        WHERE p.semester_id = :semester_id AND t.status = 'APPROVED'
        ORDER BY t.title
    """), {"semester_id": semester_id}).mappings().all()


@router.get("/{semester_id}/projects", response_model=list[ProjectOut])
def list_projects(semester_id: int, db: Session = Depends(get_db)):
    ensure_semester_exists(semester_id, db)
    rows = db.execute(text("""
        SELECT pr.id, pr.topic_id, t.title AS topic_title,
               pr.advisor_id, advisor.full_name AS advisor_name, pr.status,
               member.full_name AS student_name
        FROM thesis_projects pr
        JOIN thesis_periods period ON period.id = pr.period_id
        JOIN topics t ON t.id = pr.topic_id
        JOIN users advisor ON advisor.id = pr.advisor_id
        LEFT JOIN thesis_project_members pm ON pm.project_id = pr.id
        LEFT JOIN users member ON member.id = pm.student_id
        WHERE period.semester_id = :semester_id
        ORDER BY pr.id, member.full_name
    """), {"semester_id": semester_id}).mappings().all()
    projects: dict[int, dict] = {}
    for row in rows:
        project = projects.setdefault(row["id"], {
            "id": row["id"], "topic_id": row["topic_id"], "topic_title": row["topic_title"],
            "advisor_id": row["advisor_id"], "advisor_name": row["advisor_name"],
            "status": row["status"], "students": [],
        })
        if row["student_name"] is not None:
            project["students"].append(row["student_name"])
    return list(projects.values())


def ensure_semester_exists(semester_id: int, db: Session) -> None:
    exists = db.execute(text("SELECT 1 FROM semesters WHERE id = :id"), {"id": semester_id}).first()
    if exists is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy học kỳ")
