"""Hybrid cue, BM25, task and document-space matching. No labels or answer access."""
from collections import Counter
from functools import lru_cache
from math import sqrt, log1p, fsum
import search
from preprocess import tokenize
from study.matching import matches
from study.skill_router import COMPARE

STOP = set("how what why who when where which wireshark compare difference differ versus".split())


def terms(s):
    return [x for x in tokenize(s) if x not in STOP]


@lru_cache(maxsize=256)
def embedding(text):
    # Explicit semantic analysis: each coordinate is one document in the course index.
    index = search.load_index()
    vec = Counter()
    for token in sorted(set(terms(text))):
        idf = index['idf'].get(token,0)
        for doc,tf in index['postings'].get(token,{}).items():
            vec[int(doc)] += idf * log1p(tf)
    norm = sqrt(fsum(v*v for v in vec.values())) or 1
    return {k:v/norm for k,v in vec.items()}


def cosine(a,b):
    left,right=embedding(a),embedding(b)
    return fsum(v*right.get(k,0) for k,v in left.items())


def rank(question,skill,bank):
    profiles=[' '.join([m['apply_when'],m['lesson'],*m['keywords']]) for m in bank]
    freq=[Counter(terms(p)) for p in profiles]
    avg=sum(sum(d.values()) for d in freq)/max(1,len(freq)) or 1
    qt=set(terms(question))
    trace=[]
    for m,p,d in zip(bank,profiles,freq):
        words=sorted(qt & set(terms(' '.join(m['keywords']))))
        deny=sorted(qt & set(terms(' '.join(m['avoid']))))
        hit=m['skill']=='both' or m['skill']==('comparison' if skill==COMPARE else 'answering')
        bm=0.
        for t in sorted(qt & d.keys()):
            n=sum(t in f for f in freq)
            bm+=log1p((len(bank)-n+0.5)/(n+0.5))*d[t]*2.2/(d[t]+1.2*(.25+.75*sum(d.values())/avg))
        sem=cosine(question,p)
        neg=cosine(question,m['avoid_when'])
        value=.32*min(len(words),2)/2+.32*bm/(bm+1)+.36*(sem-.5*neg)
        why='excluded' if deny else 'skill' if not hit else 'weak' if value<.20 or (not words and sem<.24) else 'eligible'
        trace.append(dict(id=m['id'],hits=words,avoid=deny,skill_ok=hit,bm25=round(bm,6),
                          semantic=round(sem,6),negative=round(neg,6),score=round(value,6),gate=why))
    return sorted(trace,key=lambda r:(-r['score'],r['id']))


def select(question,skill,bank,arm):
    if arm=='off' or not skill:
        return None,{'reason':'off' if arm=='off' else 'no_document'}
    if arm=='keyword':
        hits,row=matches(question,bank,'task')
        return row,dict(hits=hits)
    if arm!='hybrid':
        raise ValueError('Unknown selection')
    trace=rank(question,skill,bank)
    pool=[d for d in trace if d['gate']=='eligible']
    if not pool or (len(pool)>1 and pool[0]['score']-pool[1]['score']<.04):
        return None,dict(reason='ambiguous' if pool else 'no_match',scores=trace)
    return next(m for m in bank if m['id']==pool[0]['id']),dict(reason='selected',scores=trace)
