"""summary: 월별 요약 (총수입, 총지출, 잔액, 지출 TOP N, 예산 사용률과 초과 경고)."""

from __future__ import annotations

import argparse

from ...app import AppContext
from ...decorators import log_call, timed
from ...services.report import WARN_RATE
from ..formatter import summary_text, won
from ._common import Sub, log_path, opt_limit, opt_month


def register(sub: Sub, common: argparse.ArgumentParser) -> None:
    p = sub.add_parser("summary", parents=[common], help="월별 요약",
                       description=f"예산이 있으면 사용률을 보여 주고, {WARN_RATE:.0f}% 이상이면 주의, 100% 초과면 경고합니다.")
    p.add_argument("--month", required=True, type=opt_month, metavar="YYYY-MM")
    p.add_argument("--top", type=opt_limit, default=3, help="지출 카테고리 상위 N개 (기본 3)")
    p.set_defaults(func=run)


@log_call("summary", log_path)
@timed
def run(ctx: AppContext, args: argparse.Namespace) -> int:
    s = ctx.report.monthly(args.month, args.top)
    if s.count == 0:
        print(f"[{args.month} 요약] 데이터 없음 (이 달의 거래가 0건입니다)")
        if s.budget:
            print(f"예산: {won(s.budget)} (사용률 0.0%)")
        return 0
    print(summary_text(s, WARN_RATE))
    return 0
