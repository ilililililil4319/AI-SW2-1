"""공통 관심사를 데코레이터로 분리한다.

명령 함수(add, list ...)에는 "그 명령이 하는 일"만 남기고,
모든 명령에 똑같이 필요한 일은 여기서 한 번만 만든다.

- handle_errors : 예외 → "[오류] 원인 / [힌트] 해결 방법" + 종료 코드 (스택트레이스 숨김)
- log_call      : 실행 기록을 data/app.log에 한 줄씩 남김 (명령, 결과 코드, 걸린 시간)
- timed         : 걸린 시간 측정, BUDGET_TIMING=1이면 화면(stderr)에 표시
"""

from __future__ import annotations

import functools
import os
import sys
import time
import traceback
from datetime import datetime
from pathlib import Path
from typing import Callable, ParamSpec, TypeVar

from .models.errors import AppError, ExitCode

P = ParamSpec("P")
R = TypeVar("R")


def print_error(message: str, hint: str = "") -> None:
    print(f"[오류] {message}", file=sys.stderr)
    if hint:
        print(f"[힌트] {hint}", file=sys.stderr)


def handle_errors(func: Callable[P, int]) -> Callable[P, int]:
    """예외를 잡아 사용자용 문구와 종료 코드로 바꾼다."""

    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> int:
        try:
            return func(*args, **kwargs)
        except AppError as exc:
            print_error(exc.message, exc.hint)
            return int(exc.code)
        except KeyboardInterrupt:
            print("\n[중단] 사용자가 Ctrl + C로 멈췄습니다. 저장하지 않은 입력은 버렸습니다.", file=sys.stderr)
            return int(ExitCode.INTERRUPTED)
        except OSError as exc:
            print_error(f"파일 작업 중 문제가 생겼습니다: {exc.strerror or exc}",
                        "경로, 권한, 디스크 공간을 확인하세요. --data-dir로 다른 폴더를 쓸 수도 있습니다.")
            return int(ExitCode.FILE)
        except Exception as exc:  # noqa: BLE001 - 마지막 안전망
            if os.environ.get("BUDGET_DEBUG") == "1":
                traceback.print_exc()
            print_error(f"예상하지 못한 문제가 생겼습니다 ({type(exc).__name__}).",
                        "BUDGET_DEBUG=1 을 앞에 붙여 다시 실행하면 자세한 내용이 보입니다.")
            return int(ExitCode.UNEXPECTED)

    return wrapper


def timed(func: Callable[P, R]) -> Callable[P, R]:
    """걸린 시간을 재서 wrapper.last_ms에 남긴다. BUDGET_TIMING=1이면 출력."""

    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed = (time.perf_counter() - start) * 1000
            wrapper.last_ms = elapsed  # type: ignore[attr-defined]
            if os.environ.get("BUDGET_TIMING") == "1":
                name = f"{func.__module__.rsplit('.', 1)[-1]}.{func.__name__}"
                print(f"[시간] {name}: {elapsed:.1f} ms", file=sys.stderr)

    wrapper.last_ms = 0.0  # type: ignore[attr-defined]
    return wrapper


def log_call(command: str, log_path: Callable[..., Path]) -> Callable[[Callable[P, int]], Callable[P, int]]:
    """명령 실행 기록을 파일에 남기는 데코레이터를 만든다.

    log_path: 함수 인자에서 로그 파일 경로를 꺼내는 함수 (예: lambda ctx, args: ctx.paths.log)
    기록 형식(탭 구분): 시각  명령  결과코드  걸린시간ms
    로그를 못 써도 명령 자체는 실패시키지 않는다.
    """

    def decorator(func: Callable[P, int]) -> Callable[P, int]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> int:
            start = time.perf_counter()
            code: int | str = "?"
            try:
                code = func(*args, **kwargs)
                return code
            except AppError as exc:
                code = int(exc.code)
                raise
            except BaseException as exc:
                code = type(exc).__name__
                raise
            finally:
                elapsed = (time.perf_counter() - start) * 1000
                try:
                    path = log_path(*args, **kwargs)
                    path.parent.mkdir(parents=True, exist_ok=True)
                    with path.open("a", encoding="utf-8") as fp:
                        fp.write(f"{datetime.now():%Y-%m-%d %H:%M:%S}\t{command}\t{code}\t{elapsed:.1f}ms\n")
                except OSError:
                    pass

        return wrapper

    return decorator
