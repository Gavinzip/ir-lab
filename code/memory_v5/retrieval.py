"""Sentence-aligned passages, alternate title-aware ranking and training-only selection."""
import re
from functools import lru_cache
from itertools import pairwise
from urllib.parse import urlsplit
import search
from qa.engine import validate
from retrieval_trial.methods import focus,rank
from memory_v4.retrieval import excerpts as legacy,SAFE
from .bank import FAMILIES,family,coverage

OPTIONS=('original','sentences','titles')
def terms(t):
    return tuple(re.findall(r"[a-z0-9]+",t.casefold()))
def grams(seq):
    return set(seq)|set(pairwise(seq))|set(zip(seq,seq[1:],seq[2:]))
def cues(q):
    generic=set('a as by and or the do does on in is how are an to what wireshark menu if compare for of it i with its that at which give both from when each can my would function tasks select rather than command'.split())
    return {g for g in grams(terms(q)) if (any(w not in generic for w in g) and g[-1] not in generic and g[0] not in generic if isinstance(g,tuple) else g not in generic)}

@lru_cache(maxsize=512)
def units(idx):
    text=' '.join(search.load_index()['docs'][idx]['text'].split())
    # In exported tables a heading usually immediately precedes its definition.
    # Keep abbreviations and the rest of the clause intact.
    rows=re.split(r'(?<!e\.g\.)(?<!i\.e\.)(?<!No\.)(?<=[.!?]) +(?=[A-Z“(0-9])',text)
    return [(s,grams(terms(s)),len(s.split())) for s in rows]

def weight(t):
    return (7 if len(t)==3 else 3) if isinstance(t,tuple) else 1

def passage(idx,q):
    query=cues(q)
    rows=units(idx)
    scores=[sum(weight(t) for t in query&g) for _,g,_ in rows]
    selected=set()
    covered=set()
    def render(picks):
        return ''.join(('' if j==0 else ' ' if i-1 in picks else ' … ')+rows[i][0] for j,i in enumerate(sorted(picks)))
    while True:
        options=[]
        for i,(s,g,size) in enumerate(rows):
            if i in selected or size>150 or len(s)>1500:continue
            extra=sum(weight(t) for t in query&g-covered)
            previous=scores[i-1] if i and i-1 in selected else 0
            merit=(extra+0.12*scores[i]+0.46*previous)/(20+size)**0.45
            if merit>0:options.append((-merit,i))
        for _,i in sorted(options):
            test=render(selected|{i})
            if len(test)<=1500 and len(test.split())<=150:
                selected.add(i)
                covered.update(rows[i][1])
                break
        else:
            break
    return render(selected)

@lru_cache(maxsize=1)
def directory():
    rows=[]
    for i,d in enumerate(search.load_index()['docs']):
        if urlsplit(d['url']).hostname in SAFE and i not in {3,23,29,80,242}:
            rows.append((i,grams(terms(d['title'])),grams(terms(d['text']))))
    return rows

def titled(q):
    keys=cues(q)
    ids=list(rank(q,'guard'))
    headings=set(re.findall(r'([a-z]+) (?:→|menu\b)',q.lower()))
    def score(row):
        i,title,body=row
        return 28*len(headings&title)+sum(weight(t) for t in keys&body)+sum(5*weight(t) for t in keys&title)
    top=[i for i,_,_ in sorted(directory(),key=score,reverse=True)]
    return list(dict.fromkeys(ids[:2]+top+ids))[:5]

@lru_cache(maxsize=1024)
def excerpts(q,policy):
    validate(q)
    if policy in ('original','dual','window'):return legacy(q,policy)
    assert policy in OPTIONS
    indices=titled(q) if policy=='titles' else rank(q,'guard')
    db=search.load_index()['docs']
    safe={i for i,_,_ in directory()}
    docs=[]
    for i in indices:
        d=db[i]
        t=passage(i,q) if i in safe else ''
        t=re.sub(r'Gerald Combs|\S+@\S+|\+\d{6,}|(?:\d+\.){3}\d+','…',t).replace('@','…')
        if len(t)>1500 or len(t.split())>150 or '@' in t or (t and urlsplit(d['url']).hostname not in SAFE):
            raise ValueError(i)
        docs.append(dict(id=f'D{i:03d}',title=d['title'] if t else 'Withheld result',url=d['url'] if t else '',excerpt=t))
    assert len(docs)==len(set(d['id'] for d in docs))==5
    return docs

def evidence_policy(history,old):
    new,trace={},{}
    for f in FAMILIES:
        seen=[r for r in history if r['anchors'] and family(r['question'])==f]
        scores={k:sum(coverage(r,excerpts(r['question'],k))=='complete' for r in seen) for k in OPTIONS}
        best=max((old[f],*OPTIONS),key=scores.get)
        new[f]=best if len(seen)>=3 else old[f]
        trace[f]=dict(n=len(seen),coverage=scores)
    return new,trace
