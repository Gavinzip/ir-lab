"""Offline checks for the 96 recorded answers and their independent review sheet."""
import csv
import unittest

from .run import DIR, ROOT, audit, load
from .results import summarize


class RecordedTrial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = audit()
        cls.grades = load(DIR/'grades.json')

    def test_pairing(self):
        results = summarize(self.rows, self.grades)
        self.assertEqual(results, load(DIR/'summary.json'))
        for arm, (correct, grounded, wins, losses) in {
            'base': (16, 12, set(), set()),
            'rank': (18, 14, {'P05'}, set()),
            'span': (22, 16, {'P06','P07','P11'}, {'P01'}),
            'both': (24, 18, {'P05','P06','P07','P11'}, {'P01'}),
        }.items():
            m = results[arm]['metrics']
            self.assertEqual((m['correct'], m['grounded'], m['right_refusal']), (correct, grounded, 4))
            self.assertEqual(m['up'] + m['down'] + m['tie'], 20)
            for turn in (1, 2):
                delta = {}
                for key, grade in self.grades.items():
                    q, rep, method = key.split('_')
                    if rep != str(turn) or method != arm:
                        continue
                    if q in ('P10', 'P12'):
                        self.assertIsNone(grade['grounded'])
                        continue
                    delta[q] = grade['grounded'] - self.grades[f'{q}_{turn}_base']['grounded']
                self.assertEqual(len(delta), 10)
                self.assertEqual({q for q,d in delta.items() if d > 0}, wins)
                self.assertEqual({q for q,d in delta.items() if d < 0}, losses)

    def test_control_regenerated(self):
        prior = load(ROOT/'paired/grades.json')
        changes = 0
        old_ids = set()
        for row in self.rows:
            if not row['key'].endswith('_base'):
                continue
            old = row['key'].replace('_base','_context')
            source = load(ROOT/'paired/calls'/(old+'-M3.json'))['result']
            old_ids.update(a['id'] for a in source['attempts'])
            self.assertEqual(source['request'], row['request'])
            changes += source['text'] != row['text']
            for field in ('correct','grounded'):
                self.assertEqual(prior[old][field], self.grades[row['key']][field])
        self.assertEqual(changes, 11)
        events = [a for r in self.rows for a in r['attempts']]
        self.assertEqual(len(events), 96)
        self.assertTrue(old_ids.isdisjoint(a['id'] for a in events))
        self.assertEqual(sum(a['nanousd'] for a in events), 845576400)
        self.assertEqual(sum(a['usage']['total'] for a in events), 155919)

    def test_review_and_cutoff(self):
        with (DIR/'review/A1125525.csv').open(newline='') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 96)
        for row in rows:
            self.assertFalse(any(row[k] for k in ('human_correct','human_grounded','human_note','reviewer')))
            if row['case']=='P01' and row['method'] in ('span','both'):
                line = next(s for s in row['evidence'].splitlines() if s.startswith('D217 '))
                self.assertTrue(line.endswith('replaced or'))
                self.assertIn('append',row['response'])
                self.assertEqual((row['correct'],row['grounded']), ('1','0'))

    def test_incomplete_or_impossible_scores_rejected(self):
        with self.assertRaises(AssertionError):
            summarize(self.rows[:-1], self.grades)
        for key in ('P05_1_base','P12_1_both'):
            grades = self.grades.copy()
            grades[key] = dict(grades[key], grounded=1)
            with self.assertRaises(AssertionError):
                summarize(self.rows, grades)


if __name__ == '__main__':
    unittest.main()
