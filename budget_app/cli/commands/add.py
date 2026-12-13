"""add: 대화형으로 거래 1건을 추가한다.

순서: 날짜 → 타입 → 카테고리 → 금액 → 메모(선택) → 태그(선택)
틀리게 입력하면 원인과 힌트를 보여 주고 그 칸만 다시 묻는다.
"""

from __future__ import annotations

import argparse

from ...app import AppContext
from ...decorators import log_call, timed
from ...models import validators as v
from ..prompts import ask
from ._common import Sub, log_path


def register(sub: Sub, common: argparse.ArgumentParser) -> None:
    p = sub.add_parser("add", parents=[common], help="거래 추가 (대화형 입력)",
                       description="날짜, 타입, 카테고리, 금액, 메모, 태그를 차례로 입력받아 저장합니다.")
    p.set_defaults(func=run)


@log_call("add", log_path)
@timed
def run(ctx: AppContext, args: argparse.Namespace) -> int:
    names = ctx.categories.names()
    date = ask("날짜(YYYY-MM-DD): ", v.parse_date)
    tx_type = ask("타입(income/expense): ", v.parse_type)
    category = ask(f"카테고리({', '.join(names)}): ", ctx.categories.require)
    amount = ask("금액(양수): ", v.parse_amount)
    memo = ask("메모(선택): ", v.parse_memo, optional=True, default="")
    tags: list[str] = ask("태그(쉼표로 구분, 없으면 엔터): ", v.parse_tags, optional=True, default=[])
    tx = ctx.ledger.add(date=date, type=tx_type, category=category, amount=amount, memo=memo, tags=tags)
    print(f"[저장 완료] id={tx.id}")
    return 0
