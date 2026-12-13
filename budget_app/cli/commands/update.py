"""update: 옵션 방식(미션 6번 "안 A")으로 고정. 바꿀 옵션만 적는다.

예) update --id TX-000003 --amount 12000 --memo "점심(수정)"
메모·태그를 지우려면 빈 문자열: --memo "" / --tags ""
"""

from __future__ import annotations

import argparse
from typing import Any

from ...app import AppContext
from ...decorators import log_call, timed
from ...models import validators as v
from ..formatter import tx_line
from ._common import Sub, log_path

FIELDS = ("date", "type", "category", "amount", "memo", "tags")


def register(sub: Sub, common: argparse.ArgumentParser) -> None:
    p = sub.add_parser("update", parents=[common], help="거래 수정 (옵션 방식)",
                       description="--id로 거래를 고르고, 바꿀 항목만 옵션으로 적습니다.")
    p.add_argument("--id", required=True, help="수정할 거래 id (예: TX-000003)")
    p.add_argument("--date", metavar="YYYY-MM-DD")
    p.add_argument("--type", choices=v.TX_TYPES)
    p.add_argument("--category")
    p.add_argument("--amount", metavar="금액")
    p.add_argument("--memo", help='빈 문자열("")이면 메모 지움')
    p.add_argument("--tags", help='쉼표 구분, 빈 문자열("")이면 태그 지움')
    p.set_defaults(func=run)


@log_call("update", log_path)
@timed
def run(ctx: AppContext, args: argparse.Namespace) -> int:
    changes: dict[str, Any] = {f: getattr(args, f) for f in FIELDS if getattr(args, f) is not None}
    before, after = ctx.ledger.update(args.id, changes)
    print(f"[수정 완료] id={after.id} (바뀐 항목: {', '.join(changes)})")
    print(f"  전: {tx_line(before)}")
    print(f"  후: {tx_line(after)}")
    return 0
