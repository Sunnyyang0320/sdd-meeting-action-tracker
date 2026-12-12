# Change 002 任務

- [x] 撰寫 proposal／design／spec（逾期偵測與篩選）
- [x] `models.py`：新增 `is_overdue()`、`days_overdue()`、`is_due_today()`
- [x] `store.py`：`list_items` 支援 owner／overdue_only／due_within_days，新增 `overdue_items()`、`due_soon()`
- [x] `cli.py`：`list` 新增 `--owner`、`--overdue`、`--due-within`，逾期標示
- [x] 新增測試 `tests/test_overdue_filters.py`，每個 Scenario 至少一項
- [x] 全部測試通過，更新生效規格與 README
