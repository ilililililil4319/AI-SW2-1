"""반복 내역 저장소 (recurring.jsonl, 보너스)."""

from __future__ import annotations

from pathlib import Path

from ..models.errors import NotFoundError
from ..models.transaction import RecurringRule
from . import jsonl


class RecurringStore:
    def __init__(self, path: Path) -> None:
        self.path = path

    def all(self) -> list[RecurringRule]:
        rules: list[RecurringRule] = []
        for record in jsonl.iter_records(self.path):
            try:
                rules.append(RecurringRule.from_dict(record))
            except Exception:  # noqa: BLE001 - 깨진 규칙 한 줄 때문에 전체가 멈추지 않게
                jsonl.warn(f"{self.path.name}의 잘못된 규칙을 건너뜁니다: {record}")
        return rules

    def next_id(self) -> str:
        biggest = max((int(r.id[3:]) for r in self.all() if r.id[3:].isdigit()), default=0)
        return f"RC-{biggest + 1:03d}"

    def get(self, rule_id: str) -> RecurringRule:
        for rule in self.all():
            if rule.id == rule_id.upper():
                return rule
        raise NotFoundError(f"없는 반복 규칙입니다: {rule_id}", "recurring list로 id를 확인하세요.")

    def save_all(self, rules: list[RecurringRule]) -> None:
        jsonl.rewrite_atomic(self.path, (r.to_dict() for r in rules))
