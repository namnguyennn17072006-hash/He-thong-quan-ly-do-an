import base64
import calendar
from datetime import date, datetime, timedelta
from email.parser import BytesParser
from email.policy import default as email_policy
import json
from pathlib import Path
import re
from typing import Literal
from urllib.parse import unquote
from uuid import uuid4

from fastapi import APIRouter, Depends, Query, Request, Response, status
from fastapi.responses import FileResponse
from pydantic import ValidationError
from sqlalchemy import bindparam, text
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_roles
from app.api.routes.topics import _http, _lock, _notify, _now, _writing
from app.core.config import settings
from app.db.session import get_db
from app.schemas.project import (
    AttachmentOut,
    FinalWindowOut,
    MAX_ATTACHMENT_BYTES,
    MilestoneOut,
    ProjectDetailOut,
    ProjectListOut,
    ProjectMilestoneBulkRequest,
    ProjectMilestoneSaveRequest,
    ProjectStatusUpdateRequest,
    ProjectSummaryStatsOut,
    ReportAttachmentIn,
    ReportCreateRequest,
    ReportOut,
    ReportReviewRequest,
    TaskOut,
    TaskSaveRequest,
    TaskStatusUpdateRequest,
    TaskUpdateRequest,
    URL_RE,
    clean_text,
    validate_attachment_file_bytes,
)

projects_router = APIRouter(prefix="/projects", tags=["Đồ án & Tiến độ"])
milestones_router = APIRouter(prefix="/milestones", tags=["Đồ án & Tiến độ"])
tasks_router = APIRouter(prefix="/tasks", tags=["Đồ án & Tiến độ"])
reports_router = APIRouter(prefix="/reports", tags=["Báo cáo tiến độ"])
attachments_router = APIRouter(prefix="/attachments", tags=["Báo cáo tiến độ"])


# ---------------------------------------------------------------------
# Helpers dùng chung cho Sprint 4 (tương thích MySQL & SQLite)
# ---------------------------------------------------------------------
def _parse_dt(value: datetime | str | None) -> datetime | None:
    if value is None or isinstance(value, datetime):
        return value
    return datetime.fromisoformat(str(value).replace(" ", "T"))


def _parse_date(value: date | datetime | str | None) -> date | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value)[:10])


def _add_months(start: date, months: int) -> date:
    total_months = start.month - 1 + months
    year = start.year + total_months // 12
    month = total_months % 12 + 1
    day = min(start.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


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
    """Giải quyết đường dẫn lưu trữ an toàn (hỗ trợ cả prefix `uploads/` cũ trong seed)."""
    root = _upload_root().resolve()
    normalized = storage_path.strip().lstrip("/")
    if Path(storage_path).is_absolute():
        raise _http(status.HTTP_400_BAD_REQUEST, "Đường dẫn tệp không hợp lệ")

    candidates = [normalized]
    if normalized.startswith("uploads/"):
        candidates.append(normalized.removeprefix("uploads/"))

    for rel in candidates:
        target = (root / rel).resolve()
        if not target.is_relative_to(root):
            raise _http(status.HTTP_403_FORBIDDEN, "Không được phép truy cập tệp ngoài vùng lưu trữ")
        if target.is_file():
            return target
    raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy tệp đính kèm trên máy chủ")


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


def _get_final_window(db: Session, period_id: int | None, now: datetime | None = None) -> dict:
    """Thông tin mốc nộp báo cáo cuối kỳ (`REPORT_SUBMISSION`) của đợt."""
    if period_id is None:
        return {"name": None, "start_at": None, "end_at": None, "is_open": False}
    row = db.execute(
        text("""
            SELECT name, start_at, end_at
            FROM period_milestones
            WHERE period_id = :pid AND type = 'REPORT_SUBMISSION'
            ORDER BY id ASC
            LIMIT 1
        """),
        {"pid": period_id},
    ).mappings().first()
    if not row:
        return {"name": None, "start_at": None, "end_at": None, "is_open": False}
    start = _parse_dt(row["start_at"])
    end = _parse_dt(row["end_at"])
    cur = now or _now()
    is_open = bool(start is not None and end is not None and start <= cur <= end)
    return {"name": row["name"], "start_at": start, "end_at": end, "is_open": is_open}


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


def _compute_report_is_late(report: dict, final_end_at: datetime | None) -> bool:
    submitted_dt = _parse_dt(report["submitted_at"])
    if submitted_dt is None:
        return False
    if report["report_type"] == "PROGRESS":
        due_d = _parse_date(report.get("milestone_due_date"))
        return bool(due_d is not None and submitted_dt.date() > due_d)
    if final_end_at is not None:
        return bool(submitted_dt > final_end_at)
    return False


def _attach_report_children(db: Session, reports: list[dict], final_end_at: datetime | None) -> list[dict]:
    for rep in reports:
        rep["is_late"] = _compute_report_is_late(rep, final_end_at)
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


def _fetch_reports(
    db: Session,
    project_id: int,
    *,
    report_type: str | None = None,
    milestone_id: int | None = None,
    period_id: int | None = None,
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
            SELECT pr.id, pr.project_id, pr.milestone_id,
                   pm.title AS milestone_title, pm.due_date AS milestone_due_date,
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
    if period_id is None and reports:
        period_id = db.execute(text("SELECT period_id FROM thesis_projects WHERE id = :pid"), {"pid": project_id}).scalar()
    final_end_at = _get_final_window(db, int(period_id))["end_at"] if period_id is not None else None
    return _attach_report_children(db, reports, final_end_at)


def _fetch_single_report(db: Session, report_id: int) -> dict:
    row = db.execute(
        text("""
            SELECT pr.id, pr.project_id, pr.milestone_id,
                   pm.title AS milestone_title, pm.due_date AS milestone_due_date,
                   pr.report_type, pr.version_no, pr.submitted_by, sub.full_name AS submitted_by_name,
                   pr.title, pr.content, pr.status, pr.feedback,
                   pr.reviewed_by, rev.full_name AS reviewed_by_name,
                   pr.reviewed_at, pr.submitted_at, p.period_id
            FROM progress_reports pr
            JOIN thesis_projects p ON p.id = pr.project_id
            JOIN users sub ON sub.id = pr.submitted_by
            LEFT JOIN users rev ON rev.id = pr.reviewed_by
            LEFT JOIN project_milestones pm ON pm.id = pr.milestone_id
            WHERE pr.id = :rid
        """),
        {"rid": report_id},
    ).mappings().first()
    if not row:
        raise _http(status.HTTP_404_NOT_FOUND, "Không tìm thấy báo cáo")
    rep = dict(row)
    period_id = rep.pop("period_id", None)
    final_end_at = _get_final_window(db, int(period_id))["end_at"] if period_id is not None else None
    return _attach_report_children(db, [rep], final_end_at)[0]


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


def _insert_file_bytes(
    db: Session,
    report_id: int,
    file_name: str,
    mime_type: str,
    raw_bytes: bytes,
    saved_files: list[Path],
) -> None:
    rel_path, size_bytes, disk_path = _save_report_file(report_id, file_name, raw_bytes)
    saved_files.append(disk_path)
    db.execute(
        text("""
            INSERT INTO report_attachments (report_id, kind, file_name, storage_path, mime_type, file_size_bytes, url)
            VALUES (:rid, 'FILE', :fname, :spath, :mime, :fsize, NULL)
        """),
        {"rid": report_id, "fname": file_name, "spath": rel_path, "mime": mime_type, "fsize": size_bytes},
    )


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
    _insert_file_bytes(db, report_id, att.file_name or "attachment.pdf", att.mime_type or "application/pdf", raw_bytes, saved_files)


def _validate_part_file_or_http(raw_name: str, part_mime: str | None, data: bytes) -> tuple[str, str, bytes]:
    if len(data) > MAX_ATTACHMENT_BYTES:
        raise _http(413, "Dung lượng tệp vượt quá giới hạn tối đa 20 MB")
    try:
        safe_name, expected_mime = validate_attachment_file_bytes(raw_name, part_mime, data)
    except ValueError as exc:
        raise _http(422, str(exc)) from exc
    return safe_name, expected_mime, data


async def _extract_uploaded_file(request: Request, file_name_param: str | None) -> tuple[str, str, bytes]:
    """Tách tệp từ multipart/form-data (stdlib) hoặc binary body, kiểm tra nội dung thực PDF/DOCX."""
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

    return _validate_part_file_or_http(raw_name, part_mime, data)


async def _parse_report_submission(request: Request) -> tuple[ReportCreateRequest, list[tuple[str, str, bytes]]]:
    """Đọc payload tạo báo cáo từ JSON (`ReportCreateRequest`) hoặc `multipart/form-data`."""
    content_type = request.headers.get("content-type", "")
    lower_ct = content_type.lower()

    if not lower_ct.startswith("multipart/form-data"):
        try:
            raw_json = await request.json()
            payload = ReportCreateRequest.model_validate(raw_json)
        except ValidationError as exc:
            first_msg = exc.errors()[0].get("msg", "Dữ liệu báo cáo không hợp lệ")
            raise _http(422, first_msg.removeprefix("Value error, ")) from exc
        except Exception as exc:
            raise _http(422, "Dữ liệu JSON gửi lên không hợp lệ") from exc
        return payload, []

    cl_header = request.headers.get("content-length")
    if cl_header and cl_header.isdigit() and int(cl_header) > 105 * 1024 * 1024:
        raise _http(413, "Tổng dung lượng tệp tải lên quá lớn")

    body = await request.body()
    header = f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n".encode("latin-1", errors="ignore")
    msg = BytesParser(policy=email_policy).parsebytes(header + body)
    if not msg.is_multipart():
        raise _http(status.HTTP_400_BAD_REQUEST, "Dữ liệu multipart không hợp lệ")

    fields: dict[str, list[str]] = {}
    parsed_files: list[tuple[str, str, bytes]] = []
    for part in msg.iter_parts():
        fname = part.get_filename()
        if fname:
            raw_name = unquote(fname).strip()
            part_mime = part.get_content_type().lower() if "content-type" in part else None
            data = part.get_payload(decode=True) or b""
            parsed_files.append(_validate_part_file_or_http(raw_name, part_mime, data))
        else:
            field_name = part.get_param("name", header="content-disposition")
            if field_name:
                raw_field = part.get_payload(decode=True)
                field_text = (
                    raw_field.decode("utf-8", errors="replace")
                    if isinstance(raw_field, bytes)
                    else str(part.get_payload() or "")
                ).strip()
                fields.setdefault(field_name, []).append(field_text)

    links: list[ReportAttachmentIn] = []
    raw_link_values = fields.get("links", []) + fields.get("link", []) + fields.get("url", [])
    for val in raw_link_values:
        if not val:
            continue
        if val.startswith("["):
            try:
                arr = json.loads(val)
            except Exception as exc:
                raise _http(422, "Danh sách liên kết (links) không đúng định dạng JSON") from exc
            if not isinstance(arr, list):
                raise _http(422, "Danh sách liên kết (links) phải là mảng URL")
            for item in arr:
                u = item.get("url") if isinstance(item, dict) else str(item)
                try:
                    links.append(ReportAttachmentIn(kind="LINK", url=u))
                except ValidationError as exc:
                    raise _http(422, exc.errors()[0].get("msg", "Liên kết không hợp lệ").removeprefix("Value error, ")) from exc
        else:
            try:
                links.append(ReportAttachmentIn(kind="LINK", url=val))
            except ValidationError as exc:
                raise _http(422, exc.errors()[0].get("msg", "Liên kết không hợp lệ").removeprefix("Value error, ")) from exc

    if len(parsed_files) + len(links) > 10:
        raise _http(422, "Tối đa 10 tệp hoặc liên kết đính kèm cho mỗi báo cáo")
    if not parsed_files and not links:
        raise _http(422, "Báo cáo phải có ít nhất một tệp hoặc liên kết đính kèm")

    raw_mid = (fields.get("milestone_id") or [None])[0]
    milestone_id: int | None = None
    if raw_mid:
        try:
            milestone_id = int(raw_mid)
        except ValueError as exc:
            raise _http(422, "Mã mốc tiến độ không hợp lệ") from exc

    report_type = ((fields.get("report_type") or ["PROGRESS"])[0] or "PROGRESS").upper()
    if report_type not in ("PROGRESS", "FINAL"):
        raise _http(422, "Loại báo cáo phải là PROGRESS hoặc FINAL")
    if report_type == "PROGRESS" and milestone_id is None:
        raise _http(422, "Báo cáo tiến độ (PROGRESS) phải gắn với một mốc tiến độ")
    if report_type == "FINAL" and milestone_id is not None:
        raise _http(422, "Báo cáo cuối kỳ (FINAL) không gắn với mốc tiến độ cụ thể")

    try:
        title = clean_text((fields.get("title") or [""])[0], "Tiêu đề báo cáo", required=True, min_len=3, max_len=200) or ""
        content = clean_text((fields.get("content") or [None])[0], "Nội dung báo cáo", required=False, max_len=20000)
    except ValueError as exc:
        raise _http(422, str(exc)) from exc

    # Tạo bản ReportCreateRequest giả chỉ chứa metadata + links; parsed_files được chèn riêng
    meta = ReportCreateRequest.model_construct(
        milestone_id=milestone_id,
        report_type=report_type,
        title=title,
        content=content,
        attachments=links,
    )
    return meta, parsed_files


# =====================================================================
# US3.1 — Danh sách đồ án, chi tiết & trạng thái đủ điều kiện bảo vệ
# =====================================================================
def _query_project_summaries(db: Session, where_sql: str, params: dict[str, object]) -> list[dict]:
    """Lấy danh sách đồ án kèm thành viên, đếm mốc/công việc quá hạn và báo cáo chờ duyệt."""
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
        return []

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
    pending_report_counts: dict[int, int] = {pid: 0 for pid in pids}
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
        if rep["status"] == "SUBMITTED":
            pending_report_counts[pid] += 1
        if rep["report_type"] == "FINAL" and rep["status"] == "APPROVED":
            has_approved_final[pid] = True

    for p in projects:
        pid = p["id"]
        p["members"] = members_map[pid]
        p["milestone_count"] = ms_counts.get(pid, 0)
        p["task_total"] = task_totals[pid]
        p["task_done_count"] = task_done_counts[pid]
        p["overdue_task_count"] = task_overdue_counts[pid]
        p["pending_report_count"] = pending_report_counts[pid]
        p["latest_report_status"] = latest_report_status.get(pid)
        p["has_approved_final"] = has_approved_final[pid]

    return projects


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
    period = _resolve_period(db, period_id, all_periods)
    final_window = _get_final_window(db, period["id"]) if period is not None else None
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
    projects = _query_project_summaries(db, where_sql, params)
    return {"period": period, "final_window": final_window, "projects": projects}


@projects_router.get("/me", response_model=ProjectDetailOut, summary="Đồ án của sinh viên đang đăng nhập trong đợt hiện tại")
def get_my_project(
    user: dict = Depends(require_roles("STUDENT")),
    db: Session = Depends(get_db),
):
    period = _resolve_period(db, None, False)
    pid = db.execute(
        text("""
            SELECT p.id
            FROM thesis_project_members m
            JOIN thesis_projects p ON p.id = m.project_id
            WHERE m.student_id = :sid AND p.period_id = :pid AND p.status <> 'CANCELLED'
            ORDER BY p.id DESC
            LIMIT 1
        """),
        {"sid": user["id"], "pid": period["id"]},
    ).scalar()
    if pid is None:
        raise _http(status.HTTP_404_NOT_FOUND, "Bạn chưa có đề tài trong đợt đồ án hiện tại")
    return get_project_detail(int(pid), user, db)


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
    reports = _fetch_reports(db, project_id, period_id=int(project["period_id"]))
    final_window = _get_final_window(db, int(project["period_id"]))

    task_total = len(tasks)
    task_todo = sum(1 for tk in tasks if tk["status"] == "TODO")
    task_in_progress = sum(1 for tk in tasks if tk["status"] == "IN_PROGRESS")
    task_done = sum(1 for tk in tasks if tk["status"] == "DONE")
    task_overdue = sum(1 for tk in tasks if tk["is_overdue"])
    completion_percent = round((task_done / task_total) * 100.0, 2) if task_total else 0.0
    pending_report_count = sum(1 for r in reports if r["status"] == "SUBMITTED")
    has_approved_final = any(r["report_type"] == "FINAL" and r["status"] == "APPROVED" for r in reports)

    return {
        **project,
        "final_window": final_window,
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
            pending_report_count=pending_report_count,
            has_approved_final=has_approved_final,
        ),
    }


@projects_router.get("/{project_id}/final-window", response_model=FinalWindowOut, summary="Khung thời gian nộp báo cáo cuối kỳ của đồ án")
def get_project_final_window(
    project_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _get_project_row(db, project_id)
    _require_project_view(db, project, user)
    return _get_final_window(db, int(project["period_id"]))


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
                    "PROJECT",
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
        _require_project_advisor(db, project_id, user, lock=True)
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
            "PROJECT_MILESTONE",
            milestone_id,
        )
    return next(m for m in _fetch_milestones(db, project_id) if m["id"] == milestone_id)


@projects_router.post(
    "/{project_id}/milestones/bulk",
    response_model=list[MilestoneOut],
    status_code=status.HTTP_201_CREATED,
    summary="GVHD tạo hàng loạt 1–20 mốc tiến độ theo tuần hoặc tháng (R3)",
)
def bulk_create_milestones(
    project_id: int,
    payload: ProjectMilestoneBulkRequest,
    user: dict = Depends(require_roles("LECTURER")),
    db: Session = Depends(get_db),
):
    now = _now()
    prefix = payload.title_prefix or ("Tuần" if payload.milestone_type == "WEEKLY" else "Tháng")
    created_ids: list[int] = []
    with _writing(db):
        _require_project_advisor(db, project_id, user, lock=True)
        max_sort = int(
            db.execute(
                text("SELECT COALESCE(MAX(sort_order), 0) FROM project_milestones WHERE project_id = :pid"),
                {"pid": project_id},
            ).scalar()
            or 0
        )
        for i in range(payload.count):
            due_date = (
                payload.start_date + timedelta(days=7 * i)
                if payload.milestone_type == "WEEKLY"
                else _add_months(payload.start_date, i)
            )
            title = f"{prefix} {payload.start_index + i}"
            res = db.execute(
                text("""
                    INSERT INTO project_milestones (
                        project_id, title, description, milestone_type, due_date, sort_order,
                        created_by, created_at, updated_at
                    )
                    VALUES (:pid, :title, :desc, :mtype, :due, :sort, :uid, :now, :now)
                """),
                {
                    "pid": project_id,
                    "title": title[:200],
                    "desc": payload.description,
                    "mtype": payload.milestone_type,
                    "due": due_date,
                    "sort": max_sort + i + 1,
                    "uid": user["id"],
                    "now": now,
                },
            )
            created_ids.append(int(res.lastrowid))

        _notify_members(
            db,
            project_id,
            "MILESTONE_CREATED",
            f"GVHD đã tạo {payload.count} mốc tiến độ mới",
            f"{user['full_name']} vừa thiết lập {payload.count} mốc theo {'tuần' if payload.milestone_type == 'WEEKLY' else 'tháng'} từ {payload.start_date.isoformat()}",
            "PROJECT",
            project_id,
        )
    created_set = set(created_ids)
    return [m for m in _fetch_milestones(db, project_id) if m["id"] in created_set]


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


@milestones_router.delete("/{milestone_id}", status_code=status.HTTP_204_NO_CONTENT, summary="GVHD xóa mốc tiến độ (xóa kèm task nếu chưa có báo cáo — R5)")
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

        # Xóa rõ ràng các task gắn với mốc để đảm bảo nhất quán trên cả SQLite và MySQL (R5)
        db.execute(text("DELETE FROM tasks WHERE milestone_id = :mid"), {"mid": milestone_id})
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


@tasks_router.patch("/{task_id}/status", response_model=TaskOut, summary="Sinh viên hoặc GVHD cập nhật trạng thái công việc (Q2/R6)")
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
            if task["status"] == "DONE" and payload.status != "DONE":
                raise _http(status.HTTP_403_FORBIDDEN, "Chỉ giảng viên hướng dẫn mới có quyền mở lại công việc đã hoàn thành")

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
    return _fetch_reports(
        db,
        project_id,
        report_type=report_type,
        milestone_id=milestone_id,
        period_id=int(project["period_id"]),
    )


@reports_router.get("/{report_id}", response_model=ReportOut, summary="Chi tiết một báo cáo kèm danh sách đính kèm")
def get_report_detail(
    report_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = _fetch_single_report(db, report_id)
    project = _get_project_row(db, int(report["project_id"]))
    _require_project_view(db, project, user)
    return report


@projects_router.post(
    "/{project_id}/reports",
    response_model=ReportOut,
    status_code=status.HTTP_201_CREATED,
    summary="Sinh viên nộp báo cáo tiến độ hoặc báo cáo cuối kỳ",
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {
                "application/json": {"schema": ReportCreateRequest.model_json_schema()},
                "multipart/form-data": {
                    "schema": {
                        "type": "object",
                        "properties": {
                            "milestone_id": {"type": "integer"},
                            "report_type": {"type": "string", "enum": ["PROGRESS", "FINAL"]},
                            "title": {"type": "string"},
                            "content": {"type": "string"},
                            "links": {"type": "string"},
                            "files": {"type": "array", "items": {"type": "string", "format": "binary"}},
                        },
                        "required": ["title"],
                    }
                },
            },
        }
    },
)
async def submit_project_report(
    project_id: int,
    request: Request,
    user: dict = Depends(require_roles("STUDENT")),
    db: Session = Depends(get_db),
):
    """
    Nộp báo cáo (Q11: chỉ nộp lại khi bản mới nhất là `REVISION_REQUESTED`; R7: bắt buộc ≥ 1 đính kèm;
    Q15/R11: báo cáo `FINAL` chỉ nộp trong mốc `REPORT_SUBMISSION`).
    Hỗ trợ cả JSON (`application/json`) và `multipart/form-data`.
    """
    payload, multipart_files = await _parse_report_submission(request)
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

            if payload.report_type == "FINAL":
                fw = _get_final_window(db, int(project["period_id"]), now)
                if not fw["is_open"]:
                    if fw["start_at"] is None:
                        raise _http(status.HTTP_400_BAD_REQUEST, "Đợt đồ án chưa thiết lập mốc thời gian nộp báo cáo cuối kỳ")
                    raise _http(
                        status.HTTP_400_BAD_REQUEST,
                        f"Ngoài thời gian nộp báo cáo cuối kỳ (mở từ {fw['start_at'].strftime('%d/%m/%Y %H:%M')} đến {fw['end_at'].strftime('%d/%m/%Y %H:%M')})",
                    )

            mkey = payload.milestone_id or 0
            latest = db.execute(
                text("""
                    SELECT id, version_no, status
                    FROM progress_reports
                    WHERE project_id = :pid AND report_type = :rtype AND COALESCE(milestone_id, 0) = :mkey
                    ORDER BY version_no DESC, id DESC
                    LIMIT 1
                """),
                {"pid": project_id, "rtype": payload.report_type, "mkey": mkey},
            ).mappings().first()

            if latest is not None:
                if latest["status"] == "SUBMITTED":
                    raise _http(status.HTTP_409_CONFLICT, "Báo cáo hiện tại đang chờ giảng viên duyệt, chưa thể nộp lại")
                if latest["status"] == "APPROVED":
                    raise _http(status.HTTP_409_CONFLICT, "Báo cáo đã được duyệt, không cần nộp phiên bản mới")
                next_version = int(latest["version_no"]) + 1
            else:
                next_version = 1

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

            for fname, mime, data in multipart_files:
                _insert_file_bytes(db, report_id, fname, mime, data, saved_files)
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

    return _fetch_single_report(db, report_id)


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
                SELECT a.id, a.report_id, a.kind, a.storage_path, r.project_id, r.status AS report_status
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

        remaining = int(
            db.execute(
                text("SELECT COUNT(*) FROM report_attachments WHERE report_id = :rid AND id <> :aid"),
                {"rid": row["report_id"], "aid": attachment_id},
            ).scalar()
            or 0
        )
        if remaining < 1:
            raise _http(status.HTTP_400_BAD_REQUEST, "Báo cáo phải giữ lại ít nhất một tệp hoặc liên kết đính kèm")

        db.execute(text("DELETE FROM report_attachments WHERE id = :aid"), {"aid": attachment_id})
        if row["kind"] == "FILE" and row["storage_path"]:
            root = _upload_root().resolve()
            candidate = (root / Path(row["storage_path"])).resolve()
            if not Path(row["storage_path"]).is_absolute() and candidate.is_relative_to(root):
                disk_to_remove = candidate
    if disk_to_remove:
        _cleanup_files([disk_to_remove])
    return Response(status_code=status.HTTP_204_NO_CONTENT)


def _serve_attachment_download(attachment_id: int, user: dict, db: Session) -> FileResponse:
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


@attachments_router.get("/{attachment_id}", summary="Tải tệp đính kèm báo cáo")
def get_attachment_file(
    attachment_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _serve_attachment_download(attachment_id, user, db)


@attachments_router.get("/{attachment_id}/download", summary="Tải tệp đính kèm báo cáo (có kiểm tra phân quyền)")
def download_attachment(
    attachment_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _serve_attachment_download(attachment_id, user, db)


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
    return _fetch_single_report(db, report_id)
