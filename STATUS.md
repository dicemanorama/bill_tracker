# Status

<!-- Rewrite this file, don't append to it. One page. No secrets. -->

## Now

- `split.py` is a working command-line bill splitter: `add-person`,
  `add-expense` and `balances`, stored in SQLite.
- `test_split.py` covers it. Run `python -m unittest -v`.
- Nothing is known to be in progress.

## Next

Not decided yet. Ask the user.

## Blocked

Nothing known.

## Decisions

- Expenses split equally among everyone in the group when they are recorded, so
  people added later only share future expenses.
- The payer covers leftover cents, so shares always add up to the exact total.
- Amounts are stored as whole cents.
- Standard library only (Python 3.10+), so there is nothing to install.
- `bills.sqlite3` is ignored by Git.
