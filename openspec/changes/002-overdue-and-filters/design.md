# Change 002 設計

## 逾期定義

- 逾期 = 狀態不是 `done`，且 `due_date < today`（嚴格早於今天）。
- 今日到期（`due_date == today`）不算逾期，另行標示。
- 「今天」以參數注入（`today: date`），預設取系統日期，
  讓測試能以固定日期驗證，不受執行日影響。

## 篩選組合

`list_items` 的新參數（`owner`、`overdue_only`、`due_within_days`）
與既有 `status` 採 AND 組合；結果仍依期限由近到遠排序（沿用 001 規則）。

- `due_within_days=N`：期限落在 `[today, today+N]` 且未完成者。
- `overdue_only=True`：只回傳逾期項目。
- `owner`：負責人完全比對（前後空白忽略）。

## 顯示

CLI 清單在每列後附加到期狀態標示：逾期顯示逾期天數、
今日到期顯示「今日到期」、其餘不標示（避免雜訊）。
