"""Development-only diagnostic. Oracle locations never enter a generation request."""
import argparse
import json
import re
from collections import Counter,defaultdict
from .dataset import ROOT,questions
from .evidence import retrieve
from .coverage import measure
from .protocol import digest
from preprocess import tokenize
import search


def witness(text,phrases):
    """First whole-word start fitting all targets after the same length caps."""
    if not phrases:
        raise ValueError("No reference phrases")
    terms=[p.casefold() for p in phrases]
    words=text.split()
    for i in range(len(words)):
        span=" ".join(words[i:i+150])[:1500].casefold()
        if all(t in span for t in terms):
            return i
    return None


def aligned(text,query):
    # Match the original scoring, move each stride back to a sentence boundary if close.
    words=text.split()
    starts={0,max(0,len(words)-150)}
    for i in range(40,len(words)-149,40):
        starts.add(next((j for j in range(i,i-40,-1) if re.search(r'[.!?]["”)]?$',words[j-1])),i))
    terms=set(tokenize(query))
    candidates=(" ".join(words[j:j+150]) for j in sorted(starts))
    return max(candidates,key=lambda t:len(terms.intersection(tokenize(t))))[:1500]


def inspect(items):
    corpus=search.load_index()["docs"]
    results={}
    counts=Counter()
    kinds=defaultdict(Counter)
    original=measure(items,["v1"])
    candidates=Counter()
    gains,losses=[],[]
    for q in items:
        key=q["id"]
        docs=retrieve(q["question"],"v1")
        assert original["items"][key]["ids"]==[d["id"] for d in docs]
        raw={d["id"]:corpus[int(d["id"][1:])]["text"] for d in docs}
        visible={d["id"]:d["excerpt"] for d in docs}
        alternate={k:aligned(v,q["question"]) for k,v in raw.items()}
        assert all(len(v)<=1500 and len(v.split())<=150 for v in alternate.values())
        candidates["words"]+=sum(len(v.split()) for v in alternate.values())
        groups=defaultdict(list)
        for doc,phrase in q["anchors"]:
            groups[doc].append(phrase)
        absent=[]
        over=[]
        omitted={}
        for doc,phrases in groups.items():
            if doc not in raw:
                absent.append(doc)
                continue
            missed=[p for p in phrases if p.casefold() not in visible[doc].casefold()]
            if missed:
                position=witness(raw[doc],phrases)
                if position is None:
                    over.append(doc)
                omitted[doc]=dict(missing=missed,first_possible_start=position)
        status=("unanswerable" if not groups else "absent" if absent else "budget" if over
                else "window" if omitted else "covered")
        baseline=status=="covered"
        assert baseline==(original["items"][key]["v1"]==[])
        hit=bool(groups) and all(p.casefold() in alternate.get(doc,"").casefold() for doc,p in q["anchors"])
        if hit and not baseline:
            gains.append(key)
        if baseline and not hit:
            losses.append(key)
        candidates["covered"]+=int(hit)
        counts[status]+=1
        kinds[q["kind"]][status]+=1
        results[key]=dict(status=status,absent=absent,over_budget=over,omitted=omitted,
                          aligned=hit if groups else None)
    return dict(counts=counts,by_kind=kinds,ceiling=counts["covered"]+counts["window"],
                original=original["summary"]["v1"],aligned=dict(**candidates,gains=gains,losses=losses),items=results)


def evaluate(pilot=False):
    if not __debug__:
        raise ValueError("Checks required")
    expected=json.loads((ROOT/"records"/"splits.json").read_text())["splits"]["dev"]["sha256"]
    if digest(ROOT/"data"/"dev.tsv")!=expected:
        raise ValueError("Changed development split")
    items=questions("dev")
    if pilot:
        items=[q for q in items if q["id"] in {"B01","B02","B03","B38"}]
    return inspect(items)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--pilot",action="store_true")
    print(json.dumps(evaluate(parser.parse_args().pilot),ensure_ascii=False,indent=2))
