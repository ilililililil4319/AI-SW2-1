"""거래 서비스: 추가, 목록, 검색, 수정, 삭제의 규칙을 담당한다.

저장소(파일)와 화면(CLI) 사이에서 "무엇이 허용되는가"를 판단한다.
예: 카테고리는 등록된 것만, id는 저장소가 정한다, 수정할 값이 하나도 없으면 오류.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Any, cast

from ..models.errors import ValidationError
from ..models.transaction import SearchFilter, Transaction, TxType
from ..models import validators as v
from ..storage import CategoryStore, TransactionRepository


class LedgerService:
    def __init__(self, repo: TransactionRepository, categories: CategoryStore) -> None:
        self.repo = repo
        self.categories = categories

    def add(self, *, date: str, type: str, category: str, amount: int,
            memo: str = "", tags: list[str] | None = None) -> Transaction:
        tx = Transaction(
            id=self.repo.next_id(),
            type=cast(TxType, v.parse_type(type)),
            date=v.parse_date(date),
            amount=v.parse_amount(amount),
            category=self.categories.require(category),
            memo=v.parse_memo(memo),
            tags=list(tags or []),
        )
        return self.repo.add(tx)

    def latest(self, limit: int) -> list[Transaction]:
        return self.repo.latest(limit)

    def search(self, flt: SearchFilter, limit: int) -> list[Transaction]:
        if flt.date_from and flt.date_to and flt.date_from > flt.date_to:
            raise ValidationError("시작일이 종료일보다 늦습니다.", f"--from {flt.date_to} --to {flt.date_from} 처럼 바꿔 보세요.")
        return self.repo.latest(limit, flt.matches)

    def update(self, tx_id: str, changes: dict[str, Any]) -> tuple[Transaction, Transaction]:
        """바꿀 항목만 받아 검증 후 저장. (수정 전, 수정 후)를 돌려준다."""
        if not changes:
            raise ValidationError(
                "수정할 항목이 없습니다.",
                "예: update --id TX-000001 --amount 12000 (바꿀 수 있는 옵션: --date --type --category --amount --memo --tags)",
            )
        before = self.repo.get(v.parse_tx_id(tx_id))
        checked: dict[str, Any] = {}
        if "date" in changes:
            checked["date"] = v.parse_date(changes["date"])
        if "type" in changes:
            checked["type"] = v.parse_type(changes["type"])
        if "category" in changes:
            checked["category"] = self.categories.require(changes["category"])
        if "amount" in changes:
            checked["amount"] = v.parse_amount(changes["amount"])
        if "memo" in changes:
            checked["memo"] = v.parse_memo(changes["memo"])
        if "tags" in changes:
            checked["tags"] = v.parse_tags(changes["tags"])
        after = replace(before, **checked)
        self.repo.replace(after)
        return before, after

    def delete(self, tx_id: str) -> Transaction:
        return self.repo.delete(v.parse_tx_id(tx_id))
