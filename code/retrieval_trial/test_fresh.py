"""Read-only verification using the frozen cases and the original index."""
import unittest
import json
from collections import Counter
from .fresh import check, experiment, ARMS, DIR, load
from .run import sources as previous
from .methods import retrieve


class HeldOut(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plans = check()
        cls.items, _, cls.docs, cls.history = experiment()

    def test_frozen(self):
        self.assertEqual(len(self.items),12)
        self.assertEqual(len(set(load(DIR/'locked.json')['requests'].values())),32)
        self.assertEqual(self.history['unique_history'],194)
        self.assertEqual(max(r['jaccard'] for r in self.history['comparisons'].values()),0.25)
        self.assertTrue(set(self.docs).isdisjoint(previous()))
        self.assertEqual([x['id'] for x in self.items if x['sources']=='-'],['N10','N12'])

    def test_no_reference_in_prompt(self):
        table = {x['id']:x for x in self.items}
        for k,docs,system,user,info in self.plans:
            row = table[k.split('_')[0]]
            self.assertEqual(json.loads(user),dict(question=row['question'],documents=docs))
            self.assertNotIn(row['answer'],user)
            self.assertIsNone(info['source'])
            self.assertEqual(len(docs),5)
        self.assertEqual(set(Counter(a[-1]['skill'] for a in self.plans).values()),{48})

    def test_rank_and_excerpt(self):
        for row in self.items:
            q = row['id']
            for m in ARMS:
                docs = self.docs[q][m]
                self.assertEqual(docs,retrieve(row['question'],*ARMS[m]))
                ids = [d['id'] for d in docs]
                if row['sources']!='-':
                    self.assertTrue(set(row['sources'].split()) <= set(ids))
                control = 'base' if m in ('base','span') else 'rank'
                self.assertEqual(ids,[d['id'] for d in self.docs[q][control]])
        self.assertEqual({q for q,r in self.docs.items() if r['base']!=r['rank']},
                         {'N01','N05','N06','N10'})

    def test_reverse(self):
        for i in range(0,48,4):
            small = self.plans[i:i+4]
            reverse = self.plans[i+48:i+52][::-1]
            for a,b in zip(small,reverse):
                self.assertEqual(a[0].replace('_1_','_2_'),b[0])
                self.assertEqual(a[1:],b[1:])


if __name__=='__main__':
    unittest.main()
