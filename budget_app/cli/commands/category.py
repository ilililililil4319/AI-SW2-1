"""category: 카테고리 추가/목록/삭제.

삭제할 카테고리를 쓰는 거래가 있으면 삭제를 막고,
--replace 다른카테고리 를 주면 거래를 그쪽으로 옮긴 뒤 삭제한다.
"""

from __future__ import annotations

import argparse

from ...app import AppContext
from ...decorators import log_call, timed
from ...models import validators as v
from ..prompts import ask
from ._common import Sub, log_path


def register(sub: Sub, common: argparse.ArgumentParser) -> None:
    p = sub.add_parser("category", parents=[common], help="카테고리 관리 (add/list/remove)")
    csub = p.add_subparsers(dest="action", required=True, metavar="{add,list,remove}")
    a = csub.add_parser("add", parents=[common], help="추가 (--name이 없으면 대화형으로 묻기)")
    a.add_argument("--name")
    a.set_defaults(func=run_add)
    ls = csub.add_parser("list", parents=[common], help="목록과 사용 건수")
    ls.set_defaults(func=run_list)
    r = csub.add_parser("remove", parents=[common], help="삭제 (사용 중이면 --replace 필요)")
    r.add_argument("--name")
    r.add_argument("--replace", metavar="대체카테고리", help="이 카테고리를 쓰던 거래를 옮길 곳")
    r.set_defaults(func=run_remove)


@log_call("category add", log_path)
@timed
def run_add(ctx: AppContext, args: argparse.Namespace) -> int:
    name = ctx.category.add(args.name) if args.name else ask("카테고리명: ", ctx.category.add)
    print(f"[저장 완료] category={name}")
    return 0


@log_call("category list", log_path)
@timed
def run_list(ctx: AppContext, args: argparse.Namespace) -> int:
    items = ctx.category.with_counts()
    if not items:
        print("카테고리가 없습니다. category add로 추가하세요.")
        return 0
    for name, used in items:
        print(f"- {name}" + (f" ({used}건 사용 중)" if used else ""))
    return 0


@log_call("category remove", log_path)
@timed
def run_remove(ctx: AppContext, args: argparse.Namespace) -> int:
    name = args.name if args.name else ask("삭제할 카테고리명: ", v.parse_category_name)
    moved = ctx.category.remove(name, args.replace)
    if moved:
        print(f"[삭제 완료] category={v.parse_category_name(name)} (거래 {moved}건을 {args.replace}(으)로 옮김)")
    else:
        print(f"[삭제 완료] category={v.parse_category_name(name)}")
    return 0
