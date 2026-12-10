from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.announcement import AnnouncementOut

router = APIRouter(prefix="/announcements", tags=["Thông báo"])

SOURCE_BY_REF_TYPE = {
    "TASK": "Tiến độ đồ án",
    "PROGRESS_REPORT": "Tiến độ đồ án",
    "MEETING_SLOT": "Lịch họp hướng dẫn",
    "DEFENSE_SESSION": "Hội đồng bảo vệ",
    "DEFENSE_COUNCIL": "Hội đồng bảo vệ",
    "TOPIC": "Đề tài đồ án",
    "TOPIC_REGISTRATION": "Đăng ký đề tài",
}


@router.get("", response_model=list[AnnouncementOut])
def list_announcements(
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = db.execute(
        text("""
            SELECT id, type, title, body, ref_type, created_at
            FROM notifications
            WHERE user_id = :user_id
            ORDER BY is_read ASC, created_at DESC, id DESC
            LIMIT 20
        """),
        {"user_id": user["id"]},
    ).mappings().all()

    return [
        {
            "id": row["id"],
            "source": SOURCE_BY_REF_TYPE.get(row["ref_type"] or "", "Hệ thống"),
            "title": row["title"],
            "body": row["body"] or "",
            "pinned": False,
            "created_at": row["created_at"],
        }
        for row in rows
    ]
