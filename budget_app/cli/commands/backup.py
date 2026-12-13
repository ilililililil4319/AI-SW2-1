"""backup (보너스 1): 타임스탬프가 들어간 백업 파일 만들기, 목록, 복구."""

from __future__ import annotations

import argparse

from ...app import AppContext
from ...decorators import log_call, timed
from ..formatter import table
from ._common import Sub, log_path


def register(sub: Sub, common: argparse.ArgumentParser) -> None:
    p = sub.add_parser("backup", parents=[common], help="백업 만들기/목록/복구 (보너스)")
    bsub = p.add_subparsers(dest="action", required=True, metavar="{create,list,restore}")
    bsub.add_parser("create", parents=[common], help="지금 저장 파일을 zip 하나로 백업").set_defaults(func=run_create)
    bsub.add_parser("list", parents=[common], help="백업 목록 (최신이 위)").set_defaults(func=run_list)
    r = bsub.add_parser("restore", parents=[common], help="백업으로 되돌리기 (먼저 지금 상태를 자동 백업)")
    r.add_argument("--name", required=True, metavar="backup-....zip")
    r.set_defaults(func=run_restore)


@log_call("backup create", log_path)
@timed
def run_create(ctx: AppContext, args: argparse.Namespace) -> int:
    path = ctx.backup.create()
    print(f"[백업 완료] {path}")
    return 0


@log_call("backup list", log_path)
@timed
def run_list(ctx: AppContext, args: argparse.Namespace) -> int:
    items = ctx.backup.entries()
    if not items:
        print("백업이 없습니다. backup create로 만들 수 있습니다.")
        return 0
    rows = [[name, f"{size:,} B", "손상" if n < 0 else f"{n}개"] for name, size, n in items]
    print(table(["백업 파일", "크기", "파일 수"], rows, ["left", "right", "right"]))
    return 0


@log_call("backup restore", log_path)
@timed
def run_restore(ctx: AppContext, args: argparse.Namespace) -> int:
    safety, names = ctx.backup.restore(args.name)
    print(f"[안전 백업] 복구 전 상태를 저장했습니다: {safety.name}")
    print(f"[복구 완료] {args.name} → {', '.join(names)}")
    return 0
