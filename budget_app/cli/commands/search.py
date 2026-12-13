"""search: 조건으로 거래 찾기 (기간, 카테고리, 타입, 메모 키워드, 태그). 결과는 최신순."""

from __future__ import annotations

import argparse

from ...app import AppContext
from ...decorators import log_call, timed
from ...models import validators as v
from ...models.transaction import SearchFilter
from ..formatter import tx_table
from ._common import Sub, log_path, opt_date, opt_limit

DEFAULT_LIMIT = 20


def register(sub: Sub, common: argparse.ArgumentParser) -> None:
    p = sub.add_parser("search", parents=[common], help="거래 검색 (조건은 모두 AND)",
                       description="여러 조건을 함께 쓰면 모두 만족하는 거래만 보여 줍니다.")
    p.add_argument("--from", dest="date_from", type=opt_date, metavar="YYYY-MM-DD", help="시작일 (포함)")
    p.add_argument("--to", dest="date_to", type=opt_date, metavar="YYYY-MM-DD", help="종료일 (포함)")
    p.add_argument("--category", help="카테고리 이름")
    p.add_argument("--type", choices=v.TX_TYPES, help="income 또는 expense")
    p.add_argument("-q", "--q", dest="keyword", metavar="키워드", help="메모에 들어 있는 글자 (대소문자 무시)")
    p.add_argument("--tag", help="태그 하나")
    p.add_argument("--limit", type=opt_limit, default=DEFAULT_LIMIT, help=f"최대 건수 (기본 {DEFAULT_LIMIT}, 0이면 전부)")
    p.set_defaults(func=run)


@log_call("search", log_path)
@timed
def run(ctx: AppContext, args: argparse.Namespace) -> int:
    flt = SearchFilter(
        date_from=args.date_from, date_to=args.date_to,
        category=v.parse_category_name(args.category) if args.category else None,
        type=args.type, keyword=args.keyword, tag=args.tag.strip() if args.tag else None,
    )
    txs = ctx.ledger.search(flt, args.limit)
    if not txs:
        print("조건에 맞는 거래가 없습니다.")
        return 0
    print(tx_table(txs))
    print(f"({len(txs)}건 찾음, 최신순)")
    return 0
