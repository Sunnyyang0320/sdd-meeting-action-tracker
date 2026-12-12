"""命令列介面（Change 001）：add / list / status / delete。"""

from __future__ import annotations

import argparse
import sys
from datetime import date, datetime
from pathlib import Path

from .models import STATUSES, TransitionError, ValidationError
from .report import weekly_report
from .store import DEFAULT_DATA_PATH, ActionItemStore, ItemNotFoundError

STATUS_LABELS = {"todo": "待辦", "in_progress": "進行中", "done": "完成"}


def format_item(item, today=None) -> str:
    meeting = f"（{item.meeting}）" if item.meeting else ""
    flag = ""
    if item.is_overdue(today):
        flag = f" ⚠️ 逾期 {item.days_overdue(today)} 天"
    elif item.is_due_today(today):
        flag = " ⏰ 今日到期"
    return (
        f"#{item.id} [{STATUS_LABELS[item.status]}] {item.title}{meeting}"
        f"｜負責人：{item.owner}｜期限：{item.due_date}{flag}"
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="action-tracker", description="會議行動項目追蹤系統"
    )
    parser.add_argument(
        "--data", default=str(DEFAULT_DATA_PATH), help="資料檔路徑"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="新增行動項目")
    p_add.add_argument("--title", required=True)
    p_add.add_argument("--owner", required=True)
    p_add.add_argument("--due", required=True, help="期限 YYYY-MM-DD")
    p_add.add_argument("--meeting", default="")

    p_list = sub.add_parser("list", help="列出行動項目")
    p_list.add_argument("--status", choices=STATUSES, default=None)
    p_list.add_argument("--owner", default=None, help="只看某位負責人")
    p_list.add_argument(
        "--overdue", action="store_true", help="只看逾期未完成項目"
    )
    p_list.add_argument(
        "--due-within", type=int, default=None, metavar="N",
        help="只看未來 N 天內到期的未完成項目",
    )

    p_status = sub.add_parser("status", help="更新行動項目狀態")
    p_status.add_argument("id", type=int)
    p_status.add_argument("new_status", choices=STATUSES)

    p_delete = sub.add_parser("delete", help="刪除行動項目")
    p_delete.add_argument("id", type=int)

    p_search = sub.add_parser("search", help="關鍵字搜尋（標題／負責人／會議）")
    p_search.add_argument("keyword")

    p_report = sub.add_parser("report", help="匯出 Markdown 週報")
    p_report.add_argument("--days", type=int, default=7, help="即將到期天數範圍")
    p_report.add_argument("--output", default=None, help="輸出檔案路徑（預設印出）")
    p_report.add_argument(
        "--today", default=None, help="以指定日期為今天（YYYY-MM-DD）"
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    store = ActionItemStore(args.data)
    try:
        if args.command == "add":
            item = store.add(args.title, args.owner, args.due, args.meeting)
            print(f"已新增 {format_item(item)}")
        elif args.command == "list":
            items = store.list_items(
                status=args.status,
                owner=args.owner,
                overdue_only=args.overdue,
                due_within_days=args.due_within,
            )
            if not items:
                print("（沒有符合的行動項目）")
            for item in items:
                print(format_item(item))
        elif args.command == "status":
            item = store.update_status(args.id, args.new_status)
            print(f"已更新 {format_item(item)}")
        elif args.command == "delete":
            store.delete(args.id)
            print(f"已刪除 #{args.id}")
        elif args.command == "search":
            items = store.search(args.keyword)
            if not items:
                print("（沒有符合的行動項目）")
            for item in items:
                print(format_item(item))
        elif args.command == "report":
            today = (
                datetime.strptime(args.today, "%Y-%m-%d").date()
                if args.today
                else date.today()
            )
            text = weekly_report(store, today=today, days=args.days)
            if args.output:
                Path(args.output).write_text(text, encoding="utf-8")
                print(f"週報已寫入 {args.output}")
            else:
                print(text)
    except (ValidationError, TransitionError, ItemNotFoundError) as exc:
        print(f"錯誤：{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
