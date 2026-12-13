"""대화형 입력 도우미.

ask(): 한 칸을 입력받아 검사하고, 틀리면 원인과 힌트를 보여 준 뒤 다시 묻는다.
키보드가 아니라 파이프(echo ... |)로 입력이 들어오면 입력값을 화면에 다시 써서
로그만 봐도 무엇을 입력했는지 보이게 한다.
"""

from __future__ import annotations

import sys
from typing import Callable, TypeVar

from ..decorators import print_error
from ..models.errors import AppError, ValidationError

T = TypeVar("T")
MAX_TRIES = 5


def read_line(prompt: str) -> str:
    try:
        value = input(prompt)
    except EOFError:
        print()
        raise AppError("입력이 끝났습니다 (EOF).", "값을 모두 입력했는지 확인하세요. 취소하려면 Ctrl + C") from None
    if not sys.stdin.isatty():
        print(value)  # 파이프 입력이면 입력값을 화면(로그)에 남긴다
    return value


def ask(prompt: str, parse: Callable[[str], T], *, optional: bool = False, default: T | None = None) -> T:
    """parse가 ValidationError를 내면 다시 묻는다 (최대 MAX_TRIES번)."""
    for _ in range(MAX_TRIES):
        raw = read_line(prompt)
        if optional and not raw.strip():
            return default  # type: ignore[return-value]
        try:
            return parse(raw)
        except ValidationError as exc:
            print_error(exc.message, exc.hint)
    raise ValidationError(f"{MAX_TRIES}번 잘못 입력해 입력을 멈췄습니다.", "명령을 처음부터 다시 실행하세요.")
