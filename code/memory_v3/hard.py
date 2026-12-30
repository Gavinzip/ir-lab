"""Controlled evidence challenge. Reuse the original V3 bank, scoring and read-only index."""
import csv
import json
import re
import sys
from pathlib import Path
from itertools import permutations
from hashlib import sha256
from study.agent import assemble, validate_answer
from study.journal import RecordedClient, request_hash
from study.provider import OpenAI, PRICES
from . import trial as v3
from .selectors import select
from .score import blind_id, tally

DIR=v3.DIR.parent/'memory_hard'
MODEL=v3.MODEL
load=v3.load
BASE=v3.BASE


def cases(path=DIR/'cases.tsv'):
    with path.open() as f:
        return list(csv.DictReader(f,delimiter='\t'))


def complete(items, docs, anchors):
    assert len(items)==12 and len(anchors)==len(docs)==12
    assert [x['id'] for x in items]==[f'C{i:02d}' for i in range(1,13)]
    assert [x['id'] for x in items if x['answer']=='拒答']==['C10','C12']
    for item in items:
        q=item['id']
        snippets={r['id']:r['excerpt'] for r in docs[q]}
        assert len(snippets)==len(docs[q])==5
        for d in docs[q]:
            t=d['excerpt']
            assert len(t.split())<=150 and len(t)<=1500 and not re.search(r'\S+@|\+\d{6}',t),q
            assert (not t and not d['url']) or re.match(r'https?://(www\.)?wireshark\.org/',d['url'])
        if item['answer']!='拒答':
            assert set(anchors[q])==set(item['sources'].split()) and item['target']!='none'
        for code, phrases in anchors[q].items():
            assert phrases and all(t and t in snippets[code] for t in phrases),(q,code,phrases)


def plan(create=False):
    if not __debug__:
        raise RuntimeError('Use normal interpreter')
    if create and ((DIR/'calls').exists() or (DIR/'locked.json').exists()):
        raise ValueError('Already locked')
    v3.preflight()
    items=cases()
    prior=[v3.DIR.parent/'data'/(t+'.tsv') for t in ['dev','adapt','held','independent']]
    prior+=[v3.DIR.parent/t/'cases.tsv' for t in ['paired','fresh','memory_v3']]
    normalize=lambda s:' '.join(re.findall('[a-z0-9]+',s.lower()))
    seen={normalize(r['question']) for p in prior for r in cases(p)}
    new={normalize(r['question']) for r in items}
    assert len(new)==12 and not seen.intersection(new)
    docs={x['id']:v3.evidence(x['question']) for x in items}
    complete(items,docs,load(DIR/'anchors.json'))
    bank=load(v3.FROZEN)['bank']
    assert len(bank)==3 and v3.review(load(v3.DIR/'proposals.json'))==bank
    orders=list(permutations(v3.ARMS))
    rows=[]
    for turn in (1,2):
        for i,item in enumerate(items):
            q=item['id']
            question=item['question']
            system,user,info=assemble(q,question,'M2',docs[q])
            order=orders[i%6]
            for arm in (order if turn==1 else order[::-1]):
                entry,trace=select(question,info['skill'],bank,arm)
                obj=json.loads(user)
                assert set(obj)=={'question','documents'}
                if entry:
                    obj['lesson']=entry['lesson']
                prompt=json.dumps(obj,ensure_ascii=False,separators=(',',':'))
                rows.append(dict(key=f'{q}_{turn}_{arm}',q=q,turn=turn,arm=arm,system=system,user=prompt,
                    docs=docs[q],skill=info['skill'],memory=entry['id'] if entry else None,trace=trace,
                    request=request_hash(MODEL,system,prompt)))
    assert len(rows)==len(set(r['key'] for r in rows))==72
    paths=prior+[DIR/n for n in ['cases.tsv','PLAN.md','anchors.json']]+[v3.FROZEN,v3.DIR/'locked.json',Path(__file__)]
    meta=dict(files={str(p.relative_to(BASE)):sha256(p.read_bytes()).hexdigest() for p in paths},
        historical_unique=len(seen),model=MODEL,evidence=v3.digest(docs),bank=v3.digest(bank),
        inputs=[{k:r[k] for k in ('key','request','skill','memory','trace')} for r in rows])
    v3.save_once(DIR/'evidence.json',docs,create)
    v3.save_once(DIR/'locked.json',meta,create)
    return rows


def read(p):
    j=load(DIR/'calls'/(p['key']+'-M3.json'))
    r=j['result']
    assert r['model']==MODEL and r['finished'] and j['request']==r['request']==p['request']
    assert r['attempts'][-1]['status']=='ok' and not any(a['held'] for a in r['attempts'])
    a,b,c=PRICES[MODEL]
    u=r['usage']
    assert u['total']==u['input']+u['output']
    assert r['nanousd']==(u['input']-u['cached'])*a+u['cached']*b+u['output']*c
    status,refs=validate_answer(r['text'],p['docs'],'M3')
    return dict(**p,result=r,status=status,refs=refs)


def execute(key):
    rows=plan()
    client=RecordedClient(DIR,OpenAI.project(MODEL,'memory_hard',key))
    for i,p in enumerate(rows,1):
        client.complete(p['system'],p['user'],p['key'],'M3')
        read(p)
        print(i,'pilot passed' if i==3 else 'checked',flush=True)
    audit()


def audit():
    rows=[read(p) for p in plan()]
    events=[e for r in rows for e in r['result']['attempts']]
    assert len(events)==len({e['id'] for e in events}) and all(e['label']=='memory_hard' for e in events)
    assert len({blind_id(r) for r in rows})==72
    return rows


def sheet(rows):
    table={r['id']:r for r in cases()}
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(['id','question','reference','response','citation_status','excerpts','human_correct','human_grounded','human_note','reviewer'])
    for r in sorted(rows,key=blind_id):
        t=table[r['q']]
        evidence='\n'.join(d['id']+' '+d['excerpt'] for d in r['docs'] if not r['refs'] or d['id'] in r['refs'])
        out.writerow([blind_id(r),t['question'],t['answer'],r['result']['text'],r['status'],evidence,'','','',''])


if __name__=='__main__':
    arg=sys.argv[1:]
    if arg in ([],['--lock']):
        plan(bool(arg))
        print('HARD_INPUTS_VERIFIED')
    elif arg==['--sheet']:
        sheet(audit())
    elif arg==['--score']:
        print(json.dumps(tally(audit(),[],load(DIR/'grades.json'),cases(),load(v3.FROZEN)['bank']),ensure_ascii=False,indent=2))
    else:
        raise ValueError('Unexpected arguments')
