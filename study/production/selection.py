"""Choose a model from complete, audited development trials only."""
import json
from study.dataset import ROOT
from study.compare import compare
from study.provider import PRICES


def ranking():
    paths=[ROOT/"runs"/("dev-"+model.split("-")[-1]) for model in PRICES]
    ledger=compare(paths)
    groups=ledger["summary"]["dev"]
    result=[]
    for model in PRICES:
        rows=groups[model]
        correct={}
        grounded={}
        for m in ("M1","M2","M3"):
            pair=[rows[s+"/"+m] for s in ("adapt","held")]
            assert sum(r["accuracy"]["d"] for r in pair)==40
            correct[m]=sum(r["accuracy"]["n"] for r in pair)
            if m!="M1":
                assert sum(r["grounded"]["d"] for r in pair)==33
                grounded[m]=sum(r["grounded"]["n"] for r in pair)
        assert sum(x["updates"] for x in rows.values())==4
        calls=sum(r["error"]["d"] for r in rows.values())
        bad=sum(r["error"]["n"] for r in rows.values())
        assert calls-bad==124
        result.append(dict(model=model,correct=correct,grounded=grounded,score=sum(correct.values()),
            grounded_total=sum(grounded.values()),calls=calls,failures=bad,error=bad/calls,
            usd=round(sum(r["usd"] for r in rows.values()),9),
            ms=round(sum(r["average_ms"]*(r["accuracy"]["d"]+r["updates"]) for r in rows.values())/124,2)))
    result.sort(key=lambda r:(-r["score"],-r["grounded_total"],r["error"],r["usd"],r["ms"]))
    return dict(chosen=result[0]["model"],denominators=dict(correct=120,grounded=66),ranking=result,sources=ledger["sources"])


if __name__=="__main__":
    print(json.dumps(ranking(),indent=2))
