from datetime import date, datetime, time

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import bindparam, text
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_roles
from app.db.session import get_db
from app.schemas.semester import (
    ArchiveOut,
    MilestoneIn,
    PeriodOut,
    PeriodSaveRequest,
    ProjectOut,
    SemesterOut,
    SemesterSaveRequest,
    TopicOut,
)

router = APIRouter(prefix="/semesters", tags=["Học kỳ"])
periods_router = APIRouter(prefix="/periods", tags=["Học kỳ"])


def _as_date(value: date | str) -> date:
    return date.fromisoformat(value) if isinstance(value, str) else value


def _as_datetime(value: datetime | str) -> datetime:
    return datetime.fromisoformat(value) if isinstance(value, str) else value


def _fetch_periods_by_semester_ids(db: Session, semester_ids: list[int]) -> dict[int, list[dict]]:
    if not semester_ids:
        return {}
    stmt = text("""
        SELECT p.id AS period_id, p.semester_id, p.name AS period_name, p.description,
               m.id AS milestone_id, m.type AS milestone_type, m.name AS milestone_name,
               m.start_at, m.end_at
        FROM thesis_periods p
        LEFT JOIN period_milestones m ON m.period_id = p.id
        WHERE p.semester_id IN :semester_ids
        ORDER BY p.id, m.start_at
    """).bindparams(bindparam("semester_ids", expanding=True))
    rows = db.execute(stmt, {"semester_ids": semester_ids}).mappings().all()

    by_semester: dict[int, dict[int, dict]] = {}
    for row in rows:
        sem_periods = by_semester.setdefault(row["semester_id"], {})
        period = sem_periods.setdefault(row["period_id"], {
            "id": row["period_id"],
            "name": row["period_name"],
            "description": row["description"],
            "milestones": [],
        })
        if row["milestone_id"] is not None:
            period["milestones"].append({
                "id": row["milestone_id"],
                "type": row["milestone_type"],
                "name": row["milestone_name"],
                "start_at": _as_datetime(row["start_at"]),
                "end_at": _as_datetime(row["end_at"]),
            })
    return {sid: list(periods.values()) for sid, periods in by_semester.items()}


def _fetch_semesters(
    db: Session,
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

    semesters = [dict(row) for row in db.execute(text(query), params).mappings().all()]
    periods_map = _fetch_periods_by_semester_ids(db, [s["id"] for s in semesters])
    for sem in semesters:
        sem["start_date"] = _as_date(sem["start_date"])
        sem["end_date"] = _as_date(sem["end_date"])
        sem["is_current"] = bool(sem["is_current"])
        sem["periods"] = periods_map.get(sem["id"], [])
    return semesters


def _get_semester_or_404(db: Session, semester_id: int) -> dict:
    rows = _fetch_semesters(db, semester_id=semester_id)
    if not rows:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy học kỳ")
    return rows[0]


def _validate_milestones_within_semester(milestones: list[MilestoneIn], semester: dict) -> None:
    sem_start = datetime.combine(semester["start_date"], time.min)
    sem_end = datetime.combine(semester["end_date"], time.max)
    for item in milestones:
        if item.start_at < sem_start or item.end_at > sem_end:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Mốc thời gian nằm ngoài khoảng ngày của học kỳ",
            )


def _replace_period_milestones(db: Session, period_id: int, milestones: list[MilestoneIn]) -> None:
    db.execute(text("DELETE FROM period_milestones WHERE period_id = :period_id"), {"period_id": period_id})
    for item in milestones:
        db.execute(
            text("""
                INSERT INTO period_milestones (period_id, type, name, start_at, end_at)
                VALUES (:period_id, :type, :name, :start_at, :end_at)
            """),
            {
                "period_id": period_id,
                "type": item.type,
                "name": item.name,
                "start_at": item.start_at,
                "end_at": item.end_at,
            },
        )


def _get_period_or_404(db: Session, period_id: int) -> dict:
    row = db.execute(
        text("SELECT id, semester_id, name, description FROM thesis_periods WHERE id = :id"),
        {"id": period_id},
    ).mappings().first()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy đợt đồ án")
    milestones = db.execute(
        text("""
            SELECT id, type, name, start_at, end_at
            FROM period_milestones
            WHERE period_id = :period_id
            ORDER BY start_at, id
        """),
        {"period_id": period_id},
    ).mappings().all()
    return {
        "id": row["id"],
        "semester_id": row["semester_id"],
        "name": row["name"],
        "description": row["description"],
        "milestones": [
            {
                **dict(m),
                "start_at": _as_datetime(m["start_at"]),
                "end_at": _as_datetime(m["end_at"]),
            }
            for m in milestones
        ],
    }


def _compute_project_final_scores(db: Session, semester_id: int) -> dict[int, float]:
    """Compute per-project final score matching v_student_final_scores averaged over students."""
    rows = db.execute(
        text("""
            SELECT g.project_id, g.student_id, g.grader_role,
                   AVG(g.total_score) AS role_avg, r.weight
            FROM grades g
            JOIN thesis_projects pr ON pr.id = g.project_id
            JOIN thesis_periods p ON p.id = pr.period_id
            JOIN grade_rubrics r ON r.period_id = pr.period_id AND r.grader_role = g.grader_role
            WHERE p.semester_id = :semester_id AND g.status IN ('SUBMITTED', 'APPROVED')
            GROUP BY g.project_id, g.student_id, g.grader_role, r.weight
        """),
        {"semester_id": semester_id},
    ).mappings().all()

    by_student: dict[tuple[int, int], list[tuple[float, float]]] = {}
    for row in rows:
        by_student.setdefault((row["project_id"], row["student_id"]), []).append(
            (float(row["role_avg"]), float(row["weight"]))
        )

    by_project: dict[int, list[float]] = {}
    for (project_id, _student_id), entries in by_student.items():
        total_weight = sum(weight for _, weight in entries)
        if total_weight > 0:
            student_final = sum(score * weight for score, weight in entries) / total_weight
            by_project.setdefault(project_id, []).append(student_final)

    return {
        project_id: round(sum(scores) / len(scores), 2)
        for project_id, scores in by_project.items()
        if scores
    }


@router.get("", response_model=list[SemesterOut])
def list_semesters(
    current_only: bool = Query(False),
    _: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _fetch_semesters(db, current_only=current_only)


@router.post("", response_model=SemesterOut, status_code=status.HTTP_201_CREATED)
def create_semester(
    payload: SemesterSaveRequest,
    _: dict = Depends(require_roles("ACADEMIC_STAFF", "ADMIN")),
    db: Session = Depends(get_db),
):
    dup = db.execute(text("SELECT id FROM semesters WHERE code = :code"), {"code": payload.code}).first()
    if dup is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"Đã có học kỳ mã {payload.code}")

    if payload.is_current:
        db.execute(text("UPDATE semesters SET is_current = 0 WHERE is_current = 1"))

    result = db.execute(
        text("""
            INSERT INTO semesters (code, name, start_date, end_date, is_current)
            VALUES (:code, :name, :start_date, :end_date, :is_current)
        """),
        {
            "code": payload.code,
            "name": payload.name,
            "start_date": payload.start_date,
            "end_date": payload.end_date,
            "is_current": 1 if payload.is_current else 0,
        },
    )
    semester_id = int(result.lastrowid)
    db.commit()
    return _get_semester_or_404(db, semester_id)


@router.get("/current", response_model=SemesterOut)
def get_current_semester(
    _: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = _fetch_semesters(db, current_only=True)
    if not rows:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chưa cấu hình học kỳ hiện tại")
    return rows[0]


@router.get("/{semester_id}", response_model=SemesterOut)
def get_semester(
    semester_id: int,
    _: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _get_semester_or_404(db, semester_id)


@router.put("/{semester_id}", response_model=SemesterOut)
def update_semester(
    semester_id: int,
    payload: SemesterSaveRequest,
    _: dict = Depends(require_roles("ACADEMIC_STAFF", "ADMIN")),
    db: Session = Depends(get_db),
):
    existing = _get_semester_or_404(db, semester_id)
    dup = db.execute(
        text("SELECT id FROM semesters WHERE code = :code AND id <> :id"),
        {"code": payload.code, "id": semester_id},
    ).first()
    if dup is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"Đã có học kỳ mã {payload.code}")

    new_start = datetime.combine(payload.start_date, time.min)
    new_end = datetime.combine(payload.end_date, time.max)
    for period in existing["periods"]:
        for m in period["milestones"]:
            if m["start_at"] < new_start or m["end_at"] > new_end:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Có mốc của đợt đồ án nằm ngoài khoảng ngày mới. Sửa mốc trước.",
                )

    if payload.is_current:
        db.execute(
            text("UPDATE semesters SET is_current = 0 WHERE is_current = 1 AND id <> :id"),
            {"id": semester_id},
        )

    db.execute(
        text("""
            UPDATE semesters
            SET code = :code, name = :name, start_date = :start_date,
                end_date = :end_date, is_current = :is_current
            WHERE id = :id
        """),
        {
            "id": semester_id,
            "code": payload.code,
            "name": payload.name,
            "start_date": payload.start_date,
            "end_date": payload.end_date,
            "is_current": 1 if payload.is_current else 0,
        },
    )
    db.commit()
    return _get_semester_or_404(db, semester_id)


@router.get("/{semester_id}/periods", response_model=list[PeriodOut])
def list_periods(
    semester_id: int,
    _: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _get_semester_or_404(db, semester_id)["periods"]


@router.post("/{semester_id}/periods", response_model=PeriodOut, status_code=status.HTTP_201_CREATED)
def create_period(
    semester_id: int,
    payload: PeriodSaveRequest,
    _: dict = Depends(require_roles("ACADEMIC_STAFF", "ADMIN")),
    db: Session = Depends(get_db),
):
    semester = _get_semester_or_404(db, semester_id)
    dup = db.execute(
        text("SELECT id FROM thesis_periods WHERE semester_id = :semester_id AND name = :name"),
        {"semester_id": semester_id, "name": payload.name},
    ).first()
    if dup is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Học kỳ này đã có đợt cùng tên")

    _validate_milestones_within_semester(payload.milestones, semester)

    result = db.execute(
        text("""
            INSERT INTO thesis_periods (semester_id, name, description)
            VALUES (:semester_id, :name, :description)
        """),
        {"semester_id": semester_id, "name": payload.name, "description": payload.description},
    )
    period_id = int(result.lastrowid)
    _replace_period_milestones(db, period_id, payload.milestones)
    db.commit()
    return _get_period_or_404(db, period_id)


@periods_router.put("/{period_id}", response_model=PeriodOut)
def update_period(
    period_id: int,
    payload: PeriodSaveRequest,
    _: dict = Depends(require_roles("ACADEMIC_STAFF", "ADMIN")),
    db: Session = Depends(get_db),
):
    existing = _get_period_or_404(db, period_id)
    semester = _get_semester_or_404(db, existing["semester_id"])

    dup = db.execute(
        text("""
            SELECT id FROM thesis_periods
            WHERE semester_id = :semester_id AND name = :name AND id <> :id
        """),
        {"semester_id": existing["semester_id"], "name": payload.name, "id": period_id},
    ).first()
    if dup is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Học kỳ này đã có đợt cùng tên")

    _validate_milestones_within_semester(payload.milestones, semester)

    db.execute(
        text("UPDATE thesis_periods SET name = :name, description = :description WHERE id = :id"),
        {"id": period_id, "name": payload.name, "description": payload.description},
    )
    _replace_period_milestones(db, period_id, payload.milestones)
    db.commit()
    return _get_period_or_404(db, period_id)


@router.get("/{semester_id}/topics", response_model=list[TopicOut])
def list_topics(
    semester_id: int,
    include_unapproved: bool = Query(False),
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _get_semester_or_404(db, semester_id)
    roles = set(user["roles"])
    if include_unapproved and not roles.intersection({"LECTURER", "HEAD_OF_DEPT", "ACADEMIC_STAFF", "ADMIN"}):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không có quyền xem đề tài chưa duyệt",
        )

    sql = """
        SELECT t.id, t.period_id, t.title, t.description, t.required_skills,
               t.max_students, t.status, u.full_name AS lecturer_name
        FROM topics t
        JOIN thesis_periods p ON p.id = t.period_id
        JOIN users u ON u.id = t.lecturer_id
        WHERE p.semester_id = :semester_id
    """
    params: dict = {"semester_id": semester_id}
    if not include_unapproved:
        sql += " AND t.status = 'APPROVED'"
    elif not roles & {"ACADEMIC_STAFF", "ADMIN"}:
        # Cùng luật với Sprint 3: đề tài chưa duyệt chỉ người đề xuất và CNBM của bộ môn đó xem được.
        sql += " AND (t.status = 'APPROVED' OR t.lecturer_id = :uid"
        params["uid"] = user["id"]
        if "HEAD_OF_DEPT" in roles:
            sql += " OR t.department_id = (SELECT department_id FROM lecturer_profiles WHERE user_id = :uid)"
        sql += ")"
    sql += " ORDER BY t.title"
    return db.execute(text(sql), params).mappings().all()


@router.get("/{semester_id}/projects", response_model=list[ProjectOut])
def list_projects(
    semester_id: int,
    _: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _get_semester_or_404(db, semester_id)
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


@router.get("/{semester_id}/archive", response_model=ArchiveOut)
def get_semester_archive(
    semester_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _get_semester_or_404(db, semester_id)

    topic_rows = db.execute(
        text("""
            SELECT t.id, t.title, u.full_name AS lecturer, t.max_students, t.status
            FROM topics t
            JOIN thesis_periods p ON p.id = t.period_id
            JOIN users u ON u.id = t.lecturer_id
            WHERE p.semester_id = :semester_id
            ORDER BY t.id
        """),
        {"semester_id": semester_id},
    ).mappings().all()

    registered_students: dict[int, set[int]] = {}
    reg_rows = db.execute(
        text("""
            SELECT tr.topic_id, tr.student_id
            FROM topic_registrations tr
            JOIN topics t ON t.id = tr.topic_id
            JOIN thesis_periods p ON p.id = t.period_id
            WHERE p.semester_id = :semester_id AND tr.status = 'APPROVED'
        """),
        {"semester_id": semester_id},
    ).mappings().all()
    for row in reg_rows:
        registered_students.setdefault(row["topic_id"], set()).add(row["student_id"])

    member_rows = db.execute(
        text("""
            SELECT pr.topic_id, pm.student_id
            FROM thesis_projects pr
            JOIN thesis_periods p ON p.id = pr.period_id
            JOIN thesis_project_members pm ON pm.project_id = pr.id
            WHERE p.semester_id = :semester_id
        """),
        {"semester_id": semester_id},
    ).mappings().all()
    for row in member_rows:
        registered_students.setdefault(row["topic_id"], set()).add(row["student_id"])

    topics = [
        {
            "id": row["id"],
            "title": row["title"],
            "lecturer": row["lecturer"],
            "max_students": row["max_students"],
            "registered": len(registered_students.get(row["id"], set())),
            "status": row["status"],
        }
        for row in topic_rows
    ]

    can_see_scores = bool(set(user["roles"]) - {"STUDENT"})
    scores_by_project = _compute_project_final_scores(db, semester_id) if can_see_scores else {}

    project_rows = db.execute(
        text("""
            SELECT pr.id, t.title AS topic, advisor.full_name AS advisor,
                   pr.status, member.full_name AS student_name
            FROM thesis_projects pr
            JOIN thesis_periods p ON p.id = pr.period_id
            JOIN topics t ON t.id = pr.topic_id
            JOIN users advisor ON advisor.id = pr.advisor_id
            LEFT JOIN thesis_project_members pm ON pm.project_id = pr.id
            LEFT JOIN users member ON member.id = pm.student_id
            WHERE p.semester_id = :semester_id
            ORDER BY pr.id, member.full_name
        """),
        {"semester_id": semester_id},
    ).mappings().all()

    projects_by_id: dict[int, dict] = {}
    for row in project_rows:
        project = projects_by_id.setdefault(row["id"], {
            "id": row["id"],
            "topic": row["topic"],
            "advisor": row["advisor"],
            "students": [],
            "status": row["status"],
            "final_score": scores_by_project.get(row["id"]) if can_see_scores else None,
        })
        if row["student_name"] is not None:
            project["students"].append(row["student_name"])

    return {"topics": topics, "projects": list(projects_by_id.values())}
