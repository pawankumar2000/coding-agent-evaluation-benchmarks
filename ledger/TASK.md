# Reconcile retried job events

Fix starter.py, a Python CLI invoked with no arguments. Read UTF-8 JSON Lines from standard input. Ignore whitespace-only lines. Each other line must be a JSON object containing a nonempty string `id`, a nonempty string `queue` and a nonnegative integer `ms`. Booleans and floats are invalid durations. Extra keys are ignored. Strings are case-sensitive. Inputs use ordinary JSON numbers and Unicode scalar strings, with unique object keys.

Count each ID once globally. An exact repeat of the queue and duration for an ID is a retry. A changed queue or duration is a conflict. On success exit 0, leave stderr empty and print one JSON array sorted by queue name (Unicode code point order). Each element is an object with exactly `queue`, `jobs` and `ms` (total duration). Empty input yields [].

On the first malformed record or conflict, exit 2, leave stdout empty and print exactly `line N: invalid` or `line N: conflict` plus a newline to stderr. Count physical lines from 1, including blanks. Validate before checking conflicts.

Run `python3 grade.py ledger ledger/starter.py` from the root.
