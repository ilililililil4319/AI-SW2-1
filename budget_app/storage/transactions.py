"""거래 저장소 (transactions.jsonl).

거래 파일은 계속 커지므로 한 번에 읽지 않는다.
모든 조회는 stream() 제너레이터를 지나가고,
최신순 N건은 heapq.nlargest로 "N건만 기억"하며 고른다.
"""

from __future__ import annotations

import heapq
from pathlib import Path
from typing import Callable, Iterable, Iterator

from ..models.errors import NotFoundError, ValidationError
from ..models.transaction import Transaction
from ..models.validators import format_id, id_number
from . import jsonl

Predicate = Callable[[Transaction], bool]


class TransactionRepository:
    """거래 내역을 파일에 저장하고 꺼내는 일만 한다 (계산, 화면 출력은 하지 않음)."""

    def __init__(self, path: Path) -> None:
        self.path = path

    # ---------- 읽기 (모두 제너레이터 기반) ----------
    def stream(self) -> Iterator[Transaction]:
        """파일의 거래를 한 건씩 내보낸다. 검증에 실패한 줄은 경고 후 건너뛴다."""
        for line_no, record in jsonl.iter_numbered(self.path):
            try:
                yield Transaction.from_dict(record)
            except (ValidationError, TypeError, ValueError) as exc:
                reason = exc.message if isinstance(exc, ValidationError) else str(exc)
                jsonl.warn(f"{self.path.name} {line_no}번째 줄의 거래를 건너뜁니다: {reason}")

    def filtered(self, predicate: Predicate | None = None) -> Iterator[Transaction]:
        """조건에 맞는 거래만 내보낸다 (역시 제너레이터)."""
        return (tx for tx in self.stream() if predicate is None or predicate(tx))

    def latest(self, limit: int, predicate: Predicate | None = None) -> list[Transaction]:
        """최신순 limit건. 메모리에는 limit건만 남는다. limit <= 0 이면 전부."""
        source = self.filtered(predicate)
        if limit <= 0:
            return sorted(source, key=Transaction.sort_key, reverse=True)
        return heapq.nlargest(limit, source, key=Transaction.sort_key)

    def get(self, tx_id: str) -> Transaction:
        for tx in self.stream():
            if tx.id == tx_id:
                return tx
        raise NotFoundError(f"없는 데이터입니다: id={tx_id}", "list 또는 search 명령으로 id를 확인하세요.")

    def next_id(self) -> str:
        """지금까지 쓴 가장 큰 번호 + 1 (삭제된 번호는 다시 쓰지 않음)."""
        biggest = max((id_number(tx.id) for tx in self.stream()), default=0)
        return format_id(biggest + 1)

    def count(self, predicate: Predicate | None = None) -> int:
        return sum(1 for _ in self.filtered(predicate))

    # ---------- 쓰기 ----------
    def add(self, tx: Transaction) -> Transaction:
        jsonl.append_records(self.path, [tx.to_dict()])
        return tx

    def add_many(self, txs: Iterable[Transaction]) -> int:
        return jsonl.append_records(self.path, (tx.to_dict() for tx in txs))

    def replace(self, updated: Transaction) -> Transaction:
        """같은 id의 거래를 바꾼다. 원래 파일을 한 줄씩 읽으며 임시 파일에 쓴 뒤 교체."""
        self.get(updated.id)  # 없으면 NotFoundError (파일은 건드리지 않음)
        jsonl.rewrite_atomic(
            self.path,
            (updated.to_dict() if tx.id == updated.id else tx.to_dict() for tx in self.stream()),
        )
        return updated

    def delete(self, tx_id: str) -> Transaction:
        target = self.get(tx_id)
        jsonl.rewrite_atomic(self.path, (tx.to_dict() for tx in self.stream() if tx.id != tx_id))
        return target

    def rename_category(self, old: str, new: str) -> int:
        """old 카테고리를 쓰는 거래를 new로 바꾼다. 바꾼 건수를 돌려준다."""
        changed = 0

        def rows() -> Iterator[dict[str, object]]:
            nonlocal changed
            for tx in self.stream():
                if tx.category == old:
                    tx.category = new
                    changed += 1
                yield tx.to_dict()

        jsonl.rewrite_atomic(self.path, rows())
        return changed
