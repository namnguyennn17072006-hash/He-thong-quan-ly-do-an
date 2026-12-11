from datetime import datetime
from typing import Literal

from pydantic import BaseModel, field_validator, model_validator

from app.schemas.project import URL_RE, clean_text, to_naive_vn_dt


class RoomOut(BaseModel):
    id: int
    code: str
    building: str | None = None
    name: str
    capacity: int
    layout_image_url: str | None = None
    is_active: bool = True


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

        link = (self.meeting_link or "").strip()
        if self.mode == "ONLINE":
            if not link or not URL_RE.match(link):
                raise ValueError("Lịch họp trực tuyến (ONLINE) phải có liên kết hợp lệ (http:// hoặc https://)")
            if len(link) > 500:
                raise ValueError("Liên kết cuộc họp tối đa 500 ký tự")
            if self.room_id is not None:
                raise ValueError("Lịch họp trực tuyến không chọn phòng họp vật lý")
            self.meeting_link = link
            return self

        # mode == "OFFLINE"
        if self.room_id is None:
            raise ValueError("Lịch họp trực tiếp (OFFLINE) phải chọn phòng họp")
        if link:
            raise ValueError("Lịch họp trực tiếp không sử dụng liên kết họp trực tuyến")
        self.meeting_link = None
        return self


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
