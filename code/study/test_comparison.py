"""Comparisons on isolated, synthetic records. Never access model endpoints."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from .compare import paired,compare
from .runner import initialize,process
from .test_protocol import Synthetic
from .provider import PRICES
from . import protocol


def row(i,score):
    return dict(id=str(i),question=str(i),answerable=True,reference="a",reviewer="AI",kind="number",
                correct=score,grounded=score,method="M2",evidence="{}",memory=None,
                answer_tokens=10,update_tokens=0,nanousd=100)


class PairTest(unittest.TestCase):
    def test_opposite(self):
        a,b=[row(1,0),row(2,1)],[row(1,1),row(2,0)]
        b[0].update(method="M3",update_tokens=7,nanousd=190)
        r=paired(a,b)["overall"]
        self.assertEqual(r["correct"],dict(gains=["1"],losses=["2"],net=dict(n=0,d=2,rate=0)))
        self.assertEqual((r["update_tokens"],r["nanousd"]),(7,90))
        for x in a:
            x.update(method="M1",grounded=None)
        self.assertIsNone(paired(a,b)["overall"]["grounded"]["net"]["rate"])

    def test_mismatches(self):
        x,y=row(1,1),row(2,0)
        for wrong in ([],[x],[y,x],[x,dict(y,evidence="changed")],[x,dict(y,reviewer="human")]):
            with self.assertRaises(ValueError):
                paired([x,y],wrong)
        with self.assertRaises(ValueError):
            paired([x,x],[x,x])

    def test_drift(self):
        from .journal import RecordedClient
        from .provider import Unavailable
        client=Synthetic()
        with TemporaryDirectory(prefix="ir-version-") as root:
            logged=RecordedClient(Path(root),client)
            client.model="gpt-6-luna-2026-01-01"
            logged.complete("sample","first","S01","M1")
            client.model="gpt-6-luna-2026-01-02"
            for _ in range(2):
                with self.assertRaisesRegex(Unavailable,"version changed"):
                    logged.complete("sample","second","S02","update")
            self.assertEqual(len(client.calls),2)

    def test_full(self):
        def fixture(split):
            return [dict(id=f"B{i:02}",question=f"Compare sample colors {i}?",answerable=False,
                         reference="Unavailable",route="comparison",anchors=[],kind="missing") for i in range(1,7)]
        class Offline(Synthetic):
            def complete(self,*args):
                r=super().complete(*args)
                p,_,o=PRICES[self.model]
                r["nanousd"]=p*10+o*3
                return r
        def run(name,model,seed=None,accept=True):
            path=Path(root)/(name+model+str(accept))
            client=Offline()
            client.model=model
            initialize(path,name,model,seed)
            cfg=protocol.load(path)
            for phase,q in protocol.sequence(cfg):
                key=q["id"]
                self.assertEqual(process(path,client),(key,"review"))
                flags=" ".join(["1100"]*len(cfg["methods"]))
                process(path,client,"grade",key,flags,"Insufficient evidence.")
                if phase=="adapt":
                    process(path,client,"approve" if accept else "skip",key)
            return path
        docs=[dict(id="D005",title="A",url="https://example.org/",excerpt="No colors.",score=0.1)]
        with TemporaryDirectory(prefix="ir-pair-") as root,patch.object(protocol,"questions",fixture), \
             patch("study.dataset.questions",fixture),patch("study.runner.retrieve",return_value=docs), \
             patch("study.metrics.retrieve",return_value=docs):
            luna,terra=list(PRICES)[:2]
            a,b=run("dev",luna,accept=False),run("dev",terra)
            e=run("ablation",luna)
            x,y=run("fixed",luna,b),run("fixed",terra,b)
            results=compare([a,b,e,x,y])
            d=results["paired_differences"]
            self.assertEqual(len(d),25)
            self.assertEqual(d[f"fixed/{luna}/dev/M3 minus dev/{luna}/held/M2"]["overall"]["n"],2)
            self.assertEqual(d[f"ablation/{luna}/adapt/E4 minus ablation/{luna}/adapt/E3"]["overall"]["update_tokens"],52)
            reused=compare([a,b,e,x])
            self.assertEqual(reused["sources"]["fixed/"+terra]["additional_nanousd"],0)
            self.assertEqual(reused["summary"]["fixed"][terra]["dev/M3"],results["summary"]["fixed"][terra]["dev/M3"])
            self.assertEqual(len(reused["paired_differences"]),24)
            with self.assertRaisesRegex(ValueError,"Different fixed"):
                compare([a,b,run("fixed",luna,a,False),y])
            with self.assertRaisesRegex(ValueError,"Repeated condition"):
                compare([a,a])


if __name__=="__main__":
    unittest.main()
