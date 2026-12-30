"""Offline aggregation, guarded denominators and transparent per-answer export."""
import csv
import json
import sys
from collections import defaultdict
from .dataset import questions
from . import protocol
from .memory import Store,select,proposal
from .skill_router import route,GENERAL,COMPARE
from .agent import validate_answer,assemble
from .journal import request_hash
from .memory import reflect_payload
from .evidence import retrieve


def fraction(n,d):
    return dict(n=n,d=d,rate=round(n/d,6) if d else None)


def total_cost(call):
    return call["nanousd"]+sum(a["nanousd"] for a in call["attempts"] if a["status"]!="ok")


def total_tokens(call):
    return call["usage"]["total"]+sum(a["usage"]["total"] for a in call["attempts"]
                                      if a["status"]!="ok" and a["usage"])


def summarize(rows):
    answers=[r["answer"] for r in rows]
    updates=[r["update"] for r in rows if r["update"]]
    calls=answers+updates
    metered=[a for c in calls for a in c["attempts"]]
    extra=[a["usage"] for a in metered if a["status"]!="ok" and a["usage"]]
    totals=[c["usage"] for c in calls]+extra
    cost=sum(total_cost(c) for c in calls)/1e9
    n=len(rows)
    correct=sum(r["correct"] for r in rows)
    relevant=[r for r in rows if r["answerable"]]
    rag=rows[0]["method"]!="M1"
    routed=rows[0]["method"] in ("M2","M3","E3","E4")
    adaptive=rows[0]["method"] in ("M3","E4")
    grounded=sum(r["grounded"] or 0 for r in rows)
    nonempty=[r for r in rows if not r["abstain"]]
    hit=[r for r in rows if r["answer"]["lesson"]]
    pairs=[r for r in hit if r["change"] is not None]
    return dict(accuracy=fraction(correct,n),
        grounded=fraction(grounded,len(relevant)) if rag else None,
        citation=fraction(sum(r["answer"]["validation"]=="valid" for r in nonempty),len(nonempty)) if rag else None,
        supported=fraction(sum(r["supported"] for r in nonempty),len(nonempty)) if rag else None,
        recall5=fraction(sum(r["found"] for r in rows),sum(r["targets"] for r in rows)) if rag else None,
        routing=fraction(sum(r["route_ok"] for r in rows),n) if routed else None,
        hits=fraction(len(hit),n) if adaptive else None,
        precision=fraction(sum(r["relevant"] for r in hit),len(hit)) if adaptive else None,
        reuse=fraction(sum(r["change"]=="better" for r in pairs),len(pairs)) if adaptive else None,
        harm=fraction(sum(r["change"]=="worse" for r in pairs),len(pairs)) if adaptive else None,
        correct_abstention=fraction(sum(r["abstain"] and r["correct"] and not r["answerable"] for r in rows),n-len(relevant)),
        false_abstention=fraction(sum(r["abstain"] for r in relevant),len(relevant)),
        usage={k:sum(u[k] for u in totals) if all(u.get(k)!=None for u in totals) else None
               for k in ("input","output","total","cached","reasoning")},
        updates=len(updates),update_tokens=sum(total_tokens(c) for c in updates),
        update_usd=sum(total_cost(c) for c in updates)/1e9,answer_usd=sum(total_cost(c) for c in answers)/1e9,
        usd=cost,usd_per_correct=cost/correct if correct else None,usd_per_grounded=cost/grounded if grounded else None,
        average_ms=round(sum(c["ms"] for c in calls)/len(calls),2),
        error=fraction(sum(a["status"]!="ok" for a in metered),len(metered)),
        unresolved_reserve_usd=sum(a["held"] for a in metered)/1e9)


def change(score,base):
    if not base:
        return None
    diff=[(score[k] or 0)-(base[k] or 0) for k in ("correct","grounded")]
    return "worse" if min(diff)<0 else "better" if max(diff)>0 else "equal"


def validate_call(folder,cfg,qid,mode,answer,system,user):
    stored=json.loads((folder/"calls"/f"{qid}-{mode}.json").read_text())
    assert stored["request"]==answer["request"]==request_hash(cfg["model"],system,user)
    assert all(answer[k]==v for k,v in stored["result"].items())
    assert answer["model"]==json.loads((folder/"calls"/"resolved-model.json").read_text())["model"]
    assert answer["finished"] and answer["model"].startswith(cfg["model"])
    u=answer["usage"]
    assert u["input"]+u["output"]==u["total"]
    p,c,o=cfg["rates"]
    assert answer["nanousd"]==p*(u["input"]-u["cached"])+c*u["cached"]+o*u["output"]
    if answer["attempts"]:
        assert answer["attempts"][-1]["status"]=="ok"
        assert answer["attempts"][-1]["usage"]==u


def audit(folder):
    cfg=protocol.load(folder)
    store=Store(folder)
    frozen=store.read()
    if not store.seal.exists():
        raise ValueError("Not frozen")
    if cfg["seed"] and protocol.digest(store.path)!=cfg["seed_digest"]:
        raise ValueError("Seed mismatch")
    memory=frozen if cfg["seed"] else []
    groups=defaultdict(list)
    export=[]
    for phase,item in protocol.sequence(cfg):
        record=json.loads((folder/(item["id"]+".json")).read_text())
        assert record["done"] and phase==record["phase"] and record["question"]==item["question"]
        assert record["memory_before"]==memory and record["id"]==item["id"]
        expected=retrieve(item["question"],cfg["excerpt"])
        assert record["docs"]==expected
        ev=record["evaluation"]
        assert list(record["answers"])==cfg["methods"]
        scores=ev["scores"]
        assert ("update" in record)==(phase=="adapt")
        for method,a in record["answers"].items():
            s=scores[method]
            assert a["method"]==method and a["model"].startswith(cfg["model"])
            docs=expected if method!="M1" else []
            assert a["documents"]==[d["id"] for d in docs]
            system,user,info=assemble(item["id"],item["question"],method,docs,memory if method in ("M3","E4") else [])
            assert all(a[k]==v for k,v in info.items())
            validate_call(folder,cfg,item["id"],method,a,system,user)
            assert validate_answer(a["text"],docs,method)==(a["validation"],a["cited"])
            routed=method in ("M2","M3","E3","E4")
            assert a["skill"]==(route(item["question"],docs)[0] if routed else None)
            assert a["lesson"]==(select(item["question"],memory) if method in ("M3","E4") and docs else None)
            assert s["grounded"]==(int(s["correct"] and s["supported"] and a["validation"]=="valid")
                if item["answerable"] and method!="M1" else None)
            source=set(i for i,_ in item["anchors"])
            baseline={"M3":"M2","E4":"E3"}.get(method)
            update=record.get("update") if baseline else None
            wanted={"general":GENERAL,"comparison":COMPARE,"none":None}[item["route"]]
            row=dict(id=item["id"],phase=phase,method=method,answerable=item["answerable"],**s,
                     found=len(source.intersection(a["documents"])),targets=len(source),
                     route_ok=a["skill"]==wanted,change=change(s,scores.get(baseline)))
            groups[phase,method].append(dict(**row,answer=a,update=update))
            export.append(dict(**row,kind=item.get("kind","unknown"),validation=a["validation"],
                answer_tokens=total_tokens(a),update_tokens=total_tokens(update) if update else 0,
                nanousd=total_cost(a)+(total_cost(update) if update else 0),question=item["question"],reference=item["reference"],response=a["text"],
                evidence=json.dumps({d["id"]:d["excerpt"] for d in docs},ensure_ascii=False),
                cited=" ".join(a["cited"]),skill=a["skill"],memory=a["lesson"] and a["lesson"]["id"],
                reviewer=ev["reviewer"],notes=ev["feedback"],human_correct="",human_grounded="",human_note="",human_reviewer=""))
        if phase=="adapt":
            m=cfg["methods"][-1]
            decision=record["decision"]
            system,user=reflect_payload(item["question"],record["answers"][m]["text"],
                                        scores[m]["correct"],ev["feedback"],memory)
            validate_call(folder,cfg,item["id"],"update",record["update"],system,user)
            row,reason=proposal(record["update"]["text"],memory,item["id"],item["question"],record["answers"][m]["text"])
            if decision["action"]=="ADD":
                assert row and row["id"]==decision["reason"]
                memory.append(row)
            else:
                assert decision["action"]=="SKIP" and decision["reason"]==("review_declined" if row else reason)
    assert memory==frozen
    return {f"{p}/{m}":summarize(g) for (p,m),g in groups.items()},export


def sheet_value(value):
    if value is None:
        return ""
    return ("'" if isinstance(value,str) and value.lstrip().startswith(("=","+","-","@")) else "")+str(value)


def review_sheet(path,rows):
    with path.open("x",encoding="utf-8-sig",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        for row in rows:
            writer.writerow({k:sheet_value(v) for k,v in row.items()})


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    from pathlib import Path
    summary,rows=audit(Path(sys.argv[1]))
    print(json.dumps(summary,indent=2))
    if len(sys.argv)>2:
        review_sheet(Path(sys.argv[2]),rows)
