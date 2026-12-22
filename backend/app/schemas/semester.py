from datetime import date, datetime, timedelta, timezone
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, computed_field, model_validator

LOCAL_TZ = timezone(timedelta(hours=7))


def semester_is_archived(is_current: bool, end_date: date) -> bool:
    return not is_current and end_date < datetime.now(LOCAL_TZ).date()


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

    @computed_field
    @property
    def is_archived(self) -> bool:
        return semester_is_archived(self.is_current, self.end_date)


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

        ordered = [
            ("TOPIC_PROPOSAL", "GV đề xuất đề tài"),
            ("TOPIC_REGISTRATION", "Đăng ký"),
            ("REPORT_SUBMISSION", "Nộp báo cáo"),
            ("DEFENSE", "Bảo vệ"),
        ]
        pair_messages = {
            ("TOPIC_PROPOSAL", "TOPIC_REGISTRATION"): "Đăng ký chỉ bắt đầu sau khi hết hạn đề xuất đề tài",
            ("TOPIC_REGISTRATION", "REPORT_SUBMISSION"): "Nộp báo cáo phải sau khi hết hạn đăng ký",
            ("REPORT_SUBMISSION", "DEFENSE"): "Bảo vệ phải sau khi hết hạn nộp báo cáo",
        }
        for i in range(len(ordered)):
            for j in range(i + 1, len(ordered)):
                t1, label1 = ordered[i]
                t2, label2 = ordered[j]
                if t1 in by_type and t2 in by_type and by_type[t2].start_at < by_type[t1].end_at:
                    msg = pair_messages.get((t1, t2), f"{label2} phải bắt đầu sau khi kết thúc {label1}")
                    raise ValueError(msg)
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
