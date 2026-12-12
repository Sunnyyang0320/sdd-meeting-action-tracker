# Change 001：核心行動項目管理

## Why（為什麼做）

會議行動項目若只寫在會議紀錄裡，負責人與期限很容易被遺忘，
後續追蹤也缺乏一致的狀態定義。需要先建立一個最小可用的核心：
能新增行動項目、看見全部清單、並以明確的狀態流程追蹤進度。

## What Changes（改什麼）

- 新增「行動項目」資料模型：標題、負責人、期限、所屬會議、狀態、建立時間
- 提供新增、列表、依狀態篩選、更新狀態、刪除五項核心操作
- 定義狀態轉移規則：`todo → in_progress → done`，完成後不可再變更
- 資料以 JSON 檔案持久化，程式重啟後不遺失

## Impact（影響範圍）

- 新增規格：`specs/action-items/spec.md`
- 新增程式：`src/action_tracker/`（models、store、cli）
- 新增測試：`tests/test_action_items.py`
