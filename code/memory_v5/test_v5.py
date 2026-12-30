import unittest,json
from .trial import decide,empty,verify,inputs
from .bank import datasets,FROZEN
from .protocol import grade_payload
from .retrieval import passage,excerpts,units
from memory_v3.trial import digest
from memory_v4.protocol import inputs as v4inputs

class Checks(unittest.TestCase):
    def test_counts(self):
        self.assertEqual([len(v) for v in datasets().values()],[100,24,12,12])
    def test_rollback(self):
        d=dict(loss=[],wrong=[],gain=['one'],different_input=list(range(6)))
        self.assertEqual(decide(d),'promote')
        self.assertEqual(decide(dict(d,loss=['other'])),'rollback')
        self.assertEqual(decide(dict(d,wrong=['other'])),'rollback')
        self.assertEqual(decide(dict(d,gain=[])),'keep')
        self.assertEqual(decide(dict(d,different_input=[1,2])),'keep')
    def test_ends(self):
        s=passage(389,'What does All expanded print in Packet Format?')
        self.assertIn('tree is in the “all expanded” state.',s)
        self.assertFalse(s.endswith('tree is in the'))
    def test_inputs(self):
        r=datasets()['train'][0]
        self.assertEqual(inputs(r,'B',empty())[:3],v4inputs(r,'D',FROZEN)[:3])
        self.assertEqual(inputs(r,'D',empty()),inputs(r,'A',empty()))
        for arm in 'ABCD':
            docs,system,user,m=inputs(r,arm,empty())
            self.assertEqual(set(json.loads(user))-{'lesson'},{'question','documents'})
            self.assertEqual(inputs(dict(r,anchors=[],reference='changed'),arm,empty())[2],user)
    def test_title(self):
        q='What does Release Notes show in Wireshark?'
        docs=excerpts(q,'titles')
        data=json.loads(grade_payload(dict(question=q,answer='Answer',evidence=digest(docs),policy='titles')))
        self.assertEqual(data['documents'],docs)
        self.assertTrue(any('Help' in d['title'] for d in docs))
    def test_empty_query(self):
        with self.assertRaises(ValueError):excerpts('','sentences')
    def test_mask(self):
        docs=excerpts('What is the filter toolbar?','titles')
        self.assertTrue(all('@' not in d['excerpt'] and len(d['excerpt'].split())<=150 for d in docs))

if __name__=='__main__':unittest.main()
