import base64
import binascii
from datetime import date, datetime, timedelta, timezone
import re
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

from app.core.strategies.attachment_validation import (
    MAX_ATTACHMENT_BYTES,
    attachment_validator,
)

VN_TZ = timezone(timedelta(hours=7))
ALLOWED_ATTACHMENT_MIMES = attachment_validator.allowed_mimes
URL_RE = re.compile(r"^https?://[^\s]+$", re.IGNORECASE)


def clean_text(value: str | None, field_name: str, *, required: bool = False, min_len: int = 1, max_len: int = 2000) -> str | None:
    """Chuẩn hóa chuỗi đầu vào và kiểm tra độ dài hợp lệ."""
    text = (value or "").strip()
    if not text:
        if required:
            raise ValueError(f"{field_name} không được để trống")
        return None
    if len(text) < min_len:
        raise ValueError(f"{field_name} phải có ít nhất {min_len} ký tự")
    if len(text) > max_len:
        raise ValueError(f"{field_name} tối đa {max_len} ký tự")
    return text


def to_naive_vn_dt(value: datetime) -> datetime:
    """Chuẩn hóa datetime về múi giờ Việt Nam (naive) khớp cấu hình MySQL."""
    if value.tzinfo is not None:
        return value.astimezone(VN_TZ).replace(tzinfo=None)
    return value


def validate_attachment_file_bytes(file_name: str | None, declared_mime: str | None, data: bytes) -> tuple[str, str]:
    """
    Kiểm tra tên tệp, dung lượng (≤ 20 MB), MIME type và nội dung thực của tệp (PDF / DOCX) — S4.2-1.
    Ủy quyền cho `AttachmentValidationContext` (Strategy Pattern).
    """
    return attachment_validator.validate(file_name, declared_mime, data)


class ProjectMilestoneSaveRequest(BaseModel):
    title: str
    description: str | None = None
    milestone_type: Literal["WEEKLY", "MONTHLY", "CUSTOM"] = "CUSTOM"
    due_date: date
    sort_order: int | None = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        return clean_text(value, "Tiêu đề mốc tiến độ", required=True, min_len=3, max_len=200) or ""

    @field_validator("description")
    @classmethod
    def validate_description(cls, value: str | None) -> str | None:
        return clean_text(value, "Mô tả mốc tiến độ", required=False, max_len=1000)

    @field_validator("sort_order")
    @classmethod
    def validate_sort_order(cls, value: int | None) -> int | None:
        if value is not None and not (0 <= value <= 65535):
            raise ValueError("Thứ tự hiển thị phải nằm trong khoảng 0 đến 65535")
        return value


class ProjectMilestoneBulkRequest(BaseModel):
    milestone_type: Literal["WEEKLY", "MONTHLY"] = "WEEKLY"
    start_date: date
    count: int
    title_prefix: str | None = None
    description: str | None = None
    start_index: int = 1

    @field_validator("count")
    @classmethod
    def validate_count(cls, value: int) -> int:
        if not (1 <= value <= 20):
            raise ValueError("Số mốc tạo hàng loạt phải từ 1 đến 20")
        return value

    @field_validator("start_index")
    @classmethod
    def validate_start_index(cls, value: int) -> int:
        if not (1 <= value <= 100):
            raise ValueError("Chỉ số bắt đầu phải từ 1 đến 100")
        return value

    @field_validator("title_prefix")
    @classmethod
    def validate_prefix(cls, value: str | None) -> str | None:
        return clean_text(value, "Tiền tố tiêu đề mốc", required=False, min_len=1, max_len=150)

    @field_validator("description")
    @classmethod
    def validate_description(cls, value: str | None) -> str | None:
        return clean_text(value, "Mô tả mốc tiến độ", required=False, max_len=1000)


class TaskSaveRequest(BaseModel):
    title: str
    description: str | None = None
    milestone_id: int | None = None
    priority: Literal["LOW", "MEDIUM", "HIGH"] = "MEDIUM"
    deadline: datetime
    assignee_id: int | None = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        return clean_text(value, "Tên công việc", required=True, min_len=3, max_len=200) or ""

    @field_validator("description")
    @classmethod
    def validate_description(cls, value: str | None) -> str | None:
        return clean_text(value, "Mô tả công việc", required=False, max_len=5000)

    @field_validator("deadline")
    @classmethod
    def validate_deadline(cls, value: datetime) -> datetime:
        return to_naive_vn_dt(value)


class TaskUpdateRequest(TaskSaveRequest):
    status: Literal["TODO", "IN_PROGRESS", "DONE"] | None = None


class TaskStatusUpdateRequest(BaseModel):
    status: Literal["TODO", "IN_PROGRESS", "DONE"]


class ReportAttachmentIn(BaseModel):
    kind: Literal["FILE", "LINK"]
    file_name: str | None = None
    mime_type: str | None = None
    content_base64: str | None = None
    url: str | None = None

    @model_validator(mode="after")
    def validate_attachment(self):
        if self.kind == "LINK":
            url = (self.url or "").strip()
            if not url or not URL_RE.match(url):
                raise ValueError("Liên kết đính kèm phải bắt đầu bằng http:// hoặc https://")
            if len(url) > 1000:
                raise ValueError("Liên kết đính kèm tối đa 1000 ký tự")
            if any(v is not None and str(v).strip() for v in (self.file_name, self.mime_type, self.content_base64)):
                raise ValueError("Đính kèm dạng LINK không được gửi kèm thông tin tệp")
            self.url = url
            self.file_name = None
            self.mime_type = None
            self.content_base64 = None
            return self

        if self.url is not None and self.url.strip():
            raise ValueError("Đính kèm dạng FILE không được gửi kèm URL")
        self.url = None

        b64 = (self.content_base64 or "").strip()
        if not b64:
            raise ValueError("Nội dung tệp (content_base64) không được để trống")
        if b64.startswith("data:") and "," in b64:
            b64 = b64.split(",", 1)[1].strip()
        if len(b64) > 28_500_000:
            raise ValueError("Dung lượng tệp vượt quá giới hạn tối đa 20 MB")
        try:
            decoded = base64.b64decode(b64, validate=True)
        except (binascii.Error, ValueError) as exc:
            raise ValueError("Nội dung tệp base64 không hợp lệ") from exc

        safe_name, expected_mime = validate_attachment_file_bytes(self.file_name, self.mime_type, decoded)
        self.file_name = safe_name
        self.mime_type = expected_mime
        self.content_base64 = b64
        return self


class ReportCreateRequest(BaseModel):
    milestone_id: int | None = None
    report_type: Literal["PROGRESS", "FINAL"] = "PROGRESS"
    title: str
    content: str | None = None
    attachments: list[ReportAttachmentIn] = Field(default_factory=list, max_length=10)

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        return clean_text(value, "Tiêu đề báo cáo", required=True, min_len=3, max_len=200) or ""

    @field_validator("content")
    @classmethod
    def validate_content(cls, value: str | None) -> str | None:
        return clean_text(value, "Nội dung báo cáo", required=False, max_len=20000)

    @model_validator(mode="after")
    def validate_report(self):
        if self.report_type == "PROGRESS" and self.milestone_id is None:
            raise ValueError("Báo cáo tiến độ (PROGRESS) phải gắn với một mốc tiến độ")
        if self.report_type == "FINAL" and self.milestone_id is not None:
            raise ValueError("Báo cáo cuối kỳ (FINAL) không gắn với mốc tiến độ cụ thể")
        if not self.attachments:
            raise ValueError("Báo cáo phải có ít nhất một tệp hoặc liên kết đính kèm")
        return self


class ReportReviewRequest(BaseModel):
    decision: Literal["APPROVED", "REVISION_REQUESTED"]
    feedback: str | None = None
    mark_eligible: bool = False

    @field_validator("feedback")
    @classmethod
    def validate_feedback(cls, value: str | None) -> str | None:
        return clean_text(value, "Nhận xét", required=False, max_len=5000)

    @model_validator(mode="after")
    def validate_review(self):
        if self.decision == "REVISION_REQUESTED" and not self.feedback:
            raise ValueError("Vui lòng nhập nhận xét khi yêu cầu sinh viên chỉnh sửa báo cáo")
        if self.mark_eligible and self.decision != "APPROVED":
            raise ValueError("Chỉ được xác nhận đủ điều kiện bảo vệ khi đồng thời duyệt báo cáo")
        return self


class ProjectStatusUpdateRequest(BaseModel):
    status: Literal["IN_PROGRESS", "ELIGIBLE_FOR_DEFENSE"]


class PeriodMiniOut(BaseModel):
    id: int
    name: str
    semester_id: int
    semester_name: str


class FinalWindowOut(BaseModel):
    name: str | None = None
    start_at: datetime | None = None
    end_at: datetime | None = None
    is_open: bool = False


class ProjectMemberOut(BaseModel):
    student_id: int
    student_code: str
    full_name: str
    email: str
    class_name: str | None = None
    joined_at: datetime | None = None


class AttachmentOut(BaseModel):
    id: int
    report_id: int
    kind: Literal["FILE", "LINK"]
    file_name: str | None = None
    mime_type: str | None = None
    file_size_bytes: int | None = None
    url: str | None = None
    download_url: str | None = None


class ReportOut(BaseModel):
    id: int
    project_id: int
    milestone_id: int | None = None
    milestone_title: str | None = None
    milestone_due_date: date | None = None
    report_type: Literal["PROGRESS", "FINAL"]
    version_no: int
    submitted_by: int
    submitted_by_name: str
    title: str
    content: str | None = None
    status: Literal["SUBMITTED", "APPROVED", "REVISION_REQUESTED"]
    is_late: bool = False
    feedback: str | None = None
    reviewed_by: int | None = None
    reviewed_by_name: str | None = None
    reviewed_at: datetime | None = None
    submitted_at: datetime
    attachments: list[AttachmentOut] = Field(default_factory=list)


class MilestoneOut(BaseModel):
    id: int
    project_id: int
    title: str
    description: str | None = None
    milestone_type: Literal["WEEKLY", "MONTHLY", "CUSTOM"]
    due_date: date
    sort_order: int
    created_by: int
    created_at: datetime
    updated_at: datetime
    task_count: int = 0
    task_done_count: int = 0
    latest_report_status: str | None = None
    latest_report_version: int | None = None


class TaskOut(BaseModel):
    id: int
    project_id: int
    milestone_id: int | None = None
    milestone_title: str | None = None
    title: str
    description: str | None = None
    priority: Literal["LOW", "MEDIUM", "HIGH"]
    deadline: datetime
    status: Literal["TODO", "IN_PROGRESS", "DONE"]
    is_overdue: bool = False
    assignee_id: int | None = None
    assignee_name: str | None = None
    created_by: int
    completed_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class ProjectSummaryStatsOut(BaseModel):
    milestone_total: int = 0
    task_total: int = 0
    task_todo: int = 0
    task_in_progress: int = 0
    task_done: int = 0
    task_overdue: int = 0
    completion_percent: float = 0.0
    report_total: int = 0
    pending_report_count: int = 0
    has_approved_final: bool = False


class ProjectSummaryOut(BaseModel):
    id: int
    topic_id: int
    topic_title: str
    period_id: int
    period_name: str
    department_id: int
    department_name: str
    advisor_id: int
    advisor_name: str
    status: str
    members: list[ProjectMemberOut] = Field(default_factory=list)
    milestone_count: int = 0
    task_total: int = 0
    task_done_count: int = 0
    overdue_task_count: int = 0
    pending_report_count: int = 0
    latest_report_status: str | None = None
    has_approved_final: bool = False


class ProjectListOut(BaseModel):
    period: PeriodMiniOut | None = None
    final_window: FinalWindowOut | None = None
    projects: list[ProjectSummaryOut] = Field(default_factory=list)


class ProjectDetailOut(BaseModel):
    can_revoke_eligibility: bool = False
    id: int
    topic_id: int
    topic_title: str
    topic_description: str
    period_id: int
    period_name: str
    semester_name: str
    department_id: int
    department_name: str
    advisor_id: int
    advisor_name: str
    advisor_email: str
    status: str
    created_at: datetime
    final_window: FinalWindowOut | None = None
    members: list[ProjectMemberOut] = Field(default_factory=list)
    milestones: list[MilestoneOut] = Field(default_factory=list)
    tasks: list[TaskOut] = Field(default_factory=list)
    progress_reports: list[ReportOut] = Field(default_factory=list)
    summary: ProjectSummaryStatsOut
