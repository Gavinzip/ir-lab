"""Locked two-arm transfer study. All prompts come from the same verified C bank."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import csv
import json
import re
import sys
from pathlib import Path
from . import hard as h
from .score import blind_id
from study.provider import PRICES, MAX_OUT, OpenAI
from study.journal import RecordedClient,request_hash

DIR=h.DIR.parent/'memory_cost'
MODELS={x.split('-')[-1]:x for x in PRICES}
ARMS=('off','hybrid')
load=h.load


def plan(create=False):
    if not __debug__:
        raise RuntimeError('Use ordinary Python')
    if create and ((DIR/'locked.json').exists() or (DIR/'runs').exists()):
        raise ValueError('Study already locked')
    original={p['key']:p for p in h.plan()}
    assert list(MODELS)==['luna','terra','sol','astra']
    output={}
    for family,model in MODELS.items():
        seq=[]
        for t in (1,2):
            for i,item in enumerate(h.cases()):
                q=item['id']
                arms=ARMS if (t+i)%2 else ARMS[::-1]
                for arm in arms:
                    key=f'{q}_{t}_{arm}'
                    p=original[key]
                    req=request_hash(model,p['system'],p['user'])
                    seq.append(dict(p,model=model,family=family,request=req,key=family+'_'+key))
                a,b=seq[-2:]
                assert a['system']==b['system'] and a['docs']==b['docs'] and a['skill']==b['skill']
                u,v=[json.loads(r['user']) for r in (a,b)]
                assert {k:u[k] for k in u if k!='lesson'}=={k:v[k] for k in v if k!='lesson'}
                assert (a['request']==b['request'])==(q=='C12')
        output[family]=seq
    paths=[Path(__file__),DIR/'PLAN.md',h.DIR/'locked.json',h.DIR/'evidence.json',
           h.v3.DIR/'summary.json',h.BASE/'code/study/provider.py',h.BASE/'code/study/journal.py']
    record=dict(models=MODELS,prices={k:list(p) for k,p in PRICES.items()},max_output=MAX_OUT,
        files={p.relative_to(h.BASE).as_posix():sha256(p.read_bytes()).hexdigest() for p in paths},
        inputs=[{k:r[k] for k in ('key','model','request','memory','skill')} for seq in output.values() for r in seq])
    assert len({r['key'] for r in record['inputs']})==192
    h.v3.save_once(DIR/'locked.json',record,create)
    return output


def read(p):
    folder=DIR/'runs'/p['family']/'calls'
    j=load(folder/(p['key']+'-M3.json'))
    r=j['result']
    assert r['finished'] and j['request']==r['request']==p['request']
    assert r['model']==load(folder/'resolved-model.json')['model']
    assert re.fullmatch(re.escape(p['model'])+r'(?:-\d{4}-\d\d-\d\d)?',r['model'])
    assert r['attempts'][-1]['status']=='ok' and all(a['held']==0 and a['label']=='memory_cost' for a in r['attempts'])
    a,b,c=PRICES[p['model']]
    u=r['usage']
    assert u['input']+u['output']==u['total']
    assert r['nanousd']==(u['input']-u['cached'])*a+u['cached']*b+u['output']*c
    status,refs=h.validate_answer(r['text'],p['docs'],'M3')
    return dict(**p,status=status,refs=refs,result=r)


def audit():
    rows=[read(p) for seq in plan().values() for p in seq]
    events=[e for r in rows for e in r['result']['attempts']]
    assert len({e['id'] for e in events})==len(events)
    assert len({blind_id(r) for r in rows})==len(rows)==192
    return rows


def run_batch(client,seq):
    for n,p in enumerate(seq,1):
        client.complete(p['system'],p['user'],p['key'],'M3')
        read(p)
        if n%8==0 or n==len(seq):
            print(p['family'],n,flush=True)


def execute(key):
    seqs=plan()
    clients={}
    for name,model in MODELS.items():
        provider=OpenAI.project(model,'memory_cost',key)
        result=provider.access()
        print(name,result,flush=True)
        if result['listed']:
            (DIR/"runs"/name).mkdir(parents=True,exist_ok=True)
            clients[name]=RecordedClient(DIR/'runs'/name,provider)
    if not clients:
        raise ValueError('No models authorized')
    with ThreadPoolExecutor(max_workers=4) as pool:
        for sl in (slice(0,2),slice(2,None)):
            tasks=[pool.submit(run_batch,c,seqs[n][sl]) for n,c in clients.items()]
            for task in tasks:
                task.result()
            print('Verified batch',sl.stop,flush=True)
    if len(clients)==4:
        audit()


if __name__=='__main__':
    if sys.argv[1:]==['--sheet']:
        h.sheet(audit())
    else:
        plan(sys.argv[1:]==['--lock'])
        print('COST_INPUTS_VERIFIED')
