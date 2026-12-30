"""In-memory synthetic model I/O for protocol isolation only, never a run or a demo."""
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from .runner import initialize,process
from .metrics import audit
from .memory import Store
from .provider import Unavailable
from .agent import ABSTAIN
from .protocol import manifest
from . import protocol


class Synthetic:
    model="gpt-6-luna"

    def __init__(self):
        self.calls=[]

    def complete(self,system,user,qid,mode):
        self.calls.append((qid,mode,system,user))
        output=ABSTAIN
        if mode=="update":
            output=json.dumps({"action":"ADD","keywords":["compare"],"lesson":"Check each source for compatible units before comparing values."})
        return dict(model=self.model,text=output,usage=dict(input=10,output=3,total=13,cached=0,reasoning=0),
                    finished=True,nanousd=2500,ms=1,attempts=[])


class ProtocolTest(unittest.TestCase):
    def test_offline(self):
        from .checks import audit as checks
        cases=checks()
        self.assertTrue(all(r["passed"] for r in cases))

    def test_order_and_freeze(self):
        client=Synthetic()
        # Standalone invented questions. The numbered course rows are never read here.
        def fixture(split):
            return [dict(id=split[0].upper()+f"{i:02}",question=f"Compare sample colors {split} {i}?",
                         answerable=False,reference="Unavailable",route="comparison",anchors=[])
                    for i in range(1,5)]
        docs=[dict(id="D005",title="A",url="https://example.org/",excerpt="No colors.",score=0.1)]
        with TemporaryDirectory(prefix="ir-test-") as tmp,patch.object(protocol,"questions",fixture), \
               patch("study.dataset.questions",fixture),patch("study.runner.retrieve",return_value=docs), \
               patch("study.metrics.retrieve",return_value=docs):
            folder=Path(tmp)/"test"
            initialize(folder,"official",client.model)
            for phase in ("adapt","held"):
                for item in fixture(phase):
                    qid=item["id"]
                    self.assertEqual(process(folder,client),(qid,"review"))
                    n=len(client.calls)
                    self.assertEqual(process(folder,client),(qid,"review"))
                    self.assertEqual(len(client.calls),n)
                    flags="1100 1100 "+("1100" if qid=="A01" else "1101")
                    process(folder,client,"grade",qid,flags,"Insufficient support.")
                    if phase=="adapt":
                        process(folder,client,"approve",qid)
                        if qid=="A04":
                            self.assertTrue(Store(folder).seal.exists())
            self.assertEqual(process(folder,client),(None,"complete"))
            self.assertEqual(len(client.calls),28)
            self.assertEqual(sum(mode=="update" for _,mode,_,_ in client.calls),4)
            self.assertEqual(len(Store(folder).read()),1)
            self.assertFalse(any("held" in body for _,mode,_,body in client.calls if mode=="update"))
            summary,rows=audit(folder)
            self.assertEqual(len(rows),24)
            self.assertEqual(summary["adapt/M3"]["update_tokens"],52)
            self.assertEqual(summary["held/M3"]["hits"]["n"],4)
            self.assertIsNone(summary["held/M3"]["grounded"]["rate"])
            self.assertEqual(summary["held/M3"]["reuse"]["n"],0)
            self.assertEqual(summary["held/M3"]["harm"]["n"],0)
            (folder/"protocol.json").write_text("{}")
            with self.assertRaises(ValueError):
                protocol.load(folder)


class SiteTest(unittest.TestCase):
    def test_readonly(self):
        from app import app
        with TemporaryDirectory(prefix="ir-ui-") as tmp,patch("study.web.HOME",Path(tmp)), \
                patch.dict("os.environ",{"IR_MODEL":""}),app.test_client() as c:
            for path in ("/","/ask","/ask/results","/ask/learn"):
                self.assertEqual(c.get(path).status_code,200)
            with c.session_transaction() as s:
                csrf=s["csrf"]
            self.assertEqual(c.post("/ask",data={"q":"untrusted"}).status_code,400)
            q=dict(q="Compare document styles",csrf=csrf,action="inspect")
            self.assertIn(b"evidence-based-comparison",c.post("/ask",data=q).data)
            self.assertEqual(c.post("/ask",data={**q,"action":"ask"}).status_code,503)
            self.assertEqual(c.post("/ask/learn",data={"csrf":csrf,"action":"new"}).status_code,303)
            self.assertNotIn(b"<script>abc",c.get("/ask",query_string={"q":"<script>abc"}).data)


if __name__=="__main__":
    unittest.main()
