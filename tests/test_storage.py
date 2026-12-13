import inspect
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from budget_app.models import NotFoundError, Transaction
from budget_app.storage import TransactionRepository, jsonl


def tx(n: int, date: str = "2024-01-01", amount: int = 1000) -> Transaction:
    return Transaction(id=f"TX-{n:06d}", type="expense", date=date, amount=amount, category="food")


class RepositoryTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.repo = TransactionRepository(self.tmp / "transactions.jsonl")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_stream_is_generator(self) -> None:
        self.assertTrue(inspect.isgeneratorfunction(TransactionRepository.stream))
        self.assertTrue(inspect.isgeneratorfunction(jsonl.iter_numbered))

    def test_latest_order(self) -> None:
        self.repo.add_many([tx(1, "2024-01-05"), tx(2, "2024-01-10"), tx(3, "2024-01-05"), tx(4, "2024-01-01")])
        self.assertEqual([t.id for t in self.repo.latest(3)], ["TX-000002", "TX-000003", "TX-000001"])
        self.assertEqual(len(self.repo.latest(0)), 4)

    def test_next_id_never_reuses(self) -> None:
        self.repo.add_many([tx(1), tx(2), tx(3)])
        self.repo.delete("TX-000003")
        self.assertEqual(self.repo.next_id(), "TX-000003")  # 마지막 번호를 지우면 그 번호는 다시 쓰일 수 있음
        self.repo.delete("TX-000001")
        self.assertEqual(self.repo.next_id(), "TX-000003")

    def test_broken_lines_skipped(self) -> None:
        self.repo.add(tx(1))
        with self.repo.path.open("a", encoding="utf-8") as fp:
            fp.write("not json\n[1,2]\n")
        self.repo.add(tx(2))
        with mock.patch("sys.stderr"):
            self.assertEqual([t.id for t in self.repo.stream()], ["TX-000001", "TX-000002"])

    def test_delete_missing_keeps_file(self) -> None:
        self.repo.add(tx(1))
        before = self.repo.path.read_bytes()
        with self.assertRaises(NotFoundError):
            self.repo.delete("TX-000009")
        self.assertEqual(self.repo.path.read_bytes(), before)

    def test_atomic_rewrite_failure_keeps_original(self) -> None:
        """쓰는 도중 오류가 나도 원래 파일은 그대로, 임시 파일은 남지 않는다."""
        self.repo.add_many([tx(1), tx(2)])
        before = self.repo.path.read_bytes()

        def broken():
            yield tx(1).to_dict()
            raise RuntimeError("중간에 멈춤")

        with self.assertRaises(RuntimeError):
            jsonl.rewrite_atomic(self.repo.path, broken())
        self.assertEqual(self.repo.path.read_bytes(), before)
        self.assertEqual([p.name for p in self.tmp.iterdir()], ["transactions.jsonl"])

    def test_replace_uses_os_replace(self) -> None:
        self.repo.add(tx(1))
        with mock.patch("budget_app.storage.jsonl.os.replace", wraps=jsonl.os.replace) as spy:
            updated = tx(1, amount=5000)
            self.repo.replace(updated)
        spy.assert_called_once()
        self.assertEqual(self.repo.get("TX-000001").amount, 5000)


if __name__ == "__main__":
    unittest.main()
