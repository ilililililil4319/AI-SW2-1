"""월별 요약 서비스: 총수입, 총지출, 잔액, 카테고리 TOP N, 예산 사용률.

거래를 한 건씩 흘려보내며(스트리밍) 합계만 기억한다.
그래서 거래가 10만 건이어도 메모리에는 "카테고리 수"만큼의 합계만 남는다.
"""

from __future__ import annotations

from collections import Counter

from ..models.transaction import MonthlySummary
from ..storage import BudgetStore, TransactionRepository

WARN_RATE = 80.0  # 이 비율(%) 이상이면 주의 문구


class ReportService:
    def __init__(self, repo: TransactionRepository, budgets: BudgetStore) -> None:
        self.repo = repo
        self.budgets = budgets

    def monthly(self, month: str, top: int = 3) -> MonthlySummary:
        result = MonthlySummary(month=month)
        by_category: Counter[str] = Counter()
        for tx in self.repo.filtered(lambda t: t.month == month):
            result.count += 1
            if tx.type == "income":
                result.income += tx.amount
            else:
                result.expense += tx.amount
                by_category[tx.category] += tx.amount
        # 금액이 같으면 이름순으로 (실행할 때마다 순서가 같도록)
        ranked = sorted(by_category.items(), key=lambda kv: (-kv[1], kv[0]))
        result.top = ranked[: max(top, 0)]
        result.budget = self.budgets.get(month)
        return result

    def set_budget(self, month: str, amount: int) -> None:
        self.budgets.set(month, amount)
