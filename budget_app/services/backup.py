"""백업과 복구 (보너스 1).

backup create  → data/backups/backup-YYYYMMDD-HHMMSS.zip (저장 파일 전부)
backup list    → 백업 목록
backup restore → 지금 상태를 먼저 자동 백업한 뒤, 고른 백업으로 되돌린다.
"""

from __future__ import annotations

import os
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path

from ..config import DataPaths
from ..models.errors import NotFoundError, StorageError


class BackupService:
    def __init__(self, paths: DataPaths) -> None:
        self.paths = paths

    def create(self, label: str = "") -> Path:
        self.paths.backups.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        name = f"backup-{stamp}{'-' + label if label else ''}.zip"
        target = self.paths.backups / name
        n = 1
        while target.exists():  # 같은 초에 두 번 만들면 -2, -3 ...
            n += 1
            target = self.paths.backups / name.replace(".zip", f"-{n}.zip")
        try:
            with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                for path in self.paths.data_files():
                    if path.exists():
                        zf.write(path, arcname=path.name)
        except OSError as exc:
            target.unlink(missing_ok=True)
            raise StorageError(f"백업 파일을 만들 수 없습니다 ({exc.strerror}).", "디스크 공간과 폴더 권한을 확인하세요.") from None
        return target

    def entries(self) -> list[tuple[str, int, int]]:
        """(파일 이름, 크기 바이트, 들어 있는 파일 수) 목록, 최신이 위."""
        if not self.paths.backups.exists():
            return []
        items: list[tuple[str, int, int]] = []
        for path in sorted(self.paths.backups.glob("backup-*.zip"), reverse=True):
            try:
                with zipfile.ZipFile(path) as zf:
                    count = len(zf.namelist())
            except zipfile.BadZipFile:
                count = -1
            items.append((path.name, path.stat().st_size, count))
        return items

    def restore(self, name: str) -> tuple[Path, list[str]]:
        """백업으로 되돌린다. (복구 전에 만든 안전 백업, 복구한 파일 이름들)."""
        source = self.paths.backups / name
        if not source.exists():
            raise NotFoundError(f"없는 백업입니다: {name}", "backup list로 이름을 확인하세요.")
        allowed = {p.name for p in self.paths.data_files()}
        try:
            with zipfile.ZipFile(source) as zf:
                names = [n for n in zf.namelist() if n in allowed]
                safety = self.create(label="before-restore")
                for member in names:
                    # 파일마다 임시 파일로 푼 뒤 os.replace (원자적 교체)
                    fd, tmp = tempfile.mkstemp(dir=self.paths.root, prefix=f".{member}.", suffix=".tmp")
                    with os.fdopen(fd, "wb") as fp:
                        fp.write(zf.read(member))
                    os.replace(tmp, self.paths.root / member)
        except zipfile.BadZipFile:
            raise StorageError(f"백업 파일이 손상되었습니다: {name}", "다른 백업을 고르세요 (backup list).") from None
        return safety, names
