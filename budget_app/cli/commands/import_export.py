"""import / export: CSV로 거래 가져오기, 내보내기.

CSV 스키마(고정): date,type,category,amount,memo,tags (UTF-8, 헤더 포함)
export는 --month 또는 --from/--to 중 하나 이상이 꼭 필요하다.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from ...app import AppContext
from ...decorators import log_call, timed
from ...models.errors import ValidationError
from ...models.transaction import SearchFilter
from ...services.csv_io import CSV_COLUMNS
from ._common import Sub, log_path, opt_date, opt_month

SHOW_PROBLEMS = 5


def register(sub: Sub, common: argparse.ArgumentParser) -> None:
    e = sub.add_parser("export", parents=[common], help="CSV로 내보내기",
                       description=f"열: {','.join(CSV_COLUMNS)} (UTF-8, 헤더 포함). 날짜 오름차순으로 씁니다.")
    e.add_argument("--out", required=True, metavar="파일.csv")
    e.add_argument("--month", type=opt_month, metavar="YYYY-MM")
    e.add_argument("--from", dest="date_from", type=opt_date, metavar="YYYY-MM-DD")
    e.add_argument("--to", dest="date_to", type=opt_date, metavar="YYYY-MM-DD")
    e.add_argument("--force", action="store_true", help="같은 이름의 파일이 있으면 덮어쓰기")
    e.set_defaults(func=run_export)

    i = sub.add_parser("import", parents=[common], help="CSV에서 가져오기",
                       description=f"열: {','.join(CSV_COLUMNS)}. 잘못된 줄은 건너뛰고 이유를 보여 줍니다.")
    i.add_argument("--from", dest="src", required=True, metavar="파일.csv")
    i.add_argument("--dry-run", action="store_true", help="저장하지 않고 검사만")
    i.set_defaults(func=run_import)


@log_call("export", log_path)
@timed
def run_export(ctx: AppContext, args: argparse.Namespace) -> int:
    date_from, date_to = args.date_from, args.date_to
    if args.month:
        if date_from or date_to:
            raise ValidationError("--month와 --from/--to는 함께 쓸 수 없습니다.", "둘 중 하나만 쓰세요.")
        date_from, date_to = f"{args.month}-01", f"{args.month}-31"
    flt = SearchFilter(date_from=date_from, date_to=date_to)
    out = Path(args.out)
    count = ctx.csv.export(out, flt, overwrite=args.force)
    print(f"[완료] {out} ({count} records)")
    return 0


@log_call("import", log_path)
@timed
def run_import(ctx: AppContext, args: argparse.Namespace) -> int:
    result = ctx.csv.import_(Path(args.src), dry_run=args.dry_run)
    head = "[검사만 함, 저장 안 함]" if args.dry_run else "[완료]"
    print(f"{head} imported={result.imported}, skipped={result.skipped}")
    if result.first_id:
        print(f"  새 id: {result.first_id} ~ {result.last_id}")
    for line_no, reason in result.problems[:SHOW_PROBLEMS]:
        print(f"  - {line_no}번째 줄 건너뜀: {reason}")
    if len(result.problems) > SHOW_PROBLEMS:
        print(f"  ... 외 {len(result.problems) - SHOW_PROBLEMS}줄")
    if result.imported == 0 and result.skipped:
        raise ValidationError("가져온 거래가 없습니다 (모든 줄이 잘못됨).", "위의 줄 번호와 이유를 보고 CSV를 고친 뒤 다시 실행하세요.")
    return 0
