"""Grade local, trusted implementations in a fresh working directory."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
TASKS = {'coverage': '.py', 'snapshot': '.sql', 'ledger': '.py'}


def grade(task, source):
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        shutil.copyfile(source, work / ('candidate' + TASKS[task]))
        shutil.copytree(ROOT / task / 'tests', work / 'tests')
        try:
            return subprocess.run(
                [sys.executable, '-B', '-m', 'unittest', 'discover', '-s', 'tests', '-v'],
                cwd=work, capture_output=True, text=True, timeout=15)
        except subprocess.TimeoutExpired as exc:
            raise SystemExit(f'{task} timed out after 15 seconds') from exc


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('task', choices=TASKS)
    parser.add_argument('solution', type=Path)
    args = parser.parse_args()
    run = grade(args.task, args.solution)
    print(run.stderr, file=sys.stderr, end='')
    print('score', int(run.returncode == 0))
    sys.exit(run.returncode)
