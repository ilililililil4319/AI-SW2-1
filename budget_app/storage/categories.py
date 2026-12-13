"""카테고리 저장소 (categories.jsonl).

카테고리는 수십 개 수준이라 한 번에 읽어도 된다.
파일이 비어 있으면 기본 카테고리를 자동으로 만든다 (미션 3번 "안 A").
"""

from __future__ import annotations

from pathlib import Path
from typing import Final

from ..models.errors import NotFoundError, ValidationError
from ..models.validators import parse_category_name
from . import jsonl

DEFAULT_CATEGORIES: Final[tuple[str, ...]] = ("food", "transport", "rent", "salary", "etc")


class CategoryStore:
    def __init__(self, path: Path) -> None:
        self.path = path

    def names(self) -> list[str]:
        names: list[str] = []
        for record in jsonl.iter_records(self.path):
            try:
                name = parse_category_name(str(record.get("name", "")))
            except ValidationError:
                jsonl.warn(f"{self.path.name}의 잘못된 카테고리를 건너뜁니다: {record}")
                continue
            if name not in names:
                names.append(name)
        return names

    def exists(self, name: str) -> bool:
        return name in self.names()

    def ensure_defaults(self) -> list[str]:
        """비어 있으면 기본 카테고리를 만들고, 만든 목록을 돌려준다."""
        if self.names():
            return []
        self._save(list(DEFAULT_CATEGORIES))
        return list(DEFAULT_CATEGORIES)

    def add(self, raw_name: str) -> str:
        name = parse_category_name(raw_name)
        names = self.names()
        if name in names:
            raise ValidationError(f"이미 있는 카테고리입니다: {name}", "category list로 목록을 확인하세요.")
        names.append(name)
        self._save(names)
        return name

    def remove(self, raw_name: str) -> str:
        name = parse_category_name(raw_name)
        names = self.names()
        if name not in names:
            raise NotFoundError(f"없는 카테고리입니다: {name}", "category list로 목록을 확인하세요.")
        names.remove(name)
        self._save(names)
        return name

    def require(self, raw_name: str) -> str:
        """등록된 카테고리인지 확인한다 (add, update, import에서 사용)."""
        name = parse_category_name(raw_name)
        names = self.names()
        if name not in names:
            raise ValidationError(
                f"등록되지 않은 카테고리입니다: {name}",
                f"등록된 카테고리: {', '.join(names) or '(없음)'} / 새로 만들려면: python -m budget_app category add",
            )
        return name

    def _save(self, names: list[str]) -> None:
        jsonl.rewrite_atomic(self.path, ({"name": n} for n in names))
