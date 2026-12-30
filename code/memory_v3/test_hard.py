"""Offline tests against the locked challenge, including explicit negative checks."""
from collections import Counter
from copy import deepcopy
import json
import unittest
from . import hard as h
from .hard_review import coverage


class TestChallenge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=h.plan()
        cls.docs=h.load(h.DIR/'evidence.json')
        cls.anchors=h.load(h.DIR/'anchors.json')

    def test_design(self):
        self.assertEqual(len(self.rows),72)
        order=Counter()
        for i in range(0,36,3):
            first=self.rows[i:i+3]
            second=self.rows[36+i:39+i][::-1]
            order[tuple(p['arm'] for p in first)]+=1
            self.assertEqual(sorted(r['arm'] for r in first),sorted(h.v3.ARMS))
            self.assertEqual([r['request'] for r in first],[r['request'] for r in second])
        self.assertEqual(sorted(order.values()),[2]*6)

    def test_only_lesson_changes(self):
        lessons={m['id']:m['lesson'] for m in h.load(h.v3.FROZEN)['bank']}
        for i in range(0,72,3):
            group=self.rows[i:i+3]
            self.assertEqual(len({r['system'] for r in group}),1)
            for r in group:
                prompt=json.loads(r['user'])
                self.assertEqual(prompt.pop('lesson',None),lessons.get(r['memory']))
                self.assertEqual(prompt,dict(question=h.cases()[i//3%12]['question'],documents=self.docs[r['q']]))
                if r['arm']=='off':
                    self.assertIsNone(r['memory'])

    def test_locations(self):
        data=coverage()
        self.assertEqual(Counter(x['kind'] for x in data),{'required':47,'distractor':2})
        for x in data:
            doc=self.docs[x['question']][x['rank']-1]
            self.assertEqual(doc['excerpt'][x['start']:x['end_exclusive']],x['phrase'])

    def test_no_incomplete_evidence(self):
        docs=deepcopy(self.docs)
        rec=next(x for x in docs['C05'] if x['id']=='D073')
        rec['excerpt']=rec['excerpt'].replace('whichever comes later','')
        with self.assertRaises(AssertionError):
            h.complete(h.cases(),docs,self.anchors)
        lost=deepcopy(self.anchors)
        del lost['C06']['D384']
        with self.assertRaises(AssertionError):
            h.complete(h.cases(),self.docs,lost)

    def test_frozen_bank(self):
        bank=h.load(h.v3.FROZEN)['bank']
        self.assertEqual(h.v3.digest(bank),h.load(h.DIR/'locked.json')['bank'])
        with self.assertRaises(ValueError):
            h.plan(True)


if __name__=='__main__':
    unittest.main()
