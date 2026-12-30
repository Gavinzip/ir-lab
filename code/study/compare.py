"""Audit complete runs before pairing. Never pool adaptation and evaluation."""
import argparse
import itertools
import json
from pathlib import Path
from . import protocol
from .metrics import audit, fraction, change
from .memory import Store


def paired(left,right):
    if not left or len(left)!=len(right):
        raise ValueError("Empty or incomplete pair")
    details=[]
    for a,b in zip(left,right,strict=True):
        if any(a[k]!=b[k] for k in ("id","kind","question","reference","answerable","reviewer")):
            raise ValueError("Question, task or reviewer mismatch")
        if a["method"]!="M1" and b["method"]!="M1" and a["evidence"]!=b["evidence"]:
            raise ValueError("Evidence mismatch")
        d=dict(id=a["id"],kind=a["kind"],before_memory=a["memory"],after_memory=b["memory"])
        for k in ("correct","grounded","answer_tokens","update_tokens","nanousd"):
            d[k]=None if a[k] is None or b[k] is None else b[k]-a[k]
        details.append(d)
    if len({d["id"] for d in details})!=len(details):
        raise ValueError("Duplicate question")

    def effects(rows):
        result=dict(n=len(rows))
        for k in ("correct","grounded"):
            valid=[r for r in rows if r[k] is not None]
            result[k]=dict(gains=[r["id"] for r in valid if r[k]>0],
                           losses=[r["id"] for r in valid if r[k]<0],
                           net=fraction(sum(r[k] for r in valid),len(valid)))
        result.update({k:sum(r[k] for r in rows) for k in ("answer_tokens","update_tokens","nanousd")})
        return result
    return dict(overall=effects(details),
                by_kind={k:effects([d for d in details if d["kind"]==k]) for k in sorted({r["kind"] for r in details})},
                items=details)


def compare(folders):
    if not __debug__ or not folders:
        raise ValueError("Use normal Python with at least one run")
    tables,rows,seeds,refs={},{},{},{}
    versions={}
    common=None
    for folder in folders:
        cfg=protocol.load(folder)
        group,model=cfg["name"],cfg["model"]
        expected=protocol.manifest(group,model,cfg["seed"])
        if any(cfg[k]!=v for k,v in json.loads(json.dumps(expected)).items()):
            raise ValueError("Changed design")
        settings=(cfg["effort"],cfg["max_output_tokens"],cfg["excerpt"])
        if common is not None and settings!=common:
            raise ValueError("Generation settings differ")
        common=settings
        if model in tables.setdefault(group,{}):
            raise ValueError("Repeated condition: report each sampling round separately")
        summary,export=audit(folder)
        reported=json.loads((folder/"calls"/"resolved-model.json").read_text())["model"]
        if reported!=versions.setdefault(model,reported):
            raise ValueError("Model version changed across conditions")
        key=f"{group}/{model}"
        refs[key]=dict(run=folder.name,reported=reported,protocol=protocol.digest(folder/"protocol.json"),
                       memory=protocol.digest(Store(folder).path),seed=cfg["seed"])
        tables[group][model]=summary
        for r in export:
            rows.setdefault((group,model,r["phase"],r["method"]),[]).append(r)
        if group=="fixed":
            seeds[model]=cfg["seed_digest"]
    if seeds:
        if len(set(seeds.values()))!=1:
            raise ValueError("Different fixed memories")
        source=next((m for m in ("gpt-6.2-sol","gpt-6.1-terra","gpt-6-luna","gpt-6.3-astra")
                     if m in tables.get("dev",{})),None)
        if not source or refs["dev/"+source]["memory"]!=seeds[next(iter(seeds))]:
            raise ValueError("Missing or wrong reference memory")
        if not seeds.keys()<=tables["dev"].keys():
            raise ValueError("Missing matching development control")

        for m in tables["dev"]:
            if m in seeds or refs["dev/"+m]["memory"]!=seeds[next(iter(seeds))]:
                continue
            # The source model already answered with the identical frozen memory.
            refs["fixed/"+m]=dict(reuse="dev/"+m+"/held/M3",additional_nanousd=0)
            tables["fixed"][m]={"dev/M3":tables["dev"][m]["held/M3"]}
            rows["fixed",m,"dev","M3"]=rows["dev",m,"held","M3"]
    changes={}
    def add(a,b):
        changes["/".join(b)+" minus "+"/".join(a)]=paired(rows[a],rows[b])
    for (g,m,phase,method) in rows:
        previous={"M2":"M1","M3":"M2","E2":"E1","E3":"E2","E4":"E3"}.get(method)
        if g=="fixed":
            control=("dev",m,"held","M2")
            add(control,(g,m,phase,method))
            # Fixed runs contain only M3. Recompute hit outcomes with the matching M2 control.
            effects=[change(b,a) for a,b in zip(rows[control],rows[g,m,phase,method],strict=True) if b["memory"]]
            metrics=tables[g][m][phase+"/"+method]
            metrics["reuse"]=fraction(effects.count("better"),len(effects))
            metrics["harm"]=fraction(effects.count("worse"),len(effects))
            if "reuse" not in refs["fixed/"+m]:
                add(("dev",m,"held","M3"),(g,m,phase,method))
        elif previous:
            add((g,m,phase,previous),(g,m,phase,method))
    for g in ("dev","fixed"):
        for a,b in itertools.combinations(sorted(tables.get(g,{})),2):
            for group,model,phase,method in rows:
                if group==g and model==a:
                    add((g,a,phase,method),(g,b,phase,method))
    return dict(sources=refs,summary=tables,paired_differences=changes)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs",type=Path,nargs="+")
    print(json.dumps(compare(parser.parse_args().runs),ensure_ascii=False,indent=2))
