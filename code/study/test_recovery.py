"""Offline failure and interruption checks for the study ledger."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,main
from unittest.mock import patch

from .budget import breakdown
from .journal import RecordedClient
from .metrics import summarize
from .provider import Ledger,OpenAI,Unavailable
from .runner import initialize,process
from .memory import Store,atomic


class Recovery(TestCase):
    def setUp(self):
        tmp=TemporaryDirectory(prefix="ir-recovery-")
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.ledger=Ledger(self.root/"ledger.jsonl",10**9)
        self.api=OpenAI("gpt-6.1-terra",self.ledger,key="offline-only")
        self.sample=dict(model=self.api.model,status="completed",output=[],
                         usage=dict(input_tokens=100,output_tokens=30,total_tokens=130))
        self.reply=dict(self.sample,output=[{"type":"message","content":[{"type":"output_text","text":"A."}]}])

    def call(self, user="example"):
        return RecordedClient(self.root,self.api).complete("synthetic",user,"S01","M1")

    def test_resume_bill(self):
        with patch.object(self.api,"_request",return_value=(200,self.sample)):
            with self.assertRaises(Unavailable):
                self.call()
        with patch.object(self.api,"_request",return_value=(200,self.reply)) as req:
            result=self.call()
            self.assertEqual(self.call(),result)
            self.assertEqual(req.call_count,1)
            with self.assertRaisesRegex(ValueError,"changed input"):
                self.call("changed")
        result["lesson"]=None
        summary=summarize([dict(answer=result,method="M1",update=None,correct=1,
                                abstain=0,grounded=None,answerable=True)])
        self.assertEqual(summary["usage"]["total"],260)
        self.assertEqual(summary["error"]["rate"],0.5)
        self.assertEqual(summary["usd"],0.0005)
        self.assertEqual(summary["usd"],breakdown(self.ledger.path)["known_usd"])

    def test_interrupt(self):
        with patch.object(self.api,"_request",side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                self.call()
        with patch.object(self.api,"_request",side_effect=AssertionError):
            with self.assertRaisesRegex(Unavailable,"Unresolved"):
                self.call()
        self.assertGreater(breakdown(self.ledger.path)["unsettled_usd"],0)

    def test_no_preapproval(self):
        directory=self.root/"trial"
        initialize(directory,"pilot",self.api.model)
        with patch.object(self.api,"_request",side_effect=AssertionError):
            with self.assertRaisesRegex(ValueError,"Review the proposed"):
                process(directory,self.api,"approve","B01")

    def test_no_prefill(self):
        directory=self.root/"trial"
        initialize(directory,"pilot",self.api.model)
        atomic(Store(directory).path,[dict(id="L1",source="S01",keywords=["compare"],
               lesson="Check both sides for consistent units before reporting a difference.")])
        with patch.object(self.api,"_request",side_effect=AssertionError):
            with self.assertRaisesRegex(ValueError,"Unexpected memory"):
                process(directory,self.api)

    def test_changed_excerpts(self):
        directory=self.root/"trial"
        initialize(directory,"pilot",self.api.model)
        with patch.object(self.api,"_request",side_effect=TimeoutError):
            with self.assertRaises(Unavailable):
                process(directory,self.api)
        record=directory/"B01.json"
        obj=json.loads(record.read_text())
        obj["docs"][0]["excerpt"]="Changed after failure."
        atomic(record,obj)
        with patch.object(self.api,"_request",side_effect=AssertionError):
            with self.assertRaisesRegex(ValueError,"Changed question"):
                process(directory,self.api)


if __name__=="__main__":
    main()
