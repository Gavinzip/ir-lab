import json,unittest
from .trial import inputs,datasets,verify
from .router import decide,signature,ARMS,excerpts

class Checks(unittest.TestCase):
    def test_data(self):
        s=datasets()
        self.assertEqual([len(g) for g in s.values()],[100,12,12,12])
    def test_mask(self):
        item=next(r for r in datasets()['train'] if r['id']=='E20')
        for a in 'ABCD':
            docs,_,text,_=inputs(item,a,[])
            self.assertTrue(all('@' not in d['excerpt'] for d in docs))
            self.assertEqual(set(json.loads(text)),{'question','documents'})
    def test_empty(self):
        q=datasets()['train'][0]
        self.assertEqual(inputs(q,'D',[])[:3],inputs(q,'A',[])[:3])
    def test_switch(self):
        x=signature('What does the File menu show?')
        for win in 'ABC':
            out={k:int(k==win) for k in 'ABC'}
            bank=[dict(id=str(j),features=x,outcome=out) for j in range(12)]
            pred=decide(x,bank)
            self.assertEqual(pred['arm'],win)
            self.assertEqual(len(pred['neighbors']),9)
    def test_tie(self):
        x=signature('How do I print?')
        self.assertEqual(decide(x,[dict(id='t',features=x,outcome=dict.fromkeys(ARMS,1))])['arm'],'C')
    def test_leak(self):
        r=datasets()['train'][0]
        self.assertEqual(inputs(r,'D',[]),inputs(dict(r,reference='fake',anchors=[]),'D',[]))
    def test_invalid(self):
        with self.assertRaises(ValueError):excerpts('what','fake')
        with self.assertRaises(ValueError):excerpts('','titles')

if __name__=='__main__':unittest.main()
