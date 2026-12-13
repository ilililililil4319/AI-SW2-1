"""recurring (보너스 2): 월급, 월세처럼 매달 반복되는 거래를 규칙으로 등록하고 특정 달에 만든다."""

from __future__ import annotations

import argparse

from ...app import AppContext
from ...decorators import log_call, timed
from ...models import validators as v
from ..formatter import table, tx_line
from ._common import Sub, log_path, opt_month, opt_positive_int


def register(sub: Sub, common: argparse.ArgumentParser) -> None:
    p = sub.add_parser("recurring", parents=[common], help="반복 내역 등록/목록/삭제/적용 (보너스)")
    rsub = p.add_subparsers(dest="action", required=True, metavar="{add,list,remove,apply}")
    a = rsub.add_parser("add", parents=[common], help="규칙 추가")
    a.add_argument("--day", required=True, type=int, help="매달 며칠 (1~31, 없는 날이면 말일)")
    a.add_argument("--type", required=True, choices=v.TX_TYPES)
    a.add_argument("--category", required=True)
    a.add_argument("--amount", required=True, type=opt_positive_int)
    a.add_argument("--memo", default="")
    a.add_argument("--tags", default="")
    a.set_defaults(func=run_add)
    rsub.add_parser("list", parents=[common], help="규칙 목록").set_defaults(func=run_list)
    r = rsub.add_parser("remove", parents=[common], help="규칙 삭제 (이미 만든 거래는 남음)")
    r.add_argument("--id", required=True, metavar="RC-001")
    r.set_defaults(func=run_remove)
    ap = rsub.add_parser("apply", parents=[common], help="그 달의 거래 만들기 (두 번 실행해도 한 번만)")
    ap.add_argument("--month", required=True, type=opt_month, metavar="YYYY-MM")
    ap.set_defaults(func=run_apply)


@log_call("recurring add", log_path)
@timed
def run_add(ctx: AppContext, args: argparse.Namespace) -> int:
    rule = ctx.recurring.add(day=args.day, type=args.type, category=args.category,
                             amount=args.amount, memo=args.memo, tags=v.parse_tags(args.tags))
    print(f"[저장 완료] {rule.id}: 매달 {rule.day}일 {rule.type} {rule.category} {rule.amount:,}원")
    return 0


@log_call("recurring list", log_path)
@timed
def run_list(ctx: AppContext, args: argparse.Namespace) -> int:
    rules = ctx.recurring.rules()
    if not rules:
        print("반복 규칙이 없습니다. 예: recurring add --day 25 --type income --category salary --amount 3000000 --memo 월급")
        return 0
    rows = [[r.id, f"{r.day}일", r.type, r.category, f"{r.amount:,}", r.memo, ",".join(r.applied) or "-"] for r in rules]
    print(table(["ID", "날짜", "타입", "카테고리", "금액", "메모", "적용한 달"], rows,
                ["left", "right", "left", "left", "right", "left", "left"]))
    return 0


@log_call("recurring remove", log_path)
@timed
def run_remove(ctx: AppContext, args: argparse.Namespace) -> int:
    rule = ctx.recurring.remove(args.id)
    print(f"[삭제 완료] {rule.id} (이미 만든 거래는 그대로 둡니다)")
    return 0


@log_call("recurring apply", log_path)
@timed
def run_apply(ctx: AppContext, args: argparse.Namespace) -> int:
    created, skipped = ctx.recurring.apply(args.month)
    print(f"[완료] {args.month}: 새로 만든 거래 {len(created)}건, 이미 만들어서 건너뜀 {len(skipped)}건")
    for tx in created:
        print(f"  + {tx_line(tx)}")
    if skipped:
        print(f"  (건너뛴 규칙: {', '.join(skipped)})")
    return 0
