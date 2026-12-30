"""One masking boundary for the baseline and both sentence policies."""
import re
from urllib.parse import urlsplit
from functools import lru_cache
from memory_v5.retrieval import excerpts as aligned,SAFE
from retrieval_trial.methods import retrieve

@lru_cache(maxsize=768)
def excerpts(q,policy):
    if policy not in ('original','sentences','titles'):
        raise ValueError(policy)
    docs=retrieve(q,'guard','adaptive') if policy=='original' else aligned(q,policy)
    out=[]
    for row in docs:
        d=row.copy()
        if urlsplit(d['url']).hostname not in SAFE or d['id'] in {'D003','D023','D029','D080','D242'}:
            d.update(title='Withheld result',url='',excerpt='')
        else:
            d['excerpt']=re.sub(r'Gerald Combs|\S+@\S+|\+\d{6,}|(?:\d+\.){3}\d+','…',d['excerpt']).replace('@','…')
        if '@' in d['excerpt'] or len(d['excerpt'])>1500 or len(d['excerpt'].split())>150:
            raise ValueError('Invalid evidence size')
        out.append(d)
    return out
