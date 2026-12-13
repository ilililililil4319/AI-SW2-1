"""저장 폴더와 파일 이름.

우선순위: --data-dir 옵션 > 환경 변수 BUDGET_DATA_DIR > 기본값 ./data
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Final

DEFAULT_DATA_DIR: Final = "data"
ENV_DATA_DIR: Final = "BUDGET_DATA_DIR"


@dataclass(frozen=True, slots=True)
class DataPaths:
    root: Path

    @property
    def transactions(self) -> Path:
        return self.root / "transactions.jsonl"

    @property
    def categories(self) -> Path:
        return self.root / "categories.jsonl"

    @property
    def budgets(self) -> Path:
        return self.root / "budgets.jsonl"

    @property
    def recurring(self) -> Path:
        return self.root / "recurring.jsonl"

    @property
    def log(self) -> Path:
        return self.root / "app.log"

    @property
    def backups(self) -> Path:
        return self.root / "backups"

    def required_files(self) -> list[Path]:
        """미션 필수 저장 파일 3개."""
        return [self.transactions, self.categories, self.budgets]

    def data_files(self) -> list[Path]:
        """백업 대상 (필수 3개 + 반복 규칙)."""
        return [*self.required_files(), self.recurring]


def resolve_data_dir(option: str | None) -> Path:
    raw = option or os.environ.get(ENV_DATA_DIR) or DEFAULT_DATA_DIR
    return Path(raw).expanduser()
