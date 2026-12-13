"""저장소와 서비스를 한 번에 만들어 묶는다 (명령 함수는 이것 하나만 받는다).

처음 실행(저장 파일이 없을 때)이면 파일을 만들고 안내 문구를 보여 준다.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .config import DataPaths
from .services import BackupService, CategoryService, CsvService, LedgerService, RecurringService, ReportService
from .storage import BudgetStore, CategoryStore, RecurringStore, TransactionRepository
from .storage.jsonl import ensure_file


@dataclass(slots=True)
class AppContext:
    paths: DataPaths
    repo: TransactionRepository
    categories: CategoryStore
    budgets: BudgetStore
    ledger: LedgerService
    report: ReportService
    category: CategoryService
    csv: CsvService
    backup: BackupService
    recurring: RecurringService


def init_storage(paths: DataPaths) -> list[str]:
    """필수 파일 3개를 준비한다. 사용자에게 보여 줄 안내 문구 목록을 돌려준다."""
    notices: list[str] = []
    created = [p.name for p in paths.required_files() if ensure_file(p)]
    if created:
        notices.append(f"[안내] 저장 파일을 새로 만들었습니다: {paths.root}/ ({', '.join(created)})")
    defaults = CategoryStore(paths.categories).ensure_defaults()
    if defaults:
        notices.append(f"[안내] 카테고리가 비어 있어 기본 카테고리를 만들었습니다: {', '.join(defaults)}")
    return notices


def build_app(data_dir: Path) -> tuple[AppContext, list[str]]:
    paths = DataPaths(data_dir)
    notices = init_storage(paths)
    repo = TransactionRepository(paths.transactions)
    categories = CategoryStore(paths.categories)
    budgets = BudgetStore(paths.budgets)
    ctx = AppContext(
        paths=paths, repo=repo, categories=categories, budgets=budgets,
        ledger=LedgerService(repo, categories),
        report=ReportService(repo, budgets),
        category=CategoryService(repo, categories),
        csv=CsvService(repo, categories),
        backup=BackupService(paths),
        recurring=RecurringService(RecurringStore(paths.recurring), repo, categories),
    )
    return ctx, notices
