# action-items 規格（目前生效版本）

> 本規格由 Change 001 建立，後續迭代的變更會合併至此。

## Requirements

### Requirement: 新增行動項目

系統 SHALL 允許使用者新增一筆行動項目，包含標題、負責人與期限，
並可選擇填寫所屬會議；新增成功後系統 SHALL 回傳該項目的編號，
且新項目的狀態 SHALL 為 `todo`。

#### Scenario: 成功新增一筆行動項目

- **WHEN** 使用者提供標題「準備鋼板需求單回覆」、負責人「Sunny」、期限「2026-12-20」
- **THEN** 系統建立一筆編號為正整數的新項目，狀態為 `todo`
- **AND** 之後查詢清單時能找到這筆項目

#### Scenario: 標題為空時拒絕新增

- **WHEN** 使用者提供的標題為空字串或只有空白
- **THEN** 系統拋出驗證錯誤，且不建立任何項目

#### Scenario: 期限格式錯誤時拒絕新增

- **WHEN** 使用者提供的期限不是 `YYYY-MM-DD` 格式（例如「12/20」）
- **THEN** 系統拋出驗證錯誤，且不建立任何項目

### Requirement: 列出行動項目

系統 SHALL 能列出全部行動項目，並依期限由近到遠排序；
使用者 MAY 指定狀態，只看該狀態的項目。

#### Scenario: 依期限排序列出全部項目

- **WHEN** 系統中已有三筆不同期限的項目
- **THEN** 清單依期限由近到遠排列

#### Scenario: 依狀態篩選

- **WHEN** 使用者指定只看 `in_progress` 狀態
- **THEN** 清單只包含狀態為 `in_progress` 的項目

### Requirement: 狀態轉移規則

系統 SHALL 強制以下狀態轉移：`todo` 可轉為 `in_progress` 或 `done`；
`in_progress` 可轉為 `done` 或退回 `todo`；`done` 為終態，不可再變更。
不合法的轉移 SHALL 拋出錯誤且不修改資料。

#### Scenario: 依序推進狀態

- **WHEN** 一筆 `todo` 項目被改為 `in_progress`，之後再改為 `done`
- **THEN** 兩次變更都成功，項目狀態依序更新

#### Scenario: 已完成項目不可再變更

- **WHEN** 使用者嘗試把 `done` 項目改回 `todo`
- **THEN** 系統拋出錯誤，項目狀態維持 `done`

#### Scenario: 更新不存在的編號

- **WHEN** 使用者更新一個不存在的項目編號
- **THEN** 系統拋出錯誤

### Requirement: 刪除行動項目

系統 SHALL 允許使用者依編號刪除一筆行動項目，
刪除後該編號 SHALL 不再被新項目重複使用。

#### Scenario: 刪除後編號不重用

- **WHEN** 使用者刪除編號 2 的項目，之後再新增一筆項目
- **THEN** 新項目的編號不是 2

### Requirement: 資料持久化

系統 SHALL 將行動項目保存於 JSON 檔案，程式重新啟動後
SHALL 能讀回先前建立的全部項目與編號計數。

#### Scenario: 重啟後資料還在

- **WHEN** 使用者新增項目後重新開啟儲存層
- **THEN** 先前新增的項目仍在清單中
