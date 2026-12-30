# Status

## Now

`split.py` supports `add-person`, `add-expense`, and `balances`. It saves the
group and each expense in SQLite. All six tests pass with
`python -m unittest -v` using temporary databases.

Kneeboard v0.1.2 is installed. See `AGENTS.md` for setup in a fresh clone.

## Next

No further feature is scheduled. Run `git kneeboard check` before the next change.

## Blocked

Nothing.

## Decisions

- Use only the Python standard library so the CLI needs no package installation.
- Split amounts in integer cents to avoid rounding errors. The group agreed
  that the payer covers the entire remainder, even when it exceeds one cent.
- Save each person's share when the expense is added so new members don't
  inherit earlier bills.
- Keep `bills.sqlite3` out of Git so personal expense data stays local.
