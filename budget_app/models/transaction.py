"""데이터 모델 (dataclass).

파일에는 dict(JSON 한 줄)로, 프로그램 안에서는 dataclass로 다룬다.
dict → dataclass로 바꿀 때(from_dict) 검증을 한 번 더 해서
손으로 고친 파일이나 깨진 줄이 프로그램 안으로 들어오지 않게 한다.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal, Mapping, cast

from . import validators as v
from .errors import ValidationError

TxType = Literal["income", "expense"]


@dataclass(slots=True)
class Transaction:
    """거래 내역 1건."""

    id: str
    type: TxType
    date: str          # YYYY-MM-DD
    amount: int        # 항상 양수, 수입/지출은 type으로 구분
    category: str
    memo: str = ""
    tags: list[str] = field(default_factory=list)

    @property
    def month(self) -> str:
        """'2024-01-15' → '2024-01'."""
        return self.date[:7]

    def sort_key(self) -> tuple[str, int]:
        """최신순 정렬 기준: 날짜, 같은 날이면 나중에 만든 id."""
        return (self.date, v.id_number(self.id))

    def signed_amount(self) -> int:
        """수입은 +, 지출은 -."""
        return self.amount if self.type == "income" else -self.amount

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "type": self.type,
            "date": self.date,
            "amount": self.amount,
            "category": self.category,
            "memo": self.memo,
            "tags": list(self.tags),
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "Transaction":
        """파일에서 읽은 dict를 검증하며 Transaction으로 바꾼다."""
        try:
            tags_raw = data.get("tags", [])
            tags = v.parse_tags(",".join(tags_raw) if isinstance(tags_raw, list) else str(tags_raw))
            return cls(
                id=v.parse_tx_id(str(data["id"])),
                type=cast(TxType, v.parse_type(str(data["type"]))),
                date=v.parse_date(str(data["date"])),
                amount=v.parse_amount(data["amount"]),
                category=v.parse_category_name(str(data["category"])),
                memo=v.parse_memo(str(data.get("memo", "") or "")),
                tags=tags,
            )
        except KeyError as exc:
            raise ValidationError(f"필수 항목이 없습니다: {exc.args[0]}") from None


@dataclass(slots=True)
class Budget:
    """월 예산."""

    month: str   # YYYY-MM
    amount: int

    def to_dict(self) -> dict[str, Any]:
        return {"month": self.month, "amount": self.amount}

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "Budget":
        return cls(month=v.parse_month(str(data["month"])), amount=v.parse_amount(data["amount"]))


@dataclass(slots=True)
class RecurringRule:
    """반복 내역 규칙 (보너스): 매달 day일에 같은 거래를 만든다."""

    id: str              # RC-001
    day: int             # 1~31 (그 달에 없는 날이면 말일)
    type: TxType
    category: str
    amount: int
    memo: str = ""
    tags: list[str] = field(default_factory=list)
    applied: list[str] = field(default_factory=list)  # 이미 만든 달 (중복 생성 방지)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id, "day": self.day, "type": self.type, "category": self.category,
            "amount": self.amount, "memo": self.memo, "tags": list(self.tags), "applied": list(self.applied),
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "RecurringRule":
        return cls(
            id=str(data["id"]),
            day=int(data["day"]),
            type=cast(TxType, v.parse_type(str(data["type"]))),
            category=v.parse_category_name(str(data["category"])),
            amount=v.parse_amount(data["amount"]),
            memo=str(data.get("memo", "")),
            tags=[str(t) for t in data.get("tags", [])],
            applied=[str(m) for m in data.get("applied", [])],
        )


@dataclass(slots=True)
class SearchFilter:
    """search, export에서 쓰는 조건. 비어 있는 조건은 검사하지 않는다."""

    date_from: str | None = None
    date_to: str | None = None
    category: str | None = None
    type: str | None = None
    keyword: str | None = None
    tag: str | None = None

    def matches(self, tx: Transaction) -> bool:
        if self.date_from and tx.date < self.date_from:
            return False
        if self.date_to and tx.date > self.date_to:
            return False
        if self.category and tx.category != self.category:
            return False
        if self.type and tx.type != self.type:
            return False
        if self.keyword and self.keyword.lower() not in tx.memo.lower():
            return False
        if self.tag and self.tag not in tx.tags:
            return False
        return True

    def is_empty(self) -> bool:
        return not any((self.date_from, self.date_to, self.category, self.type, self.keyword, self.tag))


@dataclass(slots=True)
class MonthlySummary:
    """summary 결과."""

    month: str
    income: int = 0
    expense: int = 0
    count: int = 0
    top: list[tuple[str, int]] = field(default_factory=list)
    budget: int | None = None

    @property
    def balance(self) -> int:
        return self.income - self.expense

    @property
    def usage(self) -> float | None:
        """예산 사용률(%). 예산이 없으면 None."""
        if not self.budget:
            return None
        return self.expense / self.budget * 100
