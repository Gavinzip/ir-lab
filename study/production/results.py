"""Rebuild the study tables offline. Existing review sheets are never overwritten."""
import json
import sys
from study.dataset import ROOT
from study.compare import compare
from study.metrics import audit, review_sheet
from study.reconcile import reconcile


def add(states, name):
    return sum(s[name] for s in states)

def aggregate(states):
    out={}
    for field in ('accuracy','grounded','citation','supported','recall5','routing','hits','precision','reuse','harm','correct_abstention','false_abstention','error'):
        values=[s[field] for s in states if s[field] is not None]
        out[field]=f"{add(values,'n')}/{add(values,'d')}" if add(values,'d') else '—'
    for field in ('input','output','total','cached','reasoning'):
        out[field]=sum(s['usage'][field] for s in states) if all(s['usage'][field] is not None for s in states) else None
    for field in ('updates','update_tokens','update_usd','usd'):
        out[field]=round(add(states,field),9)
    counts=[s['accuracy']['d']+s['updates'] for s in states]
    out['success']=sum(counts)
    out['ms']=round(sum(s['average_ms']*n for s,n in zip(states,counts))/sum(counts),2)
    return out

def build(paths,sheets=False):
    data=compare(paths)
    result={}
    model={}
    trials={ref["run"]:key.split("/") for key,ref in data["sources"].items() if "run" in ref}
    if len(trials)!=len(paths):
        raise ValueError("Trial names must be unique")
    for path in paths:
        name,identifier=trials[path.name]
        states=data["summary"][name][identifier]
        sheet=path/"review.csv"
        if sheets or sheet.exists():
            _,rows=audit(path)
            if not sheet.exists():
                review_sheet(sheet,rows)
            with sheet.open(encoding="utf-8-sig",newline="") as stream:
                reconcile(rows,stream)
        result[path.name]={method:aggregate([s for key,s in states.items() if key.endswith('/'+method)])
                           for method in dict.fromkeys(key.split('/')[-1] for key in states)}
        model.setdefault(identifier.rsplit('-',1)[-1],[]).extend(result[path.name].values())
    def costs(rows):
        return {k:round(add(rows,k),9) for k in ('input','output','total','success','update_tokens','usd')}
    result['by_model']={k:costs(v) for k,v in model.items()}
    result['total']=costs(sum(model.values(),[]))
    return result,data

if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    paths=sorted(p for p in (ROOT/'runs').iterdir() if (p/'protocol.json').is_file())
    if len(paths)!=10:
        raise SystemExit("Expected ten distinct trials")
    result,data=build(paths,'--sheets' in sys.argv)
    if '--paired' in sys.argv:
        result=data
    print(json.dumps(result,ensure_ascii=False,indent=2))

