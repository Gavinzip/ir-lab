"""Diagnostic of real V1 strategies on annotated development questions only."""
import csv
import hashlib
import json
import sys
from qa.memory import load, select as legacy
from .dataset import ROOT,questions
from .matching import matches
from .evidence import retrieve


def evaluate(pilot=False):
    for line in (ROOT/"data/transfer.sha256").read_text().splitlines():
        expected,path=line.split("  ",1)
        if hashlib.sha256((ROOT.parent/path).read_bytes()).hexdigest()!=expected:
            raise ValueError("Transfer data changed")
    with (ROOT/"data/transfer.tsv").open(encoding="utf8") as fp:
        labels=list(csv.DictReader(fp,delimiter="\t"))
    lessons=load()
    rows=[]
    for item,gold in zip(questions("dev"),labels,strict=True):
        if gold["id"]!=item["id"]:
            raise ValueError("Mismatched labels")
        if pilot and item["id"] not in ("B02","B03","B07","B37","B38"):
            continue
        q=item["question"]
        allowed=[] if gold["allowed"]=="-" else gold["allowed"].split(",")
        row=dict(id=item["id"],allowed=allowed,reason=gold["reason"])
        documents=retrieve(q,"v1")
        candidates=lessons if documents else []
        for v in ("literal","comparison","task"):
            cues,hit=matches(q,candidates,v)
            if v=="literal" and hit!=legacy(q,candidates):
                raise ValueError("Baseline changed")
            row[v]=dict(cues=cues,selected=hit and hit["id"],relevant=bool(hit and hit["id"] in allowed))
        rows.append(row)
    summary={}
    for variant in ("literal","comparison","task"):
        relevant=sum(bool(r["allowed"]) for r in rows)
        used=sum(bool(r[variant]["selected"]) for r in rows)
        ok=sum(r[variant]["relevant"] for r in rows)
        summary[variant]=dict(n=len(rows),eligible=relevant,hits=used,correct=ok,
            errors=[r["id"] for r in rows if r[variant]["selected"] and not r[variant]["relevant"]],
            missed=[r["id"] for r in rows if r["allowed"] and not r[variant]["selected"]],
            precision=ok/used if used else None,coverage=ok/relevant if relevant else None)
    return dict(summary=summary,items=rows)


if __name__=="__main__":
    print(json.dumps(evaluate("--pilot" in sys.argv),ensure_ascii=False,indent=2))
