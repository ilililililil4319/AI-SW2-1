"""명령 파일들이 함께 쓰는 것: 명령 함수의 모양, 로그 경로, 옵션 검사 도우미."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any, Callable

from ...app import AppContext
from ...models import validators as v

CommandFunc = Callable[[AppContext, argparse.Namespace], int]
Sub = Any  # argparse._SubParsersAction (내부 클래스라 Any로 둔다)


def log_path(ctx: AppContext, args: argparse.Namespace) -> Path:
    """log_call 데코레이터가 로그 파일 위치를 알 수 있게 한다."""
    return ctx.paths.log


# argparse의 type= 에 넣는 검사 함수: 틀리면 ValidationError → handle_errors가 처리
def opt_date(text: str) -> str:
    return v.parse_date(text)


def opt_month(text: str) -> str:
    return v.parse_month(text)


def opt_positive_int(text: str) -> int:
    return v.parse_amount(text)


def opt_limit(text: str) -> int:
    if not text.strip().isdigit():
        raise argparse.ArgumentTypeError(f"0 이상의 정수여야 합니다: {text}")
    return int(text)
