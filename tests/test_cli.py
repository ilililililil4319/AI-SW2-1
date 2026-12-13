"""미션 기능 요구사항을 CLI 그대로 실행해 확인한다."""

import csv
import unittest

from tests.helpers import SAMPLES, CliTestCase


class InitTest(CliTestCase):
    def test_first_run_creates_three_files_and_defaults(self) -> None:
        code, out, _ = self.cli("category", "list")
        self.assertEqual(code, 0)
        self.assertIn("저장 파일을 새로 만들었습니다", out)
        for name in ["transactions.jsonl", "categories.jsonl", "budgets.jsonl"]:
            self.assertTrue((self.data / name).exists(), name)
        self.assertIn("- food", out)

    def test_every_command_has_help(self) -> None:
        for cmd in [[], ["add"], ["list"], ["search"], ["summary"], ["budget"], ["budget", "set"], ["category"],
                    ["category", "remove"], ["update"], ["delete"], ["export"], ["import"], ["backup"], ["recurring"]]:
            with self.subTest(cmd=cmd):
                code, out, _ = self.cli(*cmd, "--help")
                self.assertEqual(code, 0)
                self.assertIn("사용법", out)


class AddListTest(CliTestCase):
    def test_add_with_retries(self) -> None:
        stdin = "2024-13-40\n2024-01-15\nexpens\nexpense\nfoood\nfood\n0\n15000\n점심\nmeal\n"
        code, out, err = self.cli("add", stdin=stdin)
        self.assertEqual(code, 0)
        self.assertIn("[저장 완료] id=TX-000001", out)
        self.assertIn("[오류] 날짜 형식이 올바르지 않습니다", err)
        self.assertIn("[힌트]", err)
        self.assertNotIn("Traceback", err)

    def test_list_latest_with_limit(self) -> None:
        self.load_samples()
        code, out, _ = self.cli("list", "--limit", "3")
        self.assertEqual(code, 0)
        ids = [line.split("|")[0].strip() for line in out.splitlines() if line.startswith("TX-")]
        self.assertEqual(ids, ["TX-000012", "TX-000011", "TX-000010"])


class SearchSummaryBudgetTest(CliTestCase):
    def test_search_conditions(self) -> None:
        self.load_samples()
        _, out, _ = self.cli("search", "--from", "2024-01-01", "--to", "2024-01-31", "--category", "food")
        self.assertIn("(3건 찾음", out)
        _, out, _ = self.cli("search", "-q", "월급", "--type", "income")
        self.assertIn("(2건 찾음", out)
        _, out, _ = self.cli("search", "--tag", "회식")
        self.assertIn("TX-000005", out)

    def test_summary_budget_warning(self) -> None:
        self.load_samples()
        self.cli("budget", "set", "--month", "2024-01", "--amount", "200000")
        code, out, _ = self.cli("summary", "--month", "2024-01", "--top", "2")
        self.assertEqual(code, 0)
        self.assertIn("총 수입: 3,000,000원", out)
        self.assertIn("총 지출: 224,000원", out)
        self.assertIn("잔액: 2,776,000원", out)
        self.assertIn("사용률 112.0%", out)
        self.assertIn("[경고]", out)
        self.assertIn("1) rent", out)
        self.assertNotIn("3) ", out)

    def test_summary_no_data(self) -> None:
        code, out, _ = self.cli("summary", "--month", "2030-01")
        self.assertEqual(code, 0)
        self.assertIn("데이터 없음", out)


class UpdateDeleteCategoryTest(CliTestCase):
    def test_update_and_missing_id(self) -> None:
        self.load_samples()
        code, out, _ = self.cli("update", "--id", "TX-000004", "--amount", "13000", "--memo", "김밥")
        self.assertEqual(code, 0)
        self.assertIn("후: TX-000004 | 2024-01-08 | expense | food | 13,000 | 김밥", out)
        code, _, err = self.cli("update", "--id", "TX-000999", "--amount", "1")
        self.assertEqual(code, 4)
        self.assertIn("없는 데이터", err)

    def test_delete(self) -> None:
        self.load_samples()
        self.assertEqual(self.cli("delete", "--id", "TX-000001")[0], 0)
        code, _, err = self.cli("delete", "--id", "TX-000001")
        self.assertEqual(code, 4)
        self.assertIn("없는 데이터", err)

    def test_category_in_use(self) -> None:
        self.load_samples()
        code, _, err = self.cli("category", "remove", "--name", "food")
        self.assertNotEqual(code, 0)
        self.assertIn("삭제할 수 없습니다", err)
        code, out, _ = self.cli("category", "remove", "--name", "etc", "--replace", "food")
        self.assertEqual(code, 0)
        self.assertIn("2건", out)


class CsvTest(CliTestCase):
    def test_export_import_roundtrip(self) -> None:
        self.load_samples()
        out_csv = self.tmp / "jan.csv"
        code, out, _ = self.cli("export", "--out", str(out_csv), "--month", "2024-01")
        self.assertEqual(code, 0)
        self.assertIn("(7 records)", out)
        with out_csv.open(encoding="utf-8") as fp:
            rows = list(csv.DictReader(fp))
        self.assertEqual(list(rows[0].keys()), ["date", "type", "category", "amount", "memo", "tags"])
        self.assertEqual(len(rows), 7)
        code, out, _ = self.cli("import", "--from", str(out_csv))
        self.assertIn("imported=7, skipped=0", out)

    def test_export_requires_period(self) -> None:
        code, _, err = self.cli("export", "--out", str(self.tmp / "x.csv"))
        self.assertNotEqual(code, 0)
        self.assertIn("기간 조건", err)

    def test_import_skips_bad_rows(self) -> None:
        code, out, _ = self.cli("import", "--from", str(SAMPLES / "import_bad.csv"))
        self.assertEqual(code, 0)
        self.assertIn("imported=2, skipped=5", out)


class ErrorTest(CliTestCase):
    def test_exit_codes_and_no_traceback(self) -> None:
        cases = [(["summary", "--month", "2024-13"], 1), (["list", "--limit", "x"], 2), (["frob"], 2),
                 (["delete", "--id", "TX-000777"], 4)]
        for args, expected in cases:
            with self.subTest(args=args):
                code, _, err = self.cli(*args)
                self.assertEqual(code, expected)
                self.assertIn("[오류]", err)
                self.assertNotIn("Traceback", err)

    def test_log_decorator_writes_line(self) -> None:
        self.cli("list")
        self.cli("delete", "--id", "TX-000001")
        lines = (self.data / "app.log").read_text(encoding="utf-8").splitlines()
        self.assertEqual([ln.split("\t")[1:3] for ln in lines], [["list", "0"], ["delete", "4"]])


class BonusTest(CliTestCase):
    def test_backup_and_restore(self) -> None:
        self.load_samples()
        code, out, _ = self.cli("backup", "create")
        self.assertEqual(code, 0)
        name = out.strip().split("/")[-1]
        self.cli("delete", "--id", "TX-000001")
        code, out, _ = self.cli("backup", "restore", "--name", name)
        self.assertEqual(code, 0)
        self.assertIn("TX-000001", self.cli("search", "--from", "2024-01-02", "--to", "2024-01-02")[1])

    def test_recurring_apply_once(self) -> None:
        self.cli("recurring", "add", "--day", "31", "--type", "expense", "--category", "rent", "--amount", "150000")
        _, out, _ = self.cli("recurring", "apply", "--month", "2024-02")
        self.assertIn("2024-02-29", out)
        _, out, _ = self.cli("recurring", "apply", "--month", "2024-02")
        self.assertIn("새로 만든 거래 0건", out)


if __name__ == "__main__":
    unittest.main()
