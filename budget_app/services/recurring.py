"""반복 내역 (보너스 2): 월급, 월세처럼 매달 같은 거래를 규칙으로 등록하고
recurring apply --month YYYY-MM 으로 그 달 거래를 만든다.
같은 달에 두 번 실행해도 한 번만 만든다 (규칙의 applied 목록으로 확인).
"""

from __future__ import annotations

import calendar
from typing import cast

from ..models.errors import ValidationError
from ..models.transaction import RecurringRule, Transaction, TxType
from ..models import validators as v
from ..storage import CategoryStore, RecurringStore, TransactionRepository


class RecurringService:
    def __init__(self, store: RecurringStore, repo: TransactionRepository, categories: CategoryStore) -> None:
        self.store = store
        self.repo = repo
        self.categories = categories

    def add(self, *, day: int, type: str, category: str, amount: int, memo: str = "", tags: list[str] | None = None) -> RecurringRule:
        if not 1 <= day <= 31:
            raise ValidationError(f"날짜(일)는 1~31이어야 합니다: {day}", "예: --day 25 (그 달에 없는 날이면 말일에 만듭니다)")
        rule = RecurringRule(
            id=self.store.next_id(), day=day, type=cast(TxType, v.parse_type(type)),
            category=self.categories.require(category), amount=v.parse_amount(amount),
            memo=v.parse_memo(memo), tags=list(tags or []),
        )
        self.store.save_all(self.store.all() + [rule])
        return rule

    def rules(self) -> list[RecurringRule]:
        return self.store.all()

    def remove(self, rule_id: str) -> RecurringRule:
        rule = self.store.get(rule_id)
        self.store.save_all([r for r in self.store.all() if r.id != rule.id])
        return rule

    def apply(self, month: str) -> tuple[list[Transaction], list[str]]:
        """(새로 만든 거래, 이미 만들어서 건너뛴 규칙 id)."""
        month = v.parse_month(month)
        year, mon = int(month[:4]), int(month[5:])
        last_day = calendar.monthrange(year, mon)[1]
        rules = self.store.all()
        number = v.id_number(self.repo.next_id())
        created: list[Transaction] = []
        skipped: list[str] = []
        for rule in rules:
            if month in rule.applied:
                skipped.append(rule.id)
                continue
            day = min(rule.day, last_day)
            created.append(Transaction(
                id=v.format_id(number), type=rule.type, date=f"{month}-{day:02d}",
                amount=rule.amount, category=rule.category, memo=rule.memo,
                tags=v.parse_tags(",".join(rule.tags + ["recurring", rule.id])),
            ))
            number += 1
            rule.applied.append(month)
        if created:
            self.repo.add_many(created)   # 1) 거래 저장
            self.store.save_all(rules)    # 2) 만든 달 기록
        return created, skipped
