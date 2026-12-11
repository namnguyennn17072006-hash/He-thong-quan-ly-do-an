from datetime import datetime
from typing import Literal

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_roles
from app.api.routes.projects import _notify_members, _parse_dt, _user_department_id
from app.api.routes.topics import _http, _lock, _notify, _now, _writing
from app.db.session import get_db
from app.schemas.meeting import MeetingBookRequest, MeetingSlotOut, MeetingSlotSaveRequest, RoomOut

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


def _validate_slot_conflicts(
    db: Session,
    lecturer_id: int,
    payload: MeetingSlotSaveRequest,
    *,
    exclude_slot_id: int | None = None,
) -> None:
    exclude_sql = " AND id <> :exid" if exclude_slot_id is not None else ""
    params_lec: dict[str, object] = {
        "lid": lecturer_id,
        "start_at": payload.start_at,
        "end_at": payload.end_at,
    }
    if exclude_slot_id is not None:
        params_lec["exid"] = exclude_slot_id

    same_start = db.execute(
        text(f"SELECT id, status FROM meeting_slots WHERE lecturer_id = :lid AND start_at = :start_at{exclude_sql} LIMIT 1"),
        params_lec,
    ).mappings().first()
    if same_start:
        if same_start["status"] == "CANCELLED":
            raise _http(
                status.HTTP_409_CONFLICT,
                "Đã tồn tại khung lịch cũ ở thời điểm bắt đầu này (đã hủy), vui lòng chọn giờ khác hoặc xóa lịch cũ",
            )
        raise _http(status.HTTP_409_CONFLICT, "Bạn đã có khung lịch họp bắt đầu cùng thời điểm này")

    overlap_lec = db.execute(
        text(f"""
            SELECT 1 FROM meeting_slots
            WHERE lecturer_id = :lid AND status <> 'CANCELLED'
              AND start_at < :end_at AND end_at > :start_at{exclude_sql}
            LIMIT 1
        """),
        params_lec,
    ).scalar()
    if overlap_lec:
        raise _http(status.HTTP_409_CONFLICT, "Khung giờ này bị trùng với một lịch họp khác của bạn")

    if payload.mode == "OFFLINE" and payload.room_id is not None:
        room = db.execute(
            text("SELECT id, is_active FROM rooms WHERE id = :rid"),
            {"rid": payload.room_id},
        ).mappings().first()
        if not room:
            raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy phòng họp")
        if not room["is_active"]:
            raise _http(status.HTTP_400_BAD_REQUEST, "Phòng họp đã ngưng sử dụng")

        params_room: dict[str, object] = {
            "rid": payload.room_id,
            "start_at": payload.start_at,
            "end_at": payload.end_at,
        }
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
            raise _http(status.HTTP_409_CONFLICT, "Phòng họp đã có lịch sử dụng trong khung giờ này")


def _require_lecturer_record(db: Session, user_id: int) -> None:
    exists = db.execute(
        text("SELECT 1 FROM lecturer_profiles WHERE user_id = :uid LIMIT 1"),
        {"uid": user_id},
    ).scalar()
    if not exists:
        raise _http(status.HTTP_400_BAD_REQUEST, "Tài khoản giảng viên chưa có hồ sơ giảng viên")


def _resolve_booking_project(db: Session, student_id: int, lecturer_id: int, requested_project_id: int | None) -> dict:
    if requested_project_id is not None:
        project = db.execute(
            text("""
                SELECT p.id, p.advisor_id, p.status, t.title AS topic_title
                FROM thesis_projects p
                JOIN topics t ON t.id = p.topic_id
                WHERE p.id = :pid
            """),
            {"pid": requested_project_id},
        ).mappings().first()
        if not project:
            raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy đồ án")
        is_member = db.execute(
            text("SELECT 1 FROM thesis_project_members WHERE project_id = :pid AND student_id = :sid"),
            {"pid": requested_project_id, "sid": student_id},
        ).scalar()
        if not is_member:
            raise _http(status.HTTP_403_FORBIDDEN, "Bạn không phải thành viên của đồ án này")
        if int(project["advisor_id"]) != lecturer_id:
            raise _http(status.HTTP_403_FORBIDDEN, "Bạn chỉ có thể đặt lịch họp với giảng viên hướng dẫn của đồ án mình")
        if project["status"] in ("DEFENDED", "CANCELLED"):
            raise _http(status.HTTP_400_BAD_REQUEST, "Đồ án đã kết thúc hoặc đã hủy, không thể đặt lịch họp")
        return dict(project)

    active_rows = db.execute(
        text("""
            SELECT p.id, p.advisor_id, p.status, t.title AS topic_title
            FROM thesis_project_members m
            JOIN thesis_projects p ON p.id = m.project_id
            JOIN topics t ON t.id = p.topic_id
            WHERE m.student_id = :sid AND p.status NOT IN ('DEFENDED', 'CANCELLED')
            ORDER BY p.id DESC
        """),
        {"sid": student_id},
    ).mappings().all()
    if not active_rows:
        raise _http(status.HTTP_404_NOT_FOUND, "Bạn chưa tham gia đồ án nào đang hoạt động để đặt lịch họp")

    matched = [dict(r) for r in active_rows if int(r["advisor_id"]) == lecturer_id]
    if not matched:
        raise _http(status.HTTP_403_FORBIDDEN, "Bạn chỉ có thể đặt lịch họp với giảng viên hướng dẫn của đồ án mình")
    if len(matched) > 1:
        raise _http(status.HTTP_400_BAD_REQUEST, "Bạn có nhiều đồ án cùng giảng viên hướng dẫn, vui lòng truyền project_id")
    return matched[0]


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
    """
    - Sinh viên: xem khung lịch của giảng viên đang hướng dẫn đồ án của mình.
    - Giảng viên: xem khung lịch do mình tạo.
    - CNBM: xem lịch trong bộ môn (hoặc lọc theo `lecturer_id`).
    - Giáo vụ / Admin: xem toàn bộ lịch.
    """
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
        if lecturer_id is not None:
            clauses.append("ms.lecturer_id = :lid")
            params["lid"] = lecturer_id
        else:
            dept = _user_department_id(db, user["id"])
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
        # Ẩn thông tin đề tài/người đặt của nhóm khác khi sinh viên xem lịch GVHD
        if is_student_only and item["project_id"] is not None and int(item["project_id"]) not in student_project_ids:
            item["topic_title"] = None
            item["booked_by_name"] = None
            item["agenda"] = None
            item["meeting_link"] = None
        items.append(item)
    return items


@meetings_router.post(
    "",
    response_model=MeetingSlotOut,
    status_code=status.HTTP_201_CREATED,
    summary="Giảng viên tạo khung giờ họp 1-1",
)
def create_meeting_slot(
    payload: MeetingSlotSaveRequest,
    user: dict = Depends(require_roles("LECTURER")),
    db: Session = Depends(get_db),
):
    now = _now()
    with _writing(db):
        _require_lecturer_record(db, user["id"])
        _validate_slot_conflicts(db, user["id"], payload)
        res = db.execute(
            text("""
                INSERT INTO meeting_slots (
                    lecturer_id, start_at, end_at, mode, meeting_link, room_id, agenda,
                    status, project_id, booked_by, booked_at, created_at, updated_at
                )
                VALUES (:lid, :start_at, :end_at, :mode, :link, :rid, :agenda, 'AVAILABLE', NULL, NULL, NULL, :now, :now)
            """),
            {
                "lid": user["id"],
                "start_at": payload.start_at,
                "end_at": payload.end_at,
                "mode": payload.mode,
                "link": payload.meeting_link,
                "rid": payload.room_id,
                "agenda": payload.agenda,
                "now": now,
            },
        )
        slot_id = int(res.lastrowid)
    return _get_slot_out(db, slot_id)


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
        if existing["status"] == "CANCELLED":
            raise _http(status.HTTP_400_BAD_REQUEST, "Không thể chỉnh sửa lịch họp đã hủy")

        _validate_slot_conflicts(db, user["id"], payload, exclude_slot_id=slot_id)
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


@meetings_router.post("/{slot_id}/book", response_model=MeetingSlotOut, summary="Sinh viên đặt khung giờ họp với GVHD")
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
            raise _http(status.HTTP_409_CONFLICT, "Khung giờ này đã có nhóm khác đặt trước")

        slot_start = _parse_dt(slot["start_at"])
        if slot_start is not None and slot_start <= now:
            raise _http(status.HTTP_400_BAD_REQUEST, "Không thể đặt lịch họp đã bắt đầu hoặc đã qua")

        project = _resolve_booking_project(db, user["id"], int(slot["lecturer_id"]), req.project_id)

        project_overlap = db.execute(
            text("""
                SELECT 1 FROM meeting_slots
                WHERE project_id = :pid AND status = 'BOOKED'
                  AND start_at < :end_at AND end_at > :start_at
                LIMIT 1
            """),
            {"pid": project["id"], "start_at": slot["start_at"], "end_at": slot["end_at"]},
        ).scalar()
        if project_overlap:
            raise _http(status.HTTP_409_CONFLICT, "Đồ án của bạn đã có một lịch họp khác trùng khung giờ này")

        db.execute(
            text("""
                UPDATE meeting_slots
                SET status = 'BOOKED', project_id = :pid, booked_by = :uid, booked_at = :now, updated_at = :now
                WHERE id = :sid AND status = 'AVAILABLE'
            """),
            {"pid": project["id"], "uid": user["id"], "now": now, "sid": slot_id},
        )
        _notify(
            db,
            int(slot["lecturer_id"]),
            "MEETING_BOOKED",
            "Sinh viên đã đặt lịch họp hướng dẫn",
            f"{user['full_name']} đặt lịch cho đồ án \"{project['topic_title']}\" lúc {slot_start.strftime('%d/%m/%Y %H:%M') if slot_start else ''}",
            "MEETING_SLOT",
            slot_id,
        )
    return _get_slot_out(db, slot_id)


@meetings_router.post("/{slot_id}/cancel-booking", response_model=MeetingSlotOut, summary="Sinh viên hủy đặt khung giờ họp")
def cancel_meeting_booking(
    slot_id: int,
    user: dict = Depends(require_roles("STUDENT")),
    db: Session = Depends(get_db),
):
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

        slot_start = _parse_dt(slot["start_at"])
        if slot_start is not None and slot_start <= now:
            raise _http(status.HTTP_400_BAD_REQUEST, "Không thể hủy đặt lịch khi buổi họp đã bắt đầu")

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
            "MEETING_BOOKING_CANCELLED",
            "Sinh viên đã hủy đặt lịch họp",
            f"{user['full_name']} đã hủy lịch họp lúc {slot_start.strftime('%d/%m/%Y %H:%M') if slot_start else ''}",
            "MEETING_SLOT",
            slot_id,
        )
    return _get_slot_out(db, slot_id)


@meetings_router.post("/{slot_id}/cancel", response_model=MeetingSlotOut, summary="Giảng viên hủy khung giờ họp")
def cancel_meeting_slot(
    slot_id: int,
    user: dict = Depends(require_roles("LECTURER")),
    db: Session = Depends(get_db),
):
    now = _now()
    with _writing(db):
        slot = db.execute(
            text(f"SELECT id, lecturer_id, start_at, status, project_id FROM meeting_slots WHERE id = :sid{_lock(db)}"),
            {"sid": slot_id},
        ).mappings().first()
        if not slot:
            raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy khung lịch họp")
        if int(slot["lecturer_id"]) != user["id"]:
            raise _http(status.HTTP_403_FORBIDDEN, "Bạn chỉ được hủy lịch họp của chính mình")
        if slot["status"] == "CANCELLED":
            raise _http(status.HTTP_400_BAD_REQUEST, "Lịch họp này đã được hủy trước đó")

        db.execute(
            text("UPDATE meeting_slots SET status = 'CANCELLED', updated_at = :now WHERE id = :sid"),
            {"now": now, "sid": slot_id},
        )
        if slot["status"] == "BOOKED" and slot["project_id"] is not None:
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
    return _get_slot_out(db, slot_id)


@meetings_router.delete("/{slot_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Giảng viên xóa khung giờ họp chưa có người đặt")
def delete_meeting_slot(
    slot_id: int,
    user: dict = Depends(require_roles("LECTURER")),
    db: Session = Depends(get_db),
):
    with _writing(db):
        slot = db.execute(
            text(f"SELECT id, lecturer_id, status FROM meeting_slots WHERE id = :sid{_lock(db)}"),
            {"sid": slot_id},
        ).mappings().first()
        if not slot:
            raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy khung lịch họp")
        if int(slot["lecturer_id"]) != user["id"]:
            raise _http(status.HTTP_403_FORBIDDEN, "Bạn chỉ được xóa lịch họp của chính mình")
        if slot["status"] == "BOOKED":
            raise _http(status.HTTP_409_CONFLICT, "Lịch họp đã có sinh viên đặt, vui lòng dùng thao tác hủy lịch")
        db.execute(text("DELETE FROM meeting_slots WHERE id = :sid"), {"sid": slot_id})
    return Response(status_code=status.HTTP_204_NO_CONTENT)
