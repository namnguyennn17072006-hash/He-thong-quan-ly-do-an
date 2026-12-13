from abc import ABC, abstractmethod
import calendar
from datetime import date, timedelta


def _add_months(start: date, months: int) -> date:
    total_months = start.month - 1 + months
    year = start.year + total_months // 12
    month = total_months % 12 + 1
    day = min(start.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


class MilestoneScheduleStrategy(ABC):
    """Giao diện Strategy sinh lịch hạn mốc tiến độ hàng loạt (WEEKLY / MONTHLY)."""

    @property
    @abstractmethod
    def milestone_type(self) -> str:
        """Loại mốc tiến độ tương ứng ('WEEKLY' hoặc 'MONTHLY')."""

    @property
    @abstractmethod
    def default_prefix(self) -> str:
        """Tiền tố tên mốc mặc định khi giảng viên không nhập riêng."""

    @property
    @abstractmethod
    def period_label(self) -> str:
        """Nhãn mô tả chu kỳ hiển thị trong thông báo."""

    @abstractmethod
    def compute_due_date(self, start_date: date, offset: int) -> date:
        """Tính ngày hạn cho mốc thứ `offset` (0-based) tính từ `start_date`."""


class WeeklyMilestoneStrategy(MilestoneScheduleStrategy):
    """Chiến lược tạo mốc tiến độ theo chu kỳ tuần (+7 ngày mỗi mốc)."""

    @property
    def milestone_type(self) -> str:
        return "WEEKLY"

    @property
    def default_prefix(self) -> str:
        return "Tuần"

    @property
    def period_label(self) -> str:
        return "tuần"

    def compute_due_date(self, start_date: date, offset: int) -> date:
        return start_date + timedelta(days=7 * offset)


class MonthlyMilestoneStrategy(MilestoneScheduleStrategy):
    """Chiến lược tạo mốc tiến độ theo chu kỳ tháng (giữ đúng ngày cuối tháng hợp lệ)."""

    @property
    def milestone_type(self) -> str:
        return "MONTHLY"

    @property
    def default_prefix(self) -> str:
        return "Tháng"

    @property
    def period_label(self) -> str:
        return "tháng"

    def compute_due_date(self, start_date: date, offset: int) -> date:
        return _add_months(start_date, offset)


_MILESTONE_STRATEGIES: dict[str, MilestoneScheduleStrategy] = {
    "WEEKLY": WeeklyMilestoneStrategy(),
    "MONTHLY": MonthlyMilestoneStrategy(),
}


def get_milestone_schedule_strategy(milestone_type: str) -> MilestoneScheduleStrategy:
    """Chọn chiến lược lập lịch mốc tiến độ theo `milestone_type`."""
    strategy = _MILESTONE_STRATEGIES.get(milestone_type.upper())
    if strategy is None:
        raise ValueError(f"Không hỗ trợ chiến lược tạo mốc hàng loạt cho loại '{milestone_type}'")
    return strategy
