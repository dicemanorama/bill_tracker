"""Split group expenses equally, with any remaining cents paid by the payer."""

import argparse
from contextlib import closing
from pathlib import Path
import re
import sqlite3


SCHEMA = """
CREATE TABLE IF NOT EXISTS people (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    name_key TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY,
    payer INTEGER NOT NULL REFERENCES people(id),
    cents INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS shares (
    expense INTEGER NOT NULL REFERENCES expenses(id),
    person INTEGER NOT NULL REFERENCES people(id),
    cents INTEGER NOT NULL,
    PRIMARY KEY (expense, person)
);
"""


def parse_amount(value):
    if not re.fullmatch(r"(?:[0-9]+(?:\.[0-9]{1,2})?|\.[0-9]{1,2})", value):
        raise argparse.ArgumentTypeError("use an amount like 12 or 12.50")
    dollars, _, fraction = value.partition(".")
    digits = (dollars + fraction.ljust(2, "0")).lstrip("0")
    if not digits:
        raise argparse.ArgumentTypeError("amount must be positive")
    if len(digits) > 19 or int(digits) > 2**63 - 1:
        raise argparse.ArgumentTypeError("amount is too large")
    return int(digits)


def money(cents):
    dollars, remainder = divmod(abs(cents), 100)
    return f"${dollars}.{remainder:02}"


def add_person(db, name):
    if not name or not name.isprintable():
        raise ValueError("enter a non-empty, printable name")
    try:
        db.execute("INSERT INTO people(name, name_key) VALUES (?, ?)", (name, name.casefold()))
    except sqlite3.IntegrityError:
        raise ValueError(f"{name} is already in the group") from None
    print(f"Added {name}.")


def add_expense(db, payer, cents):
    # Keep the group fixed while recording this expense and its shares.
    db.execute("BEGIN IMMEDIATE")
    people = dict(db.execute("SELECT name_key, id FROM people"))
    payer_id = people.get(payer.casefold())
    if payer_id is None:
        raise ValueError(f"unknown payer {payer!r}. Add them with add-person first")

    base, leftover = divmod(cents, len(people))
    expense_id = db.execute(
        "INSERT INTO expenses(payer, cents) VALUES (?, ?)", (payer_id, cents)
    ).lastrowid
    db.executemany(
        "INSERT INTO shares(expense, person, cents) VALUES (?, ?, ?)",
        (
            (expense_id, person, base + (leftover if person == payer_id else 0))
            for person in people.values()
        ),
    )
    print(f"{payer} paid {money(cents)}. Payer's share: {money(base + leftover)}.")
    if len(people) > 1:
        print(f"Everyone else: {money(base)} each.")


def show_balances(db):
    rows = db.execute("""
        SELECT p.name, COALESCE(SUM(
            CASE WHEN e.payer = p.id THEN e.cents ELSE 0 END - s.cents
        ), 0)
        FROM people p
        LEFT JOIN shares s ON s.person = p.id
        LEFT JOIN expenses e ON e.id = s.expense
        GROUP BY p.id
        ORDER BY p.name_key
    """).fetchall()
    if not rows:
        print("No people yet. Start with add-person NAME.")
    for name, balance in rows:
        if balance == 0:
            print(f"{name}: settled")
        else:
            status = "is owed" if balance > 0 else "owes"
            print(f"{name}: {status} {money(balance)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path(__file__).with_name("bills.sqlite3"),
                        help="database file (default: bills.sqlite3 beside this script)")
    commands = parser.add_subparsers(dest="command", required=True)
    person = commands.add_parser("add-person", help="join the group for future expenses")
    person.add_argument("name", type=str.strip)
    expense = commands.add_parser("add-expense", help="split an expense among all current members")
    expense.add_argument("payer", type=str.strip)
    expense.add_argument("amount", type=parse_amount)
    commands.add_parser("balances", help="show how much each person owes or is owed")
    args = parser.parse_args()

    try:
        with closing(sqlite3.connect(args.db)) as db, db:
            db.execute("PRAGMA foreign_keys = ON")
            db.executescript(SCHEMA)
            if args.command == "add-person":
                add_person(db, args.name)
            elif args.command == "add-expense":
                add_expense(db, args.payer, args.amount)
            else:
                show_balances(db)
    except (ValueError, sqlite3.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
