"""Schema cho Sprint 3: đề tài (S3.1), đăng ký nguyện vọng (S3.2), xét duyệt đăng ký (S3.3)."""
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

MAX_PREFERENCES = 3
MESSAGE_MAX = 250


def _clean(value: str | None) -> str | None:
    """Gộp khoảng trắng thừa của trường một dòng; chuỗi rỗng -> None."""
    if value is None:
        return None
    return " ".join(value.split()) or None


# ---------- Đầu vào ----------
class TopicSaveRequest(BaseModel):
    """Giảng viên tạo / sửa đề tài. Kiểm tra bằng tay để trả thông báo tiếng Việt."""

    title: str = ""
    description: str = ""
    required_skills: str | None = None
    max_students: int = 1
    theme_id: int | None = None   # Chủ đề (Sprint 5: gom đồ án vào hội đồng). Giao diện bắt buộc chọn.

    @model_validator(mode="after")
    def validate_topic(self):
        self.title = _clean(self.title) or ""
        self.description = (self.description or "").strip()
        self.required_skills = _clean(self.required_skills)
        if len(self.title) < 5:
            raise ValueError("Tên đề tài cần ít nhất 5 ký tự")
        if len(self.title) > 255:
            raise ValueError("Tên đề tài tối đa 255 ký tự")
        if len(self.description) < 20:
            raise ValueError("Mô tả cần ít nhất 20 ký tự: nêu mục tiêu và nội dung chính")
        if len(self.description) > 5000:
            raise ValueError("Mô tả tối đa 5000 ký tự")
        if self.required_skills and len(self.required_skills) > 500:
            raise ValueError("Yêu cầu kỹ năng tối đa 500 ký tự")
        if not 1 <= self.max_students <= 5:
            raise ValueError("Số sinh viên tối đa từ 1 đến 5")
        return self


class TopicReviewRequest(BaseModel):
    """Chủ nhiệm bộ môn duyệt đề tài. Từ chối / yêu cầu sửa bắt buộc có lý do."""

    decision: Literal["APPROVED", "REJECTED", "REVISION_REQUESTED"]
    note: str | None = None

    @model_validator(mode="after")
    def validate_note(self):
        self.note = (self.note or "").strip() or None
        if self.decision != "APPROVED" and not self.note:
            raise ValueError("Nhập lý do khi từ chối hoặc yêu cầu chỉnh sửa")
        if self.note and len(self.note) > 1000:
            raise ValueError("Ghi chú tối đa 1000 ký tự")
        return self


class PreferenceIn(BaseModel):
    topic_id: int
    message: str | None = None


class RegistrationSaveRequest(BaseModel):
    """Sinh viên lưu danh sách nguyện vọng theo thứ tự NV1, NV2, NV3."""

    preferences: list[PreferenceIn] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_preferences(self):
        if not self.preferences:
            raise ValueError("Chọn ít nhất 1 đề tài")
        if len(self.preferences) > MAX_PREFERENCES:
            raise ValueError(f"Chỉ được đăng ký tối đa {MAX_PREFERENCES} nguyện vọng")
        ids = [p.topic_id for p in self.preferences]
        if len(set(ids)) != len(ids):
            raise ValueError("Mỗi đề tài chỉ chọn một lần")
        for p in self.preferences:
            p.message = (p.message or "").strip() or None
            if p.message and len(p.message) > MESSAGE_MAX:
                raise ValueError(f"Ghi chú cho giảng viên tối đa {MESSAGE_MAX} ký tự")
        return self


class RegistrationDecisionRequest(BaseModel):
    """Giảng viên chấp nhận / từ chối một nguyện vọng. Từ chối bắt buộc có lý do."""

    decision: Literal["APPROVED", "REJECTED"]
    note: str | None = None

    @model_validator(mode="after")
    def validate_note(self):
        self.note = (self.note or "").strip() or None
        if self.decision == "REJECTED" and not self.note:
            raise ValueError("Nhập lý do từ chối để sinh viên biết")
        if self.note and len(self.note) > 1000:
            raise ValueError("Ghi chú tối đa 1000 ký tự")
        return self


# ---------- Đầu ra ----------
class WindowOut(BaseModel):
    """Một mốc thời gian của đợt. state: upcoming | open | closed."""

    type: str
    name: str
    start_at: datetime
    end_at: datetime
    state: Literal["upcoming", "open", "closed"]


class PeriodBriefOut(BaseModel):
    id: int
    name: str
    semester_name: str
    proposal: WindowOut | None = None
    registration: WindowOut | None = None


class ReviewOut(BaseModel):
    id: int
    decision: str
    note: str | None
    reviewer_name: str
    created_at: datetime


class LecturerBriefOut(BaseModel):
    id: int
    full_name: str
    email: str
    academic_title: str | None = None
    expertise: str | None = None


class MyRegistrationBriefOut(BaseModel):
    id: int
    preference_rank: int
    status: str


class TopicItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    period_id: int
    title: str
    description: str
    required_skills: str | None
    max_students: int
    status: str
    department_id: int
    department_name: str
    theme_id: int | None = None
    theme_name: str | None = None
    lecturer: LecturerBriefOut
    approved_count: int
    pending_count: int
    slots_left: int
    is_full: bool
    created_at: datetime | None = None
    updated_at: datetime | None = None
    reviews: list[ReviewOut] = Field(default_factory=list)
    students: list[str] = Field(default_factory=list)
    my_registration: MyRegistrationBriefOut | None = None


class DepartmentStatsOut(BaseModel):
    """
    Thống kê cho CNBM. Không đếm "sinh viên của khoa" vì nhiều chương trình (IT-E6, IT-E10, Việt–Pháp…)
    không gắn rõ với một khoa: đếm chỗ trong đề tài của bộ môn + số sinh viên toàn trường chưa có đề tài.
    """
    department_id: int
    department_name: str
    seats_total: int          # tổng số chỗ của các đề tài đã duyệt thuộc bộ môn
    seats_taken: int          # số chỗ đã có sinh viên (được nhận / được phân công)
    students_unassigned: int  # sinh viên toàn trường chưa có đề tài trong đợt


class TopicListOut(BaseModel):
    period: PeriodBriefOut
    topics: list[TopicItemOut]
    stats: list[DepartmentStatsOut] = Field(default_factory=list)


class RegistrationItemOut(BaseModel):
    id: int
    topic_id: int
    topic_title: str
    topic_status: str
    topic_is_full: bool
    lecturer_name: str
    lecturer_email: str
    department_name: str
    preference_rank: int
    message: str | None
    status: str
    decision_note: str | None
    decided_by_name: str | None
    decided_at: datetime | None
    created_at: datetime | None


class AcceptedProjectOut(BaseModel):
    project_id: int
    topic_id: int
    topic_title: str
    advisor_name: str
    advisor_email: str
    teammates: list[str]


class MyRegistrationsOut(BaseModel):
    period: PeriodBriefOut
    registrations: list[RegistrationItemOut]
    accepted: AcceptedProjectOut | None
    can_edit: bool
    blocked_reason: str | None


class IncomingRegistrationOut(BaseModel):
    id: int
    student_id: int
    student_name: str
    student_code: str
    student_email: str
    class_name: str | None
    cohort: str | None
    department_name: str
    preference_rank: int
    message: str | None
    status: str
    decision_note: str | None
    decided_at: datetime | None
    created_at: datetime | None
    other_pending: int
    # Quy tắc "NV trên xét trước": NV đứng trên còn chờ (vd 1) thì chưa nhận được nguyện vọng này.
    # None = nhận được (không có NV trên đang chờ, hoặc đã hết mốc đăng ký nên quy tắc không còn áp dụng).
    waiting_for_rank: int | None = None


class IncomingTopicOut(BaseModel):
    id: int
    title: str
    status: str
    max_students: int
    approved_count: int
    pending_count: int
    is_full: bool
    registrations: list[IncomingRegistrationOut]


class IncomingOut(BaseModel):
    period: PeriodBriefOut
    topics: list[IncomingTopicOut]


# ---------- Phân công đề tài cho sinh viên chưa có đề tài (CNBM, sau khi hết mốc đăng ký) ----------
class AssignmentRequest(BaseModel):
    student_id: int
    topic_id: int
    note: str | None = None

    @model_validator(mode="after")
    def validate_note(self):
        self.note = (self.note or "").strip() or None
        if self.note and len(self.note) > 500:
            raise ValueError("Ghi chú tối đa 500 ký tự")
        return self


class UnassignedStudentOut(BaseModel):
    id: int
    full_name: str
    email: str
    student_code: str
    class_name: str | None
    cohort: str | None
    # NONE = chưa gửi nguyện vọng nào; PENDING = còn nguyện vọng đang chờ; NO_RESULT = đã gửi nhưng bị từ chối / huỷ hết
    registration_state: Literal["NONE", "PENDING", "NO_RESULT"]
    pending_count: int
    rejected_count: int


class OpenTopicOut(BaseModel):
    id: int
    title: str
    lecturer_name: str
    department_name: str
    max_students: int
    approved_count: int
    slots_left: int


class AssignmentOverviewOut(BaseModel):
    """
    CNBM: mọi sinh viên toàn trường chưa có đề tài + đề tài còn chỗ CỦA BỘ MÔN MÌNH (chỉ xếp vào đề tài bộ môn mình).
    Giáo vụ: cùng danh sách sinh viên + đề tài còn chỗ toàn trường, chỉ xem (can_assign = false).
    """
    period: PeriodBriefOut
    scope: Literal["HEAD", "STAFF"]
    department_name: str
    students_total: int
    can_assign: bool
    blocked_reason: str | None
    students: list[UnassignedStudentOut]
    topics: list[OpenTopicOut]
