"""budget: 월 예산 설정/조회. 같은 달을 다시 정하면 덮어쓴다."""

from __future__ import annotations

import argparse

from ...app import AppContext
from ...decorators import log_call, timed
from ..formatter import table, won
from ._common import Sub, log_path, opt_month, opt_positive_int


def register(sub: Sub, common: argparse.ArgumentParser) -> None:
    p = sub.add_parser("budget", parents=[common], help="월 예산 설정/조회")
    bsub = p.add_subparsers(dest="action", required=True, metavar="{set,list}")
    s = bsub.add_parser("set", parents=[common], help="예산 설정")
    s.add_argument("--month", required=True, type=opt_month, metavar="YYYY-MM")
    s.add_argument("--amount", required=True, type=opt_positive_int, metavar="금액")
    s.set_defaults(func=run_set)
    ls = bsub.add_parser("list", parents=[common], help="예산 목록 (월마다 사용률 포함)")
    ls.add_argument("--month", type=opt_month, metavar="YYYY-MM", help="한 달만 보기")
    ls.set_defaults(func=run_list)


@log_call("budget set", log_path)
@timed
def run_set(ctx: AppContext, args: argparse.Namespace) -> int:
    ctx.report.set_budget(args.month, args.amount)
    print(f"[저장 완료] {args.month} 예산 {won(args.amount)}")
    return 0


@log_call("budget list", log_path)
@timed
def run_list(ctx: AppContext, args: argparse.Namespace) -> int:
    budgets = [b for b in ctx.budgets.all() if not args.month or b.month == args.month]
    if not budgets:
        print("설정된 예산이 없습니다. 예: budget set --month 2024-01 --amount 500000")
        return 0
    rows = []
    for b in budgets:
        s = ctx.report.monthly(b.month, 0)
        rate = s.usage or 0.0
        state = "초과" if rate > 100 else ("주의" if rate >= 80 else "정상")
        rows.append([b.month, won(b.amount), won(s.expense), f"{rate:.1f}%", state])
    print(table(["월", "예산", "지출", "사용률", "상태"], rows, ["left", "right", "right", "right", "left"]))
    return 0
