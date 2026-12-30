"""Instance-based retrieval. Only question features and earlier, paired outcomes enter predict."""
import re,math
from functools import lru_cache
from memory_v5.retrieval import cues,weight
from memory_v3.trial import digest
from memory_v5.bank import STEPS
from .bank import DIR,load
from .evidence import excerpts
ARMS={'A':'original','B':'sentences','C':'titles'}
@lru_cache(maxsize=400)
def signature(q):
    tokens=cues(q)
    mass=max(1,sum(map(weight,tokens)))
    docs,recall=[],[]
    for policy in ARMS.values():
        passages=excerpts(q,policy)
        docs.append([d['id'] for d in passages if d['excerpt']])
        present=set().union(*(cues(d['excerpt']) for d in passages))
        recall.append(round(sum(map(weight,present&tokens))/mass,5))
    return dict(words=sorted(t for t in tokens if isinstance(t,str)),
                multi=bool(re.search(r'\b(both|compare|versus|while|and|differ)\b',q,re.I)),
                size=min(1,len(q.split())/28),docs=sorted(set(sum(docs,[]))),recall=recall,
                overlap=len(set(docs[0])&set(docs[2]))/5)

def similarity(x,y):
    def shared(a,b):
        return len(set(a)&set(b))/max(1,len(set(a)|set(b)))
    drift=sum(abs(a-b) for a,b in zip(x['recall'],y['recall']))/3
    return round(.32*shared(x['words'],y['words'])+.24*shared(x['docs'],y['docs'])+
        .13*(x['multi']==y['multi'])+.09*(1-abs(x['size']-y['size']))+
        .12*(1-drift)+.10*(1-abs(x['overlap']-y['overlap'])),6)

def decide(x,bank):
    nearest=sorted(((similarity(x,r['features']),r) for r in bank),key=lambda t:(-t[0],t[1]['id']))[:9]
    weights=[s**4 for s,_ in nearest]
    scores={a:round((0.2+sum(w*r['outcome'][a] for w,(_,r) in zip(weights,nearest)))/(.4+sum(weights)),6) for a in ARMS}
    # Prefer the previous strong static baseline when feedback ties, original at cold start.
    best=max('CBA',key=scores.get) if nearest else 'A'
    return dict(arm=best,policy=ARMS[best],scores=scores,
        neighbors=[dict(id=r['id'],similarity=s,outcome=r['outcome']) for s,r in nearest])

def predict(q,bank):
    return decide(signature(q),bank)

def snapshot(n):
    if n not in STEPS:raise ValueError(n)
    state=load(DIR/'checkpoints.json')[str(n)]
    assert len(state)==n
    if n:assert digest(state)==load(DIR/f'stage{n}.json')['signature']
    return state
