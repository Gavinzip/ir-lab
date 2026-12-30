"""Collect a frozen research block sequentially. No grading, adaptation or official use."""
import fcntl
import json
from study import protocol
from study.agent import generate
from study.evidence import retrieve
from study.memory import Store,atomic
from study.journal import RecordedClient


def collect(folder,client,until=None):
    with (folder/".runlock").open("a") as guard:
        fcntl.flock(guard,fcntl.LOCK_EX|fcntl.LOCK_NB)
        cfg=protocol.load(folder)
        if cfg["name"] not in {"dev","ablation","fixed","independent"} or cfg["model"]!=client.model:
            raise ValueError("Only a matching, frozen research run can be collected")
        store=Store(folder)
        if not store.seal.exists():
            raise ValueError("Freeze first")
        memory=store.read()
        if cfg["seed"] and protocol.digest(store.path)!=cfg["seed_digest"]:
            raise ValueError("Frozen seed changed")
        recorded=RecordedClient(folder,client)
        count=0
        for phase,item in protocol.sequence(cfg):
            key=item["id"]
            file=folder/(key+".json")
            entry=json.loads(file.read_text()) if file.exists() else None
            if phase=="adapt":
                if not entry or not entry.get("done") or "decision" not in entry:
                    raise ValueError("Finish all adaptation reviews first")
                continue
            if store.read()!=memory or not store.seal.exists():
                raise ValueError("Memory changed")
            q=item["question"]
            docs=retrieve(q,cfg["excerpt"])
            original=dict(id=key,phase=phase,question=q,docs=docs,memory_before=memory)
            if entry is None:
                entry=dict(**original,answers={})
            if any(entry[k]!=v for k,v in original.items()):
                raise ValueError("Frozen inputs differ")
            for m in cfg["methods"]:
                if m not in entry["answers"]:
                    if entry.get("done"):
                        raise ValueError("Incomplete graded record")
                    entry["answers"][m]=generate(recorded,key,q,m,[] if m=="M1" else docs,
                                                 memory if m in ("M3","E4") else [])
                    atomic(file,entry)
                    count+=1
            if key==until:
                break
        return count
