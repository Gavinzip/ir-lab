"""Separate study with locked training, independent human-readable gate and exact replay."""
import csv
from hashlib import sha256
from itertools import permutations
import json
import re
import sys
import time
from urllib.parse import urlsplit
from pathlib import Path
from study.provider import OpenAI,PRICES
from study.memory import atomic
from study.agent import assemble,validate_answer
from study.journal import request_hash, RecordedClient
from retrieval_trial.run import manifest, DIR as V28, BASE
from retrieval_trial.methods import retrieve
from .learn import DIR, MODEL, GROUPS, TRAIN, episodes, history, load, accept, reflect
from .selectors import select

ARMS=('off','keyword','hybrid')
APPROVAL=DIR/'approved.json'
FROZEN=DIR/'frozen.json'


def digest(obj):
    return sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False).encode()).hexdigest()


def cases():
    with (DIR/'cases.tsv').open() as f:
        return list(csv.DictReader(f,delimiter='\t'))


def save_once(path,obj,create):
    if create and not path.exists():
        atomic(path,obj)
    if load(path)!=obj:
        raise ValueError('Frozen artifact mismatch: '+path.name)


def evidence(text):
    # Preserve ranks. Do not send external contact information, data or instructions.
    docs=retrieve(text,'guard','adaptive')
    for d in docs:
        if urlsplit(d['url']).hostname not in {'www.wireshark.org','wireshark.org'}:
            d.update(title='Withheld external result',url='',excerpt='')
    return docs


def preflight(create=False):
    if not __debug__:
        raise RuntimeError('Do not use optimized mode')
    for line in (DIR/'questions.sha256').read_text().splitlines():
        h,f=line.split()
        assert sha256((BASE/f).read_bytes()).hexdigest()==h
    assert manifest()==load(V28/'locked.json')
    rows=cases()
    assert [r['id'] for r in rows]==[f'T{i:02d}' for i in range(1,13)]
    assert sum(r['answer']=='拒答' for r in rows)==2
    assert not set(r['id'] for r in rows).intersection(TRAIN)
    data=episodes()
    sources={r['id']:evidence(r['question']) for r in rows}
    for docs in sources.values():
        assert len({d['id'] for d in docs})==len(docs)==5
        assert all(len(d['excerpt'].split())<=150 and len(d['excerpt'])<=1500
                   and ((not d['url'] and not d['excerpt']) or d['url'].startswith(('https://','http://')))
                   and not re.search(r'\S+@|\+\d{6}',d['excerpt']) for d in docs)
    scripts=[Path(__file__).with_name(k+'.py') for k in ('learn','selectors','trial','score')]
    paths=[*scripts,DIR/'questions.sha256',V28/'locked.json',*(history(k) for k in TRAIN)]
    info={'files':{p.relative_to(BASE).as_posix():sha256(p.read_bytes()).hexdigest() for p in paths},
          'model':MODEL,'episodes':digest(data),'evidence':digest(sources),
          'training':{k:request_hash(MODEL,*reflect(k,data)) for k in GROUPS}}
    if create and (DIR/'calls').exists():
        raise ValueError('Cannot lock after generation')
    for f,o in [('episodes',data),('evidence',sources),('locked',info)]:
        save_once(DIR/(f+'.json'),o,create)
    return data,sources


def recorded(name,mode,system,user):
    j=load(DIR/'calls'/f'{name}-{mode}.json')
    r=j['result']
    assert j['request']==r['request']==request_hash(MODEL,system,user)
    assert r['model']==MODEL and r['finished'] and r['attempts'][-1]['status']=='ok'
    assert not any(a['held'] for a in r['attempts'])
    u=r['usage']
    x,y,z=PRICES[MODEL]
    assert u['input']+u['output']==u['total'] and r['nanousd']==(u['input']-u['cached'])*x+u['cached']*y+u['output']*z
    return r


def induce(data,client=None):
    candidates=[]
    reasons={}
    receipts=[]
    for group in GROUPS:
        args=reflect(group,data)
        if client:
            client.complete(*args,group,'update')
        r=recorded(group,'update',*args)
        receipts.append(r)
        row,why=accept(group,r['text'],candidates,data)
        reasons[group]=why
        if row:
            candidates.append(row)
    obj=dict(candidates=candidates,decisions=reasons)
    save_once(DIR/'proposals.json',obj,client is not None)
    return obj,receipts


def review(obj):
    decision=load(APPROVAL)
    pool={m['id']:m for m in obj['candidates']}
    ids=decision['accept']
    assert decision['digest']==digest(obj) and len(set(ids))==len(ids)<=3 and set(ids)<=pool.keys()
    assert decision['reviewer'] and decision['note']
    if not ids:
        raise ValueError('No approved lessons, no paired experiment')
    return [m for m in obj['candidates'] if m['id'] in ids]


def schedule(bank,sources):
    orders=list(permutations(ARMS))
    for turn in (1,2):
        for i,item in enumerate(cases()):
            q=item['id']
            docs=sources[q]
            text=item['question']
            system,prompt,info=assemble(q,text,'M2',docs)
            order=orders[i%6]
            for arm in (order if turn==1 else order[::-1]):
                row,trace=select(text,info['skill'],bank,arm)
                user=json.loads(prompt)
                if row:
                    user['lesson']=row['lesson']
                raw=json.dumps(user,ensure_ascii=False,separators=(',',':'))
                key=f'{q}_{turn}_{arm}'
                yield dict(key=key,arm=arm,q=q,turn=turn,docs=docs,skill=info['skill'],system=system,user=raw,
                           request=request_hash(MODEL,system,raw),memory=row['id'] if row else None,trace=trace)


def freeze(obj,sources,create=False):
    bank=review(obj)
    plan=list(schedule(bank,sources))
    assert len(plan)==len({p['key'] for p in plan})==72
    record=dict(bank=bank,approval=digest(load(APPROVAL)),inputs=[
        {k:p[k] for k in ('key','request','skill','trace','memory')} for p in plan])
    save_once(FROZEN,record,create)
    return plan


def read_answer(item):
    result=recorded(item['key'],'M3',item['system'],item['user'])
    status,refs=validate_answer(result['text'],item['docs'],'M3')
    return dict(**item,result=result,status=status,refs=refs)


def audit():
    data,sources=preflight()
    obj,receipts=induce(data)
    rows=[read_answer(p) for p in freeze(obj,sources)]
    events=[e for r in receipts+[p['result'] for p in rows] for e in r['attempts']]
    assert len(events)==len({e['id'] for e in events})
    return rows,receipts


def execute(key=None):
    data,sources=preflight()
    client=RecordedClient(DIR,OpenAI.project(MODEL,'memory_v3',key))
    obj,_=induce(data,client)
    print('Review required',obj['decisions'],flush=True)
    for _ in range(600):
        if APPROVAL.exists():
            break
        time.sleep(1)
    else:
        raise RuntimeError('Review pending')
    plan=freeze(obj,sources,True)
    for i,item in enumerate(plan,1):
        client.complete(item['system'],item['user'],item['key'],'M3')
        read_answer(item)
        print(i,item['key'],item['memory'],flush=True)
        if i==3:
            print('Pilot verified',flush=True)
    audit()


if __name__=='__main__':
    if sys.argv[1:]==['--run']:
        execute()
    else:
        preflight(sys.argv[1:]==['--lock'])
        print('V3 inputs verified')
