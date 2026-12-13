"""테스트 도우미: 임시 폴더에서 CLI를 실행하고 (종료 코드, 표준출력, 표준오류)를 돌려준다."""

from __future__ import annotations

import io
import shutil
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from budget_app.cli.main import main

ROOT = Path(__file__).resolve().parent.parent
SAMPLES = ROOT / "samples"


class CliTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="budget-test-"))
        self.data = self.tmp / "data"

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def cli(self, *args: str, stdin: str = "") -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with mock.patch("sys.stdin", io.StringIO(stdin)), redirect_stdout(out), redirect_stderr(err):
            code = main(["--data-dir", str(self.data), *args])
        return code, out.getvalue(), err.getvalue()

    def load_samples(self) -> None:
        code, _, _ = self.cli("import", "--from", str(SAMPLES / "import.csv"))
        self.assertEqual(code, 0)
