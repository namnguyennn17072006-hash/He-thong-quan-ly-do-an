from datetime import datetime, timedelta
from typing import Literal

from fastapi import APIRouter, Depends, Query, Response, status
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_roles
from app.api.routes.projects import _notify_members, _parse_dt, _user_department_id
from app.api.routes.topics import _http, _lock, _notify, _now, _writing
from app.core.config import settings
from app.core.semester_guard import require_writable_semester
from app.db.session import get_db
from app.repositories.project_repository import ProjectRepository
from app.repositories.user_repository import UserRepository
from app.schemas.meeting import (
    MeetingBookRequest,
    MeetingSlotBulkCreateOut,
    MeetingSlotCreateRequest,
    MeetingSlotOut,
    MeetingSlotSaveRequest,
    RoomOut,
)

rooms_router = APIRouter(prefix="/rooms", tags=["Lịch họp hướng dẫn"])
meetings_router = APIRouter(prefix="/meeting-slots", tags=["Lịch họp hướng dẫn"])

SLOT_SELECT = """
    SELECT ms.id, ms.lecturer_id, lec.full_name AS lecturer_name, lec.email AS lecturer_email,
           ms.start_at, ms.end_at, ms.mode, ms.meeting_link,
           ms.room_id, r.code AS room_code, r.name AS room_name, r.building AS room_building,
           ms.agenda, ms.status,
           ms.project_id, t.title AS topic_title,
           ms.booked_by, bk.full_name AS booked_by_name,
           ms.booked_at, ms.created_at, ms.updated_at
    FROM meeting_slots ms
    JOIN users lec ON lec.id = ms.lecturer_id
    LEFT JOIN rooms r ON r.id = ms.room_id
    LEFT JOIN thesis_projects p ON p.id = ms.project_id
    LEFT JOIN topics t ON t.id = p.topic_id
    LEFT JOIN users bk ON bk.id = ms.booked_by
"""


def _get_slot_out(db: Session, slot_id: int) -> dict:
    row = db.execute(text(f"{SLOT_SELECT} WHERE ms.id = :sid"), {"sid": slot_id}).mappings().first()
    if not row:
        raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy khung lịch họp")
    return dict(row)


def _require_lecturer_record(db: Session, user_id: int) -> None:
    if not UserRepository(db).has_lecturer_profile(user_id):
        raise _http(status.HTTP_400_BAD_REQUEST, "Tài khoản giảng viên chưa có hồ sơ giảng viên")


def _require_active_room(db: Session, room_id: int | None) -> None:
    if room_id is None:
        return
    room = ProjectRepository(db).get_room_by_id(room_id)
    if not room:
        raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy phòng họp")
    if not room["is_active"]:
        raise _http(status.HTTP_400_BAD_REQUEST, "Phòng họp đã ngưng sử dụng")


def _check_interval_conflict(
    db: Session,
    lecturer_id: int,
    start_at: datetime,
    end_at: datetime,
    mode: str,
    room_id: int | None,
    *,
    exclude_slot_id: int | None = None,
) -> tuple[str | None, int | None]:
    """
    Kiểm tra xung đột lịch của giảng viên và phòng họp.
    Trả về `(lý_do_lỗi, cancelled_row_id_có_thể_tái_sử_dụng)`.
    """
    exclude_sql = " AND id <> :exid" if exclude_slot_id is not None else ""
    params_lec: dict[str, object] = {"lid": lecturer_id, "start_at": start_at, "end_at": end_at}
    if exclude_slot_id is not None:
        params_lec["exid"] = exclude_slot_id

    overlap_active = db.execute(
        text(f"""
            SELECT start_at FROM meeting_slots
            WHERE lecturer_id = :lid AND status <> 'CANCELLED'
              AND start_at < :end_at AND end_at > :start_at{exclude_sql}
            LIMIT 1
        """),
        params_lec,
    ).mappings().first()
    if overlap_active:
        exist_start = _parse_dt(overlap_active["start_at"])
        label = exist_start.strftime("%H:%M") if exist_start else start_at.strftime("%H:%M")
        return f"Đã có slot lúc {label}", None

    if mode == "OFFLINE" and room_id is not None:
        params_room: dict[str, object] = {"rid": room_id, "start_at": start_at, "end_at": end_at}
        if exclude_slot_id is not None:
            params_room["exid"] = exclude_slot_id
        overlap_room = db.execute(
            text(f"""
                SELECT 1 FROM meeting_slots
                WHERE room_id = :rid AND mode = 'OFFLINE' AND status <> 'CANCELLED'
                  AND start_at < :end_at AND end_at > :start_at{exclude_sql}
                LIMIT 1
            """),
            params_room,
        ).scalar()
        if overlap_room:
            return f"Phòng họp đã có lịch lúc {start_at.strftime('%H:%M')}", None

    cancelled_id = db.execute(
        text(f"""
            SELECT id FROM meeting_slots
            WHERE lecturer_id = :lid AND start_at = :start_at AND status = 'CANCELLED'{exclude_sql}
            LIMIT 1
        """),
        params_lec,
    ).scalar()
    return None, (int(cancelled_id) if cancelled_id is not None else None)


def _upsert_available_slot(
    db: Session,
    lecturer_id: int,
    start_at: datetime,
    end_at: datetime,
    mode: str,
    meeting_link: str | None,
    room_id: int | None,
    agenda: str | None,
    now: datetime,
    cancelled_row_id: int | None,
) -> int:
    """Tạo mới slot `AVAILABLE` hoặc khôi phục dòng `CANCELLED` cùng `start_at` (Q13)."""
    if cancelled_row_id is not None:
        cancelled = db.execute(
            text(f"SELECT project_id, status FROM meeting_slots WHERE id = :id{_lock(db)}"),
            {"id": cancelled_row_id},
        ).first()
        if not cancelled or cancelled.status != "CANCELLED":
            raise _http(status.HTTP_409_CONFLICT, "Lịch họp đã thay đổi, vui lòng tải lại")
        if cancelled.project_id is not None:
            require_writable_semester(db, project_id=cancelled.project_id)
        db.execute(
            text("""
                UPDATE meeting_slots
                SET end_at = :end_at, mode = :mode, meeting_link = :link, room_id = :rid,
                    agenda = :agenda, status = 'AVAILABLE',
                    project_id = NULL, booked_by = NULL, booked_at = NULL, updated_at = :now
                WHERE id = :sid
            """),
            {
                "sid": cancelled_row_id,
                "end_at": end_at,
                "mode": mode,
                "link": meeting_link,
                "rid": room_id,
                "agenda": agenda,
                "now": now,
            },
        )
        return cancelled_row_id

    res = db.execute(
        text("""
            INSERT INTO meeting_slots (
                lecturer_id, start_at, end_at, mode, meeting_link, room_id, agenda,
                status, project_id, booked_by, booked_at, created_at, updated_at
            )
            VALUES (:lid, :start_at, :end_at, :mode, :link, :rid, :agenda, 'AVAILABLE', NULL, NULL, NULL, :now, :now)
        """),
        {
            "lid": lecturer_id,
            "start_at": start_at,
            "end_at": end_at,
            "mode": mode,
            "link": meeting_link,
            "rid": room_id,
            "agenda": agenda,
            "now": now,
        },
    )
    return int(res.lastrowid)


def _resolve_booking_project(db: Session, student_id: int, lecturer_id: int, requested_project_id: int | None) -> dict:
    project_repo = ProjectRepository(db)
    if requested_project_id is not None:
        project = project_repo.get_project_by_id(requested_project_id)
        if not project:
            raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy đồ án")
        if not project_repo.is_member(requested_project_id, student_id):
            raise _http(status.HTTP_403_FORBIDDEN, "Bạn không phải thành viên của đồ án này")
        if int(project["advisor_id"]) != lecturer_id:
            raise _http(status.HTTP_403_FORBIDDEN, "Bạn chỉ có thể đặt lịch họp với giảng viên hướng dẫn của đồ án mình")
        require_writable_semester(db, period_id=project["period_id"])
        if project["status"] in ("DEFENDED", "CANCELLED"):
            raise _http(status.HTTP_400_BAD_REQUEST, "Đồ án đã kết thúc hoặc đã hủy, không thể đặt lịch họp")
        return project

    active_rows = project_repo.get_active_projects_for_student(student_id)
    if not active_rows:
        raise _http(status.HTTP_404_NOT_FOUND, "Bạn chưa tham gia đồ án nào đang hoạt động để đặt lịch họp")

    matched = [r for r in active_rows if int(r["advisor_id"]) == lecturer_id]
    if not matched:
        raise _http(status.HTTP_403_FORBIDDEN, "Bạn chỉ có thể đặt lịch họp với giảng viên hướng dẫn của đồ án mình")
    if len(matched) > 1:
        raise _http(status.HTTP_400_BAD_REQUEST, "Bạn có nhiều đồ án cùng giảng viên hướng dẫn, vui lòng truyền project_id")
    require_writable_semester(db, project_id=matched[0]["id"])
    return matched[0]


def _sv_cancel_booking(db: Session, slot_id: int, user: dict) -> dict:
    now = _now()
    with _writing(db):
        slot = db.execute(
            text(f"""
                SELECT id, lecturer_id, start_at, status, project_id
                FROM meeting_slots
                WHERE id = :sid{_lock(db)}
            """),
            {"sid": slot_id},
        ).mappings().first()
        if not slot:
            raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy khung lịch họp")
        if slot["status"] != "BOOKED" or slot["project_id"] is None:
            raise _http(status.HTTP_400_BAD_REQUEST, "Khung lịch họp hiện chưa được đặt")

        is_member = db.execute(
            text("SELECT 1 FROM thesis_project_members WHERE project_id = :pid AND student_id = :sid"),
            {"pid": slot["project_id"], "sid": user["id"]},
        ).scalar()
        if not is_member:
            raise _http(status.HTTP_403_FORBIDDEN, "Bạn không có quyền hủy lịch họp của nhóm khác")

        require_writable_semester(db, project_id=slot["project_id"])
        slot_start = _parse_dt(slot["start_at"])
        min_hours = settings.meeting_cancel_min_hours
        if slot_start is not None:
            if slot_start <= now:
                raise _http(status.HTTP_400_BAD_REQUEST, "Không thể hủy đặt lịch khi buổi họp đã bắt đầu hoặc đã qua")
            if (slot_start - now) < timedelta(hours=min_hours):
                raise _http(
                    status.HTTP_409_CONFLICT,
                    f"Còn dưới {min_hours} giờ trước giờ họp, vui lòng liên hệ giảng viên để hủy",
                )

        db.execute(
            text("""
                UPDATE meeting_slots
                SET status = 'AVAILABLE', project_id = NULL, booked_by = NULL, booked_at = NULL, updated_at = :now
                WHERE id = :sid
            """),
            {"now": now, "sid": slot_id},
        )
        _notify(
            db,
            int(slot["lecturer_id"]),
            "MEETING_CANCELLED",
            "Sinh viên đã hủy đặt lịch họp",
            f"{user['full_name']} đã hủy lịch họp lúc {slot_start.strftime('%d/%m/%Y %H:%M') if slot_start else ''}",
            "MEETING_SLOT",
            slot_id,
        )
    return _get_slot_out(db, slot_id)


def _gv_cancel_or_delete_slot(db: Session, slot_id: int, user: dict) -> tuple[bool, dict]:
    """
    Thực hiện Q13 cho GV:
    - Slot trống (`AVAILABLE`/`CANCELLED`) → xóa hẳn khỏi DB, trả `(True, snapshot)` với `status='CANCELLED'`.
    - Slot đã có nhóm đặt (`BOOKED`) → chuyển `CANCELLED` và thông báo cả nhóm, trả `(False, slot_out)`.
    """
    now = _now()
    snapshot: dict | None = None
    deleted = False
    with _writing(db):
        slot = db.execute(
            text(f"SELECT id, lecturer_id, start_at, status, project_id FROM meeting_slots WHERE id = :sid{_lock(db)}"),
            {"sid": slot_id},
        ).mappings().first()
        if not slot:
            raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy khung lịch họp")
        if int(slot["lecturer_id"]) != user["id"]:
            raise _http(status.HTTP_403_FORBIDDEN, "Bạn chỉ được hủy hoặc xóa lịch họp của chính mình")

        if slot["project_id"] is not None:
            require_writable_semester(db, project_id=slot["project_id"])
        if slot["status"] == "BOOKED":
            db.execute(
                text("UPDATE meeting_slots SET status = 'CANCELLED', updated_at = :now WHERE id = :sid"),
                {"now": now, "sid": slot_id},
            )
            if slot["project_id"] is not None:
                slot_start = _parse_dt(slot["start_at"])
                _notify_members(
                    db,
                    int(slot["project_id"]),
                    "MEETING_CANCELLED",
                    "Giảng viên đã hủy lịch họp",
                    f"{user['full_name']} đã hủy buổi họp lúc {slot_start.strftime('%d/%m/%Y %H:%M') if slot_start else ''}",
                    "MEETING_SLOT",
                    slot_id,
                )
        else:
            snapshot = {**_get_slot_out(db, slot_id), "status": "CANCELLED", "updated_at": now}
            db.execute(text("DELETE FROM meeting_slots WHERE id = :sid"), {"sid": slot_id})
            deleted = True

    if deleted and snapshot is not None:
        return True, snapshot
    return False, _get_slot_out(db, slot_id)


# =====================================================================
# US3.3 — Phòng họp & Khung giờ họp 1-1
# =====================================================================
@rooms_router.get("", response_model=list[RoomOut], summary="Danh sách phòng họp")
def list_rooms(
    include_inactive: bool = False,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    roles = set(user["roles"])
    if include_inactive and not (roles & {"ADMIN", "ACADEMIC_STAFF", "HEAD_OF_DEPT", "LECTURER"}):
        raise _http(status.HTTP_403_FORBIDDEN, "Bạn không có quyền xem phòng đã ngưng hoạt động")

    where_sql = "" if include_inactive else "WHERE is_active = 1"
    rows = db.execute(
        text(f"""
            SELECT id, code, building, name, capacity, layout_image_url, is_active
            FROM rooms
            {where_sql}
            ORDER BY is_active DESC, building ASC, code ASC
        """)
    ).mappings().all()
    return [{**dict(r), "is_active": bool(r["is_active"])} for r in rows]


@meetings_router.get("", response_model=list[MeetingSlotOut], summary="Danh sách lịch họp theo vai trò")
def list_meeting_slots(
    status_filter: Literal["AVAILABLE", "BOOKED", "CANCELLED"] | None = Query(default=None, alias="status"),
    lecturer_id: int | None = None,
    project_id: int | None = None,
    from_dt: datetime | None = None,
    to_dt: datetime | None = None,
    include_cancelled: bool = False,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    roles = set(user["roles"])
    clauses: list[str] = []
    params: dict[str, object] = {}
    student_project_ids: set[int] = set()

    if status_filter is not None:
        clauses.append("ms.status = :mstatus")
        params["mstatus"] = status_filter
    elif not include_cancelled:
        clauses.append("ms.status <> 'CANCELLED'")

    if project_id is not None:
        clauses.append("ms.project_id = :fpid")
        params["fpid"] = project_id
    if from_dt is not None:
        clauses.append("ms.end_at >= :from_dt")
        params["from_dt"] = from_dt.replace(tzinfo=None)
    if to_dt is not None:
        clauses.append("ms.start_at <= :to_dt")
        params["to_dt"] = to_dt.replace(tzinfo=None)

    is_student_only = "STUDENT" in roles and not (roles & {"ADMIN", "ACADEMIC_STAFF", "HEAD_OF_DEPT", "LECTURER"})
    if roles & {"ADMIN", "ACADEMIC_STAFF"}:
        if lecturer_id is not None:
            clauses.append("ms.lecturer_id = :lid")
            params["lid"] = lecturer_id
    elif "HEAD_OF_DEPT" in roles:
        dept = _user_department_id(db, user["id"])
        if lecturer_id is not None:
            if lecturer_id != user["id"] and (dept is None or _user_department_id(db, lecturer_id) != dept):
                raise _http(status.HTTP_403_FORBIDDEN, "Chỉ xem được lịch họp của giảng viên thuộc bộ môn bạn phụ trách")
            clauses.append("ms.lecturer_id = :lid")
            params["lid"] = lecturer_id
        else:
            clauses.append("(ms.lecturer_id = :uid OR EXISTS (SELECT 1 FROM lecturer_profiles lp WHERE lp.user_id = ms.lecturer_id AND lp.department_id = :dept))")
            params["uid"] = user["id"]
            params["dept"] = dept
    elif "LECTURER" in roles:
        if lecturer_id is not None and lecturer_id != user["id"]:
            raise _http(status.HTTP_403_FORBIDDEN, "Bạn chỉ xem được lịch họp của chính mình")
        clauses.append("ms.lecturer_id = :lid")
        params["lid"] = user["id"]
    elif "STUDENT" in roles:
        student_rows = db.execute(
            text("""
                SELECT p.id, p.advisor_id
                FROM thesis_project_members m
                JOIN thesis_projects p ON p.id = m.project_id
                WHERE m.student_id = :sid AND p.status <> 'CANCELLED'
            """),
            {"sid": user["id"]},
        ).mappings().all()
        if not student_rows:
            return []
        student_project_ids = {int(r["id"]) for r in student_rows}
        advisor_ids = sorted({int(r["advisor_id"]) for r in student_rows})
        if lecturer_id is not None:
            if lecturer_id not in advisor_ids:
                raise _http(status.HTTP_403_FORBIDDEN, "Bạn chỉ xem được lịch họp của giảng viên hướng dẫn mình")
            clauses.append("ms.lecturer_id = :lid")
            params["lid"] = lecturer_id
        else:
            placeholders = ", ".join(f":adv_{i}" for i in range(len(advisor_ids)))
            for i, aid in enumerate(advisor_ids):
                params[f"adv_{i}"] = aid
            clauses.append(f"ms.lecturer_id IN ({placeholders})")
    else:
        raise _http(status.HTTP_403_FORBIDDEN, "Bạn không có quyền xem lịch họp")

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    rows = db.execute(
        text(f"{SLOT_SELECT} {where_sql} ORDER BY ms.start_at ASC, ms.id ASC"),
        params,
    ).mappings().all()

    items: list[dict] = []
    for r in rows:
        item = dict(r)
        # R1: ẩn toàn bộ thông tin đặt lịch của nhóm khác khi sinh viên xem lịch GVHD
        if is_student_only and item["project_id"] is not None and int(item["project_id"]) not in student_project_ids:
            item["project_id"] = None
            item["topic_title"] = None
            item["booked_by"] = None
            item["booked_by_name"] = None
            item["booked_at"] = None
            item["agenda"] = None
            item["meeting_link"] = None
        items.append(item)
    return items


@meetings_router.post(
    "",
    response_model=MeetingSlotBulkCreateOut | MeetingSlotOut,
    status_code=status.HTTP_201_CREATED,
    summary="Giảng viên mở khung giờ họp (tự chia slot 30 phút, tái sử dụng slot đã hủy — Q7/Q13/R10)",
)
def create_meeting_slot(
    payload: MeetingSlotCreateRequest,
    user: dict = Depends(require_roles("LECTURER")),
    db: Session = Depends(get_db),
):
    now = _now()

    if not payload.is_window:
        start_at = payload.start_at
        end_at = payload.end_at
        assert start_at is not None and end_at is not None
        if start_at <= now:
            raise _http(status.HTTP_400_BAD_REQUEST, "Chỉ có thể tạo khung lịch họp trong tương lai")

        with _writing(db):
            _require_lecturer_record(db, user["id"])
            if payload.mode == "OFFLINE":
                _require_active_room(db, payload.room_id)
            conflict_reason, cancelled_id = _check_interval_conflict(
                db, user["id"], start_at, end_at, payload.mode, payload.room_id
            )
            if conflict_reason:
                raise _http(status.HTTP_409_CONFLICT, conflict_reason)
            slot_id = _upsert_available_slot(
                db,
                user["id"],
                start_at,
                end_at,
                payload.mode,
                payload.meeting_link,
                payload.room_id,
                payload.agenda,
                now,
                cancelled_id,
            )
        return _get_slot_out(db, slot_id)

    # Chế độ khung giờ (date, start_time, end_time) -> chia slot 30 phút
    assert payload.date is not None and payload.start_time is not None and payload.end_time is not None
    window_start = datetime.combine(payload.date, payload.start_time.replace(tzinfo=None))
    window_end = datetime.combine(payload.date, payload.end_time.replace(tzinfo=None))
    candidates: list[tuple[datetime, datetime]] = []
    cur = window_start
    while cur + timedelta(minutes=30) <= window_end:
        candidates.append((cur, cur + timedelta(minutes=30)))
        cur += timedelta(minutes=30)

    if not any(s > now for s, _ in candidates):
        raise _http(status.HTTP_400_BAD_REQUEST, "Chỉ có thể mở khung lịch họp trong tương lai")

    created_ids: list[int] = []
    skipped: list[dict] = []
    with _writing(db):
        _require_lecturer_record(db, user["id"])
        if payload.mode == "OFFLINE":
            _require_active_room(db, payload.room_id)

        for s, e in candidates:
            if s <= now:
                skipped.append({"start_at": s, "end_at": e, "reason": f"Khung giờ {s.strftime('%H:%M')} đã qua"})
                continue
            conflict_reason, cancelled_id = _check_interval_conflict(
                db, user["id"], s, e, payload.mode, payload.room_id
            )
            if conflict_reason:
                skipped.append({"start_at": s, "end_at": e, "reason": conflict_reason})
                continue
            slot_id = _upsert_available_slot(
                db,
                user["id"],
                s,
                e,
                payload.mode,
                payload.meeting_link,
                payload.room_id,
                payload.agenda,
                now,
                cancelled_id,
            )
            created_ids.append(slot_id)

    return {
        "created": [_get_slot_out(db, cid) for cid in created_ids],
        "skipped": skipped,
    }


@meetings_router.put("/{slot_id}", response_model=MeetingSlotOut, summary="Giảng viên cập nhật khung giờ họp")
def update_meeting_slot(
    slot_id: int,
    payload: MeetingSlotSaveRequest,
    user: dict = Depends(require_roles("LECTURER")),
    db: Session = Depends(get_db),
):
    now = _now()
    with _writing(db):
        existing = db.execute(
            text(f"SELECT id, lecturer_id, status, project_id FROM meeting_slots WHERE id = :sid{_lock(db)}"),
            {"sid": slot_id},
        ).mappings().first()
        if not existing:
            raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy khung lịch họp")
        if int(existing["lecturer_id"]) != user["id"]:
            raise _http(status.HTTP_403_FORBIDDEN, "Bạn chỉ được chỉnh sửa lịch họp của chính mình")
        if existing["project_id"] is not None:
            require_writable_semester(db, project_id=existing["project_id"])
        if existing["status"] == "CANCELLED":
            raise _http(status.HTTP_400_BAD_REQUEST, "Không thể chỉnh sửa lịch họp đã hủy")

        if payload.mode == "OFFLINE":
            _require_active_room(db, payload.room_id)
        conflict_reason, cancelled_id = _check_interval_conflict(
            db, user["id"], payload.start_at, payload.end_at, payload.mode, payload.room_id, exclude_slot_id=slot_id
        )
        if conflict_reason:
            raise _http(status.HTTP_409_CONFLICT, conflict_reason)
        if cancelled_id is not None:
            raise _http(
                status.HTTP_409_CONFLICT,
                f"Đã có slot khác ở thời điểm {payload.start_at.strftime('%H:%M')}",
            )

        db.execute(
            text("""
                UPDATE meeting_slots
                SET start_at = :start_at, end_at = :end_at, mode = :mode,
                    meeting_link = :link, room_id = :rid, agenda = :agenda, updated_at = :now
                WHERE id = :sid
            """),
            {
                "sid": slot_id,
                "start_at": payload.start_at,
                "end_at": payload.end_at,
                "mode": payload.mode,
                "link": payload.meeting_link,
                "rid": payload.room_id,
                "agenda": payload.agenda,
                "now": now,
            },
        )
        if existing["status"] == "BOOKED" and existing["project_id"] is not None:
            _notify_members(
                db,
                int(existing["project_id"]),
                "MEETING_UPDATED",
                "Lịch họp hướng dẫn đã thay đổi",
                f"{user['full_name']} đã cập nhật lịch họp lúc {payload.start_at.strftime('%d/%m/%Y %H:%M')}",
                "MEETING_SLOT",
                slot_id,
            )
    return _get_slot_out(db, slot_id)


@meetings_router.post("/{slot_id}/book", response_model=MeetingSlotOut, summary="Sinh viên đặt khung giờ họp với GVHD (Q14/R12)")
def book_meeting_slot(
    slot_id: int,
    payload: MeetingBookRequest | None = None,
    user: dict = Depends(require_roles("STUDENT")),
    db: Session = Depends(get_db),
):
    now = _now()
    req = payload or MeetingBookRequest()
    with _writing(db):
        slot = db.execute(
            text(f"SELECT id, lecturer_id, start_at, end_at, status FROM meeting_slots WHERE id = :sid{_lock(db)}"),
            {"sid": slot_id},
        ).mappings().first()
        if not slot:
            raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy khung lịch họp")
        if slot["status"] == "CANCELLED":
            raise _http(status.HTTP_400_BAD_REQUEST, "Khung lịch họp này đã bị hủy")
        if slot["status"] == "BOOKED":
            raise _http(status.HTTP_409_CONFLICT, "Slot vừa có nhóm khác đặt, vui lòng chọn slot khác")

        slot_start = _parse_dt(slot["start_at"])
        if slot_start is not None and slot_start <= now:
            raise _http(status.HTTP_400_BAD_REQUEST, "Không thể đặt lịch họp đã bắt đầu hoặc đã qua")

        project = _resolve_booking_project(db, user["id"], int(slot["lecturer_id"]), req.project_id)

        # Q14 / R12: mỗi nhóm tối đa 1 lịch họp sắp diễn ra.
        # Khóa dòng đồ án để hai bạn cùng nhóm đặt hai slot khác nhau cùng lúc phải lần lượt; câu kiểm tra
        # dùng đọc có khóa (FOR UPDATE) để thấy lịch người kia vừa đặt. (Phát hiện nhờ integration_tests/test_mysql.py)
        db.execute(text(f"SELECT id FROM thesis_projects WHERE id = :pid{_lock(db)}"), {"pid": project["id"]})
        has_upcoming = db.execute(
            text(f"""
                SELECT 1 FROM meeting_slots
                WHERE project_id = :pid AND status = 'BOOKED' AND end_at > :now
                LIMIT 1{_lock(db)}
            """),
            {"pid": project["id"], "now": now},
        ).scalar()
        if has_upcoming:
            raise _http(status.HTTP_409_CONFLICT, "Nhóm đã có lịch họp sắp diễn ra, mỗi nhóm chỉ được giữ tối đa 1 lịch")

        db.execute(
            text("""
                UPDATE meeting_slots
                SET status = 'BOOKED', project_id = :pid, booked_by = :uid, booked_at = :now, updated_at = :now
                WHERE id = :sid AND status = 'AVAILABLE'
            """),
            {"pid": project["id"], "uid": user["id"], "now": now, "sid": slot_id},
        )

        msg_body = f"{user['full_name']} đặt lịch cho đồ án \"{project['topic_title']}\" lúc {slot_start.strftime('%d/%m/%Y %H:%M') if slot_start else ''}"
        _notify(db, int(slot["lecturer_id"]), "MEETING_BOOKED", "Sinh viên đã đặt lịch họp hướng dẫn", msg_body, "MEETING_SLOT", slot_id)

        teammates = db.execute(
            text("SELECT student_id FROM thesis_project_members WHERE project_id = :pid AND student_id <> :uid"),
            {"pid": project["id"], "uid": user["id"]},
        ).scalars().all()
        for mate_id in teammates:
            _notify(db, int(mate_id), "MEETING_BOOKED", "Nhóm đã đặt lịch họp hướng dẫn", msg_body, "MEETING_SLOT", slot_id)

    return _get_slot_out(db, slot_id)


@meetings_router.post("/{slot_id}/cancel-booking", response_model=MeetingSlotOut, summary="Sinh viên hủy đặt khung giờ họp (≥ 24 giờ — Q3/R13)")
def cancel_meeting_booking(
    slot_id: int,
    user: dict = Depends(require_roles("STUDENT")),
    db: Session = Depends(get_db),
):
    return _sv_cancel_booking(db, slot_id, user)


@meetings_router.post("/{slot_id}/cancel", response_model=MeetingSlotOut, summary="Hủy lịch họp (GV hủy bất kỳ lúc nào theo Q13; SV hủy trước ≥ 24 giờ theo R13)")
def cancel_meeting_slot(
    slot_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    roles = set(user["roles"])
    if "LECTURER" in roles:
        row = db.execute(text("SELECT lecturer_id FROM meeting_slots WHERE id = :sid"), {"sid": slot_id}).mappings().first()
        if not row:
            raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy khung lịch họp")
        if int(row["lecturer_id"]) == user["id"]:
            _, slot_out = _gv_cancel_or_delete_slot(db, slot_id, user)
            return slot_out
        if "STUDENT" not in roles:
            raise _http(status.HTTP_403_FORBIDDEN, "Bạn chỉ được hủy lịch họp của chính mình")

    if "STUDENT" in roles:
        return _sv_cancel_booking(db, slot_id, user)

    raise _http(status.HTTP_403_FORBIDDEN, "Bạn không có quyền hủy khung lịch họp này")


@meetings_router.delete(
    "/{slot_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Giảng viên xóa/hủy khung giờ họp (trống -> xóa hẳn; đã đặt -> CANCELLED theo Q13)",
)
def delete_meeting_slot(
    slot_id: int,
    user: dict = Depends(require_roles("LECTURER")),
    db: Session = Depends(get_db),
):
    deleted, slot_out = _gv_cancel_or_delete_slot(db, slot_id, user)
    if deleted:
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    return JSONResponse(status_code=status.HTTP_200_OK, content=MeetingSlotOut.model_validate(slot_out).model_dump(mode="json"))
