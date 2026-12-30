"""Descriptive checks only. No generation, no edits to protocols or ratings."""
import json
import re
from study.compare import paired
from study.dataset import ROOT
from study.metrics import audit, fraction
from study.protocol import load
from study.skill_router import COMPARE, GENERAL

RUNS = ROOT / "runs"


def subset(rows, method):
    return [r for r in rows if r["method"] == method]


def charges(rows):
    cost = sum(r["nanousd"] for r in rows) / 1e9
    correct = sum(r["correct"] for r in rows)
    grounded = sum(r["grounded"] or 0 for r in rows)
    eligible = sum(r["grounded"] is not None for r in rows)
    return dict(correct=fraction(correct,len(rows)),grounded=fraction(grounded,eligible),
                tokens=sum(r["answer_tokens"]+r["update_tokens"] for r in rows),
                usd=cost,per_correct=round(cost/correct,9) if correct else None,
                per_grounded=round(cost/grounded,9) if grounded else None)


def skill_compliance(rows,skill):
    assigned = [r for r in rows if r["skill"] == skill]
    responses = [r for r in assigned if not r["abstain"]]
    # One occurrence can refer to both sides, but cannot mark each side separately.
    minimum = 2 if skill == COMPARE else 1
    def flagged(row):
        return (row["validation"] != "valid" or
                len(re.findall(r"\[D[0-9]{3}\]",row["response"])) < minimum)
    flags = [r["id"] for r in responses if flagged(r)]
    return dict(routed=len(assigned),answered=len(responses),
                sufficient_markers=fraction(len(responses)-len(flags),len(responses)),
                check_manually=flags,unsupported=[r["id"] for r in responses if not r["supported"]],
                false_abstentions=[r["id"] for r in assigned if r["abstain"] and r["answerable"]])


def repeat(left,right,baseline,replicate):
    a,b=load(left),load(right)
    assert all(a[k]==b[k] for k in ("model","effort","max_output_tokens","rates","excerpt","splits"))
    paired(baseline,replicate)
    def identity(folder,r):
        key = f'{r["id"]}-{r["method"]}.json'
        data=json.loads((folder/"calls"/key).read_text())
        return data["request"],data["result"]["model"]
    different={key:[] for key in ("response","correct","grounded","supported","abstain","validation")}
    for x,y in zip(baseline,replicate,strict=True):
        assert identity(left,x)==identity(right,y),x["id"]
        for key in different:
            if x[key]!=y[key]:
                different[key].append(x["id"])
    return dict(matched=len(baseline),different=different)


def build():
    out={}
    ab=RUNS/"ablation-astra"
    _,rows=audit(ab)
    groups={name:subset(rows,name) for name in load(ab)["methods"]}
    kinds=sorted({r["kind"] for r in rows})
    out["ablation"]={k:{m:charges([r for r in records if r["kind"]==k])
                       for m,records in groups.items()} for k in kinds}
    out["steps"]={later:paired(groups[earlier],groups[later])["overall"]
                  for earlier,later in zip(list(groups),list(groups)[1:])}
    out["development"]={}
    for folder in sorted(RUNS.glob("dev-*")):
        _,dev=audit(folder)
        model=load(folder)["model"]
        scores={}
        for method in load(folder)["methods"]:
            block=subset(dev,method)
            scores[method]=charges(block)
            if method!="M1":
                scores[method]["skills"]={s:skill_compliance(block,s) for s in (GENERAL,COMPARE)}
        out["development"][model]=scores
        if model==load(ab)["model"]:
            out["repeated_prompt"]=repeat(folder,ab,subset(dev,"M2"),groups["E3"])
    assert out["repeated_prompt"]["matched"]==40
    return out


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    print(json.dumps(build(),indent=2))
