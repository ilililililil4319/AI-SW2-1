"""카테고리 서비스: 추가, 목록, 삭제(사용 중이면 막거나 대체 카테고리로 옮김)."""

from __future__ import annotations

from ..models.errors import NotFoundError, ValidationError
from ..models.validators import parse_category_name
from ..storage import CategoryStore, TransactionRepository


class CategoryService:
    def __init__(self, repo: TransactionRepository, categories: CategoryStore) -> None:
        self.repo = repo
        self.categories = categories

    def with_counts(self) -> list[tuple[str, int]]:
        """(카테고리, 사용 건수) 목록. 거래 파일은 한 번만 훑는다."""
        names = self.categories.names()
        counts = dict.fromkeys(names, 0)
        for tx in self.repo.stream():
            if tx.category in counts:
                counts[tx.category] += 1
        return [(n, counts[n]) for n in names]

    def add(self, name: str) -> str:
        return self.categories.add(name)

    def remove(self, raw_name: str, replace_with: str | None = None) -> int:
        """삭제한다. 쓰는 거래가 있으면 replace_with가 꼭 필요하다. 옮긴 건수를 돌려준다."""
        name = parse_category_name(raw_name)
        if not self.categories.exists(name):
            raise NotFoundError(f"없는 카테고리입니다: {name}", "category list로 목록을 확인하세요.")
        used = self.repo.count(lambda t: t.category == name)
        if used and not replace_with:
            raise ValidationError(
                f"'{name}' 카테고리를 쓰는 거래가 {used}건 있어 삭제할 수 없습니다.",
                f"다른 카테고리로 옮기며 삭제하려면: category remove --name {name} --replace etc",
            )
        moved = 0
        if replace_with:
            target = self.categories.require(replace_with)
            if target == name:
                raise ValidationError("대체 카테고리가 삭제할 카테고리와 같습니다.", "다른 카테고리를 고르세요.")
            if used:
                moved = self.repo.rename_category(name, target)  # 1) 거래를 먼저 옮기고
        self.categories.remove(name)                              # 2) 그다음 카테고리 삭제
        return moved
