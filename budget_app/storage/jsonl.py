"""JSONL 파일 입출력 (한 줄 = JSON 1개).

- iter_records: 제너레이터. 파일을 한 번에 읽지 않고 한 줄씩 꺼내 준다.
- append_records: 맨 끝에 줄을 덧붙인다 (add, import).
- rewrite_atomic: 임시 파일에 다 쓴 뒤 os.replace로 한 번에 바꾼다 (update, delete).
  쓰는 도중 프로그램이 멈춰도 원래 파일은 그대로 남는다.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any, Iterable, Iterator

from ..models.errors import StorageError

ENCODING = "utf-8"


def _file_error(path: Path, exc: OSError, action: str) -> StorageError:
    if isinstance(exc, PermissionError):
        hint = f"파일 권한을 확인하세요: ls -l {path.parent}"
    elif isinstance(exc, (FileExistsError, NotADirectoryError)):
        hint = "저장 폴더 경로에 같은 이름의 파일이 있습니다. --data-dir 경로를 확인하세요."
    elif isinstance(exc, IsADirectoryError):
        hint = "같은 이름의 폴더가 있습니다. 폴더 이름을 바꾸거나 --data-dir로 다른 폴더를 쓰세요."
    else:
        hint = "디스크 공간과 경로를 확인하세요. --data-dir로 다른 폴더를 쓸 수도 있습니다."
    return StorageError(f"{path.name} 파일을 {action} 수 없습니다 ({exc.strerror or exc}).", hint)


def ensure_file(path: Path) -> bool:
    """파일이 없으면 빈 파일을 만든다. 새로 만들었으면 True."""
    if path.exists():
        if path.is_dir():
            raise _file_error(path, IsADirectoryError(21, "Is a directory"), "만들")
        return False
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
    except OSError as exc:
        raise _file_error(path, exc, "만들") from None
    return True


def iter_records(path: Path) -> Iterator[dict[str, Any]]:
    """파일을 한 줄씩 읽어 dict를 하나씩 내보낸다 (yield)."""
    for _, record in iter_numbered(path):
        yield record


def iter_numbered(path: Path) -> Iterator[tuple[int, dict[str, Any]]]:
    """(줄 번호, dict)를 하나씩 내보낸다 (yield).

    메모리에는 지금 읽는 한 줄만 있다. 깨진 줄은 경고를 보여 주고 건너뛴다.
    """
    if not path.exists():
        return
    try:
        with path.open("r", encoding=ENCODING) as fp:
            for line_no, line in enumerate(fp, start=1):
                line = line.strip()
                if not line:
                    continue
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    warn(f"{path.name} {line_no}번째 줄이 JSON 형식이 아니어서 건너뜁니다.")
                    continue
                if not isinstance(record, dict):
                    warn(f"{path.name} {line_no}번째 줄이 객체({{...}})가 아니어서 건너뜁니다.")
                    continue
                yield line_no, record
    except UnicodeDecodeError:
        raise StorageError(f"{path.name} 파일이 UTF-8이 아닙니다.", "백업에서 복구하거나(backup restore) 파일 인코딩을 확인하세요.") from None
    except OSError as exc:
        raise _file_error(path, exc, "읽을") from None


def _dump(record: dict[str, Any]) -> str:
    return json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n"


def append_records(path: Path, records: Iterable[dict[str, Any]]) -> int:
    """파일 끝에 덧붙인다. 덧붙인 줄 수를 돌려준다."""
    lines = [_dump(r) for r in records]
    if not lines:
        return 0
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding=ENCODING) as fp:
            fp.write("".join(lines))
            fp.flush()
            os.fsync(fp.fileno())
    except OSError as exc:
        raise _file_error(path, exc, "쓸") from None
    return len(lines)


def rewrite_atomic(path: Path, records: Iterable[dict[str, Any]]) -> int:
    """임시 파일에 모두 쓴 뒤 원래 파일과 한 번에 바꾼다 (원자적 교체).

    records가 제너레이터여도 된다: 원래 파일을 한 줄씩 읽으면서 임시 파일에 쓴다.
    중간에 오류가 나면 임시 파일만 지우고 원래 파일은 건드리지 않는다.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    tmp = Path(tmp_name)
    count = 0
    try:
        with os.fdopen(fd, "w", encoding=ENCODING) as fp:
            for record in records:
                fp.write(_dump(record))
                count += 1
            fp.flush()
            os.fsync(fp.fileno())
        os.replace(tmp, path)  # 같은 폴더 안 rename = 원자적
    except OSError as exc:
        tmp.unlink(missing_ok=True)
        raise _file_error(path, exc, "바꿀") from None
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
    return count


def warn(message: str) -> None:
    """작업은 계속하지만 알려야 할 일 (stderr)."""
    print(f"[경고] {message}", file=sys.stderr)
