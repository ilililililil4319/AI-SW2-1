"""CLI 계층: 명령줄을 해석해 알맞은 명령 함수를 부르고, 종료 코드를 돌려준다.

python -m budget_app <명령> [옵션]
모든 명령은 --help(-h)로 사용법을 볼 수 있다.
"""

from __future__ import annotations

import argparse
import sys
from typing import NoReturn, Sequence

from .. import __version__
from ..app import build_app
from ..config import ENV_DATA_DIR, resolve_data_dir
from ..decorators import handle_errors, print_error
from ..models.errors import ExitCode
from .commands import COMMANDS

EPILOG = """예시:
  python -m budget_app add
  python -m budget_app list --limit 5
  python -m budget_app search --from 2024-01-01 --to 2024-01-31 --category food
  python -m budget_app summary --month 2024-01 --top 3
  python -m budget_app budget set --month 2024-01 --amount 500000
  python -m budget_app export --out export.csv --month 2024-01
  python -m budget_app <명령> --help   (명령별 자세한 사용법)"""


_KO = {
    "usage: ": "사용법: ",
    "positional arguments": "사용할 수 있는 명령",
    "options": "옵션",
    "show this help message and exit": "이 도움말을 보여 주고 끝내기",
    "show program's version number and exit": "버전을 보여 주고 끝내기",
    "invalid choice: %(value)r (choose from %(choices)s)": "고를 수 없는 값 %(value)r (고를 수 있는 값: %(choices)s)",
    "the following arguments are required: %s": "꼭 필요한 옵션이 빠졌습니다: %s",
    "argument %(argument_name)s: %(message)s": "%(argument_name)s: %(message)s",
    "unrecognized arguments: %s": "알 수 없는 옵션: %s",
    "expected one argument": "값을 하나 적어야 합니다",
}
_original_gettext = argparse._  # type: ignore[attr-defined]


def _translate(text: str) -> str:
    """argparse가 쓰는 영어 고정 문구를 한국어로 (나머지는 그대로)."""
    return _KO.get(text) or str(_original_gettext(text))


argparse._ = _translate  # type: ignore[attr-defined]


class KoreanParser(argparse.ArgumentParser):
    """argparse의 영어 오류를 "[오류] 원인 / [힌트] 해결"로 바꾼다 (종료 코드 2)."""

    def error(self, message: str) -> NoReturn:
        print_error(f"명령 형식이 올바르지 않습니다: {message}", f"사용법 보기: {self.prog} --help")
        raise SystemExit(int(ExitCode.USAGE))


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--data-dir", default=argparse.SUPPRESS, metavar="DIR",
                        help=f"저장 폴더 (기본 ./data, 환경 변수 {ENV_DATA_DIR}로도 지정)")

    parser = KoreanParser(prog="python -m budget_app", description="나만의 용돈 기입장 (콘솔 가계부)",
                          epilog=EPILOG, formatter_class=argparse.RawDescriptionHelpFormatter,
                          parents=[common])
    parser.add_argument("--version", action="version", version=f"budget_app {__version__}")
    sub = parser.add_subparsers(dest="command", metavar="<명령>", parser_class=KoreanParser)
    for module in COMMANDS:
        module.register(sub, common)
    return parser


@handle_errors
def run(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        parser.print_help()
        return int(ExitCode.USAGE)
    ctx, notices = build_app(resolve_data_dir(getattr(args, "data_dir", None)))
    for notice in notices:
        print(notice)
    code: int = args.func(ctx, args)
    return code


def main(argv: Sequence[str] | None = None) -> int:
    try:
        return run(argv)
    except SystemExit as exc:  # --help(0), --version(0), 형식 오류(2)
        return exc.code if isinstance(exc.code, int) else int(ExitCode.USAGE)


if __name__ == "__main__":
    sys.exit(main())
