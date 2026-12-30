"""Independent retrieval experiment. Never reads evaluation labels or memory."""
from functools import lru_cache
from itertools import pairwise
import re
from urllib.parse import urlsplit

import search
from preprocess import tokenize
from qa.engine import validate, excerpt, SNAPSHOT

RANKS=('tfidf','rrf','facet','blend','title','hybrid','guard')
SPANS=('v1','window','dual','adaptive')
STOP={'how','who','when','where','what','which','why','compare','contrast','versus','difference','differ'}

@lru_cache(maxsize=512)
def hits(q,model):
    return tuple(h['doc_id'] for h in search.search(q,top_k=40,model=model)['results'])

def focus(q):
    return [t for t in tokenize(q) if t not in STOP]

def facets(q):
    # Short groups preceding clause boundaries retain UI terms buried by a long query.
    parts=re.split(r'\b(?:and|versus|vs|or|with|while|from)\b|[,;?]',q,flags=re.I)
    groups=[]
    for part in parts:
        terms=focus(part)
        if len(terms)>=2:
            key=' '.join(terms[-2:])
            if key not in groups:
                groups.append(key)
    return groups[:4] if len(groups)>=2 else []

def rank(q,method):
    base=hits(q,'tfidf')
    if method=='tfidf' or not base:
        return base[:5]
    if method not in RANKS:
        raise ValueError(method)
    lists=[base,hits(q,'bm25')]
    score={}
    for seq in lists:
        for i,k in enumerate(seq,1):
            score[k]=score.get(k,0)+1/(20+i)
    fused=sorted(score,key=lambda k:-score[k])
    if method=='rrf':
        return tuple(fused[:5])
    if method in ('title','hybrid','guard'):
        # Protect the leading three. Use adjacent terms in section titles,
        # then an exact clause-ending pair from the same candidate pool.
        db=search.load_index()['docs']
        wanted=set(pairwise(focus(q)))
        def support(i):
            title=focus(db[i]['title'])
            return len(wanted.intersection(pairwise(title)))
        def allowed(i):
            if method!='guard':
                return True
            first=' '.join(db[i]['text'].split()[:150])
            sections=re.findall(r'(?:^|\s)\d+(?:\.\d+)*\.\s',first)
            return (len(sections)<10 and
                    urlsplit(db[i]['url']).hostname==urlsplit(db[base[0]]['url']).hostname)
        titles=[i for i in fused if allowed(i) and support(i)>0]
        titles.sort(key=lambda i:-support(i))
        chosen=list(base[:3])
        for i in titles:
            if i not in chosen and len(chosen)<5:
                chosen.append(i)
        if method in ('hybrid','guard'):
            for part in facets(q):
                sub=hits(part,'tfidf')
                if not sub or sub[0] not in score or sub[0] in chosen or len(chosen)==5:
                    continue
                body=db[sub[0]]['text']
                if method=='guard':
                    body=' '.join(body.split()[:150])
                if allowed(sub[0]) and tuple(part.split()) in set(pairwise(focus(body))):
                    chosen.append(sub[0])
        return tuple(dict.fromkeys([*chosen,*base]))[:5]
    main=base if method=='facet' else fused
    result=list(main[:3])
    for part in facets(q):
        sub=hits(part,'tfidf')
        # Only promote an existing query candidate, never introduce an unrelated document.
        if sub and sub[0] in score and sub[0] not in result and len(result)<5:
            result.append(sub[0])
    return tuple(dict.fromkeys([*result,*main]))[:5]

@lru_cache(maxsize=32768)
def word(s):
    return tuple(focus(s))

def passage(text,q,method):
    if method=='v1':
        return excerpt(text,q)
    if method not in SPANS:
        raise ValueError(method)
    words=text.split()
    if len(words)<=150:
        return ' '.join(words)[:1500]
    terms=focus(q)
    keys=set(terms)
    pairs=set(pairwise(terms))
    idf=search.load_index()['idf']
    weight={k:1+min(4,idf.get(k,0)) for k in keys}
    weight.update({p:4.0 for p in pairs})
    # Score each distinct match once. Leave room for a definition that follows a label.
    marks=[]
    prev=None
    for i,w in enumerate(words):
        for t in word(w):
            if t in keys:
                marks.append((i,t))
                if (prev,t) in pairs:
                    marks.append((i,(prev,t)))
            prev=t
    def best(width,occupied=None,covered=()):
        last=len(words)-width
        starts={0,last,*range(0,last+1,10)}
        if occupied:
            a,b=occupied
            starts.update({a-width,b})
        options=[]
        for start in sorted(starts):
            end=start+width
            if start<0 or start>last or (occupied and start<b and end>a):
                continue
            scores={}
            for i,key in marks:
                if start<=i<end:
                    margin=min(1,(end-i)/23,(i-start+8)/12)
                    value=weight[key]*(0.10 if key in covered else 1)*(0.45+0.55*margin)
                    scores[key]=max(scores.get(key,0),value)
            boundary=not start or words[start-1].endswith(('.','!','?'))
            options.append((round(sum(scores.values()),6),boundary,-start,scores))
        if not options:
            return None
        score,_,neg,scores=max(options)
        return score,(-neg,-neg+width),scores
    single=best(150)
    spans=[single[1]]
    if method!='window':
        first=best(74)
        second=best(75,first[1],first[2])
        if second and (method=='dual' or first[0]+second[0]>single[0]*1.10):
            spans=sorted([first[1],second[1]])
    return ' … '.join(' '.join(words[a:b]) for a,b in spans)[:1500]

@lru_cache(maxsize=2560)
def fragment(idx,q,span):
    src=search.load_index()['docs'][idx]
    part=passage(src['text'],q,span)
    assert len(part)<=1500 and len(part.split())<=150
    return dict(id=f'D{idx:03d}',url=src['url'],title=src['title'],excerpt=part)

def retrieve(q,ranking,span):
    validate(q)
    db=search.load_index()
    if db['collection_sha256']!=SNAPSHOT or db['N']!=980:
        raise RuntimeError('Index changed')
    return [fragment(i,q,span).copy() for i in rank(q,ranking)]
