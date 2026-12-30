"""Post hoc filter diagnostics limited to actual B05-B40 hits. Never reassign a lesson."""
from pathlib import Path
import json,re
from study.dataset import ROOT
from study.metrics import audit
def evaluate(folder):
    _,rows=audit(folder)
    hits=[]
    for row in rows:
        if row["phase"]!="held" or not row["memory"]:
            continue
        answer=json.loads((folder/(row["id"]+".json")).read_text())["answers"][row["method"]]
        cues=set(answer["memory_cues"])
        terms=set(re.findall("[a-z]+",row["question"].lower()))
        hits.append((row,cues,terms))
    result={}
    for name,keep in {
        "current": lambda c,t: True,
        "literal_only": lambda c,t: bool(c&t),
        "two_cues": lambda c,t: len(c)>=2,
        "two_literals": lambda c,t: len(c&t)>=2
    }.items():
        picked=[r for r,c,t in hits if keep(c,t)]
        result[name]={"retained":len(picked),"applicable":sum(r['relevant'] for r in picked),
           "dropped_applicable":[r['id'] for r,c,t in hits if r['relevant'] and not keep(c,t)],
           "false_hits":[r['id'] for r in picked if not r['relevant']]}
    return result
if __name__=="__main__":
    assert __debug__
    print(json.dumps({p.name:evaluate(p) for p in sorted((ROOT/"runs").glob("dev-*"))},indent=2))

