"""
DR10 / DR11 — Tái hiện và kiểm chứng sửa lỗi L3 (F-01 / 202416533-DR03-01-01):
PUT /api/periods/{period_id} (semesters.py:update_period) vi phạm quy tắc R2
(docs/sprint5_backlog.md:79) khi dời hoặc xóa mốc DEFENSE ra ngoài ngày hội đồng
bảo vệ đang hoạt động (status <> 'CANCELLED').
"""
import unittest
from datetime import date, timedelta

try:
    import test_sprint5 as _s5
except ImportError:
    from tests import test_sprint5 as _s5


class DR11PeriodDefenseMilestoneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _s5.Sprint5Tests.setUpClass()

    def setUp(self):
        self.fixture = _s5.Sprint5Tests(methodName="runTest")
        self.fixture.setUp()

    def tearDown(self):
        self.fixture.tearDown()

    def _period_payload(self, milestones: list[dict]) -> dict:
        return {
            "name": "Đợt ĐATN HK 2026.1",
            "description": "Cập nhật mốc bảo vệ kiểm thử R2",
            "milestones": milestones,
        }

    def test_update_period_rejects_moving_defense_milestone_outside_active_council(self):
        # Hội đồng HD01 đang được xếp vào self.fixture.day = today + 21 (DRAFT)
        self.fixture.create()
        new_start = (date.today() + timedelta(days=30)).isoformat() + "T00:00:00"
        new_end = (date.today() + timedelta(days=35)).isoformat() + "T23:59:59"

        code, data = self.fixture.call(
            _s5.STAFF,
            "PUT",
            "/api/periods/1",
            self._period_payload([
                {
                    "type": "DEFENSE",
                    "name": "Bảo vệ trước hội đồng",
                    "start_at": new_start,
                    "end_at": new_end,
                }
            ]),
        )
        self.assertEqual(code, 400, f"Kỳ vọng 400 khi dời mốc DEFENSE ra ngoài HĐ01, nhận {code}: {data}")
        self.assertIn("HD01", data["detail"])

    def test_update_period_rejects_removing_defense_milestone_when_active_council_exists(self):
        self.fixture.create()
        code, data = self.fixture.call(
            _s5.STAFF,
            "PUT",
            "/api/periods/1",
            self._period_payload([]),
        )
        self.assertEqual(code, 400, f"Kỳ vọng 400 khi xóa mốc DEFENSE lúc còn HĐ01, nhận {code}: {data}")
        self.assertIn("hội đồng bảo vệ", data["detail"])

    def test_update_period_allows_moving_defense_milestone_when_council_is_cancelled(self):
        council = self.fixture.create()
        cancel_code, cancel_data = self.fixture.call(_s5.STAFF, "POST", f"/api/councils/{council['id']}/cancel")
        self.assertEqual(cancel_code, 200, cancel_data)

        new_start = (date.today() + timedelta(days=30)).isoformat() + "T00:00:00"
        new_end = (date.today() + timedelta(days=35)).isoformat() + "T23:59:59"
        code, data = self.fixture.call(
            _s5.STAFF,
            "PUT",
            "/api/periods/1",
            self._period_payload([
                {
                    "type": "DEFENSE",
                    "name": "Bảo vệ trước hội đồng",
                    "start_at": new_start,
                    "end_at": new_end,
                }
            ]),
        )
        self.assertEqual(code, 200, data)


if __name__ == "__main__":
    unittest.main()
