"""예산 저장소 (budgets.jsonl). 한 달에 한 줄, 같은 달을 다시 정하면 덮어쓴다."""

from __future__ import annotations

from pathlib import Path

from ..models.errors import ValidationError
from ..models.transaction import Budget
from . import jsonl


class BudgetStore:
    def __init__(self, path: Path) -> None:
        self.path = path

    def all(self) -> list[Budget]:
        budgets: dict[str, Budget] = {}
        for record in jsonl.iter_records(self.path):
            try:
                budget = Budget.from_dict(record)
            except (ValidationError, KeyError, TypeError):
                jsonl.warn(f"{self.path.name}의 잘못된 예산 줄을 건너뜁니다: {record}")
                continue
            budgets[budget.month] = budget  # 같은 달이 여러 줄이면 마지막 값
        return sorted(budgets.values(), key=lambda b: b.month)

    def get(self, month: str) -> int | None:
        for budget in self.all():
            if budget.month == month:
                return budget.amount
        return None

    def set(self, month: str, amount: int) -> Budget:
        budgets = {b.month: b for b in self.all()}
        budgets[month] = Budget(month, amount)
        jsonl.rewrite_atomic(self.path, (b.to_dict() for b in sorted(budgets.values(), key=lambda b: b.month)))
        return budgets[month]
