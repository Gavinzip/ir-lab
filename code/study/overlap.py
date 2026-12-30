"""Blind cross-split screening. Only aggregate counts leave this evaluator."""
import json
from collections import Counter
from itertools import combinations,product
from preprocess import tokenize
from .dataset import ROOT,questions
from .preflight import check


def features(row):
    anchors={(i," ".join(p.lower().split())) for i,p in row.get("anchors",[])}
    return (set(tokenize(row["question"])),
            set(tokenize(row["reference"])) if row["answerable"] else set(),
            set(row.get("sources",[]))|{d for d,_ in anchors},anchors)


def similarity(a,b):
    return len(a&b)/len(a|b) if a or b else 0


def flags(a,b):
    qa,ra,sa,aa=a
    qb,rb,sb,ab=b
    s=similarity(qa,qb)
    same=bool(sa&sb)
    return dict(shared_source=same,question=s>=.6,
                reference=min(len(ra),len(rb))>=4 and similarity(ra,rb)>=.6,
                anchor=bool(aa&ab),same_topic=same and s>=.4)


def screen():
    if not __debug__ or check()!=json.loads((ROOT/"records/splits.json").read_text()):
        raise ValueError("Split verification failed")
    history=[]
    for phase in ("adapt","held"):
        history.extend(json.loads((ROOT.parent/"final"/"dataset"/(phase+".json")).read_text()))
    groups=dict(history=list(map(features,history)))
    for split in ("dev","independent","adapt","held"):
        groups[split]=list(map(features,questions(split)))
    totals=Counter()
    by_split={}
    for first,second in combinations(groups,2):
        counts=Counter()
        for a,b in product(groups[first],groups[second]):
            values=flags(a,b)
            counts.update(values)
            counts["pairs"]+=1
            counts["review"]+=any(v for k,v in values.items() if k!="shared_source")
        totals.update(counts)
        by_split[first+"-"+second]=dict(counts)
    return dict(total=totals,by_split=by_split)


if __name__=="__main__":
    print(json.dumps(screen(),indent=2))
