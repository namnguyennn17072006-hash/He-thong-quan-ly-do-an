from pathlib import Path

from fastapi import APIRouter, FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.routes.announcements import router as announcements_router
from app.api.routes.auth import router as auth_router
from app.api.routes.defense import councils_router, defense_router, grading_router
from app.api.routes.meetings import meetings_router, rooms_router
from app.api.routes.progress import progress_router
from app.api.routes.projects import (
    attachments_router,
    milestones_router,
    projects_router,
    reports_router,
    tasks_router,
)
from app.api.routes.semesters import periods_router, router as semesters_router
from app.api.routes.topics import assignments_router, registrations_router, topics_router
from app.api.routes.users import router as users_router

app = FastAPI(
    title="Hệ thống quản lý đồ án",
    description="API backend phục vụ hệ thống quản lý đồ án tốt nghiệp.",
    version="1.0.0",
)

api_router = APIRouter(prefix="/api")
api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(semesters_router)
api_router.include_router(periods_router)
api_router.include_router(announcements_router)
api_router.include_router(topics_router)          # Sprint 3: đề tài (S3.1, S3.2)
api_router.include_router(registrations_router)   # Sprint 3: nguyện vọng (S3.2, S3.3)
api_router.include_router(assignments_router)     # Sprint 3: CNBM phân công SV chưa có đề tài (PB-09)
api_router.include_router(projects_router)        # Sprint 4: đồ án, mốc tiến độ, công việc, báo cáo (US3.1, US3.2)
api_router.include_router(milestones_router)      # Sprint 4: sửa/xóa mốc tiến độ
api_router.include_router(tasks_router)           # Sprint 4: sửa/cập nhật trạng thái/xóa công việc
api_router.include_router(reports_router)         # Sprint 4: nhận xét báo cáo, đính kèm bổ sung
api_router.include_router(attachments_router)     # Sprint 4: tải/xóa tệp đính kèm báo cáo
api_router.include_router(rooms_router)           # Sprint 4: danh sách phòng họp (US3.3)
api_router.include_router(meetings_router)        # Sprint 4: khung lịch họp 1-1 & đặt lịch (US3.3)
api_router.include_router(progress_router)        # Sprint 4: khối trọng tâm tiến độ trang Tổng quan (S4.4-2)
api_router.include_router(councils_router)        # Sprint 5: hội đồng bảo vệ, chốt lịch, bảng điểm, chốt điểm (S5.1, S5.3)
api_router.include_router(defense_router)         # Sprint 5: lịch bảo vệ của sinh viên / giảng viên (S5.2)
api_router.include_router(grading_router)         # Sprint 5: phiếu điểm hướng dẫn / phản biện / bảo vệ (S5.3)
app.include_router(api_router)

# Keep /api/v1 aliases hidden from docs for backwards compatibility.
v1_compat_router = APIRouter(prefix="/api/v1", include_in_schema=False)
v1_compat_router.include_router(auth_router)
v1_compat_router.include_router(semesters_router)
app.include_router(v1_compat_router)


@app.get("/health", tags=["Health"])
def health_check():
    """Return service liveness status."""
    return {"status": "ok"}


frontend_dir = Path(__file__).resolve().parents[2] / "frontend"
if frontend_dir.is_dir():
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")
