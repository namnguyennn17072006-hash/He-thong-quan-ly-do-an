from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import bindparam, text
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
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


def _resolve_project_ids(db: Session, rows: list[dict]) -> dict[tuple[str, int], int]:
    """Ánh xạ hàng loạt `(ref_type, ref_id) -> project_id` để tránh N+1 query."""
    ids_by_type: dict[str, set[int]] = {}
    for r in rows:
        rtype, rid = r["ref_type"], r["ref_id"]
        if rtype and rid is not None:
            ids_by_type.setdefault(rtype, set()).add(int(rid))

    mapping: dict[tuple[str, int], int] = {}
    for pid in ids_by_type.get("PROJECT", ()):
        mapping[("PROJECT", pid)] = pid

    table_queries = {
        "TASK": ("tasks", "id", "project_id"),
        "PROGRESS_REPORT": ("progress_reports", "id", "project_id"),
        "PROJECT_MILESTONE": ("project_milestones", "id", "project_id"),
        "MEETING_SLOT": ("meeting_slots", "id", "project_id"),
        "TOPIC": ("thesis_projects", "topic_id", "id"),
    }
    for rtype, (table_name, key_col, val_col) in table_queries.items():
        ref_ids = sorted(ids_by_type.get(rtype, ()))
        if not ref_ids:
            continue
        res = db.execute(
            text(f"SELECT {key_col} AS ref_key, {val_col} AS proj_id FROM {table_name} WHERE {key_col} IN :ids AND {val_col} IS NOT NULL")
            .bindparams(bindparam("ids", expanding=True)),
            {"ids": ref_ids},
        ).mappings().all()
        for item in res:
            mapping[(rtype, int(item["ref_key"]))] = int(item["proj_id"])
    return mapping


def _serialize_announcements(db: Session, rows: list[dict]) -> list[dict]:
    proj_map = _resolve_project_ids(db, rows)
    result = []
    for row in rows:
        rtype = row["ref_type"]
        rid = int(row["ref_id"]) if row["ref_id"] is not None else None
        project_id = proj_map.get((rtype, rid)) if rtype and rid is not None else None
        result.append(
            {
                "id": row["id"],
                "source": SOURCE_BY_REF_TYPE.get(rtype or "", "Hệ thống"),
                "type": row["type"],
                "title": row["title"],
                "body": row["body"] or "",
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
    unread_sql = "AND is_read = 0" if unread_only else ""
    rows = db.execute(
        text(f"""
            SELECT id, type, title, body, ref_type, ref_id, is_read, created_at
            FROM notifications
            WHERE user_id = :user_id {unread_sql}
            ORDER BY is_read ASC, created_at DESC, id DESC
            LIMIT :limit
        """),
        {"user_id": user["id"], "limit": limit},
    ).mappings().all()
    return _serialize_announcements(db, [dict(r) for r in rows])


@router.post("/read-all", response_model=AnnouncementReadAllOut, summary="Đánh dấu tất cả thông báo là đã đọc")
def mark_all_announcements_read(
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = db.execute(
        text("UPDATE notifications SET is_read = 1 WHERE user_id = :uid AND is_read = 0"),
        {"uid": user["id"]},
    )
    db.commit()
    return {"updated": int(result.rowcount or 0)}


@router.post("/{announcement_id}/read", response_model=AnnouncementOut, summary="Đánh dấu một thông báo là đã đọc")
def mark_announcement_read(
    announcement_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = db.execute(
        text("""
            SELECT id, type, title, body, ref_type, ref_id, is_read, created_at
            FROM notifications
            WHERE id = :aid AND user_id = :uid
        """),
        {"aid": announcement_id, "uid": user["id"]},
    ).mappings().first()
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy thông báo")
    if not row["is_read"]:
        db.execute(
            text("UPDATE notifications SET is_read = 1 WHERE id = :aid AND user_id = :uid"),
            {"aid": announcement_id, "uid": user["id"]},
        )
        db.commit()
        updated_row = {**dict(row), "is_read": 1}
    else:
        updated_row = dict(row)
    return _serialize_announcements(db, [updated_row])[0]
