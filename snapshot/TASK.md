# Reconstruct pending payouts

Write one read-only SQLite SELECT statement (CTEs allowed) in starter.sql. The dashboard must show the state **as of** a named integer parameter `:cutoff`. A later cancellation currently leaves the earlier pending balance visible.

Schema: `events(team TEXT, invoice TEXT, ts INTEGER, seq INTEGER, state TEXT, cents INTEGER)`. All columns are non-null. Each row is a complete revision. A revision is unique on (team, invoice, ts, seq). Teams reuse invoice IDs. Only events with ts <= cutoff are visible. For each team and invoice use greatest ts, breaking ties by greatest seq. Only then keep state = 'pending'. Amounts are signed integers.

Return three columns in order: team, count of pending invoices, sum of their cents. Include teams with pending invoices totaling zero. Omit teams without pending invoices. Order by team ascending using default binary collation.

Example: a pending 500-cent invoice at t=2 cancelled at t=4 contributes 500 at cutoff 3 and no row at cutoff 4.

Run `python3 grade.py snapshot snapshot/starter.sql` from the root.
