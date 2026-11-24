from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class SemesterOut(ORMModel):
    id: int
    code: str
    name: str
    start_date: date
    end_date: date
    is_current: bool


class MilestoneOut(ORMModel):
    id: int
    type: str
    name: str
    start_at: datetime
    end_at: datetime


class PeriodOut(ORMModel):
    id: int
    name: str
    description: str | None
    milestones: list[MilestoneOut]


class TopicOut(ORMModel):
    id: int
    period_id: int
    title: str
    description: str
    required_skills: str | None
    max_students: int
    status: str
    lecturer_name: str


class ProjectOut(BaseModel):
    id: int
    topic_id: int
    topic_title: str
    advisor_id: int
    advisor_name: str
    status: str
    students: list[str]
