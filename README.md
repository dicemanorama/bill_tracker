# Bill splitter

Use Python 3.10 or newer. No packages to install. Run each command once from this folder:

```powershell
python split.py add-person Ada
python split.py add-person Ben
python split.py add-person "Cal Lee"
python split.py add-expense Ben 10.01
python split.py balances
```

The payer is included in the split. For $10.01 among three people, the equal share
is $3.33 with two cents left over. Ben covers both cents, so his share is $3.35.
The balances show the net amount each person owes or should receive across all bills:

```text
Ada: owes $3.33
Ben: is owed $6.66
Cal Lee: owes $3.33
```

Add everyone before recording their first shared expense. New members only participate
in future expenses. Names are case-insensitive. Enter positive dollar amounts with at
most two decimal places, without a currency symbol.

The SQLite file `bills.sqlite3` lives beside `split.py` and is ignored by Git.
For a separate group, use the same `--db` path before each command, for example
`python split.py --db trip.sqlite3 add-person Ada`.

Run `python -m unittest -v` for tests. They use temporary databases.
