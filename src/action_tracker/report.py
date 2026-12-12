"""週報匯出（Change 003）：產生 Markdown 格式的行動項目週報。"""

from __future__ import annotations

from collections import Counter
from datetime import date

from .store import ActionItemStore

STATUS_LABELS = {"todo": "待辦", "in_progress": "進行中", "done": "完成"}


def _line(item, today: date) -> str:
    meeting = f"（{item.meeting}）" if item.meeting else ""
    flag = ""
    if item.is_overdue(today):
        flag = f" ⚠️ 逾期 {item.days_overdue(today)} 天"
    elif item.is_due_today(today):
        flag = " ⏰ 今日到期"
    return (
        f"- #{item.id} [{STATUS_LABELS[item.status]}] {item.title}{meeting}"
        f"｜負責人：{item.owner}｜期限：{item.due_date}{flag}"
    )


def weekly_report(
    store: ActionItemStore, today: date | None = None, days: int = 7
) -> str:
    """產生週報 Markdown：總覽、逾期、即將到期、已完成、負責人統計。"""
    today = today or date.today()
    all_items = store.list_items(today=today)
    overdue = store.overdue_items(today=today)
    upcoming = store.due_soon(days=days, today=today)
    done = [i for i in all_items if i.status == "done"]
    open_items = [i for i in all_items if i.status != "done"]
    by_owner = Counter(i.owner for i in open_items)

    lines = [
        f"# 行動項目週報（{today.isoformat()}）",
        "",
        "## 總覽",
        "",
        f"- 全部項目：{len(all_items)} 筆",
        f"- 未完成：{len(open_items)} 筆",
        f"- 逾期未完成：{len(overdue)} 筆",
        f"- 未來 {days} 天到期：{len(upcoming)} 筆",
        f"- 已完成：{len(done)} 筆",
        "",
        "## ⚠️ 逾期未完成",
        "",
    ]
    lines += [_line(i, today) for i in overdue] or ["- （無）"]
    lines += ["", f"## 未來 {days} 天到期", ""]
    lines += [_line(i, today) for i in upcoming] or ["- （無）"]
    lines += ["", "## 已完成", ""]
    lines += [_line(i, today) for i in done] or ["- （無）"]
    lines += ["", "## 依負責人統計（未完成）", ""]
    if by_owner:
        lines += [
            f"- {owner}：{count} 筆"
            for owner, count in sorted(by_owner.items())
        ]
    else:
        lines.append("- （無未完成項目）")
    lines.append("")
    return "\n".join(lines)
