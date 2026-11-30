from datetime import datetime

from pydantic import BaseModel


class AnnouncementOut(BaseModel):
    id: int
    source: str
    title: str
    body: str
    pinned: bool = False
    created_at: datetime
