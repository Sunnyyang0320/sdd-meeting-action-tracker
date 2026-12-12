"""Change 001 規格情境測試：每個 Scenario 至少一項測試。"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from action_tracker import ActionItemStore
from action_tracker.models import TransitionError, ValidationError
from action_tracker.store import ItemNotFoundError


class CoreActionItemsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data_path = Path(self.tmp.name) / "action_items.json"
        self.store = ActionItemStore(self.data_path)

    def tearDown(self):
        self.tmp.cleanup()

    # Requirement: 新增行動項目 -------------------------------------------

    def test_add_item_success(self):
        item = self.store.add("準備鋼板需求單回覆", "Sunny", "2026-12-20")
        self.assertGreater(item.id, 0)
        self.assertEqual(item.status, "todo")
        self.assertEqual([i.id for i in self.store.list_items()], [item.id])

    def test_add_item_rejects_blank_title(self):
        with self.assertRaises(ValidationError):
            self.store.add("   ", "Sunny", "2026-12-20")
        self.assertEqual(self.store.list_items(), [])

    def test_add_item_rejects_bad_due_date(self):
        with self.assertRaises(ValidationError):
            self.store.add("任務", "Sunny", "12/20")
        self.assertEqual(self.store.list_items(), [])

    # Requirement: 列出行動項目 -------------------------------------------

    def test_list_sorted_by_due_date(self):
        self.store.add("較晚的", "A", "2026-12-25")
        self.store.add("最早的", "B", "2026-12-15")
        self.store.add("中間的", "C", "2026-12-20")
        titles = [i.title for i in self.store.list_items()]
        self.assertEqual(titles, ["最早的", "中間的", "較晚的"])

    def test_list_filter_by_status(self):
        a = self.store.add("任務一", "A", "2026-12-15")
        self.store.add("任務二", "B", "2026-12-16")
        self.store.update_status(a.id, "in_progress")
        result = self.store.list_items(status="in_progress")
        self.assertEqual([i.id for i in result], [a.id])

    # Requirement: 狀態轉移規則 -------------------------------------------

    def test_status_progression(self):
        item = self.store.add("任務", "A", "2026-12-15")
        self.store.update_status(item.id, "in_progress")
        self.assertEqual(self.store.get(item.id).status, "in_progress")
        self.store.update_status(item.id, "done")
        self.assertEqual(self.store.get(item.id).status, "done")

    def test_done_is_terminal(self):
        item = self.store.add("任務", "A", "2026-12-15")
        self.store.update_status(item.id, "done")
        with self.assertRaises(TransitionError):
            self.store.update_status(item.id, "todo")
        self.assertEqual(self.store.get(item.id).status, "done")

    def test_update_missing_id_raises(self):
        with self.assertRaises(ItemNotFoundError):
            self.store.update_status(999, "done")

    # Requirement: 刪除行動項目 -------------------------------------------

    def test_deleted_id_not_reused(self):
        self.store.add("任務一", "A", "2026-12-15")
        second = self.store.add("任務二", "B", "2026-12-16")
        self.store.delete(second.id)
        third = self.store.add("任務三", "C", "2026-12-17")
        self.assertNotEqual(third.id, second.id)

    # Requirement: 資料持久化 ---------------------------------------------

    def test_data_survives_reopen(self):
        self.store.add("任務", "A", "2026-12-15")
        reopened = ActionItemStore(self.data_path)
        self.assertEqual(len(reopened.list_items()), 1)
        nxt = reopened.add("第二筆", "B", "2026-12-16")
        self.assertEqual(nxt.id, 2)


if __name__ == "__main__":
    unittest.main()
