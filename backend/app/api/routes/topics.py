"""
Sprint 3 — Quản lý danh sách đề tài theo học kỳ.

S3.1  Giảng viên đề xuất đề tài, Chủ nhiệm bộ môn duyệt      (/api/topics...)
S3.2  Sinh viên xem đề tài và đăng ký nguyện vọng 1-2-3        (/api/topics, /api/registrations/me)
S3.3  Giảng viên xét duyệt nguyện vọng                          (/api/registrations/incoming, .../decision)

Mọi thao tác làm việc trên đợt đồ án của học kỳ hiện tại. Quy tắc thời gian:
- Tạo đề tài, sửa đề tài đang chờ duyệt: trong mốc TOPIC_PROPOSAL.
- Sửa đề tài bị yêu cầu chỉnh sửa: trong mốc đề xuất, hoặc trước khi hết mốc đăng ký.
- Sinh viên lưu / huỷ nguyện vọng: trong mốc TOPIC_REGISTRATION.
- Chủ nhiệm bộ môn duyệt đề tài, giảng viên duyệt nguyện vọng: không khoá theo mốc.

Quy tắc "NV trên xét trước" (phương án B): giảng viên chỉ NHẬN được nguyện vọng thứ k của sinh viên khi
các nguyện vọng 1..k-1 của sinh viên đó không còn chờ (đã bị từ chối / đã huỷ). Từ chối thì luôn được.
Hết mốc đăng ký thì bỏ quy tắc này, để giảng viên chậm xét không giữ sinh viên mãi.

Phân công (/api/assignments, PB-09): sau khi hết mốc đăng ký, Chủ nhiệm bộ môn xếp sinh viên (toàn trường)
chưa có đề tài vào một đề tài còn chỗ CỦA BỘ MÔN MÌNH. Không cần giảng viên đồng ý; giảng viên được thông báo.
Giáo vụ xem danh sách để theo dõi.
"""
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import bindparam, text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_roles
from app.db.session import get_db
from app.schemas.topic import (
    AssignmentOverviewOut,
    AssignmentRequest,
    IncomingOut,
    MyRegistrationsOut,
    RegistrationDecisionRequest,
    RegistrationSaveRequest,
    TopicItemOut,
    TopicListOut,
    TopicReviewRequest,
    TopicSaveRequest,
)

topics_router = APIRouter(prefix="/topics", tags=["Đề tài"])
registrations_router = APIRouter(prefix="/registrations", tags=["Đăng ký đề tài"])
assignments_router = APIRouter(prefix="/assignments", tags=["Phân công đề tài"])

EDITABLE_BY_LECTURER = ("PENDING_APPROVAL", "REVISION_REQUESTED")
DELETABLE_BY_LECTURER = ("PENDING_APPROVAL", "REVISION_REQUESTED", "REJECTED")
REVIEW_LABELS = {
    "APPROVED": "được duyệt",
    "REJECTED": "bị từ chối",
    "REVISION_REQUESTED": "cần chỉnh sửa",
}
FULL_NOTE = "Đề tài đã đủ số lượng sinh viên"
AUTO_CANCEL_NOTE = "Tự huỷ: bạn đã được nhận vào đề tài khác"
SELF_CANCEL_NOTE = "Sinh viên tự huỷ"


# =====================================================================
# Tiện ích
# =====================================================================
def _now() -> datetime:
    return datetime.now().replace(microsecond=0)


def _dt(value) -> datetime | None:
    if value is None or isinstance(value, datetime):
        return value
    return datetime.fromisoformat(str(value))


def _fmt(value: datetime) -> str:
    return value.strftime("%d/%m/%Y %H:%M")


def _http(code: int, detail: str) -> HTTPException:
    return HTTPException(status_code=code, detail=detail)


def _lock(db: Session) -> str:
    """Khoá dòng khi chạy MySQL (SQLite trong unit test không hỗ trợ FOR UPDATE)."""
    return " FOR UPDATE" if db.get_bind().dialect.name == "mysql" else ""


@contextmanager
def _writing(db: Session) -> Iterator[None]:
    """
    Bọc phần ghi dữ liệu: thành công thì commit; lỗi ràng buộc / trigger của MySQL
    (trigger chạy ngay lúc INSERT/UPDATE, không đợi commit) đổi thành 409 có thông báo dễ hiểu.
    """
    try:
        yield
        db.commit()
    except DBAPIError as err:
        db.rollback()
        args = getattr(err.orig, "args", ())
        message = args[1] if len(args) > 1 and isinstance(args[1], str) else None
        # Thông báo từ SIGNAL của trigger thì giữ; lỗi trùng khoá / khoá ngoại thì dùng câu chung
        if message and ("Duplicate" in message or "foreign key" in message.lower()):
            message = None
        raise _http(status.HTTP_409_CONFLICT, message or "Dữ liệu vừa thay đổi, tải lại trang và thử lại") from err


def _notify(db: Session, user_id: int, type_: str, title: str, body: str, ref_type: str, ref_id: int) -> None:
    db.execute(
        text("""
            INSERT INTO notifications (user_id, type, title, body, ref_type, ref_id, is_read)
            VALUES (:user_id, :type, :title, :body, :ref_type, :ref_id, 0)
        """),
        {"user_id": user_id, "type": type_, "title": title[:200], "body": body[:1000], "ref_type": ref_type, "ref_id": ref_id},
    )


# ---------- Đợt đồ án hiện tại & mốc thời gian ----------
def _window(milestones: list[dict], type_: str, now: datetime) -> dict | None:
    m = next((x for x in milestones if x["type"] == type_), None)
    if m is None:
        return None
    start, end = _dt(m["start_at"]), _dt(m["end_at"])
    state = "upcoming" if now < start else ("closed" if now > end else "open")
    return {"type": type_, "name": m["name"], "start_at": start, "end_at": end, "state": state}


def _current_period(db: Session) -> dict:
    """Đợt đồ án (đầu tiên) của học kỳ hiện tại, kèm mốc đề xuất và mốc đăng ký."""
    row = db.execute(text("""
        SELECT p.id, p.name, s.name AS semester_name
        FROM thesis_periods p JOIN semesters s ON s.id = p.semester_id
        WHERE s.is_current = 1
        ORDER BY p.id LIMIT 1
    """)).mappings().first()
    if row is None:
        raise _http(status.HTTP_404_NOT_FOUND, "Học kỳ hiện tại chưa có đợt đồ án. Liên hệ giáo vụ khoa.")
    milestones = db.execute(
        text("SELECT type, name, start_at, end_at FROM period_milestones WHERE period_id = :id"),
        {"id": row["id"]},
    ).mappings().all()
    now = _now()
    return {
        **dict(row),
        "proposal": _window(milestones, "TOPIC_PROPOSAL", now),
        "registration": _window(milestones, "TOPIC_REGISTRATION", now),
    }


def _window_text(window: dict | None, label: str) -> str:
    if window is None:
        return f"Đợt đồ án chưa đặt mốc {label}"
    return f"{label.capitalize()} mở từ {_fmt(window['start_at'])} đến {_fmt(window['end_at'])}"


def _require_open(window: dict | None, label: str) -> None:
    if window is None or window["state"] != "open":
        raise _http(status.HTTP_400_BAD_REQUEST, f"Ngoài thời gian {label}. {_window_text(window, label)}.")


# ---------- Hồ sơ ----------
def _lecturer_department(db: Session, user_id: int) -> int:
    dept = db.execute(
        text("SELECT department_id FROM lecturer_profiles WHERE user_id = :id"), {"id": user_id}
    ).scalar()
    if dept is None:
        raise _http(status.HTTP_403_FORBIDDEN, "Tài khoản chưa có hồ sơ giảng viên. Liên hệ quản trị hệ thống.")
    return int(dept)


def _require_student_profile(db: Session, user_id: int) -> None:
    if db.execute(text("SELECT 1 FROM student_profiles WHERE user_id = :id"), {"id": user_id}).first() is None:
        raise _http(status.HTTP_403_FORBIDDEN, "Tài khoản chưa có hồ sơ sinh viên. Liên hệ quản trị hệ thống.")


# ---------- Đọc đề tài ----------
TOPIC_SELECT = """
    SELECT t.id, t.period_id, t.title, t.description, t.required_skills, t.max_students, t.status,
           t.department_id, d.name AS department_name, t.created_at, t.updated_at,
           t.theme_id, th.name AS theme_name,
           t.lecturer_id, u.full_name AS lecturer_name, u.email AS lecturer_email,
           lp.academic_title, lp.expertise,
           (SELECT COUNT(*) FROM topic_registrations r WHERE r.topic_id = t.id AND r.status = 'APPROVED') AS approved_count,
           (SELECT COUNT(*) FROM topic_registrations r WHERE r.topic_id = t.id AND r.status = 'PENDING') AS pending_count
    FROM topics t
    JOIN departments d ON d.id = t.department_id
    LEFT JOIN topic_themes th ON th.id = t.theme_id
    JOIN users u ON u.id = t.lecturer_id
    LEFT JOIN lecturer_profiles lp ON lp.user_id = t.lecturer_id
"""


def _topic_dict(row) -> dict:
    approved = int(row["approved_count"] or 0)
    return {
        "id": row["id"],
        "period_id": row["period_id"],
        "title": row["title"],
        "description": row["description"],
        "required_skills": row["required_skills"],
        "max_students": int(row["max_students"]),
        "status": row["status"],
        "department_id": row["department_id"],
        "department_name": row["department_name"],
        "theme_id": row["theme_id"],
        "theme_name": row["theme_name"],
        "lecturer": {
            "id": row["lecturer_id"],
            "full_name": row["lecturer_name"],
            "email": row["lecturer_email"],
            "academic_title": row["academic_title"],
            "expertise": row["expertise"],
        },
        "approved_count": approved,
        "pending_count": int(row["pending_count"] or 0),
        "slots_left": max(0, int(row["max_students"]) - approved),
        "is_full": approved >= int(row["max_students"]),
        "created_at": _dt(row["created_at"]),
        "updated_at": _dt(row["updated_at"]),
        "reviews": [],
        "students": [],
        "my_registration": None,
    }


def _fetch_topics(db: Session, where: str, params: dict) -> list[dict]:
    stmt = text(f"{TOPIC_SELECT} WHERE {where} ORDER BY u.full_name, t.title")
    lists = [k for k, v in params.items() if isinstance(v, (list, tuple))]
    if lists:
        stmt = stmt.bindparams(*(bindparam(k, expanding=True) for k in lists))
    return [_topic_dict(r) for r in db.execute(stmt, params).mappings().all()]


def _attach_reviews(db: Session, topics: list[dict]) -> None:
    if not topics:
        return
    by_id = {t["id"]: t for t in topics}
    rows = db.execute(
        text("""
            SELECT r.id, r.topic_id, r.decision, r.note, r.created_at, u.full_name AS reviewer_name
            FROM topic_reviews r JOIN users u ON u.id = r.reviewer_id
            WHERE r.topic_id IN :ids
            ORDER BY r.created_at DESC, r.id DESC
        """).bindparams(bindparam("ids", expanding=True)),
        {"ids": list(by_id)},
    ).mappings().all()
    for r in rows:
        by_id[r["topic_id"]]["reviews"].append({
            "id": r["id"], "decision": r["decision"], "note": r["note"],
            "reviewer_name": r["reviewer_name"], "created_at": _dt(r["created_at"]),
        })


def _attach_students(db: Session, topics: list[dict]) -> None:
    if not topics:
        return
    by_id = {t["id"]: t for t in topics}
    rows = db.execute(
        text("""
            SELECT r.topic_id, u.full_name
            FROM topic_registrations r JOIN users u ON u.id = r.student_id
            WHERE r.status = 'APPROVED' AND r.topic_id IN :ids
            ORDER BY u.full_name
        """).bindparams(bindparam("ids", expanding=True)),
        {"ids": list(by_id)},
    ).mappings().all()
    for r in rows:
        by_id[r["topic_id"]]["students"].append(r["full_name"])


def _get_topic(db: Session, topic_id: int) -> dict:
    rows = _fetch_topics(db, "t.id = :id", {"id": topic_id})
    if not rows:
        raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy đề tài")
    return rows[0]


def _period_out(period: dict) -> dict:
    return {k: period[k] for k in ("id", "name", "semester_name", "proposal", "registration")}


# =====================================================================
# S3.1 + S3.2 — Đề tài
# =====================================================================
@topics_router.get("", response_model=TopicListOut, summary="Danh sách đề tài đã duyệt của đợt hiện tại")
def list_catalog(user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    """Mọi vai trò xem được. Với sinh viên, mỗi đề tài kèm `my_registration` nếu đã đăng ký."""
    period = _current_period(db)
    topics = _fetch_topics(db, "t.period_id = :pid AND t.status = 'APPROVED'", {"pid": period["id"]})
    if "STUDENT" in user["roles"] and topics:
        mine = db.execute(
            text("""
                SELECT r.id, r.topic_id, r.preference_rank, r.status
                FROM topic_registrations r JOIN topics t ON t.id = r.topic_id
                WHERE r.student_id = :sid AND t.period_id = :pid AND r.status IN ('PENDING', 'APPROVED')
            """),
            {"sid": user["id"], "pid": period["id"]},
        ).mappings().all()
        by_topic = {r["topic_id"]: r for r in mine}
        for t in topics:
            r = by_topic.get(t["id"])
            if r:
                t["my_registration"] = {"id": r["id"], "preference_rank": r["preference_rank"], "status": r["status"]}
    return {"period": _period_out(period), "topics": topics}


@topics_router.get("/mine", response_model=TopicListOut, summary="Đề tài của giảng viên đang đăng nhập")
def list_my_topics(user: dict = Depends(require_roles("LECTURER")), db: Session = Depends(get_db)):
    period = _current_period(db)
    topics = _fetch_topics(db, "t.period_id = :pid AND t.lecturer_id = :lid", {"pid": period["id"], "lid": user["id"]})
    _attach_reviews(db, topics)
    _attach_students(db, topics)
    return {"period": _period_out(period), "topics": topics}


@topics_router.get("/review", response_model=TopicListOut, summary="Đề tài thuộc bộ môn của Chủ nhiệm bộ môn")
def list_department_topics(user: dict = Depends(require_roles("HEAD_OF_DEPT")), db: Session = Depends(get_db)):
    """Mọi trạng thái, kèm lịch sử duyệt và thống kê sinh viên của bộ môn đã có đề tài."""
    period = _current_period(db)
    dept = _lecturer_department(db, user["id"])
    topics = _fetch_topics(db, "t.period_id = :pid AND t.department_id = :dept", {"pid": period["id"], "dept": dept})
    _attach_reviews(db, topics)
    _attach_students(db, topics)
    # Thống kê theo CHỖ trong đề tài của bộ môn (không theo "sinh viên của khoa": nhiều chương trình như
    # IT-E6, IT-E10, Việt–Pháp không gắn rõ với một khoa) + số sinh viên toàn trường chưa có đề tài.
    approved_topics = [t for t in topics if t["status"] == "APPROVED"]
    dept_name = db.execute(text("SELECT name FROM departments WHERE id = :id"), {"id": dept}).scalar()
    stats = [{
        "department_id": dept,
        "department_name": dept_name,
        "seats_total": sum(t["max_students"] for t in approved_topics),
        "seats_taken": sum(t["approved_count"] for t in approved_topics),
        "students_unassigned": _count_unassigned(db, period["id"]),
    }]
    return {"period": _period_out(period), "topics": topics, "stats": stats}


UNASSIGNED_WHERE = """
    u.status = 'ACTIVE'
    AND NOT EXISTS (SELECT 1 FROM thesis_project_members m WHERE m.student_id = sp.user_id AND m.period_id = :pid)
"""


def _count_unassigned(db: Session, period_id: int) -> int:
    """Sinh viên (tài khoản đang hoạt động) toàn trường chưa thuộc nhóm đồ án nào trong đợt."""
    return int(db.execute(
        text(f"SELECT COUNT(*) FROM student_profiles sp JOIN users u ON u.id = sp.user_id WHERE {UNASSIGNED_WHERE}"),
        {"pid": period_id},
    ).scalar() or 0)


def _check_theme(db: Session, theme_id: int | None) -> None:
    if theme_id is None:
        return
    ok = db.execute(text("SELECT 1 FROM topic_themes WHERE id = :id AND is_active = 1"), {"id": theme_id}).first()
    if not ok:
        raise _http(status.HTTP_400_BAD_REQUEST, "Chủ đề không tồn tại hoặc đã ngưng sử dụng")


@topics_router.get("/themes", summary="Danh mục chủ đề đề tài (dùng khi đề xuất đề tài, lọc, lập hội đồng)")
def list_themes(user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.execute(text("SELECT id, code, name FROM topic_themes WHERE is_active = 1 ORDER BY sort_order, name")).mappings().all()
    return [dict(r) for r in rows]


@topics_router.post("", response_model=TopicItemOut, status_code=status.HTTP_201_CREATED, summary="Giảng viên đề xuất đề tài")
def create_topic(
    payload: TopicSaveRequest,
    user: dict = Depends(require_roles("LECTURER")),
    db: Session = Depends(get_db),
):
    period = _current_period(db)
    _require_open(period["proposal"], "đề xuất đề tài")
    dept = _lecturer_department(db, user["id"])
    _check_theme(db, payload.theme_id)
    now = _now()
    with _writing(db):
        result = db.execute(
            text("""
                INSERT INTO topics (period_id, department_id, lecturer_id, theme_id, title, description, required_skills,
                                    max_students, status, created_at, updated_at)
                VALUES (:pid, :dept, :lid, :theme, :title, :description, :skills, :max, 'PENDING_APPROVAL', :now, :now)
            """),
            {"pid": period["id"], "dept": dept, "lid": user["id"], "theme": payload.theme_id, "title": payload.title,
             "description": payload.description, "skills": payload.required_skills,
             "max": payload.max_students, "now": now},
        )
        topic_id = int(result.lastrowid)
        _notify_heads(db, dept, user, topic_id, payload.title, resubmitted=False)
    return _get_topic(db, topic_id)


def _notify_heads(db: Session, dept: int, lecturer: dict, topic_id: int, title: str, resubmitted: bool) -> None:
    heads = db.execute(
        text("""
            SELECT lp.user_id FROM lecturer_profiles lp
            JOIN user_roles ur ON ur.user_id = lp.user_id
            JOIN roles r ON r.id = ur.role_id
            WHERE lp.department_id = :dept AND r.code = 'HEAD_OF_DEPT' AND lp.user_id <> :me
        """),
        {"dept": dept, "me": lecturer["id"]},
    ).scalars().all()
    verb = "gửi lại" if resubmitted else "gửi"
    for head_id in heads:
        _notify(db, head_id, "TOPIC_SUBMITTED", "Có đề tài chờ duyệt",
                f"{lecturer['full_name']} đã {verb} đề tài \"{title}\"", "TOPIC", topic_id)


def _own_topic_for_update(db: Session, topic_id: int, user: dict) -> dict:
    row = db.execute(
        text(f"SELECT id, lecturer_id, status, department_id, period_id FROM topics WHERE id = :id{_lock(db)}"),
        {"id": topic_id},
    ).mappings().first()
    if row is None:
        raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy đề tài")
    if row["lecturer_id"] != user["id"]:
        raise _http(status.HTTP_403_FORBIDDEN, "Bạn chỉ sửa được đề tài của mình")
    return dict(row)


@topics_router.put("/{topic_id}", response_model=TopicItemOut, summary="Giảng viên sửa đề tài (gửi lại để duyệt)")
def update_topic(
    topic_id: int,
    payload: TopicSaveRequest,
    user: dict = Depends(require_roles("LECTURER")),
    db: Session = Depends(get_db),
):
    """Sửa đề tài đang chờ duyệt hoặc bị yêu cầu chỉnh sửa. Sau khi sửa, đề tài quay về Chờ duyệt."""
    topic = _own_topic_for_update(db, topic_id, user)
    if topic["status"] not in EDITABLE_BY_LECTURER:
        raise _http(status.HTTP_400_BAD_REQUEST, "Chỉ sửa được đề tài đang chờ duyệt hoặc cần chỉnh sửa")
    period = _current_period(db)
    if topic["period_id"] != period["id"]:
        raise _http(status.HTTP_400_BAD_REQUEST, "Đề tài không thuộc đợt đồ án hiện tại")
    proposal, registration = period["proposal"], period["registration"]
    proposal_open = proposal is not None and proposal["state"] == "open"
    revision_allowed = topic["status"] == "REVISION_REQUESTED" and (
        proposal_open or registration is None or registration["state"] != "closed"
    )
    if not (proposal_open or revision_allowed):
        _require_open(proposal, "đề xuất đề tài")
    _check_theme(db, payload.theme_id)

    with _writing(db):
        db.execute(
            text("""
                UPDATE topics
                SET title = :title, description = :description, required_skills = :skills, theme_id = :theme,
                    max_students = :max, status = 'PENDING_APPROVAL', updated_at = :now
                WHERE id = :id
            """),
            {"id": topic_id, "title": payload.title, "description": payload.description, "theme": payload.theme_id,
             "skills": payload.required_skills, "max": payload.max_students, "now": _now()},
        )
        # Chỉ báo CNBM khi gửi lại sau yêu cầu sửa; sửa đề tài đang chờ duyệt thì CNBM chưa xét, không báo lặp
        if topic["status"] == "REVISION_REQUESTED":
            _notify_heads(db, topic["department_id"], user, topic_id, payload.title, resubmitted=True)
    return _get_topic(db, topic_id)


@topics_router.delete("/{topic_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Giảng viên xoá đề tài chưa được duyệt")
def delete_topic(
    topic_id: int,
    user: dict = Depends(require_roles("LECTURER")),
    db: Session = Depends(get_db),
):
    topic = _own_topic_for_update(db, topic_id, user)
    if topic["status"] not in DELETABLE_BY_LECTURER:
        raise _http(status.HTTP_400_BAD_REQUEST, "Đề tài đã được duyệt, không xoá được")
    has_regs = db.execute(
        text("SELECT 1 FROM topic_registrations WHERE topic_id = :id LIMIT 1"), {"id": topic_id}
    ).first()
    if has_regs:
        raise _http(status.HTTP_400_BAD_REQUEST, "Đề tài đã có sinh viên đăng ký, không xoá được")
    with _writing(db):
        db.execute(text("DELETE FROM topic_reviews WHERE topic_id = :id"), {"id": topic_id})
        db.execute(text("DELETE FROM topics WHERE id = :id"), {"id": topic_id})


@topics_router.post("/{topic_id}/review", response_model=TopicItemOut, summary="Chủ nhiệm bộ môn duyệt đề tài")
def review_topic(
    topic_id: int,
    payload: TopicReviewRequest,
    user: dict = Depends(require_roles("HEAD_OF_DEPT")),
    db: Session = Depends(get_db),
):
    row = db.execute(
        text(f"SELECT id, title, status, department_id, lecturer_id FROM topics WHERE id = :id{_lock(db)}"),
        {"id": topic_id},
    ).mappings().first()
    if row is None:
        raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy đề tài")
    if row["department_id"] != _lecturer_department(db, user["id"]):
        raise _http(status.HTTP_403_FORBIDDEN, "Đề tài không thuộc bộ môn bạn phụ trách")
    if row["status"] != "PENDING_APPROVAL":
        raise _http(status.HTTP_409_CONFLICT, "Đề tài không còn ở trạng thái chờ duyệt")

    now = _now()
    with _writing(db):
        db.execute(
            text("""
                INSERT INTO topic_reviews (topic_id, reviewer_id, decision, note, created_at)
                VALUES (:tid, :rid, :decision, :note, :now)
            """),
            {"tid": topic_id, "rid": user["id"], "decision": payload.decision, "note": payload.note, "now": now},
        )
        db.execute(
            text("UPDATE topics SET status = :status, updated_at = :now WHERE id = :id"),
            {"id": topic_id, "status": payload.decision, "now": now},
        )
        if row["lecturer_id"] != user["id"]:
            body = f"Đề tài \"{row['title']}\" {REVIEW_LABELS[payload.decision]}."
            if payload.note:
                body += f" Ghi chú: {payload.note}"
            _notify(db, row["lecturer_id"], "TOPIC_REVIEWED", f"Đề tài {REVIEW_LABELS[payload.decision]}", body, "TOPIC", topic_id)
    topic = _get_topic(db, topic_id)
    _attach_reviews(db, [topic])
    return topic


# =====================================================================
# S3.2 — Sinh viên đăng ký nguyện vọng
# =====================================================================
REG_SELECT = """
    SELECT r.id, r.topic_id, t.title AS topic_title, t.status AS topic_status, t.max_students,
           (SELECT COUNT(*) FROM topic_registrations x WHERE x.topic_id = t.id AND x.status = 'APPROVED') AS approved_count,
           u.full_name AS lecturer_name, u.email AS lecturer_email, d.name AS department_name,
           r.preference_rank, r.message, r.status, r.decision_note, r.decided_at, r.created_at,
           decider.full_name AS decided_by_name
    FROM topic_registrations r
    JOIN topics t ON t.id = r.topic_id
    JOIN users u ON u.id = t.lecturer_id
    JOIN departments d ON d.id = t.department_id
    LEFT JOIN users decider ON decider.id = r.decided_by
"""

STATUS_ORDER = {"APPROVED": 0, "PENDING": 1, "REJECTED": 2, "CANCELLED": 3}


def _my_registration_state(db: Session, student_id: int, period: dict) -> dict:
    rows = db.execute(
        text(f"{REG_SELECT} WHERE r.student_id = :sid AND t.period_id = :pid"),
        {"sid": student_id, "pid": period["id"]},
    ).mappings().all()
    regs = [{
        "id": r["id"], "topic_id": r["topic_id"], "topic_title": r["topic_title"],
        "topic_status": r["topic_status"], "topic_is_full": int(r["approved_count"]) >= int(r["max_students"]),
        "lecturer_name": r["lecturer_name"], "lecturer_email": r["lecturer_email"],
        "department_name": r["department_name"], "preference_rank": r["preference_rank"],
        "message": r["message"], "status": r["status"], "decision_note": r["decision_note"],
        "decided_by_name": r["decided_by_name"], "decided_at": _dt(r["decided_at"]),
        "created_at": _dt(r["created_at"]),
    } for r in rows]
    regs.sort(key=lambda r: (STATUS_ORDER.get(r["status"], 9), r["preference_rank"], -(r["id"])))

    project = db.execute(
        text("""
            SELECT pr.id AS project_id, t.id AS topic_id, t.title AS topic_title,
                   adv.full_name AS advisor_name, adv.email AS advisor_email
            FROM thesis_project_members m
            JOIN thesis_projects pr ON pr.id = m.project_id
            JOIN topics t ON t.id = pr.topic_id
            JOIN users adv ON adv.id = pr.advisor_id
            WHERE m.student_id = :sid AND m.period_id = :pid
        """),
        {"sid": student_id, "pid": period["id"]},
    ).mappings().first()
    accepted = None
    if project:
        mates = db.execute(
            text("""
                SELECT u.full_name FROM thesis_project_members m JOIN users u ON u.id = m.student_id
                WHERE m.project_id = :pid AND m.student_id <> :sid ORDER BY u.full_name
            """),
            {"pid": project["project_id"], "sid": student_id},
        ).scalars().all()
        accepted = {**dict(project), "teammates": list(mates)}

    window = period["registration"]
    blocked = None
    if accepted:
        blocked = "Bạn đã được nhận vào đề tài, không đăng ký thêm được."
    elif window is None or window["state"] != "open":
        blocked = f"Ngoài thời gian đăng ký. {_window_text(window, 'đăng ký đề tài')}."
    return {
        "period": _period_out(period),
        "registrations": regs,
        "accepted": accepted,
        "can_edit": blocked is None,
        "blocked_reason": blocked,
    }


@registrations_router.get("/me", response_model=MyRegistrationsOut, summary="Nguyện vọng của sinh viên trong đợt hiện tại")
def my_registrations(user: dict = Depends(require_roles("STUDENT")), db: Session = Depends(get_db)):
    period = _current_period(db)
    return _my_registration_state(db, user["id"], period)


@registrations_router.put("/me", response_model=MyRegistrationsOut, summary="Sinh viên lưu nguyện vọng 1-2-3")
def save_my_registrations(
    payload: RegistrationSaveRequest,
    user: dict = Depends(require_roles("STUDENT")),
    db: Session = Depends(get_db),
):
    """
    Thay toàn bộ các nguyện vọng đang chờ duyệt bằng danh sách mới (theo thứ tự NV1, NV2, NV3).
    Nguyện vọng đã được giảng viên xử lý (chấp nhận / từ chối) không bị ảnh hưởng.
    """
    _require_student_profile(db, user["id"])
    period = _current_period(db)
    _require_open(period["registration"], "đăng ký đề tài")
    sid, pid = user["id"], period["id"]

    current = db.execute(
        text(f"""
            SELECT r.id, r.topic_id, r.status, r.created_at
            FROM topic_registrations r JOIN topics t ON t.id = r.topic_id
            WHERE r.student_id = :sid AND t.period_id = :pid{_lock(db)}
        """),
        {"sid": sid, "pid": pid},
    ).mappings().all()
    if any(r["status"] == "APPROVED" for r in current):
        raise _http(status.HTTP_400_BAD_REQUEST, "Bạn đã được nhận vào đề tài, không đăng ký thêm được")
    rejected_topics = {r["topic_id"] for r in current if r["status"] == "REJECTED"}
    pending_created = {r["topic_id"]: r["created_at"] for r in current if r["status"] == "PENDING"}

    ids = [p.topic_id for p in payload.preferences]
    topics = {t["id"]: t for t in _fetch_topics(
        db, "t.id IN :ids", {"ids": ids}
    )} if ids else {}
    for p in payload.preferences:
        t = topics.get(p.topic_id)
        if t is None or t["period_id"] != pid:
            raise _http(status.HTTP_400_BAD_REQUEST, "Đề tài không thuộc đợt đồ án hiện tại")
        if t["status"] != "APPROVED":
            raise _http(status.HTTP_400_BAD_REQUEST, f"Đề tài \"{t['title']}\" chưa được duyệt")
        if t["is_full"]:
            raise _http(status.HTTP_400_BAD_REQUEST, f"Đề tài \"{t['title']}\" đã đủ số lượng sinh viên")
        if p.topic_id in rejected_topics:
            raise _http(status.HTTP_400_BAD_REQUEST, f"Giảng viên đã từ chối nguyện vọng của bạn ở đề tài \"{t['title']}\"")

    # Xoá các nguyện vọng đang chờ rồi ghi lại theo thứ tự mới. Đề tài vẫn được chọn giữ thời điểm
    # đăng ký cũ, để đổi thứ tự không làm sinh viên bị xếp sau trong danh sách của giảng viên.
    now = _now()
    with _writing(db):
        db.execute(
            text("""
                DELETE FROM topic_registrations
                WHERE student_id = :sid AND status = 'PENDING'
                  AND topic_id IN (SELECT id FROM topics WHERE period_id = :pid)
            """),
            {"sid": sid, "pid": pid},
        )
        for rank, p in enumerate(payload.preferences, start=1):
            created = _dt(pending_created.get(p.topic_id)) or now
            db.execute(
                text("""
                    INSERT INTO topic_registrations (topic_id, student_id, preference_rank, message, status, created_at, updated_at)
                    VALUES (:tid, :sid, :rank, :message, 'PENDING', :created, :now)
                """),
                {"tid": p.topic_id, "sid": sid, "rank": rank, "message": p.message, "created": created, "now": now},
            )
    return _my_registration_state(db, sid, _current_period(db))


@registrations_router.post("/{registration_id}/cancel", response_model=MyRegistrationsOut, summary="Sinh viên huỷ một nguyện vọng đang chờ")
def cancel_registration(
    registration_id: int,
    user: dict = Depends(require_roles("STUDENT")),
    db: Session = Depends(get_db),
):
    period = _current_period(db)
    _require_open(period["registration"], "đăng ký đề tài")
    row = db.execute(
        text(f"SELECT id, student_id, status FROM topic_registrations WHERE id = :id{_lock(db)}"),
        {"id": registration_id},
    ).mappings().first()
    if row is None or row["student_id"] != user["id"]:
        raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy nguyện vọng")
    if row["status"] != "PENDING":
        raise _http(status.HTTP_400_BAD_REQUEST, "Chỉ huỷ được nguyện vọng đang chờ giảng viên duyệt")
    with _writing(db):
        db.execute(
            text("""
                UPDATE topic_registrations
                SET status = 'CANCELLED', decision_note = :note, updated_at = :now
                WHERE id = :id
            """),
            {"id": registration_id, "note": SELF_CANCEL_NOTE, "now": _now()},
        )
    return _my_registration_state(db, user["id"], period)


# =====================================================================
# S3.3 — Giảng viên xét duyệt nguyện vọng
# =====================================================================
def _incoming_sort_key(r: dict) -> tuple:
    """
    Nhận được ngay lên đầu (NV1 trước, ai đăng ký trước xếp trước), rồi nguyện vọng đang chờ NV trên,
    rồi đã nhận, rồi đã xử lý gần nhất.
    """
    if r["status"] == "PENDING":
        group = 1 if r["waiting_for_rank"] else 0
        return (group, r["preference_rank"], r["created_at"] or datetime.min, 0)
    group = 2 if r["status"] == "APPROVED" else 3
    decided = r["decided_at"].timestamp() if r["decided_at"] else 0
    return (group, 0, datetime.min, -decided)


def _rank_rule_active(period: dict) -> bool:
    """Quy tắc NV trên xét trước chỉ áp dụng khi chưa hết mốc đăng ký."""
    window = period["registration"]
    return window is None or window["state"] != "closed"


@registrations_router.get("/incoming", response_model=IncomingOut, summary="Nguyện vọng gửi vào các đề tài của giảng viên")
def incoming_registrations(user: dict = Depends(require_roles("LECTURER")), db: Session = Depends(get_db)):
    period = _current_period(db)
    topics = _fetch_topics(
        db, "t.period_id = :pid AND t.lecturer_id = :lid AND t.status = 'APPROVED'",
        {"pid": period["id"], "lid": user["id"]},
    )
    result = []
    if topics:
        rows = db.execute(
            text("""
                SELECT r.id, r.topic_id, r.student_id, u.full_name AS student_name, u.email AS student_email,
                       sp.student_code, sp.class_name, sp.cohort, d.name AS department_name,
                       r.preference_rank, r.message, r.status, r.decision_note, r.decided_at, r.created_at,
                       (SELECT COUNT(*) FROM topic_registrations o
                        WHERE o.student_id = r.student_id AND o.status = 'PENDING' AND o.id <> r.id) AS other_pending,
                       (SELECT MIN(o.preference_rank) FROM topic_registrations o JOIN topics ot ON ot.id = o.topic_id
                        WHERE o.student_id = r.student_id AND o.status = 'PENDING'
                          AND o.preference_rank < r.preference_rank AND ot.period_id = :pid) AS higher_pending
                FROM topic_registrations r
                JOIN users u ON u.id = r.student_id
                JOIN student_profiles sp ON sp.user_id = r.student_id
                JOIN departments d ON d.id = sp.department_id
                WHERE r.topic_id IN :ids
            """).bindparams(bindparam("ids", expanding=True)),
            {"ids": [t["id"] for t in topics], "pid": period["id"]},
        ).mappings().all()
        rule_active = _rank_rule_active(period)
        by_topic: dict[int, list[dict]] = {}
        for r in rows:
            item = {k: r[k] for k in (
                "id", "student_id", "student_name", "student_code", "student_email", "class_name", "cohort",
                "department_name", "preference_rank", "message", "status", "decision_note",
            )}
            item["decided_at"] = _dt(r["decided_at"])
            item["created_at"] = _dt(r["created_at"])
            item["other_pending"] = int(r["other_pending"] or 0)
            waiting = r["higher_pending"] if r["status"] == "PENDING" and rule_active else None
            item["waiting_for_rank"] = int(waiting) if waiting is not None else None
            by_topic.setdefault(r["topic_id"], []).append(item)
        for regs in by_topic.values():
            regs.sort(key=_incoming_sort_key)
        for t in topics:
            result.append({
                "id": t["id"], "title": t["title"], "status": t["status"], "max_students": t["max_students"],
                "approved_count": t["approved_count"], "pending_count": t["pending_count"], "is_full": t["is_full"],
                "registrations": by_topic.get(t["id"], []),
            })
    return {"period": _period_out(period), "topics": result}


@registrations_router.post("/{registration_id}/decision", response_model=IncomingOut, summary="Giảng viên chấp nhận / từ chối nguyện vọng")
def decide_registration(
    registration_id: int,
    payload: RegistrationDecisionRequest,
    user: dict = Depends(require_roles("LECTURER")),
    db: Session = Depends(get_db),
):
    """
    Chấp nhận: kiểm tra còn chỗ (khoá dòng đề tài), tạo đồ án nếu chưa có, thêm sinh viên vào nhóm,
    tự huỷ các nguyện vọng khác của sinh viên; đề tài vừa đủ người thì tự từ chối các nguyện vọng còn chờ.
    """
    reg = db.execute(
        text("""
            SELECT r.id, r.topic_id, r.student_id, r.status, r.preference_rank,
                   t.lecturer_id, t.period_id, t.title, t.status AS topic_status
            FROM topic_registrations r JOIN topics t ON t.id = r.topic_id
            WHERE r.id = :id
        """),
        {"id": registration_id},
    ).mappings().first()
    if reg is None or reg["lecturer_id"] != user["id"]:
        raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy nguyện vọng trong các đề tài của bạn")

    # Khoá đề tài để hai lượt duyệt cùng lúc không vượt số lượng
    topic = db.execute(
        text(f"SELECT id, max_students, status FROM topics WHERE id = :id{_lock(db)}"), {"id": reg["topic_id"]}
    ).mappings().first()
    current_status = db.execute(
        text(f"SELECT status FROM topic_registrations WHERE id = :id{_lock(db)}"), {"id": registration_id}
    ).scalar()
    if current_status != "PENDING":
        raise _http(status.HTTP_409_CONFLICT, "Nguyện vọng này đã được xử lý hoặc sinh viên đã huỷ")

    now = _now()
    title = reg["title"]
    if payload.decision == "REJECTED":
        with _writing(db):
            db.execute(
                text("""
                    UPDATE topic_registrations
                    SET status = 'REJECTED', decided_by = :uid, decision_note = :note, decided_at = :now, updated_at = :now
                    WHERE id = :id
                """),
                {"id": registration_id, "uid": user["id"], "note": payload.note, "now": now},
            )
            _notify(db, reg["student_id"], "REGISTRATION_REJECTED", "Nguyện vọng bị từ chối",
                    f"Giảng viên đã từ chối nguyện vọng của bạn ở đề tài \"{title}\". Lý do: {payload.note}",
                    "TOPIC_REGISTRATION", registration_id)
        return incoming_registrations(user, db)

    if topic["status"] != "APPROVED":
        raise _http(status.HTTP_400_BAD_REQUEST, "Đề tài không còn mở nhận sinh viên")
    approved = db.execute(
        text("SELECT COUNT(*) FROM topic_registrations WHERE topic_id = :tid AND status = 'APPROVED'"),
        {"tid": reg["topic_id"]},
    ).scalar()
    if approved >= topic["max_students"]:
        raise _http(status.HTTP_409_CONFLICT, FULL_NOTE)
    taken = db.execute(
        text("SELECT 1 FROM thesis_project_members WHERE student_id = :sid AND period_id = :pid"),
        {"sid": reg["student_id"], "pid": reg["period_id"]},
    ).first()
    if taken:
        raise _http(status.HTTP_409_CONFLICT, "Sinh viên đã được nhận vào đề tài khác trong đợt này")

    # NV trên xét trước: còn nguyện vọng thứ hạng cao hơn đang chờ thì chưa nhận được (trừ khi đã hết mốc đăng ký).
    # Khoá các nguyện vọng của sinh viên để giảng viên NV trên không đồng thời đổi trạng thái.
    period = _current_period(db)
    if period["id"] == reg["period_id"] and _rank_rule_active(period):
        higher = db.execute(
            text(f"""
                SELECT r.preference_rank FROM topic_registrations r JOIN topics t ON t.id = r.topic_id
                WHERE r.student_id = :sid AND t.period_id = :pid AND r.status = 'PENDING'
                  AND r.preference_rank < :rank
                ORDER BY r.preference_rank{_lock(db)}
            """),
            {"sid": reg["student_id"], "pid": reg["period_id"], "rank": reg["preference_rank"]},
        ).scalars().first()
        if higher is not None:
            window = period["registration"]
            until = f" hoặc sau khi hết mốc đăng ký ({_fmt(window['end_at'])})" if window else ""
            raise _http(
                status.HTTP_409_CONFLICT,
                f"Sinh viên xếp đề tài này là NV{reg['preference_rank']}, còn NV{higher} đang chờ xét. "
                f"Bạn nhận được khi các nguyện vọng trên có kết quả{until}.",
            )

    with _writing(db):
        db.execute(
            text("""
                UPDATE topic_registrations
                SET status = 'APPROVED', decided_by = :uid, decision_note = :note, decided_at = :now, updated_at = :now
                WHERE id = :id
            """),
            {"id": registration_id, "uid": user["id"], "note": payload.note, "now": now},
        )
        _notify(db, reg["student_id"], "REGISTRATION_APPROVED", "Bạn đã được nhận vào đề tài",
                f"{user['full_name']} đã nhận bạn vào đề tài \"{title}\". Các nguyện vọng khác của bạn được tự huỷ.",
                "TOPIC_REGISTRATION", registration_id)
        _admit_student(
            db, topic_id=reg["topic_id"], title=title, period_id=reg["period_id"], advisor_id=user["id"],
            max_students=topic["max_students"], approved_before=approved,
            student_id=reg["student_id"], registration_id=registration_id, actor_id=user["id"], now=now,
        )
    return incoming_registrations(user, db)


def _admit_student(
    db: Session, *, topic_id: int, title: str, period_id: int, advisor_id: int, max_students: int,
    approved_before: int, student_id: int, registration_id: int, actor_id: int, now: datetime,
) -> None:
    """
    Phần chung của "giảng viên nhận" và "CNBM phân công" (gọi trong _writing, sau khi đã có dòng
    nguyện vọng APPROVED): xếp sinh viên vào nhóm đồ án, tự huỷ NV khác, đề tài đủ thì tự từ chối phần còn lại.
    """
    # Một đề tài -> một đồ án (nhóm). Sinh viên đầu tiên được nhận thì tạo đồ án.
    project_id = db.execute(
        text("SELECT id FROM thesis_projects WHERE topic_id = :tid"), {"tid": topic_id}
    ).scalar()
    if project_id is None:
        project_id = db.execute(
            text("""
                INSERT INTO thesis_projects (topic_id, period_id, advisor_id, status)
                VALUES (:tid, :pid, :aid, 'IN_PROGRESS')
            """),
            {"tid": topic_id, "pid": period_id, "aid": advisor_id},
        ).lastrowid
    # Khoá duy nhất (student_id, period_id) chặn trường hợp hai người nhận cùng một sinh viên cùng lúc
    db.execute(
        text("INSERT INTO thesis_project_members (project_id, student_id, period_id) VALUES (:p, :s, :per)"),
        {"p": project_id, "s": student_id, "per": period_id},
    )

    # Tự huỷ các nguyện vọng khác đang chờ của sinh viên trong đợt
    db.execute(
        text("""
            UPDATE topic_registrations
            SET status = 'CANCELLED', decision_note = :note, updated_at = :now
            WHERE student_id = :sid AND status = 'PENDING' AND id <> :id
              AND topic_id IN (SELECT id FROM topics WHERE period_id = :pid)
        """),
        {"sid": student_id, "id": registration_id, "pid": period_id, "note": AUTO_CANCEL_NOTE, "now": now},
    )

    # Đề tài vừa đủ người: tự từ chối các nguyện vọng còn chờ vào đề tài này
    if approved_before + 1 >= max_students:
        waiting = db.execute(
            text("SELECT id, student_id FROM topic_registrations WHERE topic_id = :tid AND status = 'PENDING'"),
            {"tid": topic_id},
        ).mappings().all()
        for w in waiting:
            db.execute(
                text("""
                    UPDATE topic_registrations
                    SET status = 'REJECTED', decided_by = :uid, decision_note = :note, decided_at = :now, updated_at = :now
                    WHERE id = :id
                """),
                {"id": w["id"], "uid": actor_id, "note": FULL_NOTE, "now": now},
            )
            _notify(db, w["student_id"], "REGISTRATION_REJECTED", "Nguyện vọng bị từ chối",
                    f"Đề tài \"{title}\" đã đủ số lượng sinh viên. Bạn có thể chọn đề tài khác nếu đợt đăng ký còn mở.",
                    "TOPIC_REGISTRATION", w["id"])


# =====================================================================
# PB-09 — Phân công đề tài cho sinh viên chưa có đề tài
#
# Không phân công theo "khoa của sinh viên": nhiều chương trình (IT-E6, IT-E7, IT-E10, Việt–Pháp…)
# không gắn rõ với một khoa. Thay vào đó mỗi CNBM lấp CHỖ TRỐNG trong đề tài của bộ môn mình:
#   - CNBM thấy mọi sinh viên toàn trường chưa có đề tài, chỉ xếp được vào đề tài đã duyệt, còn chỗ của bộ môn mình;
#   - Giáo vụ xem cùng danh sách (chỉ đọc) để đôn đốc;
#   - hai CNBM chọn trùng một sinh viên: ai ghi trước được, người sau nhận 409 nói rõ đề tài / người / thời điểm.
# =====================================================================
ASSIGN_NOTE = "Chủ nhiệm bộ môn phân công"


def _assignment_overview(db: Session, user: dict) -> dict:
    period = _current_period(db)
    is_head = "HEAD_OF_DEPT" in user["roles"]
    dept = _lecturer_department(db, user["id"]) if is_head else None

    rows = db.execute(
        text(f"""
            SELECT u.id, u.full_name, u.email, sp.student_code, sp.class_name, sp.cohort
            FROM student_profiles sp JOIN users u ON u.id = sp.user_id
            WHERE {UNASSIGNED_WHERE}
            ORDER BY sp.class_name, sp.student_code
        """),
        {"pid": period["id"]},
    ).mappings().all()
    total = db.execute(
        text("SELECT COUNT(*) FROM student_profiles sp JOIN users u ON u.id = sp.user_id WHERE u.status = 'ACTIVE'")
    ).scalar()

    counts: dict[int, dict[str, int]] = {}
    if rows:
        for c in db.execute(
            text("""
                SELECT r.student_id, r.status, COUNT(*) AS n
                FROM topic_registrations r JOIN topics t ON t.id = r.topic_id
                WHERE t.period_id = :pid AND r.student_id IN :ids
                GROUP BY r.student_id, r.status
            """).bindparams(bindparam("ids", expanding=True)),
            {"pid": period["id"], "ids": [r["id"] for r in rows]},
        ).mappings().all():
            counts.setdefault(c["student_id"], {})[c["status"]] = int(c["n"])
    students = []
    for r in rows:
        c = counts.get(r["id"], {})
        pending, total_regs = c.get("PENDING", 0), sum(c.values())
        students.append({
            **dict(r),
            "registration_state": "PENDING" if pending else ("NONE" if not total_regs else "NO_RESULT"),
            "pending_count": pending,
            "rejected_count": c.get("REJECTED", 0),
        })

    where = "t.period_id = :pid AND t.status = 'APPROVED'" + (" AND t.department_id = :dept" if is_head else "")
    topics = [
        {"id": t["id"], "title": t["title"], "lecturer_name": t["lecturer"]["full_name"],
         "department_name": t["department_name"], "max_students": t["max_students"],
         "approved_count": t["approved_count"], "slots_left": t["slots_left"]}
        for t in _fetch_topics(db, where, {"pid": period["id"], "dept": dept} if is_head else {"pid": period["id"]})
        if not t["is_full"]
    ]

    window = period["registration"]
    if not is_head:
        blocked = "Chỉ Chủ nhiệm bộ môn phân công. Trang này để Giáo vụ theo dõi sinh viên chưa có đề tài."
    elif window is None:
        blocked = "Đợt đồ án chưa đặt mốc đăng ký đề tài."
    elif window["state"] != "closed":
        blocked = f"Phân công mở sau khi hết mốc đăng ký ({_fmt(window['end_at'])}), để không tranh chỗ với sinh viên đang đăng ký."
    else:
        blocked = None
    dept_name = db.execute(text("SELECT name FROM departments WHERE id = :id"), {"id": dept}).scalar() if is_head else "Toàn trường"
    return {
        "period": _period_out(period), "scope": "HEAD" if is_head else "STAFF", "department_name": dept_name,
        "students_total": int(total or 0), "can_assign": blocked is None, "blocked_reason": blocked,
        "students": students, "topics": topics,
    }


def _already_assigned_message(db: Session, student_id: int, period_id: int) -> str | None:
    """Sinh viên đã có đề tài trong đợt: câu báo nói rõ đề tài nào, ai nhận / phân công, lúc nào."""
    row = db.execute(
        text("""
            SELECT t.title, r.decided_at, r.decision_note, decider.full_name AS decider_name
            FROM thesis_project_members m
            JOIN thesis_projects pr ON pr.id = m.project_id
            JOIN topics t ON t.id = pr.topic_id
            LEFT JOIN topic_registrations r ON r.topic_id = t.id AND r.student_id = m.student_id AND r.status = 'APPROVED'
            LEFT JOIN users decider ON decider.id = r.decided_by
            WHERE m.student_id = :sid AND m.period_id = :pid
        """),
        {"sid": student_id, "pid": period_id},
    ).mappings().first()
    if row is None:
        return None
    how = "được phân công" if (row["decision_note"] or "").startswith(ASSIGN_NOTE) else "được nhận"
    who = f" bởi {row['decider_name']}" if row["decider_name"] else ""
    when = f" lúc {_fmt(_dt(row['decided_at']))}" if row["decided_at"] else ""
    return f"Sinh viên đã {how} vào đề tài \"{row['title']}\"{who}{when}."


@assignments_router.get("", response_model=AssignmentOverviewOut, summary="Sinh viên chưa có đề tài (toàn trường) + đề tài còn chỗ")
def assignment_overview(
    user: dict = Depends(require_roles("HEAD_OF_DEPT", "ACADEMIC_STAFF")),
    db: Session = Depends(get_db),
):
    """CNBM: đề tài còn chỗ của bộ môn mình, được phân công. Giáo vụ: đề tài còn chỗ toàn trường, chỉ xem."""
    return _assignment_overview(db, user)


@assignments_router.post("", response_model=AssignmentOverviewOut, summary="CNBM phân công sinh viên vào đề tài còn chỗ của bộ môn")
def assign_student(
    payload: AssignmentRequest,
    user: dict = Depends(require_roles("HEAD_OF_DEPT")),
    db: Session = Depends(get_db),
):
    """
    Chỉ sau khi hết mốc đăng ký. Sinh viên thuộc bất kỳ chương trình / khoa nào; đề tài phải đã duyệt,
    còn chỗ và thuộc bộ môn của CNBM. Ghi một nguyện vọng APPROVED (ghi chú "Chủ nhiệm bộ môn phân công")
    để số chỗ và lịch sử thống nhất, rồi xếp vào nhóm đồ án như khi giảng viên nhận.
    """
    period = _current_period(db)
    window = period["registration"]
    if window is None or window["state"] != "closed":
        raise _http(status.HTTP_400_BAD_REQUEST, _assignment_overview(db, user)["blocked_reason"])
    dept = _lecturer_department(db, user["id"])

    student = db.execute(
        text("""
            SELECT u.id, u.full_name, u.status FROM student_profiles sp JOIN users u ON u.id = sp.user_id
            WHERE sp.user_id = :id
        """),
        {"id": payload.student_id},
    ).mappings().first()
    if student is None or student["status"] != "ACTIVE":
        raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy sinh viên")

    topic = db.execute(
        text(f"""
            SELECT id, title, status, max_students, department_id, period_id, lecturer_id
            FROM topics WHERE id = :id{_lock(db)}
        """),
        {"id": payload.topic_id},
    ).mappings().first()
    if topic is None or topic["period_id"] != period["id"]:
        raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy đề tài trong đợt hiện tại")
    if topic["department_id"] != dept:
        raise _http(status.HTTP_403_FORBIDDEN, "Chỉ phân công vào đề tài của bộ môn bạn phụ trách")
    if topic["status"] != "APPROVED":
        raise _http(status.HTTP_400_BAD_REQUEST, "Chỉ phân công vào đề tài đã được duyệt")
    approved = db.execute(
        text("SELECT COUNT(*) FROM topic_registrations WHERE topic_id = :tid AND status = 'APPROVED'"),
        {"tid": topic["id"]},
    ).scalar()
    if approved >= topic["max_students"]:
        raise _http(status.HTTP_409_CONFLICT, FULL_NOTE)
    already = _already_assigned_message(db, student["id"], period["id"])
    if already:
        raise _http(status.HTTP_409_CONFLICT, already)

    now = _now()
    note = f"{ASSIGN_NOTE}: {payload.note}" if payload.note else ASSIGN_NOTE
    try:
        with _writing(db):
            reg_id = int(db.execute(
                text("""
                    INSERT INTO topic_registrations (topic_id, student_id, preference_rank, message, status,
                                                     decided_by, decision_note, decided_at, created_at, updated_at)
                    VALUES (:tid, :sid, 1, NULL, 'APPROVED', :uid, :note, :now, :now, :now)
                """),
                {"tid": topic["id"], "sid": student["id"], "uid": user["id"], "note": note, "now": now},
            ).lastrowid)
            _admit_student(
                db, topic_id=topic["id"], title=topic["title"], period_id=period["id"], advisor_id=topic["lecturer_id"],
                max_students=topic["max_students"], approved_before=approved,
                student_id=student["id"], registration_id=reg_id, actor_id=user["id"], now=now,
            )
            _notify(db, student["id"], "TOPIC_ASSIGNED", "Bạn được phân công đề tài",
                    f"Chủ nhiệm bộ môn đã phân công bạn vào đề tài \"{topic['title']}\".", "TOPIC_REGISTRATION", reg_id)
            _notify(db, topic["lecturer_id"], "TOPIC_ASSIGNED", "Có sinh viên được phân công vào đề tài của bạn",
                    f"{student['full_name']} được phân công vào đề tài \"{topic['title']}\".", "TOPIC_REGISTRATION", reg_id)
    except HTTPException as err:
        # Hai CNBM bấm cùng lúc: khoá duy nhất (student_id, period_id) chặn người sau -> báo rõ ai đã phân công
        if err.status_code == status.HTTP_409_CONFLICT:
            already = _already_assigned_message(db, student["id"], period["id"])
            if already:
                raise _http(status.HTTP_409_CONFLICT, already) from err
        raise
    return _assignment_overview(db, user)


