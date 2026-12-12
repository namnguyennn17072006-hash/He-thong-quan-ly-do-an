from datetime import timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.api.routes.meetings import SLOT_SELECT
from app.api.routes.projects import (
    _attach_report_children,
    _fetch_reports,
    _fetch_tasks,
    _get_final_window,
    _parse_dt,
    _query_project_summaries,
    _user_department_id,
)
from app.api.routes.topics import _now
from app.db.session import get_db
from app.schemas.progress import ProgressSummaryOut, ProgressSummaryStatsOut

progress_router = APIRouter(prefix="/progress", tags=["Tiến độ & Tổng quan"])


def _optional_current_period(db: Session) -> dict | None:
    row = db.execute(
        text("""
            SELECT tp.id, tp.name, tp.semester_id, s.name AS semester_name
            FROM thesis_periods tp
            JOIN semesters s ON s.id = tp.semester_id
            WHERE s.is_current = 1
            ORDER BY tp.id ASC
            LIMIT 1
        """)
    ).mappings().first()
    return dict(row) if row else None


@progress_router.get("/summary", response_model=ProgressSummaryOut, summary="Tổng hợp trọng tâm tiến độ cho trang Tổng quan (S4.4-2)")
def get_progress_summary(
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    now = _now()
    due_soon_limit = now + timedelta(days=7)
    period = _optional_current_period(db)
    final_window = _get_final_window(db, period["id"], now) if period is not None else None
    roles = set(user["roles"])

    if "LECTURER" in roles:
        role_view = "LECTURER"
    elif "STUDENT" in roles:
        role_view = "STUDENT"
    else:
        role_view = "MANAGER"

    has_project = False
    student_project: dict | None = None
    overdue_tasks: list[dict] = []
    due_soon_tasks: list[dict] = []
    revision_reports: list[dict] = []
    pending_reports: list[dict] = []
    overdue_projects: list[dict] = []
    upcoming_meetings: list[dict] = []
    scoped_projects: list[dict] = []

    if role_view == "STUDENT" and period is not None:
        student_projects = _query_project_summaries(
            db,
            "WHERE p.period_id = :pid AND p.status <> 'CANCELLED' AND EXISTS (SELECT 1 FROM thesis_project_members m WHERE m.project_id = p.id AND m.student_id = :uid)",
            {"pid": period["id"], "uid": user["id"]},
        )
        if student_projects:
            has_project = True
            student_project = student_projects[0]
            pid = student_project["id"]

            for tk in _fetch_tasks(db, pid):
                if tk["assignee_id"] is not None and tk["assignee_id"] != user["id"]:
                    continue
                if tk["status"] == "DONE":
                    continue
                dl = _parse_dt(tk["deadline"])
                if tk["is_overdue"]:
                    overdue_tasks.append(tk)
                elif dl is not None and now <= dl <= due_soon_limit:
                    due_soon_tasks.append(tk)

            # Chỉ lấy bản mới nhất của từng mốc / FINAL mà đang REVISION_REQUESTED
            latest_seen: set[tuple[str, int]] = set()
            for rep in _fetch_reports(db, pid, period_id=period["id"]):
                key = (rep["report_type"], int(rep["milestone_id"] or 0))
                if key in latest_seen:
                    continue
                latest_seen.add(key)
                if rep["status"] == "REVISION_REQUESTED":
                    revision_reports.append(rep)

            upcoming_meetings = [
                dict(r)
                for r in db.execute(
                    text(f"""
                        {SLOT_SELECT}
                        WHERE ms.project_id = :pid AND ms.status = 'BOOKED' AND ms.end_at > :now
                        ORDER BY ms.start_at ASC
                        LIMIT 10
                    """),
                    {"pid": pid, "now": now},
                ).mappings().all()
            ]

    elif role_view == "LECTURER" and period is not None:
        scoped_projects = _query_project_summaries(
            db,
            "WHERE p.period_id = :pid AND p.advisor_id = :uid AND p.status <> 'CANCELLED'",
            {"pid": period["id"], "uid": user["id"]},
        )
        overdue_projects = sorted(
            [p for p in scoped_projects if p["overdue_task_count"] > 0],
            key=lambda p: (-p["overdue_task_count"], p["id"]),
        )
        pend_rows = db.execute(
            text("""
                SELECT pr.id, pr.project_id, t.title AS topic_title,
                       pr.milestone_id, pm.title AS milestone_title, pm.due_date AS milestone_due_date,
                       pr.report_type, pr.version_no, pr.submitted_by, sub.full_name AS submitted_by_name,
                       pr.title, pr.content, pr.status, pr.feedback,
                       pr.reviewed_by, rev.full_name AS reviewed_by_name,
                       pr.reviewed_at, pr.submitted_at
                FROM progress_reports pr
                JOIN thesis_projects p ON p.id = pr.project_id
                JOIN topics t ON t.id = p.topic_id
                JOIN users sub ON sub.id = pr.submitted_by
                LEFT JOIN users rev ON rev.id = pr.reviewed_by
                LEFT JOIN project_milestones pm ON pm.id = pr.milestone_id
                WHERE p.period_id = :pid AND p.advisor_id = :uid AND p.status <> 'CANCELLED' AND pr.status = 'SUBMITTED'
                ORDER BY pr.submitted_at ASC, pr.id ASC
                LIMIT 20
            """),
            {"pid": period["id"], "uid": user["id"]},
        ).mappings().all()
        pending_reports = _attach_report_children(
            db, [dict(r) for r in pend_rows], final_window["end_at"] if final_window else None
        )
        upcoming_meetings = [
            dict(r)
            for r in db.execute(
                text(f"""
                    {SLOT_SELECT}
                    WHERE ms.lecturer_id = :uid AND ms.status = 'BOOKED' AND ms.end_at > :now
                    ORDER BY ms.start_at ASC
                    LIMIT 10
                """),
                {"uid": user["id"], "now": now},
            ).mappings().all()
        ]

    elif role_view == "MANAGER" and period is not None:
        if roles & {"ADMIN", "ACADEMIC_STAFF"}:
            where_sql, params = "WHERE p.period_id = :pid AND p.status <> 'CANCELLED'", {"pid": period["id"]}
        else:
            dept = _user_department_id(db, user["id"])
            where_sql, params = (
                "WHERE p.period_id = :pid AND t.department_id = :dept AND p.status <> 'CANCELLED'",
                {"pid": period["id"], "dept": dept or -1},
            )
        scoped_projects = _query_project_summaries(db, where_sql, params)
        overdue_projects = sorted(
            [p for p in scoped_projects if p["overdue_task_count"] > 0],
            key=lambda p: (-p["overdue_task_count"], p["id"]),
        )

    pending_cnt = len(pending_reports) if role_view == "LECTURER" else sum(p["pending_report_count"] for p in scoped_projects)
    overdue_task_cnt = (
        len(overdue_tasks)
        if role_view == "STUDENT"
        else sum(p["overdue_task_count"] for p in scoped_projects)
    )
    return {
        "role_view": role_view,
        "period": period,
        "final_window": final_window,
        "has_project": has_project,
        "project": student_project,
        "overdue_tasks": overdue_tasks,
        "due_soon_tasks": due_soon_tasks,
        "revision_reports": revision_reports,
        "pending_reports": pending_reports,
        "overdue_projects": overdue_projects,
        "upcoming_meetings": upcoming_meetings,
        "stats": ProgressSummaryStatsOut(
            overdue_task_count=overdue_task_cnt,
            due_soon_task_count=len(due_soon_tasks),
            revision_report_count=len(revision_reports),
            pending_report_count=pending_cnt,
            overdue_project_count=len(overdue_projects),
            upcoming_meeting_count=len(upcoming_meetings),
        ),
    }
