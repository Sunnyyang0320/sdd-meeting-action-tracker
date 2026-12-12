"""Change 002 規格情境測試：逾期偵測與進階篩選。"""

import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from action_tracker import ActionItemStore

TODAY = date(2026, 12, 10)


class OverdueAndFiltersTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = ActionItemStore(Path(self.tmp.name) / "items.json")
        self.overdue = self.store.add("逾期任務", "Sunny", "2026-12-08")
        self.store.update_status(self.overdue.id, "in_progress")
        self.due_today = self.store.add("今日到期", "Sunny", "2026-12-10")
        self.future = self.store.add("未來任務", "Alex", "2026-12-13")
        self.done_late = self.store.add("已完成逾期", "Alex", "2026-12-01")
        self.store.update_status(self.done_late.id, "done")

    def tearDown(self):
        self.tmp.cleanup()

    # Requirement: 逾期偵測 ------------------------------------------------

    def test_overdue_days_counted(self):
        item = self.store.get(self.overdue.id)
        self.assertTrue(item.is_overdue(TODAY))
        self.assertEqual(item.days_overdue(TODAY), 2)

    def test_due_today_is_not_overdue(self):
        item = self.store.get(self.due_today.id)
        self.assertFalse(item.is_overdue(TODAY))
        self.assertTrue(item.is_due_today(TODAY))

    def test_done_item_never_overdue(self):
        item = self.store.get(self.done_late.id)
        self.assertFalse(item.is_overdue(TODAY))
        self.assertEqual(item.days_overdue(TODAY), 0)

    # Requirement: 進階篩選 ------------------------------------------------

    def test_list_overdue_only(self):
        result = self.store.list_items(overdue_only=True, today=TODAY)
        self.assertEqual([i.id for i in result], [self.overdue.id])

    def test_list_filter_by_owner(self):
        result = self.store.list_items(owner="Sunny", today=TODAY)
        self.assertEqual(
            [i.id for i in result], [self.overdue.id, self.due_today.id]
        )

    def test_list_due_within_days(self):
        result = self.store.list_items(due_within_days=3, today=TODAY)
        self.assertEqual(
            [i.id for i in result], [self.due_today.id, self.future.id]
        )

    def test_filters_combine_with_and(self):
        result = self.store.list_items(
            owner="Alex", overdue_only=True, today=TODAY
        )
        self.assertEqual(result, [])
        result = self.store.list_items(
            owner="Sunny", overdue_only=True, today=TODAY
        )
        self.assertEqual([i.id for i in result], [self.overdue.id])


if __name__ == "__main__":
    unittest.main()
