"""Schema cho Sprint 5: hội đồng bảo vệ (S5.1), lịch bảo vệ (S5.2), chấm điểm và chốt điểm (S5.3).

Quy tắc nghiệp vụ R1–R19: docs/sprint5_backlog.md. Kiểm tra bằng tay để trả thông báo tiếng Việt.
"""
from datetime import date, time
from typing import Literal

from pydantic import BaseModel, Field, model_validator

MIN_MEMBERS = 3          # R3
MAX_MEMBERS = 5          # R3
MAX_PROJECTS = 10        # R4
SLOT_DEFAULT = 40        # R7: mỗi lượt bảo vệ mặc định 40 phút
SLOT_MIN, SLOT_MAX = 20, 90
LUNCH_START = time(12, 0)    # R7: bỏ qua giờ nghỉ trưa
LUNCH_END = time(13, 30)
COMMENT_MAX = 2000


def _clean(value: str | None) -> str | None:
    if value is None:
        return None
    return " ".join(value.split()) or None


class CouncilMemberIn(BaseModel):
    lecturer_id: int
    role: Literal["CHAIR", "SECRETARY", "MEMBER"]


class CouncilSessionIn(BaseModel):
    """Một đồ án trong hội đồng, theo đúng thứ tự bảo vệ. Giờ từng lượt do máy chủ tự xếp (R7)."""

    project_id: int
    reviewer_id: int


class CouncilSaveRequest(BaseModel):
    """Giáo vụ tạo / sửa hội đồng ở trạng thái Nháp (R1, R2, R3, R4, R7)."""

    code: str = ""
    name: str = ""
    room_id: int
    date: date
    start_time: time
    end_time: time
    slot_minutes: int = SLOT_DEFAULT
    members: list[CouncilMemberIn] = Field(default_factory=list)
    sessions: list[CouncilSessionIn] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_council(self):
        self.code = (_clean(self.code) or "").upper()
        self.name = _clean(self.name) or ""
        if not self.code:
            raise ValueError("Nhập mã hội đồng")
        if len(self.code) > 30:
            raise ValueError("Mã hội đồng tối đa 30 ký tự")
        if len(self.name) < 3:
            raise ValueError("Tên hội đồng cần ít nhất 3 ký tự")
        if len(self.name) > 150:
            raise ValueError("Tên hội đồng tối đa 150 ký tự")
        if self.end_time <= self.start_time:
            raise ValueError("Giờ kết thúc phải sau giờ bắt đầu")
        if not SLOT_MIN <= self.slot_minutes <= SLOT_MAX:
            raise ValueError(f"Thời lượng mỗi lượt từ {SLOT_MIN} đến {SLOT_MAX} phút")
        if len(self.sessions) > MAX_PROJECTS:
            raise ValueError(f"Mỗi hội đồng tối đa {MAX_PROJECTS} đồ án")
        project_ids = [s.project_id for s in self.sessions]
        if len(set(project_ids)) != len(project_ids):
            raise ValueError("Một đồ án được xếp hai lần trong hội đồng")
        return self


class CouncilSuggestRequest(BaseModel):
    """Gợi ý thành viên + GV phản biện cho một hội đồng đang soạn (giữ những người giáo vụ đã chọn nếu hợp lệ)."""

    council_id: int | None = None
    date: date
    start_time: time
    end_time: time
    slot_minutes: int = SLOT_DEFAULT
    member_count: int = MIN_MEMBERS
    project_ids: list[int] = Field(default_factory=list)
    keep_members: list[CouncilMemberIn] = Field(default_factory=list)
    keep_reviewers: list[CouncilSessionIn] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_suggest(self):
        if self.end_time <= self.start_time:
            raise ValueError("Giờ kết thúc phải sau giờ bắt đầu")
        if not SLOT_MIN <= self.slot_minutes <= SLOT_MAX:
            raise ValueError(f"Thời lượng mỗi lượt từ {SLOT_MIN} đến {SLOT_MAX} phút")
        if not MIN_MEMBERS <= self.member_count <= MAX_MEMBERS:
            raise ValueError(f"Hội đồng cần từ {MIN_MEMBERS} đến {MAX_MEMBERS} thành viên")
        if len(self.project_ids) > MAX_PROJECTS:
            raise ValueError(f"Mỗi hội đồng tối đa {MAX_PROJECTS} đồ án")
        if len(set(self.project_ids)) != len(self.project_ids):
            raise ValueError("Một đồ án được chọn hai lần")
        return self


class GradeSaveRequest(BaseModel):
    """Một phiếu điểm: 1 người chấm × 1 sinh viên × 1 vai trò (R14)."""

    project_id: int
    student_id: int
    role: Literal["ADVISOR", "REVIEWER", "COUNCIL"]
    score: float
    comment: str | None = None
    submit: bool = False

    @model_validator(mode="after")
    def validate_grade(self):
        self.comment = (self.comment or "").strip() or None
        if not 0 <= self.score <= 10:
            raise ValueError("Điểm từ 0 đến 10")
        if round(self.score, 2) != self.score:
            raise ValueError("Điểm có tối đa 2 chữ số thập phân")
        if self.comment and len(self.comment) > COMMENT_MAX:
            raise ValueError(f"Nhận xét tối đa {COMMENT_MAX} ký tự")
        return self
