"""
Sprint 5 — Hội đồng bảo vệ & chấm điểm.

- S5.1  Giáo vụ lập hội đồng, xếp đồ án + GV phản biện; Chủ nhiệm khoa chốt / mở lại        (R1–R11)
- S5.2  Sinh viên, giảng viên xem lịch bảo vệ                                               (R12, R13)
- S5.3  GVHD, GV phản biện, thành viên hội đồng chấm điểm; Chủ tịch hội đồng chốt điểm      (R14–R19)

Quy tắc chi tiết: docs/sprint5_backlog.md. Trigger trong MySQL (01-schema.sql) là lớp chặn cuối;
backend kiểm tra trước để trả thông báo dễ hiểu (unit test chạy SQLite, không có trigger).
"""
from datetime import date, datetime, time, timedelta
from decimal import ROUND_HALF_UP, Decimal

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import bindparam, text
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_roles
from app.api.routes.topics import _dt, _http, _lock, _notify, _now, _window, _writing
from app.core.semester_guard import require_writable_semester
from app.db.session import get_db
from app.repositories.notification_repository import NotificationRepository
from app.repositories.semester_repository import SemesterRepository
from app.schemas.defense import (
    LUNCH_END,
    LUNCH_START,
    MAX_MEMBERS,
    MAX_PROJECTS,
    MIN_MEMBERS,
    SLOT_DEFAULT,
    CouncilSaveRequest,
    CouncilSuggestRequest,
    GradeSaveRequest,
)

councils_router = APIRouter(prefix="/councils", tags=["Hội đồng bảo vệ"])
defense_router = APIRouter(prefix="/defense", tags=["Hội đồng bảo vệ"])
grading_router = APIRouter(prefix="/grading", tags=["Chấm điểm"])

ROLE_ORDER = {"CHAIR": 0, "SECRETARY": 1, "MEMBER": 2}
ROLE_LABEL = {"CHAIR": "Chủ tịch", "SECRETARY": "Thư ký", "MEMBER": "Ủy viên"}
GRADE_ROLES = ("ADVISOR", "REVIEWER", "COUNCIL")
GRADE_LABEL = {"ADVISOR": "điểm hướng dẫn", "REVIEWER": "điểm phản biện", "COUNCIL": "điểm bảo vệ"}
STATUS_LABEL = {"DRAFT": "Nháp", "APPROVED": "Đã chốt", "COMPLETED": "Hoàn thành", "CANCELLED": "Đã hủy"}
FACULTY_HEAD = "HEAD_OF_FACULTY"   # Chủ nhiệm khoa (giảng viên kiêm, faculties.head_id): chốt hội đồng của khoa mình
VIEW_ALL = {"ACADEMIC_STAFF", FACULTY_HEAD, "HEAD_OF_DEPT", "ADMIN"}


# =====================================================================
# Tiện ích
# =====================================================================
def _hm(value: datetime) -> str:
    return value.strftime("%H:%M")


def _dmy(value: datetime) -> str:
    return value.strftime("%d/%m/%Y")


def _num(value) -> float | None:
    return None if value is None else float(value)


def _round1(value: float) -> float:
    """Làm tròn 1 chữ số thập phân, .05 làm tròn lên (R18)."""
    return float(Decimal(str(value)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def _period(db: Session) -> dict:
    """Đợt đồ án của học kỳ hiện tại + mốc bảo vệ (DEFENSE)."""
    repo = SemesterRepository(db)
    row = repo.get_current_period()
    if row is None:
        raise _http(status.HTTP_404_NOT_FOUND, "Học kỳ hiện tại chưa có đợt đồ án. Liên hệ giáo vụ khoa.")
    milestones = repo.get_period_milestones(row["id"])
    return {
        "id": row["id"],
        "name": row["name"],
        "semester_name": row["semester_name"],
        "defense": _window(milestones, "DEFENSE", _now()),
    }


def _ids(rows) -> list[int]:
    return sorted({int(r) for r in rows})


# =====================================================================
# Đọc dữ liệu hội đồng
# =====================================================================
COUNCIL_SELECT = """
    SELECT c.id, c.period_id, c.code, c.name, c.room_id, r.code AS room_code, r.name AS room_name,
           c.start_at, c.end_at, c.status, c.created_by, cu.full_name AS created_by_name,
           c.approved_by, au.full_name AS approved_by_name, c.approved_at, c.created_at, c.updated_at
    FROM defense_councils c
    JOIN rooms r ON r.id = c.room_id
    JOIN users cu ON cu.id = c.created_by
    LEFT JOIN users au ON au.id = c.approved_by
"""


def _council_row(db: Session, council_id: int, *, lock: bool = False) -> dict:
    row = db.execute(
        text(COUNCIL_SELECT + f" WHERE c.id = :id{_lock(db) if lock else ''}"), {"id": council_id}
    ).mappings().first()
    if row is None:
        raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy hội đồng")
    return dict(row)


def _members_of(db: Session, council_ids: list[int]) -> dict[int, list[dict]]:
    out: dict[int, list[dict]] = {cid: [] for cid in council_ids}
    if not council_ids:
        return out
    rows = db.execute(
        text("""
            SELECT cm.council_id, cm.lecturer_id, cm.role, u.full_name, u.email,
                   lp.academic_title, d.name AS department_name
            FROM council_members cm
            JOIN users u ON u.id = cm.lecturer_id
            JOIN lecturer_profiles lp ON lp.user_id = cm.lecturer_id
            LEFT JOIN departments d ON d.id = lp.department_id
            WHERE cm.council_id IN :ids
        """).bindparams(bindparam("ids", expanding=True)),
        {"ids": council_ids},
    ).mappings().all()
    for r in rows:
        out[r["council_id"]].append({**dict(r), "role_label": ROLE_LABEL[r["role"]]})
    for members in out.values():
        members.sort(key=lambda m: (ROLE_ORDER[m["role"]], m["full_name"]))
    return out


def _students_of(db: Session, project_ids: list[int]) -> dict[int, list[dict]]:
    out: dict[int, list[dict]] = {pid: [] for pid in project_ids}
    if not project_ids:
        return out
    rows = db.execute(
        text("""
            SELECT m.project_id, m.student_id, u.full_name, u.email, sp.student_code, sp.class_name
            FROM thesis_project_members m
            JOIN users u ON u.id = m.student_id
            JOIN student_profiles sp ON sp.user_id = m.student_id
            WHERE m.project_id IN :ids
            ORDER BY sp.student_code
        """).bindparams(bindparam("ids", expanding=True)),
        {"ids": project_ids},
    ).mappings().all()
    for r in rows:
        out[r["project_id"]].append(dict(r))
    return out


def _sessions_of(db: Session, council_ids: list[int]) -> dict[int, list[dict]]:
    out: dict[int, list[dict]] = {cid: [] for cid in council_ids}
    if not council_ids:
        return out
    rows = db.execute(
        text("""
            SELECT s.id, s.council_id, s.project_id, s.order_no, s.start_at, s.end_at,
                   s.reviewer_id, ru.full_name AS reviewer_name,
                   p.advisor_id, au.full_name AS advisor_name, p.status AS project_status,
                   t.title AS topic_title, t.department_id, d.name AS department_name,
                   t.theme_id, th.name AS theme_name, th.faculty_id, f.code AS faculty_code, f.name AS faculty_name
            FROM defense_sessions s
            JOIN users ru ON ru.id = s.reviewer_id
            JOIN thesis_projects p ON p.id = s.project_id
            JOIN users au ON au.id = p.advisor_id
            JOIN topics t ON t.id = p.topic_id
            JOIN departments d ON d.id = t.department_id
            LEFT JOIN topic_themes th ON th.id = t.theme_id
            LEFT JOIN faculties f ON f.id = th.faculty_id
            WHERE s.council_id IN :ids
            ORDER BY s.council_id, s.order_no
        """).bindparams(bindparam("ids", expanding=True)),
        {"ids": council_ids},
    ).mappings().all()
    students = _students_of(db, _ids(r["project_id"] for r in rows))
    for r in rows:
        out[r["council_id"]].append({**dict(r), "students": students[r["project_id"]]})
    return out


def _has_grades(db: Session, council_id: int) -> bool:
    return bool(db.execute(
        text("""
            SELECT 1 FROM grades g JOIN defense_sessions s ON s.project_id = g.project_id
            WHERE s.council_id = :cid LIMIT 1
        """),
        {"cid": council_id},
    ).first())


def _council_faculty(sessions: list[dict]) -> dict | None:
    """Khoa của hội đồng = khoa của chủ đề các đồ án (R4b bảo đảm chỉ một khoa). None khi chưa có đồ án."""
    found = {(s["faculty_id"], s["faculty_code"], s["faculty_name"]) for s in sessions if s["faculty_id"] is not None}
    if len(found) != 1:
        return None
    fid, code, name = found.pop()
    return {"id": fid, "code": code, "name": name}


def _headed_faculties(db: Session, user: dict) -> set[int]:
    """Các khoa người đang đăng nhập làm Chủ nhiệm khoa (faculties.head_id)."""
    if FACULTY_HEAD not in user["roles"]:
        return set()
    return set(db.execute(text("SELECT id FROM faculties WHERE head_id = :uid"), {"uid": user["id"]}).scalars())


def _is_head_of(db: Session, sessions: list[dict], user: dict) -> bool:
    faculty = _council_faculty(sessions)
    return faculty is not None and faculty["id"] in _headed_faculties(db, user)


def _require_writable_results(db: Session, council: dict) -> None:
    require_writable_semester(db, period_id=council["period_id"])
    # Chốt/mở khóa cập nhật cả đồ án. Dữ liệu cũ có thể lệch đợt vì
    # defense_sessions không có khóa ngoại ghép để đảm bảo cùng đợt.
    other_periods = db.execute(
        text("""
            SELECT DISTINCT p.period_id FROM defense_sessions ds
            JOIN thesis_projects p ON p.id = ds.project_id
            WHERE ds.council_id = :cid AND p.period_id <> :pid
        """),
        {"cid": council["id"], "pid": council["period_id"]},
    ).scalars().all()
    for period_id in other_periods:
        require_writable_semester(db, period_id=period_id)


def _require_head_of(db: Session, council_id: int, user: dict) -> None:
    """R1: Chủ nhiệm khoa chỉ chốt / mở lại / mở khóa điểm hội đồng của khoa mình."""
    if not _is_head_of(db, _sessions_of(db, [council_id])[council_id], user):
        raise _http(status.HTTP_403_FORBIDDEN, "Hội đồng không thuộc khoa bạn phụ trách")


def _council_out(db: Session, c: dict, members: list[dict], sessions: list[dict], user: dict) -> dict:
    roles = set(user["roles"])
    st = c["status"]
    staff = "ACADEMIC_STAFF" in roles
    head = FACULTY_HEAD in roles and _is_head_of(db, sessions, user)   # Chủ nhiệm khoa của khoa hội đồng (R1)
    chair = next((m for m in members if m["role"] == "CHAIR"), None)
    graded = _has_grades(db, c["id"]) if st in ("DRAFT", "APPROVED") else st == "COMPLETED"
    return {
        **c,
        "faculty": _council_faculty(sessions),
        "status_label": STATUS_LABEL[st],
        "members": members,
        "sessions": sessions,
        "project_count": len(sessions),
        "student_count": sum(len(s["students"]) for s in sessions),
        "chair_id": chair["lecturer_id"] if chair else None,
        "has_grades": graded,
        "can_edit": staff and st == "DRAFT",
        "can_cancel": staff and st in ("DRAFT", "APPROVED") and not graded,
        "can_approve": head and st == "DRAFT",
        "can_reopen": head and st == "APPROVED" and not graded,
        "can_finalize": st == "APPROVED" and chair is not None and chair["lecturer_id"] == user["id"],
        "can_unlock": head and st == "COMPLETED",
    }


def _council_detail(db: Session, council_id: int, user: dict) -> dict:
    c = _council_row(db, council_id)
    return _council_out(db, c, _members_of(db, [c["id"]])[c["id"]], _sessions_of(db, [c["id"]])[c["id"]], user)


def _involved(db: Session, council_id: int, user_id: int) -> bool:
    """Giảng viên có liên quan tới hội đồng: thành viên, GV phản biện hoặc GVHD một đồ án trong đó."""
    return bool(db.execute(
        text("""
            SELECT 1 FROM council_members WHERE council_id = :cid AND lecturer_id = :uid
            UNION
            SELECT 1 FROM defense_sessions s JOIN thesis_projects p ON p.id = s.project_id
            WHERE s.council_id = :cid AND (s.reviewer_id = :uid OR p.advisor_id = :uid)
        """),
        {"cid": council_id, "uid": user_id},
    ).first())


def _require_view(db: Session, council_id: int, user: dict) -> None:
    if set(user["roles"]) & VIEW_ALL:
        return
    if "LECTURER" in user["roles"] and _involved(db, council_id, user["id"]):
        return
    raise _http(status.HTTP_403_FORBIDDEN, "Bạn không có quyền xem hội đồng này")


# =====================================================================
# Kiểm tra & xếp lịch (R2–R8)
# =====================================================================
def _schedule(start: datetime, end: datetime, count: int, minutes: int) -> list[tuple[datetime, datetime]]:
    """R7: các lượt liên tiếp từ giờ bắt đầu, bỏ qua giờ nghỉ trưa, phải kết thúc trước giờ kết thúc hội đồng."""
    slots: list[tuple[datetime, datetime]] = []
    cursor = start
    step = timedelta(minutes=minutes)
    lunch_start = datetime.combine(start.date(), LUNCH_START)
    lunch_end = datetime.combine(start.date(), LUNCH_END)
    for i in range(count):
        if cursor < lunch_end and cursor + step > lunch_start:
            cursor = max(cursor, lunch_end)
        slot_end = cursor + step
        if slot_end > end:
            raise _http(
                status.HTTP_400_BAD_REQUEST,
                f"Không đủ thời gian cho {count} đồ án: lượt thứ {i + 1} kết thúc lúc {_hm(slot_end)}, "
                f"sau giờ kết thúc hội đồng ({_hm(end)}). Kéo dài giờ kết thúc hoặc giảm thời lượng mỗi lượt.",
            )
        slots.append((cursor, slot_end))
        cursor = slot_end
    return slots


def _names(db: Session, user_ids: list[int]) -> dict[int, str]:
    if not user_ids:
        return {}
    rows = db.execute(
        text("SELECT id, full_name FROM users WHERE id IN :ids").bindparams(bindparam("ids", expanding=True)),
        {"ids": user_ids},
    ).all()
    return {r[0]: r[1] for r in rows}


def _validate(db: Session, period: dict, data: dict, council_id: int | None) -> list[dict]:
    """
    Kiểm tra toàn bộ một hội đồng (dùng khi lưu nháp và khi chốt).
    data: {code, name, room_id, start_at, end_at, slot_minutes, members: [{lecturer_id, role}],
           sessions: [{project_id, reviewer_id}]}
    Trả về danh sách lượt bảo vệ đã xếp giờ.
    """
    bad = lambda msg: _http(status.HTTP_400_BAD_REQUEST, msg)  # noqa: E731
    start, end = data["start_at"], data["end_at"]
    self_id = council_id or 0

    # R2: mã không trùng trong đợt (kể cả hội đồng đã hủy — ràng buộc của CSDL)
    dup = db.execute(
        text("SELECT 1 FROM defense_councils WHERE period_id = :pid AND code = :code AND id <> :id"),
        {"pid": period["id"], "code": data["code"], "id": self_id},
    ).first()
    if dup:
        raise _http(status.HTTP_409_CONFLICT, f"Mã hội đồng {data['code']} đã dùng trong đợt này")

    room = db.execute(text("SELECT code, is_active FROM rooms WHERE id = :id"), {"id": data["room_id"]}).mappings().first()
    if room is None or not room["is_active"]:
        raise bad("Phòng không tồn tại hoặc đã ngưng sử dụng")

    # R2: nằm trong mốc bảo vệ của đợt
    win = period["defense"]
    if win is None:
        raise bad("Đợt đồ án chưa đặt mốc bảo vệ. Giáo vụ đặt mốc ở trang Học kỳ & đợt đồ án trước.")
    if start.date() != end.date():
        raise bad("Hội đồng họp trong một ngày")
    if start < win["start_at"] or end > win["end_at"]:
        raise bad(f"Hội đồng phải nằm trong mốc bảo vệ ({_dmy(win['start_at'])} – {_dmy(win['end_at'])})")

    # R3: 3–5 thành viên, đúng 1 chủ tịch, 1 thư ký, ít nhất 1 ủy viên
    members = data["members"]
    lecturer_ids = [m["lecturer_id"] for m in members]
    if not MIN_MEMBERS <= len(members) <= MAX_MEMBERS:
        raise bad(f"Hội đồng cần từ {MIN_MEMBERS} đến {MAX_MEMBERS} thành viên")
    if len(set(lecturer_ids)) != len(lecturer_ids):
        raise bad("Một giảng viên được chọn hai lần trong hội đồng")
    roles = [m["role"] for m in members]
    if roles.count("CHAIR") != 1 or roles.count("SECRETARY") != 1:
        raise bad("Hội đồng cần đúng 1 Chủ tịch và 1 Thư ký")
    if roles.count("MEMBER") < 1:
        raise bad("Hội đồng cần ít nhất 1 Ủy viên")

    sessions = data["sessions"]
    reviewer_ids = [s["reviewer_id"] for s in sessions]
    lecturers = db.execute(
        text("""
            SELECT u.id FROM users u JOIN lecturer_profiles lp ON lp.user_id = u.id
            WHERE u.id IN :ids AND u.status = 'ACTIVE'
        """).bindparams(bindparam("ids", expanding=True)),
        {"ids": _ids(lecturer_ids + reviewer_ids) or [0]},
    ).scalars().all()
    missing = set(lecturer_ids + reviewer_ids) - set(lecturers)
    if missing:
        raise bad("Có người được chọn không phải giảng viên đang hoạt động")
    names = _names(db, _ids(lecturer_ids + reviewer_ids))

    # R4, R5, R6: đồ án đủ điều kiện, chưa có lịch; phản biện khác GVHD; GVHD không ngồi hội đồng
    if len(sessions) > MAX_PROJECTS:
        raise bad(f"Mỗi hội đồng tối đa {MAX_PROJECTS} đồ án")
    project_ids = [s["project_id"] for s in sessions]
    projects = {}
    if project_ids:
        rows = db.execute(
            text("""
                SELECT p.id, p.period_id, p.status, p.advisor_id, t.title, th.faculty_id, f.name AS faculty_name,
                       (SELECT c.code FROM defense_sessions s JOIN defense_councils c ON c.id = s.council_id
                        WHERE s.project_id = p.id AND s.council_id <> :cid AND c.status <> 'CANCELLED' LIMIT 1) AS other_council
                FROM thesis_projects p JOIN topics t ON t.id = p.topic_id
                LEFT JOIN topic_themes th ON th.id = t.theme_id
                LEFT JOIN faculties f ON f.id = th.faculty_id
                WHERE p.id IN :ids
            """).bindparams(bindparam("ids", expanding=True)),
            {"ids": project_ids, "cid": self_id},
        ).mappings().all()
        projects = {r["id"]: dict(r) for r in rows}
    for s in sessions:
        p = projects.get(s["project_id"])
        if p is None or p["period_id"] != period["id"]:
            raise bad("Có đồ án không thuộc đợt hiện tại")
        if p["status"] != "ELIGIBLE_FOR_DEFENSE":
            raise bad(f'Đồ án "{p["title"]}" chưa được GVHD xác nhận đủ điều kiện bảo vệ')
        if p["other_council"]:
            raise _http(status.HTTP_409_CONFLICT, f'Đồ án "{p["title"]}" đã được xếp ở hội đồng {p["other_council"]}')
        if s["reviewer_id"] == p["advisor_id"]:
            raise bad(f'GV phản biện của đồ án "{p["title"]}" không được trùng GV hướng dẫn')
        if p["advisor_id"] in lecturer_ids:
            raise bad(
                f'{names.get(p["advisor_id"], "GVHD")} là GV hướng dẫn đồ án "{p["title"]}" '
                "nên không được ngồi hội đồng này"
            )

    # R4b: hội đồng gom theo chủ đề, mỗi chủ đề thuộc một khoa -> một hội đồng chỉ gồm đồ án của một khoa
    # (khoa của đồ án = khoa của chủ đề đề tài; giảng viên ngồi hội đồng thì không giới hạn khoa)
    no_faculty = [p["title"] for p in projects.values() if p["faculty_id"] is None]
    if no_faculty:
        raise bad(f'Đề tài "{no_faculty[0]}" chưa có chủ đề thuộc khoa nào nên chưa xếp vào hội đồng được')
    faculty_names = sorted({p["faculty_name"] for p in projects.values()})
    if len(faculty_names) > 1:
        raise bad(f"Một hội đồng chỉ gồm đồ án của một khoa (đang lẫn {' và '.join(faculty_names)}). Lọc theo chủ đề để chọn đồ án")

    slots = _schedule(start, end, len(sessions), data["slot_minutes"])

    # R8: không trùng lịch phòng và giảng viên với hội đồng khác chưa hủy
    clash = db.execute(
        text("""
            SELECT code FROM defense_councils
            WHERE room_id = :room AND id <> :id AND status <> 'CANCELLED' AND start_at < :end AND end_at > :start
            LIMIT 1
        """),
        {"room": data["room_id"], "id": self_id, "start": start, "end": end},
    ).first()
    if clash:
        raise _http(status.HTTP_409_CONFLICT, f"Phòng {room['code']} đã được hội đồng {clash[0]} dùng trong khung giờ này")

    busy_members = db.execute(
        text("""
            SELECT cm.lecturer_id, c.code FROM council_members cm JOIN defense_councils c ON c.id = cm.council_id
            WHERE cm.lecturer_id IN :ids AND c.id <> :id AND c.status <> 'CANCELLED'
              AND c.start_at < :end AND c.end_at > :start
            UNION
            SELECT s.reviewer_id, c.code FROM defense_sessions s JOIN defense_councils c ON c.id = s.council_id
            WHERE s.reviewer_id IN :ids AND c.id <> :id AND c.status <> 'CANCELLED'
              AND s.start_at < :end AND s.end_at > :start
        """).bindparams(bindparam("ids", expanding=True)),
        {"ids": lecturer_ids, "id": self_id, "start": start, "end": end},
    ).first()
    if busy_members:
        raise _http(
            status.HTTP_409_CONFLICT,
            f"{names.get(busy_members[0])} đã có lịch ở hội đồng {busy_members[1]} trong khung giờ này",
        )

    for s, (s_start, s_end) in zip(sessions, slots):
        busy = db.execute(
            text("""
                SELECT c.code FROM council_members cm JOIN defense_councils c ON c.id = cm.council_id
                WHERE cm.lecturer_id = :rid AND c.id <> :id AND c.status <> 'CANCELLED'
                  AND c.start_at < :end AND c.end_at > :start
                UNION
                SELECT c.code FROM defense_sessions x JOIN defense_councils c ON c.id = x.council_id
                WHERE x.reviewer_id = :rid AND c.id <> :id AND c.status <> 'CANCELLED'
                  AND x.start_at < :end AND x.end_at > :start
            """),
            {"rid": s["reviewer_id"], "id": self_id, "start": s_start, "end": s_end},
        ).first()
        if busy:
            raise _http(
                status.HTTP_409_CONFLICT,
                f"GV phản biện {names.get(s['reviewer_id'])} đã có lịch ở hội đồng {busy[0]} "
                f"lúc {_hm(s_start)}–{_hm(s_end)}",
            )

    return [
        {"project_id": s["project_id"], "reviewer_id": s["reviewer_id"], "order_no": i + 1, "start_at": a, "end_at": b}
        for i, (s, (a, b)) in enumerate(zip(sessions, slots))
    ]


def _lock_resources(db: Session, data: dict) -> None:
    """
    R8 khi nhiều người lưu cùng lúc: khóa dòng phòng và giảng viên liên quan (theo thứ tự id để tránh deadlock)
    TRƯỚC khi kiểm tra trùng lịch. Giao dịch thứ hai phải chờ giao dịch đầu ghi xong rồi mới kiểm tra,
    nên không thể cùng lọt (trigger chỉ chặn trùng giảng viên, không chặn trùng phòng). SQLite bỏ qua.
    """
    if not _lock(db):
        return
    # MySQL (REPEATABLE READ) chụp "ảnh" dữ liệu ở câu đọc đầu tiên của giao dịch (vd lúc kiểm tra đăng nhập).
    # Nếu chỉ khóa rồi đọc tiếp trong giao dịch cũ, người thứ hai vẫn kiểm tra trùng lịch trên ảnh CŨ
    # (chưa có hội đồng người thứ nhất vừa lưu). Kết thúc giao dịch chỉ-đọc trước, khóa ngay đầu giao dịch mới,
    # các câu đọc sau khi có khóa sẽ thấy dữ liệu mới nhất. (Phát hiện nhờ integration_tests/test_mysql.py)
    db.commit()
    # Cùng khóa với thao tác thu hồi điều kiện bảo vệ, trước khi đọc trạng thái đồ án.
    project_ids = _ids(s["project_id"] for s in data["sessions"])
    if project_ids:
        db.execute(
            text(f"SELECT id FROM thesis_projects WHERE id IN :ids ORDER BY id{_lock(db)}")
            .bindparams(bindparam("ids", expanding=True)),
            {"ids": project_ids},
        )
    db.execute(text(f"SELECT id FROM rooms WHERE id = :id{_lock(db)}"), {"id": data["room_id"]})
    ids = _ids([m["lecturer_id"] for m in data["members"]] + [s["reviewer_id"] for s in data["sessions"]])
    if ids:
        db.execute(
            text(f"SELECT user_id FROM lecturer_profiles WHERE user_id IN :ids ORDER BY user_id{_lock(db)}")
            .bindparams(bindparam("ids", expanding=True)),
            {"ids": ids},
        )


def _payload_dict(payload: CouncilSaveRequest) -> dict:
    return {
        "code": payload.code,
        "name": payload.name,
        "room_id": payload.room_id,
        "start_at": datetime.combine(payload.date, payload.start_time),
        "end_at": datetime.combine(payload.date, payload.end_time),
        "slot_minutes": payload.slot_minutes,
        "members": [m.model_dump() for m in payload.members],
        "sessions": [s.model_dump() for s in payload.sessions],
    }


def _stored_dict(db: Session, c: dict) -> dict:
    """Dựng lại dữ liệu đã lưu của hội đồng để kiểm tra lại khi chốt."""
    members = _members_of(db, [c["id"]])[c["id"]]
    sessions = _sessions_of(db, [c["id"]])[c["id"]]
    start, end = _dt(c["start_at"]), _dt(c["end_at"])
    if sessions:
        first_start, first_end = _dt(sessions[0]["start_at"]), _dt(sessions[0]["end_at"])
        minutes = int((first_end - first_start).total_seconds() // 60)
    else:
        minutes = SLOT_DEFAULT
    return {
        "code": c["code"], "name": c["name"], "room_id": c["room_id"], "start_at": start, "end_at": end,
        "slot_minutes": minutes,
        "members": [{"lecturer_id": m["lecturer_id"], "role": m["role"]} for m in members],
        "sessions": [{"project_id": s["project_id"], "reviewer_id": s["reviewer_id"]} for s in sessions],
    }


def _write_children(db: Session, council_id: int, data: dict, schedule: list[dict]) -> None:
    for m in data["members"]:
        db.execute(
            text("INSERT INTO council_members (council_id, lecturer_id, role) VALUES (:cid, :lid, :role)"),
            {"cid": council_id, "lid": m["lecturer_id"], "role": m["role"]},
        )
    for s in schedule:
        db.execute(
            text("""
                INSERT INTO defense_sessions (council_id, project_id, reviewer_id, order_no, start_at, end_at)
                VALUES (:cid, :pid, :rid, :ord, :start, :end)
            """),
            {"cid": council_id, "pid": s["project_id"], "rid": s["reviewer_id"], "ord": s["order_no"],
             "start": s["start_at"], "end": s["end_at"]},
        )


def _people_of(db: Session, council_id: int) -> dict[str, set[int]]:
    """Người nhận thông báo của một hội đồng (R11)."""
    members = {m["lecturer_id"] for m in _members_of(db, [council_id])[council_id]}
    sessions = _sessions_of(db, [council_id])[council_id]
    students = {st["student_id"] for s in sessions for st in s["students"]}
    lecturers = members | {s["advisor_id"] for s in sessions} | {s["reviewer_id"] for s in sessions}
    return {"students": students, "lecturers": lecturers}


def _notify_council(db: Session, council: dict, type_: str, title: str, body: str) -> None:
    people = _people_of(db, council["id"])
    for uid in sorted(people["students"] | people["lecturers"]):
        _notify(db, uid, type_, title, body, "DEFENSE_COUNCIL", council["id"])


def _notify_faculty_heads(db: Session, council_id: int, code: str, verb: str) -> None:
    """Giáo vụ lập / sửa xong hội đồng: báo Chủ nhiệm khoa CỦA KHOA HỘI ĐỒNG có hội đồng chờ chốt lịch.
    Hội đồng chưa có đồ án thì chưa biết khoa nên chưa báo ai."""
    faculty = _council_faculty(_sessions_of(db, [council_id])[council_id])
    if faculty is None:
        return
    heads = db.execute(
        text("""
            SELECT u.id FROM faculties f JOIN users u ON u.id = f.head_id
            JOIN user_roles ur ON ur.user_id = u.id JOIN roles r ON r.id = ur.role_id
            WHERE f.id = :fid AND r.code = :role AND u.status = 'ACTIVE'
        """),
        {"fid": faculty["id"], "role": FACULTY_HEAD},
    ).scalars().all()
    for uid in heads:
        _notify(db, uid, "COUNCIL_PENDING", "Có hội đồng chờ chốt lịch",
                f"Giáo vụ đã {verb} hội đồng {code}. Xem lại rồi bấm Chốt lịch ở trang Hội đồng bảo vệ.",
                "DEFENSE_COUNCIL", council_id)


def _when(c: dict) -> str:
    start, end = _dt(c["start_at"]), _dt(c["end_at"])
    return f"{_dmy(start)} {_hm(start)}–{_hm(end)}, phòng {c['room_code']}"


# =====================================================================
# S5.1 — Hội đồng: danh sách, tạo / sửa, chốt, mở lại, hủy
# =====================================================================
@councils_router.get("", summary="Danh sách hội đồng của đợt hiện tại (giáo vụ, Chủ nhiệm khoa, CNBM)")
def list_councils(
    user: dict = Depends(require_roles("ACADEMIC_STAFF", FACULTY_HEAD, "HEAD_OF_DEPT", "ADMIN")),
    db: Session = Depends(get_db),
):
    period = _period(db)
    rows = db.execute(
        text(COUNCIL_SELECT + " WHERE c.period_id = :pid ORDER BY c.start_at, c.code"), {"pid": period["id"]}
    ).mappings().all()
    ids = [r["id"] for r in rows]
    members = _members_of(db, ids)
    sessions = _sessions_of(db, ids)
    councils = [_council_out(db, dict(r), members[r["id"]], sessions[r["id"]], user) for r in rows]
    waiting = db.execute(
        text("""
            SELECT COUNT(*) FROM thesis_projects p
            WHERE p.period_id = :pid AND p.status = 'ELIGIBLE_FOR_DEFENSE'
              AND NOT EXISTS (SELECT 1 FROM defense_sessions s JOIN defense_councils c ON c.id = s.council_id
                              WHERE s.project_id = p.id AND c.status <> 'CANCELLED')
        """),
        {"pid": period["id"]},
    ).scalar()
    return {
        "period": period,
        "councils": councils,
        "unscheduled_projects": int(waiting or 0),
        "can_create": "ACADEMIC_STAFF" in user["roles"],
        "headed_faculties": sorted(_headed_faculties(db, user)),   # Chủ nhiệm khoa: các khoa mình phụ trách
        "limits": {"min_members": MIN_MEMBERS, "max_members": MAX_MEMBERS, "max_projects": MAX_PROJECTS,
                   "slot_minutes": SLOT_DEFAULT, "lunch": [LUNCH_START.strftime("%H:%M"), LUNCH_END.strftime("%H:%M")]},
    }


def _lecturers(db: Session) -> list[dict]:
    rows = db.execute(text("""
        SELECT u.id, u.full_name, lp.academic_title, lp.expertise, lp.department_id, d.name AS department_name,
               EXISTS (SELECT 1 FROM user_roles ur JOIN roles r ON r.id = ur.role_id
                       WHERE ur.user_id = u.id AND r.code = 'HEAD_OF_DEPT') AS is_head
        FROM users u JOIN lecturer_profiles lp ON lp.user_id = u.id
        LEFT JOIN departments d ON d.id = lp.department_id
        WHERE u.status = 'ACTIVE'
        ORDER BY u.full_name
    """)).mappings().all()
    return [{**dict(r), "is_head": bool(r["is_head"])} for r in rows]


def _engagements(db: Session, period_id: int, exclude_council: int | None) -> list[dict]:
    """
    Lịch bận của giảng viên trong đợt (hội đồng chưa hủy, trừ hội đồng đang sửa):
    thành viên -> bận cả khung giờ hội đồng; phản biện -> bận đúng lượt bảo vệ (R8).
    """
    rows = db.execute(
        text("""
            SELECT cm.lecturer_id, c.id AS council_id, c.code, 'MEMBER' AS kind, c.start_at, c.end_at
            FROM council_members cm JOIN defense_councils c ON c.id = cm.council_id
            WHERE c.period_id = :pid AND c.status <> 'CANCELLED' AND c.id <> :cid
            UNION ALL
            SELECT s.reviewer_id, c.id, c.code, 'REVIEWER', s.start_at, s.end_at
            FROM defense_sessions s JOIN defense_councils c ON c.id = s.council_id
            WHERE c.period_id = :pid AND c.status <> 'CANCELLED' AND c.id <> :cid
        """),
        {"pid": period_id, "cid": exclude_council or 0},
    ).mappings().all()
    return [{**dict(r), "start_at": _dt(r["start_at"]), "end_at": _dt(r["end_at"])} for r in rows]


def _eligible_projects(db: Session, period_id: int, council_id: int | None, ids: list[int] | None = None) -> list[dict]:
    """Đồ án đủ điều kiện bảo vệ, chưa có lịch ở hội đồng khác (kèm đồ án của hội đồng đang sửa)."""
    extra = " AND p.id IN :ids" if ids is not None else ""
    stmt = text(f"""
        SELECT p.id, t.title AS topic_title, p.advisor_id, u.full_name AS advisor_name,
               t.department_id, d.name AS department_name, t.theme_id, th.name AS theme_name,
               th.faculty_id, f.code AS faculty_code
        FROM thesis_projects p
        JOIN topics t ON t.id = p.topic_id
        JOIN users u ON u.id = p.advisor_id
        JOIN departments d ON d.id = t.department_id
        LEFT JOIN topic_themes th ON th.id = t.theme_id
        LEFT JOIN faculties f ON f.id = th.faculty_id
        WHERE p.period_id = :pid AND p.status = 'ELIGIBLE_FOR_DEFENSE'
          AND NOT EXISTS (SELECT 1 FROM defense_sessions s JOIN defense_councils c ON c.id = s.council_id
                          WHERE s.project_id = p.id AND c.status <> 'CANCELLED' AND c.id <> :cid){extra}
        ORDER BY th.name, t.title
    """)
    params = {"pid": period_id, "cid": council_id or 0}
    if ids is not None:
        stmt = stmt.bindparams(bindparam("ids", expanding=True))
        params["ids"] = ids or [0]
    rows = [dict(r) for r in db.execute(stmt, params).mappings().all()]
    students = _students_of(db, [p["id"] for p in rows])
    return [{**p, "students": students[p["id"]]} for p in rows]


@councils_router.get("/options", summary="Dữ liệu cho form hội đồng: phòng, chủ đề, giảng viên + lịch bận, đồ án chưa có lịch")
def council_options(
    council_id: int | None = Query(None, description="Đang sửa hội đồng này: kèm cả đồ án của nó, bỏ lịch của nó khỏi lịch bận"),
    user: dict = Depends(require_roles("ACADEMIC_STAFF")),
    db: Session = Depends(get_db),
):
    period = _period(db)
    rooms = db.execute(text("SELECT id, code, name, building, capacity FROM rooms WHERE is_active = 1 ORDER BY code")).mappings().all()
    themes = db.execute(text("""
        SELECT th.id, th.code, th.name, th.faculty_id, f.code AS faculty_code FROM topic_themes th
        LEFT JOIN faculties f ON f.id = th.faculty_id WHERE th.is_active = 1 ORDER BY th.sort_order, th.name
    """)).mappings().all()
    departments = db.execute(text("SELECT id, name FROM departments ORDER BY name")).mappings().all()
    busy = _engagements(db, period["id"], council_id)
    load: dict[int, int] = {}
    for e in busy:
        load[e["lecturer_id"]] = load.get(e["lecturer_id"], 0) + 1
    return {
        "period": period,
        "rooms": [dict(r) for r in rooms],
        "themes": [dict(r) for r in themes],
        "departments": [dict(r) for r in departments],
        "lecturers": [{**lec, "load": load.get(lec["id"], 0)} for lec in _lecturers(db)],
        "busy": busy,
        "projects": _eligible_projects(db, period["id"], council_id),
    }


@councils_router.post("/suggest", summary="Gợi ý thành viên hội đồng và GV phản biện (R5, R6, R8)")
def suggest_council(
    payload: CouncilSuggestRequest,
    user: dict = Depends(require_roles("ACADEMIC_STAFF")),
    db: Session = Depends(get_db),
):
    """
    Thành viên: không là GVHD của đồ án nào trong hội đồng, rảnh suốt khung giờ hội đồng; ưu tiên cùng bộ môn
    với đa số đồ án, ít việc trong đợt; CNBM (nếu có) làm Chủ tịch.
    Phản biện: khác GVHD, rảnh đúng lượt bảo vệ; ưu tiên cùng bộ môn với đồ án, ngoài hội đồng, ít lượt phản biện.
    Giữ người giáo vụ đã chọn nếu vẫn hợp lệ. Kết quả chỉ là gợi ý: lưu vẫn kiểm tra đầy đủ.
    """
    period = _period(db)
    win = period["defense"]
    start = datetime.combine(payload.date, payload.start_time)
    end = datetime.combine(payload.date, payload.end_time)
    if win is None:
        raise _http(status.HTTP_400_BAD_REQUEST, "Đợt đồ án chưa đặt mốc bảo vệ")
    if start < win["start_at"] or end > win["end_at"]:
        raise _http(status.HTTP_400_BAD_REQUEST, f"Hội đồng phải nằm trong mốc bảo vệ ({_dmy(win['start_at'])} – {_dmy(win['end_at'])})")
    found = {p["id"]: p for p in _eligible_projects(db, period["id"], payload.council_id, payload.project_ids)}
    missing = [pid for pid in payload.project_ids if pid not in found]
    if missing:
        raise _http(status.HTTP_400_BAD_REQUEST, "Có đồ án không còn đủ điều kiện hoặc đã có lịch ở hội đồng khác. Tải lại trang.")
    projects = [found[pid] for pid in payload.project_ids]
    slots = _schedule(start, end, len(projects), payload.slot_minutes)

    lecturers = {lec["id"]: lec for lec in _lecturers(db)}
    busy = _engagements(db, period["id"], payload.council_id)
    load: dict[int, int] = {}
    review_load: dict[int, int] = {}
    for e in busy:
        load[e["lecturer_id"]] = load.get(e["lecturer_id"], 0) + 1
        if e["kind"] == "REVIEWER":
            review_load[e["lecturer_id"]] = review_load.get(e["lecturer_id"], 0) + 1

    def is_busy(lid: int, a: datetime, b: datetime) -> bool:
        return any(e["lecturer_id"] == lid and e["start_at"] < b and e["end_at"] > a for e in busy)

    advisors = {p["advisor_id"] for p in projects}
    dept_count: dict[int, int] = {}
    for p in projects:
        dept_count[p["department_id"]] = dept_count.get(p["department_id"], 0) + 1
    main_dept = max(dept_count, key=dept_count.get) if dept_count else None
    warnings: list[str] = []

    # --- Thành viên ---
    def member_ok(lid: int) -> bool:
        return lid in lecturers and lid not in advisors and not is_busy(lid, start, end)

    chosen: list[dict] = []
    for m in payload.keep_members:
        if member_ok(m.lecturer_id) and all(c["lecturer_id"] != m.lecturer_id for c in chosen):
            chosen.append({"lecturer_id": m.lecturer_id, "role": m.role})
    for role in ("CHAIR", "SECRETARY"):      # giữ đúng 1 chủ tịch, 1 thư ký
        same = [c for c in chosen if c["role"] == role]
        for extra in same[1:]:
            extra["role"] = "MEMBER"
    taken = {c["lecturer_id"] for c in chosen}
    pool = sorted(
        (lec for lid, lec in lecturers.items() if lid not in taken and member_ok(lid)),
        key=lambda lec: (lec["department_id"] != main_dept, load.get(lec["id"], 0), lec["full_name"]),
    )
    while len(chosen) < payload.member_count and pool:
        roles = [c["role"] for c in chosen]
        if "CHAIR" not in roles:
            pick = next((lec for lec in pool if lec["is_head"]), pool[0])
            role = "CHAIR"
        else:
            pick = pool[0]
            role = "SECRETARY" if "SECRETARY" not in roles else "MEMBER"
        pool.remove(pick)
        chosen.append({"lecturer_id": pick["id"], "role": role})
    if len(chosen) < payload.member_count:
        warnings.append(f"Chỉ tìm được {len(chosen)}/{payload.member_count} thành viên rảnh và không hướng dẫn đồ án nào "
                        "trong hội đồng; bớt đồ án hoặc đổi ngày giờ.")
    member_ids = {c["lecturer_id"] for c in chosen}
    chosen.sort(key=lambda c: ROLE_ORDER[c["role"]])

    # --- Phản biện ---
    keep_rev = {s.project_id: s.reviewer_id for s in payload.keep_reviewers}
    sessions = []
    for p, (a, b) in zip(projects, slots):
        def rev_ok(lid: int) -> bool:
            return lid in lecturers and lid != p["advisor_id"] and not is_busy(lid, a, b)

        rid = keep_rev.get(p["id"])
        if not (rid and rev_ok(rid)):
            cands = sorted(
                (lec for lid, lec in lecturers.items() if rev_ok(lid)),
                key=lambda lec: (lec["department_id"] != p["department_id"], lec["id"] in member_ids,
                                 review_load.get(lec["id"], 0), load.get(lec["id"], 0), lec["full_name"]),
            )
            rid = cands[0]["id"] if cands else None
        if rid is None:
            warnings.append(f'Không tìm được GV phản biện rảnh cho đồ án "{p["topic_title"]}"')
        else:
            review_load[rid] = review_load.get(rid, 0) + 1
        sessions.append({"project_id": p["id"], "reviewer_id": rid,
                         "reviewer_name": lecturers[rid]["full_name"] if rid else None, "start_at": a, "end_at": b})

    return {
        "members": [{**c, "full_name": lecturers[c["lecturer_id"]]["full_name"], "role_label": ROLE_LABEL[c["role"]]} for c in chosen],
        "sessions": sessions,
        "warnings": warnings,
    }


@councils_router.get("/{council_id}", summary="Chi tiết hội đồng")
def get_council(council_id: int, user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    _require_view(db, council_id, user)
    return _council_detail(db, council_id, user)


@councils_router.post("", status_code=status.HTTP_201_CREATED, summary="Giáo vụ tạo hội đồng (Nháp)")
def create_council(
    payload: CouncilSaveRequest,
    user: dict = Depends(require_roles("ACADEMIC_STAFF")),
    db: Session = Depends(get_db),
):
    period = _period(db)
    require_writable_semester(db, period_id=period["id"])
    data = _payload_dict(payload)
    _lock_resources(db, data)
    schedule = _validate(db, period, data, None)
    with _writing(db):
        db.execute(
            text("""
                INSERT INTO defense_councils (period_id, code, name, room_id, start_at, end_at, status, created_by)
                VALUES (:pid, :code, :name, :room, :start, :end, 'DRAFT', :uid)
            """),
            {"pid": period["id"], "code": data["code"], "name": data["name"], "room": data["room_id"],
             "start": data["start_at"], "end": data["end_at"], "uid": user["id"]},
        )
        council_id = db.execute(
            text("SELECT id FROM defense_councils WHERE period_id = :pid AND code = :code"),
            {"pid": period["id"], "code": data["code"]},
        ).scalar()
        _write_children(db, council_id, data, schedule)
        _notify_faculty_heads(db, council_id, data["code"], "lập")
    return _council_detail(db, council_id, user)


@councils_router.put("/{council_id}", summary="Giáo vụ sửa hội đồng (chỉ khi Nháp)")
def update_council(
    council_id: int,
    payload: CouncilSaveRequest,
    user: dict = Depends(require_roles("ACADEMIC_STAFF")),
    db: Session = Depends(get_db),
):
    c = _council_row(db, council_id, lock=True)
    require_writable_semester(db, period_id=c["period_id"])
    period = _period(db)
    if c["period_id"] != period["id"]:
        raise _http(status.HTTP_400_BAD_REQUEST, "Hội đồng không thuộc đợt hiện tại")
    if c["status"] != "DRAFT":
        raise _http(status.HTTP_409_CONFLICT, f"Hội đồng đang ở trạng thái {STATUS_LABEL[c['status']]}, chỉ sửa được khi Nháp")
    data = _payload_dict(payload)
    _lock_resources(db, data)
    if _council_row(db, council_id, lock=True)["status"] != "DRAFT":   # kiểm tra lại sau khi có khóa
        raise _http(status.HTTP_409_CONFLICT, "Hội đồng vừa được chốt hoặc hủy, tải lại trang")
    schedule = _validate(db, period, data, council_id)
    with _writing(db):
        # Xoá thành viên / lượt cũ trước khi đổi giờ để trigger đổi giờ không xét người sắp bị bỏ
        db.execute(text("DELETE FROM defense_sessions WHERE council_id = :id"), {"id": council_id})
        db.execute(text("DELETE FROM council_members WHERE council_id = :id"), {"id": council_id})
        db.execute(
            text("""
                UPDATE defense_councils SET code = :code, name = :name, room_id = :room,
                       start_at = :start, end_at = :end, updated_at = :now
                WHERE id = :id
            """),
            {"code": data["code"], "name": data["name"], "room": data["room_id"], "start": data["start_at"],
             "end": data["end_at"], "now": _now(), "id": council_id},
        )
        _write_children(db, council_id, data, schedule)
        _notify_faculty_heads(db, council_id, data["code"], "sửa")
    return _council_detail(db, council_id, user)


@councils_router.post("/{council_id}/approve", summary="Chủ nhiệm khoa (của khoa hội đồng) chốt lịch hội đồng (R9)")
def approve_council(
    council_id: int,
    user: dict = Depends(require_roles(FACULTY_HEAD)),
    db: Session = Depends(get_db),
):
    c = _council_row(db, council_id, lock=True)
    if c["status"] != "DRAFT":
        raise _http(status.HTTP_409_CONFLICT, f"Hội đồng đang ở trạng thái {STATUS_LABEL[c['status']]}, không chốt được")
    data = _stored_dict(db, c)
    if not data["sessions"]:
        raise _http(status.HTTP_400_BAD_REQUEST, "Hội đồng chưa có đồ án nào")
    _require_head_of(db, council_id, user)
    require_writable_semester(db, period_id=c["period_id"])
    period = _period(db)
    _lock_resources(db, data)
    if _council_row(db, council_id, lock=True)["status"] != "DRAFT":   # người khác vừa chốt / giáo vụ vừa hủy
        raise _http(status.HTTP_409_CONFLICT, "Hội đồng vừa được chốt hoặc hủy, tải lại trang")
    _validate(db, period, data, council_id)   # dữ liệu có thể đã thay đổi từ lúc lưu nháp
    now = _now()
    with _writing(db):
        db.execute(
            text("UPDATE defense_councils SET status = 'APPROVED', approved_by = :uid, approved_at = :now, updated_at = :now WHERE id = :id"),
            {"uid": user["id"], "now": now, "id": council_id},
        )
        _notify_council(db, c, "DEFENSE_SCHEDULED", "Lịch bảo vệ chính thức",
                        f"Hội đồng {c['code']} đã được chốt: {_when(c)}. Xem chi tiết ở trang Lịch bảo vệ.")
    return _council_detail(db, council_id, user)


@councils_router.post("/{council_id}/reopen", summary="Chủ nhiệm khoa mở lại hội đồng đã chốt về Nháp (R10)")
def reopen_council(
    council_id: int,
    user: dict = Depends(require_roles(FACULTY_HEAD)),
    db: Session = Depends(get_db),
):
    c = _council_row(db, council_id, lock=True)
    if c["status"] != "APPROVED":
        raise _http(status.HTTP_409_CONFLICT, "Chỉ mở lại được hội đồng đã chốt")
    _require_head_of(db, council_id, user)
    require_writable_semester(db, period_id=c["period_id"])
    if _has_grades(db, council_id):
        raise _http(status.HTTP_409_CONFLICT, "Đã có người chấm điểm trong hội đồng này, không mở lại được")
    with _writing(db):
        db.execute(
            text("UPDATE defense_councils SET status = 'DRAFT', approved_by = NULL, approved_at = NULL, updated_at = :now WHERE id = :id"),
            {"now": _now(), "id": council_id},
        )
        _notify_council(db, c, "DEFENSE_CHANGED", "Lịch bảo vệ đang được điều chỉnh",
                        f"Hội đồng {c['code']} được mở lại để điều chỉnh. Lịch cũ ({_when(c)}) tạm thời chưa chính thức.")
    return _council_detail(db, council_id, user)


@councils_router.post("/{council_id}/cancel", summary="Giáo vụ hủy hội đồng (R10)")
def cancel_council(
    council_id: int,
    user: dict = Depends(require_roles("ACADEMIC_STAFF")),
    db: Session = Depends(get_db),
):
    c = _council_row(db, council_id, lock=True)
    require_writable_semester(db, period_id=c["period_id"])
    if c["status"] not in ("DRAFT", "APPROVED"):
        raise _http(status.HTTP_409_CONFLICT, f"Hội đồng đang ở trạng thái {STATUS_LABEL[c['status']]}, không hủy được")
    if _has_grades(db, council_id):
        raise _http(status.HTTP_409_CONFLICT, "Đã có người chấm điểm trong hội đồng này, không hủy được")
    with _writing(db):
        if c["status"] == "APPROVED":
            _notify_council(db, c, "DEFENSE_CANCELLED", "Lịch bảo vệ bị hủy",
                            f"Hội đồng {c['code']} ({_when(c)}) đã bị hủy. Giáo vụ sẽ xếp lịch mới.")
        # Đồ án trở lại "chưa có lịch" để xếp vào hội đồng khác
        db.execute(text("DELETE FROM defense_sessions WHERE council_id = :id"), {"id": council_id})
        db.execute(
            text("UPDATE defense_councils SET status = 'CANCELLED', updated_at = :now WHERE id = :id"),
            {"now": _now(), "id": council_id},
        )
    return _council_detail(db, council_id, user)


# =====================================================================
# S5.3 — Điểm: tổng hợp, chốt điểm (chủ tịch), mở khóa (Chủ nhiệm khoa)
# =====================================================================
def _rubrics(db: Session, period_id: int) -> dict[str, dict]:
    rows = db.execute(
        text("SELECT id, grader_role, weight FROM grade_rubrics WHERE period_id = :pid AND is_active = 1"),
        {"pid": period_id},
    ).mappings().all()
    return {r["grader_role"]: {"id": r["id"], "weight": float(r["weight"])} for r in rows}


def _rubric_id(db: Session, period_id: int, role: str) -> int:
    """Barem của vai trò trong đợt; chưa có thì tạo (trọng số 1 = trung bình cộng 3 đầu điểm, R18)."""
    rid = _rubrics(db, period_id).get(role)
    if rid:
        return rid["id"]
    db.execute(
        text("INSERT INTO grade_rubrics (period_id, grader_role, name, weight) VALUES (:pid, :role, :name, 1)"),
        {"pid": period_id, "role": role, "name": f"Barem {GRADE_LABEL[role]}"},
    )
    return _rubrics(db, period_id)[role]["id"]


def _council_scores(db: Session, c: dict) -> list[dict]:
    """Bảng điểm từng sinh viên của hội đồng: 3 đầu điểm + điểm đồ án (R15–R18)."""
    return period_score_rows(db, c["period_id"], [c["id"]])


def period_score_rows(db: Session, period_id: int, council_ids: list[int], *, finalized_only: bool = False) -> list[dict]:
    """Dùng chung cách tính điểm cho bảng điểm và kho lưu trữ, tải theo đợt."""
    members_by_council = _members_of(db, council_ids)
    sessions = [s for group in _sessions_of(db, council_ids).values() for s in group]
    project_ids = [s["project_id"] for s in sessions]
    grades: dict[tuple, dict] = {}
    if project_ids:
        rows = db.execute(
            text("""
                SELECT g.project_id, g.student_id, g.grader_role, g.grader_id, u.full_name AS grader_name,
                       g.total_score, g.comment, g.status, g.submitted_at
                FROM grades g JOIN users u ON u.id = g.grader_id
                WHERE g.project_id IN :ids
            """).bindparams(bindparam("ids", expanding=True)),
            {"ids": project_ids},
        ).mappings().all()
        for r in rows:
            grades[(r["project_id"], r["student_id"], r["grader_role"], r["grader_id"])] = {
                **dict(r), "total_score": _num(r["total_score"])}
    weights = {k: v["weight"] for k, v in _rubrics(db, period_id).items()}
    accepted = ("APPROVED",) if finalized_only else ("SUBMITTED", "APPROVED")

    def sheet(pid, sid, role, gid, name):
        g = grades.get((pid, sid, role, gid))
        submitted = bool(g and g["status"] in accepted)
        return {"grader_id": gid, "grader_name": name, "status": g["status"] if g else None,
                "score": g["total_score"] if submitted else None, "submitted": submitted,
                "comment": g["comment"] if submitted else None}

    out = []
    for s in sessions:
        members = members_by_council[s["council_id"]]
        council_graders = [m for m in members if m["lecturer_id"] != s["reviewer_id"]]   # R16
        for st in s["students"]:
            pid, sid = s["project_id"], st["student_id"]
            adv = sheet(pid, sid, "ADVISOR", s["advisor_id"], s["advisor_name"])
            rev = sheet(pid, sid, "REVIEWER", s["reviewer_id"], s["reviewer_name"])
            cou = [sheet(pid, sid, "COUNCIL", m["lecturer_id"], m["full_name"]) for m in council_graders]
            council_done = bool(cou) and all(x["submitted"] for x in cou)
            council_score = round(sum(x["score"] for x in cou) / len(cou), 2) if council_done else None
            parts = {"ADVISOR": adv["score"], "REVIEWER": rev["score"], "COUNCIL": council_score}
            complete = all(v is not None for v in parts.values())
            final = None
            if complete:
                w = {k: weights.get(k, 1.0) for k in GRADE_ROLES}
                final = _round1(sum(parts[k] * w[k] for k in GRADE_ROLES) / sum(w.values()))
            out.append({
                "session_id": s["id"], "order_no": s["order_no"], "project_id": pid, "topic_title": s["topic_title"],
                "student_id": sid, "student_name": st["full_name"], "student_code": st["student_code"],
                "advisor": adv, "reviewer": rev, "council": cou,
                "council_submitted": sum(1 for x in cou if x["submitted"]), "council_expected": len(cou),
                "council_score": council_score, "final_score": final, "complete": complete,
            })
    return out


@councils_router.get("/{council_id}/scores", summary="Bảng điểm của hội đồng")
def council_scores(council_id: int, user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    _require_view(db, council_id, user)
    c = _council_detail(db, council_id, user)
    rows = _council_scores(db, c) if c["status"] in ("APPROVED", "COMPLETED") else []
    complete = bool(rows) and all(r["complete"] for r in rows)
    # BUG-S5-03: còn sinh viên thiếu đầu điểm thì Chủ tịch chưa chốt được -> không hiện nút Chốt điểm
    c["can_finalize"] = c["can_finalize"] and complete
    return {
        "council": c,
        "rows": rows,
        "complete": complete,
        "missing": sum(1 for r in rows if not r["complete"]),
    }


@councils_router.post("/{council_id}/finalize", summary="Chủ tịch hội đồng chốt điểm cả hội đồng (R19)")
def finalize_council(council_id: int, user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    c = _council_row(db, council_id, lock=True)
    chair = next((m for m in _members_of(db, [council_id])[council_id] if m["role"] == "CHAIR"), None)
    if chair is None or chair["lecturer_id"] != user["id"] or "LECTURER" not in user["roles"]:
        raise _http(status.HTTP_403_FORBIDDEN, "Chỉ Chủ tịch hội đồng được chốt điểm")
    _require_writable_results(db, c)
    if c["status"] == "COMPLETED":
        raise _http(status.HTTP_409_CONFLICT, "Điểm của hội đồng này đã được chốt")
    if c["status"] != "APPROVED":
        raise _http(status.HTTP_409_CONFLICT, "Hội đồng chưa được chốt lịch, chưa chốt điểm được")
    rows = _council_scores(db, c)
    if not rows:
        raise _http(status.HTTP_400_BAD_REQUEST, "Hội đồng chưa có sinh viên nào")
    missing = [r for r in rows if not r["complete"]]
    if missing:
        names = ", ".join(r["student_name"] for r in missing[:3]) + ("…" if len(missing) > 3 else "")
        raise _http(status.HTTP_400_BAD_REQUEST, f"Còn {len(missing)} sinh viên chưa đủ 3 đầu điểm: {names}")
    now = _now()
    project_ids = _ids(r["project_id"] for r in rows)
    with _writing(db):
        db.execute(
            text("""
                UPDATE grades SET status = 'APPROVED', approved_by = :uid, approved_at = :now, updated_at = :now
                WHERE project_id IN :ids AND status = 'SUBMITTED'
            """).bindparams(bindparam("ids", expanding=True)),
            {"uid": user["id"], "now": now, "ids": project_ids},
        )
        db.execute(
            text("UPDATE thesis_projects SET status = 'DEFENDED', updated_at = :now WHERE id IN :ids")
            .bindparams(bindparam("ids", expanding=True)),
            {"now": now, "ids": project_ids},
        )
        db.execute(
            text("UPDATE defense_councils SET status = 'COMPLETED', updated_at = :now WHERE id = :id"),
            {"now": now, "id": council_id},
        )
        advisors = set()
        for r in rows:
            _notify(db, r["student_id"], "GRADE_PUBLISHED", "Đã có điểm đồ án tốt nghiệp",
                    f"Hội đồng {c['code']} đã công bố điểm đồ án tốt nghiệp. Xem chi tiết ở trang Lịch bảo vệ.",
                    "DEFENSE_COUNCIL", council_id)
            advisors.add(r["advisor"]["grader_id"])
        for uid in sorted(advisors):
            _notify(db, uid, "GRADE_PUBLISHED", "Hội đồng đã chốt điểm",
                    f"Hội đồng {c['code']} đã chốt điểm các đồ án bạn hướng dẫn.", "DEFENSE_COUNCIL", council_id)
    return council_scores(council_id, user, db)


@councils_router.post("/{council_id}/unlock", summary="Chủ nhiệm khoa mở khóa điểm đã chốt để sửa (R19)")
def unlock_council(
    council_id: int,
    user: dict = Depends(require_roles(FACULTY_HEAD)),
    db: Session = Depends(get_db),
):
    c = _council_row(db, council_id, lock=True)
    if c["status"] != "COMPLETED":
        raise _http(status.HTTP_409_CONFLICT, "Hội đồng chưa chốt điểm")
    _require_head_of(db, council_id, user)
    _require_writable_results(db, c)
    now = _now()
    sessions = _sessions_of(db, [council_id])[council_id]
    project_ids = [s["project_id"] for s in sessions]
    student_ids = sorted({student["student_id"] for s in sessions for student in s["students"]})
    with _writing(db):
        if project_ids:
            db.execute(
                text("""
                    UPDATE grades SET status = 'SUBMITTED', approved_by = NULL, approved_at = NULL, updated_at = :now
                    WHERE project_id IN :ids AND status = 'APPROVED'
                """).bindparams(bindparam("ids", expanding=True)),
                {"now": now, "ids": project_ids},
            )
            db.execute(
                text("UPDATE thesis_projects SET status = 'ELIGIBLE_FOR_DEFENSE', updated_at = :now WHERE id IN :ids AND status = 'DEFENDED'")
                .bindparams(bindparam("ids", expanding=True)),
                {"now": now, "ids": project_ids},
            )
        db.execute(
            text("UPDATE defense_councils SET status = 'APPROVED', updated_at = :now WHERE id = :id"),
            {"now": now, "id": council_id},
        )
        NotificationRepository(db).retire_grade_publications(council_id, student_ids)
        for student_id in student_ids:
            _notify(db, student_id, "GRADE_UNLOCKED", "Điểm đồ án đang được điều chỉnh",
                    f"Hội đồng {c['code']} đã mở khóa điểm. Bạn sẽ nhận được thông báo khi có kết quả mới.",
                    "DEFENSE_COUNCIL", council_id)
        chair = next((m for m in _members_of(db, [council_id])[council_id] if m["role"] == "CHAIR"), None)
        if chair:
            _notify(db, chair["lecturer_id"], "GRADE_UNLOCKED", "Điểm hội đồng được mở khóa",
                    f"{user['full_name']} đã mở khóa điểm hội đồng {c['code']} để điều chỉnh. Chốt lại sau khi sửa.",
                    "DEFENSE_COUNCIL", council_id)
    return council_scores(council_id, user, db)


# =====================================================================
# S5.2 — Lịch bảo vệ của tôi (sinh viên, giảng viên)
# =====================================================================
def _published_councils(db: Session, period_id: int, council_ids: list[int]) -> dict[int, dict]:
    if not council_ids:
        return {}
    rows = db.execute(
        text(COUNCIL_SELECT + " WHERE c.id IN :ids AND c.period_id = :pid AND c.status IN ('APPROVED','COMPLETED')")
        .bindparams(bindparam("ids", expanding=True)),
        {"ids": council_ids, "pid": period_id},
    ).mappings().all()
    return {r["id"]: dict(r) for r in rows}


def _session_view(c: dict, members: list[dict], s: dict) -> dict:
    return {
        "council": {k: c[k] for k in ("id", "code", "name", "room_code", "room_name", "start_at", "end_at", "status")}
        | {"status_label": STATUS_LABEL[c["status"]]},
        "members": [{k: m[k] for k in ("lecturer_id", "full_name", "academic_title", "role", "role_label")} for m in members],
        "session": {k: s[k] for k in ("id", "order_no", "start_at", "end_at")},
        "project": {"id": s["project_id"], "topic_title": s["topic_title"], "department_name": s["department_name"],
                    "status": s["project_status"], "students": s["students"]},
        "advisor": {"id": s["advisor_id"], "full_name": s["advisor_name"]},
        "reviewer": {"id": s["reviewer_id"], "full_name": s["reviewer_name"]},
    }


@defense_router.get("/me", summary="Lịch bảo vệ của tôi (R12, R13)")
def my_defense(
    as_role: str | None = Query(None, description="STUDENT hoặc LECTURER (người nhiều vai trò)"),
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    roles = set(user["roles"])
    role = as_role if as_role in roles else ("STUDENT" if "STUDENT" in roles else "LECTURER" if "LECTURER" in roles else None)
    if role not in ("STUDENT", "LECTURER"):
        raise _http(status.HTTP_403_FORBIDDEN, "Trang dành cho sinh viên và giảng viên")
    period = _period(db)

    if role == "STUDENT":
        row = db.execute(
            text("""
                SELECT s.council_id FROM thesis_project_members m
                JOIN defense_sessions s ON s.project_id = m.project_id
                WHERE m.student_id = :uid AND m.period_id = :pid
            """),
            {"uid": user["id"], "pid": period["id"]},
        ).first()
        councils = _published_councils(db, period["id"], [row[0]] if row else [])
        if not councils:
            return {"role": role, "period": period, "item": None}
        c = next(iter(councils.values()))
        members = _members_of(db, [c["id"]])[c["id"]]
        s = next(x for x in _sessions_of(db, [c["id"]])[c["id"]] if any(st["student_id"] == user["id"] for st in x["students"]))
        item = _session_view(c, members, s)
        item["result"] = None
        if c["status"] == "COMPLETED":   # R19: sinh viên chỉ thấy điểm sau khi chủ tịch chốt
            mine = next((r for r in _council_scores(db, c) if r["student_id"] == user["id"]), None)
            if mine:
                item["result"] = {
                    "advisor_score": mine["advisor"]["score"], "reviewer_score": mine["reviewer"]["score"],
                    "council_score": mine["council_score"], "final_score": mine["final_score"],
                    "advisor_comment": mine["advisor"]["comment"], "reviewer_comment": mine["reviewer"]["comment"],
                }
        return {"role": role, "period": period, "item": item}

    # Giảng viên: hội đồng mình ngồi + lượt mình phản biện + đồ án mình hướng dẫn
    ids = db.execute(
        text("""
            SELECT council_id FROM council_members WHERE lecturer_id = :uid
            UNION
            SELECT s.council_id FROM defense_sessions s JOIN thesis_projects p ON p.id = s.project_id
            WHERE s.reviewer_id = :uid OR p.advisor_id = :uid
        """),
        {"uid": user["id"]},
    ).scalars().all()
    councils = _published_councils(db, period["id"], list(ids))
    members = _members_of(db, list(councils))
    sessions = _sessions_of(db, list(councils))
    items = []
    for cid, c in sorted(councils.items(), key=lambda kv: (str(kv[1]["start_at"]), kv[1]["code"])):
        my_member = next((m for m in members[cid] if m["lecturer_id"] == user["id"]), None)
        rows = []
        for s in sessions[cid]:
            my = []
            if s["advisor_id"] == user["id"]:
                my.append("ADVISOR")
            if s["reviewer_id"] == user["id"]:
                my.append("REVIEWER")
            if my_member and s["reviewer_id"] != user["id"]:
                my.append("COUNCIL")
            rows.append({**_session_view(c, members[cid], s)["session"],
                         "project": _session_view(c, members[cid], s)["project"],
                         "advisor": {"id": s["advisor_id"], "full_name": s["advisor_name"]},
                         "reviewer": {"id": s["reviewer_id"], "full_name": s["reviewer_name"]},
                         "my_roles": my})
        items.append({
            "council": {k: c[k] for k in ("id", "code", "name", "room_code", "room_name", "start_at", "end_at", "status")}
            | {"status_label": STATUS_LABEL[c["status"]]},
            "members": [{k: m[k] for k in ("lecturer_id", "full_name", "academic_title", "role", "role_label")} for m in members[cid]],
            "my_member_role": my_member["role"] if my_member else None,
            "is_chair": bool(my_member and my_member["role"] == "CHAIR"),
            "sessions": [r for r in rows if r["my_roles"]] if not my_member else rows,
        })
    return {"role": role, "period": period, "items": items}


# =====================================================================
# S5.3 — Chấm điểm (GVHD, GV phản biện, thành viên hội đồng)
# =====================================================================
def _grading_items(db: Session, user_id: int, period_id: int) -> list[dict]:
    """Mọi phiếu điểm người này phải chấm ở các hội đồng đã chốt / đã chốt điểm (R15, R16)."""
    ids = db.execute(
        text("""
            SELECT council_id FROM council_members WHERE lecturer_id = :uid
            UNION
            SELECT s.council_id FROM defense_sessions s JOIN thesis_projects p ON p.id = s.project_id
            WHERE s.reviewer_id = :uid OR p.advisor_id = :uid
        """),
        {"uid": user_id},
    ).scalars().all()
    councils = _published_councils(db, period_id, list(ids))
    members = _members_of(db, list(councils))
    sessions = _sessions_of(db, list(councils))
    project_ids = [s["project_id"] for cid in councils for s in sessions[cid]]
    mine: dict[tuple, dict] = {}
    if project_ids:
        rows = db.execute(
            text("""
                SELECT project_id, student_id, grader_role, total_score, comment, status, submitted_at, updated_at
                FROM grades WHERE grader_id = :uid AND project_id IN :ids
            """).bindparams(bindparam("ids", expanding=True)),
            {"uid": user_id, "ids": project_ids},
        ).mappings().all()
        mine = {(r["project_id"], r["student_id"], r["grader_role"]): dict(r) for r in rows}

    items = []
    for cid, c in councils.items():
        in_council = any(m["lecturer_id"] == user_id for m in members[cid])
        for s in sessions[cid]:
            roles = []
            if s["advisor_id"] == user_id:
                roles.append("ADVISOR")
            if s["reviewer_id"] == user_id:
                roles.append("REVIEWER")
            if in_council and s["reviewer_id"] != user_id:
                roles.append("COUNCIL")
            for role in roles:
                for st in s["students"]:
                    g = mine.get((s["project_id"], st["student_id"], role))
                    items.append({
                        "council": {"id": cid, "code": c["code"], "name": c["name"], "status": c["status"],
                                    "status_label": STATUS_LABEL[c["status"]], "period_id": c["period_id"]},
                        "session": {"id": s["id"], "order_no": s["order_no"], "start_at": s["start_at"], "end_at": s["end_at"]},
                        "project": {"id": s["project_id"], "topic_title": s["topic_title"]},
                        "student": {"id": st["student_id"], "full_name": st["full_name"], "student_code": st["student_code"]},
                        "role": role,
                        "score": _num(g["total_score"]) if g else None,
                        "comment": g["comment"] if g else None,
                        "status": g["status"] if g else None,
                        "locked": c["status"] == "COMPLETED",
                    })
    items.sort(key=lambda x: (str(x["session"]["start_at"]), x["council"]["code"], x["session"]["order_no"],
                              GRADE_ROLES.index(x["role"]), x["student"]["student_code"]))
    return items


@grading_router.get("", summary="Danh sách phiếu điểm tôi cần chấm")
def my_grading(user: dict = Depends(require_roles("LECTURER")), db: Session = Depends(get_db)):
    period = _period(db)
    items = _grading_items(db, user["id"], period["id"])
    chair_of = db.execute(
        text("""
            SELECT c.id FROM council_members cm JOIN defense_councils c ON c.id = cm.council_id
            WHERE cm.lecturer_id = :uid AND cm.role = 'CHAIR' AND c.period_id = :pid AND c.status IN ('APPROVED','COMPLETED')
            ORDER BY c.start_at
        """),
        {"uid": user["id"], "pid": period["id"]},
    ).scalars().all()
    return {"period": period, "items": items, "chair_council_ids": list(chair_of)}


@grading_router.put("", summary="Lưu nháp / gửi một phiếu điểm (R14)")
def save_grade(payload: GradeSaveRequest, user: dict = Depends(require_roles("LECTURER")), db: Session = Depends(get_db)):
    project_period = db.execute(
        text("SELECT period_id FROM thesis_projects WHERE id = :id"), {"id": payload.project_id}
    ).scalar()
    if project_period is None:
        raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy đồ án")
    item = next(
        (x for x in _grading_items(db, user["id"], project_period)
         if x["project"]["id"] == payload.project_id and x["student"]["id"] == payload.student_id and x["role"] == payload.role),
        None,
    )
    if item is None:
        raise _http(status.HTTP_403_FORBIDDEN, f"Bạn không chấm {GRADE_LABEL[payload.role]} cho sinh viên này")
    council = _council_row(db, item["council"]["id"], lock=True)
    require_writable_semester(db, period_id=council["period_id"])
    period = _period(db)
    if project_period != period["id"]:
        raise _http(status.HTTP_403_FORBIDDEN, "Đồ án không thuộc đợt hiện tại")
    if council["status"] == "COMPLETED":
        raise _http(status.HTTP_409_CONFLICT, "Điểm của hội đồng đã được chốt, không sửa được")
    if council["status"] != "APPROVED":
        raise _http(status.HTTP_409_CONFLICT, "Hội đồng không còn ở trạng thái đã chốt lịch")
    now = _now()
    new_status = "SUBMITTED" if payload.submit else "DRAFT"
    with _writing(db):
        rubric_id = _rubric_id(db, period["id"], payload.role)
        existing = db.execute(
            text("""
                SELECT id FROM grades
                WHERE project_id = :pid AND student_id = :sid AND grader_role = :role AND grader_id = :uid
            """),
            {"pid": payload.project_id, "sid": payload.student_id, "role": payload.role, "uid": user["id"]},
        ).scalar()
        params = {"score": payload.score, "comment": payload.comment, "status": new_status,
                  "submitted": now if payload.submit else None, "now": now}
        if existing:
            db.execute(
                text("""
                    UPDATE grades SET total_score = :score, comment = :comment, status = :status,
                           submitted_at = :submitted, updated_at = :now
                    WHERE id = :id
                """),
                {**params, "id": existing},
            )
        else:
            db.execute(
                text("""
                    INSERT INTO grades (project_id, student_id, rubric_id, grader_role, grader_id, total_score,
                                        comment, status, submitted_at, created_at, updated_at)
                    VALUES (:pid, :sid, :rubric, :role, :uid, :score, :comment, :status, :submitted, :now, :now)
                """),
                {**params, "pid": payload.project_id, "sid": payload.student_id, "rubric": rubric_id,
                 "role": payload.role, "uid": user["id"]},
            )
    return next(
        x for x in _grading_items(db, user["id"], period["id"])
        if x["project"]["id"] == payload.project_id and x["student"]["id"] == payload.student_id and x["role"] == payload.role
    )
