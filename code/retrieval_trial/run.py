"""Fresh, counterbalanced 2 by 2 trial. Only --run can call the provider."""
from functools import lru_cache
from hashlib import sha256
import re
import sys
from pathlib import Path

from paired.experiment import BASE, ROOT, MODEL, cases, prepare, load, manifest as prior
from study.agent import validate_answer
from study.journal import RecordedClient, request_hash
from study.memory import atomic
from study.provider import OpenAI, PRICES
from .methods import retrieve

DIR=ROOT/'retrieval_trial'
ARMS={'base':('tfidf','v1'),'rank':('guard','v1'),
      'span':('tfidf','adaptive'),'both':('guard','adaptive')}
ORDERS=((0,1,3,2),(1,2,0,3),(2,3,1,0),(3,0,2,1))


def manifest():
    checked=prior()
    assert checked==load(ROOT/'paired/locked.json')
    sources=[DIR/'PLAN.md',DIR/'dev.json',DIR/'evidence.json',ROOT/'data/dev.tsv',
             ROOT/'data/independent.tsv',Path(__file__),Path(__file__).with_name('methods.py'),
             Path(__file__).with_name('screen.py'),BASE/'code/weighting.py',BASE/'code/ranking.py']
    return {**checked,**{p.resolve().relative_to(BASE.resolve()).as_posix():sha256(p.read_bytes()).hexdigest() for p in sources}}


@lru_cache(maxsize=1)
def sources():
    out={}
    for r in cases():
        row=out[r['id']]={}
        for arm,methods in ARMS.items():
            docs=retrieve(r['question'],*methods)
            assert len({d['id'] for d in docs})==len(docs)==5
            assert all(d['url'].startswith(('https://','http://')) and
                       not re.search(r'\S+@|\+\d{6}',d['excerpt']) for d in docs)
            row[arm]=docs
    return out


def schedule():
    for turn in [1,2]:
        for pos,r in enumerate(cases()):
            q=r['id']
            order=ORDERS[pos%4]
            for i in order if turn==1 else reversed(order):
                arm=list(ARMS)[i]
                docs=sources()[q][arm]
                system,user,info=prepare(r,docs,'context')
                if arm=='base':
                    previous=load(ROOT/'paired/calls'/f'{q}_{turn}_context-M3.json')
                    assert previous['request']==request_hash(MODEL,system,user)
                yield f'{q}_{turn}_{arm}',docs,system,user,info


def verify():
    assert __debug__ and manifest()==load(DIR/'locked.json')
    assert sources()==load(DIR/'evidence.json')


def audit(partial=False):
    verify()
    rows=[]
    for key,docs,system,user,info in schedule():
        path=DIR/'calls'/(key+'-M3.json')
        if partial and not path.exists():
            continue
        log=load(path)
        r=log['result']
        assert r['request']==log['request']==request_hash(MODEL,system,user)
        assert r['model']==MODEL and r['finished'] and r['attempts'][-1]['status']=='ok'
        assert not any(a['held'] for a in r['attempts'])
        x,y,z=PRICES[MODEL]
        u=r['usage']
        assert u['input']+u['output']==u['total']
        assert (u['input']-u['cached'])*x+u['cached']*y+u['output']*z==r['nanousd']
        status,refs=validate_answer(r['text'],docs,'M3')
        rows.append(dict(key=key,status=status,refs=refs,docs=docs,info=info,**r))
    return rows


if __name__=='__main__':
    assert __debug__
    if sys.argv[1:]==['--lock']:
        assert not (DIR/'locked.json').exists() and not (DIR/'calls').exists()
        assert len(list(schedule()))==96
        atomic(DIR/'evidence.json',sources())
        atomic(DIR/'locked.json',manifest())
    verify()
    if sys.argv[1:]==['--run']:
        client=RecordedClient(DIR,OpenAI.project(MODEL,'retrieval_trial'))
        for n,(key,_,system,user,info) in enumerate(schedule(),1):
            result=client.complete(system,user,key,'M3')
            print(n,key,result['usage']['total'],flush=True)
            if n==4:
                assert len(audit(True))>=4
                print('Pilot passed',flush=True)
        assert len(audit())==96
    else:
        print('Frozen input checks passed',len(list(schedule())))
