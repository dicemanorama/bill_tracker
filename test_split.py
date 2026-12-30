import argparse
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from split import parse_amount


class AmountTests(unittest.TestCase):
    def test_exact_cents(self):
        for value, cents in [("12", 1200), ("0.1", 10), (".09", 9), ("8.03", 803)]:
            with self.subTest(value=value):
                self.assertEqual(parse_amount(value), cents)

    def test_invalid_amounts(self):
        for value in ["", "0", "0.00", "-1", "1.001", "1e3", "NaN", "9" * 20]:
            with self.subTest(value=value), self.assertRaises(argparse.ArgumentTypeError):
                parse_amount(value)


class CommandTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db = Path(folder.name) / "test.sqlite3"

    def cli(self, *args, fails=False):
        result = subprocess.run(
            [sys.executable, Path(__file__).with_name("split.py"), "--db", self.db, *args],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 2 if fails else 0, result.stderr)
        return (result.stderr if fails else result.stdout).strip()

    def add_people(self, *names):
        for name in names:
            self.cli("add-person", name)

    def test_payer_takes_all_leftover_cents(self):
        self.add_people("Ada", "Ben", "Cal")
        output = self.cli("add-expense", "Ben", "10.01")
        self.assertIn("Payer's share: $3.35", output)
        self.assertEqual(self.cli("balances").splitlines(), [
            "Ada: owes $3.33",
            "Ben: is owed $6.66",
            "Cal: owes $3.33",
        ])

    def test_multiple_payers_and_new_member(self):
        self.add_people("Ada", "Ben")
        self.cli("add-expense", "Ada", "12")
        self.add_people("Cal")
        self.cli("add-expense", "Cal", "9")
        self.assertEqual(self.cli("balances").splitlines(), [
            "Ada: is owed $3.00",
            "Ben: owes $9.00",
            "Cal: is owed $6.00",
        ])

    def test_tiny_and_solo_expenses(self):
        self.add_people("Ada")
        self.cli("add-expense", "Ada", "15")
        self.assertEqual(self.cli("balances"), "Ada: settled")
        self.add_people("Ben", "Cal")
        self.assertIn("Payer's share: $0.02", self.cli("add-expense", "Cal", ".02"))
        self.assertEqual(self.cli("balances").splitlines(), [
            "Ada: settled", "Ben: settled", "Cal: settled",
        ])

    def test_invalid_entries_do_not_change_balances(self):
        self.assertIn("No people", self.cli("balances"))
        self.add_people("Ada Lee", "Ben")
        self.cli("add-expense", "ada lee", "0.30")
        self.assertIn("already", self.cli("add-person", " ADA LEE ", fails=True))
        self.assertIn("non-empty", self.cli("add-person", " ", fails=True))
        self.assertIn("unknown payer", self.cli("add-expense", "Cal", "1", fails=True))
        self.cli("add-expense", "Ben", "1.234", fails=True)
        self.assertEqual(self.cli("balances").splitlines(), [
            "Ada Lee: is owed $0.15", "Ben: owes $0.15",
        ])


if __name__ == "__main__":
    unittest.main()
