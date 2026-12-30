"""V29. Read frozen methods. Lock the new questions before retrieval and inputs before calls."""
import csv
import json
import re
import sys
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from study.agent import validate_answer
from study.journal import RecordedClient, request_hash
from study.memory import atomic
from study.provider import OpenAI, PRICES
from .run import (BASE, ROOT, DIR as PRIOR, ARMS, ORDERS, MODEL, load, manifest,
                  retrieve, prepare)
from .results import summarize, export

DIR = ROOT/'fresh'


def read_cases(path):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter='\t'))


def terms(text):
    return set(re.findall('[a-z0-9]+', text.lower())) - {'the','of','a','to','is','in','and','on','wireshark','s'}


def novelty(items):
    past = []
    for f in [ROOT/'data'/f'{k}.tsv' for k in ('dev','adapt','held','independent')] + [ROOT/'paired/cases.tsv']:
        past.extend((r['id'],r['question']) for r in read_cases(f))
    for f in ('adapt','held'):
        past.extend((r['id'],r['question']) for r in load(BASE/'final/dataset'/f'{f}.json'))
    for f in sorted((BASE/'data/benchmarks').glob('*.json')):
        for r in load(f).get('queries',[]):
            if isinstance(r,dict) and 'query' in r:
                past.append((r['id'],r['query']))
    history = {q: k for k,q in past}
    result = {}
    for item in items:
        a = terms(item['question'])
        score, key = max((len(a & terms(q))/len(a | terms(q)),k) for q,k in history.items())
        assert score < 1
        result[item['id']] = dict(closest=key, jaccard=round(score,4))
    return dict(unique_history=len(history), comparisons=result)


def check_questions():
    for line in (DIR/'questions.sha256').read_text().splitlines():
        digest, path = line.split()
        assert sha256((BASE/path).read_bytes()).hexdigest() == digest
    assert manifest() == load(PRIOR/'locked.json')
    rows = read_cases(DIR/'cases.tsv')
    assert [r['id'] for r in rows] == [f'N{i:02d}' for i in range(1,13)]
    assert len({r['question'] for r in rows}) == 12
    assert [r['id'] for r in rows if r['answer']=='拒答'] == ['N10','N12']
    return rows


@lru_cache(maxsize=1)
def experiment():
    items = check_questions()
    similarity = novelty(items)
    evidence, plans, inputs = {}, [], {}
    for row in items:
        q = row['id']
        evidence[q] = {}
        for arm, method in ARMS.items():
            docs = retrieve(row['question'], *method)
            assert len({d['id'] for d in docs}) == len(docs) == 5
            assert all(not re.search(r'\S+@|\+\d{6}',d['excerpt']) and
                       d['url'].startswith(('http://','https://')) and
                       len(d['excerpt'].split()) <= 150 and len(d['excerpt']) <= 1500 for d in docs)
            evidence[q][arm] = docs
            public = dict(id=q, question=row['question'])
            system,user,info = prepare(public, docs, 'context')
            inputs[q,arm] = system,user,info
            assert (system,info) == (inputs[q,'base'][0],inputs[q,'base'][2])
    for turn in (1,2):
        for i,row in enumerate(items):
            q = row['id']
            order = ORDERS[i%4]
            for j in (order if turn == 1 else reversed(order)):
                arm = list(ARMS)[j]
                plans.append((f'{q}_{turn}_{arm}', evidence[q][arm], *inputs[q,arm]))
    assert len(plans) == len({p[0] for p in plans}) == 96
    assert set(Counter((i%4,p[0].split('_')[-1]) for i,p in enumerate(plans)).values()) == {6}
    return items, plans, evidence, similarity


def check(lock=False):
    items, plans, evidence, similarity = experiment()
    files = [Path(__file__), Path(__file__).with_name('results.py'), DIR/'questions.sha256',
             PRIOR/'locked.json', ROOT/'data/adapt.tsv',ROOT/'data/held.tsv']
    protocol = dict(files={f.relative_to(BASE).as_posix():sha256(f.read_bytes()).hexdigest() for f in files},
                    requests={k:request_hash(MODEL,s,u) for k,d,s,u,i in plans},
                    novelty=similarity)
    if lock:
        assert not any((DIR/p).exists() for p in ('calls','locked.json','evidence.json'))
        atomic(DIR/'evidence.json',evidence)
        atomic(DIR/'locked.json',protocol)
    assert protocol == load(DIR/'locked.json') and evidence == load(DIR/'evidence.json')
    return plans


def audit(partial=False):
    rows = []
    for key,docs,system,user,info in check():
        f = DIR/'calls'/(key+'-M3.json')
        if partial and not f.exists():
            continue
        log = load(f)
        r = log['result']
        assert log['request'] == r['request'] == request_hash(MODEL,system,user)
        assert r['model'] == MODEL and r['finished'] and r['attempts'][-1]['status']=='ok'
        assert not any(a['held'] for a in r['attempts'])
        x,y,z = PRICES[MODEL]
        u = r['usage']
        assert u['input']+u['output'] == u['total']
        assert (u['input']-u['cached'])*x+u['cached']*y+u['output']*z == r['nanousd']
        status,refs = validate_answer(r['text'],docs,'M3')
        rows.append(dict(key=key,docs=docs,status=status,refs=refs,info=info,**r))
    return rows


def generate(key):
    plans = check()
    client = RecordedClient(DIR,OpenAI.project(MODEL,'fresh',key))
    for n,(name,_,system,user,_) in enumerate(plans,1):
        result = client.complete(system,user,name,'M3')
        print(n,name,result['usage']['total'],flush=True)
        if n==4:
            assert len(audit(True))>=4
            print('Pilot passed',flush=True)
    assert len(audit())==96


if __name__=='__main__':
    assert __debug__
    mode = sys.argv[1:]
    plans = check(mode==['--lock'])
    if mode in (['--summary'],['--csv']):
        rows = audit()
        grades = load(DIR/'grades.json')
        items = experiment()[0]
        stats = summarize(rows,grades,items)
        if mode==['--csv']:
            export(rows,grades,items)
        else:
            print(json.dumps(stats,ensure_ascii=False,indent=2))
    elif mode==['--run']:
        generate(None)
    else:
        print('Inputs checked',len(plans),experiment()[3])
