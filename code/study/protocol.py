"""Lock settings and sources before recording the first answer."""
import hashlib
import json
from pathlib import Path
from .dataset import ROOT,questions
from .provider import PRICES,MAX_OUT

BASE=ROOT.parent
CONFIG={
    "pilot":(["dev"],["M1","M2","M3"],4),
    "dev":(["dev"],["M1","M2","M3"],4),
    "ablation":(["dev"],["E1","E2","E3","E4"],4),
    "fixed":(["dev"],["M3"],0),
    "independent":(["independent"],["M1","M2","M3"],0),
    "official":(["adapt","held"],["M1","M2","M3"],4),
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest(name,model,seed=None):
    if model not in PRICES:
        raise ValueError("Use approved GPT")
    splits,methods,n=CONFIG[name]
    if (name in ("fixed","independent")) != bool(seed):
        raise ValueError("Frozen development memory required only for fixed or independent runs")
    paths=[*sorted((BASE/"code"/"study").rglob("*.py")),
           *sorted((BASE/"code"/"study").rglob("*.md")),
           *(BASE/p for p in ("code/search.py","code/preprocess.py","code/qa/engine.py",
                               "data/index-v8.1.json.gz","data/pages.json","study/SCORING.md","study/PLAN.md"))]
    locks=json.loads((ROOT/"records"/"splits.json").read_text())
    if not locks["official_source_requirement"]:
        raise ValueError("Source requirement")
    for split in splits:
        p=ROOT/"data"/(split+".tsv")
        if digest(p)!=locks["splits"][split]["sha256"]:
            raise ValueError("Changed data")
        paths.append(p)
    return dict(name=name,model=model,effort="low",max_output_tokens=MAX_OUT,methods=methods,
                adapt=n,splits=splits,seed=seed,excerpt="v1",rates=PRICES[model],
                files={str(p.relative_to(BASE)):digest(p) for p in paths})


def load(folder):
    p=folder/"protocol.json"
    if digest(p)!=(folder/"protocol.sha256").read_text().strip():
        raise ValueError("Run settings changed")
    cfg=json.loads(p.read_text())
    for name,sha in cfg["files"].items():
        if digest(BASE/name)!=sha:
            raise ValueError("Protocol changed: "+name)
    return cfg


def sequence(cfg):
    position=0
    for split in cfg["splits"]:
        for index,item in enumerate(questions(split)):
            if cfg["name"]=="fixed" and index<4:
                continue
            if cfg["name"]=="pilot" and index>=4:
                break
            phase="adapt" if position<cfg["adapt"] else ("held" if cfg["adapt"] else split)
            yield phase,item
            position+=1
