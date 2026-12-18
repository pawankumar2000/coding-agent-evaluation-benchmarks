import json
import subprocess
import sys
import unittest


def row(job='1', queue='gpu', ms=5, **extras):
    return json.dumps(dict(id=job, queue=queue, ms=ms, **extras)) + '\n'


class Ledger(unittest.TestCase):
    def run_cli(self, data, expected=None, error=None):
        p = subprocess.run([sys.executable, '-B', 'candidate.py'], input=data,
                           text=True, capture_output=True, timeout=3)
        if error:
            self.assertEqual((p.returncode, p.stdout, p.stderr), (2, '', error+'\n'))
        else:
            self.assertEqual((p.returncode, p.stderr), (0, ''))
            result = json.loads(p.stdout)
            self.assertEqual(result, expected)
            for item in result:
                for key in ('ms','jobs'):
                    self.assertIs(type(item[key]), int)

    def test_blank(self):
        self.run_cli('  \n\n', [])

    def test_order(self):
        self.run_cli(row(queue='λ') + row('2','B',0) + row('3','B',19),
                     [dict(queue='B',jobs=2,ms=19), dict(queue='λ',jobs=1,ms=5)])

    def test_retry(self):
        self.run_cli(row() + row('2') + row(note='again'),
                     [dict(queue='gpu',jobs=2,ms=10)])

    def test_changed_queue(self):
        self.run_cli(row() + '\n' + row(queue='cpu'), error='line 3: conflict')

    def test_changed_time(self):
        self.run_cli(row() + row(ms=0) + 'oops', error='line 2: conflict')

    def test_invalid(self):
        for bad in ['{', '[]', '{}', row(ms=True), row(ms=1.0), row(ms=-1),
                    row(job=''), row(queue=5), row(job=None)]:
            with self.subTest(bad=bad):
                self.run_cli('\n' + row() + bad, error='line 3: invalid')
