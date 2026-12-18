# Coding agent evaluation samples
**[Read the three systems case studies](CASE_STUDIES.md)** · Run `python3 -B evaluate_systems.py` to compare reference and flawed implementations across 300 synthetic scenarios covering cache isolation, resource allocation and scheduling.

## Three introductory benchmarks

Three runnable examples of how a plausible patch can pass routine tests and still fail the task. Each directory contains a candidate prompt, a buggy starter, an incomplete fix, a reference implementation and public behavioral tests. All examples use synthetic data and were developed with AI assistance. They contain no client tasks or private grading material.

## Run the nine checks

From this directory, use Python 3.10+ with SQLite 3.25+ and no third-party dependencies.

```sh
python3 -B verify.py
```

| Task | Starter | Partial fix | Reference | What exposes the partial fix |
|---|---:|---:|---:|---|
| [Outage coverage](coverage/TASK.md) · Python | 4/7 | 5/7 | 7/7 | A nested interval moves the merge boundary backward |
| [Invoice snapshot](snapshot/TASK.md) · SQLite | 3/6 | 4/6 | 6/6 | Two teams use the same invoice number |
| [Retry ledger](ledger/TASK.md) · CLI | 3/6 | 4/6 | 6/6 | The same job ID appears with a different queue or duration |

These are test counts from local runs, not model success rates. Each solution earns 1 only if every test passes. The verification script checks exactly which tests fail. All three references pass, and all six intentionally flawed programs receive 0.

## Evaluate a change

Copy a starter outside its directory and edit the copy. Use the task name and path to grade it. A failing attempt exits nonzero. The driver copies only the candidate file and the corresponding tests into a fresh working directory.

```sh
cp coverage/starter.py attempt.py
python3 grade.py coverage attempt.py
python3 grade.py snapshot snapshot/reference.sql
python3 grade.py ledger ledger/reference.py
```

To attempt a task blind, give the solver only TASK.md and the starter. Keep the tests and solutions separate. For a live evaluation, use new private cases and record the model, tools, time limit and attempt count. These examples are public and unsuitable for measuring unseen model performance.

## Why these tests work

**[Outage coverage](coverage/tests/test_meter.py).** For [1,10), [2,3), [5,12), the second report cannot reduce the covered frontier. A partial patch counts 16 minutes instead of 11. The suite compares 150 seeded small examples with a separate minute-by-minute calculation. A trillion-minute case discourages enumeration.

**[Invoice snapshot](snapshot/tests/test_query.py).** Filtering to pending rows before ranking resurrects cancelled invoices. Ranking only by invoice loses rows across teams. The tests replay shuffled revisions at nine different cutoffs against an independent Python calculation.

**[Retry ledger](ledger/tests/test_cli.py).** Silently dropping every duplicate hides conflicting records. The grader executes the CLI as a subprocess and checks parsed JSON, exact error text, exit status and empty stdout on late failure. The invalid-input case also checks that a boolean cannot masquerade as a duration.

## Reproducibility and limits

Tested with local Python 3.10 and a Python 3.12.8 slim container. Run the same checks offline after obtaining the image.

```sh
docker run --rm --network none --read-only --tmpfs /tmp:rw,noexec,nosuid,size=32m \
  --memory 256m --cpus 1 --user 65534:65534 -v "$PWD:/work:ro" -w /work \
  python:3.12.8-slim python -B verify.py
```

Only execute trusted files. A temporary directory is not a security sandbox. These tests demonstrate behavioral differences, not a proof of correctness or protection against a malicious submission. The grading driver stops on a timeout. See [continuous integration](.github/workflows/check.yml) for the automated checks.
