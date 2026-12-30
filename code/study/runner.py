"""Supervised sequential run; resume saved answers without regenerating them."""
import argparse
import json
import re
from pathlib import Path
from . import protocol
from .agent import generate
from .provider import OpenAI,PRICES
from .memory import Store,atomic,reflect_payload
from .evidence import retrieve
from .journal import RecordedClient


def initialize(folder,name,model,seed=None):
    cfg=protocol.manifest(name,model,seed and Path(seed).name)
    learned=[]
    if seed:
        other=protocol.load(Path(seed))
        memory=Store(seed)
        if other["name"]!="dev" or not memory.seal.exists():
            raise ValueError("Expected frozen development memory")
        from .metrics import audit
        audit(Path(seed))
        if name=="independent" and model!=other["model"]:
            raise ValueError("The independent evaluation must use its own model's frozen development memory")
        learned=memory.read()
        cfg["seed_digest"]=protocol.digest(memory.path)
    folder.mkdir(parents=True,exist_ok=False)
    store=Store(folder)
    store.create()
    if seed:
        atomic(store.path,learned)
        store.freeze()
    atomic(folder/"protocol.json",cfg)
    (folder/"protocol.sha256").write_text(protocol.digest(folder/"protocol.json")+"\n")


def grade(item,record,labels,feedback,reviewer):
    # CSV-like flags, one four-digit group per mode.
    if not labels or not feedback or reviewer not in ("AI","human"):
        raise ValueError("Review needs scores, reviewer and feedback")
    parts=labels.split()
    if len(parts)!=len(record["answers"]) or not feedback.strip() or len(feedback)>400:
        raise ValueError("Missing flags or feedback")
    grades={}
    for (method,a),flags in zip(record["answers"].items(),parts,strict=True):
        if not re.fullmatch("[01]{4}",flags):
            raise ValueError("Use four binary digits per method")
        ok,decline,support,applies=map(int,flags)
        if (decline and support or method=="M1" and support or applies and not a["lesson"]
            or ok and bool(decline)==item["answerable"]):
            raise ValueError("Inconsistent flags")
        grounded=None if method=="M1" or not item["answerable"] else int(ok and support and a["validation"]=="valid")
        grades[method]=dict(correct=ok,abstain=decline,supported=support if method!="M1" else None,
                            relevant=applies if a["lesson"] else None,grounded=grounded)
    return dict(scores=grades,feedback=feedback,reviewer=reviewer)


def process(folder,client,action="next",qid=None,labels=None,feedback=None,reviewer="AI",batch=False):
    cfg=protocol.load(folder)
    store=Store(folder)
    if client.model!=cfg["model"]:
        raise ValueError("Unexpected model")
    client=RecordedClient(folder,client)
    learned=store.read() if cfg["seed"] else []
    if cfg["seed"] and (not store.seal.exists() or protocol.digest(store.path)!=cfg["seed_digest"]):
        raise ValueError("Seed changed")
    for phase,item in protocol.sequence(cfg):
        key=item["id"]
        p=folder/(key+".json")
        record=json.loads(p.read_text()) if p.exists() else None
        if record and record.get("done"):
            if record["memory_before"]!=learned or record["phase"]!=phase:
                raise ValueError("Broken memory sequence")
            if phase=="adapt" and record["decision"]["action"]=="ADD":
                from .memory import proposal
                row,reason=proposal(record["update"]["text"],learned,key,item["question"],
                                    record["answers"][cfg["methods"][-1]]["text"])
                if not row or row["id"]!=record["decision"]["reason"]:
                    raise ValueError("Broken delta")
                learned.append(row)
            continue
        if action!="next" and qid!=key:
            raise ValueError("Wrong review id")
        if action in ("approve","skip") and (phase!="adapt" or not record or "update" not in record):
            raise ValueError("Review the proposed update before accepting or skipping")
        rows=store.read()
        if rows!=learned:
            if not (phase=="adapt" and record and "update" in record and rows[:-1]==learned
                    and rows and rows[-1]["source"]==key):
                raise ValueError("Unexpected memory before generation")
            from .memory import proposal
            expected,_=proposal(record["update"]["text"],learned,key,item["question"],
                                record["answers"][cfg["methods"][-1]]["text"])
            if expected!=rows[-1]:
                raise ValueError("Interrupted update mismatch")
        if phase!="adapt" and not store.seal.exists():
            raise ValueError("Unsealed memory before held-out question")
        if phase=="adapt" and store.seal.exists():
            raise ValueError("Unexpected freeze")
        if not record:
            record=dict(id=key,phase=phase,question=item["question"],docs=retrieve(item["question"],cfg["excerpt"]),
                        memory_before=rows,answers={})
            atomic(p,record)
        if (record["question"]!=item["question"] or record["id"]!=key or record["phase"]!=phase
                or record["memory_before"]!=learned or record["docs"]!=retrieve(item["question"],cfg["excerpt"])):
            raise ValueError("Changed question, state or evidence")
        if len(record["answers"])<len(cfg["methods"]) and action!="next":
            raise ValueError("Await answers")
        for method in cfg["methods"]:
            if method not in record["answers"]:
                record["answers"][method]=generate(client,key,item["question"],method,
                    [] if method=="M1" else record["docs"],rows if method in ("M3","E4") else [])
                atomic(p,record)
        if "evaluation" not in record:
            if action!="grade":
                return key,"review"
            record["evaluation"]=grade(item,record,labels,feedback,reviewer)
            atomic(p,record)
        if phase=="adapt":
            method=cfg["methods"][-1]
            answer=record["answers"][method]["text"]
            if "update" not in record:
                ev=record["evaluation"]
                system,user=reflect_payload(item["question"],answer,ev["scores"][method]["correct"],ev["feedback"],rows)
                record["update"]=client.complete(system,user,key,"update")
                atomic(p,record)
            if action not in ("approve","skip"):
                return key,"review proposal"
            if rows==record["memory_before"]:
                decision,reason=store.apply(key,record["update"]["text"],item["question"],answer,action=="approve")
            elif rows[:-1]==record["memory_before"] and rows[-1]["source"]==key:
                decision,reason="ADD",rows[-1]["id"]
            else:
                raise ValueError("Memory mismatch")
            record["decision"]=dict(action=decision,reason=reason)
        record["done"]=True
        atomic(p,record)
        if item["id"]==list_id_before_freeze(cfg):
            store.freeze()
        if phase=="adapt":
            learned=store.read()
        if not batch:
            return key,"recorded"
        action="next"
    store.read()
    return None,"complete"


def list_id_before_freeze(cfg):
    if cfg["adapt"]:
        from .dataset import questions
        return questions(cfg["splits"][0])[cfg["adapt"]-1]["id"]


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("folder",type=Path)
    parser.add_argument("action",choices=["init","next","grade","approve","skip"])
    parser.add_argument("--name",choices=protocol.CONFIG)
    parser.add_argument("--model",choices=PRICES)
    parser.add_argument("--seed",type=Path)
    parser.add_argument("--qid")
    parser.add_argument("--labels")
    parser.add_argument("--feedback")
    parser.add_argument("--reviewer",choices=["AI","human"],default="AI")
    args=parser.parse_args()
    if args.action=="init":
        initialize(args.folder,args.name,args.model,args.seed)
        return
    cfg=protocol.load(args.folder)
    client=OpenAI.project(cfg["model"],cfg["name"])
    import fcntl
    with (args.folder/".runlock").open("a") as guard:
        fcntl.flock(guard,fcntl.LOCK_EX|fcntl.LOCK_NB)
        print(process(args.folder,client,args.action,args.qid,args.labels,args.feedback,args.reviewer))


if __name__=="__main__":
    main()
