"""list: 최신순 거래 목록. 파일을 한 줄씩 읽으며(제너레이터) 최신 N건만 기억한다."""

from __future__ import annotations

import argparse

from ...app import AppContext
from ...decorators import log_call, timed
from ..formatter import tx_table
from ._common import Sub, log_path, opt_limit

DEFAULT_LIMIT = 10


def register(sub: Sub, common: argparse.ArgumentParser) -> None:
    p = sub.add_parser("list", parents=[common], help="거래 목록 (최신순)",
                       description="최신 거래부터 보여 줍니다. 날짜가 같으면 나중에 추가한 거래가 위입니다.")
    p.add_argument("--limit", type=opt_limit, default=DEFAULT_LIMIT,
                   help=f"보여 줄 건수 (기본 {DEFAULT_LIMIT}, 0이면 전부)")
    p.set_defaults(func=run)


@log_call("list", log_path)
@timed
def run(ctx: AppContext, args: argparse.Namespace) -> int:
    txs = ctx.ledger.latest(args.limit)
    if not txs:
        print("거래가 없습니다. add 명령으로 추가해 보세요: python -m budget_app add")
        return 0
    print(tx_table(txs))
    print(f"({len(txs)}건 표시, 최신순{'' if args.limit <= 0 else f', 최대 {args.limit}건'})")
    return 0
