import base64
from datetime import datetime
from email.parser import BytesParser
from email.policy import default as email_policy
from pathlib import Path
import re
from typing import Literal
from urllib.parse import unquote
from uuid import uuid4

from fastapi import APIRouter, Depends, Query, Request, Response, status
from fastapi.responses import FileResponse
from sqlalchemy import bindparam, text
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_roles
from app.api.routes.topics import _http, _lock, _notify, _now, _writing
from app.core.config import settings
from app.db.session import get_db
from app.schemas.project import (
    ALLOWED_ATTACHMENT_MIMES,
    AttachmentOut,
    MAX_ATTACHMENT_BYTES,
    MilestoneOut,
    ProjectDetailOut,
    ProjectListOut,
    ProjectMemberOut,
    ProjectMilestoneSaveRequest,
    ProjectStatusUpdateRequest,
    ProjectSummaryOut,
    ProjectSummaryStatsOut,
    ReportAttachmentIn,
    ReportCreateRequest,
    ReportOut,
    ReportReviewRequest,
    TaskOut,
    TaskSaveRequest,
    TaskStatusUpdateRequest,
    TaskUpdateRequest,
)

projects_router = APIRouter(prefix="/projects", tags=["Đồ án & Tiến độ"])
milestones_router = APIRouter(prefix="/milestones", tags=["Đồ án & Tiến độ"])
tasks_router = APIRouter(prefix="/tasks", tags=["Đồ án & Tiến độ"])
reports_router = APIRouter(prefix="/reports", tags=["Báo cáo tiến độ"])
attachments_router = APIRouter(prefix="/attachments", tags=["Báo cáo tiến độ"])


# ---------------------------------------------------------------------
# Helpers dùng chung cho Sprint 4 (tránh lặp logic, tương thích MySQL & SQLite)
# ---------------------------------------------------------------------
def _parse_dt(value: datetime | str | None) -> datetime | None:
    if value is None or isinstance(value, datetime):
        return value
    return datetime.fromisoformat(str(value).replace(" ", "T"))


def _upload_root() -> Path:
    raw = Path(settings.upload_dir)
    if raw.is_absolute():
        return raw
    return Path(__file__).resolve().parents[3] / raw


def _safe_disk_name(file_name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", file_name).strip("._")
    if not cleaned:
        ext = Path(file_name).suffix.lower()
        return f"attachment{ext}"
    return cleaned[:120]


def _save_report_file(report_id: int, file_name: str, data: bytes) -> tuple[str, int, Path]:
    """Lưu tệp báo cáo vào thư mục uploads dưới đường dẫn tương đối an toàn."""
    root = _upload_root().resolve()
    rel_path = f"reports/{report_id}/{uuid4().hex}_{_safe_disk_name(file_name)}"
    target = (root / rel_path).resolve()
    if not target.is_relative_to(root):
        raise _http(status.HTTP_400_BAD_REQUEST, "Đường dẫn lưu tệp không hợp lệ")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return rel_path, len(data), target


def _cleanup_files(paths: list[Path]) -> None:
    for path in paths:
        try:
            path.unlink(missing_ok=True)
        except OSError:
            pass


def _resolve_stored_file(storage_path: str) -> Path:
    """Giải quyết đường dẫn lưu trữ và chặn path traversal."""
    root = _upload_root().resolve()
    candidate = Path(storage_path)
    if candidate.is_absolute():
        raise _http(status.HTTP_400_BAD_REQUEST, "Đường dẫn tệp không hợp lệ")
    target = (root / candidate).resolve()
    if not target.is_relative_to(root):
        raise _http(status.HTTP_403_FORBIDDEN, "Không được phép truy cập tệp ngoài vùng lưu trữ")
    if not target.is_file():
        raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy tệp đính kèm trên máy chủ")
    return target


def _resolve_period(db: Session, period_id: int | None, all_periods: bool) -> dict | None:
    if all_periods and period_id is None:
        return None
    if period_id is not None:
        row = db.execute(
            text("""
                SELECT tp.id, tp.name, tp.semester_id, s.name AS semester_name
                FROM thesis_periods tp
                JOIN semesters s ON s.id = tp.semester_id
                WHERE tp.id = :pid
            """),
            {"pid": period_id},
        ).mappings().first()
        if not row:
            raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy đợt đồ án")
        return dict(row)

    row = db.execute(
        text("""
            SELECT tp.id, tp.name, tp.semester_id, s.name AS semester_name
            FROM thesis_periods tp
            JOIN semesters s ON s.id = tp.semester_id
            WHERE s.is_current = 1
            ORDER BY tp.id ASC
            LIMIT 1
        """)
    ).mappings().first()
    if not row:
        raise _http(status.HTTP_404_NOT_FOUND, "Hiện chưa có đợt đồ án nào trong học kỳ hiện tại")
    return dict(row)


def _user_department_id(db: Session, user_id: int) -> int | None:
    val = db.execute(
        text("SELECT department_id FROM lecturer_profiles WHERE user_id = :uid"),
        {"uid": user_id},
    ).scalar()
    return int(val) if val is not None else None


def _get_project_row(db: Session, project_id: int, *, lock: bool = False) -> dict:
    row = db.execute(
        text(f"""
            SELECT p.id, p.topic_id, t.title AS topic_title, t.description AS topic_description,
                   t.department_id, d.name AS department_name,
                   p.period_id, tp.name AS period_name, s.name AS semester_name,
                   p.advisor_id, adv.full_name AS advisor_name, adv.email AS advisor_email,
                   p.status, p.created_at
            FROM thesis_projects p
            JOIN topics t ON t.id = p.topic_id
            JOIN departments d ON d.id = t.department_id
            JOIN thesis_periods tp ON tp.id = p.period_id
            JOIN semesters s ON s.id = tp.semester_id
            JOIN users adv ON adv.id = p.advisor_id
            WHERE p.id = :pid{_lock(db) if lock else ""}
        """),
        {"pid": project_id},
    ).mappings().first()
    if not row:
        raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy đồ án")
    return dict(row)


def _fetch_project_members(db: Session, project_ids: list[int]) -> dict[int, list[dict]]:
    grouped: dict[int, list[dict]] = {pid: [] for pid in project_ids}
    if not project_ids:
        return grouped
    rows = db.execute(
        text("""
            SELECT m.project_id, m.student_id, sp.student_code, u.full_name, u.email,
                   sp.class_name, m.joined_at
            FROM thesis_project_members m
            JOIN student_profiles sp ON sp.user_id = m.student_id
            JOIN users u ON u.id = m.student_id
            WHERE m.project_id IN :ids
            ORDER BY sp.student_code ASC
        """).bindparams(bindparam("ids", expanding=True)),
        {"ids": project_ids},
    ).mappings().all()
    for r in rows:
        grouped[r["project_id"]].append(dict(r))
    return grouped


def _require_project_view(db: Session, project: dict, user: dict) -> list[dict]:
    members = _fetch_project_members(db, [project["id"]])[project["id"]]
    roles = set(user["roles"])
    if roles & {"ADMIN", "ACADEMIC_STAFF"}:
        return members
    if "LECTURER" in roles and project["advisor_id"] == user["id"]:
        return members
    if "HEAD_OF_DEPT" in roles and _user_department_id(db, user["id"]) == project["department_id"]:
        return members
    if "STUDENT" in roles and any(m["student_id"] == user["id"] for m in members):
        return members
    raise _http(status.HTTP_403_FORBIDDEN, "Bạn không có quyền truy cập đồ án này")


def _require_project_advisor(
    db: Session,
    project_id: int,
    user: dict,
    *,
    lock: bool = False,
    allow_ended: bool = False,
) -> dict:
    if "LECTURER" not in user["roles"]:
        raise _http(status.HTTP_403_FORBIDDEN, "Chỉ giảng viên hướng dẫn mới có quyền thực hiện thao tác này")
    project = _get_project_row(db, project_id, lock=lock)
    if project["advisor_id"] != user["id"]:
        raise _http(status.HTTP_403_FORBIDDEN, "Chỉ giảng viên hướng dẫn của đồ án mới được thực hiện thao tác này")
    if not allow_ended and project["status"] in ("DEFENDED", "CANCELLED"):
        raise _http(status.HTTP_400_BAD_REQUEST, "Đồ án đã kết thúc hoặc đã hủy, không thể chỉnh sửa")
    return project


def _require_project_member(
    db: Session,
    project_id: int,
    user: dict,
    *,
    lock: bool = False,
) -> dict:
    if "STUDENT" not in user["roles"]:
        raise _http(status.HTTP_403_FORBIDDEN, "Chỉ sinh viên thuộc nhóm đồ án mới được thực hiện thao tác này")
    project = _get_project_row(db, project_id, lock=lock)
    is_member = db.execute(
        text("SELECT 1 FROM thesis_project_members WHERE project_id = :pid AND student_id = :sid LIMIT 1"),
        {"pid": project_id, "sid": user["id"]},
    ).scalar()
    if not is_member:
        raise _http(status.HTTP_403_FORBIDDEN, "Bạn không phải thành viên của đồ án này")
    if project["status"] in ("DEFENDED", "CANCELLED"):
        raise _http(status.HTTP_400_BAD_REQUEST, "Đồ án đã kết thúc hoặc đã hủy, không thể nộp hoặc cập nhật")
    return project


def _notify_members(
    db: Session,
    project_id: int,
    type_: str,
    title: str,
    body: str,
    ref_type: str,
    ref_id: int,
) -> None:
    member_ids = db.execute(
        text("SELECT student_id FROM thesis_project_members WHERE project_id = :pid"),
        {"pid": project_id},
    ).scalars().all()
    for student_id in member_ids:
        _notify(db, int(student_id), type_, title, body, ref_type, ref_id)


def _fetch_milestones(db: Session, project_id: int) -> list[dict]:
    rows = db.execute(
        text("""
            SELECT id, project_id, title, description, milestone_type, due_date,
                   sort_order, created_by, created_at, updated_at
            FROM project_milestones
            WHERE project_id = :pid
            ORDER BY sort_order ASC, due_date ASC, id ASC
        """),
        {"pid": project_id},
    ).mappings().all()
    milestones = [dict(r) for r in rows]
    if not milestones:
        return milestones

    task_stats = db.execute(
        text("""
            SELECT milestone_id,
                   COUNT(*) AS task_count,
                   SUM(CASE WHEN status = 'DONE' THEN 1 ELSE 0 END) AS task_done_count
            FROM tasks
            WHERE project_id = :pid AND milestone_id IS NOT NULL
            GROUP BY milestone_id
        """),
        {"pid": project_id},
    ).mappings().all()
    stats_by_mid = {r["milestone_id"]: r for r in task_stats}

    latest_reports: dict[int, dict] = {}
    rep_rows = db.execute(
        text("""
            SELECT milestone_id, status, version_no
            FROM progress_reports
            WHERE project_id = :pid AND report_type = 'PROGRESS' AND milestone_id IS NOT NULL
            ORDER BY version_no DESC, id DESC
        """),
        {"pid": project_id},
    ).mappings().all()
    for rr in rep_rows:
        latest_reports.setdefault(rr["milestone_id"], rr)

    for m in milestones:
        st = stats_by_mid.get(m["id"])
        m["task_count"] = int(st["task_count"] or 0) if st else 0
        m["task_done_count"] = int(st["task_done_count"] or 0) if st else 0
        lr = latest_reports.get(m["id"])
        m["latest_report_status"] = lr["status"] if lr else None
        m["latest_report_version"] = int(lr["version_no"]) if lr else None
    return milestones


def _fetch_tasks(
    db: Session,
    project_id: int,
    *,
    status_filter: str | None = None,
    milestone_id: int | None = None,
    assignee_id: int | None = None,
    overdue_only: bool = False,
) -> list[dict]:
    clauses = ["tk.project_id = :pid"]
    params: dict[str, object] = {"pid": project_id}
    if status_filter is not None:
        clauses.append("tk.status = :status_filter")
        params["status_filter"] = status_filter
    if milestone_id is not None:
        clauses.append("tk.milestone_id = :mid")
        params["mid"] = milestone_id
    if assignee_id is not None:
        clauses.append("tk.assignee_id = :aid")
        params["aid"] = assignee_id

    rows = db.execute(
        text(f"""
            SELECT tk.id, tk.project_id, tk.milestone_id, pm.title AS milestone_title,
                   tk.title, tk.description, tk.priority, tk.deadline, tk.status,
                   tk.assignee_id, u.full_name AS assignee_name,
                   tk.created_by, tk.completed_at, tk.created_at, tk.updated_at
            FROM tasks tk
            LEFT JOIN project_milestones pm ON pm.id = tk.milestone_id
            LEFT JOIN users u ON u.id = tk.assignee_id
            WHERE {' AND '.join(clauses)}
            ORDER BY tk.deadline ASC, tk.id ASC
        """),
        params,
    ).mappings().all()

    now = _now()
    items = []
    for r in rows:
        item = dict(r)
        dl = _parse_dt(item["deadline"])
        item["is_overdue"] = bool(dl is not None and dl < now and item["status"] != "DONE")
        if overdue_only and not item["is_overdue"]:
            continue
        items.append(item)
    return items


def _serialize_attachment(row: dict) -> dict:
    return {
        "id": row["id"],
        "report_id": row["report_id"],
        "kind": row["kind"],
        "file_name": row["file_name"],
        "mime_type": row["mime_type"],
        "file_size_bytes": row["file_size_bytes"],
        "url": row["url"],
        "download_url": f"/api/attachments/{row['id']}/download" if row["kind"] == "FILE" else None,
    }


def _fetch_reports(
    db: Session,
    project_id: int,
    *,
    report_type: str | None = None,
    milestone_id: int | None = None,
) -> list[dict]:
    clauses = ["pr.project_id = :pid"]
    params: dict[str, object] = {"pid": project_id}
    if report_type is not None:
        clauses.append("pr.report_type = :rtype")
        params["rtype"] = report_type
    if milestone_id is not None:
        clauses.append("pr.milestone_id = :mid")
        params["mid"] = milestone_id

    rows = db.execute(
        text(f"""
            SELECT pr.id, pr.project_id, pr.milestone_id, pm.title AS milestone_title,
                   pr.report_type, pr.version_no, pr.submitted_by, sub.full_name AS submitted_by_name,
                   pr.title, pr.content, pr.status, pr.feedback,
                   pr.reviewed_by, rev.full_name AS reviewed_by_name,
                   pr.reviewed_at, pr.submitted_at
            FROM progress_reports pr
            JOIN users sub ON sub.id = pr.submitted_by
            LEFT JOIN users rev ON rev.id = pr.reviewed_by
            LEFT JOIN project_milestones pm ON pm.id = pr.milestone_id
            WHERE {' AND '.join(clauses)}
            ORDER BY pr.submitted_at DESC, pr.id DESC
        """),
        params,
    ).mappings().all()
    reports = [dict(r) for r in rows]
    for rep in reports:
        rep["attachments"] = []
    if not reports:
        return reports

    by_id = {r["id"]: r for r in reports}
    att_rows = db.execute(
        text("""
            SELECT id, report_id, kind, file_name, mime_type, file_size_bytes, url
            FROM report_attachments
            WHERE report_id IN :rids
            ORDER BY id ASC
        """).bindparams(bindparam("rids", expanding=True)),
        {"rids": list(by_id)},
    ).mappings().all()
    for att in att_rows:
        by_id[att["report_id"]]["attachments"].append(_serialize_attachment(dict(att)))
    return reports


def _validate_task_relations(db: Session, project_id: int, milestone_id: int | None, assignee_id: int | None) -> None:
    if milestone_id is not None:
        found = db.execute(
            text("SELECT 1 FROM project_milestones WHERE id = :mid AND project_id = :pid"),
            {"mid": milestone_id, "pid": project_id},
        ).scalar()
        if not found:
            raise _http(status.HTTP_400_BAD_REQUEST, "Mốc tiến độ không tồn tại hoặc không thuộc đồ án này")
    if assignee_id is not None:
        is_member = db.execute(
            text("SELECT 1 FROM thesis_project_members WHERE project_id = :pid AND student_id = :sid"),
            {"pid": project_id, "sid": assignee_id},
        ).scalar()
        if not is_member:
            raise _http(status.HTTP_400_BAD_REQUEST, "Sinh viên được giao việc không thuộc nhóm đồ án này")


def _insert_attachment(db: Session, report_id: int, att: ReportAttachmentIn, saved_files: list[Path]) -> None:
    if att.kind == "LINK":
        db.execute(
            text("""
                INSERT INTO report_attachments (report_id, kind, file_name, storage_path, mime_type, file_size_bytes, url)
                VALUES (:rid, 'LINK', NULL, NULL, NULL, NULL, :url)
            """),
            {"rid": report_id, "url": att.url},
        )
        return

    raw_bytes = base64.b64decode(att.content_base64 or "")
    rel_path, size_bytes, disk_path = _save_report_file(report_id, att.file_name or "attachment.pdf", raw_bytes)
    saved_files.append(disk_path)
    db.execute(
        text("""
            INSERT INTO report_attachments (report_id, kind, file_name, storage_path, mime_type, file_size_bytes, url)
            VALUES (:rid, 'FILE', :fname, :spath, :mime, :fsize, NULL)
        """),
        {"rid": report_id, "fname": att.file_name, "spath": rel_path, "mime": att.mime_type, "fsize": size_bytes},
    )


async def _extract_uploaded_file(request: Request, file_name_param: str | None) -> tuple[str, str, bytes]:
    """Tách tệp từ multipart/form-data (stdlib) hoặc binary body mà không cần python-multipart."""
    cl_header = request.headers.get("content-length")
    if cl_header and cl_header.isdigit() and int(cl_header) > MAX_ATTACHMENT_BYTES + 2 * 1024 * 1024:
        raise _http(413, "Dung lượng tệp vượt quá giới hạn tối đa 20 MB")

    body = await request.body()
    if len(body) > MAX_ATTACHMENT_BYTES + 2 * 1024 * 1024:
        raise _http(413, "Dung lượng tệp vượt quá giới hạn tối đa 20 MB")

    content_type = request.headers.get("content-type", "")
    lower_ct = content_type.lower()

    raw_name: str | None = None
    part_mime: str | None = None
    data: bytes = b""

    if lower_ct.startswith("multipart/form-data"):
        header = f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n".encode("latin-1", errors="ignore")
        msg = BytesParser(policy=email_policy).parsebytes(header + body)
        if not msg.is_multipart():
            raise _http(status.HTTP_400_BAD_REQUEST, "Dữ liệu multipart không hợp lệ")
        for part in msg.iter_parts():
            fname = part.get_filename()
            if fname:
                raw_name = unquote(fname).strip()
                part_mime = part.get_content_type().lower() if "content-type" in part else None
                data = part.get_payload(decode=True) or b""
                break
        if raw_name is None:
            raise _http(422, "Vui lòng chọn tệp đính kèm cần tải lên")
    else:
        raw_name = unquote((file_name_param or request.headers.get("x-file-name") or "").strip())
        part_mime = lower_ct.split(";", 1)[0].strip() if lower_ct else None
        data = body

    if not raw_name or "/" in raw_name or "\\" in raw_name or len(raw_name) > 255:
        raise _http(422, "Tên tệp đính kèm không hợp lệ")
    safe_name = Path(raw_name).name
    if not safe_name or safe_name in {".", ".."}:
        raise _http(422, "Tên tệp đính kèm không hợp lệ")

    ext = Path(safe_name).suffix.lower()
    expected_mime = ALLOWED_ATTACHMENT_MIMES.get(ext)
    if not expected_mime:
        raise _http(422, "Chỉ chấp nhận tệp định dạng PDF (.pdf) hoặc DOCX (.docx)")

    if part_mime and part_mime not in {expected_mime, "application/octet-stream"}:
        raise _http(422, f"Định dạng nội dung không khớp với tệp {ext}")

    if not data:
        raise _http(422, "Tệp đính kèm không được rỗng")
    if len(data) > MAX_ATTACHMENT_BYTES:
        raise _http(413, "Dung lượng tệp vượt quá giới hạn tối đa 20 MB")

    return safe_name, expected_mime, data


# =====================================================================
# US3.1 — Danh sách đồ án, chi tiết & trạng thái đủ điều kiện bảo vệ
# =====================================================================
@projects_router.get("", response_model=ProjectListOut, summary="Danh sách đồ án theo vai trò người dùng")
def list_projects(
    period_id: int | None = None,
    all_periods: bool = False,
    status_filter: str | None = Query(default=None, alias="status"),
    scope: Literal["mine", "department", "all"] | None = None,
    q: str | None = None,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Liệt kê đồ án theo quyền:
    - Sinh viên: đồ án của mình.
    - Giảng viên: đồ án mình hướng dẫn.
    - CNBM: mặc định đồ án thuộc bộ môn (hỗ trợ `?scope=mine` để xem đồ án mình trực tiếp hướng dẫn).
    - Giáo vụ / Admin: toàn bộ đồ án.
    """
    period = _resolve_period(db, period_id, all_periods)
    roles = set(user["roles"])
    clauses: list[str] = []
    params: dict[str, object] = {}

    if period is not None:
        clauses.append("p.period_id = :pid")
        params["pid"] = period["id"]

    if status_filter:
        clauses.append("p.status = :pstatus")
        params["pstatus"] = status_filter.strip().upper()

    if q and q.strip():
        clauses.append("(LOWER(t.title) LIKE :kw OR LOWER(adv.full_name) LIKE :kw)")
        params["kw"] = f"%{q.strip().lower()}%"

    if roles & {"ADMIN", "ACADEMIC_STAFF"}:
        if scope == "mine" and "LECTURER" in roles:
            clauses.append("p.advisor_id = :uid")
            params["uid"] = user["id"]
    elif "HEAD_OF_DEPT" in roles:
        if scope == "mine":
            clauses.append("p.advisor_id = :uid")
            params["uid"] = user["id"]
        else:
            dept = _user_department_id(db, user["id"])
            if dept is None:
                raise _http(status.HTTP_400_BAD_REQUEST, "Tài khoản bộ môn chưa được gắn với đơn vị nào")
            clauses.append("(t.department_id = :dept OR p.advisor_id = :uid)")
            params["dept"] = dept
            params["uid"] = user["id"]
    elif "LECTURER" in roles:
        clauses.append("p.advisor_id = :uid")
        params["uid"] = user["id"]
    elif "STUDENT" in roles:
        clauses.append("EXISTS (SELECT 1 FROM thesis_project_members m WHERE m.project_id = p.id AND m.student_id = :uid)")
        params["uid"] = user["id"]
    else:
        raise _http(status.HTTP_403_FORBIDDEN, "Bạn không có quyền xem danh sách đồ án")

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    rows = db.execute(
        text(f"""
            SELECT p.id, p.topic_id, t.title AS topic_title,
                   p.period_id, tp.name AS period_name,
                   t.department_id, d.name AS department_name,
                   p.advisor_id, adv.full_name AS advisor_name,
                   p.status
            FROM thesis_projects p
            JOIN topics t ON t.id = p.topic_id
            JOIN departments d ON d.id = t.department_id
            JOIN thesis_periods tp ON tp.id = p.period_id
            JOIN users adv ON adv.id = p.advisor_id
            {where_sql}
            ORDER BY p.id ASC
        """),
        params,
    ).mappings().all()

    projects = [dict(r) for r in rows]
    if not projects:
        return {"period": period, "projects": []}

    pids = [p["id"] for p in projects]
    members_map = _fetch_project_members(db, pids)

    ms_counts = {
        r["project_id"]: int(r["cnt"] or 0)
        for r in db.execute(
            text("SELECT project_id, COUNT(*) AS cnt FROM project_milestones WHERE project_id IN :ids GROUP BY project_id")
            .bindparams(bindparam("ids", expanding=True)),
            {"ids": pids},
        ).mappings().all()
    }

    now = _now()
    task_totals: dict[int, int] = {pid: 0 for pid in pids}
    task_done_counts: dict[int, int] = {pid: 0 for pid in pids}
    task_overdue_counts: dict[int, int] = {pid: 0 for pid in pids}
    for tk in db.execute(
        text("SELECT project_id, status, deadline FROM tasks WHERE project_id IN :ids")
        .bindparams(bindparam("ids", expanding=True)),
        {"ids": pids},
    ).mappings().all():
        pid = tk["project_id"]
        task_totals[pid] += 1
        if tk["status"] == "DONE":
            task_done_counts[pid] += 1
        else:
            dl = _parse_dt(tk["deadline"])
            if dl is not None and dl < now:
                task_overdue_counts[pid] += 1

    latest_report_status: dict[int, str] = {}
    has_approved_final: dict[int, bool] = {pid: False for pid in pids}
    for rep in db.execute(
        text("""
            SELECT project_id, report_type, status
            FROM progress_reports
            WHERE project_id IN :ids
            ORDER BY submitted_at DESC, id DESC
        """).bindparams(bindparam("ids", expanding=True)),
        {"ids": pids},
    ).mappings().all():
        pid = rep["project_id"]
        latest_report_status.setdefault(pid, rep["status"])
        if rep["report_type"] == "FINAL" and rep["status"] == "APPROVED":
            has_approved_final[pid] = True

    for p in projects:
        pid = p["id"]
        p["members"] = members_map[pid]
        p["milestone_count"] = ms_counts.get(pid, 0)
        p["task_total"] = task_totals[pid]
        p["task_done_count"] = task_done_counts[pid]
        p["overdue_task_count"] = task_overdue_counts[pid]
        p["latest_report_status"] = latest_report_status.get(pid)
        p["has_approved_final"] = has_approved_final[pid]

    return {"period": period, "projects": projects}


@projects_router.get("/{project_id}", response_model=ProjectDetailOut, summary="Chi tiết đồ án, mốc, công việc và báo cáo")
def get_project_detail(
    project_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _get_project_row(db, project_id)
    members = _require_project_view(db, project, user)
    milestones = _fetch_milestones(db, project_id)
    tasks = _fetch_tasks(db, project_id)
    reports = _fetch_reports(db, project_id)

    task_total = len(tasks)
    task_todo = sum(1 for tk in tasks if tk["status"] == "TODO")
    task_in_progress = sum(1 for tk in tasks if tk["status"] == "IN_PROGRESS")
    task_done = sum(1 for tk in tasks if tk["status"] == "DONE")
    task_overdue = sum(1 for tk in tasks if tk["is_overdue"])
    completion_percent = round((task_done / task_total) * 100.0, 2) if task_total else 0.0
    has_approved_final = any(r["report_type"] == "FINAL" and r["status"] == "APPROVED" for r in reports)

    return {
        **project,
        "members": members,
        "milestones": milestones,
        "tasks": tasks,
        "progress_reports": reports,
        "summary": ProjectSummaryStatsOut(
            milestone_total=len(milestones),
            task_total=task_total,
            task_todo=task_todo,
            task_in_progress=task_in_progress,
            task_done=task_done,
            task_overdue=task_overdue,
            completion_percent=completion_percent,
            report_total=len(reports),
            has_approved_final=has_approved_final,
        ),
    }


@projects_router.patch("/{project_id}/status", response_model=ProjectDetailOut, summary="GVHD xác nhận đồ án đủ điều kiện bảo vệ")
def update_project_status(
    project_id: int,
    payload: ProjectStatusUpdateRequest,
    user: dict = Depends(require_roles("LECTURER")),
    db: Session = Depends(get_db),
):
    with _writing(db):
        project = _require_project_advisor(db, project_id, user, lock=True)
        if payload.status == "ELIGIBLE_FOR_DEFENSE":
            has_final = db.execute(
                text("""
                    SELECT 1 FROM progress_reports
                    WHERE project_id = :pid AND report_type = 'FINAL' AND status = 'APPROVED'
                    LIMIT 1
                """),
                {"pid": project_id},
            ).scalar()
            if not has_final:
                raise _http(
                    status.HTTP_400_BAD_REQUEST,
                    "Đồ án cần có báo cáo cuối kỳ (FINAL) được duyệt trước khi xác nhận đủ điều kiện bảo vệ",
                )
        if project["status"] != payload.status:
            db.execute(
                text("UPDATE thesis_projects SET status = :status, updated_at = :now WHERE id = :pid"),
                {"status": payload.status, "now": _now(), "pid": project_id},
            )
            if payload.status == "ELIGIBLE_FOR_DEFENSE":
                _notify_members(
                    db,
                    project_id,
                    "PROJECT_ELIGIBLE",
                    "Đồ án đủ điều kiện bảo vệ",
                    f"{user['full_name']} đã xác nhận đồ án \"{project['topic_title']}\" đủ điều kiện bảo vệ",
                    "PROGRESS_REPORT",
                    project_id,
                )
    return get_project_detail(project_id, user, db)


# =====================================================================
# US3.1 — Mốc tiến độ (Milestones)
# =====================================================================
@projects_router.get("/{project_id}/milestones", response_model=list[MilestoneOut], summary="Danh sách mốc tiến độ của đồ án")
def list_project_milestones(
    project_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _get_project_row(db, project_id)
    _require_project_view(db, project, user)
    return _fetch_milestones(db, project_id)


@projects_router.post(
    "/{project_id}/milestones",
    response_model=MilestoneOut,
    status_code=status.HTTP_201_CREATED,
    summary="GVHD tạo mốc tiến độ cho đồ án",
)
def create_milestone(
    project_id: int,
    payload: ProjectMilestoneSaveRequest,
    user: dict = Depends(require_roles("LECTURER")),
    db: Session = Depends(get_db),
):
    now = _now()
    with _writing(db):
        project = _require_project_advisor(db, project_id, user, lock=True)
        sort_order = payload.sort_order
        if sort_order is None:
            max_sort = db.execute(
                text("SELECT COALESCE(MAX(sort_order), 0) FROM project_milestones WHERE project_id = :pid"),
                {"pid": project_id},
            ).scalar()
            sort_order = int(max_sort or 0) + 1
        result = db.execute(
            text("""
                INSERT INTO project_milestones (
                    project_id, title, description, milestone_type, due_date, sort_order,
                    created_by, created_at, updated_at
                )
                VALUES (:pid, :title, :desc, :mtype, :due, :sort, :uid, :now, :now)
            """),
            {
                "pid": project_id,
                "title": payload.title,
                "desc": payload.description,
                "mtype": payload.milestone_type,
                "due": payload.due_date,
                "sort": sort_order,
                "uid": user["id"],
                "now": now,
            },
        )
        milestone_id = int(result.lastrowid)
        _notify_members(
            db,
            project_id,
            "MILESTONE_CREATED",
            "Có mốc tiến độ mới",
            f"{user['full_name']} đã tạo mốc \"{payload.title}\" (hạn {payload.due_date.isoformat()})",
            "PROGRESS_REPORT",
            project_id,
        )
    return next(m for m in _fetch_milestones(db, project_id) if m["id"] == milestone_id)


@milestones_router.put("/{milestone_id}", response_model=MilestoneOut, summary="GVHD cập nhật mốc tiến độ")
def update_milestone(
    milestone_id: int,
    payload: ProjectMilestoneSaveRequest,
    user: dict = Depends(require_roles("LECTURER")),
    db: Session = Depends(get_db),
):
    with _writing(db):
        existing = db.execute(
            text(f"SELECT id, project_id, sort_order FROM project_milestones WHERE id = :mid{_lock(db)}"),
            {"mid": milestone_id},
        ).mappings().first()
        if not existing:
            raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy mốc tiến độ")
        project_id = int(existing["project_id"])
        _require_project_advisor(db, project_id, user)
        sort_order = payload.sort_order if payload.sort_order is not None else int(existing["sort_order"])
        db.execute(
            text("""
                UPDATE project_milestones
                SET title = :title, description = :desc, milestone_type = :mtype,
                    due_date = :due, sort_order = :sort, updated_at = :now
                WHERE id = :mid
            """),
            {
                "mid": milestone_id,
                "title": payload.title,
                "desc": payload.description,
                "mtype": payload.milestone_type,
                "due": payload.due_date,
                "sort": sort_order,
                "now": _now(),
            },
        )
    return next(m for m in _fetch_milestones(db, project_id) if m["id"] == milestone_id)


@milestones_router.delete("/{milestone_id}", status_code=status.HTTP_204_NO_CONTENT, summary="GVHD xóa mốc tiến độ")
def delete_milestone(
    milestone_id: int,
    user: dict = Depends(require_roles("LECTURER")),
    db: Session = Depends(get_db),
):
    with _writing(db):
        existing = db.execute(
            text(f"SELECT id, project_id FROM project_milestones WHERE id = :mid{_lock(db)}"),
            {"mid": milestone_id},
        ).mappings().first()
        if not existing:
            raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy mốc tiến độ")
        _require_project_advisor(db, int(existing["project_id"]), user)

        has_reports = db.execute(
            text("SELECT 1 FROM progress_reports WHERE milestone_id = :mid LIMIT 1"),
            {"mid": milestone_id},
        ).scalar()
        if has_reports:
            raise _http(status.HTTP_409_CONFLICT, "Mốc tiến độ đã có báo cáo nộp, không thể xóa")

        has_tasks = db.execute(
            text("SELECT 1 FROM tasks WHERE milestone_id = :mid LIMIT 1"),
            {"mid": milestone_id},
        ).scalar()
        if has_tasks:
            raise _http(status.HTTP_409_CONFLICT, "Mốc tiến độ đang có công việc gắn kèm, vui lòng gỡ hoặc xóa công việc trước")

        db.execute(text("DELETE FROM project_milestones WHERE id = :mid"), {"mid": milestone_id})
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# =====================================================================
# US3.1 — Công việc (Tasks)
# =====================================================================
@projects_router.get("/{project_id}/tasks", response_model=list[TaskOut], summary="Danh sách công việc của đồ án")
def list_project_tasks(
    project_id: int,
    status_filter: Literal["TODO", "IN_PROGRESS", "DONE"] | None = Query(default=None, alias="status"),
    milestone_id: int | None = None,
    assignee_id: int | None = None,
    overdue_only: bool = False,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _get_project_row(db, project_id)
    _require_project_view(db, project, user)
    return _fetch_tasks(
        db,
        project_id,
        status_filter=status_filter,
        milestone_id=milestone_id,
        assignee_id=assignee_id,
        overdue_only=overdue_only,
    )


@projects_router.post(
    "/{project_id}/tasks",
    response_model=TaskOut,
    status_code=status.HTTP_201_CREATED,
    summary="GVHD giao công việc mới cho đồ án",
)
def create_task(
    project_id: int,
    payload: TaskSaveRequest,
    user: dict = Depends(require_roles("LECTURER")),
    db: Session = Depends(get_db),
):
    now = _now()
    with _writing(db):
        _require_project_advisor(db, project_id, user, lock=True)
        _validate_task_relations(db, project_id, payload.milestone_id, payload.assignee_id)
        result = db.execute(
            text("""
                INSERT INTO tasks (
                    project_id, milestone_id, title, description, priority, deadline,
                    status, assignee_id, created_by, completed_at, created_at, updated_at
                )
                VALUES (:pid, :mid, :title, :desc, :priority, :deadline, 'TODO', :aid, :uid, NULL, :now, :now)
            """),
            {
                "pid": project_id,
                "mid": payload.milestone_id,
                "title": payload.title,
                "desc": payload.description,
                "priority": payload.priority,
                "deadline": payload.deadline,
                "aid": payload.assignee_id,
                "uid": user["id"],
                "now": now,
            },
        )
        task_id = int(result.lastrowid)
        msg_body = f"{user['full_name']} đã giao công việc \"{payload.title}\" (hạn {payload.deadline.strftime('%d/%m/%Y %H:%M')})"
        if payload.assignee_id is not None:
            _notify(db, payload.assignee_id, "TASK_ASSIGNED", "Bạn được giao công việc mới", msg_body, "TASK", task_id)
        else:
            _notify_members(db, project_id, "TASK_ASSIGNED", "Nhóm có công việc mới", msg_body, "TASK", task_id)
    return next(t for t in _fetch_tasks(db, project_id) if t["id"] == task_id)


@tasks_router.put("/{task_id}", response_model=TaskOut, summary="GVHD chỉnh sửa thông tin công việc")
def update_task(
    task_id: int,
    payload: TaskUpdateRequest,
    user: dict = Depends(require_roles("LECTURER")),
    db: Session = Depends(get_db),
):
    with _writing(db):
        existing = db.execute(
            text(f"SELECT id, project_id, status, completed_at FROM tasks WHERE id = :tid{_lock(db)}"),
            {"tid": task_id},
        ).mappings().first()
        if not existing:
            raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy công việc")
        project_id = int(existing["project_id"])
        _require_project_advisor(db, project_id, user)
        _validate_task_relations(db, project_id, payload.milestone_id, payload.assignee_id)

        new_status = payload.status or existing["status"]
        completed_at = existing["completed_at"]
        now = _now()
        if new_status == "DONE" and existing["status"] != "DONE":
            completed_at = now
        elif new_status != "DONE":
            completed_at = None

        db.execute(
            text("""
                UPDATE tasks
                SET milestone_id = :mid, title = :title, description = :desc,
                    priority = :priority, deadline = :deadline, status = :status,
                    assignee_id = :aid, completed_at = :cat, updated_at = :now
                WHERE id = :tid
            """),
            {
                "tid": task_id,
                "mid": payload.milestone_id,
                "title": payload.title,
                "desc": payload.description,
                "priority": payload.priority,
                "deadline": payload.deadline,
                "status": new_status,
                "aid": payload.assignee_id,
                "cat": completed_at,
                "now": now,
            },
        )
        msg_body = f"{user['full_name']} đã cập nhật công việc \"{payload.title}\""
        if payload.assignee_id is not None:
            _notify(db, payload.assignee_id, "TASK_UPDATED", "Công việc được cập nhật", msg_body, "TASK", task_id)
        else:
            _notify_members(db, project_id, "TASK_UPDATED", "Công việc nhóm được cập nhật", msg_body, "TASK", task_id)
    return next(t for t in _fetch_tasks(db, project_id) if t["id"] == task_id)


@tasks_router.patch("/{task_id}/status", response_model=TaskOut, summary="Sinh viên hoặc GVHD cập nhật trạng thái công việc")
def update_task_status(
    task_id: int,
    payload: TaskStatusUpdateRequest,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    with _writing(db):
        task = db.execute(
            text(f"SELECT id, project_id, title, status, assignee_id FROM tasks WHERE id = :tid{_lock(db)}"),
            {"tid": task_id},
        ).mappings().first()
        if not task:
            raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy công việc")

        project_id = int(task["project_id"])
        project = _get_project_row(db, project_id)
        if project["status"] in ("DEFENDED", "CANCELLED"):
            raise _http(status.HTTP_400_BAD_REQUEST, "Đồ án đã kết thúc hoặc đã hủy, không thể cập nhật công việc")

        roles = set(user["roles"])
        is_advisor = "LECTURER" in roles and project["advisor_id"] == user["id"]
        is_student = "STUDENT" in roles and bool(
            db.execute(
                text("SELECT 1 FROM thesis_project_members WHERE project_id = :pid AND student_id = :sid"),
                {"pid": project_id, "sid": user["id"]},
            ).scalar()
        )
        if not (is_advisor or is_student):
            raise _http(status.HTTP_403_FORBIDDEN, "Bạn không có quyền cập nhật trạng thái công việc này")

        if is_student and not is_advisor:
            if task["assignee_id"] is not None and task["assignee_id"] != user["id"]:
                raise _http(status.HTTP_403_FORBIDDEN, "Công việc này được giao cho thành viên khác trong nhóm")

        now = _now()
        completed_at = now if payload.status == "DONE" else None
        db.execute(
            text("UPDATE tasks SET status = :status, completed_at = :cat, updated_at = :now WHERE id = :tid"),
            {"status": payload.status, "cat": completed_at, "now": now, "tid": task_id},
        )
        if is_student and not is_advisor and task["status"] != payload.status:
            _notify(
                db,
                int(project["advisor_id"]),
                "TASK_UPDATED",
                "Sinh viên cập nhật tiến độ công việc",
                f"{user['full_name']} đã chuyển \"{task['title']}\" sang trạng thái {payload.status}",
                "TASK",
                task_id,
            )
    return next(t for t in _fetch_tasks(db, project_id) if t["id"] == task_id)


@tasks_router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT, summary="GVHD xóa công việc")
def delete_task(
    task_id: int,
    user: dict = Depends(require_roles("LECTURER")),
    db: Session = Depends(get_db),
):
    with _writing(db):
        existing = db.execute(
            text(f"SELECT id, project_id FROM tasks WHERE id = :tid{_lock(db)}"),
            {"tid": task_id},
        ).mappings().first()
        if not existing:
            raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy công việc")
        _require_project_advisor(db, int(existing["project_id"]), user)
        db.execute(text("DELETE FROM tasks WHERE id = :tid"), {"tid": task_id})
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# =====================================================================
# US3.2 — Báo cáo tiến độ/cuối kỳ, Đính kèm PDF/DOCX/Link & Nhận xét
# =====================================================================
@projects_router.get("/{project_id}/reports", response_model=list[ReportOut], summary="Danh sách báo cáo đã nộp của đồ án")
def list_project_reports(
    project_id: int,
    report_type: Literal["PROGRESS", "FINAL"] | None = None,
    milestone_id: int | None = None,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _get_project_row(db, project_id)
    _require_project_view(db, project, user)
    return _fetch_reports(db, project_id, report_type=report_type, milestone_id=milestone_id)


@projects_router.post(
    "/{project_id}/reports",
    response_model=ReportOut,
    status_code=status.HTTP_201_CREATED,
    summary="Sinh viên nộp báo cáo tiến độ hoặc báo cáo cuối kỳ",
)
def submit_project_report(
    project_id: int,
    payload: ReportCreateRequest,
    user: dict = Depends(require_roles("STUDENT")),
    db: Session = Depends(get_db),
):
    """
    Nộp báo cáo (tự động tăng `version_no` khi nộp lại cùng loại/mốc).
    Hỗ trợ đính kèm nhiều LINK (`https://...`) và FILE (`PDF`/`DOCX` ≤ 20 MB qua base64) ngay khi tạo,
    hoặc tải file nhị phân bổ sung sau qua `POST /api/reports/{report_id}/attachments/upload`.
    """
    now = _now()
    saved_files: list[Path] = []
    try:
        with _writing(db):
            project = _require_project_member(db, project_id, user, lock=True)
            if payload.milestone_id is not None:
                found_ms = db.execute(
                    text("SELECT 1 FROM project_milestones WHERE id = :mid AND project_id = :pid"),
                    {"mid": payload.milestone_id, "pid": project_id},
                ).scalar()
                if not found_ms:
                    raise _http(status.HTTP_400_BAD_REQUEST, "Mốc tiến độ không thuộc đồ án này")

            mkey = payload.milestone_id or 0
            next_version = int(
                db.execute(
                    text("""
                        SELECT COALESCE(MAX(version_no), 0) + 1
                        FROM progress_reports
                        WHERE project_id = :pid AND report_type = :rtype AND COALESCE(milestone_id, 0) = :mkey
                    """),
                    {"pid": project_id, "rtype": payload.report_type, "mkey": mkey},
                ).scalar()
                or 1
            )

            result = db.execute(
                text("""
                    INSERT INTO progress_reports (
                        project_id, milestone_id, report_type, version_no, submitted_by,
                        title, content, status, feedback, reviewed_by, reviewed_at, submitted_at
                    )
                    VALUES (:pid, :mid, :rtype, :ver, :uid, :title, :content, 'SUBMITTED', NULL, NULL, NULL, :now)
                """),
                {
                    "pid": project_id,
                    "mid": payload.milestone_id,
                    "rtype": payload.report_type,
                    "ver": next_version,
                    "uid": user["id"],
                    "title": payload.title,
                    "content": payload.content,
                    "now": now,
                },
            )
            report_id = int(result.lastrowid)

            for att in payload.attachments:
                _insert_attachment(db, report_id, att, saved_files)

            kind_label = "cuối kỳ" if payload.report_type == "FINAL" else "tiến độ"
            _notify(
                db,
                int(project["advisor_id"]),
                "REPORT_SUBMITTED",
                f"Sinh viên đã nộp báo cáo {kind_label} (v{next_version})",
                f"{user['full_name']} vừa nộp \"{payload.title}\" cho đồ án \"{project['topic_title']}\"",
                "PROGRESS_REPORT",
                report_id,
            )
    except Exception:
        _cleanup_files(saved_files)
        raise

    return next(r for r in _fetch_reports(db, project_id) if r["id"] == report_id)


@reports_router.post(
    "/{report_id}/attachments",
    response_model=AttachmentOut,
    status_code=status.HTTP_201_CREATED,
    summary="Sinh viên thêm liên kết hoặc tệp (JSON base64) vào báo cáo đang chờ duyệt",
)
def add_report_attachment_json(
    report_id: int,
    payload: ReportAttachmentIn,
    user: dict = Depends(require_roles("STUDENT")),
    db: Session = Depends(get_db),
):
    saved_files: list[Path] = []
    try:
        with _writing(db):
            report = db.execute(
                text(f"SELECT id, project_id, status FROM progress_reports WHERE id = :rid{_lock(db)}"),
                {"rid": report_id},
            ).mappings().first()
            if not report:
                raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy báo cáo")
            _require_project_member(db, int(report["project_id"]), user)
            if report["status"] != "SUBMITTED":
                raise _http(status.HTTP_400_BAD_REQUEST, "Chỉ có thể bổ sung đính kèm khi báo cáo đang chờ nhận xét")

            _insert_attachment(db, report_id, payload, saved_files)
            att = db.execute(
                text("""
                    SELECT id, report_id, kind, file_name, mime_type, file_size_bytes, url
                    FROM report_attachments
                    WHERE report_id = :rid
                    ORDER BY id DESC
                    LIMIT 1
                """),
                {"rid": report_id},
            ).mappings().first()
    except Exception:
        _cleanup_files(saved_files)
        raise
    return _serialize_attachment(dict(att))


@reports_router.post(
    "/{report_id}/attachments/upload",
    response_model=AttachmentOut,
    status_code=status.HTTP_201_CREATED,
    summary="Sinh viên tải tệp PDF/DOCX trực tiếp (multipart/form-data hoặc binary) lên báo cáo",
)
async def upload_report_attachment(
    report_id: int,
    request: Request,
    file_name: str | None = None,
    user: dict = Depends(require_roles("STUDENT")),
    db: Session = Depends(get_db),
):
    safe_name, mime_type, raw_bytes = await _extract_uploaded_file(request, file_name)
    saved_files: list[Path] = []
    try:
        with _writing(db):
            report = db.execute(
                text(f"SELECT id, project_id, status FROM progress_reports WHERE id = :rid{_lock(db)}"),
                {"rid": report_id},
            ).mappings().first()
            if not report:
                raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy báo cáo")
            _require_project_member(db, int(report["project_id"]), user)
            if report["status"] != "SUBMITTED":
                raise _http(status.HTTP_400_BAD_REQUEST, "Chỉ có thể tải thêm tệp khi báo cáo đang chờ nhận xét")

            rel_path, size_bytes, disk_path = _save_report_file(report_id, safe_name, raw_bytes)
            saved_files.append(disk_path)
            res = db.execute(
                text("""
                    INSERT INTO report_attachments (report_id, kind, file_name, storage_path, mime_type, file_size_bytes, url)
                    VALUES (:rid, 'FILE', :fname, :spath, :mime, :fsize, NULL)
                """),
                {"rid": report_id, "fname": safe_name, "spath": rel_path, "mime": mime_type, "fsize": size_bytes},
            )
            att_id = int(res.lastrowid)
            att = db.execute(
                text("SELECT id, report_id, kind, file_name, mime_type, file_size_bytes, url FROM report_attachments WHERE id = :aid"),
                {"aid": att_id},
            ).mappings().first()
    except Exception:
        _cleanup_files(saved_files)
        raise
    return _serialize_attachment(dict(att))


@attachments_router.delete("/{attachment_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Sinh viên gỡ đính kèm khỏi báo cáo chờ duyệt")
def delete_attachment(
    attachment_id: int,
    user: dict = Depends(require_roles("STUDENT")),
    db: Session = Depends(get_db),
):
    disk_to_remove: Path | None = None
    with _writing(db):
        row = db.execute(
            text(f"""
                SELECT a.id, a.kind, a.storage_path, r.project_id, r.status AS report_status
                FROM report_attachments a
                JOIN progress_reports r ON r.id = a.report_id
                WHERE a.id = :aid{_lock(db)}
            """),
            {"aid": attachment_id},
        ).mappings().first()
        if not row:
            raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy đính kèm")
        _require_project_member(db, int(row["project_id"]), user)
        if row["report_status"] != "SUBMITTED":
            raise _http(status.HTTP_400_BAD_REQUEST, "Không thể xóa đính kèm của báo cáo đã được nhận xét")
        db.execute(text("DELETE FROM report_attachments WHERE id = :aid"), {"aid": attachment_id})
        if row["kind"] == "FILE" and row["storage_path"]:
            root = _upload_root().resolve()
            candidate = (root / Path(row["storage_path"])).resolve()
            if not Path(row["storage_path"]).is_absolute() and candidate.is_relative_to(root):
                disk_to_remove = candidate
    if disk_to_remove:
        _cleanup_files([disk_to_remove])
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@attachments_router.get("/{attachment_id}/download", summary="Tải tệp đính kèm báo cáo (có kiểm tra phân quyền)")
def download_attachment(
    attachment_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = db.execute(
        text("""
            SELECT a.id, a.kind, a.file_name, a.storage_path, a.mime_type, r.project_id
            FROM report_attachments a
            JOIN progress_reports r ON r.id = a.report_id
            WHERE a.id = :aid
        """),
        {"aid": attachment_id},
    ).mappings().first()
    if not row:
        raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy đính kèm")

    project = _get_project_row(db, int(row["project_id"]))
    _require_project_view(db, project, user)
    if row["kind"] != "FILE" or not row["storage_path"]:
        raise _http(status.HTTP_400_BAD_REQUEST, "Đính kèm dạng liên kết không hỗ trợ tải tệp trực tiếp")

    file_path = _resolve_stored_file(row["storage_path"])
    return FileResponse(path=file_path, media_type=row["mime_type"], filename=row["file_name"])


@reports_router.post("/{report_id}/review", response_model=ReportOut, summary="GVHD duyệt hoặc yêu cầu chỉnh sửa báo cáo")
def review_report(
    report_id: int,
    payload: ReportReviewRequest,
    user: dict = Depends(require_roles("LECTURER")),
    db: Session = Depends(get_db),
):
    now = _now()
    with _writing(db):
        report = db.execute(
            text(f"""
                SELECT id, project_id, report_type, version_no, title, status
                FROM progress_reports
                WHERE id = :rid{_lock(db)}
            """),
            {"rid": report_id},
        ).mappings().first()
        if not report:
            raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy báo cáo")

        project_id = int(report["project_id"])
        project = _require_project_advisor(db, project_id, user, lock=True)
        if report["status"] != "SUBMITTED":
            raise _http(status.HTTP_400_BAD_REQUEST, "Báo cáo này đã được nhận xét trước đó")
        if payload.mark_eligible and report["report_type"] != "FINAL":
            raise _http(status.HTTP_400_BAD_REQUEST, "Chỉ có thể xác nhận đủ điều kiện bảo vệ khi duyệt báo cáo cuối kỳ (FINAL)")

        db.execute(
            text("""
                UPDATE progress_reports
                SET status = :decision, feedback = :feedback, reviewed_by = :uid, reviewed_at = :now
                WHERE id = :rid
            """),
            {
                "decision": payload.decision,
                "feedback": payload.feedback,
                "uid": user["id"],
                "now": now,
                "rid": report_id,
            },
        )

        if payload.mark_eligible and project["status"] != "ELIGIBLE_FOR_DEFENSE":
            db.execute(
                text("UPDATE thesis_projects SET status = 'ELIGIBLE_FOR_DEFENSE', updated_at = :now WHERE id = :pid"),
                {"now": now, "pid": project_id},
            )

        if payload.decision == "APPROVED":
            notif_title = "Báo cáo đã được duyệt"
            extra = " (Đồ án đã được xác nhận đủ điều kiện bảo vệ)" if payload.mark_eligible else ""
            notif_body = f"{user['full_name']} đã duyệt báo cáo \"{report['title']}\"{extra}"
        else:
            notif_title = "Báo cáo cần chỉnh sửa"
            notif_body = f"{user['full_name']} yêu cầu chỉnh sửa \"{report['title']}\": {payload.feedback}"

        _notify_members(db, project_id, "REPORT_REVIEWED", notif_title, notif_body, "PROGRESS_REPORT", report_id)
    return next(r for r in _fetch_reports(db, project_id) if r["id"] == report_id)
