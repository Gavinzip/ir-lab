"""Learn a retrieval setting from observed episodes. Never receive target IDs at inference."""
import re
from functools import lru_cache
from itertools import pairwise
from urllib.parse import urlsplit
import search
from retrieval_trial.methods import retrieve,focus,fragment,rank
from .bank import coverage

POLICIES=('original','window','dual','section','section_window','section_dual')
SAFE={'wireshark.org','www.wireshark.org'}


@lru_cache(maxsize=1)
def sections():
    for_index=search.load_index()['docs']
    return [(i,set(focus(d['title'])),set(pairwise(focus(d['title']))))
            for i,d in enumerate(for_index) if urlsplit(d['url']).hostname in SAFE]


def targeted(q):
    primary=rank(q,'guard')
    words=focus(q)
    pairs=set(pairwise(words))
    def weight(row):
        _,terms,seq=row
        match=terms&set(words)
        return 4*len(pairs&seq)+sum(min(search.load_index()['idf'].get(t,0),6) for t in match)/max(2,len(terms))**.5
    related=[i for i,terms,seq in sorted(sections(),key=weight,reverse=True)
             if pairs&seq or len(terms&set(words))>=2]
    eligible={i for i,_,_ in sections()}
    return list(dict.fromkeys([i for i in primary[:2] if i in eligible]+related[:3]+
                [i for i in primary if i in eligible]+list(primary)))[:5]


@lru_cache(maxsize=1024)
def excerpts(q,policy):
    assert policy in POLICIES
    span=policy.split('_')[-1]
    if span not in ('window','dual'):
        span='adaptive'
    docs=([fragment(i,q,span).copy() for i in targeted(q)] if policy.startswith('section')
          else retrieve(q,'guard',span))
    for d in docs:
        if urlsplit(d['url']).hostname not in SAFE or d['id'] in {'D003','D023','D029','D080','D242'}:
            d.update(title='Withheld result',url='',excerpt='')
        else:
            d['excerpt']=re.sub(r'Gerald Combs|\S+@\S+|\+\d{6,}|(?:\d+\.){3}\d+','[redacted]',d['excerpt'])[:1500]
        assert len(d['excerpt'].split())<=150 and '@' not in d['excerpt']
    assert len(docs)==len({d['id'] for d in docs})==5
    return docs


def propose(history,previous):
    # Compare retrieval counterfactuals over the accumulated training split only.
    counts={p:sum(coverage(i,excerpts(i['question'],p))=='complete' for i in history) for p in POLICIES}
    return max((previous,*POLICIES),key=counts.get),counts
