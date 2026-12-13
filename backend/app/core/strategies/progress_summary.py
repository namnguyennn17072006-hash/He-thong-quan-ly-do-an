from abc import ABC, abstractmethod
from datetime import datetime, timedelta

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.routes.meetings import SLOT_SELECT
from app.api.routes.projects import (
    _attach_report_children,
    _fetch_reports,
    _fetch_tasks,
    _parse_dt,
    _query_project_summaries,
    _user_department_id,
)
from app.schemas.progress import ProgressSummaryStatsOut


class ProgressSummaryStrategy(ABC):
    """Giao diện Strategy tổng hợp khối trọng tâm tiến độ trang Tổng quan theo vai trò."""

    @property
    @abstractmethod
    def role_view(self) -> str:
        """Mã khung nhìn vai trò ('STUDENT', 'LECTURER', 'MANAGER')."""

    @abstractmethod
    def build_summary(
        self,
        db: Session,
        user: dict,
        period: dict | None,
        final_window: dict | None,
        now: datetime,
    ) -> dict:
        """Tính toán dữ liệu trọng tâm tiến độ phù hợp với vai trò hiện tại."""


def _empty_payload(role_view: str, period: dict | None, final_window: dict | None) -> dict:
    return {
        "role_view": role_view,
        "period": period,
        "final_window": final_window,
        "has_project": False,
        "project": None,
        "overdue_tasks": [],
        "due_soon_tasks": [],
        "revision_reports": [],
        "pending_reports": [],
        "overdue_projects": [],
        "upcoming_meetings": [],
    }


class StudentProgressSummaryStrategy(ProgressSummaryStrategy):
    """Chiến lược tổng hợp tiến độ cho Sinh viên: task quá hạn/sắp hạn, báo cáo cần sửa, lịch họp sắp tới."""

    @property
    def role_view(self) -> str:
        return "STUDENT"

    def build_summary(
        self,
        db: Session,
        user: dict,
        period: dict | None,
        final_window: dict | None,
        now: datetime,
    ) -> dict:
        data = _empty_payload(self.role_view, period, final_window)
        if period is None:
            data["stats"] = ProgressSummaryStatsOut()
            return data

        due_soon_limit = now + timedelta(days=7)
        student_projects = _query_project_summaries(
            db,
            "WHERE p.period_id = :pid AND p.status <> 'CANCELLED' "
            "AND EXISTS (SELECT 1 FROM thesis_project_members m WHERE m.project_id = p.id AND m.student_id = :uid)",
            {"pid": period["id"], "uid": user["id"]},
        )
        if student_projects:
            data["has_project"] = True
            student_project = student_projects[0]
            data["project"] = student_project
            pid = student_project["id"]

            for tk in _fetch_tasks(db, pid):
                if tk["assignee_id"] is not None and tk["assignee_id"] != user["id"]:
                    continue
                if tk["status"] == "DONE":
                    continue
                dl = _parse_dt(tk["deadline"])
                if tk["is_overdue"]:
                    data["overdue_tasks"].append(tk)
                elif dl is not None and now <= dl <= due_soon_limit:
                    data["due_soon_tasks"].append(tk)

            latest_seen: set[tuple[str, int]] = set()
            for rep in _fetch_reports(db, pid, period_id=period["id"]):
                key = (rep["report_type"], int(rep["milestone_id"] or 0))
                if key in latest_seen:
                    continue
                latest_seen.add(key)
                if rep["status"] == "REVISION_REQUESTED":
                    data["revision_reports"].append(rep)

            data["upcoming_meetings"] = [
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

        data["stats"] = ProgressSummaryStatsOut(
            overdue_task_count=len(data["overdue_tasks"]),
            due_soon_task_count=len(data["due_soon_tasks"]),
            revision_report_count=len(data["revision_reports"]),
            pending_report_count=0,
            overdue_project_count=0,
            upcoming_meeting_count=len(data["upcoming_meetings"]),
        )
        return data


class LecturerProgressSummaryStrategy(ProgressSummaryStrategy):
    """Chiến lược tổng hợp tiến độ cho Giảng viên: nhóm trễ hạn, báo cáo chờ duyệt, lịch họp đã đặt."""

    @property
    def role_view(self) -> str:
        return "LECTURER"

    def build_summary(
        self,
        db: Session,
        user: dict,
        period: dict | None,
        final_window: dict | None,
        now: datetime,
    ) -> dict:
        data = _empty_payload(self.role_view, period, final_window)
        scoped_projects: list[dict] = []
        if period is not None:
            scoped_projects = _query_project_summaries(
                db,
                "WHERE p.period_id = :pid AND p.advisor_id = :uid AND p.status <> 'CANCELLED'",
                {"pid": period["id"], "uid": user["id"]},
            )
            data["overdue_projects"] = sorted(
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
            data["pending_reports"] = _attach_report_children(
                db, [dict(r) for r in pend_rows], final_window["end_at"] if final_window else None
            )
            data["upcoming_meetings"] = [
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

        data["stats"] = ProgressSummaryStatsOut(
            overdue_task_count=sum(p["overdue_task_count"] for p in scoped_projects),
            due_soon_task_count=0,
            revision_report_count=0,
            pending_report_count=len(data["pending_reports"]),
            overdue_project_count=len(data["overdue_projects"]),
            upcoming_meeting_count=len(data["upcoming_meetings"]),
        )
        return data


class ManagerProgressSummaryStrategy(ProgressSummaryStrategy):
    """Chiến lược tổng hợp tiến độ cho cấp Quản lý (ADMIN, ACADEMIC_STAFF, HEAD_OF_DEPT)."""

    @property
    def role_view(self) -> str:
        return "MANAGER"

    def build_summary(
        self,
        db: Session,
        user: dict,
        period: dict | None,
        final_window: dict | None,
        now: datetime,
    ) -> dict:
        data = _empty_payload(self.role_view, period, final_window)
        scoped_projects: list[dict] = []
        if period is not None:
            roles = set(user["roles"])
            if roles & {"ADMIN", "ACADEMIC_STAFF"}:
                where_sql, params = "WHERE p.period_id = :pid AND p.status <> 'CANCELLED'", {"pid": period["id"]}
            else:
                dept = _user_department_id(db, user["id"])
                where_sql, params = (
                    "WHERE p.period_id = :pid AND t.department_id = :dept AND p.status <> 'CANCELLED'",
                    {"pid": period["id"], "dept": dept or -1},
                )
            scoped_projects = _query_project_summaries(db, where_sql, params)
            data["overdue_projects"] = sorted(
                [p for p in scoped_projects if p["overdue_task_count"] > 0],
                key=lambda p: (-p["overdue_task_count"], p["id"]),
            )

        data["stats"] = ProgressSummaryStatsOut(
            overdue_task_count=sum(p["overdue_task_count"] for p in scoped_projects),
            due_soon_task_count=0,
            revision_report_count=0,
            pending_report_count=sum(p["pending_report_count"] for p in scoped_projects),
            overdue_project_count=len(data["overdue_projects"]),
            upcoming_meeting_count=0,
        )
        return data


_STUDENT_STRATEGY = StudentProgressSummaryStrategy()
_LECTURER_STRATEGY = LecturerProgressSummaryStrategy()
_MANAGER_STRATEGY = ManagerProgressSummaryStrategy()


def resolve_progress_summary_strategy(roles: set[str]) -> ProgressSummaryStrategy:
    """Chọn chiến lược tổng hợp tiến độ phù hợp với tập vai trò của người dùng."""
    if "LECTURER" in roles:
        return _LECTURER_STRATEGY
    if "STUDENT" in roles:
        return _STUDENT_STRATEGY
    return _MANAGER_STRATEGY
