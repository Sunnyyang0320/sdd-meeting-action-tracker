# Design：核心行動項目管理

## 資料模型

```python
@dataclass
class ActionItem:
    id: int                # 系統自動編號，從 1 遞增，不重複使用
    title: str             # 行動項目標題（必填，不可為空字串）
    owner: str             # 負責人（必填）
    due_date: str          # 期限，ISO 日期格式 YYYY-MM-DD（必填）
    meeting: str           # 所屬會議名稱（可空）
    status: str            # todo | in_progress | done，預設 todo
    created_at: str        # 建立時間，ISO 8601
```

## 狀態轉移規則

```
todo ──▶ in_progress ──▶ done
  │                        ▲
  └────────────────────────┘   （允許直接完成）
```

- `todo` 可轉為 `in_progress` 或 `done`
- `in_progress` 可轉為 `done`，也可退回 `todo`（暫停處理）
- `done` 為終態，不可再轉為其他狀態（避免已結案項目被誤改）
- 不合法的轉移必須拋出錯誤且不修改資料

## 儲存設計

- 以單一 JSON 檔保存全部項目與下一個可用編號（`next_id`）
- 寫入採「先寫暫存檔、再原子取代」方式，避免寫入中斷造成檔案損毀
- 讀取時若檔案不存在，視為空清單（首次使用情境）

## CLI 介面

```
python -m action_tracker add --title "..." --owner "..." --due 2026-12-20 [--meeting "..."]
python -m action_tracker list [--status todo|in_progress|done]
python -m action_tracker status <id> <new_status>
python -m action_tracker delete <id>
```

## 驗證方式

每個規格情境（Scenario）至少對應一項 `unittest` 測試，
測試使用暫存目錄的 JSON 檔，不污染正式資料。
