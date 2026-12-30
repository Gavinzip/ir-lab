"""Locked, counterbalanced experiment. No HTTP except explicit --run."""
import csv, json, itertools, re, sys
from hashlib import sha256
from pathlib import Path
from study.agent import assemble, validate_answer
from study.dataset import ROOT
from study.evidence import retrieve
from study.journal import RecordedClient, request_hash
from study.memory import atomic
from study.provider import OpenAI, PRICES
from .selector import choose, classify

DIR=ROOT/'paired'
MODEL='gpt-6.3-astra'
POLICIES=('off','legacy','context')
BASE=ROOT.parent

def load(p):
    return json.loads(p.read_text())

def library():
    return [load(ROOT/'runs/official/memory.json')[0],
            load(BASE/'release-review/live-gpt/learn.json')['memory'][0]]

def cases():
    with (DIR/'cases.tsv').open() as f:
        return list(csv.DictReader(f,delimiter='\t'))

def prepare(row,docs,policy):
    q=row['question']
    system,payload,info=assemble(row['id'],q,'M2',docs)
    lesson,signals=choose(q,library(),policy) if docs else (None,[])
    obj=json.loads(payload)
    if lesson:
        obj['lesson']=lesson['lesson']
    raw=json.dumps(obj,ensure_ascii=False,separators=(',',':'))
    if policy=='legacy':
        assert raw==assemble(row['id'],q,'M3',docs,library())[1]
    return system,raw,dict(skill=info['skill'],signals=signals,source=lesson['source'] if lesson else None,
                          kind=classify(lesson) if lesson else 'none')

def manifest():
    paths=[DIR/'PLAN.md',DIR/'cases.tsv',ROOT/'runs/official/memory.json',
           BASE/'release-review/live-gpt/learn.json',BASE/'data/index-v8.1.json.gz',
           BASE/'code/qa/engine.py',BASE/'code/search.py',BASE/'code/preprocess.py',
           *[BASE/('code/study/'+k) for k in ('agent.py','context.md','skill_router.py','matching.py','evidence.py','provider.py','journal.py')],
           *sorted((BASE/'code/study/skills').glob('*/SKILL.md')),Path(__file__),Path(__file__).with_name('selector.py')]
    return {str(p.resolve().relative_to(BASE.resolve())):sha256(p.read_bytes()).hexdigest() for p in paths}

def schedule():
    for repeat in (1,2):
        for i,row in enumerate(cases()):
            docs=retrieve(row['question'],'v1')
            assert len(docs)==5 and not any(re.search(r'\S+@|\+\d{6}',d['excerpt']) for d in docs)
            order=list(itertools.permutations(POLICIES))[i%6]
            for policy in (order if repeat==1 else order[::-1]):
                sysmsg,user,info=prepare(row,docs,policy)
                key=f"{row['id']}_{repeat}_{policy}"
                yield key,row,docs,sysmsg,user,info

def audit(partial=False):
    assert manifest()==load(DIR/'locked.json')
    out=[]
    for key,row,docs,sysmsg,user,info in schedule():
        path=DIR/'calls'/(key+'-M3.json')
        if partial and not path.exists():continue
        log=load(path)
        r=log['result']
        assert log['request']==r['request']==request_hash(MODEL,sysmsg,user)
        assert r['model'].startswith(MODEL) and r['finished']
        u=r['usage']
        a,b,c=PRICES[MODEL]
        assert u['total']==u['input']+u['output']
        assert r['nanousd']==(u['input']-u['cached'])*a+u['cached']*b+u['output']*c
        assert r['attempts'][-1]['status']=='ok' and not any(x['held'] for x in r['attempts'])
        status,ids=validate_answer(r['text'],docs,'M3')
        out.append(dict(key=key,info=info,status=status,cited=ids,**r))
    return out

if __name__=='__main__':
    assert __debug__
    if sys.argv[1:] == ['--lock']:
        assert not (DIR/'locked.json').exists() and not (DIR/'calls').exists()
        assert len(list(schedule()))==72
        atomic(DIR/'locked.json',manifest())
    assert manifest()==load(DIR/'locked.json')
    if sys.argv[1:]==['--run']:
        client=RecordedClient(DIR,OpenAI.project(MODEL,'paired'))
        for i,(key,row,docs,sysmsg,user,info) in enumerate(schedule()):
            result=client.complete(sysmsg,user,key,'M3')
            print(i+1,key,result['usage']['total'],flush=True)
            if i==2:
                assert len(audit(True))>=3
                print('Pilot checks passed',flush=True)
        assert len(audit())==72
    else:
        for row in cases():
            print(row['id'],*[choose(row['question'],library(),m)[1] for m in POLICIES])
