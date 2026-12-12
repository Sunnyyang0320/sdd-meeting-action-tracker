"""行動項目資料模型與狀態轉移規則（Change 001）。"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timezone

STATUSES = ("todo", "in_progress", "done")

# 狀態轉移規則：done 為終態（見 openspec/changes/001-core-action-items/design.md）
ALLOWED_TRANSITIONS = {
    "todo": {"in_progress", "done"},
    "in_progress": {"done", "todo"},
    "done": set(),
}


class ValidationError(ValueError):
    """欄位驗證失敗（標題/負責人為空、期限格式錯誤等）。"""


class TransitionError(ValueError):
    """不合法的狀態轉移。"""


def validate_due_date(value: str) -> str:
    """驗證期限必須為 YYYY-MM-DD 格式，回傳正規化後的字串。"""
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d")
    except (ValueError, TypeError):
        raise ValidationError(f"期限格式必須為 YYYY-MM-DD，收到：{value!r}")
    return parsed.strftime("%Y-%m-%d")


@dataclass
class ActionItem:
    id: int
    title: str
    owner: str
    due_date: str
    meeting: str = ""
    status: str = "todo"
    created_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )

    def __post_init__(self) -> None:
        if not self.title or not self.title.strip():
            raise ValidationError("標題不可為空")
        if not self.owner or not self.owner.strip():
            raise ValidationError("負責人不可為空")
        self.title = self.title.strip()
        self.owner = self.owner.strip()
        self.due_date = validate_due_date(self.due_date)
        if self.status not in STATUSES:
            raise ValidationError(f"未知狀態：{self.status!r}")

    def transition_to(self, new_status: str) -> None:
        """依狀態轉移規則變更狀態；不合法時拋出 TransitionError 且不修改。"""
        if new_status not in STATUSES:
            raise TransitionError(f"未知狀態：{new_status!r}")
        if new_status not in ALLOWED_TRANSITIONS[self.status]:
            raise TransitionError(
                f"不允許由 {self.status} 轉為 {new_status}"
            )
        self.status = new_status

    # -- 逾期判斷（Change 002） ------------------------------------------

    @property
    def due(self) -> date:
        return datetime.strptime(self.due_date, "%Y-%m-%d").date()

    def is_overdue(self, today: date | None = None) -> bool:
        """未完成且期限嚴格早於今天者為逾期；done 永遠不算逾期。"""
        if self.status == "done":
            return False
        return self.due < (today or date.today())

    def days_overdue(self, today: date | None = None) -> int:
        """逾期天數；未逾期回傳 0。"""
        if not self.is_overdue(today):
            return 0
        return ((today or date.today()) - self.due).days

    def is_due_today(self, today: date | None = None) -> bool:
        return self.status != "done" and self.due == (today or date.today())

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "owner": self.owner,
            "due_date": self.due_date,
            "meeting": self.meeting,
            "status": self.status,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "ActionItem":
        return cls(
            id=data["id"],
            title=data["title"],
            owner=data["owner"],
            due_date=data["due_date"],
            meeting=data.get("meeting", ""),
            status=data.get("status", "todo"),
            created_at=data.get("created_at", ""),
        )
