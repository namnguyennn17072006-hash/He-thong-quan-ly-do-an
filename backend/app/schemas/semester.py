from datetime import date, datetime, timedelta, timezone
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

LOCAL_TZ = timezone(timedelta(hours=7))

MILESTONE_DEFAULT_NAMES = {
    "TOPIC_PROPOSAL": "GV đề xuất đề tài",
    "TOPIC_REGISTRATION": "Sinh viên đăng ký đề tài",
    "REPORT_SUBMISSION": "Nộp báo cáo cuối kỳ",
    "DEFENSE": "Bảo vệ trước hội đồng",
    "OTHER": "Mốc khác",
}

MilestoneType = Literal[
    "TOPIC_PROPOSAL",
    "TOPIC_REGISTRATION",
    "REPORT_SUBMISSION",
    "DEFENSE",
    "OTHER",
]


def to_naive_local(dt: datetime) -> datetime:
    """Convert timezone-aware datetime to naive +07:00 server time."""
    if dt.tzinfo is None:
        return dt
    return dt.astimezone(LOCAL_TZ).replace(tzinfo=None)


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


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
    milestones: list[MilestoneOut] = Field(default_factory=list)


class SemesterOut(ORMModel):
    id: int
    code: str
    name: str
    start_date: date
    end_date: date
    is_current: bool
    periods: list[PeriodOut] = Field(default_factory=list)


class MilestoneIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    type: MilestoneType
    name: str | None = Field(default=None, max_length=150)
    start_at: datetime
    end_at: datetime

    @model_validator(mode="after")
    def validate_milestone(self):
        self.start_at = to_naive_local(self.start_at)
        self.end_at = to_naive_local(self.end_at)
        if self.end_at <= self.start_at:
            raise ValueError("Thời gian kết thúc mốc phải sau thời gian bắt đầu")
        if not self.name:
            self.name = MILESTONE_DEFAULT_NAMES[self.type]
        return self


class SemesterSaveRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    code: str = Field(min_length=1, max_length=10)
    name: str = Field(min_length=1, max_length=100)
    start_date: date
    end_date: date
    is_current: bool = False

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date <= self.start_date:
            raise ValueError("Ngày kết thúc phải sau ngày bắt đầu")
        return self


class PeriodSaveRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=500)
    milestones: list[MilestoneIn] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_milestones(self):
        by_type: dict[str, MilestoneIn] = {}
        for item in self.milestones:
            if item.type != "OTHER":
                if item.type in by_type:
                    raise ValueError(f"Mốc {item.type} bị trùng lặp trong đợt")
                by_type[item.type] = item

        order_checks = [
            ("TOPIC_PROPOSAL", "TOPIC_REGISTRATION", "Đăng ký chỉ bắt đầu sau khi hết hạn đề xuất đề tài"),
            ("TOPIC_REGISTRATION", "REPORT_SUBMISSION", "Nộp báo cáo phải sau khi hết hạn đăng ký"),
            ("REPORT_SUBMISSION", "DEFENSE", "Bảo vệ phải sau khi hết hạn nộp báo cáo"),
        ]
        for first_type, second_type, message in order_checks:
            first = by_type.get(first_type)
            second = by_type.get(second_type)
            if first and second and second.start_at < first.end_at:
                raise ValueError(message)
        return self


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


class ArchiveTopicOut(BaseModel):
    id: int
    title: str
    lecturer: str
    max_students: int
    registered: int
    status: str


class ArchiveProjectOut(BaseModel):
    id: int
    topic: str
    advisor: str
    students: list[str]
    status: str
    final_score: float | None = None


class ArchiveOut(BaseModel):
    topics: list[ArchiveTopicOut]
    projects: list[ArchiveProjectOut]
