"""JSON 檔案儲存層：讀取、原子寫入、編號遞增（Change 001）。"""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path

from .models import ActionItem, TransitionError, ValidationError

DEFAULT_DATA_PATH = Path("data/action_items.json")


class ItemNotFoundError(LookupError):
    """指定的行動項目編號不存在。"""


class ActionItemStore:
    """以單一 JSON 檔保存全部行動項目與下一個可用編號。"""

    def __init__(self, path: Path | str = DEFAULT_DATA_PATH) -> None:
        self.path = Path(path)
        self._items: list[ActionItem] = []
        self._next_id = 1
        self._load()

    # -- 持久化 ---------------------------------------------------------

    def _load(self) -> None:
        if not self.path.exists():
            return
        data = json.loads(self.path.read_text(encoding="utf-8"))
        self._items = [ActionItem.from_dict(d) for d in data.get("items", [])]
        self._next_id = int(data.get("next_id", len(self._items) + 1))

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "next_id": self._next_id,
            "items": [item.to_dict() for item in self._items],
        }
        # 先寫暫存檔再原子取代，避免寫入中斷造成資料損毀
        fd, tmp_name = tempfile.mkstemp(
            dir=str(self.path.parent), suffix=".tmp"
        )
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(payload, fh, ensure_ascii=False, indent=2)
            os.replace(tmp_name, self.path)
        except BaseException:
            if os.path.exists(tmp_name):
                os.unlink(tmp_name)
            raise

    # -- 核心操作 --------------------------------------------------------

    def add(
        self,
        title: str,
        owner: str,
        due_date: str,
        meeting: str = "",
    ) -> ActionItem:
        item = ActionItem(
            id=self._next_id,
            title=title,
            owner=owner,
            due_date=due_date,
            meeting=meeting,
        )
        self._next_id += 1
        self._items.append(item)
        self._save()
        return item

    def list_items(self, status: str | None = None) -> list[ActionItem]:
        items = self._items
        if status is not None:
            if status not in ("todo", "in_progress", "done"):
                raise ValidationError(f"未知狀態：{status!r}")
            items = [i for i in items if i.status == status]
        return sorted(items, key=lambda i: (i.due_date, i.id))

    def get(self, item_id: int) -> ActionItem:
        for item in self._items:
            if item.id == item_id:
                return item
        raise ItemNotFoundError(f"找不到編號 {item_id} 的行動項目")

    def update_status(self, item_id: int, new_status: str) -> ActionItem:
        item = self.get(item_id)
        item.transition_to(new_status)  # 不合法時拋出 TransitionError
        self._save()
        return item

    def delete(self, item_id: int) -> None:
        item = self.get(item_id)
        self._items.remove(item)
        self._save()
