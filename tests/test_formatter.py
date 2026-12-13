import unittest

from budget_app.cli.formatter import display_width, pad, table


class FormatterTest(unittest.TestCase):
    def test_korean_is_two_columns(self) -> None:
        self.assertEqual(display_width("점심"), 4)
        self.assertEqual(display_width("ab점"), 4)
        self.assertEqual(display_width(pad("점심", 6)), 6)

    def test_table_columns_line_up(self) -> None:
        text = table(["A", "메모"], [["1", "점심"], ["22", "x"]], ["left", "left"])
        bars = {display_width(line.split("|")[0]) for line in text.splitlines() if "|" in line}
        self.assertEqual(len(bars), 1)


if __name__ == "__main__":
    unittest.main()
