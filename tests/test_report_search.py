"""Change 003 規格情境測試：關鍵字搜尋與週報匯出。"""

import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from action_tracker import ActionItemStore
from action_tracker.models import ValidationError
from action_tracker.report import weekly_report

TODAY = date(2026, 12, 10)


class SearchAndReportTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = ActionItemStore(Path(self.tmp.name) / "items.json")
        self.overdue = self.store.add(
            "回覆鋼板需求單", "Sunny", "2026-12-08", meeting="PCIE 週會"
        )
        self.upcoming = self.store.add("準備會議簡報", "Sunny", "2026-12-15")
        self.done = self.store.add("更新測試報告", "Alex", "2026-12-05")
        self.store.update_status(self.done.id, "done")
        self.alex_open = self.store.add("確認治具交期", "Alex", "2026-12-20")

    def tearDown(self):
        self.tmp.cleanup()

    # Requirement: 關鍵字搜尋 ----------------------------------------------

    def test_search_by_title_keyword(self):
        result = self.store.search("鋼板")
        self.assertEqual([i.id for i in result], [self.overdue.id])

    def test_search_by_owner_case_insensitive(self):
        result = self.store.search("sunny")
        self.assertEqual(
            [i.id for i in result], [self.overdue.id, self.upcoming.id]
        )

    def test_search_rejects_blank_keyword(self):
        with self.assertRaises(ValidationError):
            self.store.search("   ")

    def test_search_no_match_returns_empty(self):
        self.assertEqual(self.store.search("不存在的關鍵字"), [])

    # Requirement: 週報匯出 ------------------------------------------------

    def test_report_sections_and_placement(self):
        text = weekly_report(self.store, today=TODAY, days=7)
        self.assertIn("全部項目：4 筆", text)
        self.assertIn("逾期未完成：1 筆", text)
        self.assertIn("已完成：1 筆", text)
        overdue_section = text.split("## ⚠️ 逾期未完成")[1].split("##")[0]
        self.assertIn("回覆鋼板需求單", overdue_section)
        upcoming_section = text.split("## 未來 7 天到期")[1].split("##")[0]
        self.assertIn("準備會議簡報", upcoming_section)
        done_section = text.split("## 已完成")[1].split("##")[0]
        self.assertIn("更新測試報告", done_section)

    def test_report_owner_counts_open_only(self):
        text = weekly_report(self.store, today=TODAY, days=7)
        stats = text.split("## 依負責人統計（未完成）")[1]
        self.assertIn("Sunny：2 筆", stats)
        self.assertIn("Alex：1 筆", stats)


if __name__ == "__main__":
    unittest.main()
