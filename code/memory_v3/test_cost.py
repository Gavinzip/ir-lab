"""Checks the 192-request design and scoring without requiring a key."""
import json
import unittest
from collections import Counter
from . import cost_trial as t
from .cost_review import TRAIN,measure,report


class TestCost(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=t.plan()

    def test_equal_payloads(self):
        assert len(self.data)==4
        for lines in zip(*self.data.values(),strict=True):
            self.assertEqual(len({(r['user'],r['system'],r['skill']) for r in lines}),1)
            self.assertEqual(len({r['request'] for r in lines}),4)
            self.assertEqual(len({r['arm'] for r in lines}),1)

    def test_order(self):
        for seq in self.data.values():
            self.assertEqual(len(seq),48)
            self.assertEqual(Counter(x['arm'] for x in seq[:24:2]),dict(off=6,hybrid=6))
            for i in range(0,24,2):
                self.assertEqual([x['request'] for x in seq[i:i+2]],[x['request'] for x in seq[24+i:26+i]][::-1])
            self.assertEqual(sum(bool(x['memory']) for x in seq),22)

    def test_against_leakage(self):
        bank=t.load(t.h.v3.FROZEN)['bank']
        for p in self.data['luna']:
            u=json.loads(p['user'])
            self.assertEqual(u.pop('lesson',None),next((r['lesson'] for r in bank if r['id']==p['memory']),None))
            self.assertEqual(set(u),{'question','documents'})
            self.assertEqual(u['documents'],p['docs'])
            self.assertEqual(len(p['docs']),5)

    def test_lock(self):
        with self.assertRaises(ValueError):
            t.plan(True)

    def test_budget_math(self):
        self.assertEqual(TRAIN,34336000)
        block=[]
        for n in range(24):
            block.append(dict(correct=1,grounded=1 if n<20 else None,each_id=1 if n<20 else None,
               status='valid' if n<20 else 'abstain',memory='V1',arm='hybrid',round=1+n%2,input=10,
               cached=5,output=2,tokens=12,reasoning=0,nanousd=1550,no_cache_nanousd=2000))
        result=measure(block)
        self.assertEqual(result['first_24_usd'],(24*1550+34336000)/1e9)
        self.assertEqual(result['usd_per_grounded'],1550/1e9)
        self.assertEqual(result['refusal_ok'],4)
        for r in block:
            if r['grounded'] is not None:
                r.update(grounded=0,correct=0)
        self.assertIsNone(measure(block)['usd_per_grounded'])


if __name__=='__main__':
    unittest.main()
