"""Require the expected failing behaviors, not just a nonzero exit code."""
import re
from grade import ROOT, TASKS, grade

EXPECTED = {
    'coverage': (7, {'nested', 'generator', 'independent_oracle'}, {'nested', 'independent_oracle'}),
    'snapshot': (6, {'as_of', 'tie', 'generated_history'}, {'reused_keys', 'generated_history'}),
    'ledger': (6, {'retry', 'changed_queue', 'changed_time'}, {'changed_queue', 'changed_time'}),
}
for task, ext in TASKS.items():
    count, starter, partial = EXPECTED[task]
    for label, failures in [('starter', starter), ('partial', partial), ('reference', set())]:
        result = grade(task, ROOT / task / (label + ext))
        log = result.stderr
        actual = set(re.findall(r'^FAIL: test_(\w+)', log, re.M))
        if (actual != failures or result.returncode != int(bool(failures))
                or f'Ran {count} tests' not in log or 'ERROR' in log):
            raise SystemExit(f'{task}/{label} unexpected outcome\n{log}')
        print(f'{task:10} {label:10} {count-len(actual)}/{count} passed   score={int(not actual)}')
