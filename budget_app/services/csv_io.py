"""CSV 가져오기/내보내기.

스키마(고정): date,type,category,amount,memo,tags  (UTF-8, 헤더 포함)
- tags는 쉼표로 구분한 문자열 하나 ("meal,회식")
- import는 잘못된 줄을 건너뛰고(이유와 줄 번호 기록) 올바른 줄만 한 번에 저장한다.
"""

from __future__ import annotations

import csv
import os
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Final, Iterator

from ..models.errors import AppError, StorageError, ValidationError
from ..models.transaction import SearchFilter, Transaction
from ..models import validators as v
from ..storage import CategoryStore, TransactionRepository

CSV_COLUMNS: Final[tuple[str, ...]] = ("date", "type", "category", "amount", "memo", "tags")
REQUIRED_COLUMNS: Final[tuple[str, ...]] = ("date", "type", "category", "amount")


@dataclass(slots=True)
class ImportResult:
    imported: int = 0
    skipped: int = 0
    problems: list[tuple[int, str]] = field(default_factory=list)  # (줄 번호, 이유)
    first_id: str | None = None
    last_id: str | None = None


class CsvService:
    def __init__(self, repo: TransactionRepository, categories: CategoryStore) -> None:
        self.repo = repo
        self.categories = categories

    # ---------- export ----------
    def export(self, out: Path, flt: SearchFilter, *, overwrite: bool = False) -> int:
        """조건에 맞는 거래를 날짜순으로 CSV에 쓴다. 쓴 건수를 돌려준다."""
        if flt.is_empty():
            raise ValidationError("내보낼 기간 조건이 없습니다.", "--month 2024-01 또는 --from 2024-01-01 --to 2024-01-31 중 하나를 넣으세요.")
        if out.exists() and not overwrite:
            raise ValidationError(f"이미 있는 파일입니다: {out}", "다른 이름을 쓰거나, 덮어쓰려면 --force를 붙이세요.")
        rows = sorted(self.repo.filtered(flt.matches), key=Transaction.sort_key)
        out.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(prefix=f".{out.name}.", suffix=".tmp", dir=out.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="") as fp:
                writer = csv.writer(fp, lineterminator="\n")
                writer.writerow(CSV_COLUMNS)
                for tx in rows:
                    writer.writerow([tx.date, tx.type, tx.category, tx.amount, tx.memo, ",".join(tx.tags)])
            os.replace(tmp_name, out)
        except OSError as exc:
            Path(tmp_name).unlink(missing_ok=True)
            raise StorageError(f"{out} 파일을 쓸 수 없습니다 ({exc.strerror}).", "폴더 경로와 권한을 확인하세요.") from None
        return len(rows)

    # ---------- import ----------
    def _read_rows(self, src: Path) -> Iterator[tuple[int, dict[str, str]]]:
        if not src.exists():
            raise AppError(f"가져올 파일이 없습니다: {src}", "경로를 확인하세요. 예: import --from samples/import.csv")
        try:
            with src.open("r", encoding="utf-8-sig", newline="") as fp:  # utf-8-sig: 엑셀이 붙이는 BOM 제거
                reader = csv.DictReader(fp)
                header = [h.strip().lower() for h in (reader.fieldnames or [])]
                missing = [c for c in REQUIRED_COLUMNS if c not in header]
                if missing:
                    raise ValidationError(
                        f"CSV 헤더에 필수 열이 없습니다: {', '.join(missing)}",
                        f"첫 줄은 {','.join(CSV_COLUMNS)} 이어야 합니다.",
                    )
                reader.fieldnames = header
                for row in reader:
                    yield reader.line_num, {k: (val or "") for k, val in row.items() if k}
        except UnicodeDecodeError:
            raise ValidationError(f"{src.name}이 UTF-8 파일이 아닙니다.", "엑셀에서 'CSV UTF-8' 형식으로 다시 저장하세요.") from None

    def import_(self, src: Path, *, dry_run: bool = False) -> ImportResult:
        result = ImportResult()
        number = v.id_number(self.repo.next_id())
        known = set(self.categories.names())
        ready: list[Transaction] = []
        for line_no, row in self._read_rows(src):
            try:
                category = v.parse_category_name(row.get("category", ""))
                if category not in known:
                    raise ValidationError(f"등록되지 않은 카테고리 '{category}'")
                tx = Transaction(
                    id=v.format_id(number),
                    type=v.parse_type(row.get("type", "")),  # type: ignore[arg-type]
                    date=v.parse_date(row.get("date", "")),
                    amount=v.parse_amount(row.get("amount", "")),
                    category=category,
                    memo=v.parse_memo(row.get("memo", "")),
                    tags=v.parse_tags(row.get("tags", "")),
                )
            except ValidationError as exc:
                result.skipped += 1
                result.problems.append((line_no, exc.message))
                continue
            ready.append(tx)
            number += 1
        if ready:
            result.first_id, result.last_id = ready[0].id, ready[-1].id
        if not dry_run:
            self.repo.add_many(ready)  # 검증을 모두 통과한 줄만 한 번에 저장
        result.imported = len(ready)
        return result
