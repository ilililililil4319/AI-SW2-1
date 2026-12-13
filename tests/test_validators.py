import unittest

from budget_app.models import ValidationError
from budget_app.models import validators as v


class ValidatorTest(unittest.TestCase):
    def test_date_ok(self) -> None:
        self.assertEqual(v.parse_date(" 2024-02-29 "), "2024-02-29")

    def test_date_bad(self) -> None:
        for bad in ["2024-13-40", "2023-02-29", "2024/01/15", "24-01-15", ""]:
            with self.subTest(bad=bad), self.assertRaises(ValidationError):
                v.parse_date(bad)

    def test_amount(self) -> None:
        self.assertEqual(v.parse_amount("15,000"), 15000)
        self.assertEqual(v.parse_amount("3000원"), 3000)
        for bad in ["0", "-5", "abc", "1.5", ""]:
            with self.subTest(bad=bad), self.assertRaises(ValidationError):
                v.parse_amount(bad)

    def test_type(self) -> None:
        self.assertEqual(v.parse_type(" Expense "), "expense")
        with self.assertRaises(ValidationError):
            v.parse_type("spend")

    def test_tags_dedupe(self) -> None:
        self.assertEqual(v.parse_tags("meal, 회식 ,meal,,"), ["meal", "회식"])

    def test_month_and_id(self) -> None:
        self.assertEqual(v.parse_month("2024-01"), "2024-01")
        with self.assertRaises(ValidationError):
            v.parse_month("2024-13")
        self.assertEqual(v.parse_tx_id("tx-000012"), "TX-000012")
        self.assertEqual(v.id_number("TX-000012"), 12)
        self.assertEqual(v.format_id(7), "TX-000007")


if __name__ == "__main__":
    unittest.main()
