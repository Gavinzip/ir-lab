"""Read approved results only; no question from a future experiment is displayed."""
import json
from functools import lru_cache
from hashlib import sha256
from study.dataset import ROOT
from study.protocol import load
from study.metrics import audit
from study.memory import Store


LABELS={"official":("正式實驗",8),"dev":("開發",40),"fixed":("共用策略",36),
        "ablation":("消融",40),"independent":("獨立評估",24)}


def experiment_overview():
    # Hash the frozen inputs once per request across all batches. The cached
    # object is a rendered overview's data, never a stored research result.
    inputs = set((ROOT/"runs").rglob("*.json")) | set((ROOT/"runs").rglob("*.sha256"))
    for path in (ROOT/"runs").glob("*/protocol.json"):
        try:
            for name in json.loads(path.read_text())["files"]:
                source = (ROOT.parent/name).resolve()
                if not source.is_relative_to(ROOT.parent):
                    raise ValueError("Invalid protocol source")
                inputs.add(source)
        except (OSError, ValueError, TypeError, KeyError):
            return _read_batches()
    try:
        key = tuple((p,sha256(p.read_bytes()).digest()) for p in sorted(inputs))
    except OSError:
        return _read_batches()
    return _audited_batches(key)


@lru_cache(maxsize=1)
def _audited_batches(key):
    return _read_batches()


def _read_batches():
    groups={k:[] for k in LABELS}
    for path in sorted((ROOT/"runs").glob("*/protocol.json")):
        folder=path.parent
        try:
            cfg=load(folder)
            group=cfg["name"]
            if group not in LABELS:
                continue
            title,n=LABELS[group]
            done=sum(json.loads(p.read_text()).get("done",False)
                     for p in folder.glob("[A-Z][0-9][0-9].json"))
            fees=attempts=failures=0
            for file in (folder/"calls").glob("*-*.json"):
                journal=json.loads(file.read_text())
                for item in journal.get("result",journal).get("attempts",[]):
                    fees+=item["nanousd"]
                    attempts+=1
                    failures+=item["status"]!="ok"
            summary=None
            if done==n:
                if not __debug__:
                    raise ValueError("Assertions required")
                summary,_=audit(folder)
            groups[group].append(dict(model=cfg["model"],done=done,total=n,summary=summary,
                attempts=attempts,failures=failures,usd=fees/1e9,lessons=Store(folder).read()))
        except (OSError,ValueError,KeyError,AssertionError,TypeError):
            group=folder.name.split("-")[0]
            if group in groups:
                groups[group].append(dict(model=folder.name,error=True))
    return [(LABELS[k][0],runs) for k,runs in groups.items() if runs]
