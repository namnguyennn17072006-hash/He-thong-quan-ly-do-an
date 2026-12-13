from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.meeting import MeetingSlotOut
from app.schemas.project import (
    FinalWindowOut,
    PeriodMiniOut,
    ProjectSummaryOut,
    ReportOut,
    TaskOut,
)


class PendingReportItemOut(ReportOut):
    topic_title: str


class ProgressSummaryStatsOut(BaseModel):
    overdue_task_count: int = 0
    due_soon_task_count: int = 0
    revision_report_count: int = 0
    pending_report_count: int = 0
    overdue_project_count: int = 0
    upcoming_meeting_count: int = 0


class ProgressSummaryOut(BaseModel):
    role_view: Literal["STUDENT", "LECTURER", "MANAGER"]
    period: PeriodMiniOut | None = None
    final_window: FinalWindowOut | None = None
    has_project: bool = False
    project: ProjectSummaryOut | None = None
    overdue_tasks: list[TaskOut] = Field(default_factory=list)
    due_soon_tasks: list[TaskOut] = Field(default_factory=list)
    revision_reports: list[ReportOut] = Field(default_factory=list)
    pending_reports: list[PendingReportItemOut] = Field(default_factory=list)
    overdue_projects: list[ProjectSummaryOut] = Field(default_factory=list)
    upcoming_meetings: list[MeetingSlotOut] = Field(default_factory=list)
    stats: ProgressSummaryStatsOut = Field(default_factory=ProgressSummaryStatsOut)
