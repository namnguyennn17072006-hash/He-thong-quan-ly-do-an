from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.api.routes.projects import _get_final_window
from app.api.routes.topics import _now
from app.core.strategies.progress_summary import resolve_progress_summary_strategy
from app.db.session import get_db
from app.repositories.semester_repository import SemesterRepository
from app.schemas.progress import ProgressSummaryOut

progress_router = APIRouter(prefix="/progress", tags=["Tiến độ & Tổng quan"])


@progress_router.get("/summary", response_model=ProgressSummaryOut, summary="Tổng hợp trọng tâm tiến độ cho trang Tổng quan (S4.4-2)")
def get_progress_summary(
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    now = _now()
    period = SemesterRepository(db).get_current_period()
    final_window = _get_final_window(db, period["id"], now) if period is not None else None
    strategy = resolve_progress_summary_strategy(set(user["roles"]))
    return strategy.build_summary(db, user, period, final_window, now)
