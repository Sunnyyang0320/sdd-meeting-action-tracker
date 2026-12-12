# 會議行動項目追蹤系統（Meeting Action Item Tracker）

TibaMe「AI 協作開發工作流：SDD 規格驅動開發 x Codex CLI」課程作業。
以 SDD（Spec-Driven Development）方式開發：先寫規格、再實作、以測試驗證，
共完成三次規格迭代，每次迭代的提案、設計、任務與規格變更都保留在
`openspec/changes/` 中，可逐次對照 Git 歷史。

## 系統功能

- 新增會議行動項目（標題、負責人、期限、所屬會議）
- 依期限排序列出全部項目，可依狀態、負責人篩選
- 逾期偵測：未完成且期限已過者標示逾期天數，可查未來 N 天內到期項目
- 狀態流程：`todo → in_progress → done`（完成後不可再變更）
- 關鍵字搜尋（標題／負責人／會議，不分大小寫）
- Markdown 週報匯出（總覽、逾期、即將到期、已完成、負責人統計）
- 刪除行動項目（編號不重複使用）
- 資料以 JSON 持久化，重啟不遺失

## 執行方式

需求：Python 3.10+（僅標準函式庫，無需安裝套件）。

```bash
cd src
python -m action_tracker add --title "準備鋼板需求單回覆" --owner "Sunny" --due 2026-12-20 --meeting "PCIE 週會"
python -m action_tracker list
python -m action_tracker list --status in_progress
python -m action_tracker list --overdue
python -m action_tracker list --owner Sunny --due-within 7
python -m action_tracker status 1 in_progress
python -m action_tracker search 鋼板
python -m action_tracker report --days 7 --output weekly-report.md
python -m action_tracker delete 1
```

資料預設存於 `data/action_items.json`，可用 `--data <path>` 指定其他路徑。

## 執行測試

```bash
python -m unittest discover -s tests -v
```

## SDD 迭代紀錄

| 迭代 | 主題 | 規格位置 |
| --- | --- | --- |
| 001 | 核心行動項目管理：新增、列表、狀態轉移、刪除 | `openspec/changes/001-core-action-items/` |
| 002 | 逾期偵測與篩選：逾期天數、負責人篩選、未來 N 天到期 | `openspec/changes/002-overdue-and-filters/` |
| 003 | 週報匯出與搜尋：關鍵字搜尋、Markdown 週報 | `openspec/changes/003-report-and-search/` |

三次迭代共 23 項自動化測試（`python -m unittest discover -s tests -v`），全數通過。

目前生效的完整規格在 `openspec/specs/`，專案背景與技術選擇在 `openspec/project.md`。
