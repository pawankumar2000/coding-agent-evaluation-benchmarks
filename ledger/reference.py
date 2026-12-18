import json
import sys


def parse(line):
    row = json.loads(line)
    if not isinstance(row, dict):
        raise ValueError
    job, queue, ms = row.get('id'), row.get('queue'), row.get('ms')
    if not all(isinstance(s, str) and s for s in (job, queue)):
        raise ValueError
    if type(ms) is not int or ms < 0:
        raise ValueError
    return job, queue, ms


def main():
    seen, totals = {}, {}
    for n, line in enumerate(sys.stdin, 1):
        if not line.strip():
            continue
        try:
            job, queue, ms = parse(line)
        except ValueError:
            print(f'line {n}: invalid', file=sys.stderr)
            return 2
        if job in seen:
            if seen[job] != (queue, ms):
                print(f'line {n}: conflict', file=sys.stderr)
                return 2
            continue
        seen[job] = queue, ms
        item = totals.setdefault(queue, dict(queue=queue, jobs=0, ms=0))
        item['jobs'] += 1
        item['ms'] += ms
    print(json.dumps([totals[q] for q in sorted(totals)]))
    return 0


if __name__ == '__main__':
    sys.exit(main())
