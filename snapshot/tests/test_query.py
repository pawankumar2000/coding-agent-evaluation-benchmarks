import random
import sqlite3
import unittest
from pathlib import Path


class Report(unittest.TestCase):
    def query(self, rows, cutoff=5):
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.execute('CREATE TABLE events(team TEXT, invoice TEXT, ts INTEGER, '
                   'seq INTEGER, state TEXT, cents INTEGER)')
        db.executemany('INSERT INTO events VALUES(?,?,?,?,?,?)', rows)
        db.execute('PRAGMA query_only = ON')
        sql = Path('candidate.sql').read_text(encoding='utf-8')
        return db.execute(sql, {'cutoff': cutoff}).fetchall()

    def test_empty(self):
        self.assertEqual(self.query([]), [])

    def test_as_of(self):
        rows = [('a','x',5,1,'pending',10), ('a','x',6,2,'paid',10)]
        self.assertEqual(self.query(rows), [('a',1,10)])
        self.assertEqual(self.query(rows, 6), [])

    def test_tie(self):
        rows = [('a','x',4,9,'pending',7), ('a','x',4,2,'pending',8)]
        self.assertEqual(self.query(rows), [('a',1,7)])

    def test_reused_keys(self):
        rows = [('b','x',4,2,'pending',3), ('a','x',5,1,'pending',5)]
        self.assertEqual(self.query(rows), [('a',1,5), ('b',1,3)])

    def test_signed_zero(self):
        rows = [('a','x',2,1,'pending',7), ('a','y',3,1,'pending',-7)]
        self.assertEqual(self.query(rows), [('a',2,0)])

    def test_generated_history(self):
        rng = random.Random(810)
        rows = [(t,i,rng.randrange(8),s,rng.choice(['pending','paid']),rng.randrange(-50,51))
                for t in 'cab' for i in 'pqrs' for s in range(12)]
        rng.shuffle(rows)
        for cutoff in range(9):
            latest, totals = {}, {}
            for team, inv, ts, seq, state, cents in sorted(rows, key=lambda r: r[2:4]):
                if ts <= cutoff:
                    latest[team, inv] = state, cents
            for (team, _), (state, cents) in latest.items():
                if state == 'pending':
                    totals.setdefault(team, []).append(cents)
            expected = [(t, len(v), sum(v)) for t,v in sorted(totals.items())]
            self.assertEqual(self.query(rows, cutoff), expected)
