from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.repositories.notification_repository import NotificationRepository
from app.schemas.announcement import AnnouncementOut, AnnouncementReadAllOut

router = APIRouter(prefix="/announcements", tags=["Thông báo"])

SOURCE_BY_REF_TYPE = {
    "PROJECT": "Tiến độ đồ án",
    "PROJECT_MILESTONE": "Tiến độ đồ án",
    "TASK": "Tiến độ đồ án",
    "PROGRESS_REPORT": "Tiến độ đồ án",
    "MEETING_SLOT": "Lịch họp hướng dẫn",
    "DEFENSE_SESSION": "Hội đồng bảo vệ",
    "DEFENSE_COUNCIL": "Hội đồng bảo vệ",
    "TOPIC": "Đề tài đồ án",
    "TOPIC_REGISTRATION": "Đăng ký đề tài",
}


def _serialize_announcements(repo: NotificationRepository, rows: list[dict]) -> list[dict]:
    proj_map = repo.resolve_project_ids(rows)
    result = []
    for row in rows:
        rtype = row["ref_type"]
        rid = int(row["ref_id"]) if row["ref_id"] is not None else None
        project_id = proj_map.get((rtype, rid)) if rtype and rid is not None else None
        title, body = row["title"], row["body"] or ""
        # Các lần công bố trước FIX-04 lưu cả điểm trong nội dung, kể cả khi đã mở khóa.
        if row["type"] == "GRADE_PUBLISHED" and body.startswith("Điểm đồ án của bạn:"):
            title = "Thông báo về điểm đồ án tốt nghiệp"
            body = "Vào trang Lịch bảo vệ để xem tình trạng công bố điểm hiện tại."
        result.append(
            {
                "id": row["id"],
                "source": SOURCE_BY_REF_TYPE.get(rtype or "", "Hệ thống"),
                "type": row["type"],
                "title": title,
                "body": body,
                "pinned": False,
                "is_read": bool(row["is_read"]),
                "ref_type": rtype,
                "ref_id": rid,
                "project_id": project_id,
                "created_at": row["created_at"],
            }
        )
    return result


@router.get("", response_model=list[AnnouncementOut], summary="Danh sách thông báo của người dùng")
def list_announcements(
    unread_only: bool = False,
    limit: int = Query(default=50, ge=1, le=200),
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    repo = NotificationRepository(db)
    rows = repo.list_for_user(user["id"], unread_only=unread_only, limit=limit)
    return _serialize_announcements(repo, rows)


@router.post("/read-all", response_model=AnnouncementReadAllOut, summary="Đánh dấu tất cả thông báo là đã đọc")
def mark_all_announcements_read(
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    repo = NotificationRepository(db)
    updated = repo.mark_all_read(user["id"])
    db.commit()
    return {"updated": updated}


@router.post("/{announcement_id}/read", response_model=AnnouncementOut, summary="Đánh dấu một thông báo là đã đọc")
def mark_announcement_read(
    announcement_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    repo = NotificationRepository(db)
    row = repo.get_by_id_for_user(announcement_id, user["id"])
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy thông báo")
    if not row["is_read"]:
        repo.mark_read(announcement_id, user["id"])
        db.commit()
        updated_row = {**row, "is_read": 1}
    else:
        updated_row = row
    return _serialize_announcements(repo, [updated_row])[0]
