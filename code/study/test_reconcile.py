"""No real human labels are created by these tests."""
import csv
import unittest
from io import StringIO
from .metrics import sheet_value
from .reconcile import reconcile


def sample(i):
    return dict(id=i,phase="held",method="M2",response="=text",correct=1,grounded=1,
                validation="valid",human_correct="",human_grounded="",human_note="",human_reviewer="")


def check(rows,changes):
    f=StringIO()
    writer=csv.DictWriter(f,fieldnames=list(rows[0]))
    writer.writeheader()
    for r in changes:
        writer.writerow({k:sheet_value(v) for k,v in r.items()})
    f.seek(0)
    return reconcile(rows,f)


class Review(unittest.TestCase):
    def setUp(self):
        self.rows=[sample("X1"),sample("X2")]
        self.filled=[dict(r,human_correct="1",human_grounded="0",human_note="test",
                          human_reviewer="test") for r in self.rows]

    def test_incomplete(self):
        self.assertEqual(check(self.rows,self.rows)["pending"],2)
        report=check(self.rows,[self.filled[1],self.rows[0]])
        self.assertEqual(report["checked"],1)
        self.assertIsNone(report["by_phase"]["held/M2"]["human_correct"])
        self.assertEqual(report["disagreements"],["X2/held/M2"])

    def test_reordered(self):
        report=check(self.rows,reversed(self.filled))
        self.assertEqual(report["pending"],0)
        self.assertEqual(report["by_phase"]["held/M2"]["human_grounded"]["rate"],0)
        self.assertEqual(report["by_phase"]["held/M2"]["original_grounded"]["rate"],1)

    def test_bad(self):
        a,b=self.filled
        for change in ([a],[a,a],[a,dict(b,response="altered")],[a,dict(b,human_note="")],
                       [a,dict(b,human_correct=0,human_grounded=1)]):
            with self.assertRaises(ValueError):
                check(self.rows,change)
        self.rows[0]["grounded"]=None
        with self.assertRaises(ValueError):
            check(self.rows,[dict(a,grounded=None),b])
        report=check(self.rows,[dict(a,grounded=None,human_grounded=""),b])
        self.assertEqual(report["by_phase"]["held/M2"]["human_grounded"]["d"],1)


if __name__=="__main__":
    unittest.main()
