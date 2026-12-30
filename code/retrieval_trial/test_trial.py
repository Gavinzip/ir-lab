import json
import unittest
from collections import Counter
from study.dataset import questions
from study.evidence import retrieve as original
from paired.experiment import prepare
from .methods import retrieve,rank,passage
from .checks import diagnostic
from .run import ARMS, DIR, load, schedule, sources, cases, verify
from .results import coverage


class Study(unittest.TestCase):
    def test_baseline_and_order(self):
        verify()
        ordered=list(schedule())
        self.assertEqual(len(ordered),96)
        self.assertEqual(len({r[0] for r in ordered}),96)
        self.assertEqual(set(Counter((j%4,r[0].split('_')[-1]) for j,r in enumerate(ordered)).values()),{6})
        for k in range(0,48,4):
            self.assertEqual([e[0].split('_')[-1] for e in ordered[k:k+4]],
                             [e[0].split('_')[-1] for e in ordered[k+48:k+52][::-1]])
        for item in cases():
            base=sources()[item['id']]['base']
            expected=original(item['question'],'v1')
            self.assertEqual(base,[{k:v for k,v in d.items() if k!='score'} for d in expected])

    def test_only_retrieval_changes(self):
        for item in cases():
            docs=sources()[item['id']]
            ids={arm:[d['id'] for d in ds] for arm,ds in docs.items()}
            self.assertEqual(ids['base'],ids['span'])
            self.assertEqual(ids['rank'],ids['both'])
            self.assertEqual(ids['rank'][:3],ids['base'][:3])
            sys0,user0,info0=prepare(item,docs['base'],'context')
            for arm,ds in docs.items():
                self.assertEqual(len(ds),5)
                sys,user,info=prepare(dict(item,target='IGNORE',answer='HIDDEN'),ds,'context')
                self.assertEqual((sys,info),(sys0,info0))
                payload=json.loads(user)
                self.assertEqual(payload.pop('documents'),ds)
                self.assertEqual(payload,{k:v for k,v in json.loads(user0).items() if k!='documents'})
                for d in ds:
                    self.assertLessEqual(len(d['excerpt'].split()),150)
                    self.assertLessEqual(len(d['excerpt']),1500)

    def test_safety(self):
        self.assertEqual(retrieve('zzxxyyvttunmatched','guard','adaptive'),[])
        with self.assertRaises(ValueError):
            retrieve('a\nb','guard','adaptive')
        with self.assertRaises(ValueError):
            rank('wireshark','unknown')
        with self.assertRaises(ValueError):
            passage('abc','abc','unknown')

    def test_coverage(self):
        self.assertEqual(coverage(),load(DIR/'coverage.json'))
        detail=diagnostic()
        self.assertEqual([detail[a]['covered'] for a in ARMS],[6,7,9,10])
        self.assertEqual(set(detail['base']['missing']),{'P05','P06','P07','P11'})
        for split in ['dev','independent']:
            record=load(DIR/(split+'.json'))
            self.assertEqual(record['guard_adaptive']['losses'],[])
            self.assertEqual(record['guard_adaptive']['total'],sum(r['answerable'] for r in questions(split)))


if __name__=='__main__':
    unittest.main()
