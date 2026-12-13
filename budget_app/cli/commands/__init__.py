"""명령 목록. 명령 하나 = 파일 하나. 새 명령은 파일을 만들고 여기 한 줄만 추가한다."""

from types import ModuleType

from . import add, delete, list_cmd, search, update

COMMANDS: list[ModuleType] = [
    add, list_cmd, search, update, delete,
]
