"""Descriptive differences by actual lesson exposure, with no causal inference."""
import json
import sys
from pathlib import Path
from study.metrics import audit,change
from study import protocol


def counts(pairs):
    outcome={"better":[],"worse":[],"equal":[],"text_change":[]}
    for a,b in pairs:
        outcome[change(b,a)].append(b["id"])
        if a["response"]!=b["response"]:
            outcome["text_change"].append(b["id"])
    return dict(n=len(pairs),**outcome)


def by_hit(folder):
    cfg=protocol.load(folder)
    if cfg["name"] not in ("dev","ablation","independent","official"):
        raise ValueError("Need paired methods")
    _,rows=audit(folder)
    left,right=cfg["methods"][-2:]
    out={}
    for phase in dict.fromkeys(r["phase"] for r in rows):
        groups={m:[r for r in rows if r["phase"]==phase and r["method"]==m] for m in (left,right)}
        pairs=list(zip(groups[left],groups[right],strict=True))
        if not all(a["id"]==b["id"] and a["evidence"]==b["evidence"] for a,b in pairs):
            raise ValueError("Pairing mismatch")
        out[phase]={}
        for key,condition in [("no_lesson",None),("applicable",1),("other_lesson",0)]:
            out[phase][key]=counts([(a,b) for a,b in pairs if b["relevant"]==condition])
    return out


if __name__=="__main__":
    if not __debug__ or len(sys.argv)<2:
        raise SystemExit("Specify completed trial directories with assertions enabled")
    print(json.dumps({Path(p).name:by_hit(Path(p)) for p in sys.argv[1:]},indent=2))
