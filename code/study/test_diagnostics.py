"""Boundaries use invented text only, never evaluation questions."""
import unittest
from .ceiling import witness
from .overlap import features, flags


def sample(q,ref="",phrase=""):
    return features(dict(question=q,reference=ref,answerable=bool(ref),
                         anchors=[("D007",phrase)] if phrase else []))


class Diagnostics(unittest.TestCase):
    def test_word_limit(self):
        for n,start in ((148,0),(149,None)):
            self.assertEqual(witness("alpha "+"x "*n+"omega",["alpha","omega"]),start)
        self.assertIsNone(witness("alpha "+"x"*1500+" omega",["alpha","omega"]))
        self.assertEqual(witness("alpha omega alpha",["omega","ALPHA"]),0)

    def test_overlap(self):
        a=sample("How many blue boxes are there?","blue red purple green","blue boxes")
        b=sample("Count the blue boxes please","red blue green purple","blue boxes")
        result=flags(a,b)
        self.assertTrue(result["anchor"] and result["reference"])
        self.assertTrue(flags(a,sample("How many blue boxes?"))["question"])
        unrelated=flags(a,sample("Which calendar month?","January","month"))
        self.assertTrue(unrelated.pop("shared_source"))
        self.assertFalse(any(unrelated.values()))
        self.assertFalse(any(flags(sample("Yellow light?"),sample("Round plates?")).values()))


if __name__=="__main__":
    unittest.main()
