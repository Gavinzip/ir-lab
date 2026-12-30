"""Validate corpus references and splits. Never emit unseen questions to development."""
import hashlib
import json
from .dataset import ROOT,questions
from .evidence import retrieve


def check():
    previous=set()
    for split in ("adapt","held"):
        previous.update(r["question"].casefold() for r in json.loads((ROOT.parent/"final"/"dataset"/(split+".json")).read_text()))
    totals=dict(general=0,comparison=0)
    summary={}
    for split in ("dev","independent","adapt","held"):
        items=questions(split)
        missing=sum(not i["answerable"] for i in items)
        for i in items:
            q=i["question"].casefold()
            if q in previous:
                raise ValueError("Duplicate question")
            previous.add(q)
            if split in ("adapt","held") and i["answerable"]:
                docs=retrieve(i["question"],"v1")
                if {d for d,_ in i["anchors"]}.issubset({d["id"] for d in docs}):
                    totals[i["route"]]+=1
        if not missing:
            raise ValueError("Need insufficient evidence")
        summary[split]=dict(n=len(items),insufficient=missing,
                            sha256=hashlib.sha256((ROOT/"data"/(split+".tsv")).read_bytes()).hexdigest())
    return dict(splits=summary,official_source_requirement=all(v>=2 for v in totals.values()))


if __name__=="__main__":
    print(json.dumps(check(),indent=2))
