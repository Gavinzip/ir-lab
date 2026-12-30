"""Report actual usage plus unresolved reservations, never credentials or raw text."""
from collections import defaultdict
from pathlib import Path
import json
from .provider import LIMIT
PATH=Path.home()/".local"/"state"/"nuk-ir-1151"/"ledger.jsonl"


def breakdown(path=PATH):
    reserved={}
    totals=defaultdict(lambda:dict(calls=0,failures=0,input=0,output=0,total=0,reasoning=0,usd=0))
    balance=0
    holds=0
    if path.exists():
        for line in path.read_text().splitlines():
            x=json.loads(line)
            balance+=x["delta"]
            if x["stage"]=="reserve":
                reserved[x["id"]]=x
                continue
            initial=reserved.pop(x["id"])
            d=totals["/".join([x["label"],initial["model"],initial["mode"]])]
            d["calls"]+=1
            d["failures"]+=x["status"]!="ok"
            holds+=x["held"]
            d["usd"]+=(initial["delta"]+x["delta"]-x["held"])/1e9
            if x["usage"]:
                for k in ("input","output","total","reasoning"):
                    d[k]+=x["usage"][k]
    holds+=sum(x["delta"] for x in reserved.values())
    return dict(known_usd=(balance-holds)/1e9,unsettled_usd=holds/1e9,
                available_project_usd=(LIMIT-balance)/1e9,groups=dict(totals))


if __name__=="__main__":
    print(json.dumps(breakdown(),indent=2))
