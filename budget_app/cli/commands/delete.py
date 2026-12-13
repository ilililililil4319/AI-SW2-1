"""delete: --id로 거래 1건 삭제 (임시 파일에 쓴 뒤 원자적 교체)."""

from __future__ import annotations

import argparse

from ...app import AppContext
from ...decorators import log_call, timed
from ..formatter import tx_line
from ._common import Sub, log_path


def register(sub: Sub, common: argparse.ArgumentParser) -> None:
    p = sub.add_parser("delete", parents=[common], help="거래 삭제",
                       description="되돌릴 수 없으니 중요한 데이터는 먼저 backup create를 하세요.")
    p.add_argument("--id", required=True, help="삭제할 거래 id (예: TX-000003)")
    p.set_defaults(func=run)


@log_call("delete", log_path)
@timed
def run(ctx: AppContext, args: argparse.Namespace) -> int:
    removed = ctx.ledger.delete(args.id)
    print(f"[삭제 완료] {tx_line(removed)}")
    return 0
