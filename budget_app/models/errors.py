"""오류 종류와 종료 코드.

사용자에게는 스택트레이스 대신 "원인 + 해결 힌트"만 보여 준다.
어떤 오류가 어떤 종료 코드로 끝나는지는 여기 한 곳에서 정한다.
"""

from __future__ import annotations

from enum import IntEnum


class ExitCode(IntEnum):
    """프로그램 종료 코드 (0 = 정상, 그 밖 = 오류)."""

    OK = 0
    INPUT = 1        # 입력값이 잘못됨 (날짜, 금액, 카테고리 ...)
    USAGE = 2        # 명령 형식이 잘못됨 (argparse)
    FILE = 3         # 파일을 읽거나 쓸 수 없음
    NOT_FOUND = 4    # 없는 id, 없는 카테고리, 없는 백업
    UNEXPECTED = 5   # 예상하지 못한 오류 (버그)
    INTERRUPTED = 130  # Ctrl + C


class AppError(Exception):
    """사용자에게 보여 줄 오류. message = 원인, hint = 해결 방법."""

    code: ExitCode = ExitCode.INPUT

    def __init__(self, message: str, hint: str = "", code: ExitCode | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.hint = hint
        if code is not None:
            self.code = code


class ValidationError(AppError):
    """입력 검증 실패 (재입력을 요구할 수 있는 오류)."""

    code = ExitCode.INPUT


class NotFoundError(AppError):
    """찾는 데이터가 없음."""

    code = ExitCode.NOT_FOUND


class StorageError(AppError):
    """저장 파일 문제."""

    code = ExitCode.FILE
