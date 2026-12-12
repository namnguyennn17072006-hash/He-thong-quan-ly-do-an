from datetime import date as date_type, datetime, time, timedelta
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

from app.schemas.project import URL_RE, clean_text, to_naive_vn_dt


class RoomOut(BaseModel):
    id: int
    code: str
    building: str | None = None
    name: str
    capacity: int
    layout_image_url: str | None = None
    is_active: bool = True


def _validate_mode_fields(mode: str, meeting_link: str | None, room_id: int | None) -> tuple[str | None, int | None]:
    link = (meeting_link or "").strip()
    if mode == "ONLINE":
        if not link or not URL_RE.match(link):
            raise ValueError("Lịch họp trực tuyến (ONLINE) phải có liên kết hợp lệ (http:// hoặc https://)")
        if len(link) > 500:
            raise ValueError("Liên kết cuộc họp tối đa 500 ký tự")
        if room_id is not None:
            raise ValueError("Lịch họp trực tuyến không chọn phòng họp vật lý")
        return link, None

    if room_id is None:
        raise ValueError("Lịch họp trực tiếp (OFFLINE) phải chọn phòng họp")
    if link:
        raise ValueError("Lịch họp trực tiếp không sử dụng liên kết họp trực tuyến")
    return None, room_id


class MeetingSlotSaveRequest(BaseModel):
    start_at: datetime
    end_at: datetime
    mode: Literal["ONLINE", "OFFLINE"] = "ONLINE"
    meeting_link: str | None = None
    room_id: int | None = None
    agenda: str | None = None

    @field_validator("start_at", "end_at")
    @classmethod
    def normalize_dt(cls, value: datetime) -> datetime:
        return to_naive_vn_dt(value)

    @field_validator("agenda")
    @classmethod
    def validate_agenda(cls, value: str | None) -> str | None:
        return clean_text(value, "Nội dung dự kiến buổi họp", required=False, max_len=500)

    @model_validator(mode="after")
    def validate_slot(self):
        if self.end_at <= self.start_at:
            raise ValueError("Thời gian kết thúc phải sau thời gian bắt đầu")
        self.meeting_link, self.room_id = _validate_mode_fields(self.mode, self.meeting_link, self.room_id)
        return self


class MeetingSlotCreateRequest(BaseModel):
    # Chế độ khung giờ (Q7 / R10): chia thành các slot 30 phút
    date: date_type | None = None
    start_time: time | None = None
    end_time: time | None = None
    # Chế độ slot đơn (tương thích ngược)
    start_at: datetime | None = None
    end_at: datetime | None = None

    mode: Literal["ONLINE", "OFFLINE"] = "ONLINE"
    meeting_link: str | None = None
    room_id: int | None = None
    agenda: str | None = None

    @field_validator("start_at", "end_at")
    @classmethod
    def normalize_optional_dt(cls, value: datetime | None) -> datetime | None:
        return to_naive_vn_dt(value) if value is not None else None

    @field_validator("agenda")
    @classmethod
    def validate_agenda(cls, value: str | None) -> str | None:
        return clean_text(value, "Nội dung dự kiến buổi họp", required=False, max_len=500)

    @model_validator(mode="after")
    def validate_create(self):
        has_window = any(v is not None for v in (self.date, self.start_time, self.end_time))
        has_single = any(v is not None for v in (self.start_at, self.end_at))
        if has_window and has_single:
            raise ValueError("Chỉ gửi (date, start_time, end_time) hoặc (start_at, end_at)")
        if has_window:
            if self.date is None or self.start_time is None or self.end_time is None:
                raise ValueError("Cần nhập đủ ngày, giờ bắt đầu và giờ kết thúc")
            start_dt = datetime.combine(self.date, self.start_time.replace(tzinfo=None))
            end_dt = datetime.combine(self.date, self.end_time.replace(tzinfo=None))
            if end_dt < start_dt + timedelta(minutes=30):
                raise ValueError("Khung giờ mở phải dài ít nhất 30 phút và kết thúc sau thời gian bắt đầu")
        elif has_single:
            if self.start_at is None or self.end_at is None:
                raise ValueError("Cần nhập đủ thời gian bắt đầu và kết thúc")
            if self.end_at <= self.start_at:
                raise ValueError("Thời gian kết thúc phải sau thời gian bắt đầu")
        else:
            raise ValueError("Vui lòng nhập khung giờ mở (date, start_time, end_time)")

        self.meeting_link, self.room_id = _validate_mode_fields(self.mode, self.meeting_link, self.room_id)
        return self

    @property
    def is_window(self) -> bool:
        return self.date is not None


class MeetingBookRequest(BaseModel):
    project_id: int | None = None


class MeetingSlotOut(BaseModel):
    id: int
    lecturer_id: int
    lecturer_name: str
    lecturer_email: str
    start_at: datetime
    end_at: datetime
    mode: Literal["ONLINE", "OFFLINE"]
    meeting_link: str | None = None
    room_id: int | None = None
    room_code: str | None = None
    room_name: str | None = None
    room_building: str | None = None
    agenda: str | None = None
    status: Literal["AVAILABLE", "BOOKED", "CANCELLED"]
    project_id: int | None = None
    topic_title: str | None = None
    booked_by: int | None = None
    booked_by_name: str | None = None
    booked_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class MeetingSlotSkipOut(BaseModel):
    start_at: datetime
    end_at: datetime
    reason: str


class MeetingSlotBulkCreateOut(BaseModel):
    created: list[MeetingSlotOut] = Field(default_factory=list)
    skipped: list[MeetingSlotSkipOut] = Field(default_factory=list)
