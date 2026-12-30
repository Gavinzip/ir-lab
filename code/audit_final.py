"""Re-run integrity checks, evidence replay and aggregation without a model."""
import hashlib
import json
import sys
from pathlib import Path
from experiment import verify, ROOT
from qa import engine, memory, skill_router
from qa.local import SETTINGS
from qa.web import offline_checks

def read(path):
    return json.loads(path.read_text(encoding="utf8"))

def usage(records):
    values = [sum(x["usage"][k] for x in records) for k in ("prompt_tokens","completion_tokens","total_tokens")]
    assert values[0]+values[1]==values[2]
    return values

def audit(out):
    verify()
    assert read(out/"settings.json")==SETTINGS
    assert hashlib.sha256((out/"memory.json").read_bytes()).hexdigest()==(out/"frozen.sha256").read_text().strip()
    rows, table, changes = [], [], []
    for phase in ("adapt","held"):
        questions = read(ROOT/"dataset"/(phase+".json"))
        records = []
        updates = []
        for item in questions:
            qid, q = item["id"], item["question"]
            record = read(out/(qid+".json"))
            assert record["id"]==qid and record["phase"]==phase
            answers = record["answers"]
            assert [a["method"] for a in answers]==["M1","M2","M3"]
            docs = engine.retrieve(q)
            assert answers[0]["documents"]==[] and not answers[0]["memory"] and not answers[0]["skill"]
            for a in answers:
                assert a["qid"]==qid and a["correct"] in (0,1) and a["finish"]=="stop"
                if a["method"]=="M1":
                    continue
                assert a["evidence_sha256"]==hashlib.sha256(json.dumps(docs).encode()).hexdigest()
                assert a["documents"]==[d["id"] for d in docs] and len(docs)<=5
                assert a["skill"]==skill_router.route(q,docs)
                chosen = memory.select(q, rows) if a["method"]=="M3" and docs else None
                assert a["memory"]==(chosen and chosen["id"])
                assert engine.citations(a["text"],docs)==(a["validation"],a["cited"])
                if item["answerable"]:
                    assert a["grounded"] in (0,1)
                    if a["grounded"]:
                        assert a["correct"] and a["validation"]=="valid"
                else:
                    assert a["grounded"] is None
            records.append(answers)
            if phase=="adapt":
                u=record["update"]
                assert memory.merge(rows, qid, u["text"], lambda obj:u["action"]=="ADD")==u["reason"]
                assert (u["reason"]=="added")==(u["action"]=="ADD")
                updates.append(u)
                changes.append([qid,u["action"],u["reason"],u["usage"]["total_tokens"]])
            else:
                assert "update" not in record
        for i, group in enumerate(zip(*records)):
            a=usage(group)
            b=usage(updates if i==2 else [])
            table.append(dict(phase=phase,method=group[0]["method"],correct=sum(x["correct"] for x in group),
                n=len(group), grounded=sum(x["grounded"] or 0 for x in group) if i else None,
                answerable=sum(x["answerable"] for x in questions), answer=a,update=b,total=a[2]+b[2]))
    assert rows==memory.load(out/"memory.json")
    tests=offline_checks()
    assert all(t["actual"]==t["expected"] for t in tests)
    return dict(usage_order=["input","output","total"],summary=table,updates=changes,safety=tests)

if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    print(json.dumps(audit(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"results"),indent=2))
