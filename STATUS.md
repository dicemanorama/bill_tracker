# Status

<!-- Rewrite this file, don't append to it. One page. No secrets. -->

## Now

- `split.py` is a working CLI bill splitter (`add-person`, `add-expense`,
  `balances`) on Python 3.10+ with SQLite beside the script.
- Equal splits; the payer covers leftover cents. New people only join future
  expenses. Names are case-insensitive.
- Stdlib only. Tests: `python -m unittest -v` (temporary DBs). All six pass.
- Kneeboard v0.1.2 is installed for shared agent rules and status.

## Next

No further feature work is scheduled in-repo. Ask before adding commands or
changing the split rules.

## Blocked

Nothing.

## Decisions

- Stdlib-only so nothing needs installing.
- Store money as integer cents; payer covers the whole remainder so shares sum
  exactly.
- Persist each person's share when the expense is recorded so later members do
  not inherit earlier bills.
- Ignore `bills.sqlite3` in Git so local expense data stays out of the repo.
