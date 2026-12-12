from datetime import datetime

from pydantic import BaseModel


class AnnouncementOut(BaseModel):
    id: int
    source: str
    type: str
    title: str
    body: str
    pinned: bool = False
    is_read: bool = False
    ref_type: str | None = None
    ref_id: int | None = None
    project_id: int | None = None
    created_at: datetime


class AnnouncementReadAllOut(BaseModel):
    updated: int
