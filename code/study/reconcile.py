"""Read-only reconciliation against immutable raw records, independent of CSV order."""
import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from .baseline_review import build
from .metrics import audit,fraction,sheet_value

OLD=("題號","階段","方法","初版AI正確","初版AI有據","程式驗證",
     "人工正確_0或1","人工有據_0或1或留空","人工理由","複核者")
NEW=("id","phase","method","correct","grounded","validation",
     "human_correct","human_grounded","human_note","human_reviewer")


def reconcile(rows,sheet):
    if not rows:
        raise ValueError("No sources")
    i,p,m,c,g,v,hc,hg,note,by=OLD if "題號" in rows[0] else NEW
    keys=(i,p,m)
    manual={hc,hg,note,by}
    expected={tuple(r[k] for k in keys):r for r in rows}
    if len(expected)!=len(rows):
        raise ValueError("Duplicate original")
    scores=defaultdict(list)
    different=[]
    seen=set()
    checked=0
    reader=csv.DictReader(sheet)
    if sorted(reader.fieldnames or [])!=sorted(rows[0]):
        raise ValueError("Changed columns")
    for row in reader:
        key=tuple(row[k] for k in keys)
        if key in seen or key not in expected or None in row or None in row.values():
            raise ValueError("Unknown, duplicate or malformed row")
        seen.add(key)
        raw=expected[key]
        if any(row[k]!=sheet_value(raw[k]) for k in raw if k not in manual):
            raise ValueError(f"Original fields changed: {key}")
        group=scores[key[1]+"/"+key[2]]
        a,b=row[hc].strip(),row[hg].strip()
        applies=raw[g] is not None
        done=any(row[k].strip() for k in manual)
        if done:
            if (a not in ("0","1") or not row[note].strip() or not row[by].strip()
                    or (b not in ("0","1") if applies else bool(b))):
                raise ValueError(f"Incomplete or inapplicable judgment: {key}")
            if b=="1" and (a!="1" or raw[v]!="valid"):
                raise ValueError(f"Grounding requires correctness and valid citations: {key}")
            checked+=1
            if int(a)!=raw[c] or (applies and int(b)!=raw[g]):
                different.append("/".join(key))
        group.append((raw[c],raw[g],int(a) if done else None,int(b) if done and applies else None))

    if seen!=set(expected):
        raise ValueError("Missing rows")
    tables={}
    for name,group in sorted(scores.items()):
        def result(index):
            values=[t[index] for t in group if t[index] is not None]
            return fraction(sum(values),len(values)) if values else None
        count=sum(t[2] is not None for t in group)
        tables[name]=dict(original_correct=result(0),original_grounded=result(1),checked=count,
                          human_correct=result(2) if count==len(group) else None,
                          human_grounded=result(3) if count==len(group) else None)
    return dict(rows=len(rows),checked=checked,pending=len(rows)-checked,
                disagreements=sorted(different),by_phase=tables)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sheet",type=Path)
    parser.add_argument("--run",type=Path,help="Specify audited GPT directory. Omit for V1 only.")
    args=parser.parse_args()
    _,rows=audit(args.run) if args.run else build()
    with args.sheet.open(encoding="utf-8-sig",newline="") as f:
        print(json.dumps(reconcile(rows,f),indent=2))
